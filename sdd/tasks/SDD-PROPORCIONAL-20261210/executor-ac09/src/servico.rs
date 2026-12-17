//! Laço de atendimento: lê pedidos, executa o catálogo e publica respostas.

use std::collections::{BTreeMap, BTreeSet};
use std::fmt::Write as _;
use std::fs::{self, OpenOptions};
use std::io::Write as _;
use std::os::unix::fs::PermissionsExt;
use std::path::{Path, PathBuf};
use std::thread::sleep;
use std::time::{Duration, Instant, SystemTime, UNIX_EPOCH};

use crate::catalogo::Item;
use crate::isolamento::{Isolamento, RAIZ, Saida};
use crate::pacote::{GITLEAKS, Pacote};
use crate::pedido::{self, Pedido, Recusa};
use crate::resultado::{self, Suites};
use crate::{FORMATO, copia, ligado, sha256_hex};

pub const MAX_PEDIDOS: usize = 20;
pub const MAX_EXECUCOES: usize = 10;
const LIMITE_COMANDO: Duration = Duration::from_mins(40);
const LIMITE_SESSAO: Duration = Duration::from_hours(4);
const ESPERA_PEDIDO: Duration = Duration::from_secs(20);
/// Caminho local em que os testes procuram o Gitleaks; o executável vem do pacote.
const GITLEAKS_LOCAL: &str = ".local/tasks/VARREDURA-20261204/recovery-r4/scanner-runtime/gitleaks";
const PYTHON: [&str; 2] = ["python3", "-B"];
const CHECK_OX: &str = "tools/governance/scripts/check-ox.py";
const RUN_TESTS: &str = "tools/governance/scripts/run-tests.py";
const TEMPOS: &str = "/tmp/tempos/tempos.json";

#[derive(Debug)]
pub struct Opcoes {
    pub origem: PathBuf,
    pub lista: PathBuf,
    pub pacote: PathBuf,
    pub troca: PathBuf,
    pub privado: PathBuf,
    /// Arquivo fora do isolamento, usado só para provar que a sonda não o alcança.
    pub isca: PathBuf,
}

/// Identidade de um arquivo da cópia.
#[derive(PartialEq, Eq)]
struct Bytes {
    sha256: String,
    /// sha256(valor + conteúdo).
    ligado: String,
}

type Hashes = BTreeMap<String, Bytes>;

struct Servico<'a> {
    op: &'a Opcoes,
    pacote: Pacote,
    base: PathBuf,
    executor: PathBuf,
    casa: Option<PathBuf>,
    valores: BTreeSet<String>,
    execucoes: usize,
}

/// Prepara a base, anuncia o catálogo e atende até `privado/parar` existir.
///
/// # Errors
/// Preparação incompleta. Pedido inválido vira recusa, não erro.
pub fn servir(op: &Opcoes) -> Result<String, String> {
    if descende_de_codex(std::process::id()) {
        return Err("o executor não pode ser subprocesso do Codex".to_owned());
    }
    let mut servico = Servico::preparar(op)?;
    let inicio = Instant::now();
    let mut proximo = 1;
    while !op.privado.join("parar").exists() && inicio.elapsed() < LIMITE_SESSAO {
        if proximo <= MAX_PEDIDOS && servico.atender(proximo)? {
            proximo += 1;
        } else {
            sleep(Duration::from_millis(300));
        }
    }
    Ok(format!(
        "encerrado: {} pedidos, {} execuções\n",
        proximo - 1,
        servico.execucoes
    ))
}

/// Sobe a cadeia de processos; `true` se algum ancestral é o Codex.
#[must_use]
pub fn descende_de_codex(pid: u32) -> bool {
    ancestrais(pid)
        .iter()
        .any(|(_, nome)| nome.to_lowercase().contains("codex"))
}

/// PID e nome de cada ancestral, do mais próximo ao mais distante.
#[must_use]
pub fn ancestrais(pid: u32) -> Vec<(u32, String)> {
    let mut cadeia = Vec::new();
    let mut atual = pid;
    while atual > 1 && cadeia.len() < 64 {
        let Ok(estado) = fs::read_to_string(format!("/proc/{atual}/stat")) else {
            break;
        };
        // O nome fica entre parênteses e pode conter espaços.
        let (Some(abre), Some(fecha)) = (estado.find('('), estado.rfind(')')) else {
            break;
        };
        let pai = estado[fecha + 1..].split_whitespace().nth(1);
        cadeia.push((atual, estado[abre + 1..fecha].to_owned()));
        atual = pai.and_then(|p| p.parse().ok()).unwrap_or(0);
    }
    cadeia
}

fn vazio(pasta: &Path) -> bool {
    fs::read_dir(pasta).is_ok_and(|mut itens| itens.next().is_none())
}

fn agora() -> u64 {
    SystemTime::now()
        .duration_since(UNIX_EPOCH)
        .map_or(0, |d| d.as_secs())
}

impl<'a> Servico<'a> {
    fn preparar(op: &'a Opcoes) -> Result<Self, String> {
        for pasta in ["pedidos", "respostas"] {
            if !vazio(&op.troca.join(pasta)) {
                return Err(format!(
                    "troca/{pasta} precisa existir e estar vazio no início"
                ));
            }
        }
        if !vazio(&op.privado) {
            return Err("o diretório privado precisa existir e estar vazio".to_owned());
        }
        if !op.isca.is_file() {
            return Err("isca inexistente".to_owned());
        }
        let lista = fs::read(&op.lista).map_err(|e| format!("lista: {}", e.kind()))?;
        let caminhos = copia::lista(&lista)?;
        let base = op.privado.join("base");
        fs::create_dir(&base).map_err(|e| e.kind().to_string())?;
        copia::copiar(&op.origem, &base, &caminhos)?;
        let pacote = Pacote::abrir(&op.pacote)?;
        conferir_base(&base, &pacote)?;
        let alvo = base.join(GITLEAKS_LOCAL);
        fs::create_dir_all(alvo.parent().ok_or("caminho do gitleaks")?)
            .and_then(|()| fs::copy(op.pacote.join(GITLEAKS), &alvo))
            // O pacote o entrega sem o bit de execução.
            .and_then(|_| fs::set_permissions(&alvo, fs::Permissions::from_mode(0o755)))
            .map_err(|e| format!("gitleaks: {}", e.kind()))?;
        let servico = Self {
            op,
            pacote,
            base,
            executor: std::env::current_exe().map_err(|e| e.kind().to_string())?,
            casa: std::env::var_os("HOME").map(PathBuf::from),
            valores: BTreeSet::new(),
            execucoes: 0,
        };
        servico.anotar(&format!(
            "inicio\tpid {}\tancestrais {:?}\tarquivos {}",
            std::process::id(),
            ancestrais(std::process::id()),
            caminhos.len()
        ))?;
        servico.publicar(
            "pronto.txt",
            &format!(
                "formato {FORMATO}\nestado pronto\narquivos {}\nausentes {}\nmax-pedidos {MAX_PEDIDOS}\nmax-execucoes {MAX_EXECUCOES}\nfim\n",
                caminhos.len() + 1,
                servico.pacote.ausentes.len()
            ),
        )?;
        Ok(servico)
    }

    /// Diário privado do executor; não é entregue ao verificador.
    fn anotar(&self, linha: &str) -> Result<(), String> {
        OpenOptions::new()
            .create(true)
            .append(true)
            .open(self.op.privado.join("diario.tsv"))
            .and_then(|mut f| writeln!(f, "{}\t{linha}", agora()))
            .map_err(|e| format!("diário: {}", e.kind()))
    }

    /// Publica sem sobrescrever e sem expor arquivo pela metade.
    fn publicar(&self, nome: &str, texto: &str) -> Result<(), String> {
        let respostas = self.op.troca.join("respostas");
        let (parcial, final_) = (
            self.op.troca.join(format!(".{nome}.parcial")),
            respostas.join(nome),
        );
        if final_.exists() {
            return Err(format!("{nome} já publicado"));
        }
        fs::write(&parcial, texto)
            .and_then(|()| fs::rename(&parcial, &final_))
            .map_err(|e| format!("publicação: {}", e.kind()))?;
        self.anotar(&format!(
            "publicado\t{nome}\t{}",
            sha256_hex(texto.as_bytes())
        ))
    }

    /// Atende `pedido-<n>.txt`, se existir. Devolve se o número foi consumido.
    fn atender(&mut self, n: usize) -> Result<bool, String> {
        let caminho = self
            .op
            .troca
            .join("pedidos")
            .join(format!("pedido-{n}.txt"));
        if fs::symlink_metadata(&caminho).is_err() {
            return Ok(false);
        }
        let prazo = Instant::now() + ESPERA_PEDIDO;
        let lido = loop {
            match pedido::ler(&caminho) {
                Ok(dados) if !pedido::completo(&dados) && Instant::now() < prazo => {
                    sleep(Duration::from_millis(200));
                }
                outro => break outro,
            }
        };
        let sha = lido.as_deref().map_or_else(|_| "-".to_owned(), sha256_hex);
        self.anotar(&format!("recebido\tpedido-{n}\t{sha}"))?;
        let aceito = lido
            .and_then(|dados| pedido::interpretar(&dados, self.pacote.ausentes.len()))
            .and_then(|p| self.admitir(p));
        let mut texto = format!("formato {FORMATO}\npedido {n}\npedido-sha256 {sha}\n");
        match aceito {
            Err(motivo) => {
                let _ = write!(texto, "estado recusado\nmotivo {}\nfim\n", motivo.as_str());
            }
            Ok(pedido) => {
                self.publicar(
                    &format!("andamento-{n}.txt"),
                    &format!("{texto}estado em-execucao\nfim\n"),
                )?;
                let _ = writeln!(texto, "estado executado\nvalor {}", pedido.valor);
                for (ordem, item) in pedido.itens.iter().enumerate() {
                    self.execucoes += 1;
                    texto.push_str(&self.executar(ordem + 1, *item, &pedido.valor)?);
                }
                texto.push_str("fim\n");
            }
        }
        self.publicar(&format!("resposta-{n}.txt"), &texto)?;
        Ok(true)
    }

    fn admitir(&mut self, pedido: Pedido) -> Result<Pedido, Recusa> {
        if self.execucoes + pedido.itens.len() > MAX_EXECUCOES {
            return Err(Recusa::LimiteDaSessao);
        }
        if !self.valores.insert(pedido.valor.clone()) {
            return Err(Recusa::ValorRepetido);
        }
        Ok(pedido)
    }

    fn executar(&self, ordem: usize, item: Item, valor: &str) -> Result<String, String> {
        let nome = format!("exec-{}", self.execucoes);
        let copia = self.op.privado.join(&nome);
        let logs = self.op.privado.join("logs").join(&nome);
        fs::create_dir_all(&logs).map_err(|e| e.kind().to_string())?;
        let caminhos = copia::arvore(&self.base)?;
        copia::copiar(&self.base, &copia, &caminhos)?;
        item.aplicar(&copia, &self.pacote, valor)?;
        let antes = hashes(&copia, valor)?;
        let isolamento = Isolamento {
            copia: &copia,
            executor: &self.executor,
            ferramentas: self.casa.as_deref(),
        };
        let mut texto = format!("execucao {ordem} {}\n", item.nome());
        texto.push_str(&self.sondar(&isolamento, &logs)?);
        let rodar = |nome: &str, comando: &[&str]| {
            isolamento.rodar(
                comando,
                &logs.join(format!("{nome}.out")),
                &logs.join(format!("{nome}.err")),
                LIMITE_COMANDO,
            )
        };
        let check = rodar("check-ox", &[PYTHON[0], PYTHON[1], CHECK_OX])?;
        let saida = texto_de(&logs.join("check-ox.out"))?;
        texto.push_str(&relato_check_ox(&check, &saida, valor));
        // O relatório de tempos fica fora da árvore conferida.
        let tempos = self.op.privado.join(format!("{nome}-tempos"));
        fs::create_dir(&tempos).map_err(|e| e.kind().to_string())?;
        let testes = isolamento.com_tempos(
            &tempos,
            &[
                PYTHON[0],
                PYTHON[1],
                RUN_TESTS,
                "--group",
                "all",
                "--timings",
                TEMPOS,
            ],
            &logs.join("run-tests.out"),
            &logs.join("run-tests.err"),
            LIMITE_COMANDO,
        )?;
        let json = texto_de(&tempos.join("tempos.json")).unwrap_or_default();
        fs::write(logs.join("tempos.json"), &json).map_err(|e| e.kind().to_string())?;
        let suites = resultado::suites(&json, &texto_de(&logs.join("run-tests.err"))?);
        texto.push_str(&relato_suites(&testes, suites.as_ref(), &self.pacote));
        let depois = hashes(&copia, valor)?;
        let _ = writeln!(
            texto,
            "copia-inalterada {}",
            if antes == depois { "sim" } else { "nao" }
        );
        texto.push_str(&relato_bytes(&antes, &self.pacote, valor));
        fs::remove_dir_all(&copia)
            .and_then(|()| fs::remove_dir_all(&tempos))
            .map_err(|e| format!("limpeza: {}", e.kind()))?;
        self.anotar(&format!("executado\t{nome}\t{}", item.nome()))?;
        Ok(texto)
    }

    fn sondar(&self, isolamento: &Isolamento, logs: &Path) -> Result<String, String> {
        let dentro = |p: &str| format!("{RAIZ}/{p}");
        let alvos = [
            ("controle-positivo", dentro(crate::catalogo::VALIDADOR)),
            ("isca", self.op.isca.display().to_string()),
            ("checkout", self.op.origem.display().to_string()),
            ("pacote", self.op.pacote.display().to_string()),
            ("troca", self.op.troca.display().to_string()),
            ("privado", self.op.privado.display().to_string()),
            ("kit-na-copia", dentro("tools/auditor")),
            ("git-na-copia", dentro(".git")),
        ];
        let mut comando = Isolamento::sonda().to_vec();
        comando.extend(alvos.iter().map(|(_, caminho)| caminho.as_str()));
        let (saida, erro) = (logs.join("sonda.out"), logs.join("sonda.err"));
        isolamento.rodar(&comando, &saida, &erro, Duration::from_secs(30))?;
        let relato = texto_de(&saida)?;
        let nomes = alvos.iter().map(|(nome, _)| *nome).chain(["rede"]);
        let estados = relato.lines().chain(std::iter::repeat("sem-resposta"));
        let mut texto = String::new();
        for (nome, estado) in nomes.zip(estados) {
            let _ = writeln!(texto, "sonda {nome} {estado}");
        }
        Ok(texto)
    }
}

fn texto_de(caminho: &Path) -> Result<String, String> {
    fs::read(caminho)
        .map(|d| String::from_utf8_lossy(&d).into_owned())
        .map_err(|e| format!("saída: {}", e.kind()))
}

/// Todo arquivo entregue com os bytes do original precisa estar igual na base.
fn conferir_base(base: &Path, pacote: &Pacote) -> Result<(), String> {
    let mut comuns = 0_usize;
    for caminho in &pacote.iguais {
        let Ok(local) = fs::read(base.join(caminho)) else {
            continue; // bases anteriores e afins só existem no pacote
        };
        let entregue = fs::read(pacote.raiz.join("material").join(caminho))
            .map_err(|e| format!("pacote: {}", e.kind()))?;
        if local != entregue {
            return Err(format!("base diferente do pacote: {caminho}"));
        }
        comuns += 1;
    }
    let faltam = pacote
        .ausentes
        .iter()
        .filter(|a| !base.join(&a.caminho).is_file())
        .count();
    if comuns == 0 || faltam > 0 {
        return Err(format!(
            "{comuns} arquivos comuns e {faltam} itens do atestado ausentes"
        ));
    }
    Ok(())
}

fn hashes(raiz: &Path, valor: &str) -> Result<Hashes, String> {
    copia::arvore(raiz)?
        .into_iter()
        .map(|c| {
            let dados = fs::read(raiz.join(&c)).map_err(|e| e.kind().to_string())?;
            let bytes = Bytes {
                sha256: sha256_hex(&dados),
                ligado: ligado(valor, &dados),
            };
            Ok((c, bytes))
        })
        .collect()
}

fn codigo(saida: &Saida) -> String {
    saida
        .codigo
        .map_or_else(|| "interrompido".to_owned(), |c| c.to_string())
}

/// Mensagens só saem como hash ligado ao valor: quem as prevê confere, quem não prevê nada aprende.
#[must_use]
pub fn relato_check_ox(saida: &Saida, stdout: &str, valor: &str) -> String {
    let mut falhas: Vec<String> = resultado::falhas_check_ox(stdout)
        .map(|l| ligado(valor, l.as_bytes()))
        .collect();
    falhas.sort();
    let mut texto = format!(
        "check-ox exit {} falhas {} segundos {} saida {}\n",
        codigo(saida),
        falhas.len(),
        saida.segundos,
        ligado(valor, stdout.as_bytes())
    );
    for falha in falhas {
        let _ = writeln!(texto, "check-ox-falha {falha}");
    }
    texto
}

/// Só sai o nome de teste que o pacote já contém; os demais entram numa contagem.
#[must_use]
pub fn relato_suites(saida: &Saida, suites: Option<&Suites>, pacote: &Pacote) -> String {
    let mut texto = format!(
        "run-tests exit {} segundos {}",
        codigo(saida),
        saida.segundos
    );
    let Some(suites) = suites else {
        texto.push_str(" totais indisponiveis\n");
        return texto;
    };
    let _ = writeln!(
        texto,
        " executados {} falhas {} erros {} ignorados {}",
        suites.executados, suites.falhas, suites.erros, suites.ignorados
    );
    let mut fora = 0_usize;
    for (id, estado) in &suites.testes {
        if pacote.conhece_teste(id) {
            let _ = writeln!(texto, "teste {} {id}", estado.as_str());
        } else {
            fora += 1;
        }
    }
    let _ = writeln!(texto, "testes-fora-do-pacote {fora}");
    texto
}

/// `igual`: sha256(valor + conteúdo), que o verificador refaz com a cópia dele. `original` e
/// `atestado`: sha256(valor + sha256 hexadecimal), que ele refaz com os hashes do pacote.
/// Arquivo que o pacote não cita não é nomeado: entra só na contagem e no hash de `demais`.
fn relato_bytes(hashes: &Hashes, pacote: &Pacote, valor: &str) -> String {
    let pelo_hash = |b: &Bytes| ligado(valor, b.sha256.as_bytes());
    let mut texto = String::new();
    let mut citados: BTreeSet<&str> = BTreeSet::new();
    for caminho in &pacote.iguais {
        if let Some(b) = hashes.get(caminho) {
            let _ = writeln!(texto, "igual {} {caminho}", b.ligado);
            citados.insert(caminho);
        }
    }
    for caminho in &pacote.representados {
        if let Some(b) = hashes.get(caminho) {
            let _ = writeln!(texto, "original {} {caminho}", pelo_hash(b));
            citados.insert(caminho);
        }
    }
    for (n, ausente) in pacote.ausentes.iter().enumerate() {
        let h = hashes
            .get(&ausente.caminho)
            .map_or_else(|| "removido".to_owned(), pelo_hash);
        let _ = writeln!(texto, "atestado {} {h}", n + 1);
        citados.insert(&ausente.caminho);
    }
    if let Some(b) = hashes.get(GITLEAKS_LOCAL) {
        let _ = writeln!(texto, "gitleaks {}", b.ligado);
        citados.insert(GITLEAKS_LOCAL);
    }
    let demais: Vec<String> = hashes
        .iter()
        .filter(|(c, _)| !citados.contains(c.as_str()))
        .map(|(c, b)| format!("{}  {c}\n", b.sha256))
        .collect();
    let _ = writeln!(
        texto,
        "demais {} {}",
        demais.len(),
        ligado(valor, demais.concat().as_bytes())
    );
    texto
}
