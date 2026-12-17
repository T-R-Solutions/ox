//! Regressões do executor: pedido fechado, vetos da cópia, resposta sem nomes e isolamento real.

use std::ffi::OsString;
use std::fs;
use std::os::unix::fs::{PermissionsExt, symlink};
use std::path::{Path, PathBuf};
use std::process::{Child, Command};
use std::sync::atomic::{AtomicU32, Ordering};
use std::thread::sleep;
use std::time::{Duration, Instant};

use ox_executor_ac09::catalogo::Item;
use ox_executor_ac09::isolamento::{self, Isolamento, Saida};
use ox_executor_ac09::pacote::Pacote;
use ox_executor_ac09::pedido::{self, Recusa};
use ox_executor_ac09::resultado::{self, Estado};
use ox_executor_ac09::{copia, ligado, servico, sha256_hex, sonda};

const VALOR: &str = "0f1e2d3c4b5a69788796a5b4c3d2e1f00123456789abcdef0011223344556677";
const EXECUTOR: &str = env!("CARGO_BIN_EXE_executor-ac09");

static CONTADOR: AtomicU32 = AtomicU32::new(0);

/// Diretório temporário próprio, removido no fim do teste.
struct Pasta(PathBuf);

impl Pasta {
    fn nova() -> Self {
        let n = CONTADOR.fetch_add(1, Ordering::Relaxed);
        let caminho =
            std::env::temp_dir().join(format!("executor-ac09-{}-{n}", std::process::id()));
        fs::create_dir(&caminho).expect("pasta temporária nova");
        Self(caminho)
    }

    fn escrever(&self, nome: &str, texto: &str) -> PathBuf {
        let caminho = self.0.join(nome);
        fs::create_dir_all(caminho.parent().expect("pai")).expect("pastas");
        fs::write(&caminho, texto).expect("escrita");
        caminho
    }
}

impl Drop for Pasta {
    fn drop(&mut self) {
        let _ = fs::remove_dir_all(&self.0);
    }
}

fn corpo(linhas: &str) -> Vec<u8> {
    format!("ox-executor-ac09/1\nvalor {VALOR}\n{linhas}fim\n").into_bytes()
}

#[test]
fn hash_confere_com_vetores_publicados() {
    assert_eq!(
        sha256_hex(b"abc"),
        "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"
    );
    assert_eq!(ligado("a", b"bc"), sha256_hex(b"abc"));
}

#[test]
fn aceita_somente_itens_do_catalogo() {
    let pedido = pedido::interpretar(
        &corpo("executar input-ausente 33\nexecutar atual\nexecutar validador-anterior\nexecutar link-quebrado\n"),
        33,
    )
    .expect("pedido válido");
    assert_eq!(pedido.valor, VALOR);
    assert_eq!(
        pedido.itens,
        [
            Item::InputAusente(33),
            Item::Atual,
            Item::ValidadorAnterior,
            Item::LinkQuebrado
        ]
    );
}

#[test]
fn recusa_comando_caminho_codigo_e_formas_proximas() {
    for linha in [
        "executar sh -c id",
        "executar /bin/true",
        "executar ../../fora",
        "executar atual; id",
        "executar atual ",
        "executar  atual",
        "executar ATUAL",
        "executar input-ausente 0",
        "executar input-ausente 34",
        "executar input-ausente 01",
        "executar input-ausente +1",
        "executar input-ausente sdd/x",
        "executar input-ausente",
    ] {
        assert_eq!(
            pedido::interpretar(&corpo(&format!("{linha}\n")), 33),
            Err(Recusa::ItemForaDoCatalogo),
            "{linha}"
        );
    }
    for linha in [
        "comando id",
        "ler sdd/project.md",
        "",
        " executar atual",
        "valor x",
    ] {
        assert_eq!(
            pedido::interpretar(&corpo(&format!("executar atual\n{linha}\n")), 33),
            Err(Recusa::LinhaNaoReconhecida),
            "{linha:?}"
        );
    }
    assert_eq!(pedido::interpretar(&corpo(""), 33), Err(Recusa::SemItens));
    assert_eq!(
        pedido::interpretar(&corpo(&"executar atual\n".repeat(7)), 33),
        Err(Recusa::ItensDemais)
    );
    assert_eq!(
        pedido::interpretar(b"ox-executor-ac09/2\nfim\n", 33),
        Err(Recusa::FormatoDesconhecido)
    );
    for valor in [
        "0".repeat(64),
        VALOR.to_uppercase(),
        VALOR[1..].to_owned(),
        format!("{VALOR}0"),
        "$(id)".to_owned(),
    ] {
        let texto = format!("ox-executor-ac09/1\nvalor {valor}\nexecutar atual\nfim\n");
        assert_eq!(
            pedido::interpretar(texto.as_bytes(), 33),
            Err(Recusa::ValorInvalido),
            "{valor}"
        );
    }
}

#[test]
fn leitura_do_pedido_nao_segue_link_nem_bloqueia() {
    let pasta = Pasta::nova();
    let segredo = pasta.escrever("segredo", "conteudo");
    let link = pasta.0.join("pedido-1.txt");
    symlink(&segredo, &link).expect("link");
    assert_eq!(pedido::ler(&link), Err(Recusa::NaoEArquivoComum));
    let fifo = pasta.0.join("pedido-2.txt");
    assert!(
        Command::new("mkfifo")
            .arg(&fifo)
            .status()
            .expect("mkfifo")
            .success()
    );
    assert_eq!(pedido::ler(&fifo), Err(Recusa::NaoEArquivoComum));
    let pasta_com_nome = pasta.0.join("pedido-3.txt");
    fs::create_dir(&pasta_com_nome).expect("pasta");
    assert_eq!(pedido::ler(&pasta_com_nome), Err(Recusa::NaoEArquivoComum));
    let grande = pasta.escrever("pedido-4.txt", &"x".repeat(2049));
    assert_eq!(pedido::ler(&grande), Err(Recusa::TamanhoExcedido));
    let exato = pasta.escrever("pedido-5.txt", &"x".repeat(2048));
    assert_eq!(pedido::ler(&exato).map(|d| d.len()), Ok(2048));
}

#[test]
fn lista_da_copia_veta_antes_de_ler() {
    for ok in [
        "AGENTS.md",
        "tools/governance/x.py",
        "sdd/tasks/A B.md",
        ".codex/config.toml",
    ] {
        assert!(copia::permitido(ok), "{ok}");
    }
    for nao in [
        "",
        "/etc/passwd",
        "../x",
        "a/../b",
        "./a",
        "a//b",
        "a/",
        "a\nb",
        "tools/auditor",
        "tools/auditor/x",
        "TOOLS/Auditor/x",
        "material/tools/auditor/x",
        ".git/HEAD",
        "a/.git/config",
        ".local/x",
        ".cache/x",
    ] {
        assert!(!copia::permitido(nao), "{nao:?}");
    }
    let erro = copia::lista(b"AGENTS.md\0tools/auditor/x\0").expect_err("lista vedada");
    assert_eq!(erro, "caminho recusado na posição 2");
    assert!(copia::lista(b"").is_err());
    assert!(copia::lista(b"a\0a\0").is_err());
}

#[test]
fn copia_recusa_link_em_qualquer_componente() {
    let pasta = Pasta::nova();
    pasta.escrever("origem/real/a.txt", "a");
    symlink(pasta.0.join("origem/real"), pasta.0.join("origem/atalho")).expect("link");
    let origem = pasta.0.join("origem");
    let destino = pasta.0.join("destino");
    assert_eq!(
        copia::copiar(&origem, &destino, &["real/a.txt".to_owned()]),
        Ok(())
    );
    assert_eq!(
        copia::copiar(&origem, &destino, &["atalho/a.txt".to_owned()]),
        Err("cópia do item 1: link simbólico".to_owned())
    );
    assert_eq!(copia::arvore(&destino), Ok(vec!["real/a.txt".to_owned()]));
}

const TEMPOS: &str = r#"{
  "group": "all",
  "discovered": 4,
  "executed": 4,
  "failures": 1,
  "errors": 0,
  "skipped": 2,
  "tests": [
    {
      "test": "test_m.C.test_a",
      "group": "fast",
      "seconds": 0.1
    },
    {
      "test": "test_m.C.test_b",
      "group": "fast",
      "seconds": 0.1
    },
    {
      "test": "test_m.C.test_c",
      "group": "fast",
      "seconds": 0.1
    },
    {
      "test": "oculto.C.test_d",
      "group": "fast",
      "seconds": 0.1
    }
  ]
}
"#;

fn relatorio() -> String {
    let barra = "=".repeat(70);
    [
        "test_a (test_m.C.test_a) ... ok",
        "test_b (test_m.C.test_b)",
        "Descrição. ... skipped 'sem ferramenta'",
        "test_d (oculto.C.test_d) ... skipped 'x'",
        "FAIL: isto é saída de outro comando (test_m.C.test_a)",
        &barra,
        "FAIL: test_c (test_m.C.test_c) (nome='segredo.md')",
        "AssertionError: FAIL: segredo.md",
        "",
    ]
    .join("\n")
}

#[test]
fn estados_vem_do_relatorio_e_nao_de_texto_parecido() {
    let suites = resultado::suites(TEMPOS, &relatorio()).expect("totais");
    assert_eq!(
        (
            suites.executados,
            suites.falhas,
            suites.erros,
            suites.ignorados
        ),
        (4, 1, 0, 2)
    );
    assert_eq!(suites.testes["test_m.C.test_a"], Estado::Ok);
    assert_eq!(suites.testes["test_m.C.test_b"], Estado::Ignorado);
    assert_eq!(suites.testes["test_m.C.test_c"], Estado::Falha);
    assert_eq!(resultado::suites("", &relatorio()), None);
}

fn pacote(pasta: &Pasta) -> PathBuf {
    pasta.escrever(
        "pacote/REPRESENTACOES.tsv",
        "caminho\toriginal\nmaterial/sdd/r.md\tsdd/r.md\n",
    );
    pasta.escrever(
        "pacote/insumos/ac09/atestado-inputs-ausentes.tsv",
        "registro\tinput\tcaminho\nX\tI-1\tsdd/ausente.md\n",
    );
    pasta.escrever("pacote/insumos/ac09/ferramentas/gitleaks", "binario");
    pasta.escrever(
        "pacote/insumos/ac09/antes/sdd/tools/validate.py",
        "anterior",
    );
    pasta.escrever("pacote/material/sdd/tools/validate.py", "atual");
    pasta.escrever("pacote/material/sdd/r.md", "representado");
    pasta.escrever("pacote/material/scripts/README.md", "texto\n");
    pasta.escrever(
        "pacote/material/sdd/tools/tests/test_m.py",
        "class C(Base):\n    def test_a(self):\n    def test_b(self):\n    def test_c(self):\n",
    );
    for suite in ["tools/governance/tests", "scripts/tests"] {
        pasta.escrever(&format!("pacote/material/{suite}/apoio.txt"), "");
    }
    pasta.0.join("pacote")
}

#[test]
fn relatos_nao_expoem_nome_fora_do_pacote() {
    let pasta = Pasta::nova();
    let pacote = Pacote::abrir(&pacote(&pasta)).expect("pacote");
    assert!(pacote.conhece_teste("test_m.C.test_a"));
    for nao in [
        "test_m.D.test_a",
        "test_m.C.test_z",
        "oculto.C.test_a",
        "C.test_a",
        "",
    ] {
        assert!(!pacote.conhece_teste(nao), "{nao}");
    }
    let saida = Saida {
        codigo: Some(1),
        segundos: 3,
    };
    let suites = resultado::suites(TEMPOS, &relatorio());
    let texto = servico::relato_suites(&saida, suites.as_ref(), &pacote);
    assert!(
        texto.contains("run-tests exit 1 segundos 3 executados 4 falhas 1 erros 0 ignorados 2\n")
    );
    assert!(texto.contains("teste falha test_m.C.test_c\n"));
    assert!(texto.contains("testes-fora-do-pacote 1\n"));
    assert!(
        !texto.contains("segredo") && !texto.contains("oculto"),
        "{texto}"
    );

    let check = servico::relato_check_ox(&saida, "FAIL: segredo.md: x\nPASS: nada\n", VALOR);
    assert!(check.starts_with("check-ox exit 1 falhas 1 "));
    assert!(check.contains(&ligado(VALOR, b"FAIL: segredo.md: x")));
    assert!(!check.contains("segredo"), "{check}");
}

#[test]
fn sonda_distingue_presente_de_ausente() {
    let aqui = OsString::from("/usr/bin/env");
    let texto = sonda::relatar(&[aqui, OsString::from("/nao/existe")]);
    assert!(texto.starts_with("presente\nausente\nrede-"), "{texto}");
}

#[test]
fn isolamento_esconde_o_que_nao_foi_ligado() {
    let pasta = Pasta::nova();
    pasta.escrever("copia/dentro.txt", "dentro");
    let isca = pasta.escrever("fora/isca", "ISCA");
    symlink(&isca, pasta.0.join("copia/atalho")).expect("link");
    let copia = pasta.0.join("copia");
    let isolamento = Isolamento {
        copia: &copia,
        executor: Path::new(EXECUTOR),
        ferramentas: None,
    };
    let rodar = |nome: &str, comando: &[&str]| {
        let (saida, erro) = (
            pasta.0.join(format!("{nome}.out")),
            pasta.0.join(format!("{nome}.err")),
        );
        let fim = isolamento
            .rodar(comando, &saida, &erro, Duration::from_secs(20))
            .expect("bwrap");
        (fim.codigo, fs::read_to_string(saida).expect("saída"))
    };
    let isca_texto = isca.to_str().expect("utf-8");
    let mut sonda = Isolamento::sonda().to_vec();
    sonda.extend(["/ox/dentro.txt", isca_texto, env!("CARGO_MANIFEST_DIR")]);
    assert_eq!(
        rodar("sonda", &sonda),
        (
            Some(0),
            "presente\nausente\nausente\nrede-fechada\n".to_owned()
        )
    );
    assert_eq!(
        rodar("dentro", &["cat", "/ox/dentro.txt"]),
        (Some(0), "dentro".to_owned())
    );
    for alvo in [isca_texto, "/ox/atalho", "/home", "/etc/passwd", "/root"] {
        assert_eq!(
            rodar(&sha256_hex(alvo.as_bytes()), &["cat", alvo]),
            (Some(1), String::new()),
            "{alvo}"
        );
    }
    // O isolamento tem PIDs próprios: só o init do bwrap e o próprio comando.
    let (_, processos) = rodar("pids", &["ls", "/proc"]);
    let vivos = processos
        .lines()
        .filter(|l| l.bytes().all(|b| b.is_ascii_digit()))
        .count();
    assert!(vivos <= 2, "{vivos} processos visíveis");
    let args = isolamento::argumentos(&copia, Path::new(EXECUTOR), None, None);
    assert!(args.contains(&OsString::from("--unshare-all")));
    assert!(!args.contains(&OsString::from("--share-net")));
}

#[test]
fn limite_de_tempo_encerra_o_comando() {
    let pasta = Pasta::nova();
    fs::create_dir(pasta.0.join("copia")).expect("cópia");
    let copia = pasta.0.join("copia");
    let isolamento = Isolamento {
        copia: &copia,
        executor: Path::new(EXECUTOR),
        ferramentas: None,
    };
    let saida = isolamento
        .rodar(
            &["sleep", "30"],
            &pasta.0.join("o"),
            &pasta.0.join("e"),
            Duration::from_millis(300),
        )
        .expect("bwrap");
    assert_eq!(saida.codigo, None);
    assert!(saida.segundos < 10);
}

#[test]
fn ancestrais_incluem_o_proprio_processo() {
    let pid = std::process::id();
    assert_eq!(servico::ancestrais(pid).first().map(|(p, _)| *p), Some(pid));
    assert_eq!(servico::ancestrais(0), []);
}

/// Executor real em processo próprio, sobre um repositório mínimo sem os dois programas.
struct Sessao {
    pasta: Pasta,
    processo: Child,
}

impl Sessao {
    fn comando(pasta: &Pasta) -> Command {
        let pacote = pacote(pasta);
        for (nome, texto) in [
            ("sdd/tools/validate.py", "atual"),
            ("sdd/r.md", "registro inteiro"),
            ("sdd/ausente.md", "conteudo ausente"),
            ("sdd/nome-sigiloso.md", "conteudo sigiloso"),
            ("scripts/README.md", "texto\n"),
        ] {
            pasta.escrever(&format!("origem/{nome}"), texto);
        }
        for nome in ["troca/pedidos", "troca/respostas", "privado"] {
            fs::create_dir_all(pasta.0.join(nome)).expect("pastas");
        }
        pasta.escrever("isca", "ISCA");
        pasta.escrever(
            "lista",
            "sdd/tools/validate.py\0sdd/r.md\0sdd/ausente.md\0sdd/nome-sigiloso.md\0scripts/README.md\0",
        );
        let mut comando = Command::new(EXECUTOR);
        comando.arg("servir").arg("--pacote").arg(pacote);
        for nome in ["origem", "lista", "troca", "privado", "isca"] {
            comando.arg(format!("--{nome}")).arg(pasta.0.join(nome));
        }
        comando
    }

    fn abrir() -> Self {
        let pasta = Pasta::nova();
        let processo = Self::comando(&pasta).spawn().expect("executor");
        let sessao = Self { pasta, processo };
        sessao.esperar("pronto.txt");
        sessao
    }

    fn esperar(&self, nome: &str) -> String {
        let caminho = self.pasta.0.join("troca/respostas").join(nome);
        let prazo = Instant::now() + Duration::from_secs(40);
        while !caminho.exists() {
            assert!(Instant::now() < prazo, "{nome} não publicado");
            sleep(Duration::from_millis(50));
        }
        fs::read_to_string(caminho).expect("resposta")
    }

    fn pedir(&self, n: usize, dados: &[u8]) -> String {
        fs::write(
            self.pasta.0.join(format!("troca/pedidos/pedido-{n}.txt")),
            dados,
        )
        .expect("pedido");
        self.esperar(&format!("resposta-{n}.txt"))
    }
}

impl Drop for Sessao {
    fn drop(&mut self) {
        let _ = self.processo.kill();
        let _ = self.processo.wait();
    }
}

#[test]
fn sessao_executa_recusa_e_nao_vaza() {
    let mut sessao = Sessao::abrir();
    let gitleaks = ".local/tasks/VARREDURA-20261204/recovery-r4/scanner-runtime/gitleaks";
    let modo = fs::metadata(sessao.pasta.0.join("privado/base").join(gitleaks))
        .expect("gitleaks na base")
        .permissions()
        .mode();
    assert_eq!(modo & 0o777, 0o755);
    let texto = sessao.pedir(1, &corpo("executar atual\nexecutar input-ausente 1\n"));
    for linha in [
        "estado executado",
        "execucao 1 atual",
        "execucao 2 input-ausente 1",
        "sonda controle-positivo presente",
        "sonda isca ausente",
        "sonda checkout ausente",
        "sonda pacote ausente",
        "sonda troca ausente",
        "sonda privado ausente",
        "sonda kit-na-copia ausente",
        "sonda git-na-copia ausente",
        "sonda rede rede-fechada",
        "copia-inalterada sim",
        "atestado 1 removido",
    ] {
        assert!(texto.lines().any(|l| l == linha), "{linha}\n{texto}");
    }
    // Sem os programas no repositório mínimo, o Python falha e nenhum total é inventado.
    assert!(texto.contains("check-ox exit 2 falhas 0 "));
    assert!(texto.contains("run-tests exit 2 ") && texto.contains(" totais indisponiveis\n"));
    let igual = format!("igual {} sdd/tools/validate.py\n", ligado(VALOR, b"atual"));
    let original = format!(
        "original {} sdd/r.md\n",
        ligado(VALOR, sha256_hex(b"registro inteiro").as_bytes())
    );
    let atestado = format!(
        "atestado 1 {}\n",
        ligado(VALOR, sha256_hex(b"conteudo ausente").as_bytes())
    );
    for linha in [igual, original, atestado] {
        assert!(texto.contains(&linha), "{linha}");
    }
    assert!(texto.contains("\ndemais 1 "));
    assert!(
        !texto.contains("sigiloso") && !texto.contains("sdd/ausente.md"),
        "{texto}"
    );

    // O mesmo valor não vale duas vezes, e pedido recusado não executa nada.
    let repetido = sessao.pedir(2, &corpo("executar atual\n"));
    assert!(repetido.ends_with("estado recusado\nmotivo valor-repetido\nfim\n"));
    let comando = sessao.pedir(3, &corpo("executar cat /etc/passwd\n"));
    assert!(comando.ends_with("estado recusado\nmotivo item-fora-do-catalogo\nfim\n"));
    assert!(!comando.contains("passwd"));
    let alvo = sessao.pasta.0.join("origem/sdd/nome-sigiloso.md");
    symlink(alvo, sessao.pasta.0.join("troca/pedidos/pedido-4.txt")).expect("link");
    let link = sessao.esperar("resposta-4.txt");
    assert!(link.ends_with("pedido-sha256 -\nestado recusado\nmotivo nao-e-arquivo-comum\nfim\n"));

    fs::write(sessao.pasta.0.join("privado/parar"), "").expect("parar");
    assert!(sessao.processo.wait().expect("fim").success());
}

#[test]
fn preparacao_recusa_base_diferente_do_pacote_e_troca_usada() {
    let falha = |ajuste: &dyn Fn(&Pasta)| {
        let pasta = Pasta::nova();
        let mut comando = Sessao::comando(&pasta);
        ajuste(&pasta);
        let saida = comando.output().expect("executor");
        assert_eq!(saida.status.code(), Some(2));
        assert!(!pasta.0.join("troca/respostas/pronto.txt").exists());
        String::from_utf8(saida.stderr).expect("utf-8")
    };
    let trocado = falha(&|p| {
        p.escrever("origem/sdd/tools/validate.py", "outro");
    });
    assert!(trocado.contains("base diferente do pacote: sdd/tools/validate.py"));
    let antecipado = falha(&|p| {
        p.escrever("troca/pedidos/pedido-1.txt", "x");
    });
    assert!(antecipado.contains("troca/pedidos"));
    let vedado = falha(&|p| {
        p.escrever("lista", "sdd/r.md\0tools/auditor/x\0");
    });
    assert!(vedado.contains("caminho recusado na posição 1") || vedado.contains("posição 2"));
    assert!(!vedado.contains("auditor"));
    let incompleto = falha(&|p| {
        p.escrever("lista", "sdd/tools/validate.py\0sdd/r.md\0");
    });
    assert!(incompleto.contains("1 itens do atestado ausentes"));
}

#[test]
fn recusa_rodar_como_subprocesso_do_codex() {
    let pasta = Pasta::nova();
    // Um intérprete com outro nome faz o papel do processo pai.
    let pai = pasta.0.join("codex-falso");
    fs::copy("/usr/bin/bash", &pai).expect("cópia do shell");
    let comando = Sessao::comando(&pasta);
    let saida = Command::new(&pai)
        .args(["-c", "\"$@\"; exit $?", "pai"])
        .arg(comando.get_program())
        .args(comando.get_args())
        .output()
        .expect("pai");
    assert_eq!(saida.status.code(), Some(2));
    assert!(String::from_utf8_lossy(&saida.stderr).contains("subprocesso do Codex"));
}
