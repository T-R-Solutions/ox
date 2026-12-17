//! Regressões das bibliotecas shell `scripts/lib/logs.sh` e `scripts/lib/profiles.sh`.
//!
//! Só usa fixtures temporárias; do repositório lê apenas o diretório de `OX_SCRIPTS_DIR`.
//! Uso: `rustc --edition 2024 --test shell_regression.rs -o <temporário>/shell_regression`
//! e `OX_SCRIPTS_DIR=<raiz>/scripts <temporário>/shell_regression`.
#![forbid(unsafe_code)]

use std::fs;
use std::os::unix::fs::PermissionsExt;
use std::path::{Path, PathBuf};
use std::process::{Command, Output};
use std::sync::atomic::{AtomicUsize, Ordering};

static NEXT: AtomicUsize = AtomicUsize::new(0);

struct Fixture(PathBuf);

impl Fixture {
    fn new() -> Self {
        let id = NEXT.fetch_add(1, Ordering::SeqCst);
        let path = std::env::temp_dir().join(format!("ox-shell-{}-{id}", std::process::id()));
        fs::create_dir(&path).unwrap();
        Self(path)
    }

    fn write(&self, relative: &str, content: &str) -> PathBuf {
        let path = self.0.join(relative);
        fs::create_dir_all(path.parent().unwrap()).unwrap();
        fs::write(&path, content).unwrap();
        path
    }

    /// Repositório Git mínimo com um commit; a configuração do usuário não participa.
    fn repository() -> Self {
        let fixture = Self::new();
        fixture.write("README.md", "inicial\n");
        fixture.write("APAGADO.md", "inicial\n");
        fixture.write("docs/guia.md", "inicial\n");
        fixture.write("application/nota.txt", "inicial\n");
        for args in [
            &["init", "-q"][..],
            &[
                "add",
                "--",
                "README.md",
                "APAGADO.md",
                "docs",
                "application",
            ],
            &[
                "-c",
                "user.name=t",
                "-c",
                "user.email=t@example.invalid",
                "-c",
                "commit.gpgsign=false",
                "commit",
                "-q",
                "-m",
                "base",
            ],
        ] {
            assert!(git(&fixture.0, args).status.success());
        }
        fixture
    }
}

impl Drop for Fixture {
    fn drop(&mut self) {
        let _ = Command::new("chmod")
            .args(["-R", "u+rwX"])
            .arg(&self.0)
            .status();
        let _ = fs::remove_dir_all(&self.0);
    }
}

fn git(root: &Path, args: &[&str]) -> Output {
    Command::new("git")
        .arg("-C")
        .arg(root)
        .args(args)
        .env("GIT_CONFIG_GLOBAL", "/dev/null")
        .env("GIT_CONFIG_NOSYSTEM", "1")
        .output()
        .unwrap()
}

/// Carrega as bibliotecas como `automate.sh` e chama `body`, com `$1` igual à fixture.
fn shell(fixture: &Fixture, body: &str) -> Output {
    let scripts = std::env::var("OX_SCRIPTS_DIR").expect("OX_SCRIPTS_DIR ausente");
    let program = format!(
        "source \"$0/lib/common.sh\"; source \"$0/lib/registry.sh\"; \
         source \"$0/lib/profiles.sh\"; source \"$0/lib/logs.sh\"; ROOT=$1; {body}"
    );
    Command::new("/bin/bash")
        .args(["-c", &program, &scripts])
        .arg(&fixture.0)
        .env("CARGO", "/nonexistent/cargo")
        .env("GIT_CONFIG_GLOBAL", "/dev/null")
        .output()
        .unwrap()
}

fn text(output: &Output) -> String {
    String::from_utf8_lossy(&output.stdout).into_owned()
}

fn identity(fixture: &Fixture) -> Output {
    shell(
        fixture,
        "catalog_load; identity=$(input_identity) || exit 9; printf '%s' \"${identity}\"",
    )
}

fn lock(path: &Path) {
    fs::set_permissions(path, fs::Permissions::from_mode(0o000)).unwrap();
    assert!(
        fs::read_dir(path).is_err() && fs::read(path).is_err(),
        "executar sem privilégio de root"
    );
}

#[test]
fn busca_incompleta_nunca_remove_evidencia() {
    let fixture = Fixture::new();
    let recent = fixture.write(".local/evidence/DEMO-20260101/sub/recente.txt", "x");
    let directory = fixture.0.join(".local/evidence/DEMO-20260101");
    lock(recent.parent().unwrap());
    let output = shell(&fixture, "retain_evidence \"$ROOT\" true 30");
    assert_eq!(output.status.code(), Some(2), "{}", text(&output));
    assert!(!text(&output).contains("Removing"), "{}", text(&output));
    assert!(directory.is_dir());
}

#[test]
fn retencao_remove_so_o_expirado_sem_pin() {
    let fixture = Fixture::new();
    for id in ["VELHA-20260101", "FIXADA-20260101", "NOVA-20260101"] {
        fixture.write(&format!(".local/evidence/{id}/a.txt"), "x");
    }
    fixture.write(".local/evidence/FIXADA-20260101/.pin", "");
    for old in [
        "VELHA-20260101/a.txt",
        "FIXADA-20260101/a.txt",
        "FIXADA-20260101/.pin",
    ] {
        let path = fixture.0.join(".local/evidence").join(old);
        assert!(
            Command::new("touch")
                .args(["-d", "90 days ago"])
                .arg(path)
                .status()
                .unwrap()
                .success()
        );
    }
    let kept = |id: &str| fixture.0.join(".local/evidence").join(id).is_dir();
    assert!(
        shell(&fixture, "retain_evidence \"$ROOT\" false 30")
            .status
            .success()
    );
    assert!(kept("VELHA-20260101"), "inspeção não remove");
    assert!(
        shell(&fixture, "retain_evidence \"$ROOT\" true 30")
            .status
            .success()
    );
    assert!(!kept("VELHA-20260101") && kept("FIXADA-20260101") && kept("NOVA-20260101"));
}

#[test]
fn identidade_muda_com_os_bytes_e_e_estavel() {
    let fixture = Fixture::repository();
    let first = identity(&fixture);
    assert!(first.status.success());
    assert_eq!(text(&first).len(), 64);
    assert_eq!(first.stdout, identity(&fixture).stdout);
    fixture.write("docs/guia.md", "alterado\n");
    assert_ne!(first.stdout, identity(&fixture).stdout);
}

#[test]
fn identidade_incompleta_nao_e_emitida() {
    let fixture = Fixture::repository();
    lock(&fixture.0.join("docs/guia.md"));
    let output = identity(&fixture);
    assert_eq!(output.status.code(), Some(9), "{}", text(&output));
    assert!(output.stdout.is_empty());
}

#[test]
fn arquivos_de_topo_incluem_apagados_e_excluem_diretorios() {
    let fixture = Fixture::repository();
    fs::remove_file(fixture.0.join("APAGADO.md")).unwrap();
    fixture.write("NOVO.md", "x");
    let output = shell(&fixture, "top_level_files");
    assert!(output.status.success());
    assert_eq!(text(&output), "APAGADO.md\nNOVO.md\nREADME.md\n");
}

#[test]
fn superficies_alteradas_seguem_o_catalogo() {
    let fixture = Fixture::repository();
    assert_eq!(text(&shell(&fixture, "changed_surfaces")), "");
    fs::remove_file(fixture.0.join("APAGADO.md")).unwrap();
    assert_eq!(text(&shell(&fixture, "changed_surfaces")), "docs\n");
    fixture.write("application/nota.txt", "alterado\n");
    assert_eq!(
        text(&shell(&fixture, "changed_surfaces")),
        "application\ndocs\n"
    );
    fixture.write("desconhecido/a.bin", "x");
    assert_eq!(
        text(&shell(&fixture, "changed_surfaces")),
        "application\ndocs\nscripts\n"
    );
}

#[test]
fn resumo_compacto_recusa_resultado_invalido_e_preserva_o_formato() {
    let fixture = Fixture::new();
    let valid = fixture.write(
        "ok.json",
        r#"{"results":[{"check":"ruff","state":"passed","duration_ms":1234},
            {"check":"ox-a","state":"passed","duration_ms":null,"reused":true}],
            "profile_omitted":[{"check":"ox","reason":"fora"}],"product_acceptance":false}"#,
    );
    let output = shell(&fixture, "compact_summary \"$ROOT/ok.json\" /pub run");
    assert!(output.status.success());
    assert_eq!(
        text(&output),
        format!(
            "passed 1.2s ruff /pub/run--ruff--result.json.log\n\
             reused ? ox-a /pub/run--ox%2Da--result.json.log\n\
             omitted - ox fora\nresults {} product_acceptance=false\n",
            valid.display()
        )
    );
    fixture.write("ruim.json", "{\"results\":[");
    let output = shell(
        &fixture,
        "compact_summary \"$ROOT/ruim.json\" /pub run || exit 7",
    );
    assert_eq!(output.status.code(), Some(7));
    assert!(output.stdout.is_empty(), "{}", text(&output));
}
