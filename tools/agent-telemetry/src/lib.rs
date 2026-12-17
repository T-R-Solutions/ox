//! Candidato O-5: telemetria local de agentes do Ox (Codex CLI e Claude Code).
//!
//! Lê JSONL de um formato declarado, de forma incremental e com memória limitada por
//! linha, e produz um resumo JSON determinístico por task/papel/rodada. Preserva a
//! semântica nativa de cada fornecedor antes de normalizar, não conta cache nem
//! raciocínio duas vezes e marca como UNAVAILABLE, com causa, o que a fonte não observa.
//! Não transmite dados, não guarda conteúdo de mensagens e não executa agentes.
#![forbid(unsafe_code)]

mod adapter;
mod aggregate;
mod claude;
mod codex;
mod inputs;
pub mod json;
mod model;
mod reader;
mod sha256;
mod time;

use std::ffi::OsString;
use std::fs::{self, File};
use std::io::{BufReader, Read};
use std::path::{Path, PathBuf};

use adapter::Adapter;
use json::{Out, Value};
use model::{Ctx, Facts, Metric, label};
use reader::{Item, JsonlReader};

/// Esquema do resumo por rodada.
pub const SCHEMA: &str = "ox-agent-telemetry/1";
/// Limite padrão de bytes por linha.
pub const DEFAULT_MAX_LINE: usize = 16 * 1024 * 1024;
/// Limite superior aceito para `--max-line-bytes`.
const MAX_LINE_CEILING: usize = 256 * 1024 * 1024;
/// Limite padrão de registros válidos por fonte.
pub const DEFAULT_MAX_RECORDS: u64 = 5_000_000;
/// Tamanho máximo de um resumo lido por `aggregate`.
const MAX_SUMMARY_BYTES: u64 = 64 * 1024 * 1024;

const USAGE: &str = "\
uso:
  agent-telemetry summarize --format <formato> --input <arquivo.jsonl>
      [--task <ID>] [--role <papel>] [--round <n>] [--agent-version <v>] [--model <m>]
      [--started-at <RFC3339>] [--ended-at <RFC3339>] [--interventions <n>]
      [--inputs <lista> --root <diretório>] [--max-line-bytes <n>] [--max-records <n>]
  agent-telemetry aggregate <resumo.json>...

Formatos: codex-exec, codex-rollout, claude-stream, claude-transcript.
Saída: JSON em stdout. Exit 0 = estado ok; 1 = estado degradado; 2 = erro de uso ou E/S.
Nada é transmitido; conteúdo de mensagens não é copiado para a saída.
";

/// Resultado de uma execução: texto para stdout e código de saída.
#[derive(Debug)]
pub struct Outcome {
    pub stdout: String,
    pub exit_code: u8,
}

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
enum Format {
    CodexExec,
    CodexRollout,
    ClaudeStream,
    ClaudeTranscript,
}

impl Format {
    fn parse(text: &str) -> Option<Self> {
        match text {
            "codex-exec" => Some(Self::CodexExec),
            "codex-rollout" => Some(Self::CodexRollout),
            "claude-stream" => Some(Self::ClaudeStream),
            "claude-transcript" => Some(Self::ClaudeTranscript),
            _ => None,
        }
    }

    const fn name(self) -> &'static str {
        match self {
            Self::CodexExec => "codex-exec",
            Self::CodexRollout => "codex-rollout",
            Self::ClaudeStream => "claude-stream",
            Self::ClaudeTranscript => "claude-transcript",
        }
    }

    fn adapter(self) -> Box<dyn Adapter> {
        match self {
            Self::CodexExec => Box::<codex::Exec>::default(),
            Self::CodexRollout => Box::<codex::Rollout>::default(),
            Self::ClaudeStream => Box::new(claude::Claude::new(claude::Mode::Stream)),
            Self::ClaudeTranscript => Box::new(claude::Claude::new(claude::Mode::Transcript)),
        }
    }
}

#[derive(Debug, Default)]
struct Declared {
    task: Option<String>,
    role: Option<String>,
    round: Option<u64>,
    version: Option<String>,
    model: Option<String>,
    started: Option<i64>,
    ended: Option<i64>,
    interventions: Option<u64>,
}

#[derive(Debug)]
struct Options {
    format: Format,
    input: PathBuf,
    declared: Declared,
    inputs: Option<(PathBuf, PathBuf)>,
    max_line: usize,
    max_records: u64,
}

enum Command {
    Help,
    Summarize(Box<Options>),
    Aggregate(Vec<PathBuf>),
}

fn set<T>(slot: &mut Option<T>, value: T, name: &str) -> Result<(), String> {
    if slot.replace(value).is_some() {
        return Err(format!("opção repetida: {name}"));
    }
    Ok(())
}

fn label_arg(value: &str, name: &str) -> Result<String, String> {
    label(value).ok_or_else(|| format!("{name}: use até 128 caracteres de [A-Za-z0-9._:/@+-<>[]]"))
}

fn number_arg(value: &str, name: &str) -> Result<u64, String> {
    if value.is_empty() || !value.bytes().all(|b| b.is_ascii_digit()) {
        return Err(format!("{name}: inteiro não negativo esperado"));
    }
    value
        .parse()
        .map_err(|_| format!("{name}: fora do intervalo"))
}

fn time_arg(value: &str, name: &str) -> Result<i64, String> {
    time::parse_rfc3339(value).ok_or_else(|| format!("{name}: carimbo RFC 3339 com fuso esperado"))
}

fn parse_summarize(args: impl Iterator<Item = OsString>) -> Result<Command, String> {
    let mut args = args;
    let (mut format, mut input, mut list, mut root) = (None, None, None, None);
    let (mut max_line, mut max_records) = (None, None);
    let mut declared = Declared::default();
    while let Some(flag) = args.next() {
        let name = flag.to_str().ok_or("opção não UTF-8")?.to_owned();
        if name == "--help" || name == "-h" {
            return Ok(Command::Help);
        }
        let raw = args
            .next()
            .filter(|v| !v.is_empty())
            .ok_or_else(|| format!("valor ausente para {name}"))?;
        let path = PathBuf::from(&raw);
        let value = raw.to_str().map(str::to_owned);
        let text = || {
            value
                .clone()
                .ok_or_else(|| format!("{name}: valor não UTF-8"))
        };
        match name.as_str() {
            "--format" => {
                let parsed = Format::parse(&text()?).ok_or("--format desconhecido")?;
                set(&mut format, parsed, &name)?;
            }
            "--input" => set(&mut input, path, &name)?,
            "--inputs" => set(&mut list, path, &name)?,
            "--root" => set(&mut root, path, &name)?,
            "--task" => set(&mut declared.task, label_arg(&text()?, &name)?, &name)?,
            "--role" => set(&mut declared.role, label_arg(&text()?, &name)?, &name)?,
            "--round" => set(&mut declared.round, number_arg(&text()?, &name)?, &name)?,
            "--agent-version" => set(&mut declared.version, label_arg(&text()?, &name)?, &name)?,
            "--model" => set(&mut declared.model, label_arg(&text()?, &name)?, &name)?,
            "--started-at" => set(&mut declared.started, time_arg(&text()?, &name)?, &name)?,
            "--ended-at" => set(&mut declared.ended, time_arg(&text()?, &name)?, &name)?,
            "--interventions" => set(
                &mut declared.interventions,
                number_arg(&text()?, &name)?,
                &name,
            )?,
            "--max-line-bytes" => {
                let n = number_arg(&text()?, &name)?;
                let n = usize::try_from(n)
                    .ok()
                    .filter(|n| (1..=MAX_LINE_CEILING).contains(n))
                    .ok_or("--max-line-bytes fora de 1..=268435456")?;
                set(&mut max_line, n, &name)?;
            }
            "--max-records" => {
                let n = number_arg(&text()?, &name)?;
                if n == 0 {
                    return Err("--max-records deve ser positivo".to_owned());
                }
                set(&mut max_records, n, &name)?;
            }
            _ => return Err(format!("opção desconhecida: {name}")),
        }
    }
    let inputs = match (list, root) {
        (Some(list), Some(root)) => Some((list, root)),
        (None, None) => None,
        _ => return Err("--inputs e --root são usados juntos".to_owned()),
    };
    Ok(Command::Summarize(Box::new(Options {
        format: format.ok_or("--format ausente")?,
        input: input.ok_or("--input ausente")?,
        declared,
        inputs,
        max_line: max_line.unwrap_or(DEFAULT_MAX_LINE),
        max_records: max_records.unwrap_or(DEFAULT_MAX_RECORDS),
    })))
}

fn parse_args(args: Vec<OsString>) -> Result<Command, String> {
    let mut args = args.into_iter();
    match args.next().as_ref().and_then(|a| a.to_str()) {
        Some("summarize") => parse_summarize(args),
        Some("aggregate") => {
            let files: Vec<PathBuf> = args.map(PathBuf::from).collect();
            if files
                .iter()
                .any(|f| f.as_os_str() == "--help" || f.as_os_str() == "-h")
            {
                return Ok(Command::Help);
            }
            if files.is_empty() {
                return Err("aggregate exige ao menos um resumo".to_owned());
            }
            Ok(Command::Aggregate(files))
        }
        Some("--help" | "-h") => Ok(Command::Help),
        Some(_) => Err("subcomando desconhecido".to_owned()),
        None => Err("subcomando ausente".to_owned()),
    }
}

/// Executa a CLI sobre argumentos já separados (sem o nome do programa).
#[must_use]
pub fn run(args: Vec<OsString>) -> Outcome {
    let result = match parse_args(args) {
        Ok(Command::Help) => {
            return Outcome {
                stdout: USAGE.to_owned(),
                exit_code: 0,
            };
        }
        Ok(Command::Summarize(options)) => summarize(&options),
        Ok(Command::Aggregate(files)) => aggregate_files(&files),
        Err(detail) => Err(("uso-invalido", detail)),
    };
    match result {
        Ok((out, degraded)) => Outcome {
            stdout: out.render(),
            exit_code: u8::from(degraded),
        },
        Err((code, detail)) => Outcome {
            stdout: Out::obj([
                ("esquema", Out::str(SCHEMA)),
                ("estado", Out::str("erro")),
                ("codigo", Out::str(code)),
                ("detalhe", Out::Str(detail)),
            ])
            .render(),
            exit_code: 2,
        },
    }
}

type Failure = (&'static str, String);

fn io_kind(error: &std::io::Error) -> String {
    format!("{:?}", error.kind())
}

fn aggregate_files(files: &[PathBuf]) -> Result<(Out, bool), Failure> {
    let mut contents = Vec::new();
    for (index, file) in files.iter().enumerate() {
        if inputs::names_auditor_kit(file) {
            return Err((
                "entrada-vedada",
                format!("resumo {}: caminho vedado (POL-11)", index + 1),
            ));
        }
        let meta = fs::symlink_metadata(file).map_err(|e| ("resumo-ilegivel", io_kind(&e)))?;
        if !meta.is_file() {
            return Err((
                "resumo-invalido",
                format!("resumo {}: não é arquivo regular", index + 1),
            ));
        }
        let mut bytes = Vec::new();
        File::open(file)
            .and_then(|f| f.take(MAX_SUMMARY_BYTES + 1).read_to_end(&mut bytes))
            .map_err(|e| ("resumo-ilegivel", io_kind(&e)))?;
        if bytes.len() as u64 > MAX_SUMMARY_BYTES {
            return Err((
                "resumo-invalido",
                format!("resumo {}: acima de 64 MiB", index + 1),
            ));
        }
        contents.push(bytes);
    }
    aggregate::aggregate(&contents).map_err(|detail| ("resumo-invalido", detail))
}

/// Abre a fonte recusando, antes de qualquer E/S, caminho que nomeia o kit do auditor
/// e, depois, link simbólico ou arquivo não regular.
fn open_source(path: &Path) -> Result<File, Failure> {
    if inputs::names_auditor_kit(path) {
        return Err(("entrada-vedada", "caminho vedado (POL-11)".to_owned()));
    }
    let meta = fs::symlink_metadata(path).map_err(|e| ("entrada-ilegivel", io_kind(&e)))?;
    if meta.file_type().is_symlink() {
        return Err(("entrada-invalida", "link simbólico não é aceito".to_owned()));
    }
    if !meta.is_file() {
        return Err(("entrada-invalida", "não é arquivo regular".to_owned()));
    }
    File::open(path).map_err(|e| ("entrada-ilegivel", io_kind(&e)))
}

#[derive(Debug, Default)]
struct Clock {
    first: Option<i64>,
    last: Option<i64>,
}

impl Clock {
    fn push(&mut self, millis: i64) {
        self.first = Some(self.first.map_or(millis, |f| f.min(millis)));
        self.last = Some(self.last.map_or(millis, |l| l.max(millis)));
    }
}

/// Lê a fonte inteira; devolve contadores, relógio, fatos e identidade.
fn read_source(options: &Options) -> Result<(Ctx, Clock, Facts, reader::SourceIdentity), Failure> {
    let file = open_source(&options.input)?;
    let mut reader = JsonlReader::new(BufReader::with_capacity(64 * 1024, file), options.max_line);
    let mut adapter = options.format.adapter();
    let mut ctx = Ctx::default();
    let mut clock = Clock::default();
    while let Some(item) = reader
        .next_item()
        .map_err(|e| ("entrada-ilegivel", io_kind(&e)))?
    {
        let (number, bytes, terminated) = match item {
            Item::Oversized { number, length } => {
                ctx.oversized += 1;
                ctx.diagnose(
                    number,
                    "linha-excessiva",
                    format!("{length} bytes acima do limite; descartada"),
                );
                continue;
            }
            Item::Line {
                number,
                bytes,
                terminated,
            } => (number, bytes, terminated),
        };
        if bytes.iter().all(u8::is_ascii_whitespace) {
            ctx.blank += 1;
            continue;
        }
        let parsed = std::str::from_utf8(&bytes)
            .map_err(|_| "utf8-invalido")
            .and_then(|text| json::parse(text).map_err(json::ParseError::code));
        let record = match parsed {
            Ok(record @ Value::Object(_)) => record,
            Ok(_) => {
                ctx.incomplete(number, "registro-nao-objeto", "linha JSON que não é objeto");
                continue;
            }
            Err(code) if !terminated => {
                ctx.truncated += 1;
                ctx.diagnose(
                    number,
                    "registro-truncado",
                    format!("última linha sem \\n e inválida ({code})"),
                );
                continue;
            }
            Err(code) => {
                ctx.invalid_json += 1;
                ctx.diagnose(number, code, "linha não é JSON válido");
                continue;
            }
        };
        ctx.parsed += 1;
        if ctx.parsed > options.max_records {
            return Err((
                "limite-de-registros",
                format!("mais de {} registros válidos", options.max_records),
            ));
        }
        if let Some(stamp) = record.get("timestamp") {
            match stamp.as_str().and_then(time::parse_rfc3339) {
                Some(millis) => clock.push(millis),
                None => ctx.incomplete(
                    number,
                    "carimbo-invalido",
                    "timestamp não é RFC 3339 com fuso",
                ),
            }
        }
        let Some(kind) = record.get("type").and_then(Value::as_str) else {
            ctx.incomplete(number, "registro-sem-tipo", "objeto sem campo type textual");
            continue;
        };
        ctx.note_type(kind);
        let digest = sha256::digest(&bytes);
        adapter.observe(&mut ctx, number, kind, &record, &digest);
    }
    if ctx.parsed == 0 {
        ctx.incomplete(
            0,
            "fonte-sem-registros",
            "nenhum registro JSON válido na fonte",
        );
    }
    let facts = adapter.finish(&mut ctx);
    Ok((ctx, clock, facts, reader.finish()))
}

/// Valor observado prevalece; declarado só preenche lacuna. Divergência é diagnosticada.
fn merge_declared<T: PartialEq + Clone>(
    ctx: &mut Ctx,
    observed: Metric<T>,
    declared: Option<T>,
    flag: &str,
    contains: impl Fn(&T, &T) -> bool,
) -> Metric<T> {
    match (observed, declared) {
        (Metric::Unavailable { .. }, Some(value)) => {
            Metric::available(value, format!("declarado pelo operador ({flag})"))
        }
        (observed @ Metric::Available { .. }, Some(value)) => {
            if observed.value().is_some_and(|o| !contains(o, &value)) {
                ctx.diagnose(
                    0,
                    "declarado-divergente",
                    format!("{flag} difere do observado; mantido o observado"),
                );
            }
            observed
        }
        (observed, None) => observed,
    }
}

fn declared_identity<T>(value: Option<T>, flag: &str) -> Metric<T> {
    value.map_or_else(
        || Metric::unavailable(format!("não declarado ({flag})")),
        |v| Metric::available(v, format!("declarado pelo operador ({flag})")),
    )
}

fn time_metric(
    observed: Option<i64>,
    declared: Option<i64>,
    ctx: &mut Ctx,
    field: &str,
    flag: &str,
) -> Metric<i64> {
    let observed = observed.map_or_else(
        || Metric::unavailable("nenhum carimbo de tempo nos registros"),
        |m| Metric::available(m, format!("{field} dos campos timestamp")),
    );
    merge_declared(ctx, observed, declared, flag, |a, b| a == b)
}

/// Início, fim e duração de relógio de parede (observado ou declarado).
fn timing(
    ctx: &mut Ctx,
    clock: &Clock,
    declared: &Declared,
) -> (Metric<i64>, Metric<i64>, Metric<u64>) {
    let start = time_metric(clock.first, declared.started, ctx, "mínimo", "--started-at");
    let end = time_metric(clock.last, declared.ended, ctx, "máximo", "--ended-at");
    let duration = match (start.value(), end.value()) {
        (Some(s), Some(e)) if e >= s => Metric::available(
            u64::try_from(e - s).unwrap_or(u64::MAX),
            "fim − início (relógio de parede, inclui espera)",
        ),
        (Some(_), Some(_)) => {
            ctx.conflict(0, "tempo-invertido", "fim anterior ao início");
            Metric::unavailable("fim anterior ao início")
        }
        _ => Metric::unavailable("início ou fim indisponível"),
    };
    (start, end, duration)
}

fn summarize(options: &Options) -> Result<(Out, bool), Failure> {
    let (mut ctx, clock, facts, source) = read_source(options)?;
    let declared = &options.declared;
    let (start, end, duration) = timing(&mut ctx, &clock, declared);
    let versions = merge_declared(
        &mut ctx,
        facts.versions.clone(),
        declared.version.clone().map(|v| vec![v]),
        "--agent-version",
        |o, d| d.iter().all(|v| o.contains(v)),
    );
    let models = merge_declared(
        &mut ctx,
        facts.models.clone(),
        declared.model.clone().map(|m| vec![m]),
        "--model",
        |o, d| d.iter().all(|m| o.contains(m)),
    );
    let interventions = merge_declared(
        &mut ctx,
        facts.interventions.clone(),
        declared.interventions,
        "--interventions",
        |a, b| a == b,
    );
    let manifest = match &options.inputs {
        None => None,
        Some((list, root)) => Some(build_manifest(list, root)?),
    };
    let manifest_problems = manifest.as_ref().map_or(0, |m| m.problems);
    let degraded = ctx.degraded() || manifest_problems > 0;
    let time_out = |m: &Metric<i64>| m.render(|v| Out::Str(time::format_utc(*v)));
    let (diagnostics, omitted) = ctx.diagnostics_out();
    let out = Out::obj([
        ("esquema", Out::str(SCHEMA)),
        (
            "estado",
            Out::str(if degraded { "degradado" } else { "ok" }),
        ),
        (
            "identidade",
            Out::obj([
                (
                    "tarefa",
                    declared_identity(declared.task.clone(), "--task").out(),
                ),
                (
                    "papel",
                    declared_identity(declared.role.clone(), "--role").out(),
                ),
                ("rodada", declared_identity(declared.round, "--round").out()),
                ("agente", Out::str(facts.agent)),
                ("versao_agente", versions.out()),
                ("modelos", models.out()),
                ("sessoes", facts.sessions.out()),
            ]),
        ),
        (
            "fonte",
            Out::obj([
                ("formato", Out::str(options.format.name())),
                ("sha256", Out::str(source.sha256.as_str())),
                ("bytes", Out::Int(source.bytes)),
                ("linhas", Out::Int(source.lines)),
                ("contrato", Out::str(facts.contract)),
            ]),
        ),
        ("registros", records_out(&ctx)),
        (
            "tempo",
            Out::obj([
                ("inicio", time_out(&start)),
                ("fim", time_out(&end)),
                ("duracao_ms", duration.out()),
                ("duracao_fornecedor_ms", facts.vendor_duration_ms.out()),
                (
                    "duracao_api_fornecedor_ms",
                    facts.vendor_api_duration_ms.out(),
                ),
            ]),
        ),
        ("tokens", tokens_out(&facts)),
        ("atividade", activity_out(&facts)),
        ("resultado", facts.outcome.out()),
        ("intervencoes_humanas", interventions.out()),
        (
            "manifesto_inputs",
            manifest.map_or_else(
                || Metric::<u64>::unavailable("não solicitado (--inputs ausente)").out(),
                |m| m.out,
            ),
        ),
        ("diagnosticos", diagnostics),
        ("diagnosticos_omitidos", Out::Int(omitted)),
    ]);
    Ok((out, degraded))
}

fn counts(map: &std::collections::BTreeMap<String, u64>) -> Out {
    Out::Obj(map.iter().map(|(k, v)| (k.clone(), Out::Int(*v))).collect())
}

fn records_out(ctx: &Ctx) -> Out {
    Out::obj([
        ("validos", Out::Int(ctx.parsed)),
        ("vazios", Out::Int(ctx.blank)),
        ("json_invalido", Out::Int(ctx.invalid_json)),
        ("excessivos", Out::Int(ctx.oversized)),
        ("truncados", Out::Int(ctx.truncated)),
        ("duplicados", Out::Int(ctx.duplicates)),
        ("conflitantes", Out::Int(ctx.conflicts)),
        ("incompletos", Out::Int(ctx.incomplete)),
        ("ignorados", Out::Int(ctx.ignored)),
        ("por_tipo", counts(&ctx.by_type)),
    ])
}

fn tokens_out(facts: &Facts) -> Out {
    let normalized = facts
        .tokens
        .fields()
        .iter()
        .map(|(k, m)| ((*k).to_owned(), m.out()))
        .collect();
    Out::obj([
        (
            "nativo",
            Out::obj([
                ("contrato", Out::str(facts.native_contract)),
                ("campos", facts.native_out()),
            ]),
        ),
        ("normalizado", Out::Obj(normalized)),
    ])
}

fn activity_out(facts: &Facts) -> Out {
    Out::obj([
        ("turnos_externos", facts.external_turns.out()),
        ("requisicoes_internas", facts.internal_requests.out()),
        ("chamadas_ferramentas", facts.tool_calls.out()),
        ("ferramentas_por_tipo", counts(&facts.tools_by_kind)),
        ("compactacoes", facts.compactions.out()),
        ("pico_contexto_tokens", facts.context_peak.out()),
        ("janela_contexto_tokens", facts.context_window.out()),
    ])
}

fn build_manifest(list: &Path, root: &Path) -> Result<inputs::Manifest, Failure> {
    if inputs::names_auditor_kit(list) || inputs::names_auditor_kit(root) {
        return Err(("entrada-vedada", "lista ou raiz vedada (POL-11)".to_owned()));
    }
    match fs::symlink_metadata(root) {
        Ok(meta) if meta.is_dir() => {}
        Ok(_) => return Err(("raiz-invalida", "não é diretório".to_owned())),
        Err(e) => return Err(("raiz-invalida", io_kind(&e))),
    }
    let mut text = String::new();
    open_source(list)?
        .take(MAX_SUMMARY_BYTES)
        .read_to_string(&mut text)
        .map_err(|e| ("lista-ilegivel", io_kind(&e)))?;
    Ok(inputs::build(root, &text))
}
