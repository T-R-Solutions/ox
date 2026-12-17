//! Regressões da regra de conclusão (`conclusion_rule_errors`) de `sdd/tools/validate.py`.
//!
//! Na seção dos critérios, linha com intervalo de ACs fora de critério, ou que se apresente
//! como a regra, conta como declaração. Só a forma canônica é aceita, e só uma por camada. Executa o validador sobre registros em diretório temporário.
//!
//! Uso: `rustc --edition 2024 --test tools/governance/tests/conclusion_rule.rs -o <tmp>/conclusion_rule`
//! e `OX_ROOT=<raiz com sdd/tools> <tmp>/conclusion_rule`.
#![forbid(unsafe_code)]

use std::fs;
use std::path::{Path, PathBuf};
use std::process::Command;
use std::sync::atomic::{AtomicUsize, Ordering};

static NEXT: AtomicUsize = AtomicUsize::new(0);

const ONE: &str = "- AC-01: primeiro | método: inspeção | esperado: ok\n";
const TWO: &str = "- AC-02: segundo | método: inspeção | esperado: ok\n";
/// Critério cujo texto cita um intervalo.
const CITING: &str =
    "- AC-02: cobre AC-01…AC-02, pela regra de conclusão | método: inspeção | esperado: ok\n";
const CANONICAL: &str = "- Regra de conclusão: AC-01…AC-01\n";

/// Formas não canônicas de declarar `AC-01…AC-02`.
const DISGUISED: &[&str] = &[
    "- **Regra de conclusão:** AC-01…AC-02",
    "- **Regra de conclusão**: AC-01…AC-02",
    "**Regra de conclusão (vigente):** AC-01…AC-02",
    "- *Regra de conclusão:* AC-01…AC-02",
    "- __Regra de conclusão:__ AC-01…AC-02",
    "- _Regra de conclusão_: AC-01…AC-02",
    "- ~~Regra de conclusão:~~ AC-01…AC-02",
    "- `Regra de conclusão`: AC-01…AC-02",
    "- <b>Regra de conclusão:</b> AC-01…AC-02",
    "* Regra de conclusão: AC-01…AC-02",
    "+ Regra de conclusão: AC-01…AC-02",
    "1. Regra de conclusão: AC-01…AC-02",
    "2) Regra de conclusão: AC-01…AC-02",
    "  - Regra de conclusão: AC-01…AC-02",
    "-  Regra de conclusão: AC-01…AC-02",
    "- [x] Regra de conclusão: AC-01…AC-02",
    "> Regra de conclusão: AC-01…AC-02",
    "#### Regra de conclusão: AC-01…AC-02",
    "#### Regra de conclusão",
    "| Regra de conclusão | AC-01…AC-02 |",
    "- regra de conclusão: AC-01…AC-02",
    "- REGRA DE CONCLUSÃO: AC-01…AC-02",
    "- Regra de conclusao: AC-01…AC-02",
    "- Regra de conclusa\u{303}o: AC-01…AC-02",
    "- Regra de\u{a0}conclusão: AC-01…AC-02",
    "- Regra de conclu\u{200b}são: AC-01…AC-02",
    "- Regra  de conclusão: AC-01…AC-02",
    "- Regra de conclusão : AC-01…AC-02",
    "- Regra de conclusão AC-01…AC-02",
    "- Regra de conclusão — AC-01…AC-02",
    "- Regra de conclusão revista: AC-01…AC-02",
    "- A regra de conclusão: AC-01…AC-02",
    "- Nova regra de conclusão: AC-01…AC-02",
    "- Regras de conclusão: AC-01…AC-02",
    "- [ ] Regra de conclusão: AC-01…AC-02",
    "a) Regra de conclusão: AC-01…AC-02",
    "- ==Regra de conclusão:== AC-01…AC-02",
    "- \"Regra de conclusão\": AC-01…AC-02",
    // Rótulo escrito de outro modo, com o mesmo efeito para quem lê.
    "- Regra de conclus&atilde;o: AC-01…AC-02",
    "- Regra de conclus&#227;o: AC-01…AC-02",
    "- &#x52;egra de conclusão: AC-01…AC-02",
    "- Regra de conclus&atilde;o: todos os critérios",
    "- [Regra de conclusão](#x): AC-01…AC-02",
    "- [Regra][x] de conclusão: AC-01…AC-02",
    "- Regra<!-- x --> de conclusão: AC-01…AC-02",
    "- Regra de con\\clusão: AC-01…AC-02",
    "- R\u{435}gra de conclusão: AC-01…AC-02",
    "- Ｒｅｇｒａ de conclusão: AC-01…AC-02",
    "- Regra vigente de conclusão: todos os critérios",
    // Outro rótulo, ou nenhum: o intervalo basta.
    "- Regra da conclusão: AC-01…AC-02",
    "- Critério de conclusão: AC-01…AC-02",
    "- Conclusão: AC-01…AC-02",
    "- Concluída quando AC-01…AC-02 estiverem APPROVED",
    "AC-01…AC-02",
    // O intervalo em outras grafias.
    "- Conclusão: AC-01...AC-02",
    "- Conclusão: AC-01..02",
    "- Conclusão: AC-01–AC-02",
    "- Conclusão: AC-01 — AC-02",
    "- Conclusão: AC-01 a AC-02",
    "- Conclusão: de AC-01 até AC-02",
    "- Conclusão: AC&#45;01&hellip;AC&#45;02",
    "- Conclusão: AC\u{2011}01…AC\u{2011}02",
    "- Conclusão: \u{410}\u{421}-01…\u{410}\u{421}-02",
    "- Conclusão: **AC-01**…**AC-02**",
    "- Conclusão: [AC-01](#a)…[AC-02](#b)",
    // Quebrada em duas linhas do mesmo parágrafo.
    "- Regra de\n  conclusão: todos os critérios",
    "- Regra\n  de conclusão: AC-01…AC-02",
    "- Conclusão: AC-01…\n  AC-02",
    "- Conclusão: AC-01\n  até AC-02",
    // Declarações que citam a regra no meio da frase.
    "Sem regra de conclusão nova: vale a anterior (AC-01…AC-02).",
    "- Observação: a regra de conclusão será revista (AC-01…AC-02).",
];

/// Linhas que citam a regra ou critérios sem declarar a regra.
const PROSE: &[&str] = &[
    "Sem AC, requisito ou regra de conclusão novos: vale a regra anterior.",
    "- Decisão sobre a base do AC-07 e do AC-09: vale a de 2026-12-03.",
    "- Os critérios AC-01, AC-02 e AC-03 não mudam.",
    "Regra de conclusão anterior preservada no histórico.",
    "- A regra de conclusão delimita os critérios.",
];

struct Root(PathBuf);

impl Root {
    /// Estrutura mínima que o validador exige, copiada de `source`, sem registros nem specs.
    fn new(source: &Path) -> Self {
        let id = NEXT.fetch_add(1, Ordering::SeqCst);
        let path = std::env::temp_dir().join(format!("ox-rule-{}-{id}", std::process::id()));
        for directory in ["tasks", "specs", "tools", "templates"] {
            fs::create_dir_all(path.join("sdd").join(directory)).unwrap();
        }
        for file in [
            "constitution.md",
            "project.md",
            "workflow.md",
            "templates/task.md",
            "templates/spec.md",
        ] {
            fs::copy(source.join("sdd").join(file), path.join("sdd").join(file)).unwrap();
        }
        Self(path)
    }
}

impl Drop for Root {
    fn drop(&mut self) {
        let _ = fs::remove_dir_all(&self.0);
    }
}

/// Registro Local do formato 2, aberto, com `criteria` e `rule` na seção dos critérios.
fn record(id: &str, criteria: &str, rule: &str, revision: &str) -> String {
    format!(
        "# {id} — fixture\n\n- Formato: 2\n- Data de abertura: 2026-12-10\n- Rota: Local — fixture\n\
         - Revisão atual: r1\n- Rodadas de correção: 0\n- Execução/identidade: `nenhuma`\n\
         - Estado: aberta\n\n## 1. Pedido e escopo\n\nPedido original: \"x\"\n\n\
         ## 2. Critérios\n\n{criteria}{rule}\n## 3. Verificação e entrega\n\n\
         | AC | Referência e observado | Estado | Limites |\n|---|---|---|---|\n\n\
         - Pendências e retomada: nenhuma\n- Estado final: <concluída | incompleta | bloqueada>\n\
         {revision}"
    )
}

/// Linhas `FAIL` sobre a regra, com o validador de `OX_ROOT`.
fn rule_errors(id: &str, text: &str) -> Vec<String> {
    let source = std::env::var("OX_ROOT").expect("OX_ROOT: raiz que contém sdd/tools");
    let root = Root::new(Path::new(&source));
    fs::write(root.0.join(format!("sdd/tasks/{id}.md")), text).unwrap();
    let output = Command::new("python3")
        .args(["-I", "-B"])
        .arg(Path::new(&source).join("sdd/tools/validate.py"))
        .arg("--root")
        .arg(&root.0)
        .args(["--task", id])
        .output()
        .unwrap();
    let stdout = String::from_utf8(output.stdout).unwrap();
    assert!(
        matches!(output.status.code(), Some(0 | 1)) && output.stderr.is_empty(),
        "validador não concluiu: {stdout}{}",
        String::from_utf8_lossy(&output.stderr)
    );
    let task = format!("FAIL: sdd/tasks/{id}.md:");
    assert!(
        stdout
            .lines()
            .all(|line| !line.starts_with("FAIL:") || line.starts_with(&task)),
        "fixture sem a estrutura mínima: {stdout}"
    );
    stdout
        .lines()
        .filter(|line| line.starts_with("FAIL:") && line.contains("regra de conclusão"))
        .map(str::to_owned)
        .collect()
}

/// Casos cujo resultado não é exatamente uma falha com `expected`.
fn wrong(expected: &str, case: impl Fn(&str) -> String) -> Vec<String> {
    DISGUISED
        .iter()
        .filter_map(|line| {
            let errors = rule_errors("FIX-20261210", &case(line));
            (errors.len() != 1 || !errors[0].contains(expected))
                .then(|| format!("{line:?} → {errors:?}"))
        })
        .collect()
}

#[test]
fn canonical_rule_passes() {
    for rule in [
        CANONICAL,
        "Regra de conclusão (vigente): concluída quando AC-01…AC-01 estiver APPROVED\n",
    ] {
        assert_eq!(
            rule_errors("FIX-20261210", &record("FIX-20261210", ONE, rule, "")),
            [""; 0]
        );
    }
}

#[test]
fn canonical_rule_may_wrap_but_not_cite_another_criterion() {
    let criteria = format!("{ONE}{TWO}");
    for (rule, ambiguous) in [
        (
            "- Regra de conclusão: quando AC-01…AC-02 estiverem APPROVED\n  ou NOT APPLICABLE, com aceite de acordo com o contrato.\n",
            false,
        ),
        ("- Regra de conclusão: AC-01…AC-02, exceto AC-02\n", true),
        (
            "- Regra de conclusão: AC-01…AC-02, exceto AC&#45;02\n",
            true,
        ),
        (
            "- Regra de conclusão: AC-01…AC-02, exceto **AC**-02\n",
            true,
        ),
        ("- Regra de conclusão: AC-01…AC-02,\n  exceto AC-02\n", true),
        ("- Regra de conclusão: AC-01…AC-02\nexceto AC-02\n", true),
    ] {
        let errors = rule_errors("FIX-20261210", &record("FIX-20261210", &criteria, rule, ""));
        if ambiguous {
            assert!(
                errors.len() == 1 && errors[0].contains("ambígua"),
                "{rule:?} → {errors:?}"
            );
        } else {
            assert_eq!(errors, [""; 0], "{rule:?}");
        }
    }
}

#[test]
fn criterion_that_cites_a_range_is_not_a_declaration() {
    let criteria = format!("{ONE}{CITING}");
    let rule = "- Regra de conclusão: AC-01…AC-02\n";
    let text = record("FIX-20261210", &criteria, rule, "");
    assert_eq!(rule_errors("FIX-20261210", &text), [""; 0]);
    let errors = rule_errors("FIX-20261210", &record("FIX-20261210", &criteria, "", ""));
    assert!(
        errors.len() == 1 && errors[0].contains("ausente"),
        "{errors:?}"
    );
}

/// Cada letra do rótulo trocada, uma por vez, pela entidade numérica equivalente.
#[test]
fn any_letter_of_the_label_written_as_an_entity_is_still_a_declaration() {
    let label = "Regra de conclusão";
    for (index, letter) in label.char_indices().filter(|(_, c)| *c != ' ') {
        let (before, after) = (&label[..index], &label[index + letter.len_utf8()..]);
        let line = format!("- {before}&#{};{after}: todos", u32::from(letter));
        let text = record("FIX-20261210", ONE, &format!("{CANONICAL}{line}\n"), "");
        let errors = rule_errors("FIX-20261210", &text);
        assert!(
            errors.len() == 1 && errors[0].contains("duplicada"),
            "{line:?} → {errors:?}"
        );
    }
}

#[test]
fn second_declaration_in_any_form_is_duplicated() {
    let found = wrong("duplicada", |line| {
        record("FIX-20261210", ONE, &format!("{CANONICAL}{line}\n"), "")
    });
    assert!(found.is_empty(), "{}", found.join("\n"));
}

#[test]
fn order_of_the_declarations_does_not_matter() {
    let found = wrong("duplicada", |line| {
        record("FIX-20261210", ONE, &format!("{line}\n{CANONICAL}"), "")
    });
    assert!(found.is_empty(), "{}", found.join("\n"));
}

#[test]
fn single_declaration_out_of_the_canonical_form_is_not_recognized() {
    let found = wrong("formato não reconhecido", |line| {
        record(
            "FIX-20261210",
            &format!("{ONE}{TWO}"),
            &format!("{line}\n"),
            "",
        )
    });
    assert!(found.is_empty(), "{}", found.join("\n"));
}

#[test]
fn disguised_declaration_in_a_revision_is_not_masked_by_the_previous_rule() {
    let found = wrong("formato não reconhecido", |line| {
        let revision = format!("## Revisão r2 — 2026-12-10\n\n### 2. Critérios\n\n{line}\n");
        record("FIX-20261210", ONE, CANONICAL, &revision)
    });
    assert!(found.is_empty(), "{}", found.join("\n"));
}

#[test]
fn prose_about_the_rule_is_not_a_declaration() {
    for line in PROSE {
        let text = record("FIX-20261210", ONE, &format!("{CANONICAL}\n{line}\n"), "");
        assert_eq!(rule_errors("FIX-20261210", &text), [""; 0], "{line:?}");
        let alone = record("FIX-20261210", ONE, &format!("{line}\n"), "");
        let errors = rule_errors("FIX-20261210", &alone);
        assert!(
            errors.len() == 1 && errors[0].contains("ausente"),
            "{line:?} → {errors:?}"
        );
    }
}

/// Registro do formato 1: a regra fica na divisão `### 5` do prompt.
fn record_format1(id: &str, opened: &str, beside_criteria: &str, rule: &str) -> String {
    format!(
        "# {id} — fixture\n\n- Data de abertura: {opened}\n- Rota: Local — fixture\n\
         - Revisão atual: r1\n- Estado: aberta\n\n## 1. Prompt\n\n\
         ### 4 - Critérios de Aceitação\n\n{ONE}{beside_criteria}\n### 5 - Entrega\n\n{rule}\n"
    )
}

#[test]
fn records_before_the_current_rules_are_not_reinterpreted() {
    for line in DISGUISED {
        let rule = format!("{CANONICAL}{line}\n");
        let old = record_format1("FIX-20261130", "2026-11-30", "", &rule);
        assert_eq!(rule_errors("FIX-20261130", &old), [""; 0], "{line:?}");
        let beside = format!("{line}\n");
        for current in [
            record_format1("FIX-20261211", "2026-12-11", "", &rule),
            record_format1("FIX-20261211", "2026-12-11", &beside, CANONICAL),
        ] {
            let errors = rule_errors("FIX-20261211", &current);
            assert!(
                errors.len() == 1 && errors[0].contains("duplicada"),
                "{line:?} → {errors:?}"
            );
        }
    }
}
