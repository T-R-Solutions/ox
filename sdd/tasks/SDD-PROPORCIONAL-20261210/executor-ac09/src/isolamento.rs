//! Execução dentro do `bwrap`: só o sistema, as ferramentas e a cópia descartável existem.

use std::ffi::{OsStr, OsString};
use std::fs::File;
use std::path::Path;
use std::process::{Child, Command, Stdio};
use std::thread::sleep;
use std::time::{Duration, Instant};

/// Onde a cópia descartável aparece dentro do isolamento.
pub const RAIZ: &str = "/ox";
/// Onde o próprio executor aparece, somente para a sonda.
const EXECUTOR: &str = "/executor-ac09";
const CASA: &str = "/casa";

/// Argumentos do `bwrap`: sem rede, sem processos externos e sem os diretórios do usuário.
#[must_use]
pub fn argumentos(
    copia: &Path,
    executor: &Path,
    ferramentas: Option<&Path>,
    tempos: Option<&Path>,
) -> Vec<OsString> {
    let mut args: Vec<OsString> = [
        "--unshare-all",
        "--die-with-parent",
        "--new-session",
        "--clearenv",
        "--ro-bind",
        "/usr",
        "/usr",
        "--symlink",
        "usr/bin",
        "/bin",
        "--symlink",
        "usr/sbin",
        "/sbin",
        "--symlink",
        "usr/lib",
        "/lib",
        "--symlink",
        "usr/lib64",
        "/lib64",
        "--ro-bind-try",
        "/etc/ld.so.cache",
        "/etc/ld.so.cache",
        "--ro-bind-try",
        "/etc/alternatives",
        "/etc/alternatives",
        "--proc",
        "/proc",
        "--dev",
        "/dev",
        "--tmpfs",
        "/tmp",
        "--dir",
        CASA,
    ]
    .map(OsString::from)
    .into();
    let mut ligar = |modo: &str, de: &Path, para: &str| {
        args.extend([modo.into(), de.into(), para.into()]);
    };
    ligar("--bind", copia, RAIZ);
    ligar("--ro-bind", executor, EXECUTOR);
    if let Some(casa) = ferramentas {
        ligar(
            "--ro-bind-try",
            &casa.join(".cargo/bin"),
            "/casa/.cargo/bin",
        );
        ligar("--ro-bind-try", &casa.join(".rustup"), "/casa/.rustup");
    }
    if let Some(tempos) = tempos {
        ligar("--bind", tempos, "/tmp/tempos");
    }
    for (nome, valor) in [
        ("HOME", CASA),
        ("USER", "executor"),
        ("LANG", "C.UTF-8"),
        ("TMPDIR", "/tmp"),
        ("PATH", "/usr/bin:/usr/sbin:/casa/.cargo/bin"),
        ("PYTHONDONTWRITEBYTECODE", "1"),
    ] {
        args.extend(["--setenv", nome, valor].map(OsString::from));
    }
    args.extend(["--chdir", RAIZ, "--"].map(OsString::from));
    args
}

/// Resultado bruto de um comando, guardado só no diretório privado do executor.
#[derive(Debug)]
pub struct Saida {
    /// `None` quando o processo foi encerrado por sinal ou pelo limite de tempo.
    pub codigo: Option<i32>,
    pub segundos: u64,
}

pub struct Isolamento<'a> {
    pub copia: &'a Path,
    pub executor: &'a Path,
    pub ferramentas: Option<&'a Path>,
}

impl Isolamento<'_> {
    /// Roda um comando fixo do executor e grava as duas saídas.
    ///
    /// # Errors
    /// Falha ao criar os arquivos ou ao iniciar o `bwrap`.
    pub fn rodar(
        &self,
        comando: &[&str],
        stdout: &Path,
        stderr: &Path,
        limite: Duration,
    ) -> Result<Saida, String> {
        self.iniciar(None, comando, stdout, stderr, limite)
    }

    /// Igual a [`Self::rodar`], com um diretório vazio em `/tmp/tempos` para o relatório.
    ///
    /// # Errors
    /// Os mesmos de [`Self::rodar`].
    pub fn com_tempos(
        &self,
        tempos: &Path,
        comando: &[&str],
        stdout: &Path,
        stderr: &Path,
        limite: Duration,
    ) -> Result<Saida, String> {
        self.iniciar(Some(tempos), comando, stdout, stderr, limite)
    }

    fn iniciar(
        &self,
        tempos: Option<&Path>,
        comando: &[&str],
        stdout: &Path,
        stderr: &Path,
        limite: Duration,
    ) -> Result<Saida, String> {
        let erro = |e: std::io::Error| format!("isolamento: {}", e.kind());
        let inicio = Instant::now();
        // Quem inicia com `&` pode herdar SIGINT ignorado, e os testes de interrupção dependem dele.
        let filho = Command::new("/usr/bin/bwrap")
            .args(argumentos(
                self.copia,
                self.executor,
                self.ferramentas,
                tempos,
            ))
            .args(["/usr/bin/env", "--default-signal"])
            .args(comando.iter().map(OsStr::new))
            .stdin(Stdio::null())
            .stdout(File::create_new(stdout).map_err(erro)?)
            .stderr(File::create_new(stderr).map_err(erro)?)
            .env_clear()
            .spawn()
            .map_err(erro)?;
        let codigo = esperar(filho, limite).map_err(erro)?;
        Ok(Saida {
            codigo,
            segundos: inicio.elapsed().as_secs(),
        })
    }

    /// Comando da sonda: o próprio executor, sobre caminhos fixos.
    #[must_use]
    pub const fn sonda() -> [&'static str; 2] {
        [EXECUTOR, "sonda"]
    }
}

fn esperar(mut filho: Child, limite: Duration) -> std::io::Result<Option<i32>> {
    let prazo = Instant::now() + limite;
    loop {
        if let Some(estado) = filho.try_wait()? {
            return Ok(estado.code());
        }
        if Instant::now() >= prazo {
            filho.kill()?;
            filho.wait()?;
            return Ok(None);
        }
        sleep(Duration::from_millis(100));
    }
}
