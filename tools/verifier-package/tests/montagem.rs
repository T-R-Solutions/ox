//! Regressões da montagem e da lista positiva de campos e conteúdos.
//!
//! O defeito de origem: um JSON de configuração copiado inteiro levou ao verificador, num
//! campo de texto, o histórico das revisões. As fixtures são sintéticas e reproduzem a forma
//! do arquivo; nenhum arquivo do repositório é lido.

use std::fs;
use std::os::unix::fs::PermissionsExt as _;
use std::path::{Path, PathBuf};
use std::process::Command;
use std::sync::atomic::{AtomicUsize, Ordering};

use ox_verifier_package::sha256_hex;

static NEXT: AtomicUsize = AtomicUsize::new(0);

const OMITTED: &str = "[omitido do pacote do verificador]";
const CONFIG: &str = r#"{
  "reviews": {
    "static": {
      "sources": {"scripts/a.py": "00ff"},
      "policy_files": {"ruff.toml": "11ee"},
      "reason": "validate.py re-pinned after an independent review in a fresh context"
    }
  },
  "schema": 1
}
"#;
const RECORD: &str = "# TEMA-20990101 — título\n\
- Rota: Completa — motivo\n\
## 1. Prompt\n\
Pedido sintético.\n\
### 4 - Critérios de Aceitação\n\
- AC-01: alvo retorna 1 | método: teste | esperado: exit 0\n\
## 7. Execução\n\
O subagente concluiu T-01.\n";

/// Campos da configuração sem a decisão sobre `reason`.
const FIELDS: &str = "campo\tmaterial/cfg.json\tdado\t/schema\n\
campo\tmaterial/cfg.json\tdado\t/reviews/static/sources/*\n\
campo\tmaterial/cfg.json\tdado\t/reviews/static/policy_files/*\n";

const BASE: &str = "formato\tox-verifier-package/2\ntask\tTEMA-20990101\nrodada\t7\n\
entrada\tPEDIDO.md\tpedido\trecorte:sdd/tasks/TEMA-20990101.md\t-\n\
entrada\tcriterios.md\tcriterios\trecorte:sdd/tasks/TEMA-20990101.md\t-\n\
entrada\tcontrato.md\tcontrato\tgerado\t-\n\
entrada\tregras.md\tregras\tgerado\t-\n\
entrada\tlimites.md\tlimites\tgerado\t-\n\
entrada\tst.md\tskill\tcopia:.codex/skills/software-testing/SKILL.md\t-\n\
entrada\tmaterial/a.rs\tmaterial\tcopia:a.rs\t-\n";

struct Fixture {
    root: PathBuf,
}

impl Drop for Fixture {
    fn drop(&mut self) {
        let _ = fs::remove_dir_all(&self.root);
    }
}

impl Fixture {
    fn new() -> Self {
        let id = NEXT.fetch_add(1, Ordering::SeqCst);
        let root =
            Path::new(env!("CARGO_TARGET_TMPDIR")).join(format!("vm-{}-{id}", std::process::id()));
        let _ = fs::remove_dir_all(&root);
        let fx = Self { root };
        let block = |line: usize| {
            let body = RECORD.lines().nth(line - 1).unwrap();
            format!(
                "=== origem: sdd/tasks/TEMA-20990101.md, linhas {line}–{line} ===\n{body}\n=== fim ===\n"
            )
        };
        fx.write("checkout/sdd/tasks/TEMA-20990101.md", RECORD);
        fx.write("checkout/cfg.json", CONFIG);
        fx.write("checkout/a.rs", "fn a() {}\n");
        fx.write(
            "checkout/.codex/skills/software-testing/SKILL.md",
            "# Teste\n",
        );
        fx.write("gerados/PEDIDO.md", &block(4));
        fx.write("gerados/criterios.md", &block(6));
        for name in ["contrato.md", "regras.md", "limites.md"] {
            fx.write(&format!("gerados/{name}"), "texto sintético\n");
        }
        fx
    }

    fn write(&self, rel: &str, content: &str) {
        let path = self.root.join(rel);
        fs::create_dir_all(path.parent().unwrap()).unwrap();
        fs::write(path, content).unwrap();
    }

    fn read(&self, rel: &str) -> String {
        fs::read_to_string(self.root.join(rel)).unwrap()
    }

    fn run(&self, command: &str, extra: &[&str]) -> (i32, String) {
        let mut process = Command::new(env!("CARGO_BIN_EXE_verifier-package"));
        process.arg(command);
        for (flag, rel) in [
            ("--manifest", "manifesto.tsv"),
            ("--package", "pacote"),
            ("--checkout", "checkout"),
        ] {
            process.arg(flag).arg(self.root.join(rel));
        }
        for pair in extra.chunks(2) {
            process.arg(pair[0]).arg(self.root.join(pair[1]));
        }
        let output = process.output().unwrap();
        (
            output.status.code().unwrap_or(-1),
            String::from_utf8(output.stdout).unwrap(),
        )
    }

    fn assemble(&self, lines: &str) -> (i32, String) {
        self.write("receita.tsv", &format!("{BASE}{lines}"));
        self.run(
            "montar",
            &["--recipe", "receita.tsv", "--generated", "gerados"],
        )
    }

    fn accepted(&self, lines: &str) {
        let (code, out) = self.assemble(lines);
        assert_eq!(code, 0, "{out}");
        assert!(out.contains("\"status\": \"valid\""), "{out}");
        assert!(!out.contains("\"digest_pacote\": null"), "{out}");
    }

    fn refused(&self, lines: &str, expected: &str) -> String {
        let (code, out) = self.assemble(lines);
        assert_eq!(code, 1, "{out}");
        assert!(
            out.contains(&format!("{{\"codigo\": \"{expected}\"")),
            "esperado {expected}: {out}"
        );
        out
    }

    /// Altera um arquivo entregue e atualiza o hash no manifesto, como faria uma edição manual.
    fn tamper(&self, rel: &str, from: &str, to: &str) {
        let before = self.read(&format!("pacote/{rel}"));
        let after = before.replace(from, to);
        assert_ne!(before, after, "{rel}");
        self.write(&format!("pacote/{rel}"), &after);
        let manifest = self.read("manifesto.tsv").replace(
            &sha256_hex(before.as_bytes()),
            &sha256_hex(after.as_bytes()),
        );
        self.write("manifesto.tsv", &manifest);
    }

    fn check_refuses(&self, expected: &str) {
        let (code, out) = self.run("check", &[]);
        assert_eq!(code, 1, "{out}");
        assert!(
            out.contains(&format!("{{\"codigo\": \"{expected}\"")),
            "esperado {expected}: {out}"
        );
    }
}

fn projected() -> String {
    format!(
        "representacao\tmaterial/cfg.json\tmaterial\tjson:cfg.json\t-\t-\n{FIELDS}\
         campo\tmaterial/cfg.json\tomitido\t/reviews/static/reason\n\
         entrada\trepresentacoes.tsv\tlimites\tindice\t-\n"
    )
}

// O defeito observado e suas variantes: nada disso chega a ser pacote válido.

#[test]
fn regressao_campo_narrativo_de_configuracao_copiada_inteira() {
    let copy = "entrada\tmaterial/cfg.json\tmaterial\tcopia:cfg.json\t-\n";
    // Sem campos declarados, como no pacote que falhou.
    Fixture::new().refused(copy, "campo-nao-autorizado");
    // Campo novo e esquecido na lista.
    let out = Fixture::new().refused(&format!("{copy}{FIELDS}"), "campo-nao-autorizado");
    assert!(out.contains("/reviews/static/reason"), "{out}");
    // Declarado como dado, ou autorizado como texto sem leitura.
    for (class, expected) in [
        ("dado", "texto-livre-nao-autorizado"),
        ("texto", "marcador-excluido"),
    ] {
        let field = format!("campo\tmaterial/cfg.json\t{class}\t/reviews/static/reason\n");
        Fixture::new().refused(&format!("{copy}{FIELDS}{field}"), expected);
    }
}

#[test]
fn regressao_json_com_outro_nome_tambem_exige_campos() {
    Fixture::new().refused(
        "entrada\tmaterial/base.json.r6\tmaterial\tcopia:cfg.json\t-\n",
        "campo-nao-autorizado",
    );
}

#[test]
fn regressao_registro_de_outra_task_dentro_de_material() {
    for path in ["material/sdd/tasks/TEMA-20990101.md", "material/copia.md"] {
        Fixture::new().refused(
            &format!("entrada\t{path}\tmaterial\tcopia:sdd/tasks/TEMA-20990101.md\t-\n"),
            "origem-excluida",
        );
    }
    let fx = Fixture::new();
    fx.write("anterior/material/sdd/tasks/TEMA-20990101.md", RECORD);
    fx.write(
        "receita.tsv",
        &format!(
            "{BASE}entrada\tb.md\tmaterial\tanterior:material/sdd/tasks/TEMA-20990101.md\t-\n"
        ),
    );
    let (code, out) = fx.run(
        "montar",
        &[
            "--recipe",
            "receita.tsv",
            "--generated",
            "gerados",
            "--previous",
            "anterior",
        ],
    );
    assert_eq!(code, 1, "{out}");
    assert!(out.contains("registro integral de task"), "{out}");
}

#[test]
fn regressao_narrativa_em_texto_comum() {
    let fx = Fixture::new();
    fx.write("checkout/nota.md", "Métodos aprovados na rodada final.\n");
    let entry = "entrada\tmaterial/nota.md\tmaterial\tcopia:nota.md\t-\n";
    fx.refused(entry, "marcador-excluido");
}

// Representações.

#[test]
fn representacao_preserva_o_resto_e_distingue_os_hashes() {
    let fx = Fixture::new();
    fx.accepted(&projected());
    let delivered = fx.read("pacote/material/cfg.json");
    let reason = "validate.py re-pinned after an independent review in a fresh context";
    assert_eq!(delivered, CONFIG.replace(reason, OMITTED));
    assert_eq!(fx.read("checkout/cfg.json"), CONFIG, "original intacto");
    let index = fx.read("pacote/representacoes.tsv");
    let row = format!(
        "material/cfg.json\tcfg.json\tjson\t{}\t{}\t/reviews/static/reason\n",
        sha256_hex(CONFIG.as_bytes()),
        sha256_hex(delivered.as_bytes())
    );
    assert!(index.contains(&row), "{index}");
}

#[test]
fn projecao_de_registro_entrega_so_estrutura() {
    let fx = Fixture::new();
    fx.accepted(
        "representacao\tmaterial/sdd/tasks/TEMA-20990101.md\tmaterial\tregistro:sdd/tasks/TEMA-20990101.md\t-\t-\n\
         excecao\tmaterial/sdd/tasks/TEMA-20990101.md\tsecao-execucao\t1\testrutura lida pelo validador\n\
         entrada\trepresentacoes.tsv\tlimites\tindice\t-\n",
    );
    let delivered = fx.read("pacote/material/sdd/tasks/TEMA-20990101.md");
    assert!(delivered.contains("- AC-01: alvo retorna 1"), "{delivered}");
    assert!(!delivered.contains("subagente"), "{delivered}");
}

#[test]
fn edicao_manual_da_representacao_e_recusada_mesmo_com_hash_atualizado() {
    let fx = Fixture::new();
    fx.accepted(&projected());
    fx.tamper("material/cfg.json", "00ff", "00fe");
    fx.check_refuses("representacao-divergente");
}

#[test]
fn original_alterado_depois_da_montagem_e_recusado() {
    let fx = Fixture::new();
    fx.accepted(&projected());
    fx.write("checkout/cfg.json", &CONFIG.replace("00ff", "00fe"));
    fx.check_refuses("original-divergente");
}

#[test]
fn indice_omisso_ou_adulterado_e_recusado() {
    let without = projected().replace("entrada\trepresentacoes.tsv\tlimites\tindice\t-\n", "");
    Fixture::new().refused(&without, "indice-de-representacoes");
    let fx = Fixture::new();
    fx.accepted(&projected());
    fx.tamper("representacoes.tsv", "NÃO são o original", "são o original");
    fx.check_refuses("indice-de-representacoes");
}

// Procedência e preservação.

#[test]
fn recorte_diferente_da_origem_e_recusado() {
    let fx = Fixture::new();
    let request = fx.read("gerados/PEDIDO.md");
    fx.write(
        "gerados/PEDIDO.md",
        &request.replace("sintético", "ajustado"),
    );
    fx.refused("", "recorte-divergente");
}

#[test]
fn recorte_nao_alcanca_origem_vedada() {
    let fx = Fixture::new();
    fx.write(
        "gerados/limites.md",
        "=== origem: tools/auditor/x, linhas 1–1 ===\nx\n=== fim ===\n",
    );
    let out = fx.refused("", "recorte-sem-origem");
    assert!(out.contains("origem vedada ou excluída"), "{out}");
}

#[test]
fn excecao_prende_a_quantidade_revisada() {
    let fx = Fixture::new();
    fx.write("checkout/t.md", "Formato `T-1`.\nFormato `T-2`.\n");
    let lines = |count: usize| {
        format!(
            "entrada\tmaterial/t.md\tmaterial\tcopia:t.md\t-\n\
             excecao\tmaterial/t.md\titem-tn\t{count}\tfixture do validador\n"
        )
    };
    fx.refused(&lines(1), "excecao-contagem-divergente");
    let fx = Fixture::new();
    fx.write("checkout/t.md", "Formato `T-1`.\nFormato `T-2`.\n");
    fx.accepted(&lines(2));
}

#[test]
fn montagem_nunca_sobrescreve_pacote_nem_manifesto() {
    for existing in ["pacote/antigo.txt", "manifesto.tsv"] {
        let fx = Fixture::new();
        fx.write(existing, "anterior\n");
        let (code, out) = fx.assemble("");
        assert_eq!(code, 2, "{out}");
        assert!(out.contains("destino-existente"), "{out}");
        assert_eq!(fx.read(existing), "anterior\n");
    }
}

#[test]
fn origem_do_pacote_anterior_exige_o_diretorio_e_confere_bytes() {
    let fx = Fixture::new();
    fx.refused(
        "entrada\tmaterial/b.txt\tmaterial\tanterior:b.txt\t-\n",
        "anterior-nao-informado",
    );
}

#[test]
fn bit_de_execucao_acompanha_o_original() {
    let mode = |fx: &Fixture, rel: &str, mode: u32| {
        fs::set_permissions(fx.root.join(rel), fs::Permissions::from_mode(mode)).unwrap();
    };
    let fx = Fixture::new();
    fx.write("checkout/x.sh", "true\n");
    mode(&fx, "checkout/x.sh", 0o755);
    fx.accepted("entrada\tmaterial/x.sh\tmaterial\tcopia:x.sh\t-\n");
    let found = fs::metadata(fx.root.join("pacote/material/x.sh")).unwrap();
    assert_eq!(found.permissions().mode() & 0o777, 0o755);
    mode(&fx, "pacote/material/x.sh", 0o644);
    fx.check_refuses("permissao-divergente");
}

#[test]
fn montagem_e_deterministica() {
    let digest = |fx: &Fixture| {
        fx.accepted(&projected());
        fx.read("manifesto.tsv")
    };
    assert_eq!(digest(&Fixture::new()), digest(&Fixture::new()));
}

#[test]
fn campos_lista_ponteiros_para_a_receita() {
    let fx = Fixture::new();
    let output = Command::new(env!("CARGO_BIN_EXE_verifier-package"))
        .arg("campos")
        .arg(fx.root.join("checkout/cfg.json"))
        .output()
        .unwrap();
    assert!(output.status.success());
    assert_eq!(
        String::from_utf8(output.stdout).unwrap(),
        "dado\t/reviews/static/policy_files/*\n\
         texto\t/reviews/static/reason\n\
         dado\t/reviews/static/sources/*\n\
         dado\t/schema\n"
    );
}
