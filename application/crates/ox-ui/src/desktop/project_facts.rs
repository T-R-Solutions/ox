//! Bounded, read-only facts about a local project shown on the start window:
//! language distribution by file size and the current Git branch.
//!
//! The scan never follows symbolic links, skips hidden and build directories
//! and stops at depth, entry and time limits, marking the result as partial.
//! It runs on a worker thread; never call it from a view.

use std::fs::{self, File};
use std::io::Read;
use std::path::{Path, PathBuf};
use std::sync::atomic::{AtomicBool, Ordering};
use std::time::{Duration, Instant};

pub(super) const MAX_DEPTH: usize = 8;
pub(super) const MAX_ENTRIES: usize = 20_000;
pub(super) const MAX_TIME: Duration = Duration::from_millis(400);
const MAX_HEAD_BYTES: u64 = 256;
const SKIPPED: [&str; 7] = [
    "target",
    "node_modules",
    "vendor",
    "dist",
    "build",
    "__pycache__",
    "venv",
];

#[derive(Debug, Clone, Copy, PartialEq, Eq, Hash, PartialOrd, Ord)]
pub(super) enum Language {
    Rust,
    Python,
    TypeScript,
    JavaScript,
    Java,
    Kotlin,
    Shell,
    Html,
    Css,
    Markdown,
    Toml,
    Json,
    Yaml,
}

impl Language {
    pub(super) const fn label(self) -> &'static str {
        match self {
            Self::Rust => "Rust",
            Self::Python => "Python",
            Self::TypeScript => "TypeScript",
            Self::JavaScript => "JavaScript",
            Self::Java => "Java",
            Self::Kotlin => "Kotlin",
            Self::Shell => "Shell",
            Self::Html => "HTML",
            Self::Css => "CSS",
            Self::Markdown => "Markdown",
            Self::Toml => "TOML",
            Self::Json => "JSON",
            Self::Yaml => "YAML",
        }
    }

    fn from_path(path: &Path) -> Option<Self> {
        let extension = path.extension()?.to_str()?.to_ascii_lowercase();
        Some(match extension.as_str() {
            "rs" => Self::Rust,
            "py" | "pyi" => Self::Python,
            "ts" | "tsx" | "mts" | "cts" => Self::TypeScript,
            "js" | "jsx" | "mjs" | "cjs" => Self::JavaScript,
            "java" => Self::Java,
            "kt" | "kts" => Self::Kotlin,
            "sh" | "bash" | "zsh" => Self::Shell,
            "html" | "htm" => Self::Html,
            "css" | "scss" => Self::Css,
            "md" | "markdown" => Self::Markdown,
            "toml" => Self::Toml,
            "json" => Self::Json,
            "yaml" | "yml" => Self::Yaml,
            _ => return None,
        })
    }
}

#[derive(Debug, Clone, PartialEq, Eq)]
pub(super) struct LanguageShare {
    pub(super) language: Language,
    pub(super) bytes: u64,
    pub(super) files: u32,
}

#[derive(Debug, Clone, PartialEq, Eq)]
pub(super) struct ProjectFacts {
    /// Recognized languages, largest first; ties ordered by language.
    pub(super) languages: Vec<LanguageShare>,
    pub(super) branch: Branch,
    /// Number of regular files visited, recognized or not.
    pub(super) files: u32,
    /// A limit stopped the scan; shares describe only the visited part.
    pub(super) limited: bool,
    /// Unreadable entries (directory, entry, type, size or a name that is
    /// not UTF-8) were skipped.
    pub(super) unreadable: bool,
}

impl ProjectFacts {
    /// The shares describe only part of the folder.
    pub(super) const fn partial(&self) -> bool {
        self.limited || self.unreadable
    }

    pub(super) fn total_bytes(&self) -> u64 {
        self.languages.iter().map(|share| share.bytes).sum()
    }
    pub(super) fn dominant(&self) -> Option<Language> {
        self.languages.first().map(|share| share.language)
    }
}

pub(super) struct Limits {
    pub(super) depth: usize,
    pub(super) entries: usize,
    pub(super) time: Duration,
}

impl Default for Limits {
    fn default() -> Self {
        Self {
            depth: MAX_DEPTH,
            entries: MAX_ENTRIES,
            time: MAX_TIME,
        }
    }
}

/// # Errors
/// Returns a user-facing message when the root is not an accessible
/// directory or the request was canceled.
pub(super) fn scan(
    root: &Path,
    limits: &Limits,
    cancel: &AtomicBool,
) -> Result<ProjectFacts, String> {
    let metadata =
        fs::symlink_metadata(root).map_err(|error| format!("Pasta indisponível: {error}"))?;
    if !metadata.file_type().is_dir() {
        return Err("O caminho não é mais uma pasta.".into());
    }
    let started = Instant::now();
    let mut shares: Vec<LanguageShare> = Vec::new();
    let mut files = 0u32;
    let mut visited = 0usize;
    let mut limited = false;
    let mut unreadable = false;
    let mut pending: Vec<(PathBuf, usize)> = vec![(root.to_path_buf(), 0)];
    'walk: while let Some((directory, depth)) = pending.pop() {
        // Every pending directory, even an empty one, honors cancellation and
        // the time budget; the remainder is reported as partial.
        if cancel.load(Ordering::Relaxed) {
            return Err("Leitura cancelada.".into());
        }
        if started.elapsed() > limits.time {
            limited = true;
            break;
        }
        let Ok(entries) = fs::read_dir(&directory) else {
            // Unreadable subdirectories are skipped; the result is partial.
            unreadable = true;
            continue;
        };
        for entry in entries {
            if cancel.load(Ordering::Relaxed) {
                return Err("Leitura cancelada.".into());
            }
            visited += 1;
            if visited > limits.entries || started.elapsed() > limits.time {
                limited = true;
                break 'walk;
            }
            let Ok(entry) = entry else {
                unreadable = true;
                continue;
            };
            // DirEntry::file_type does not follow symbolic links.
            let Ok(kind) = entry.file_type() else {
                unreadable = true;
                continue;
            };
            let name = entry.file_name();
            // A name that is not UTF-8 is not read; the result says so.
            let Some(name) = name.to_str() else {
                unreadable = true;
                continue;
            };
            if kind.is_dir() {
                if name.starts_with('.') || SKIPPED.contains(&name) {
                    continue;
                }
                if depth + 1 > limits.depth {
                    limited = true;
                    continue;
                }
                pending.push((entry.path(), depth + 1));
            } else if kind.is_file() {
                files = files.saturating_add(1);
                let path = entry.path();
                let Some(language) = Language::from_path(&path) else {
                    continue;
                };
                // An unreadable size is unknown, not zero: skip the file
                // and report the reading as partial.
                let Ok(metadata) = entry.metadata() else {
                    unreadable = true;
                    continue;
                };
                let bytes = metadata.len();
                match shares.iter_mut().find(|share| share.language == language) {
                    Some(share) => {
                        share.bytes = share.bytes.saturating_add(bytes);
                        share.files = share.files.saturating_add(1);
                    }
                    None => shares.push(LanguageShare {
                        language,
                        bytes,
                        files: 1,
                    }),
                }
            }
        }
    }
    if cancel.load(Ordering::Relaxed) {
        return Err("Leitura cancelada.".into());
    }
    shares.retain(|share| share.bytes > 0);
    shares.sort_by(|a, b| b.bytes.cmp(&a.bytes).then(a.language.cmp(&b.language)));
    Ok(ProjectFacts {
        languages: shares,
        branch: branch(root),
        files,
        limited,
        unreadable,
    })
}

/// What the bounded read of a project's Git metadata established.
#[derive(Clone, Debug, PartialEq, Eq)]
pub(super) enum Branch {
    /// No `.git` entry: the folder is not a Git work tree.
    Absent,
    /// Branch name, or a short detached commit.
    Named(String),
    /// Git metadata exists but could not be read safely; the reason is shown.
    Unavailable(&'static str),
}

/// Branch from `.git/HEAD`. Linked work trees (`.git` file with `gitdir:`)
/// are followed one step. Every read is bounded, and links are refused in
/// `.git`, in `HEAD` and in every component the `gitdir:` path adds.
pub(super) fn branch(root: &Path) -> Branch {
    let git = root.join(".git");
    let kind = match fs::symlink_metadata(&git) {
        Ok(metadata) => metadata.file_type(),
        Err(error) if error.kind() == std::io::ErrorKind::NotFound => return Branch::Absent,
        Err(_) => return Branch::Unavailable("metadados do Git ilegíveis"),
    };
    let head = if kind.is_dir() {
        read_small(&git.join("HEAD"))
    } else if kind.is_file() {
        linked_head(root, &git)
    } else {
        Err("link ou arquivo especial em .git recusado")
    };
    let head = match head {
        Ok(head) => head,
        Err(reason) => return Branch::Unavailable(reason),
    };
    let head = head.trim();
    if let Some(reference) = head.strip_prefix("ref:") {
        let name = reference.trim();
        let name = name.strip_prefix("refs/heads/").unwrap_or(name);
        return if name.is_empty() || name.contains(char::is_control) {
            Branch::Unavailable("HEAD não reconhecido")
        } else {
            Branch::Named(name.to_owned())
        };
    }
    if head.len() >= 7 && head.chars().all(|c| c.is_ascii_hexdigit()) {
        Branch::Named(format!("HEAD destacado ({})", &head[..7]))
    } else {
        Branch::Unavailable("HEAD não reconhecido")
    }
}

/// `HEAD` of a linked work tree whose `.git` file names its directory.
fn linked_head(root: &Path, git: &Path) -> Result<String, &'static str> {
    let pointer = read_small(git)?;
    let target = pointer
        .strip_prefix("gitdir:")
        .ok_or("arquivo .git não reconhecido")?
        .trim();
    let target = Path::new(target);
    let directory = if target.is_absolute() {
        target.to_path_buf()
    } else {
        root.join(target)
    };
    // Components shared with the project root were already traversed to
    // reach it; every component the pointer adds must not be a link.
    for ancestor in directory.ancestors() {
        if root.starts_with(ancestor) {
            break;
        }
        match fs::symlink_metadata(ancestor) {
            Ok(metadata) if metadata.file_type().is_symlink() => {
                return Err("link no caminho de gitdir recusado");
            }
            Ok(_) => {}
            Err(_) => return Err("diretório de gitdir ausente"),
        }
    }
    read_small(&directory.join("HEAD"))
}

fn read_small(path: &Path) -> Result<String, &'static str> {
    let metadata = fs::symlink_metadata(path).map_err(|_| "HEAD ausente")?;
    if !metadata.file_type().is_file() {
        return Err("link ou arquivo especial em HEAD recusado");
    }
    let mut bytes = Vec::new();
    File::open(path)
        .and_then(|file| file.take(MAX_HEAD_BYTES + 1).read_to_end(&mut bytes))
        .map_err(|_| "HEAD ilegível")?;
    if bytes.len() as u64 > MAX_HEAD_BYTES {
        return Err("HEAD acima do limite de leitura");
    }
    String::from_utf8(bytes).map_err(|_| "HEAD ilegível")
}

#[cfg(test)]
mod tests {
    use super::*;
    use std::sync::atomic::AtomicU64;

    static NEXT: AtomicU64 = AtomicU64::new(0);

    struct Fixture(PathBuf);

    impl Fixture {
        fn new() -> Self {
            let path = std::env::temp_dir().join(format!(
                "ox-project-facts-tests-{}-{}",
                std::process::id(),
                NEXT.fetch_add(1, Ordering::Relaxed)
            ));
            fs::create_dir(&path).unwrap();
            Self(path)
        }
        fn write(&self, relative: &str, bytes: usize) {
            let path = self.0.join(relative);
            fs::create_dir_all(path.parent().unwrap()).unwrap();
            fs::write(path, vec![b'x'; bytes]).unwrap();
        }
    }

    impl Drop for Fixture {
        fn drop(&mut self) {
            let _ = fs::remove_dir_all(&self.0);
        }
    }

    fn run(root: &Path, limits: &Limits) -> Result<ProjectFacts, String> {
        scan(root, limits, &AtomicBool::new(false))
    }

    #[test]
    fn shares_are_weighted_by_size_and_ignore_hidden_build_and_unknown_files() {
        let fixture = Fixture::new();
        fixture.write("src/main.rs", 300);
        fixture.write("src/lib.rs", 100);
        fixture.write("tools/build.py", 200);
        fixture.write("README.md", 50);
        fixture.write("notes.txt", 999);
        fixture.write("empty.json", 0);
        fixture.write("target/debug/huge.rs", 10_000);
        fixture.write("node_modules/pkg/index.js", 10_000);
        fixture.write(".hidden/secret.py", 10_000);
        let facts = run(&fixture.0, &Limits::default()).unwrap();
        assert_eq!(
            facts.languages,
            vec![
                LanguageShare {
                    language: Language::Rust,
                    bytes: 400,
                    files: 2
                },
                LanguageShare {
                    language: Language::Python,
                    bytes: 200,
                    files: 1
                },
                LanguageShare {
                    language: Language::Markdown,
                    bytes: 50,
                    files: 1
                },
            ]
        );
        assert_eq!(facts.files, 6);
        assert_eq!(facts.total_bytes(), 650);
        assert_eq!(facts.dominant(), Some(Language::Rust));
        assert!(!facts.partial());
        assert_eq!(facts.branch, Branch::Absent);
    }

    #[test]
    fn depth_entry_and_time_limits_mark_partial_results() {
        let fixture = Fixture::new();
        fixture.write("a/b/c/deep.rs", 10);
        fixture.write("top.rs", 10);
        let shallow = run(
            &fixture.0,
            &Limits {
                depth: 1,
                ..Limits::default()
            },
        )
        .unwrap();
        assert!(shallow.limited);
        assert_eq!(shallow.languages[0].files, 1);
        for index in 0..50 {
            fixture.write(&format!("many/{index}.py"), 1);
        }
        let capped = run(
            &fixture.0,
            &Limits {
                entries: 10,
                ..Limits::default()
            },
        )
        .unwrap();
        assert!(capped.limited);
        assert!(capped.files < 50);
        let timed = run(
            &fixture.0,
            &Limits {
                time: Duration::ZERO,
                ..Limits::default()
            },
        )
        .unwrap();
        assert!(timed.limited);
        let full = run(&fixture.0, &Limits::default()).unwrap();
        assert!(!full.partial());
        assert_eq!(full.files, 52);
    }

    #[cfg(unix)]
    #[test]
    fn a_name_that_is_not_utf8_marks_the_reading_partial() {
        use std::os::unix::ffi::OsStrExt as _;
        let fixture = Fixture::new();
        let name = std::ffi::OsStr::from_bytes(b"\xff.rs");
        if std::fs::write(fixture.0.join(name), b"x").is_err() {
            // The file system refuses such names; nothing to observe.
            return;
        }
        let facts = run(&fixture.0, &Limits::default()).unwrap();
        assert!(facts.unreadable && !facts.limited && facts.partial());
        assert_eq!(facts.languages.len(), 0);
    }

    #[test]
    fn cancellation_and_missing_root_return_errors() {
        let fixture = Fixture::new();
        fixture.write("x.rs", 1);
        assert!(scan(&fixture.0, &Limits::default(), &AtomicBool::new(true)).is_err());
        assert!(run(&fixture.0.join("missing"), &Limits::default()).is_err());
        assert!(run(&fixture.0.join("x.rs"), &Limits::default()).is_err());
    }

    #[test]
    fn empty_pending_directories_still_honor_time_and_cancellation() {
        // Only empty directories: no entry is ever read inside the walk.
        let fixture = Fixture::new();
        fs::create_dir_all(fixture.0.join("a/b/c")).unwrap();
        let expired = Limits {
            time: std::time::Duration::ZERO,
            ..Limits::default()
        };
        assert!(run(&fixture.0, &expired).unwrap().limited);
        let empty = Fixture::new();
        assert!(run(&empty.0, &expired).unwrap().limited);
        assert!(!run(&empty.0, &Limits::default()).unwrap().partial());
        assert!(scan(&empty.0, &Limits::default(), &AtomicBool::new(true)).is_err());
    }

    #[cfg(unix)]
    #[test]
    fn symbolic_links_are_never_followed() {
        use std::os::unix::fs::symlink;
        let outside = Fixture::new();
        outside.write("big.py", 5_000);
        outside.write(".git/HEAD", 0);
        fs::write(outside.0.join(".git/HEAD"), "ref: refs/heads/outside\n").unwrap();
        let fixture = Fixture::new();
        fixture.write("main.rs", 10);
        symlink(&outside.0, fixture.0.join("linked-dir")).unwrap();
        symlink(outside.0.join("big.py"), fixture.0.join("linked.py")).unwrap();
        symlink(outside.0.join(".git"), fixture.0.join(".git")).unwrap();
        let facts = run(&fixture.0, &Limits::default()).unwrap();
        assert_eq!(facts.languages.len(), 1);
        assert_eq!(facts.languages[0].language, Language::Rust);
        assert_eq!(
            facts.branch,
            Branch::Unavailable("link ou arquivo especial em .git recusado")
        );
        let link = Fixture::new();
        symlink(&fixture.0, link.0.join("root")).unwrap();
        assert!(run(&link.0.join("root"), &Limits::default()).is_err());
    }

    #[test]
    fn branch_reads_bounded_head_and_linked_work_trees() {
        let named = |name: &str| Branch::Named(name.to_owned());
        let fixture = Fixture::new();
        assert_eq!(branch(&fixture.0), Branch::Absent);
        fixture.write(".git/HEAD", 0);
        fs::write(fixture.0.join(".git/HEAD"), "ref: refs/heads/feature/ui\n").unwrap();
        assert_eq!(branch(&fixture.0), named("feature/ui"));
        fs::write(
            fixture.0.join(".git/HEAD"),
            "0123456789abcdef0123456789abcdef01234567\n",
        )
        .unwrap();
        assert_eq!(branch(&fixture.0), named("HEAD destacado (0123456)"));
        fs::write(
            fixture.0.join(".git/HEAD"),
            format!("ref: refs/heads/{}", "a".repeat(300)),
        )
        .unwrap();
        assert_eq!(
            branch(&fixture.0),
            Branch::Unavailable("HEAD acima do limite de leitura")
        );
        fs::write(fixture.0.join(".git/HEAD"), "garbage").unwrap();
        assert_eq!(
            branch(&fixture.0),
            Branch::Unavailable("HEAD não reconhecido")
        );
        fs::remove_file(fixture.0.join(".git/HEAD")).unwrap();
        assert_eq!(branch(&fixture.0), Branch::Unavailable("HEAD ausente"));
        let worktree = Fixture::new();
        fs::write(
            worktree.0.join(".git"),
            format!("gitdir: {}\n", fixture.0.join(".git").display()),
        )
        .unwrap();
        fs::write(fixture.0.join(".git/HEAD"), "ref: refs/heads/main\n").unwrap();
        assert_eq!(branch(&worktree.0), named("main"));
    }

    #[test]
    fn linked_work_tree_pointer_never_crosses_a_link() {
        use std::os::unix::fs::symlink;
        let main = Fixture::new();
        main.write(".git/worktrees/wt/HEAD", 0);
        fs::write(
            main.0.join(".git/worktrees/wt/HEAD"),
            "ref: refs/heads/wt\n",
        )
        .unwrap();
        let worktree = Fixture::new();
        // An intermediate component of the pointer is a link to the real metadata.
        symlink(main.0.join(".git"), worktree.0.join("linked-git")).unwrap();
        fs::write(worktree.0.join(".git"), "gitdir: linked-git/worktrees/wt\n").unwrap();
        assert_eq!(
            branch(&worktree.0),
            Branch::Unavailable("link no caminho de gitdir recusado")
        );
        fs::write(
            worktree.0.join(".git"),
            format!("gitdir: {}\n", main.0.join(".git/worktrees/wt").display()),
        )
        .unwrap();
        assert_eq!(branch(&worktree.0), Branch::Named("wt".to_owned()));
        fs::write(worktree.0.join(".git"), "gitdir: missing/dir\n").unwrap();
        assert_eq!(
            branch(&worktree.0),
            Branch::Unavailable("diretório de gitdir ausente")
        );
    }
}
