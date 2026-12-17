//! Origem atual no checkout: resolução componente a componente, sem seguir links.

use std::collections::{BTreeMap, BTreeSet};
use std::fs;
use std::io::{self, ErrorKind};
use std::path::{Path, PathBuf};

use crate::excerpts;
use crate::manifest::{Entry, Manifest, Origin};
use crate::origin;
use crate::paths::RelPath;
use crate::projection;
use crate::report::Violation;
use crate::sha256;
use crate::tree::{Observed, is_executable};

#[derive(Debug, PartialEq, Eq)]
pub enum State {
    Regular(PathBuf),
    Missing,
    NotRegular,
    Symlink,
}

/// Resolve `rel` sob `checkout` com `symlink_metadata` em cada componente.
pub fn resolve(checkout: &Path, rel: &RelPath) -> io::Result<State> {
    let parts: Vec<&str> = rel.components().collect();
    let mut current = checkout.to_path_buf();
    for (index, part) in parts.iter().enumerate() {
        current.push(part);
        let metadata = match fs::symlink_metadata(&current) {
            Ok(metadata) => metadata,
            Err(error) if error.kind() == ErrorKind::NotFound => return Ok(State::Missing),
            Err(error) => return Err(error),
        };
        let kind = metadata.file_type();
        if kind.is_symlink() {
            return Ok(State::Symlink);
        }
        if index + 1 == parts.len() {
            return Ok(if kind.is_file() {
                State::Regular(current)
            } else {
                State::NotRegular
            });
        }
        if !kind.is_dir() {
            return Ok(State::Missing);
        }
    }
    Ok(State::Missing)
}

/// Raízes de onde os originais podem vir.
pub struct Roots<'a> {
    pub checkout: &'a Path,
    pub previous: Option<&'a Path>,
}

/// Falha ao obter um original: código estável e detalhe.
type Failure = (&'static str, String);

impl Roots<'_> {
    /// Lê um original sem seguir links; devolve também se é executável.
    fn read(&self, previous: bool, rel: &RelPath) -> Result<(Vec<u8>, bool), Failure> {
        let root = if previous {
            self.previous.ok_or_else(|| {
                (
                    "anterior-nao-informado",
                    "use --previous <diretório>".to_owned(),
                )
            })?
        } else {
            self.checkout
        };
        let inaccessible = |e: &io::Error| ("origem-inacessivel", format!("{:?}", e.kind()));
        match resolve(root, rel).map_err(|e| inaccessible(&e))? {
            State::Missing => Err(("origem-ausente", rel.as_str().to_owned())),
            State::NotRegular => Err(("origem-invalida", "não é arquivo regular".to_owned())),
            State::Symlink => Err(("origem-com-link", "link simbólico no caminho".to_owned())),
            State::Regular(path) => fs::symlink_metadata(&path)
                .and_then(|meta| Ok((fs::read(path)?, is_executable(&meta))))
                .map_err(|e| inaccessible(&e)),
        }
    }

    /// Original de uma entrada copiada ou projetada.
    pub fn original(&self, entry: &Entry) -> Result<(Vec<u8>, bool), Failure> {
        let path = entry
            .origin
            .source()
            .ok_or_else(|| ("origem-invalida", "entrada sem original".to_owned()))?;
        self.read(entry.origin.is_previous(), path)
    }
}

/// Confere a origem das entradas liberadas pelos vetos e refaz cada representação.
pub fn check(
    roots: &Roots<'_>,
    manifest: &Manifest,
    allowed: &BTreeSet<RelPath>,
    observed: &BTreeMap<RelPath, Observed>,
    out: &mut Vec<Violation>,
) {
    for entry in &manifest.entries {
        let subject = entry.path.as_str();
        let found = observed.get(&entry.path);
        let delivered = found.map(|o| o.content.as_slice());
        let result = match &entry.origin {
            Origin::Generated => {
                excerpts(roots, entry, None, delivered, out);
                Ok(())
            }
            _ if !allowed.contains(&entry.path) => Ok(()),
            Origin::Index => match delivered {
                Some(bytes) if bytes != projection::index(manifest).as_bytes() => Err((
                    "indice-de-representacoes",
                    "índice difere do manifesto".to_owned(),
                )),
                _ => Ok(()),
            },
            Origin::Excerpt(path) => roots.read(false, path).map(|_| {
                excerpts(roots, entry, Some(path), delivered, out);
            }),
            Origin::Copy(_) | Origin::Previous(_) => {
                roots.original(entry).and_then(|(bytes, executable)| {
                    same_mode(found, executable)?;
                    if sha256::hex(&sha256::digest(&bytes)) == entry.sha256 {
                        Ok(())
                    } else {
                        Err((
                            "copia-divergente",
                            "bytes diferentes da origem atual".to_owned(),
                        ))
                    }
                })
            }
            Origin::Projected { .. } => roots.original(entry).and_then(|(bytes, executable)| {
                same_mode(found, executable)?;
                represented(entry, &bytes, manifest, delivered)
            }),
        };
        if let Err((code, detail)) = result {
            out.push(Violation::new(code, subject, detail));
        }
    }
}

fn same_mode(found: Option<&Observed>, executable: bool) -> Result<(), Failure> {
    match found {
        Some(observed) if observed.executable != executable => Err((
            "permissao-divergente",
            "bit de execução difere do original".to_owned(),
        )),
        _ => Ok(()),
    }
}

/// A representação vale se o original é o declarado e se refazê-la dá os mesmos bytes.
fn represented(
    entry: &Entry,
    original: &[u8],
    manifest: &Manifest,
    delivered: Option<&[u8]>,
) -> Result<(), Failure> {
    if sha256::hex(&sha256::digest(original)) != entry.original {
        return Err((
            "original-divergente",
            "sha256 atual difere do original declarado".to_owned(),
        ));
    }
    let derived =
        projection::derive(entry, original, manifest).map_err(|e| ("projecao-recusada", e))?;
    match delivered {
        Some(bytes) if bytes != derived => Err((
            "representacao-divergente",
            "não corresponde à projeção declarada do original".to_owned(),
        )),
        _ => Ok(()),
    }
}

fn excerpts(
    roots: &Roots<'_>,
    entry: &Entry,
    expected: Option<&RelPath>,
    delivered: Option<&[u8]>,
    out: &mut Vec<Violation>,
) {
    let Some(text) = delivered.and_then(|b| std::str::from_utf8(b).ok()) else {
        return;
    };
    let load = |path: &RelPath| {
        // O veto vem antes de qualquer acesso ao sistema de arquivos.
        if origin::classify(path, false).is_some() {
            return Err("origem vedada ou excluída");
        }
        let (bytes, _) = roots.read(false, path).map_err(|(code, _)| code)?;
        String::from_utf8(bytes).map_err(|_| "origem não UTF-8")
    };
    excerpts::check(entry.path.as_str(), text, expected, load, out);
}
