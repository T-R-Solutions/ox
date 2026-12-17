//! Teste de mutação do validador: cada defeito injetado deve derrubar exatamente os
//! testes que o cobrem, e a cópia sem defeito deve passar.
//!
//! Os três primeiros mutantes são os do utilitário Python preservado como evidência em
//! `sdd/tasks/VALIDADOR-PACOTE-20261214/execucao/mutacao/mutate.py`. Trabalha em cópias
//! deste pacote sob `CARGO_TARGET_TMPDIR`; as fontes originais são só lidas.

use std::collections::BTreeSet;
use std::fs;
use std::path::{Path, PathBuf};
use std::process::Command;

struct Mutant {
    name: &'static str,
    file: &'static str,
    original: &'static str,
    defect: &'static str,
    killed_by: &'static [&'static str],
}

const MUTANTS: [Mutant; 8] = [
    Mutant {
        name: "a-ignora-inesperado",
        file: "src/tree.rs",
        original: ".filter(|rel| !declared.contains(rel.as_str()))",
        defect: ".filter(|_| false)",
        killed_by: &[
            "envio_liberado_somente_com_valid_e_digest",
            "rejeita_arquivo_inesperado",
        ],
    },
    Mutant {
        name: "b-ignora-hash",
        file: "src/tree.rs",
        original: "if sha256::hex(&sha256::digest(&content)) != entry.sha256 {",
        defect: "if false && sha256::hex(&sha256::digest(&content)) != entry.sha256 {",
        killed_by: &["rejeita_hash_divergente"],
    },
    Mutant {
        name: "c-sem-veto-kit",
        file: "src/origin.rs",
        original: "if first == Some(\"tools\") && second == Some(\"auditor\") {",
        defect: "if false && first == Some(\"tools\") && second == Some(\"auditor\") {",
        killed_by: &[
            "origin::tests::veda_kit_em_qualquer_caixa",
            "recorte_nao_alcanca_origem_vedada",
            "regressao_kit_vedado_sem_acesso_ao_sistema_de_arquivos",
            "rejeita_kit_como_caminho_do_pacote_sem_enumerar",
            "rejeita_kit_em_caixa_variante",
        ],
    },
    Mutant {
        name: "d-ignora-campo-nao-declarado",
        file: "src/fields.rs",
        original: "(None, _) => Err(\"campo-nao-autorizado\"),",
        defect: "(None, _) => Ok(Class::Texto),",
        killed_by: &[
            "fields::tests::exige_todo_campo_declarado_e_usado",
            "regressao_campo_narrativo_de_configuracao_copiada_inteira",
            "regressao_json_com_outro_nome_tambem_exige_campos",
        ],
    },
    Mutant {
        name: "e-ignora-historico",
        file: "src/markers.rs",
        original: "        scan_history(line, number, &mut hits);\n",
        defect: "",
        killed_by: &[
            "markers::tests::detecta_narrativa_de_execucao_e_resultado",
            "markers::tests::escape_json_nao_esconde_narrativa",
            "regressao_campo_narrativo_de_configuracao_copiada_inteira",
            "regressao_narrativa_em_texto_comum",
        ],
    },
    Mutant {
        name: "f-ignora-prefixo",
        file: "src/origin.rs",
        original: "(0..folded.len()).find_map(",
        defect: "(0..1).find_map(",
        killed_by: &[
            "origin::tests::exclui_historico_parecer_e_registro_integral",
            "origin::tests::perfis_sao_restritos",
            "origin::tests::veda_kit_em_qualquer_caixa",
            "regressao_registro_de_outra_task_dentro_de_material",
        ],
    },
    Mutant {
        name: "g-ignora-representacao-adulterada",
        file: "src/source.rs",
        original: "Some(bytes) if bytes != derived => Err((",
        defect: "Some(bytes) if false && bytes != derived => Err((",
        killed_by: &["edicao_manual_da_representacao_e_recusada_mesmo_com_hash_atualizado"],
    },
    Mutant {
        name: "h-ignora-contagem-de-excecao",
        file: "src/manifest.rs",
        original: "Some(found) if *found != exception.count =>",
        defect: "Some(found) if false && *found != exception.count =>",
        killed_by: &[
            "excecao_prende_a_quantidade_revisada",
            "manifest::tests::excecoes_exigem_material_unicidade_e_uso",
        ],
    },
];

/// Troca a única ocorrência; zero ou várias invalidam o mutante em vez de testá-lo à toa.
fn replace_once(source: &str, original: &str, defect: &str) -> Result<String, usize> {
    match source.matches(original).count() {
        1 => Ok(source.replacen(original, defect, 1)),
        found => Err(found),
    }
}

/// Copia manifesto, lockfile, toolchain, `src/` e as demais suítes (não este teste).
fn copy_package(name: &str) -> PathBuf {
    let origin = Path::new(env!("CARGO_MANIFEST_DIR"));
    let copy = Path::new(env!("CARGO_TARGET_TMPDIR"))
        .join("mutantes")
        .join(name);
    let _ = fs::remove_dir_all(&copy);
    fs::create_dir_all(copy.join("src")).unwrap();
    fs::create_dir_all(copy.join("tests")).unwrap();
    for file in [
        "Cargo.toml",
        "Cargo.lock",
        "rust-toolchain.toml",
        "tests/cli.rs",
        "tests/montagem.rs",
    ] {
        fs::copy(origin.join(file), copy.join(file)).unwrap();
    }
    for entry in fs::read_dir(origin.join("src")).unwrap() {
        let entry = entry.unwrap();
        assert!(entry.file_type().unwrap().is_file());
        fs::copy(entry.path(), copy.join("src").join(entry.file_name())).unwrap();
    }
    copy
}

/// Roda a suíte da cópia e devolve o sucesso do processo e os testes que falharam.
fn run_suite(copy: &Path) -> (bool, BTreeSet<String>) {
    let output = Command::new(env!("CARGO"))
        .args([
            "test",
            "--offline",
            "--locked",
            "--no-fail-fast",
            "--lib",
            "--test",
            "cli",
            "--test",
            "montagem",
        ])
        .current_dir(copy)
        .env("CARGO_TARGET_DIR", copy.join("target"))
        .output()
        .unwrap();
    let stdout = String::from_utf8_lossy(&output.stdout);
    let failed = stdout
        .lines()
        .filter_map(|line| line.strip_prefix("test ")?.strip_suffix(" ... FAILED"))
        .map(str::to_owned)
        .collect();
    let ran = stdout.matches("test result: ").count();
    assert_eq!(
        ran,
        3,
        "suítes não executadas em {}:\n{stdout}\n{}",
        copy.display(),
        String::from_utf8_lossy(&output.stderr)
    );
    (output.status.success(), failed)
}

#[test]
fn mutante_exige_ocorrencia_unica() {
    assert_eq!(replace_once("a b", "b", "c"), Ok("a c".to_owned()));
    assert_eq!(replace_once("a b", "x", "c"), Err(0));
    assert_eq!(replace_once("b b", "b", "c"), Err(2));
}

#[test]
fn copia_sem_defeito_passa() {
    let (success, failed) = run_suite(&copy_package("original"));
    assert!(success && failed.is_empty(), "{failed:?}");
}

#[test]
fn cada_defeito_e_detectado_pelos_testes_esperados() {
    for mutant in &MUTANTS {
        let copy = copy_package(mutant.name);
        let path = copy.join(mutant.file);
        let source = fs::read_to_string(&path).unwrap();
        let mutated = replace_once(&source, mutant.original, mutant.defect)
            .unwrap_or_else(|found| panic!("{}: {found} ocorrências", mutant.name));
        fs::write(&path, mutated).unwrap();
        let (success, failed) = run_suite(&copy);
        let expected: BTreeSet<String> = mutant.killed_by.iter().map(|&t| t.to_owned()).collect();
        assert!(!success, "{}: mutante sobreviveu", mutant.name);
        assert_eq!(failed, expected, "{}", mutant.name);
    }
}
