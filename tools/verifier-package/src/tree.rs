//! Árvore do pacote comparada com a lista positiva, sem seguir links.

use std::collections::{BTreeMap, BTreeSet};
use std::fs;
use std::io;
use std::os::unix::fs::PermissionsExt as _;
use std::path::{Path, PathBuf};

use crate::manifest::Manifest;
use crate::origin::{self, Veto};
use crate::paths::RelPath;
use crate::report::Violation;
use crate::sha256;

/// Conteúdo observado de uma entrada declarada.
pub struct Observed {
    pub bytes: u64,
    pub content: Vec<u8>,
    pub executable: bool,
}

/// Scripts entregues sem o bit de execução mudam o resultado dos testes do verificador.
pub fn is_executable(metadata: &fs::Metadata) -> bool {
    metadata.permissions().mode() & 0o111 != 0
}

struct Tree {
    files: BTreeMap<String, PathBuf>,
    dirs: BTreeSet<String>,
}

fn walk(root: &Path, out: &mut Vec<Violation>) -> io::Result<Tree> {
    let mut tree = Tree {
        files: BTreeMap::new(),
        dirs: BTreeSet::new(),
    };
    let mut pending = vec![(root.to_path_buf(), String::new())];
    while let Some((dir, prefix)) = pending.pop() {
        let mut names = Vec::new();
        for item in fs::read_dir(&dir)? {
            names.push(item?.file_name());
        }
        names.sort();
        for name in names {
            let full = dir.join(&name);
            let Some(name) = name.to_str() else {
                let at = if prefix.is_empty() {
                    "."
                } else {
                    prefix.as_str()
                };
                out.push(Violation::new("nome-invalido", at, "nome não UTF-8"));
                continue;
            };
            let rel = if prefix.is_empty() {
                name.to_owned()
            } else {
                format!("{prefix}/{name}")
            };
            let kind = fs::symlink_metadata(&full)?.file_type();
            if kind.is_symlink() {
                out.push(Violation::new(
                    "link-simbolico",
                    rel,
                    "links não são seguidos",
                ));
            } else if kind.is_dir() {
                // Diretório vedado dentro do pacote: não desce nem enumera (POL-11).
                let vetoed = RelPath::parse(&rel)
                    .ok()
                    .and_then(|p| origin::classify(&p, false))
                    .is_some_and(|v| matches!(v, Veto::Prohibited(_)));
                if vetoed {
                    out.push(Violation::new(
                        "origem-vedada",
                        "pacote",
                        "diretório vedado no pacote (POL-11)",
                    ));
                    continue;
                }
                tree.dirs.insert(rel.clone());
                pending.push((full, rel));
            } else if kind.is_file() {
                tree.files.insert(rel, full);
            } else {
                out.push(Violation::new(
                    "tipo-nao-suportado",
                    rel,
                    "apenas arquivos regulares e diretórios",
                ));
            }
        }
    }
    Ok(tree)
}

/// Compara o pacote com o manifesto e devolve o conteúdo das entradas presentes.
pub fn compare(
    root: &Path,
    manifest: &Manifest,
    out: &mut Vec<Violation>,
) -> io::Result<BTreeMap<RelPath, Observed>> {
    let tree = walk(root, out)?;
    let declared: BTreeSet<&str> = manifest.entries.iter().map(|e| e.path.as_str()).collect();
    let mut observed = BTreeMap::new();
    for entry in manifest.entries.iter().filter(|e| !origin::prohibited(e)) {
        let Some(full) = tree.files.get(entry.path.as_str()) else {
            let detail = if tree.dirs.contains(entry.path.as_str()) {
                "é diretório"
            } else {
                "não encontrado"
            };
            out.push(Violation::new(
                "arquivo-ausente",
                entry.path.as_str(),
                detail,
            ));
            continue;
        };
        let content = fs::read(full)?;
        if sha256::hex(&sha256::digest(&content)) != entry.sha256 {
            out.push(Violation::new(
                "hash-divergente",
                entry.path.as_str(),
                "sha256 observado difere do declarado",
            ));
        }
        let bytes = content.len() as u64;
        let executable = is_executable(&fs::symlink_metadata(full)?);
        observed.insert(
            entry.path.clone(),
            Observed {
                bytes,
                content,
                executable,
            },
        );
    }
    for rel in tree
        .files
        .keys()
        .filter(|rel| !declared.contains(rel.as_str()))
    {
        out.push(Violation::new(
            "arquivo-inesperado",
            rel.as_str(),
            "fora da lista positiva",
        ));
    }
    for dir in &tree.dirs {
        let prefix = format!("{dir}/");
        if !declared.iter().any(|path| path.starts_with(&prefix)) {
            out.push(Violation::new(
                "diretorio-inesperado",
                dir.as_str(),
                "sem entrada listada",
            ));
        }
    }
    Ok(observed)
}
