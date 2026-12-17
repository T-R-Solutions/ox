//! Manifesto de hashes dos inputs autorizados de uma rodada.
//!
//! A lista declara caminhos relativos a uma raiz. Caminhos vedados (POL-11) ou de
//! segredos são recusados por decisão lexical, antes de qualquer acesso ao sistema de
//! arquivos; os demais são resolvidos componente a componente sem seguir links.

use std::fmt::Write as _;
use std::fs;
use std::io::ErrorKind;
use std::path::{Component, Path, PathBuf};

use crate::json::Out;
use crate::sha256;

/// Primeiro componente de diretórios que nunca entram no manifesto.
const FORBIDDEN_ROOTS: [&str; 7] = [
    ".git", ".claude", ".local", ".cache", ".aws", ".ssh", ".gnupg",
];
/// Áreas privadas do Codex CLI sob `.codex/`.
const FORBIDDEN_CODEX: [&str; 6] = [
    "sessions",
    "history.jsonl",
    "auth.json",
    "log",
    "logs",
    "archived_sessions",
];

/// `tools/auditor` em qualquer posição e caixa (POL-11). Decisão sem E/S.
pub fn names_auditor_kit(path: &Path) -> bool {
    let parts: Vec<String> = path
        .components()
        .filter_map(|c| match c {
            Component::Normal(part) => Some(part.to_string_lossy().to_lowercase()),
            _ => None,
        })
        .collect();
    parts
        .windows(2)
        .any(|w| w[0] == "tools" && w[1] == "auditor")
}

fn secret_name(name: &str) -> bool {
    name == ".env"
        || name.starts_with(".env.")
        || Path::new(name)
            .extension()
            .is_some_and(|e| e.eq_ignore_ascii_case("pem") || e.eq_ignore_ascii_case("key"))
        || name.starts_with("id_rsa")
        || name.starts_with("id_ed25519")
        || name.starts_with("credentials")
}

/// Veto lexical de um caminho relativo já validado (componentes normais).
fn vetoed(parts: &[&str]) -> bool {
    let lower: Vec<String> = parts.iter().map(|p| p.to_lowercase()).collect();
    lower
        .windows(2)
        .any(|w| w[0] == "tools" && w[1] == "auditor")
        || FORBIDDEN_ROOTS.contains(&lower[0].as_str())
        || (lower[0] == ".codex"
            && lower
                .get(1)
                .is_some_and(|p| FORBIDDEN_CODEX.contains(&p.as_str())))
        || lower.last().is_some_and(|name| secret_name(name))
}

/// Componentes de um caminho relativo normalizado, ou `None` se inválido.
fn components(path: &str) -> Option<Vec<&str>> {
    if path.is_empty()
        || path.starts_with('/')
        || path.contains('\\')
        || path.chars().any(char::is_control)
    {
        return None;
    }
    let parts: Vec<&str> = path.split('/').collect();
    parts
        .iter()
        .all(|p| !p.is_empty() && *p != "." && *p != "..")
        .then_some(parts)
}

#[derive(Debug, PartialEq, Eq)]
enum Resolved {
    File(PathBuf),
    Problem(&'static str),
}

fn resolve(root: &Path, parts: &[&str]) -> Resolved {
    let mut current = root.to_path_buf();
    for (index, part) in parts.iter().enumerate() {
        current.push(part);
        match fs::symlink_metadata(&current) {
            Ok(meta) if meta.file_type().is_symlink() => {
                return Resolved::Problem("origem-com-link");
            }
            Ok(meta) if index + 1 == parts.len() => {
                return if meta.is_file() {
                    Resolved::File(current)
                } else {
                    Resolved::Problem("nao-regular")
                };
            }
            Ok(meta) if meta.is_dir() => {}
            Ok(_) => return Resolved::Problem("nao-regular"),
            Err(e) if e.kind() == ErrorKind::NotFound => return Resolved::Problem("ausente"),
            Err(_) => return Resolved::Problem("ilegivel"),
        }
    }
    Resolved::Problem("caminho-invalido")
}

/// Manifesto montado: saída JSON e quantidade de entradas com problema.
pub struct Manifest {
    pub out: Out,
    pub problems: u64,
}

/// Monta o manifesto a partir da lista (UTF-8, um caminho por linha; linhas vazias e
/// iniciadas por `#` são ignoradas).
pub fn build(root: &Path, list: &str) -> Manifest {
    let mut ok: Vec<(String, String, u64)> = Vec::new();
    let mut problems: Vec<(String, &'static str)> = Vec::new();
    for (index, raw) in list.lines().enumerate() {
        let line_no = index + 1;
        let path = raw.strip_suffix('\r').unwrap_or(raw);
        if path.trim().is_empty() || path.starts_with('#') {
            continue;
        }
        let Some(parts) = components(path) else {
            problems.push((format!("<linha:{line_no}>"), "caminho-invalido"));
            continue;
        };
        if vetoed(&parts) {
            problems.push((format!("<vedado:linha:{line_no}>"), "origem-vedada"));
            continue;
        }
        let normalized = parts.join("/");
        if ok.iter().any(|(p, _, _)| *p == normalized)
            || problems.iter().any(|(p, _)| *p == normalized)
        {
            problems.push((format!("<linha:{line_no}>"), "duplicado"));
            continue;
        }
        match resolve(root, &parts) {
            Resolved::File(file) => match (sha256::file(&file), fs::metadata(&file)) {
                (Ok(digest), Ok(meta)) => ok.push((normalized, digest, meta.len())),
                _ => problems.push((normalized, "ilegivel")),
            },
            Resolved::Problem(code) => problems.push((normalized, code)),
        }
    }
    ok.sort();
    problems.sort();
    let canonical = ok.iter().fold(String::new(), |mut acc, (path, digest, _)| {
        let _ = writeln!(acc, "{digest}  {path}");
        acc
    });
    let entries = ok
        .iter()
        .map(|(path, digest, bytes)| {
            Out::obj([
                ("caminho", Out::str(path.as_str())),
                ("sha256", Out::str(digest.as_str())),
                ("bytes", Out::Int(*bytes)),
            ])
        })
        .collect();
    let problem_out = problems
        .iter()
        .map(|(path, code)| {
            Out::obj([
                ("caminho", Out::str(path.as_str())),
                ("problema", Out::str(*code)),
            ])
        })
        .collect();
    Manifest {
        out: Out::obj([
            ("estado", Out::str("AVAILABLE")),
            (
                "digest",
                Out::str(sha256::hex(&sha256::digest(canonical.as_bytes()))),
            ),
            (
                "digest_formato",
                Out::str(
                    "sha256 das linhas \"<sha256>  <caminho>\\n\" das entradas válidas, ordenadas",
                ),
            ),
            ("entradas", Out::Arr(entries)),
            ("problemas", Out::Arr(problem_out)),
        ]),
        problems: u64::try_from(problems.len()).unwrap_or(u64::MAX),
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn veto_lexical_do_kit_em_qualquer_caixa_e_posicao() {
        assert!(names_auditor_kit(Path::new("tools/auditor/x")));
        assert!(names_auditor_kit(Path::new("/a/b/Tools/AUDITOR")));
        assert!(names_auditor_kit(Path::new("./x/tools/auditor/../y")));
        assert!(!names_auditor_kit(Path::new("tools/auditoria/x")));
        assert!(!names_auditor_kit(Path::new("auditor/tools")));
    }

    #[test]
    fn veta_areas_privadas_e_segredos() {
        for path in [
            "tools/auditor/a",
            "x/TOOLS/Auditor",
            ".git/config",
            ".claude/settings.json",
            ".CLAUDE/x",
            ".local/a",
            ".cache/a",
            ".aws/credentials",
            ".codex/sessions/a.jsonl",
            ".codex/auth.json",
            "a/.env",
            "a/.env.local",
            "a/server.pem",
            "a/id_rsa.pub",
        ] {
            let parts = components(path).unwrap();
            assert!(vetoed(&parts), "{path}");
        }
        for path in [
            ".codex/skills/rust/SKILL.md",
            "sdd/workflow.md",
            "tools/governance/x.py",
        ] {
            let parts = components(path).unwrap();
            assert!(!vetoed(&parts), "{path}");
        }
    }

    #[test]
    fn caminhos_invalidos() {
        for path in [
            "", "/abs", "a//b", "a/./b", "a/../b", "..", "a\\b", "a\u{1}b", "a/",
        ] {
            assert_eq!(components(path), None, "{path:?}");
        }
    }
}
