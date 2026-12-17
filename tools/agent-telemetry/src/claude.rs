//! Adaptadores do Claude Code: `claude -p --output-format stream-json --verbose` e
//! transcrição JSONL de sessão.
//!
//! Contrato presumido (Anthropic Messages): `input_tokens` exclui cache;
//! `cache_creation_input_tokens` e `cache_read_input_tokens` são categorias separadas
//! de entrada; o raciocínio (thinking) está contido em `output_tokens` sem subcategoria.
//! Uma resposta da API pode ocupar várias linhas com o mesmo `message.id` e o uso
//! repetido: o uso é contado uma vez por `message.id`.

use std::collections::{BTreeMap, BTreeSet, HashSet};

use crate::adapter::{Adapter, Seen, admit, count, text, uint};
use crate::json::Value;
use crate::model::{Ctx, Facts, Metric, Native, Sum, Tokens, add, labels};

pub const STREAM_CONTRACT: &str = "claude -p --output-format stream-json --verbose (Claude Code): \
usage por message.id, repetido entre blocos e contado uma vez; input_tokens exclui cache; \
cache_creation_input_tokens (escrita) e cache_read_input_tokens (leitura) separados; thinking contido \
em output_tokens; evento result por turno externo. Flags conferidas em claude --help (2.1.345); campos \
dos eventos não conferidos com dados reais nesta onda.";

pub const TRANSCRIPT_CONTRACT: &str = "transcrição JSONL do Claude Code: mesma semântica de usage do \
stream-json, contado uma vez por message.id; isSidechain marca subagente; compactação em system \
compact_boundary; sem evento de resultado. Campos não conferidos com dados reais nesta onda.";

const NATIVE_CONTRACT: &str = "Anthropic: input_tokens exclui cache; entrada total = input_tokens + \
cache_creation_input_tokens + cache_read_input_tokens; thinking contido em output_tokens";

/// Modelo atribuído a mensagens locais que não são requisição à API.
const SYNTHETIC_MODEL: &str = "<synthetic>";

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Mode {
    Stream,
    Transcript,
}

#[derive(Debug, Clone, Copy)]
struct Request {
    input: Option<u64>,
    cache_write: Option<u64>,
    cache_read: Option<u64>,
    output: Option<u64>,
    write_5m: Option<u64>,
    write_1h: Option<u64>,
    sidechain: bool,
}

/// Turnos externos, intervenções, resultado, duração e duração de API.
type Turns = (
    Metric<u64>,
    Metric<u64>,
    Metric<String>,
    Metric<u64>,
    Metric<u64>,
);

#[derive(Debug, Default)]
struct ResultEvent {
    subtype: Option<String>,
    is_error: Option<bool>,
    duration_ms: Option<u64>,
    duration_api_ms: Option<u64>,
    num_turns: Option<u64>,
    cost: Option<String>,
    usage: [Option<u64>; 4],
}

const USAGE_FIELDS: [&str; 4] = [
    "input_tokens",
    "cache_creation_input_tokens",
    "cache_read_input_tokens",
    "output_tokens",
];

#[derive(Debug)]
pub struct Claude {
    mode: Mode,
    seen: Seen,
    sessions: BTreeSet<String>,
    versions: BTreeSet<String>,
    models: BTreeSet<String>,
    requests: BTreeMap<String, Request>,
    unattributed: u64,
    tool_ids: HashSet<String>,
    tools: BTreeMap<String, u64>,
    compactions: u64,
    human_turns: u64,
    results: u64,
    last_result: Option<ResultEvent>,
}

impl Claude {
    pub fn new(mode: Mode) -> Self {
        Self {
            mode,
            seen: Seen::default(),
            sessions: BTreeSet::new(),
            versions: BTreeSet::new(),
            models: BTreeSet::new(),
            requests: BTreeMap::new(),
            unattributed: 0,
            tool_ids: HashSet::new(),
            tools: BTreeMap::new(),
            compactions: 0,
            human_turns: 0,
            results: 0,
            last_result: None,
        }
    }

    fn sidechain(record: &Value) -> bool {
        record.get("isSidechain").and_then(Value::as_bool) == Some(true)
            || record
                .get("parent_tool_use_id")
                .is_some_and(|v| !v.is_null())
    }

    fn tool_uses(&mut self, ctx: &mut Ctx, line: u64, message: &Value) {
        let Some(blocks) = message.get("content").and_then(Value::as_array) else {
            return;
        };
        for block in blocks {
            let kind = block.get("type").and_then(Value::as_str);
            if !matches!(kind, Some("tool_use" | "server_tool_use")) {
                continue;
            }
            let Some(id) = text(ctx, line, block, "id") else {
                ctx.incomplete(line, "chamada-sem-id", "tool_use sem id; não contada");
                continue;
            };
            if self.tool_ids.insert(id) {
                let name =
                    text(ctx, line, block, "name").unwrap_or_else(|| "<sem-nome>".to_owned());
                *self.tools.entry(name).or_insert(0) += 1;
            }
        }
    }

    fn assistant(&mut self, ctx: &mut Ctx, line: u64, record: &Value) {
        let Some(message) = record.get("message") else {
            ctx.incomplete(line, "mensagem-ausente", "assistant sem message");
            return;
        };
        let model = text(ctx, line, message, "model");
        if model.as_deref() == Some(SYNTHETIC_MODEL) {
            return;
        }
        if let Some(model) = model {
            self.models.insert(model);
        }
        self.tool_uses(ctx, line, message);
        let key = text(ctx, line, message, "id").or_else(|| text(ctx, line, record, "requestId"));
        let Some(key) = key else {
            self.unattributed += 1;
            ctx.incomplete(
                line,
                "requisicao-sem-id",
                "assistant sem message.id nem requestId",
            );
            return;
        };
        let request = if let Some(usage) = message.get("usage") {
            {
                let creation = usage.get("cache_creation");
                Request {
                    input: uint(ctx, line, usage, "input_tokens"),
                    cache_write: uint(ctx, line, usage, "cache_creation_input_tokens"),
                    cache_read: uint(ctx, line, usage, "cache_read_input_tokens"),
                    output: uint(ctx, line, usage, "output_tokens"),
                    write_5m: creation
                        .and_then(|c| uint(ctx, line, c, "ephemeral_5m_input_tokens")),
                    write_1h: creation
                        .and_then(|c| uint(ctx, line, c, "ephemeral_1h_input_tokens")),
                    sidechain: Self::sidechain(record),
                }
            }
        } else {
            {
                ctx.incomplete(line, "uso-ausente", "assistant sem message.usage");
                Request {
                    input: None,
                    cache_write: None,
                    cache_read: None,
                    output: None,
                    write_5m: None,
                    write_1h: None,
                    sidechain: Self::sidechain(record),
                }
            }
        };
        match self.requests.get_mut(&key) {
            None => {
                self.requests.insert(key, request);
            }
            Some(prev) => merge(ctx, line, prev, &request),
        }
    }

    fn user(&mut self, record: &Value) {
        let flag = |key| record.get(key).and_then(Value::as_bool) == Some(true);
        if Self::sidechain(record) || flag("isMeta") || flag("isCompactSummary") {
            return;
        }
        if record.get("toolUseResult").is_some() {
            return;
        }
        let human = match record.path(&["message", "content"]) {
            Some(Value::String(_)) => true,
            Some(Value::Array(blocks)) => {
                !blocks.is_empty()
                    && blocks
                        .iter()
                        .all(|b| b.get("type").and_then(Value::as_str) != Some("tool_result"))
            }
            _ => false,
        };
        if human {
            self.human_turns += 1;
        }
    }

    fn result(&mut self, ctx: &mut Ctx, line: u64, record: &Value) {
        self.results += 1;
        let mut event = ResultEvent {
            subtype: text(ctx, line, record, "subtype"),
            is_error: record.get("is_error").and_then(Value::as_bool),
            duration_ms: uint(ctx, line, record, "duration_ms"),
            duration_api_ms: uint(ctx, line, record, "duration_api_ms"),
            num_turns: uint(ctx, line, record, "num_turns"),
            cost: record
                .get("total_cost_usd")
                .and_then(Value::as_number_lexeme)
                .map(str::to_owned),
            usage: [None; 4],
        };
        if let Some(usage) = record.get("usage") {
            for (slot, field) in event.usage.iter_mut().zip(USAGE_FIELDS) {
                *slot = uint(ctx, line, usage, field);
            }
        }
        self.last_result = Some(event);
    }

    fn native(&self, sums: &[Sum; 6]) -> Vec<(String, Metric<Native>)> {
        let source = "Σ por message.id deduplicado";
        let names = [
            "input_tokens",
            "cache_creation_input_tokens",
            "cache_read_input_tokens",
            "output_tokens",
            "cache_creation/ephemeral_5m_input_tokens",
            "cache_creation/ephemeral_1h_input_tokens",
        ];
        let mut native: Vec<(String, Metric<Native>)> = names
            .iter()
            .zip(sums)
            .map(|(name, sum)| ((*name).to_owned(), native_int(&sum.metric(source))))
            .collect();
        if self.mode == Mode::Stream {
            let last = self.last_result.as_ref();
            let unavailable = || Metric::unavailable("nenhum evento result");
            let int = |value: Option<u64>, source: &str| {
                last.map_or_else(unavailable, |_| {
                    value.map_or_else(
                        || Metric::unavailable("campo ausente no último result"),
                        |v| Metric::available(Native::Int(v), source),
                    )
                })
            };
            for (field, value) in USAGE_FIELDS.iter().zip(last.map_or([None; 4], |r| r.usage)) {
                native.push((
                    format!("result/usage/{field}"),
                    int(value, "último result (escopo do fornecedor)"),
                ));
            }
            native.push((
                "result/num_turns".to_owned(),
                int(
                    last.and_then(|r| r.num_turns),
                    "último result: turnos do laço agêntico, não turnos externos",
                ),
            ));
            native.push((
                "result/total_cost_usd".to_owned(),
                last.map_or_else(unavailable, |r| {
                    r.cost.clone().map_or_else(
                        || Metric::unavailable("campo ausente no último result"),
                        |c| {
                            Metric::available(
                                Native::Lexeme(c),
                                "último result: estimativa do fornecedor por tarifa de API em USD; não é cota de assinatura nem fatura",
                            )
                        },
                    )
                }),
            ));
        }
        native
    }

    fn tokens(&self, sums: &[Sum; 6]) -> Tokens {
        let source = "Σ por message.id deduplicado";
        if self.unattributed > 0 {
            Tokens::unavailable(
                "registros de uso sem message.id nem requestId: deduplicação impossível",
            )
        } else {
            let uncached = sums[0].metric(&format!("{source}: input_tokens (exclui cache)"));
            let write = sums[1].metric(&format!("{source}: cache_creation_input_tokens"));
            let read = sums[2].metric(&format!("{source}: cache_read_input_tokens"));
            let output = sums[3].metric(&format!("{source}: output_tokens (inclui thinking)"));
            let input_total = add(
                &add(&uncached, &write, "input + cache_creation"),
                &read,
                "input_tokens + cache_creation_input_tokens + cache_read_input_tokens",
            );
            let total = add(&input_total, &output, "entrada_total + saida_total");
            Tokens {
                input_total,
                input_uncached: uncached,
                cache_read: read,
                cache_write: write,
                output_total: output,
                reasoning: Metric::unavailable(
                    "thinking contabilizado em output_tokens sem subcategoria no formato",
                ),
                total,
            }
        }
    }

    /// Turnos externos, intervenções, resultado e durações do fornecedor.
    fn turns(&self, ctx: &Ctx) -> Turns {
        let last = self.last_result.as_ref();
        if self.mode == Mode::Stream {
            (
                if self.results == 0 {
                    Metric::unavailable("nenhum evento result")
                } else {
                    Metric::available(self.results, "eventos result (um por turno externo)")
                },
                Metric::unavailable(
                    "stream-json não registra mensagens humanas além da entrada (use --interventions)",
                ),
                last.and_then(|r| r.subtype.clone()).map_or_else(
                    || Metric::unavailable("nenhum result com subtype"),
                    |subtype| {
                        let flagged = last.and_then(|r| r.is_error) == Some(true)
                            && !subtype.starts_with("error");
                        let value = if flagged {
                            format!("{subtype}+is_error")
                        } else {
                            subtype
                        };
                        Metric::available(value, "último result (subtype, is_error)")
                    },
                ),
                last.and_then(|r| r.duration_ms).map_or_else(
                    || Metric::unavailable("result.duration_ms ausente"),
                    |d| Metric::available(d, "result.duration_ms (último result)"),
                ),
                last.and_then(|r| r.duration_api_ms).map_or_else(
                    || Metric::unavailable("result.duration_api_ms ausente"),
                    |d| Metric::available(d, "result.duration_api_ms (último result)"),
                ),
            )
        } else {
            (
                count(
                    ctx,
                    self.human_turns,
                    "mensagens humanas (exclui tool_result, isMeta, isCompactSummary e cadeia lateral)",
                ),
                if self.human_turns == 0 {
                    Metric::unavailable("nenhuma mensagem humana observada")
                } else {
                    Metric::available(
                        self.human_turns - 1,
                        "mensagens humanas após a inicial; aprovações de permissão não incluídas",
                    )
                },
                Metric::unavailable("transcrição não registra resultado da execução"),
                Metric::unavailable("transcrição não registra duração do fornecedor"),
                Metric::unavailable("transcrição não registra duração do fornecedor"),
            )
        }
    }
}

fn native_int(metric: &Metric<u64>) -> Metric<Native> {
    match metric {
        Metric::Available { value, source } => {
            Metric::available(Native::Int(*value), source.as_str())
        }
        Metric::Unavailable { cause } => Metric::unavailable(cause.as_str()),
    }
}

/// Funde nova linha da mesma requisição: entrada e cache devem coincidir; a saída
/// fica com o maior valor observado (linhas de streaming podem trazer saída parcial).
fn merge(ctx: &mut Ctx, line: u64, prev: &mut Request, new: &Request) {
    let mut divergent = prev.sidechain != new.sidechain;
    for (old, current) in [
        (&mut prev.input, new.input),
        (&mut prev.cache_write, new.cache_write),
        (&mut prev.cache_read, new.cache_read),
        (&mut prev.write_5m, new.write_5m),
        (&mut prev.write_1h, new.write_1h),
    ] {
        match (*old, current) {
            (Some(a), Some(b)) if a != b => divergent = true,
            (None, Some(b)) => *old = Some(b),
            _ => {}
        }
    }
    prev.output = match (prev.output, new.output) {
        (Some(a), Some(b)) => Some(a.max(b)),
        (a, b) => a.or(b),
    };
    if divergent {
        ctx.conflict(
            line,
            "uso-divergente-na-requisicao",
            "mesmo message.id com entrada, cache ou cadeia divergentes; mantido o primeiro",
        );
    }
}

impl Adapter for Claude {
    fn observe(&mut self, ctx: &mut Ctx, line: u64, kind: &str, record: &Value, digest: &[u8; 32]) {
        if record.get("uuid").is_some() {
            let Some(uuid) = text(ctx, line, record, "uuid") else {
                return;
            };
            if !admit(ctx, &mut self.seen, line, uuid, digest) {
                return;
            }
        }
        for key in ["session_id", "sessionId"] {
            if record.get(key).is_some()
                && let Some(session) = text(ctx, line, record, key)
            {
                self.sessions.insert(session);
            }
        }
        if record.get("version").is_some()
            && let Some(version) = text(ctx, line, record, "version")
        {
            self.versions.insert(version);
        }
        match kind {
            "system" => match record.get("subtype").and_then(Value::as_str) {
                Some("init") => {
                    if let Some(model) = text(ctx, line, record, "model") {
                        self.models.insert(model);
                    }
                    if let Some(version) = text(ctx, line, record, "claude_code_version") {
                        self.versions.insert(version);
                    }
                }
                Some("compact_boundary") => self.compactions += 1,
                _ => {}
            },
            "assistant" => self.assistant(ctx, line, record),
            "user" => self.user(record),
            "result" => self.result(ctx, line, record),
            _ => ctx.ignored += 1,
        }
    }

    fn finish(self: Box<Self>, ctx: &mut Ctx) -> Facts {
        let mut sums = [Sum::default(); 6];
        let mut peak: Option<u64> = None;
        for request in self.requests.values() {
            let values = [
                request.input,
                request.cache_write,
                request.cache_read,
                request.output,
                request.write_5m,
                request.write_1h,
            ];
            for (sum, value) in sums.iter_mut().zip(values) {
                sum.push(value);
            }
            if !request.sidechain
                && let (Some(a), Some(b), Some(c)) =
                    (request.input, request.cache_write, request.cache_read)
                && let Some(prompt) = a.checked_add(b).and_then(|s| s.checked_add(c))
            {
                peak = Some(peak.map_or(prompt, |p| p.max(prompt)));
            }
        }
        let tokens = self.tokens(&sums);
        let native = self.native(&sums);
        let requests = u64::try_from(self.requests.len()).unwrap_or(u64::MAX);
        let tool_total = self.tools.values().sum();
        let stream = self.mode == Mode::Stream;
        let (external_turns, interventions, outcome, duration, api_duration) = self.turns(ctx);
        Facts {
            agent: "claude-code",
            contract: if stream { STREAM_CONTRACT } else { TRANSCRIPT_CONTRACT },
            versions: labels(&self.versions, "claude_code_version/version", "versão não registrada"),
            models: labels(&self.models, "message.model/init.model (exclui <synthetic>)", "modelo não registrado"),
            sessions: labels(&self.sessions, "session_id/sessionId", "sessão não registrada"),
            vendor_duration_ms: duration,
            vendor_api_duration_ms: api_duration,
            native_contract: NATIVE_CONTRACT,
            native,
            tokens,
            external_turns,
            internal_requests: if self.unattributed > 0 {
                Metric::unavailable("registros sem message.id nem requestId")
            } else {
                count(ctx, requests, "message.id distintos de assistant (exclui <synthetic>; inclui subagentes)")
            },
            tool_calls: count(ctx, tool_total, "blocos tool_use distintos por id"),
            tools_by_kind: self.tools,
            compactions: count(ctx, self.compactions, "system compact_boundary"),
            context_peak: peak.map_or_else(
                || Metric::unavailable("nenhuma requisição da cadeia principal com uso completo"),
                |p| {
                    Metric::available(
                        p,
                        "máximo por requisição da cadeia principal de input + cache_creation + cache_read (prompt; exclui saída)",
                    )
                },
            ),
            context_window: Metric::unavailable("capacidade da janela não reportada pelo formato"),
            outcome,
            interventions,
        }
    }
}
