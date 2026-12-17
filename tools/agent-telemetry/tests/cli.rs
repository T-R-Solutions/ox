//! Testes de integração do candidato O-5 sobre fixtures sintéticas dos dois fornecedores.
//!
//! Oráculos: valores esperados calculados à mão a partir das fixtures, segundo o
//! contrato de cada fornecedor (comentado em cada teste), nunca a partir da saída.

use std::ffi::OsString;
use std::fs;
use std::path::{Path, PathBuf};
use std::process::Command;
use std::sync::atomic::{AtomicU64, Ordering};

use ox_agent_telemetry::json::{Value, parse};
use ox_agent_telemetry::run;

const SECRET: &str = "SEGREDO-NAO-COPIAR";

fn fixture(name: &str) -> PathBuf {
    Path::new(env!("CARGO_MANIFEST_DIR"))
        .join("tests/fixtures")
        .join(name)
}

/// Diretório temporário exclusivo, removido no `Drop`.
struct Temp(PathBuf);

impl Temp {
    fn new(tag: &str) -> Self {
        static NEXT: AtomicU64 = AtomicU64::new(0);
        let n = NEXT.fetch_add(1, Ordering::Relaxed);
        let dir = std::env::temp_dir().join(format!("ox-at-{}-{tag}-{n}", std::process::id()));
        let _ = fs::remove_dir_all(&dir);
        fs::create_dir_all(&dir).unwrap();
        Self(dir)
    }

    fn write(&self, name: &str, data: &[u8]) -> PathBuf {
        let path = self.0.join(name);
        if let Some(parent) = path.parent() {
            fs::create_dir_all(parent).unwrap();
        }
        fs::write(&path, data).unwrap();
        path
    }
}

impl Drop for Temp {
    fn drop(&mut self) {
        restore_permissions(&self.0);
        let _ = fs::remove_dir_all(&self.0);
    }
}

fn restore_permissions(dir: &Path) {
    use std::os::unix::fs::PermissionsExt;
    let _ = fs::set_permissions(dir, fs::Permissions::from_mode(0o755));
    if let Ok(entries) = fs::read_dir(dir) {
        for entry in entries.flatten() {
            if entry.file_type().is_ok_and(|t| t.is_dir()) {
                restore_permissions(&entry.path());
            }
        }
    }
}

struct Run {
    json: Value,
    text: String,
    exit: u8,
}

fn exec(args: &[&str]) -> Run {
    let outcome = run(args.iter().map(OsString::from).collect());
    let json = parse(&outcome.stdout).expect("saída deve ser JSON válido");
    Run {
        json,
        text: outcome.stdout,
        exit: outcome.exit_code,
    }
}

fn summarize(format: &str, input: &Path, extra: &[&str]) -> Run {
    let input = input.to_str().unwrap();
    let mut args = vec!["summarize", "--format", format, "--input", input];
    args.extend_from_slice(extra);
    exec(&args)
}

fn node<'a>(value: &'a Value, path: &str) -> &'a Value {
    value
        .path(&path.split('.').collect::<Vec<_>>())
        .unwrap_or_else(|| panic!("caminho ausente: {path}"))
}

/// Valor de métrica AVAILABLE.
fn avail(run: &Run, path: &str) -> u64 {
    let metric = node(&run.json, path);
    assert_eq!(
        metric.get("estado").and_then(Value::as_str),
        Some("AVAILABLE"),
        "{path}: {}",
        run.text
    );
    metric.get("valor").and_then(Value::as_u64).unwrap()
}

fn avail_text(run: &Run, path: &str) -> String {
    let metric = node(&run.json, path);
    assert_eq!(
        metric.get("estado").and_then(Value::as_str),
        Some("AVAILABLE"),
        "{path}"
    );
    metric
        .get("valor")
        .and_then(Value::as_str)
        .unwrap()
        .to_owned()
}

fn avail_list(run: &Run, path: &str) -> Vec<String> {
    let metric = node(&run.json, path);
    assert_eq!(
        metric.get("estado").and_then(Value::as_str),
        Some("AVAILABLE"),
        "{path}"
    );
    metric
        .get("valor")
        .and_then(Value::as_array)
        .unwrap()
        .iter()
        .map(|v| v.as_str().unwrap().to_owned())
        .collect()
}

/// Métrica UNAVAILABLE com causa não vazia e sem valor (nunca zero).
fn unavail(run: &Run, path: &str) {
    let metric = node(&run.json, path);
    assert_eq!(
        metric.get("estado").and_then(Value::as_str),
        Some("UNAVAILABLE"),
        "{path}: {}",
        run.text
    );
    assert!(metric.get("valor").is_none(), "{path}");
    let cause = metric.get("causa").and_then(Value::as_str).unwrap();
    assert_ne!(cause, "", "{path}");
}

fn count(run: &Run, path: &str) -> u64 {
    node(&run.json, path).as_u64().unwrap()
}

fn state(run: &Run) -> &str {
    node(&run.json, "estado").as_str().unwrap()
}

fn codes(run: &Run) -> Vec<String> {
    node(&run.json, "diagnosticos")
        .as_array()
        .unwrap()
        .iter()
        .map(|d| d.get("codigo").and_then(Value::as_str).unwrap().to_owned())
        .collect()
}

fn lines(rows: &[&str]) -> Vec<u8> {
    let mut data = rows.join("\n").into_bytes();
    data.push(b'\n');
    data
}

// ---------- agregação por formato (fixtures representativas) ----------

#[test]
fn codex_exec_representativo() {
    let r = summarize("codex-exec", &fixture("codex-exec.jsonl"), &[]);
    assert_eq!((r.exit, state(&r)), (0, "ok"), "{}", r.text);
    // OpenAI: cached ⊂ input; total = input + output.
    assert_eq!(avail(&r, "tokens.normalizado.entrada_total"), 24_000);
    assert_eq!(avail(&r, "tokens.normalizado.cache_leitura"), 20_000);
    assert_eq!(avail(&r, "tokens.normalizado.entrada_sem_cache"), 4_000);
    assert_eq!(avail(&r, "tokens.normalizado.saida_total"), 1_500);
    assert_eq!(avail(&r, "tokens.normalizado.total"), 25_500);
    unavail(&r, "tokens.normalizado.raciocinio");
    unavail(&r, "tokens.normalizado.cache_escrita");
    assert_eq!(
        avail(&r, "tokens.nativo.campos.cached_input_tokens"),
        20_000
    );
    unavail(&r, "tokens.nativo.campos.reasoning_output_tokens");
    assert_eq!(avail(&r, "atividade.turnos_externos"), 1);
    // command_execution, todo_list, file_change e mcp_tool_call; reasoning e
    // agent_message não são ferramenta; todo_list com started/updated/completed conta 1.
    assert_eq!(avail(&r, "atividade.chamadas_ferramentas"), 4);
    assert_eq!(count(&r, "atividade.ferramentas_por_tipo.todo_list"), 1);
    unavail(&r, "atividade.requisicoes_internas");
    unavail(&r, "atividade.compactacoes");
    unavail(&r, "atividade.pico_contexto_tokens");
    unavail(&r, "tempo.inicio");
    unavail(&r, "tempo.duracao_ms");
    unavail(&r, "identidade.modelos");
    unavail(&r, "intervencoes_humanas");
    assert_eq!(avail_text(&r, "resultado"), "concluido");
    assert_eq!(
        avail_list(&r, "identidade.sessoes"),
        ["0199a0b1-0000-7000-8000-000000000001"]
    );
    assert_eq!(
        node(&r.json, "identidade.agente").as_str(),
        Some("codex-cli")
    );
    assert_eq!(count(&r, "registros.validos"), 13);
}

#[test]
fn codex_exec_snapshots_cumulativos_nao_sao_somados() {
    let r = summarize("codex-exec", &fixture("codex-exec-cumulativo.jsonl"), &[]);
    assert_eq!(r.exit, 0, "{}", r.text);
    // Último snapshot cumulativo: 25.000, não 10.000 + 25.000.
    assert_eq!(avail(&r, "tokens.normalizado.entrada_total"), 25_000);
    assert_eq!(avail(&r, "tokens.normalizado.saida_total"), 1_200);
    // Raciocínio é subconjunto da saída: o total não o soma de novo.
    assert_eq!(avail(&r, "tokens.normalizado.raciocinio"), 450);
    assert_eq!(avail(&r, "tokens.normalizado.total"), 26_200);
    assert_eq!(avail(&r, "atividade.turnos_externos"), 3);
    assert_eq!(avail_text(&r, "resultado"), "concluido");
}

#[test]
fn codex_rollout_representativo() {
    let r = summarize("codex-rollout", &fixture("codex-rollout.jsonl"), &[]);
    assert_eq!((r.exit, state(&r)), (0, "ok"), "{}", r.text);
    assert_eq!(avail(&r, "tokens.normalizado.entrada_total"), 41_000);
    assert_eq!(avail(&r, "tokens.normalizado.cache_leitura"), 33_000);
    assert_eq!(avail(&r, "tokens.normalizado.entrada_sem_cache"), 8_000);
    assert_eq!(avail(&r, "tokens.normalizado.saida_total"), 2_600);
    assert_eq!(avail(&r, "tokens.normalizado.raciocinio"), 1_100);
    assert_eq!(avail(&r, "tokens.normalizado.total"), 43_600);
    assert_eq!(avail(&r, "tokens.nativo.campos.total_tokens"), 43_600);
    // Pico = maior prompt de uma requisição (last_token_usage), não o acumulado.
    assert_eq!(avail(&r, "atividade.pico_contexto_tokens"), 18_000);
    assert_eq!(avail(&r, "atividade.janela_contexto_tokens"), 272_000);
    assert_eq!(avail(&r, "atividade.turnos_externos"), 2);
    assert_eq!(avail(&r, "intervencoes_humanas"), 1);
    // compacted + context_compacted da mesma compactação contam 1.
    assert_eq!(avail(&r, "atividade.compactacoes"), 1);
    assert_eq!(avail(&r, "atividade.chamadas_ferramentas"), 2);
    assert_eq!(count(&r, "atividade.ferramentas_por_tipo.apply_patch"), 1);
    unavail(&r, "atividade.requisicoes_internas");
    assert_eq!(avail_text(&r, "tempo.inicio"), "2026-12-14T10:00:00.000Z");
    assert_eq!(avail_text(&r, "tempo.fim"), "2026-12-14T10:02:31.000Z");
    assert_eq!(avail(&r, "tempo.duracao_ms"), 151_000);
    assert_eq!(avail_list(&r, "identidade.modelos"), ["gpt-5-codex"]);
    assert_eq!(avail_list(&r, "identidade.versao_agente"), ["0.172.0"]);
    assert_eq!(avail_text(&r, "resultado"), "concluido");
}

#[test]
fn claude_stream_deduplica_message_id_e_separa_cache() {
    let r = summarize("claude-stream", &fixture("claude-stream.jsonl"), &[]);
    assert_eq!((r.exit, state(&r)), (0, "ok"), "{}", r.text);
    // msg_01 ocupa duas linhas com o mesmo uso: contado uma vez (saída final 150).
    assert_eq!(avail(&r, "atividade.requisicoes_internas"), 4);
    assert_eq!(
        avail(&r, "tokens.normalizado.entrada_sem_cache"),
        5 + 3 + 10 + 2
    );
    assert_eq!(
        avail(&r, "tokens.normalizado.cache_escrita"),
        1_000 + 200 + 5_000
    );
    assert_eq!(
        avail(&r, "tokens.normalizado.cache_leitura"),
        20_000 + 21_000 + 22_000
    );
    assert_eq!(avail(&r, "tokens.normalizado.entrada_total"), 69_220);
    assert_eq!(
        avail(&r, "tokens.normalizado.saida_total"),
        150 + 80 + 40 + 60
    );
    assert_eq!(avail(&r, "tokens.normalizado.total"), 69_550);
    unavail(&r, "tokens.normalizado.raciocinio");
    // msg_03 não traz cache_creation detalhado: o detalhamento fica indisponível.
    unavail(
        &r,
        "tokens.nativo.campos.cache_creation/ephemeral_1h_input_tokens",
    );
    assert_eq!(avail(&r, "tokens.nativo.campos.result/num_turns"), 4);
    let cost = node(&r.json, "tokens.nativo.campos.result/total_cost_usd");
    assert_eq!(
        cost.get("valor").and_then(Value::as_number_lexeme),
        Some("0.1234")
    );
    // Pico só da cadeia principal: 2 + 0 + 22.000 (subagente com 5.010 fica fora).
    assert_eq!(avail(&r, "atividade.pico_contexto_tokens"), 22_002);
    assert_eq!(avail(&r, "atividade.chamadas_ferramentas"), 4);
    assert_eq!(avail(&r, "atividade.compactacoes"), 1);
    assert_eq!(avail(&r, "atividade.turnos_externos"), 1);
    assert_eq!(avail(&r, "tempo.duracao_fornecedor_ms"), 45_000);
    assert_eq!(avail(&r, "tempo.duracao_api_fornecedor_ms"), 30_000);
    unavail(&r, "tempo.duracao_ms");
    unavail(&r, "intervencoes_humanas");
    unavail(&r, "atividade.janela_contexto_tokens");
    assert_eq!(avail_text(&r, "resultado"), "success");
    assert_eq!(
        avail_list(&r, "identidade.modelos"),
        ["claude-haiku-5-5", "claude-opus-5-5"]
    );
    assert_eq!(avail_list(&r, "identidade.versao_agente"), ["2.1.345"]);
    assert_eq!(
        node(&r.json, "identidade.agente").as_str(),
        Some("claude-code")
    );
}

#[test]
fn claude_transcript_representativo() {
    let r = summarize(
        "claude-transcript",
        &fixture("claude-transcript.jsonl"),
        &[],
    );
    assert_eq!((r.exit, state(&r)), (0, "ok"), "{}", r.text);
    // A, B, C e D; a mensagem <synthetic> não é requisição.
    assert_eq!(avail(&r, "atividade.requisicoes_internas"), 4);
    assert_eq!(avail(&r, "tokens.normalizado.entrada_sem_cache"), 16);
    assert_eq!(avail(&r, "tokens.normalizado.cache_escrita"), 20_500);
    assert_eq!(avail(&r, "tokens.normalizado.cache_leitura"), 32_000);
    assert_eq!(avail(&r, "tokens.normalizado.entrada_total"), 52_516);
    assert_eq!(avail(&r, "tokens.normalizado.saida_total"), 470);
    assert_eq!(avail(&r, "tokens.normalizado.total"), 52_986);
    assert_eq!(avail(&r, "atividade.pico_contexto_tokens"), 20_502);
    // Humanas: pedido inicial e ajuste; isMeta, tool_result e resumo de compactação não.
    assert_eq!(avail(&r, "atividade.turnos_externos"), 2);
    assert_eq!(avail(&r, "intervencoes_humanas"), 1);
    assert_eq!(avail(&r, "atividade.compactacoes"), 1);
    assert_eq!(avail(&r, "atividade.chamadas_ferramentas"), 3);
    assert_eq!(avail_text(&r, "tempo.inicio"), "2026-12-14T12:00:00.000Z");
    assert_eq!(avail(&r, "tempo.duracao_ms"), 220_000);
    unavail(&r, "resultado");
    unavail(&r, "tempo.duracao_fornecedor_ms");
    assert_eq!(
        avail_list(&r, "identidade.modelos"),
        ["claude-haiku-5-5", "claude-opus-5-5"]
    );
    assert_eq!(count(&r, "registros.ignorados"), 2);
}

// ---------- privacidade, determinismo e preservação ----------

#[test]
fn saida_nao_copia_conteudo_nem_caminho() {
    for (format, name) in [
        ("codex-exec", "codex-exec.jsonl"),
        ("codex-exec", "codex-exec-cumulativo.jsonl"),
        ("codex-rollout", "codex-rollout.jsonl"),
        ("claude-stream", "claude-stream.jsonl"),
        ("claude-transcript", "claude-transcript.jsonl"),
    ] {
        let path = fixture(name);
        assert!(fs::read_to_string(&path).unwrap().contains(SECRET));
        let r = summarize(format, &path, &[]);
        assert!(!r.text.contains(SECRET), "{name}");
        assert!(!r.text.contains(env!("CARGO_MANIFEST_DIR")), "{name}");
        assert!(!r.text.contains("/caminho"), "{name}");
    }
}

#[test]
fn saida_deterministica_independe_do_local_e_preserva_original() {
    let temp = Temp::new("det");
    let original = fixture("claude-transcript.jsonl");
    let before = fs::read(&original).unwrap();
    let copy = temp.write("outro/nome.jsonl", &before);
    let a = summarize(
        "claude-transcript",
        &original,
        &["--task", "T", "--round", "2"],
    );
    let b = summarize(
        "claude-transcript",
        &original,
        &["--task", "T", "--round", "2"],
    );
    let c = summarize("claude-transcript", &copy, &["--task", "T", "--round", "2"]);
    assert_eq!(a.text, b.text);
    assert_eq!(a.text, c.text);
    assert_eq!(fs::read(&original).unwrap(), before);
    let digest = node(&a.json, "fonte.sha256").as_str().unwrap();
    assert_eq!(digest.len(), 64);
    assert_eq!(count(&a, "fonte.bytes"), before.len() as u64);
}

// ---------- dados ausentes ----------

#[test]
fn campos_ausentes_sao_unavailable_nunca_zero() {
    let temp = Temp::new("ausente");
    // Segunda requisição sem cache_read_input_tokens.
    let input = temp.write(
        "s.jsonl",
        &lines(&[
            r#"{"type":"assistant","message":{"id":"m1","model":"claude-opus-5-5","content":[],"usage":{"input_tokens":5,"cache_creation_input_tokens":10,"cache_read_input_tokens":100,"output_tokens":7}},"uuid":"u1"}"#,
            r#"{"type":"assistant","message":{"id":"m2","model":"claude-opus-5-5","content":[],"usage":{"input_tokens":6,"cache_creation_input_tokens":0,"output_tokens":8}},"uuid":"u2"}"#,
        ]),
    );
    let r = summarize("claude-stream", &input, &[]);
    assert_eq!(avail(&r, "tokens.normalizado.entrada_sem_cache"), 11);
    assert_eq!(avail(&r, "tokens.normalizado.cache_escrita"), 10);
    unavail(&r, "tokens.normalizado.cache_leitura");
    unavail(&r, "tokens.normalizado.entrada_total");
    unavail(&r, "tokens.normalizado.total");
    assert_eq!(avail(&r, "tokens.normalizado.saida_total"), 15);
    unavail(&r, "atividade.turnos_externos");
    unavail(&r, "resultado");
    unavail(&r, "identidade.tarefa");
    unavail(&r, "manifesto_inputs");
}

#[test]
fn fonte_vazia_e_degradada_sem_zeros() {
    let temp = Temp::new("vazia");
    for (format, data) in [
        ("codex-exec", &b""[..]),
        ("claude-transcript", &b"\n \n"[..]),
    ] {
        let input = temp.write("v.jsonl", data);
        let r = summarize(format, &input, &[]);
        assert_eq!((r.exit, state(&r)), (1, "degradado"), "{}", r.text);
        assert!(codes(&r).contains(&"fonte-sem-registros".to_owned()));
        for path in [
            "tokens.normalizado.total",
            "atividade.turnos_externos",
            "atividade.chamadas_ferramentas",
            "atividade.compactacoes",
            "resultado",
        ] {
            let metric = node(&r.json, path);
            assert_eq!(
                metric.get("estado").and_then(Value::as_str),
                Some("UNAVAILABLE"),
                "{format} {path}"
            );
        }
    }
}

// ---------- duplicatas e conflitos ----------

#[test]
fn replica_exata_nao_e_contada_duas_vezes() {
    let temp = Temp::new("dup");
    let claude = fs::read_to_string(fixture("claude-stream.jsonl")).unwrap();
    let doubled = format!("{claude}{claude}");
    let input = temp.write("c.jsonl", doubled.as_bytes());
    let r = summarize("claude-stream", &input, &[]);
    assert_eq!((r.exit, state(&r)), (0, "ok"), "{}", r.text);
    assert_eq!(count(&r, "registros.duplicados"), 12);
    assert_eq!(avail(&r, "tokens.normalizado.total"), 69_550);
    assert_eq!(avail(&r, "atividade.turnos_externos"), 1);
    assert_eq!(avail(&r, "atividade.chamadas_ferramentas"), 4);

    let rollout = fs::read_to_string(fixture("codex-rollout.jsonl")).unwrap();
    let input = temp.write("r.jsonl", format!("{rollout}{rollout}").as_bytes());
    let r = summarize("codex-rollout", &input, &[]);
    assert_eq!(count(&r, "registros.duplicados"), 16);
    assert_eq!(avail(&r, "tokens.normalizado.total"), 43_600);
    assert_eq!(avail(&r, "atividade.turnos_externos"), 2);
    assert_eq!(avail(&r, "atividade.compactacoes"), 1);
}

#[test]
fn codex_exec_replica_de_item_e_fechamento_repetido() {
    let temp = Temp::new("dupexec");
    let item = r#"{"type":"item.completed","item":{"id":"item_1","type":"command_execution","command":"ls","aggregated_output":"","exit_code":0,"status":"completed"}}"#;
    let done = r#"{"type":"turn.completed","usage":{"input_tokens":100,"cached_input_tokens":40,"output_tokens":10}}"#;
    let input = temp.write(
        "e.jsonl",
        &lines(&[r#"{"type":"turn.started"}"#, item, item, done, done]),
    );
    let r = summarize("codex-exec", &input, &[]);
    assert_eq!(count(&r, "registros.duplicados"), 1);
    assert_eq!(avail(&r, "atividade.chamadas_ferramentas"), 1);
    assert_eq!(avail(&r, "atividade.turnos_externos"), 1);
    assert_eq!(avail(&r, "tokens.normalizado.total"), 110);
    // O turn.completed sem abertura é registrado como incompleto e degrada.
    assert_eq!((r.exit, state(&r)), (1, "degradado"));
    assert!(codes(&r).contains(&"fechamento-sem-abertura".to_owned()));
}

#[test]
fn conflito_de_identidade_degrada_e_mantem_o_primeiro() {
    let temp = Temp::new("conf");
    let input = temp.write(
        "c.jsonl",
        &lines(&[
            r#"{"type":"assistant","message":{"id":"m1","model":"claude-opus-5-5","content":[],"usage":{"input_tokens":5,"cache_creation_input_tokens":0,"cache_read_input_tokens":100,"output_tokens":7}},"uuid":"u1"}"#,
            r#"{"type":"assistant","message":{"id":"m1","model":"claude-opus-5-5","content":[],"usage":{"input_tokens":9,"cache_creation_input_tokens":0,"cache_read_input_tokens":100,"output_tokens":7}},"uuid":"u1"}"#,
            r#"{"type":"assistant","message":{"id":"m1","model":"claude-opus-5-5","content":[],"usage":{"input_tokens":6,"cache_creation_input_tokens":0,"cache_read_input_tokens":100,"output_tokens":9}},"uuid":"u2"}"#,
        ]),
    );
    let r = summarize("claude-stream", &input, &[]);
    assert_eq!((r.exit, state(&r)), (1, "degradado"));
    assert_eq!(count(&r, "registros.conflitantes"), 2);
    let found = codes(&r);
    assert!(found.contains(&"evento-conflitante".to_owned()));
    assert!(found.contains(&"uso-divergente-na-requisicao".to_owned()));
    assert_eq!(avail(&r, "atividade.requisicoes_internas"), 1);
    assert_eq!(avail(&r, "tokens.normalizado.entrada_sem_cache"), 5);
    assert_eq!(avail(&r, "tokens.normalizado.saida_total"), 9);
}

#[test]
fn snapshot_nao_monotonico_torna_tokens_indisponiveis() {
    let temp = Temp::new("mono");
    let input = temp.write(
        "m.jsonl",
        &lines(&[
            r#"{"type":"turn.started"}"#,
            r#"{"type":"turn.completed","usage":{"input_tokens":500,"cached_input_tokens":100,"output_tokens":50}}"#,
            r#"{"type":"turn.started"}"#,
            r#"{"type":"turn.completed","usage":{"input_tokens":400,"cached_input_tokens":100,"output_tokens":60}}"#,
        ]),
    );
    let r = summarize("codex-exec", &input, &[]);
    assert_eq!((r.exit, state(&r)), (1, "degradado"));
    unavail(&r, "tokens.normalizado.entrada_total");
    unavail(&r, "tokens.normalizado.total");
    assert!(codes(&r).contains(&"uso-nao-monotonico".to_owned()));
}

// ---------- entradas inválidas ----------

#[test]
fn json_invalido_truncado_e_sem_tipo_sao_contados() {
    let temp = Temp::new("inval");
    let mut data = lines(&[
        r#"{"type":"turn.started"}"#,
        r#"{"type":"turn.completed","usage":{"input_tokens":10,"cached_input_tokens":0,"output_tokens":1}}"#,
        "{nao json",
        r#"{"sem":"tipo"}"#,
        "[1,2]",
        r#"{"type":"turn.started","timestamp":"ontem"}"#,
        r#"{"type":"turn.completed","usage":{"input_tokens":-1,"cached_input_tokens":0,"output_tokens":1}}"#,
    ]);
    data.extend_from_slice(br#"{"type":"turn.sta"#);
    let input = temp.write("i.jsonl", &data);
    let r = summarize("codex-exec", &input, &[]);
    assert_eq!((r.exit, state(&r)), (1, "degradado"));
    assert_eq!(count(&r, "registros.json_invalido"), 1);
    assert_eq!(count(&r, "registros.truncados"), 1);
    let found = codes(&r);
    for code in [
        "json-sintaxe",
        "registro-truncado",
        "registro-sem-tipo",
        "registro-nao-objeto",
        "carimbo-invalido",
        "campo-invalido",
        "uso-incompleto",
    ] {
        assert!(found.contains(&code.to_owned()), "{code}: {found:?}");
    }
    // O uso válido continua contado; o inválido não entra como zero.
    assert_eq!(avail(&r, "tokens.normalizado.entrada_total"), 10);
}

#[test]
fn linha_excessiva_e_descartada_sem_perder_as_demais() {
    let temp = Temp::new("grande");
    let huge = format!(
        r#"{{"type":"item.completed","item":{{"id":"x","type":"agent_message","text":"{}"}}}}"#,
        "a".repeat(4096)
    );
    let input = temp.write(
        "g.jsonl",
        &lines(&[
            r#"{"type":"turn.started"}"#,
            &huge,
            r#"{"type":"turn.completed","usage":{"input_tokens":10,"cached_input_tokens":0,"output_tokens":1}}"#,
        ]),
    );
    let r = summarize("codex-exec", &input, &["--max-line-bytes", "1024"]);
    assert_eq!((r.exit, state(&r)), (1, "degradado"));
    assert_eq!(count(&r, "registros.excessivos"), 1);
    assert_eq!(avail(&r, "atividade.turnos_externos"), 1);
    assert_eq!(avail(&r, "tokens.normalizado.total"), 11);
    let ok = summarize("codex-exec", &input, &[]);
    assert_eq!(ok.exit, 0, "{}", ok.text);
}

#[test]
fn limite_de_registros_e_erro_explicito() {
    let temp = Temp::new("limite");
    let input = temp.write("l.jsonl", &lines(&[r#"{"type":"turn.started"}"#; 5]));
    let r = summarize("codex-exec", &input, &["--max-records", "4"]);
    assert_eq!(r.exit, 2);
    assert_eq!(
        node(&r.json, "codigo").as_str(),
        Some("limite-de-registros")
    );
}

#[test]
fn entrada_arbitraria_nao_causa_panico() {
    let temp = Temp::new("fuzz");
    let mut seed: u64 = 0x9e37_79b9_7f4a_7c15;
    let alphabet = br#"{}[]":,0123456789-.eEtruefalsn\ abcxyz_type"usage"message"id"#;
    for round in 0..200 {
        let mut data = Vec::new();
        for _ in 0..(round % 50 + 1) * 8 {
            seed ^= seed << 13;
            seed ^= seed >> 7;
            seed ^= seed << 17;
            let pick = usize::try_from(seed % (alphabet.len() as u64 + 3)).unwrap();
            data.push(match pick.checked_sub(alphabet.len()) {
                Some(0) => b'\n',
                Some(1) => 0xff,
                Some(_) => 0x00,
                None => alphabet[pick],
            });
        }
        let input = temp.write("f.jsonl", &data);
        for format in [
            "codex-exec",
            "codex-rollout",
            "claude-stream",
            "claude-transcript",
        ] {
            let r = summarize(format, &input, &[]);
            assert!(r.exit <= 2);
        }
    }
}

// ---------- valores declarados ----------

#[test]
fn declarados_preenchem_lacunas_sem_sobrepor_observado() {
    let r = summarize(
        "codex-exec",
        &fixture("codex-exec.jsonl"),
        &[
            "--task",
            "TELEMETRIA-AGENTES-20261214",
            "--role",
            "verificador",
            "--round",
            "3",
            "--agent-version",
            "0.172.0",
            "--model",
            "gpt-5-codex",
            "--interventions",
            "2",
            "--started-at",
            "2026-12-14T10:00:00Z",
            "--ended-at",
            "2026-12-14T07:30:00-03:00",
        ],
    );
    assert_eq!(r.exit, 0, "{}", r.text);
    assert_eq!(
        avail_text(&r, "identidade.tarefa"),
        "TELEMETRIA-AGENTES-20261214"
    );
    assert_eq!(avail_text(&r, "identidade.papel"), "verificador");
    assert_eq!(avail(&r, "identidade.rodada"), 3);
    assert_eq!(avail_list(&r, "identidade.versao_agente"), ["0.172.0"]);
    assert_eq!(avail(&r, "intervencoes_humanas"), 2);
    assert_eq!(avail(&r, "tempo.duracao_ms"), 30 * 60 * 1000);
    let origin = node(&r.json, "intervencoes_humanas.origem")
        .as_str()
        .unwrap();
    assert!(origin.contains("declarado"));

    let r = summarize(
        "claude-stream",
        &fixture("claude-stream.jsonl"),
        &["--model", "outro-modelo"],
    );
    assert_eq!(r.exit, 0);
    assert_eq!(
        avail_list(&r, "identidade.modelos"),
        ["claude-haiku-5-5", "claude-opus-5-5"]
    );
    assert!(codes(&r).contains(&"declarado-divergente".to_owned()));
}

#[test]
fn tempo_invertido_degrada() {
    let r = summarize(
        "codex-exec",
        &fixture("codex-exec.jsonl"),
        &[
            "--started-at",
            "2026-12-14T10:00:00Z",
            "--ended-at",
            "2026-12-14T09:00:00Z",
        ],
    );
    assert_eq!(r.exit, 1);
    unavail(&r, "tempo.duracao_ms");
}

// ---------- erros de uso e E/S ----------

#[test]
fn erros_de_uso_e_es_saem_com_2() {
    let fx = fixture("codex-exec.jsonl");
    let fx = fx.to_str().unwrap();
    for args in [
        vec![],
        vec!["desconhecido"],
        vec!["summarize"],
        vec!["summarize", "--input", fx],
        vec!["summarize", "--format", "outro", "--input", fx],
        vec![
            "summarize",
            "--format",
            "codex-exec",
            "--input",
            fx,
            "--input",
            fx,
        ],
        vec![
            "summarize",
            "--format",
            "codex-exec",
            "--input",
            fx,
            "--x",
            "1",
        ],
        vec![
            "summarize",
            "--format",
            "codex-exec",
            "--input",
            fx,
            "--round",
            "-1",
        ],
        vec![
            "summarize",
            "--format",
            "codex-exec",
            "--input",
            fx,
            "--task",
            "com espaço",
        ],
        vec![
            "summarize",
            "--format",
            "codex-exec",
            "--input",
            fx,
            "--started-at",
            "ontem",
        ],
        vec![
            "summarize",
            "--format",
            "codex-exec",
            "--input",
            fx,
            "--max-line-bytes",
            "0",
        ],
        vec![
            "summarize",
            "--format",
            "codex-exec",
            "--input",
            fx,
            "--inputs",
            fx,
        ],
        vec![
            "summarize",
            "--format",
            "codex-exec",
            "--input",
            "/nao/existe.jsonl",
        ],
        vec!["summarize", "--format", "codex-exec", "--input", "/"],
        vec!["aggregate"],
        vec!["aggregate", "/nao/existe.json"],
    ] {
        let r = exec(&args);
        assert_eq!(r.exit, 2, "{args:?}: {}", r.text);
        assert_eq!(state(&r), "erro");
    }
    assert_eq!(run(vec![OsString::from("--help")]).exit_code, 0);
}

#[test]
fn caminho_do_kit_do_auditor_e_recusado_sem_acesso() {
    use std::os::unix::fs::PermissionsExt;
    let temp = Temp::new("kit");
    let kit = temp.0.join("tools/AUDITOR");
    let file = temp.write("tools/AUDITOR/x.jsonl", br#"{"type":"turn.started"}"#);
    fs::set_permissions(&kit, fs::Permissions::from_mode(0o000)).unwrap();
    let r = summarize("codex-exec", &file, &[]);
    assert_eq!(r.exit, 2);
    // Recusa lexical: não chega a tentar ler (seria "entrada-ilegivel").
    assert_eq!(node(&r.json, "codigo").as_str(), Some("entrada-vedada"));
    assert!(!r.text.contains("AUDITOR"));
    let r = exec(&["aggregate", file.to_str().unwrap()]);
    assert_eq!(node(&r.json, "codigo").as_str(), Some("entrada-vedada"));
}

#[test]
fn link_simbolico_como_fonte_e_recusado() {
    let temp = Temp::new("link");
    let link = temp.0.join("l.jsonl");
    std::os::unix::fs::symlink(fixture("codex-exec.jsonl"), &link).unwrap();
    let r = summarize("codex-exec", &link, &[]);
    assert_eq!(r.exit, 2);
    assert_eq!(node(&r.json, "codigo").as_str(), Some("entrada-invalida"));
}

// ---------- manifesto de inputs ----------

#[test]
fn manifesto_de_inputs_com_vetos_lexicais() {
    use std::os::unix::fs::PermissionsExt;
    let temp = Temp::new("manif");
    let root = temp.0.join("raiz");
    temp.write("raiz/sdd/a.md", b"alfa\n");
    temp.write("raiz/docs/b.md", b"beta\n");
    temp.write("raiz/tools/auditor/segredo.md", b"x");
    fs::set_permissions(
        root.join("tools/auditor"),
        fs::Permissions::from_mode(0o000),
    )
    .unwrap();
    std::os::unix::fs::symlink(root.join("sdd/a.md"), root.join("ligado.md")).unwrap();
    let list = temp.write(
        "lista.txt",
        b"# comentario\nsdd/a.md\ndocs/b.md\n\ntools/auditor/segredo.md\n.claude/settings.json\nfalta.md\nsdd/a.md\nligado.md\n../fora\nsdd\n",
    );
    let args = [
        "--inputs",
        list.to_str().unwrap(),
        "--root",
        root.to_str().unwrap(),
    ];
    let r = summarize("codex-exec", &fixture("codex-exec.jsonl"), &args);
    assert_eq!((r.exit, state(&r)), (1, "degradado"), "{}", r.text);
    let entries = node(&r.json, "manifesto_inputs.entradas")
        .as_array()
        .unwrap();
    let paths: Vec<&str> = entries
        .iter()
        .map(|e| e.get("caminho").unwrap().as_str().unwrap())
        .collect();
    assert_eq!(paths, ["docs/b.md", "sdd/a.md"]);
    // sha256 de "beta\n" e "alfa\n" (oráculo: sha256sum do GNU coreutils).
    let hashes: Vec<&str> = entries
        .iter()
        .map(|e| e.get("sha256").unwrap().as_str().unwrap())
        .collect();
    assert_eq!(
        hashes,
        [
            "f2c82decdd7181cf98945929a62598db7e6b477e11f6e0eb0ae97020eff151ad",
            "bbbff613b27d7f717f8e7bfce522186e0e2539efd86520ceac00ce62dab458c2",
        ]
    );
    let problems: Vec<(String, String)> = node(&r.json, "manifesto_inputs.problemas")
        .as_array()
        .unwrap()
        .iter()
        .map(|p| {
            (
                p.get("caminho").unwrap().as_str().unwrap().to_owned(),
                p.get("problema").unwrap().as_str().unwrap().to_owned(),
            )
        })
        .collect();
    let kinds: Vec<&str> = problems.iter().map(|(_, k)| k.as_str()).collect();
    for expected in [
        "origem-vedada",
        "ausente",
        "duplicado",
        "origem-com-link",
        "caminho-invalido",
        "nao-regular",
    ] {
        assert!(kinds.contains(&expected), "{expected}: {problems:?}");
    }
    assert_eq!(kinds.iter().filter(|k| **k == "origem-vedada").count(), 2);
    assert!(!r.text.contains("segredo") && !r.text.contains("settings.json"));
    let again = summarize("codex-exec", &fixture("codex-exec.jsonl"), &args);
    assert_eq!(r.text, again.text);
}

// ---------- agregação entre rodadas ----------

fn write_summary(
    temp: &Temp,
    name: &str,
    format: &str,
    fixture_name: &str,
    extra: &[&str],
) -> PathBuf {
    let r = summarize(format, &fixture(fixture_name), extra);
    temp.write(name, r.text.as_bytes())
}

#[test]
fn agregacao_soma_parcial_e_sem_dupla_contagem() {
    let temp = Temp::new("agg");
    let a = write_summary(
        &temp,
        "a.json",
        "codex-exec",
        "codex-exec.jsonl",
        &["--task", "T", "--role", "verificador", "--round", "1"],
    );
    let b = write_summary(
        &temp,
        "b.json",
        "codex-rollout",
        "codex-rollout.jsonl",
        &["--task", "T", "--role", "verificador", "--round", "2"],
    );
    let a_copy = temp.write("a-copia.json", &fs::read(&a).unwrap());
    let args = [
        a.to_str().unwrap(),
        b.to_str().unwrap(),
        a_copy.to_str().unwrap(),
    ];
    let r = exec(&["aggregate", args[0], args[1], args[2]]);
    assert_eq!((r.exit, state(&r)), (0, "ok"), "{}", r.text);
    let totals = |name: &str| node(&r.json, &format!("totais.{name}"));
    // 25.500 + 43.600; a cópia exata não é somada.
    assert_eq!(
        totals("total").get("valor").and_then(Value::as_u64),
        Some(69_100)
    );
    assert_eq!(
        totals("entrada_total")
            .get("rodadas")
            .and_then(Value::as_u64),
        Some(2)
    );
    // Raciocínio só observado no rollout: parcial, nunca completado com zero.
    let reasoning = totals("raciocinio");
    assert_eq!(
        reasoning.get("estado").and_then(Value::as_str),
        Some("PARTIAL")
    );
    assert_eq!(
        reasoning.get("valor_conhecido").and_then(Value::as_u64),
        Some(1_100)
    );
    assert_eq!(
        reasoning.get("rodadas_conhecidas").and_then(Value::as_u64),
        Some(1)
    );
    let requests = totals("requisicoes_internas");
    assert_eq!(
        requests.get("estado").and_then(Value::as_str),
        Some("UNAVAILABLE")
    );
    let peak = node(&r.json, "maximos.pico_contexto_tokens");
    assert_eq!(peak.get("estado").and_then(Value::as_str), Some("PARTIAL"));
    assert_eq!(count(&r, "diagnosticos_omitidos"), 0);
    assert!(codes(&r).contains(&"resumo-duplicado".to_owned()));
    // Ordem dos argumentos não muda a saída.
    let reversed = exec(&["aggregate", args[2], args[1], args[0]]);
    assert_eq!(r.text, reversed.text);
}

#[test]
fn agregacao_detecta_mesma_rodada_com_fontes_diferentes() {
    let temp = Temp::new("aggconf");
    let ident = ["--task", "T", "--role", "verificador", "--round", "1"];
    let a = write_summary(&temp, "a.json", "codex-exec", "codex-exec.jsonl", &ident);
    let b = write_summary(
        &temp,
        "b.json",
        "codex-exec",
        "codex-exec-cumulativo.jsonl",
        &ident,
    );
    let r = exec(&["aggregate", a.to_str().unwrap(), b.to_str().unwrap()]);
    assert_eq!((r.exit, state(&r)), (1, "degradado"), "{}", r.text);
    assert!(codes(&r).contains(&"rodada-com-fontes-diferentes".to_owned()));
}

#[test]
fn agregacao_rejeita_resumo_invalido() {
    let temp = Temp::new("agginv");
    let bad = temp.write("x.json", br#"{"esquema":"outro"}"#);
    let r = exec(&["aggregate", bad.to_str().unwrap()]);
    assert_eq!(r.exit, 2);
    assert_eq!(node(&r.json, "codigo").as_str(), Some("resumo-invalido"));
    let tampered = summarize("codex-exec", &fixture("codex-exec.jsonl"), &[])
        .text
        .replace("\"valor\": 25500", "\"valor\": \"25500\"");
    let bad = temp.write("y.json", tampered.as_bytes());
    let r = exec(&["aggregate", bad.to_str().unwrap()]);
    assert_eq!(r.exit, 2, "{}", r.text);
}

// ---------- binário ----------

#[test]
fn binario_usa_os_codigos_de_saida_documentados() {
    let bin = env!("CARGO_BIN_EXE_agent-telemetry");
    let temp = Temp::new("bin");
    let bad = temp.write("b.jsonl", b"{nao json\n");
    let status = |args: &[&str]| Command::new(bin).args(args).output().unwrap();
    let ok = status(&[
        "summarize",
        "--format",
        "codex-exec",
        "--input",
        fixture("codex-exec.jsonl").to_str().unwrap(),
    ]);
    assert_eq!(ok.status.code(), Some(0));
    assert!(parse(std::str::from_utf8(&ok.stdout).unwrap()).is_ok());
    let degraded = status(&[
        "summarize",
        "--format",
        "codex-exec",
        "--input",
        bad.to_str().unwrap(),
    ]);
    assert_eq!(degraded.status.code(), Some(1));
    let error = status(&["summarize"]);
    assert_eq!(error.status.code(), Some(2));
    assert_eq!(error.stderr, Vec::<u8>::new());
}
