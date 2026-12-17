//! Testes de integração do binário sobre fixtures sintéticas.
//!
//! Cada fixture cria um checkout falso e um pacote em `CARGO_TARGET_TMPDIR`, fora do
//! checkout real; nenhum arquivo do repositório é lido.

use std::fmt::Write as _;
use std::fs;
use std::os::unix::fs::{PermissionsExt, symlink};
use std::path::{Path, PathBuf};
use std::process::Command;
use std::sync::atomic::{AtomicUsize, Ordering};

use ox_verifier_package::sha256_hex;

static NEXT: AtomicUsize = AtomicUsize::new(0);

struct Fixture {
    root: PathBuf,
}

impl Fixture {
    fn new(name: &str) -> Self {
        let id = NEXT.fetch_add(1, Ordering::SeqCst);
        let root = Path::new(env!("CARGO_TARGET_TMPDIR"))
            .join(format!("vp-{}-{id}-{name}", std::process::id()));
        let _ = fs::remove_dir_all(&root);
        fs::create_dir_all(root.join("checkout")).unwrap();
        fs::create_dir_all(root.join("pacote")).unwrap();
        Self { root }
    }

    fn checkout(&self) -> PathBuf {
        self.root.join("checkout")
    }

    fn package(&self) -> PathBuf {
        self.root.join("pacote")
    }

    fn manifest(&self) -> PathBuf {
        self.root.join("manifesto.tsv")
    }
}

impl Drop for Fixture {
    fn drop(&mut self) {
        let locked = self.checkout().join("tools/auditor");
        let _ = fs::set_permissions(&locked, fs::Permissions::from_mode(0o755));
        let _ = fs::remove_dir_all(&self.root);
    }
}

fn write(path: &Path, content: &[u8]) {
    fs::create_dir_all(path.parent().unwrap()).unwrap();
    fs::write(path, content).unwrap();
}

#[derive(Clone)]
struct Item {
    path: String,
    role: &'static str,
    origin: String,
    content: Vec<u8>,
}

fn item(path: &str, role: &'static str, origin: &str, content: &str) -> Item {
    Item {
        path: path.to_owned(),
        role,
        origin: origin.to_owned(),
        content: content.as_bytes().to_vec(),
    }
}

/// Registro sintético de onde saem os recortes de pedido e critérios.
const RECORD: &str = "Pedido sintético: validar `src/alvo.rs`.\n\
                      - AC-01: alvo retorna 1 | método: teste | esperado: exit 0\n";

/// Bloco literal de uma linha de origem.
fn excerpt(path: &str, line: usize, body: &str) -> String {
    format!("=== origem: {path}, linhas {line}–{line} ===\n{body}\n=== fim ===\n")
}

struct Pkg {
    items: Vec<Item>,
    extra: Vec<String>,
}

impl Pkg {
    fn conforme() -> Self {
        let record = "recorte:sdd/tasks/FIXTURE-20990101.md";
        let line = |n: usize| RECORD.lines().nth(n - 1).unwrap();
        Self {
            items: vec![
                item(
                    "contrato/papel-verificador.md",
                    "contrato",
                    "recorte:sdd/workflow.md",
                    &excerpt("sdd/workflow.md", 1, "fonte sintetica"),
                ),
                item(
                    "pedido/pedido.md",
                    "pedido",
                    record,
                    &excerpt("sdd/tasks/FIXTURE-20990101.md", 1, line(1)),
                ),
                item(
                    "criterios/criterios.md",
                    "criterios",
                    record,
                    &excerpt("sdd/tasks/FIXTURE-20990101.md", 2, line(2)),
                ),
                item(
                    "regras/regras.md",
                    "regras",
                    "recorte:sdd/constitution.md",
                    &excerpt("sdd/constitution.md", 1, "fonte sintetica"),
                ),
                item(
                    "material/src/alvo.rs",
                    "material",
                    "copia:src/alvo.rs",
                    "pub fn alvo() -> u8 { 1 }\n",
                ),
                item(
                    "oraculo/tests/alvo.rs",
                    "oraculo",
                    "copia:tests/alvo.rs",
                    "#[test]\nfn um() {}\n",
                ),
                item(
                    "skills/software-testing/SKILL.md",
                    "skill",
                    "copia:.codex/skills/software-testing/SKILL.md",
                    "# Software Testing (fixture sintética)\n",
                ),
                item(
                    "limites/destino.md",
                    "limites",
                    "gerado",
                    "Destino opaco: saida/resultado.json\nSomente leitura.\n",
                ),
            ],
            extra: Vec::new(),
        }
    }

    fn set(&mut self, path: &str, replacement: Item) -> &mut Self {
        let slot = self.items.iter_mut().find(|i| i.path == path).unwrap();
        *slot = replacement;
        self
    }

    fn content(&mut self, path: &str, content: &[u8]) -> &mut Self {
        self.items
            .iter_mut()
            .find(|i| i.path == path)
            .unwrap()
            .content = content.to_vec();
        self
    }

    fn push(&mut self, extra: Item) -> &mut Self {
        self.items.push(extra);
        self
    }

    fn line(&mut self, line: &str) -> &mut Self {
        self.extra.push(line.to_owned());
        self
    }

    fn manifest_text(&self) -> String {
        let mut text =
            String::from("formato\tox-verifier-package/2\ntask\tFIXTURE-20990101\nrodada\t1\n");
        for i in &self.items {
            let _ = writeln!(
                text,
                "entrada\t{}\t{}\t{}\t{}",
                i.path,
                i.role,
                i.origin,
                sha256_hex(&i.content)
            );
        }
        for line in &self.extra {
            text.push_str(line);
            text.push('\n');
        }
        text
    }

    fn materialize_in(&self, fx: &Fixture, order: impl Iterator<Item = usize>) {
        let checkout = fx.checkout();
        for index in order {
            let i = &self.items[index];
            write(&fx.package().join(&i.path), &i.content);
            if let Some(source) = i.origin.strip_prefix("copia:") {
                write(&checkout.join(source), &i.content);
            } else if let Some(source) = i.origin.strip_prefix("recorte:") {
                let source = checkout.join(source);
                let record = source.ends_with("sdd/tasks/FIXTURE-20990101.md");
                let content = if record { RECORD } else { "fonte sintetica\n" };
                if !source.exists() {
                    write(&source, content.as_bytes());
                }
            }
        }
        fs::write(fx.manifest(), self.manifest_text()).unwrap();
    }

    fn materialize(&self, fx: &Fixture) {
        self.materialize_in(fx, 0..self.items.len());
    }
}

fn run_args(args: &[&std::ffi::OsStr]) -> (i32, String) {
    let output = Command::new(env!("CARGO_BIN_EXE_verifier-package"))
        .args(args)
        .output()
        .unwrap();
    (
        output.status.code().unwrap_or(-1),
        String::from_utf8(output.stdout).unwrap(),
    )
}

fn run_with(fx: &Fixture, package: &Path, checkout: &Path) -> (i32, String) {
    run_args(&[
        "check".as_ref(),
        "--manifest".as_ref(),
        fx.manifest().as_os_str(),
        "--package".as_ref(),
        package.as_os_str(),
        "--checkout".as_ref(),
        checkout.as_os_str(),
    ])
}

fn run(fx: &Fixture) -> (i32, String) {
    run_with(fx, &fx.package(), &fx.checkout())
}

fn codes(json: &str) -> Vec<String> {
    let key = "{\"codigo\": \"";
    json.lines()
        .filter_map(|line| line.find(key).map(|at| &line[at + key.len()..]))
        .map(|rest| rest[..rest.find('"').unwrap()].to_owned())
        .collect()
}

fn assert_valid(fx: &Fixture) -> String {
    let (code, out) = run(fx);
    assert_eq!(code, 0, "{out}");
    assert!(out.contains("\"status\": \"valid\""), "{out}");
    assert_eq!(codes(&out), Vec::<String>::new(), "{out}");
    out
}

fn assert_rejected(fx: &Fixture, expected: &str) -> String {
    let (code, out) = run(fx);
    assert_eq!(code, 1, "{out}");
    assert!(out.contains("\"status\": \"invalid\""), "{out}");
    assert!(out.contains("\"digest_pacote\": null"), "{out}");
    assert!(
        codes(&out).iter().any(|c| c == expected),
        "esperado {expected}: {out}"
    );
    out
}

fn rejects(
    name: &str,
    build: impl FnOnce(&mut Pkg),
    after: impl FnOnce(&Fixture),
    expected: &str,
) -> String {
    let fx = Fixture::new(name);
    let mut pkg = Pkg::conforme();
    build(&mut pkg);
    pkg.materialize(&fx);
    after(&fx);
    assert_rejected(&fx, expected)
}

// AC-01: pacotes conformes.

#[test]
fn aceita_pacote_conforme() {
    let fx = Fixture::new("conforme");
    Pkg::conforme().materialize(&fx);
    let out = assert_valid(&fx);
    let digest = out
        .lines()
        .find(|l| l.contains("\"digest_pacote\""))
        .unwrap();
    assert_eq!(
        digest.trim().len(),
        "\"digest_pacote\": \"\",".len() + 64,
        "{digest}"
    );
    assert_eq!(out.matches("{\"caminho\":").count(), 8);
}

#[test]
fn aceita_material_com_excecao_declarada() {
    let fx = Fixture::new("excecao");
    let mut pkg = Pkg::conforme();
    pkg.push(item(
        "material/notas.md",
        "material",
        "gerado",
        "O pedido trata do item T-7.\n",
    ))
    .line("excecao\tmaterial/notas.md\titem-tn\t1\tobjeto do pedido");
    pkg.materialize(&fx);
    assert_valid(&fx);
}

#[test]
fn aceita_perfil_como_material_com_excecao() {
    let fx = Fixture::new("perfil-material");
    let mut pkg = Pkg::conforme();
    pkg.push(item(
        "material/perfil.toml",
        "material",
        "copia:.codex/agents/ec_verificador.toml",
        "name = \"ec_verificador\"\n",
    ))
    .line("excecao\tmaterial/perfil.toml\tperfil\t1\tpedido sobre governança de agentes");
    pkg.materialize(&fx);
    assert_valid(&fx);
}

#[test]
fn aceita_material_binario() {
    let fx = Fixture::new("binario");
    let mut pkg = Pkg::conforme();
    pkg.push(Item {
        path: "material/captura.bin".into(),
        role: "material",
        origin: "gerado".into(),
        content: vec![0xff, 0x00, 0xfe],
    });
    pkg.materialize(&fx);
    let out = assert_valid(&fx);
    assert!(
        out.contains(
            "\"caminho\": \"material/captura.bin\", \"papel\": \"material\", \"origem\": \"gerado\""
        ),
        "{out}"
    );
    assert!(out.contains("\"bytes\": 3, \"textual\": false"), "{out}");
}

// AC-02: estrutura do pacote.

#[test]
fn rejeita_arquivo_ausente() {
    rejects(
        "ausente",
        |_| {},
        |fx| fs::remove_file(fx.package().join("regras/regras.md")).unwrap(),
        "arquivo-ausente",
    );
}

#[test]
fn rejeita_arquivo_inesperado() {
    rejects(
        "inesperado",
        |_| {},
        |fx| write(&fx.package().join("material/extra.rs"), b"// extra\n"),
        "arquivo-inesperado",
    );
}

#[test]
fn rejeita_diretorio_inesperado() {
    rejects(
        "dir-vazio",
        |_| {},
        |fx| fs::create_dir_all(fx.package().join("vazio/sub")).unwrap(),
        "diretorio-inesperado",
    );
}

#[test]
fn rejeita_hash_divergente() {
    rejects(
        "hash",
        |_| {},
        |fx| {
            write(
                &fx.package().join("pedido/pedido.md"),
                b"Pedido alterado.\n",
            );
        },
        "hash-divergente",
    );
}

#[test]
fn rejeita_link_simbolico_no_pacote() {
    rejects(
        "link",
        |_| {},
        |fx| {
            let target = fx.package().join("regras/regras.md");
            let copy = fs::read(&target).unwrap();
            write(&fx.root.join("fora.md"), &copy);
            fs::remove_file(&target).unwrap();
            symlink(fx.root.join("fora.md"), &target).unwrap();
        },
        "link-simbolico",
    );
}

#[test]
fn rejeita_pacote_que_e_link_simbolico() {
    let fx = Fixture::new("pacote-link");
    Pkg::conforme().materialize(&fx);
    let alias = fx.root.join("alias");
    symlink(fx.package(), &alias).unwrap();
    let (code, out) = run_with(&fx, &alias, &fx.checkout());
    assert_eq!(code, 1, "{out}");
    assert!(codes(&out).contains(&"link-simbolico".to_owned()), "{out}");
}

#[test]
fn rejeita_tipo_especial() {
    rejects(
        "fifo",
        |_| {},
        |fx| {
            // FIFO via mkfifo (coreutils): sem limite de 108 bytes de caminho de socket.
            let status = Command::new("mkfifo")
                .arg(fx.package().join("material/fifo"))
                .status()
                .unwrap();
            assert!(status.success(), "mkfifo falhou");
        },
        "tipo-nao-suportado",
    );
}

// AC-03: manifesto.

#[test]
fn rejeita_caminho_com_componente_pai() {
    let fx = Fixture::new("pai");
    let mut pkg = Pkg::conforme();
    pkg.materialize(&fx);
    pkg.line(&format!(
        "entrada\t../fora.md\tmaterial\tgerado\t{}",
        sha256_hex(b"x")
    ));
    fs::write(fx.manifest(), pkg.manifest_text()).unwrap();
    assert_rejected(&fx, "caminho-invalido");
}

#[test]
fn rejeita_manifesto_sem_formato() {
    let fx = Fixture::new("sem-formato");
    let pkg = Pkg::conforme();
    pkg.materialize(&fx);
    let text = pkg
        .manifest_text()
        .replacen("formato\tox-verifier-package/2\n", "", 1);
    fs::write(fx.manifest(), text).unwrap();
    assert_rejected(&fx, "manifesto-sem-formato");
}

// AC-04: completude.

#[test]
fn rejeita_papel_obrigatorio_ausente() {
    let fx = Fixture::new("sem-limites");
    let mut pkg = Pkg::conforme();
    pkg.items.retain(|i| i.role != "limites");
    pkg.materialize(&fx);
    let out = assert_rejected(&fx, "papel-obrigatorio-ausente");
    assert!(out.contains("\"detalhe\": \"limites\""), "{out}");
}

#[test]
fn rejeita_sem_skill_software_testing() {
    rejects(
        "sem-skill",
        |p| {
            p.set(
                "skills/software-testing/SKILL.md",
                item(
                    "skills/rust/SKILL.md",
                    "skill",
                    "copia:.codex/skills/rust/SKILL.md",
                    "# Rust\n",
                ),
            );
        },
        |_| {},
        "skill-obrigatoria-ausente",
    );
}

// AC-05: origens vedadas e excluídas.

#[test]
fn regressao_kit_vedado_sem_acesso_ao_sistema_de_arquivos() {
    let fx = Fixture::new("kit");
    let mut pkg = Pkg::conforme();
    pkg.push(item(
        "material/kit.md",
        "material",
        "copia:tools/auditor/segredo.md",
        "conteúdo\n",
    ));
    pkg.materialize(&fx);
    let kit = fx.checkout().join("tools/auditor");
    fs::set_permissions(&kit, fs::Permissions::from_mode(0o000)).unwrap();
    let out = assert_rejected(&fx, "origem-vedada");
    let found = codes(&out);
    assert!(
        !found
            .iter()
            .any(|c| c == "origem-inacessivel" || c == "origem-ausente"),
        "{out}"
    );
    assert!(
        !out.contains("segredo") && !out.contains("tools/auditor"),
        "caminho vedado reproduzido: {out}"
    );
}

#[test]
fn rejeita_kit_em_caixa_variante() {
    rejects(
        "kit-caixa",
        |p| {
            p.push(item(
                "material/kit.md",
                "material",
                "copia:TOOLS/Auditor/x.md",
                "x\n",
            ));
        },
        |_| {},
        "origem-vedada",
    );
}

#[test]
fn rejeita_kit_como_caminho_do_pacote_sem_enumerar() {
    let out = rejects(
        "kit-pacote",
        |p| {
            p.push(item("tools/auditor/x.md", "material", "gerado", "x\n"));
        },
        |fx| {
            write(
                &fx.package().join("tools/auditor/interno/nao-listar.md"),
                b"y\n",
            );
        },
        "origem-vedada",
    );
    assert!(
        !out.contains("nao-listar") && !out.contains("tools/auditor"),
        "{out}"
    );
}

#[test]
fn regressao_registro_integral_de_task() {
    rejects(
        "registro",
        |p| {
            p.set(
                "pedido/pedido.md",
                item(
                    "pedido/pedido.md",
                    "pedido",
                    "copia:sdd/tasks/FIXTURE-20990101.md",
                    "## 7. Execução\n",
                ),
            );
        },
        |_| {},
        "origem-excluida",
    );
}

#[test]
fn regressao_parecer_anterior() {
    rejects(
        "parecer",
        |p| {
            p.push(item(
                "oraculo/anterior.md",
                "oraculo",
                "copia:sdd/tasks/FIXTURE-20990101.review.md",
                "C1 ACEITA\n",
            ));
        },
        |_| {},
        "origem-excluida",
    );
}

#[test]
fn regressao_saida_bruta_da_execucao() {
    rejects(
        "bruto",
        |p| {
            p.push(item(
                "oraculo/log.txt",
                "oraculo",
                "copia:.local/tasks/FIXTURE-20990101/teste.log",
                "ok\n",
            ));
        },
        |_| {},
        "origem-excluida",
    );
}

#[test]
fn rejeita_historico_de_verificacao() {
    rejects(
        "verificacao",
        |p| {
            p.push(item(
                "configuracao/m.sha256",
                "configuracao",
                "copia:sdd/tasks/FIXTURE-20990101/verificacao/m.sha256",
                "x\n",
            ));
        },
        |_| {},
        "origem-excluida",
    );
}

#[test]
fn rejeita_configuracao_de_agente_nao_classificada() {
    rejects(
        "claude",
        |p| {
            p.push(item(
                "configuracao/s.json",
                "configuracao",
                "copia:.claude/settings.json",
                "{}\n",
            ));
        },
        |_| {},
        "origem-excluida",
    );
}

#[test]
fn rejeita_perfil_sem_excecao() {
    rejects(
        "perfil",
        |p| {
            p.push(item(
                "material/p.toml",
                "material",
                "copia:.codex/agents/x.toml",
                "name = \"x\"\n",
            ));
        },
        |_| {},
        "origem-restrita",
    );
}

// AC-06: material atual e origem preservada.

#[test]
fn rejeita_copia_divergente() {
    rejects(
        "divergente",
        |_| {},
        |fx| {
            write(
                &fx.checkout().join("src/alvo.rs"),
                b"pub fn alvo() -> u8 { 2 }\n",
            );
        },
        "copia-divergente",
    );
}

#[test]
fn rejeita_origem_ausente() {
    rejects(
        "origem-ausente",
        |_| {},
        |fx| fs::remove_file(fx.checkout().join("sdd/constitution.md")).unwrap(),
        "origem-ausente",
    );
}

#[test]
fn rejeita_origem_com_link() {
    rejects(
        "origem-link",
        |_| {},
        |fx| {
            let src = fx.checkout().join("src");
            fs::rename(&src, fx.checkout().join("real")).unwrap();
            symlink(fx.checkout().join("real"), &src).unwrap();
        },
        "origem-com-link",
    );
}

#[test]
fn rejeita_origem_nao_regular() {
    rejects(
        "origem-dir",
        |p| {
            p.push(item("material/dir.txt", "material", "recorte:src", "x\n"));
        },
        |_| {},
        "origem-invalida",
    );
}

// AC-07: marcadores complementares.

#[test]
fn rejeita_item_de_trabalho_no_pedido() {
    rejects(
        "item",
        |p| {
            p.content("pedido/pedido.md", b"Ver T-3.\n");
        },
        |_| {},
        "marcador-excluido",
    );
}

#[test]
fn rejeita_perfil_nos_criterios() {
    rejects(
        "perfil-criterio",
        |p| {
            p.content("criterios/criterios.md", b"rodado por ec_implementador\n");
        },
        |_| {},
        "marcador-excluido",
    );
}

#[test]
fn rejeita_secao_de_execucao_no_pedido() {
    rejects(
        "secao",
        |p| {
            p.content("pedido/pedido.md", b"## 7. Execu\xc3\xa7\xc3\xa3o\nfeito\n");
        },
        |_| {},
        "marcador-excluido",
    );
}

#[test]
fn rejeita_marcador_em_material_sem_excecao() {
    rejects(
        "material-marcador",
        |p| {
            p.push(item("material/n.md", "material", "gerado", "T-9\n"));
        },
        |_| {},
        "marcador-excluido",
    );
}

#[test]
fn rejeita_excecao_fora_de_material() {
    let out = rejects(
        "excecao-pedido",
        |p| {
            p.content("pedido/pedido.md", b"T-4\n")
                .line("excecao\tpedido/pedido.md\titem-tn\t1\tmotivo");
        },
        |_| {},
        "excecao-fora-de-material",
    );
    assert!(
        codes(&out).contains(&"marcador-excluido".to_owned()),
        "{out}"
    );
}

#[test]
fn rejeita_excecao_sem_uso() {
    rejects(
        "excecao-sem-uso",
        |p| {
            p.line("excecao\tmaterial/src/alvo.rs\titem-tn\t1\tmotivo");
        },
        |_| {},
        "excecao-sem-uso",
    );
}

#[test]
fn rejeita_controle_nao_utf8() {
    rejects(
        "nao-utf8",
        |p| {
            p.content("pedido/pedido.md", &[0xff, 0xfe]);
        },
        |_| {},
        "texto-invalido",
    );
}

// AC-08: saída determinística e erros explícitos.

#[test]
fn saida_deterministica_independe_da_ordem_de_criacao() {
    let pkg = Pkg::conforme();
    let first = Fixture::new("ordem-a");
    pkg.materialize_in(&first, 0..pkg.items.len());
    let second = Fixture::new("ordem-b");
    pkg.materialize_in(&second, (0..pkg.items.len()).rev());
    let a1 = run(&first);
    let a2 = run(&first);
    let b = run(&second);
    assert_eq!(a1, a2);
    assert_eq!(a1, b);
    let invalid = Fixture::new("ordem-c");
    pkg.materialize(&invalid);
    write(&invalid.package().join("z.md"), b"z\n");
    write(&invalid.package().join("a.md"), b"a\n");
    let (_, out) = run(&invalid);
    let found = codes(&out);
    let mut sorted = found.clone();
    sorted.sort();
    assert_eq!(found, sorted);
    assert!(
        !out.contains(invalid.root.to_str().unwrap()),
        "caminho absoluto na saída: {out}"
    );
}

#[test]
fn erro_de_uso_e_json_com_exit_2() {
    for args in [
        vec![],
        vec!["verificar"],
        vec!["check", "--manifest"],
        vec!["check", "--x", "y"],
        vec!["check", "--package", "a"],
    ] {
        let os: Vec<&std::ffi::OsStr> = args.iter().map(AsRef::as_ref).collect();
        let (code, out) = run_args(&os);
        assert_eq!(code, 2, "{args:?}: {out}");
        assert!(
            out.contains("\"status\": \"error\"") && out.contains("\"uso-invalido\""),
            "{out}"
        );
    }
    let (code, out) = run_args(&["--help".as_ref()]);
    assert_eq!(code, 0);
    assert!(out.starts_with("uso:"));
}

#[test]
fn erro_pacote_ausente_e_manifesto_ilegivel() {
    let fx = Fixture::new("erros");
    Pkg::conforme().materialize(&fx);
    let (code, out) = run_with(&fx, &fx.root.join("nao-existe"), &fx.checkout());
    assert_eq!(code, 2, "{out}");
    assert!(out.contains("\"pacote-ausente\""), "{out}");
    fs::remove_file(fx.manifest()).unwrap();
    let (code, out) = run(&fx);
    assert_eq!(code, 2, "{out}");
    assert!(out.contains("\"manifesto-ilegivel\""), "{out}");
}

#[test]
fn rejeita_pacote_dentro_do_checkout_e_nao_caminha_checkout() {
    let fx = Fixture::new("no-checkout");
    Pkg::conforme().materialize(&fx);
    let inner = fx.checkout().join("pacote");
    fs::rename(fx.package(), &inner).unwrap();
    let (code, out) = run_with(&fx, &inner, &fx.checkout());
    assert_eq!(code, 1, "{out}");
    assert!(
        codes(&out).contains(&"pacote-no-checkout".to_owned()),
        "{out}"
    );
    let (code, out) = run_with(&fx, &fx.root, &fx.checkout());
    assert_eq!(code, 1, "{out}");
    assert!(
        !codes(&out).iter().any(|c| c == "arquivo-inesperado"),
        "caminhou o checkout: {out}"
    );
}

#[test]
fn entrada_arbitraria_nao_causa_panico() {
    let fx = Fixture::new("arbitraria");
    Pkg::conforme().materialize(&fx);
    let mut state: u32 = 0x9e37_79b9;
    for round in 0..64 {
        let bytes: Vec<u8> = (0..(round * 7))
            .map(|_| {
                state ^= state << 13;
                state ^= state >> 17;
                state ^= state << 5;
                u8::try_from(state % 251).unwrap()
            })
            .collect();
        let mut text = Pkg::conforme().manifest_text().into_bytes();
        text.extend_from_slice(&bytes);
        fs::write(fx.manifest(), &text).unwrap();
        let (code, out) = run(&fx);
        assert!(code == 0 || code == 1, "rodada {round}: exit {code}: {out}");
        if code == 0 {
            assert!(
                bytes.iter().all(|b| *b == b'\n'),
                "rodada {round}: aceitou lixo: {out}"
            );
        }
    }
}

// AC-09: contrato de envio fail-closed.

#[test]
fn envio_liberado_somente_com_valid_e_digest() {
    let fx = Fixture::new("envio");
    Pkg::conforme().materialize(&fx);
    let valid = assert_valid(&fx);
    assert!(!valid.contains("\"digest_pacote\": null"), "{valid}");
    write(&fx.package().join("extra.md"), b"extra\n");
    let (code, out) = run(&fx);
    assert_ne!(code, 0, "{out}");
    assert!(out.contains("\"digest_pacote\": null"), "{out}");
}
