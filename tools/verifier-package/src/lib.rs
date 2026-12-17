//! Candidato A-4: validador determinístico do pacote de entrada do verificador do Ox.
//!
//! Monta o pacote a partir de uma receita de lista positiva (arquivos, campos e conteúdos)
//! e valida um diretório de pacote contra o manifesto gerado e contra o Pacote mínimo
//! autorizado do contrato vigente. Não envia nada: o envio futuro só
//! pode ocorrer com exit 0 e o mesmo `digest_pacote` revalidado antes do envio.
#![forbid(unsafe_code)]

mod assemble;
mod excerpts;
mod fields;
mod json;
mod jsontree;
mod manifest;
mod markers;
mod origin;
mod paths;
mod projection;
mod record;
mod report;
mod roles;
mod sha256;
mod source;
mod tree;

use std::collections::BTreeMap;
use std::ffi::OsString;
use std::fs;
use std::io::ErrorKind;
use std::path::{Path, PathBuf};

use manifest::{Entry, Manifest, Used};
use report::{EntryView, Report, Violation};
use tree::Observed;

pub use manifest::FORMAT;
pub use report::Status;

const USAGE: &str = "\
uso: verifier-package check --manifest <arquivo> --package <diretório> --checkout <diretório>
                             [--previous <diretório do pacote anterior>]
     verifier-package montar --recipe <arquivo> --generated <diretório> --checkout <diretório>
                             --package <diretório novo> --manifest <arquivo novo>
                             [--previous <diretório do pacote anterior>]
     verifier-package campos <arquivo.json>

montar: cria o pacote e o manifesto pela receita e valida o resultado em seguida.
campos: lista os ponteiros de um JSON e marca os que trazem texto livre.
check: valida o pacote do verificador contra o manifesto (lista positiva) e o contrato vigente.
Saída: JSON em stdout. Exit 0 = valid; 1 = invalid; 2 = erro de uso ou E/S.
Somente exit 0 permite envio; qualquer outro resultado bloqueia.
";

/// Resultado de uma execução: texto para stdout e código de saída.
#[derive(Debug)]
pub struct Outcome {
    pub stdout: String,
    pub exit_code: u8,
}

/// SHA-256 hexadecimal minúsculo de um buffer.
#[must_use]
pub fn sha256_hex(data: &[u8]) -> String {
    sha256::hex(&sha256::digest(data))
}

struct Options {
    manifest: PathBuf,
    package: PathBuf,
    checkout: PathBuf,
    previous: Option<PathBuf>,
}

struct Assembly {
    recipe: PathBuf,
    generated: PathBuf,
    target: Options,
}

enum Command {
    Help,
    Check(Options),
    Assemble(Assembly),
    Fields(PathBuf),
}

fn parse_args(args: Vec<OsString>) -> Result<Command, String> {
    let mut args = args.into_iter();
    let assembling = match args.next().as_ref().and_then(|a| a.to_str()) {
        Some("check") => false,
        Some("montar") => true,
        Some("campos") => {
            return match (args.next(), args.next()) {
                (Some(file), None) if !file.is_empty() => Ok(Command::Fields(file.into())),
                _ => Err("campos exige um arquivo".to_owned()),
            };
        }
        Some("--help" | "-h") => return Ok(Command::Help),
        Some(_) => return Err("subcomando desconhecido".to_owned()),
        None => return Err("subcomando ausente".to_owned()),
    };
    let mut values: BTreeMap<&'static str, PathBuf> = BTreeMap::new();
    while let Some(flag) = args.next() {
        let name = match flag.to_str() {
            Some("--manifest") => "--manifest",
            Some("--package") => "--package",
            Some("--checkout") => "--checkout",
            Some("--previous") => "--previous",
            Some("--recipe") if assembling => "--recipe",
            Some("--generated") if assembling => "--generated",
            Some("--help" | "-h") => return Ok(Command::Help),
            _ => return Err("opção desconhecida".to_owned()),
        };
        let value = args
            .next()
            .filter(|v| !v.is_empty())
            .ok_or_else(|| format!("valor ausente para {name}"))?;
        if values.insert(name, PathBuf::from(value)).is_some() {
            return Err(format!("opção repetida: {name}"));
        }
    }
    let mut required = |name: &str| values.remove(name).ok_or_else(|| format!("{name} ausente"));
    let target = Options {
        manifest: required("--manifest")?,
        package: required("--package")?,
        checkout: required("--checkout")?,
        previous: required("--previous").ok(),
    };
    if !assembling {
        return Ok(Command::Check(target));
    }
    Ok(Command::Assemble(Assembly {
        recipe: required("--recipe")?,
        generated: required("--generated")?,
        target,
    }))
}

/// Executa a CLI sobre argumentos já separados (sem o nome do programa).
#[must_use]
pub fn run(args: Vec<OsString>) -> Outcome {
    match parse_args(args) {
        Ok(Command::Help) => Outcome {
            stdout: USAGE.to_owned(),
            exit_code: 0,
        },
        Ok(Command::Check(options)) => outcome(&check(&options)),
        Ok(Command::Assemble(assembly)) => outcome(&assemble::run(&assembly)),
        Ok(Command::Fields(file)) => list_fields(&file),
        Err(detail) => outcome(&Report::failure("uso-invalido", detail)),
    }
}

/// Ajuda a redigir a receita: `texto` marca o ponteiro com algum valor de texto livre.
fn list_fields(file: &Path) -> Outcome {
    let found = fs::read_to_string(file)
        .map_err(|e| kind(&e))
        .and_then(|text| fields::observed(&text).map_err(|at| format!("byte {at}")));
    match found {
        Err(detail) => outcome(&Report::failure("json-ilegivel", detail)),
        Ok(found) => {
            let mut classes: BTreeMap<String, bool> = BTreeMap::new();
            for (pointer, free) in found {
                *classes.entry(pointer).or_default() |= free;
            }
            let stdout = classes.iter().fold(String::new(), |mut out, (at, free)| {
                let class = if *free { "texto" } else { "dado" };
                out.push_str(class);
                out.push('\t');
                out.push_str(at);
                out.push('\n');
                out
            });
            Outcome {
                stdout,
                exit_code: 0,
            }
        }
    }
}

fn outcome(report: &Report) -> Outcome {
    Outcome {
        stdout: report.render(),
        exit_code: report.status().exit_code(),
    }
}

fn kind(error: &std::io::Error) -> String {
    format!("{:?}", error.kind())
}

/// Confere checkout e pacote. `Ok(true)` libera a caminhada no pacote.
fn locations(options: &Options, out: &mut Vec<Violation>) -> Result<bool, (&'static str, String)> {
    match fs::metadata(&options.checkout) {
        Ok(m) if m.is_dir() => {}
        Ok(_) => return Err(("checkout-invalido", "não é diretório".to_owned())),
        Err(e) => return Err(("checkout-invalido", kind(&e))),
    }
    let metadata = match fs::symlink_metadata(&options.package) {
        Ok(metadata) => metadata,
        Err(e) if e.kind() == ErrorKind::NotFound => return Err(("pacote-ausente", kind(&e))),
        Err(e) => return Err(("pacote-ilegivel", kind(&e))),
    };
    if metadata.file_type().is_symlink() {
        out.push(Violation::new(
            "link-simbolico",
            ".",
            "o pacote não pode ser link simbólico",
        ));
        return Ok(false);
    }
    if !metadata.is_dir() {
        return Err(("pacote-invalido", "não é diretório".to_owned()));
    }
    let package = fs::canonicalize(&options.package).map_err(|e| ("pacote-ilegivel", kind(&e)))?;
    let checkout =
        fs::canonicalize(&options.checkout).map_err(|e| ("checkout-invalido", kind(&e)))?;
    if package.starts_with(&checkout) || checkout.starts_with(&package) {
        // Caminhar um pacote que contém o checkout enumeraria o kit: não caminha.
        out.push(Violation::new(
            "pacote-no-checkout",
            ".",
            "o pacote deve ficar fora do checkout",
        ));
        return Ok(false);
    }
    Ok(true)
}

fn check(options: &Options) -> Report {
    let bytes = match fs::read(&options.manifest) {
        Ok(bytes) => bytes,
        Err(e) => return Report::failure("manifesto-ilegivel", kind(&e)),
    };
    let mut report = Report {
        manifest_digest: Some(sha256_hex(&bytes)),
        ..Report::default()
    };
    let Ok(text) = std::str::from_utf8(&bytes) else {
        report.violations.push(Violation::new(
            "manifesto-nao-utf8",
            "manifesto",
            "o manifesto exige UTF-8",
        ));
        return report.finish(None);
    };
    let manifest = manifest::parse(text, &mut report.violations);
    report.task.clone_from(&manifest.task);
    report.round = manifest.round;
    let walk = match locations(options, &mut report.violations) {
        Ok(walk) => walk,
        Err((code, detail)) => return Report::failure(code, detail),
    };
    let mut used = Used::new();
    let allowed = origin::screen(&manifest, &mut used, &mut report.violations);
    roles::check(&manifest.entries, &mut report.violations);
    manifest::check_projections(&manifest, &mut report.violations);
    let observed = if walk {
        match tree::compare(&options.package, &manifest, &mut report.violations) {
            Ok(observed) => observed,
            Err(e) => return Report::failure("pacote-ilegivel", kind(&e)),
        }
    } else {
        BTreeMap::new()
    };
    for entry in &manifest.entries {
        let observation = observed.get(&entry.path);
        let textual =
            observation.map(|o| contents(entry, o, &manifest, &mut used, &mut report.violations));
        report.entries.push(view(entry, observation, textual));
    }
    source::check(
        &source::Roots {
            checkout: &options.checkout,
            previous: options.previous.as_deref(),
        },
        &manifest,
        &allowed,
        &observed,
        &mut report.violations,
    );
    manifest::check_exceptions(&manifest, &used, &mut report.violations);
    report.finish(Some(&manifest))
}

/// Confere marcadores e, em JSON, a lista positiva de campos. Devolve se é texto.
fn contents(
    entry: &Entry,
    observed: &Observed,
    manifest: &Manifest,
    used: &mut Used,
    out: &mut Vec<Violation>,
) -> bool {
    if !markers::check(entry, &observed.content, manifest, used, out) {
        return false;
    }
    let Ok(text) = std::str::from_utf8(&observed.content) else {
        return false;
    };
    // O conteúdo decide: um JSON com outro nome também precisa de campos declarados.
    let named = Path::new(entry.path.as_str())
        .extension()
        .is_some_and(|e| e.eq_ignore_ascii_case("json"));
    if named || (jsontree::looks_structured(text) && jsontree::leaves(text).is_ok()) {
        fields::check(
            entry.path.as_str(),
            text,
            &manifest.fields_of(&entry.path),
            out,
        );
    } else if let Some(field) = manifest.fields_of(&entry.path).first() {
        out.push(Violation::new(
            "campo-em-arquivo-nao-json",
            entry.path.as_str(),
            format!("manifesto:{}", field.line),
        ));
    }
    true
}

fn view(entry: &Entry, observed: Option<&Observed>, textual: Option<bool>) -> EntryView {
    // Entrada vedada pela POL-11: não reproduz caminho nem origem na saída.
    let (path, origin) = if origin::prohibited(entry) {
        (
            format!("<vedado:manifesto:{}>", entry.line),
            "<vedada>".to_owned(),
        )
    } else {
        (entry.path.as_str().to_owned(), entry.origin.render())
    };
    EntryView {
        path,
        role: entry.role.as_str(),
        origin,
        original: entry.origin.rule().map(|_| entry.original.clone()),
        sha256: entry.sha256.clone(),
        bytes: observed.map(|o| o.bytes),
        textual,
    }
}
