//! Montagem do pacote a partir da receita: só entra o que a lista positiva declara.
//!
//! Nada é copiado por diretório. Os vetos são aplicados antes de ler qualquer origem, e o
//! resultado passa pela mesma validação usada antes do envio.

use std::collections::BTreeMap;
use std::fs::{self, OpenOptions};
use std::io::{self, Write as _};
use std::os::unix::fs::PermissionsExt as _;
use std::path::Path;

use crate::manifest::{self, Entry, FORMAT, Manifest, Origin, Used};
use crate::report::{Report, Violation};
use crate::source::Roots;
use crate::{Assembly, check, kind, origin, projection, roles, sha256_hex};

/// Arquivo a entregar, com o bit de execução do original.
struct File {
    bytes: Vec<u8>,
    executable: bool,
}

impl File {
    const fn plain(bytes: Vec<u8>) -> Self {
        Self {
            bytes,
            executable: false,
        }
    }
}

pub fn run(assembly: &Assembly) -> Report {
    let target = &assembly.target;
    let text = match fs::read_to_string(&assembly.recipe) {
        Ok(text) => text,
        Err(e) => return Report::failure("receita-ilegivel", kind(&e)),
    };
    for path in [&target.package, &target.manifest] {
        if fs::symlink_metadata(path).is_ok() {
            return Report::failure("destino-existente", "pacotes anteriores são preservados");
        }
    }
    let mut report = Report::default();
    let mut recipe = manifest::parse_recipe(&text, &mut report.violations);
    origin::screen(&recipe, &mut Used::new(), &mut report.violations);
    roles::check(&recipe.entries, &mut report.violations);
    manifest::check_projections(&recipe, &mut report.violations);
    if !report.violations.is_empty() {
        return report.finish(None);
    }
    let contents = collect(assembly, &mut recipe, &mut report.violations);
    if !report.violations.is_empty() {
        return report.finish(None);
    }
    let rendered = render(&text, &recipe);
    if let Err(e) = write_all(assembly, &contents, &rendered) {
        return Report::failure("escrita-falhou", kind(&e));
    }
    check(target)
}

/// Lê ou deriva cada entrada e grava os hashes observados na receita.
fn collect(
    assembly: &Assembly,
    recipe: &mut Manifest,
    out: &mut Vec<Violation>,
) -> BTreeMap<String, File> {
    let roots = Roots {
        checkout: &assembly.target.checkout,
        previous: assembly.target.previous.as_deref(),
    };
    let mut contents = BTreeMap::new();
    let mut hashes = Vec::with_capacity(recipe.entries.len());
    for entry in &recipe.entries {
        match obtain(assembly, &roots, entry, recipe) {
            Ok((original, delivered)) => {
                hashes.push((original, sha256_hex(&delivered.bytes)));
                contents.insert(entry.path.as_str().to_owned(), delivered);
            }
            Err((code, detail)) => {
                hashes.push((String::new(), String::new()));
                out.push(Violation::new(code, entry.path.as_str(), detail));
            }
        }
    }
    for (entry, (original, delivered)) in recipe.entries.iter_mut().zip(hashes) {
        entry.original = original;
        entry.sha256 = delivered;
    }
    // O índice depende dos hashes de todas as outras entradas.
    let index = projection::index(recipe).into_bytes();
    if let Some(entry) = recipe
        .entries
        .iter_mut()
        .find(|e| e.origin == Origin::Index)
    {
        entry.sha256 = sha256_hex(&index);
        entry.original.clone_from(&entry.sha256);
        contents.insert(entry.path.as_str().to_owned(), File::plain(index));
    }
    contents
}

/// Devolve o hash do original e os bytes a entregar.
fn obtain(
    assembly: &Assembly,
    roots: &Roots<'_>,
    entry: &Entry,
    recipe: &Manifest,
) -> Result<(String, File), (&'static str, String)> {
    match &entry.origin {
        Origin::Index => Ok((String::new(), File::plain(Vec::new()))),
        Origin::Generated | Origin::Excerpt(_) => {
            let bytes = fs::read(assembly.generated.join(entry.path.as_str()))
                .map_err(|e| ("gerado-ausente", kind(&e)))?;
            Ok((sha256_hex(&bytes), File::plain(bytes)))
        }
        Origin::Copy(_) | Origin::Previous(_) => {
            let (bytes, executable) = roots.original(entry)?;
            Ok((sha256_hex(&bytes), File { bytes, executable }))
        }
        Origin::Projected { .. } => {
            let (original, executable) = roots.original(entry)?;
            let bytes = projection::derive(entry, &original, recipe)
                .map_err(|detail| ("projecao-recusada", detail))?;
            Ok((sha256_hex(&original), File { bytes, executable }))
        }
    }
}

/// Manifesto: as linhas da receita, na mesma ordem, com os hashes preenchidos.
fn render(text: &str, recipe: &Manifest) -> String {
    let by_line: BTreeMap<usize, &Entry> = recipe.entries.iter().map(|e| (e.line, e)).collect();
    let mut out = String::with_capacity(text.len() * 2);
    for (index, line) in text.lines().enumerate() {
        if let Some(entry) = by_line.get(&(index + 1)) {
            let fields: Vec<&str> = line.split('\t').take(4).collect();
            out.push_str(&fields.join("\t"));
            if entry.origin.rule().is_some() {
                out.push('\t');
                out.push_str(&entry.original);
            }
            out.push('\t');
            out.push_str(&entry.sha256);
        } else {
            out.push_str(line);
        }
        out.push('\n');
    }
    debug_assert!(out.contains(FORMAT));
    out
}

fn write_all(
    assembly: &Assembly,
    contents: &BTreeMap<String, File>,
    rendered: &str,
) -> io::Result<()> {
    let package = &assembly.target.package;
    fs::create_dir(package)?;
    for (path, file) in contents {
        let full = package.join(path);
        if let Some(parent) = full.parent() {
            fs::create_dir_all(parent)?;
        }
        write_new(&full, &file.bytes)?;
        if file.executable {
            fs::set_permissions(&full, fs::Permissions::from_mode(0o755))?;
        }
    }
    write_new(&assembly.target.manifest, rendered.as_bytes())
}

fn write_new(path: &Path, bytes: &[u8]) -> io::Result<()> {
    OpenOptions::new()
        .write(true)
        .create_new(true)
        .open(path)?
        .write_all(bytes)
}
