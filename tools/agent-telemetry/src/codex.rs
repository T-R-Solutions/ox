//! Adaptadores do Codex CLI: eventos de `codex exec --json` e rollout de sessão.
//!
//! Contrato presumido (codex-rs, formato público; não conferido com dados reais nesta
//! onda): o uso é um snapshot cumulativo (`total_token_usage`), `cached_input_tokens` é
//! subconjunto de `input_tokens` e `reasoning_output_tokens` é subconjunto de
//! `output_tokens`. Vários snapshots: vale o último, exigida monotonicidade.

use std::collections::{BTreeMap, BTreeSet, HashSet};

use crate::adapter::{Adapter, Seen, admit, count, text, uint};
use crate::json::Value;
use crate::model::{Ctx, Facts, Metric, Native, Tokens, labels};

pub const EXEC_CONTRACT: &str = "codex exec --json (codex-rs): turn.completed.usage = snapshot \
cumulativo da thread (total_token_usage), não delta por turno; cached_input_tokens ⊂ input_tokens; \
reasoning_output_tokens ⊂ output_tokens quando presente; eventos sem carimbo de tempo. Base: formato \
público do codex-rs; não conferido com documentação local nem dados reais nesta onda (Codex CLI \
0.172.0 instalado, não executado).";

pub const ROLLOUT_CONTRACT: &str = "rollout de sessão do Codex CLI (codex-rs): \
event_msg/token_count.info.total_token_usage = snapshot cumulativo (vale o último); \
last_token_usage = última requisição; cached_input_tokens ⊂ input_tokens; reasoning_output_tokens ⊂ \
output_tokens. Base: formato público do codex-rs; não conferido com documentação local nem dados \
reais nesta onda.";

const NATIVE_CONTRACT: &str = "OpenAI: cached_input_tokens ⊂ input_tokens; reasoning_output_tokens ⊂ \
output_tokens; total_tokens = input_tokens + output_tokens";

/// Itens de `codex exec --json` que representam chamada de ferramenta.
const EXEC_TOOL_ITEMS: [&str; 5] = [
    "command_execution",
    "file_change",
    "mcp_tool_call",
    "web_search",
    "todo_list",
];
/// Itens conhecidos que não são ferramenta.
const EXEC_OTHER_ITEMS: [&str; 3] = ["agent_message", "reasoning", "error"];
/// Itens de rollout que representam chamada de ferramenta.
const ROLLOUT_TOOL_ITEMS: [&str; 4] = [
    "function_call",
    "custom_tool_call",
    "local_shell_call",
    "web_search_call",
];

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
struct Usage {
    input: u64,
    cached: u64,
    output: u64,
    reasoning: Option<u64>,
    total: Option<u64>,
}

fn read_usage(ctx: &mut Ctx, line: u64, object: &Value) -> Option<Usage> {
    let input = uint(ctx, line, object, "input_tokens");
    let cached = uint(ctx, line, object, "cached_input_tokens");
    let output = uint(ctx, line, object, "output_tokens");
    let reasoning = uint(ctx, line, object, "reasoning_output_tokens");
    let total = uint(ctx, line, object, "total_tokens");
    if let (Some(input), Some(cached), Some(output)) = (input, cached, output) {
        Some(Usage {
            input,
            cached,
            output,
            reasoning,
            total,
        })
    } else {
        ctx.incomplete(
            line,
            "uso-incompleto",
            "input_tokens, cached_input_tokens e output_tokens são obrigatórios",
        );
        None
    }
}

/// Snapshots cumulativos: vale o último; regressão invalida a série.
#[derive(Debug, Default)]
struct Cumulative {
    last: Option<Usage>,
    broken: bool,
}

impl Cumulative {
    fn push(&mut self, ctx: &mut Ctx, line: u64, usage: Usage) {
        if let Some(prev) = self.last {
            let regressed = usage.input < prev.input
                || usage.cached < prev.cached
                || usage.output < prev.output
                || matches!((prev.reasoning, usage.reasoning), (Some(a), Some(b)) if b < a);
            if regressed {
                self.broken = true;
                ctx.conflict(
                    line,
                    "uso-nao-monotonico",
                    "snapshot cumulativo menor que o anterior",
                );
            }
        }
        if usage.cached > usage.input {
            ctx.conflict(
                line,
                "cache-maior-que-entrada",
                "cached_input_tokens > input_tokens",
            );
        }
        if let Some(total) = usage.total
            && usage.input.checked_add(usage.output) != Some(total)
        {
            ctx.conflict(
                line,
                "total-inconsistente",
                "total_tokens ≠ input_tokens + output_tokens",
            );
        }
        self.last = Some(usage);
    }

    fn tokens(&self, source: &str) -> Tokens {
        if self.broken {
            return Tokens::unavailable("snapshots cumulativos não monotônicos: semântica violada");
        }
        let Some(u) = self.last else {
            return Tokens::unavailable("nenhum registro de uso na fonte");
        };
        let input_uncached = if u.cached <= u.input {
            Metric::available(
                u.input - u.cached,
                format!("{source}: input_tokens − cached_input_tokens"),
            )
        } else {
            Metric::unavailable("cached_input_tokens > input_tokens: contrato violado")
        };
        let reasoning = match u.reasoning {
            Some(r) if r <= u.output => Metric::available(
                r,
                format!("{source}: reasoning_output_tokens (subconjunto de output_tokens)"),
            ),
            Some(_) => {
                Metric::unavailable("reasoning_output_tokens > output_tokens: contrato violado")
            }
            None => Metric::unavailable("reasoning_output_tokens ausente nesta fonte"),
        };
        let total = u.input.checked_add(u.output).map_or_else(
            || Metric::unavailable("overflow na soma"),
            |t| Metric::available(t, format!("{source}: input_tokens + output_tokens")),
        );
        Tokens {
            input_total: Metric::available(
                u.input,
                format!("{source}: input_tokens (inclui cache)"),
            ),
            input_uncached,
            cache_read: Metric::available(u.cached, format!("{source}: cached_input_tokens")),
            cache_write: Metric::unavailable("escrita de cache não reportada pelo formato"),
            output_total: Metric::available(
                u.output,
                format!("{source}: output_tokens (inclui raciocínio)"),
            ),
            reasoning,
            total,
        }
    }

    fn native(&self, source: &str) -> Vec<(String, Metric<Native>)> {
        let field = |name: &str, value: Option<u64>| {
            let metric = value.map_or_else(
                || Metric::unavailable("campo ausente no último snapshot"),
                |v| Metric::available(Native::Int(v), format!("{source} (último snapshot)")),
            );
            (name.to_owned(), metric)
        };
        let u = self.last;
        vec![
            field("input_tokens", u.map(|u| u.input)),
            field("cached_input_tokens", u.map(|u| u.cached)),
            field("output_tokens", u.map(|u| u.output)),
            field("reasoning_output_tokens", u.and_then(|u| u.reasoning)),
            field("total_tokens", u.and_then(|u| u.total)),
        ]
    }
}

#[derive(Debug)]
struct ExecItem {
    kind: String,
    started_line: Option<u64>,
    completed: bool,
}

/// `codex exec --json`.
#[derive(Debug, Default)]
pub struct Exec {
    threads: BTreeSet<String>,
    open_turn: Option<u64>,
    turns_started: u64,
    last_state: Option<&'static str>,
    usage: Cumulative,
    seen: Seen,
    items: BTreeMap<String, ExecItem>,
}

impl Exec {
    fn close_turn(&mut self, ctx: &mut Ctx, line: u64, kind: &str) -> bool {
        if self.open_turn.take().is_none() {
            ctx.incomplete(
                line,
                "fechamento-sem-abertura",
                format!("{kind} sem turn.started aberto; não contado"),
            );
            return false;
        }
        true
    }

    fn item(&mut self, ctx: &mut Ctx, line: u64, kind: &str, record: &Value, digest: &[u8; 32]) {
        let Some(item) = record.get("item") else {
            ctx.incomplete(line, "item-ausente", format!("{kind} sem objeto item"));
            return;
        };
        let (Some(id), Some(item_kind)) =
            (text(ctx, line, item, "id"), text(ctx, line, item, "type"))
        else {
            return;
        };
        if kind != "item.updated"
            && !admit(
                ctx,
                &mut self.seen,
                line,
                format!("{kind}\u{1f}{id}"),
                digest,
            )
        {
            return;
        }
        if !EXEC_TOOL_ITEMS.contains(&item_kind.as_str())
            && !EXEC_OTHER_ITEMS.contains(&item_kind.as_str())
        {
            ctx.diagnose(
                line,
                "item-desconhecido",
                format!("tipo de item não classificado: {item_kind}"),
            );
        }
        let state = self.items.entry(id).or_insert_with(|| ExecItem {
            kind: item_kind.clone(),
            started_line: None,
            completed: false,
        });
        if state.kind != item_kind {
            ctx.conflict(
                line,
                "item-com-tipo-divergente",
                "mesmo id com tipos diferentes",
            );
            return;
        }
        match kind {
            "item.started" => {
                state.started_line.get_or_insert(line);
            }
            "item.completed" => state.completed = true,
            _ => {}
        }
    }
}

impl Adapter for Exec {
    fn observe(&mut self, ctx: &mut Ctx, line: u64, kind: &str, record: &Value, digest: &[u8; 32]) {
        match kind {
            "thread.started" => {
                if let Some(id) = text(ctx, line, record, "thread_id") {
                    self.threads.insert(id);
                }
            }
            "turn.started" => {
                if let Some(open) = self.open_turn.replace(line) {
                    ctx.incomplete(
                        open,
                        "turno-sem-fechamento",
                        "turn.started seguido de outro turn.started",
                    );
                }
                self.turns_started += 1;
            }
            "turn.completed" => {
                if !self.close_turn(ctx, line, kind) {
                    return;
                }
                self.last_state = Some("concluido");
                match record.get("usage") {
                    Some(usage) => {
                        if let Some(usage) = read_usage(ctx, line, usage) {
                            self.usage.push(ctx, line, usage);
                        }
                    }
                    None => ctx.incomplete(line, "uso-ausente", "turn.completed sem usage"),
                }
            }
            "turn.failed" => {
                if self.close_turn(ctx, line, kind) {
                    self.last_state = Some("falhou");
                }
            }
            "item.started" | "item.updated" | "item.completed" => {
                self.item(ctx, line, kind, record, digest);
            }
            "error" => ctx.diagnose(
                line,
                "evento-error",
                "evento error do fornecedor (conteúdo omitido)",
            ),
            _ => ctx.ignored += 1,
        }
    }

    fn finish(mut self: Box<Self>, ctx: &mut Ctx) -> Facts {
        if let Some(open) = self.open_turn {
            ctx.incomplete(
                open,
                "turno-nao-concluido",
                "turn.started sem fechamento até o fim da fonte",
            );
            self.last_state = Some("interrompido");
        }
        let mut tools = BTreeMap::new();
        for (id, item) in &self.items {
            if let (Some(started), false) = (item.started_line, item.completed) {
                ctx.incomplete(
                    started,
                    "item-nao-concluido",
                    format!("item {id} sem item.completed"),
                );
            }
            if EXEC_TOOL_ITEMS.contains(&item.kind.as_str()) {
                *tools.entry(item.kind.clone()).or_insert(0_u64) += 1;
            }
        }
        let tool_total = tools.values().sum();
        let not_emitted = "não emitido por codex exec --json";
        Facts {
            agent: "codex-cli",
            contract: EXEC_CONTRACT,
            versions: Metric::unavailable(not_emitted),
            models: Metric::unavailable(not_emitted),
            sessions: labels(
                &self.threads,
                "thread.started.thread_id",
                "nenhum thread.started",
            ),
            vendor_duration_ms: Metric::unavailable(not_emitted),
            vendor_api_duration_ms: Metric::unavailable(not_emitted),
            native_contract: NATIVE_CONTRACT,
            native: self.usage.native("turn.completed.usage"),
            tokens: self.usage.tokens("turn.completed.usage (último)"),
            external_turns: count(ctx, self.turns_started, "eventos turn.started"),
            internal_requests: Metric::unavailable(
                "codex exec --json não identifica requisições ao modelo; não estimado por ferramentas",
            ),
            tool_calls: count(ctx, tool_total, "itens de ferramenta distintos por item.id"),
            tools_by_kind: tools,
            compactions: Metric::unavailable("formato não emite evento de compactação conhecido"),
            context_peak: Metric::unavailable("formato não reporta ocupação da janela de contexto"),
            context_window: Metric::unavailable("formato não reporta a janela de contexto"),
            outcome: self.last_state.map_or_else(
                || Metric::unavailable("nenhum turno fechado na fonte"),
                |s| {
                    Metric::available(
                        s.to_owned(),
                        "estado do último turno (turn.completed/turn.failed)",
                    )
                },
            ),
            interventions: Metric::unavailable(
                "execução não interativa: intervenções não observáveis no formato (use --interventions)",
            ),
        }
    }
}

/// Rollout de sessão do Codex CLI.
#[derive(Debug, Default)]
pub struct Rollout {
    seen: HashSet<[u8; 32]>,
    sessions: BTreeSet<String>,
    versions: BTreeSet<String>,
    models: BTreeSet<String>,
    usage: Cumulative,
    peak: Option<u64>,
    window: Option<u64>,
    user_messages: u64,
    compacted_records: u64,
    compacted_events: u64,
    tool_ids: HashSet<String>,
    tools: BTreeMap<String, u64>,
    last_state: Option<&'static str>,
}

impl Rollout {
    fn event(&mut self, ctx: &mut Ctx, line: u64, payload: &Value) {
        match payload.get("type").and_then(Value::as_str) {
            Some("token_count") => {
                let Some(info) = payload.get("info").filter(|i| !i.is_null()) else {
                    return;
                };
                match info.get("total_token_usage") {
                    Some(total) => {
                        if let Some(usage) = read_usage(ctx, line, total) {
                            self.usage.push(ctx, line, usage);
                        }
                    }
                    None => {
                        ctx.incomplete(line, "uso-ausente", "token_count sem total_token_usage");
                    }
                }
                if let Some(last) = info.get("last_token_usage")
                    && let Some(input) = uint(ctx, line, last, "input_tokens")
                {
                    self.peak = Some(self.peak.map_or(input, |p| p.max(input)));
                }
                if let Some(window) = uint(ctx, line, info, "model_context_window") {
                    if self.window.is_some_and(|w| w != window) {
                        ctx.diagnose(
                            line,
                            "janela-variavel",
                            "model_context_window mudou; mantido o maior",
                        );
                    }
                    self.window = Some(self.window.map_or(window, |w| w.max(window)));
                }
            }
            Some("user_message") => self.user_messages += 1,
            Some("turn_aborted") => self.last_state = Some("abortado"),
            Some("task_complete") => self.last_state = Some("concluido"),
            Some("context_compacted") => self.compacted_events += 1,
            Some("error") => ctx.diagnose(
                line,
                "evento-error",
                "evento error do fornecedor (conteúdo omitido)",
            ),
            _ => {}
        }
    }

    fn response_item(&mut self, ctx: &mut Ctx, line: u64, payload: &Value) {
        let Some(kind) = payload.get("type").and_then(Value::as_str) else {
            return;
        };
        if !ROLLOUT_TOOL_ITEMS.contains(&kind) {
            return;
        }
        let id = payload
            .get("call_id")
            .or_else(|| payload.get("id"))
            .and_then(Value::as_str)
            .and_then(crate::model::label);
        let Some(id) = id else {
            ctx.incomplete(
                line,
                "chamada-sem-id",
                format!("{kind} sem call_id/id; não contada"),
            );
            return;
        };
        if self.tool_ids.insert(id) {
            let name = payload
                .get("name")
                .and_then(Value::as_str)
                .and_then(crate::model::label)
                .unwrap_or_else(|| kind.to_owned());
            *self.tools.entry(name).or_insert(0) += 1;
        }
    }
}

impl Adapter for Rollout {
    fn observe(&mut self, ctx: &mut Ctx, line: u64, kind: &str, record: &Value, digest: &[u8; 32]) {
        // Registros de rollout carregam carimbo próprio: réplica idêntica é duplicata.
        if !self.seen.insert(*digest) {
            ctx.duplicates += 1;
            ctx.diagnose(
                line,
                "evento-duplicado",
                "réplica idêntica de registro; ignorada",
            );
            return;
        }
        let payload = record.get("payload");
        match (kind, payload) {
            ("session_meta", Some(p)) => {
                if let Some(id) = text(ctx, line, p, "id") {
                    self.sessions.insert(id);
                }
                if let Some(version) = text(ctx, line, p, "cli_version") {
                    self.versions.insert(version);
                }
            }
            ("turn_context", Some(p)) => {
                if let Some(model) = text(ctx, line, p, "model") {
                    self.models.insert(model);
                }
            }
            ("event_msg", Some(p)) => self.event(ctx, line, p),
            ("response_item", Some(p)) => self.response_item(ctx, line, p),
            ("compacted", _) => self.compacted_records += 1,
            ("session_meta" | "turn_context" | "event_msg" | "response_item", None) => {
                ctx.incomplete(line, "payload-ausente", format!("{kind} sem payload"));
            }
            _ => ctx.ignored += 1,
        }
    }

    fn finish(self: Box<Self>, ctx: &mut Ctx) -> Facts {
        let tool_total = self.tools.values().sum();
        let not_emitted = "não registrado no rollout";
        Facts {
            agent: "codex-cli",
            contract: ROLLOUT_CONTRACT,
            versions: labels(&self.versions, "session_meta.cli_version", "nenhum session_meta.cli_version"),
            models: labels(&self.models, "turn_context.model", "nenhum turn_context.model"),
            sessions: labels(&self.sessions, "session_meta.id", "nenhum session_meta.id"),
            vendor_duration_ms: Metric::unavailable(not_emitted),
            vendor_api_duration_ms: Metric::unavailable(not_emitted),
            native_contract: NATIVE_CONTRACT,
            native: self.usage.native("token_count.info.total_token_usage"),
            tokens: self.usage.tokens("token_count.info.total_token_usage (último)"),
            external_turns: count(ctx, self.user_messages, "event_msg user_message"),
            internal_requests: Metric::unavailable(
                "rollout não identifica requisições; contar token_count seria inferência",
            ),
            tool_calls: count(ctx, tool_total, "response_item de ferramenta distintos por call_id"),
            tools_by_kind: self.tools,
            compactions: count(
                ctx,
                self.compacted_records.max(self.compacted_events),
                "max(registros compacted, eventos context_compacted): a mesma compactação não é somada duas vezes",
            ),
            context_peak: self.peak.map_or_else(
                || Metric::unavailable("nenhum last_token_usage.input_tokens"),
                |p| {
                    Metric::available(
                        p,
                        "máximo de last_token_usage.input_tokens (prompt de uma requisição, inclui cache, exclui saída)",
                    )
                },
            ),
            context_window: self.window.map_or_else(
                || Metric::unavailable("model_context_window ausente"),
                |w| Metric::available(w, "token_count.info.model_context_window"),
            ),
            outcome: self.last_state.map_or_else(
                || Metric::unavailable("rollout não registrou task_complete nem turn_aborted"),
                |s| Metric::available(s.to_owned(), "último task_complete/turn_aborted"),
            ),
            interventions: if self.user_messages == 0 {
                Metric::unavailable("nenhuma mensagem do usuário observada")
            } else {
                Metric::available(
                    self.user_messages - 1,
                    "mensagens do usuário após a inicial (event_msg user_message); aprovações não incluídas",
                )
            },
        }
    }
}
