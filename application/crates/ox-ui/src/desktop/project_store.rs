//! Bounded convenience metadata, independent from task/evidence persistence.
//!
//! All cooperating local writers lock the stable sidecar before reading afresh.
//! Publication is a same-directory rename after syncing the staged snapshot.
//! This Linux/local-filesystem contract does not confine hostile path replacement
//! or establish power-loss durability. Never run these blocking operations in a view.

use std::ffi::OsString;
use std::fs::{self, File, OpenOptions};
use std::io::{self, Read, Write};
use std::path::{Component, Path, PathBuf};
use std::sync::atomic::{AtomicU64, Ordering};
use std::time::{SystemTime, UNIX_EPOCH};

const MAGIC: &[u8; 8] = b"OXRECENT";
/// Format 1 stores paths only; format 2 adds the last opening time and the pin.
/// Format 1 is read without loss and rewritten as format 2 on the next change.
const LEGACY_VERSION: u32 = 1;
const VERSION: u32 = 2;
const MAX_ENTRIES: usize = 20;
/// Pins are bounded below the entry cap so a new opening can always evict.
pub(super) const MAX_PINNED: usize = 10;
const MAX_PATH_BYTES: usize = 16 * 1024;
const MAX_SNAPSHOT_BYTES: usize = 16 + MAX_ENTRIES * (4 + MAX_PATH_BYTES + 9);
static NEXT_FILE: AtomicU64 = AtomicU64::new(0);

pub(super) fn history_path() -> Result<PathBuf, String> {
    state_path(std::env::var_os("XDG_STATE_HOME"), std::env::var_os("HOME"))
}

fn state_path(xdg: Option<OsString>, home: Option<OsString>) -> Result<PathBuf, String> {
    let root = match xdg.filter(|value| !value.is_empty()) {
        Some(value) => PathBuf::from(value),
        None => PathBuf::from(home.ok_or("HOME não está disponível para os recentes.")?)
            .join(".local/state"),
    };
    if !root.is_absolute() {
        return Err("O diretório de estado dos recentes deve ser absoluto.".into());
    }
    Ok(root.join("ox/recent-projects.v1"))
}

/// One remembered project. `opened` is seconds since the Unix epoch and is
/// unknown (`None`) for entries migrated from format 1.
#[derive(Debug, Clone, PartialEq, Eq)]
pub(super) struct RecentEntry {
    pub(super) path: PathBuf,
    pub(super) opened: Option<u64>,
    pub(super) pinned: bool,
}

impl RecentEntry {
    #[cfg(test)]
    pub(super) fn new(path: impl Into<PathBuf>, opened: Option<u64>, pinned: bool) -> Self {
        Self {
            path: path.into(),
            opened,
            pinned,
        }
    }
}

pub(super) fn now_seconds() -> u64 {
    SystemTime::now()
        .duration_since(UNIX_EPOCH)
        .map_or(0, |elapsed| elapsed.as_secs())
}

pub(super) struct RecentStore {
    path: PathBuf,
}

impl RecentStore {
    pub(super) const fn new(path: PathBuf) -> Self {
        Self { path }
    }

    pub(super) fn load(&self) -> Result<Vec<RecentEntry>, String> {
        let _lock = self.lock()?;
        self.read().map_err(ReadError::message)
    }

    pub(super) fn record(&self, path: &Path) -> Result<Vec<RecentEntry>, String> {
        self.record_at(path, now_seconds())
    }

    fn record_at(&self, path: &Path, now: u64) -> Result<Vec<RecentEntry>, String> {
        let canonical = fs::canonicalize(path)
            .map_err(|error| format!("Não foi possível localizar o projeto: {error}"))?;
        if !canonical.is_dir() {
            return Err("O projeto deve ser um diretório existente.".into());
        }
        validate_path(&canonical).map_err(|reason| format!("Projeto inválido: {reason}"))?;
        let _lock = self.lock()?;
        let mut entries = self.read().map_err(ReadError::message)?;
        let pinned = entries
            .iter()
            .any(|entry| entry.path == canonical && entry.pinned);
        entries.retain(|entry| entry.path != canonical);
        entries.insert(
            0,
            RecentEntry {
                path: canonical,
                opened: Some(now),
                pinned,
            },
        );
        // Evict the least recently opened unpinned reference. MAX_PINNED keeps
        // at least one candidate besides the entry just opened.
        while entries.len() > MAX_ENTRIES {
            let index = entries
                .iter()
                .rposition(|entry| !entry.pinned)
                .filter(|index| *index > 0)
                .unwrap_or(entries.len() - 1);
            entries.remove(index);
        }
        self.publish(&entries)?;
        Ok(entries)
    }

    /// Pins or unpins a stored reference without changing its opening time.
    pub(super) fn pin(&self, path: &Path, pinned: bool) -> Result<Vec<RecentEntry>, String> {
        validate_path(path).map_err(|reason| format!("Caminho inválido: {reason}"))?;
        let _lock = self.lock()?;
        let mut entries = self.read().map_err(ReadError::message)?;
        let count = entries.iter().filter(|entry| entry.pinned).count();
        let entry = entries
            .iter_mut()
            .find(|entry| entry.path == path)
            .ok_or("O projeto não está mais nos recentes.")?;
        if pinned && !entry.pinned && count >= MAX_PINNED {
            return Err(format!(
                "Limite de {MAX_PINNED} projetos fixados atingido. Desafixe um projeto antes."
            ));
        }
        entry.pinned = pinned;
        self.publish(&entries)?;
        Ok(entries)
    }

    pub(super) fn remove(&self, path: &Path) -> Result<Vec<RecentEntry>, String> {
        // Missing projects remain removable. UI passes the stored canonical identity.
        validate_path(path).map_err(|reason| format!("Caminho inválido: {reason}"))?;
        let _lock = self.lock()?;
        let mut entries = self.read().map_err(ReadError::message)?;
        entries.retain(|entry| entry.path != path);
        self.publish(&entries)?;
        Ok(entries)
    }

    pub(super) fn reset(&self) -> Result<Vec<RecentEntry>, String> {
        let _lock = self.lock()?;
        match self.read() {
            Ok(_) => {}
            Err(ReadError::Corrupt(_)) => self.backup()?,
            Err(error) => return Err(error.message()),
        }
        self.publish(&[])?;
        Ok(Vec::new())
    }

    fn parent(&self) -> Result<&Path, String> {
        if !self.path.is_absolute() || self.path.file_name().is_none() {
            return Err("O arquivo dos recentes deve ter um caminho absoluto válido.".into());
        }
        if self
            .path
            .components()
            .any(|part| matches!(part, Component::ParentDir))
        {
            return Err("O caminho dos recentes não pode conter '..'.".into());
        }
        self.path
            .parent()
            .ok_or_else(|| "Diretório de estado inválido.".into())
    }

    fn lock_path(&self) -> PathBuf {
        let mut name = self.path.as_os_str().to_os_string();
        name.push(".lock");
        PathBuf::from(name)
    }

    fn lock(&self) -> Result<LockedFile, String> {
        ensure_directory(self.parent()?)?;
        let path = self.lock_path();
        let lock = open_regular(&path, true)
            .map_err(|error| format!("Não foi possível acessar o lock dos recentes: {error}"))?
            .ok_or("Lock dos recentes indisponível.")?;
        lock.try_lock().map_err(|error| {
            format!("Recentes ocupados ou indisponíveis; tente novamente depois: {error}")
        })?;
        // Never unlink the sidecar: replacing its inode would allow two
        // independently locked writers.
        Ok(LockedFile(lock))
    }

    fn read(&self) -> Result<Vec<RecentEntry>, ReadError> {
        let Some(file) =
            open_regular(&self.path, false).map_err(|error| ReadError::Io(error.to_string()))?
        else {
            return Ok(Vec::new());
        };
        let mut bytes = Vec::new();
        file.take((MAX_SNAPSHOT_BYTES + 1) as u64)
            .read_to_end(&mut bytes)
            .map_err(|error| ReadError::Io(error.to_string()))?;
        decode(&bytes)
    }

    fn publish(&self, entries: &[RecentEntry]) -> Result<(), String> {
        let bytes = encode(entries);
        // Staging is unique; abandoned stages from interrupted processes are never
        // promoted on startup or mistaken for the committed snapshot.
        let (path, mut file) = self.exclusive_file("stage")?;
        let mut stage = Stage {
            path,
            published: false,
        };
        file.write_all(&bytes)
            .and_then(|()| file.sync_all())
            .map_err(|error| format!("Não foi possível preparar os recentes: {error}"))?;
        // Validate the destination again; cooperative writers still hold the lock.
        open_regular(&self.path, false)
            .map_err(|error| format!("Destino dos recentes inválido: {error}"))?;
        fs::rename(&stage.path, &self.path)
            .map_err(|error| format!("Não foi possível publicar os recentes: {error}"))?;
        stage.published = true;
        self.sync_parent().map_err(|error| {
            format!("Recentes publicados, mas a sincronização falhou; o estado pode já estar aplicado: {error}")
        })
    }

    fn backup(&self) -> Result<(), String> {
        let source = open_regular(&self.path, false)
            .map_err(|error| format!("Não foi possível preservar os recentes: {error}"))?
            .ok_or("O arquivo dos recentes mudou antes do backup.")?;
        if source.metadata().map_err(|error| error.to_string())?.len() > MAX_SNAPSHOT_BYTES as u64 {
            return Err("Histórico excede o limite de tamanho. O original foi preservado; mova-o manualmente para um backup antes de redefinir os recentes.".into());
        }
        let (path, mut backup) = self.exclusive_file("corrupt-backup")?;
        // Bound explicit recovery too; do not copy arbitrary oversized files.
        // A failed/partial backup stays visible and the original is not overwritten.
        let copied = io::copy(
            &mut source.take((MAX_SNAPSHOT_BYTES + 1) as u64),
            &mut backup,
        )
        .map_err(|error| {
            format!(
                "Backup incompleto em {}; o original foi preservado: {error}",
                path.display()
            )
        })?;
        if copied > MAX_SNAPSHOT_BYTES as u64 {
            return Err(format!(
                "Histórico cresceu durante o backup em {}; o original foi preservado. Recuperação manual necessária.",
                path.display()
            ));
        }
        backup
            .sync_all()
            .and_then(|()| self.sync_parent())
            .map_err(|error| {
                format!(
                    "Backup incompleto em {}; o original foi preservado: {error}",
                    path.display()
                )
            })
    }

    fn exclusive_file(&self, kind: &str) -> Result<(PathBuf, File), String> {
        for _ in 0..32 {
            let mut name = self.path.as_os_str().to_os_string();
            name.push(format!(
                ".{kind}-{}-{}",
                std::process::id(),
                NEXT_FILE.fetch_add(1, Ordering::Relaxed)
            ));
            let path = PathBuf::from(name);
            match OpenOptions::new().write(true).create_new(true).open(&path) {
                Ok(file) => return Ok((path, file)),
                Err(error) if error.kind() == io::ErrorKind::AlreadyExists => {}
                Err(error) => {
                    return Err(format!(
                        "Não foi possível criar {kind} dos recentes: {error}"
                    ));
                }
            }
        }
        Err(format!(
            "Não foi possível reservar {kind} exclusivo para os recentes."
        ))
    }

    fn sync_parent(&self) -> io::Result<()> {
        File::open(self.parent().map_err(io::Error::other)?)?.sync_all()
    }
}

struct LockedFile(File);

impl Drop for LockedFile {
    fn drop(&mut self) {
        // An unrelated concurrent fork can temporarily inherit open descriptors.
        // Explicit unlock releases this open-file-description lock immediately,
        // rather than waiting for the child's exec/exit to close inherited copies.
        let _ = self.0.unlock();
    }
}

struct Stage {
    path: PathBuf,
    published: bool,
}

impl Drop for Stage {
    fn drop(&mut self) {
        if !self.published {
            let _ = fs::remove_file(&self.path);
        }
    }
}

enum ReadError {
    Corrupt(String),
    Unsupported(u32),
    Io(String),
}

impl ReadError {
    fn message(self) -> String {
        match self {
            Self::Corrupt(reason) => format!(
                "Histórico de recentes corrompido ({reason}). Use Redefinir recentes para preservar um backup e começar vazio."
            ),
            Self::Unsupported(version) => format!(
                "Versão {version} do histórico não suportada. O arquivo foi preservado; use uma versão compatível do Ox."
            ),
            Self::Io(reason) => {
                format!("Não foi possível ler os recentes; o arquivo foi preservado: {reason}")
            }
        }
    }
}

fn open_regular(path: &Path, create: bool) -> io::Result<Option<File>> {
    match fs::symlink_metadata(path) {
        Ok(metadata) if !metadata.file_type().is_file() => {
            return Err(io::Error::other(
                "links e arquivos especiais não são permitidos",
            ));
        }
        Ok(_) => {}
        Err(error) if error.kind() == io::ErrorKind::NotFound && create => {
            match OpenOptions::new()
                .read(true)
                .write(true)
                .create_new(true)
                .open(path)
            {
                Ok(file) => return Ok(Some(file)),
                Err(error) if error.kind() == io::ErrorKind::AlreadyExists => {
                    return open_regular(path, false);
                }
                Err(error) => return Err(error),
            }
        }
        Err(error) if error.kind() == io::ErrorKind::NotFound => return Ok(None),
        Err(error) => return Err(error),
    }
    let file = OpenOptions::new().read(true).write(create).open(path)?;
    if !file.metadata()?.is_file() {
        return Err(io::Error::other("o arquivo de estado não é regular"));
    }
    Ok(Some(file))
}

fn ensure_directory(path: &Path) -> Result<(), String> {
    let mut current = PathBuf::new();
    for part in path.components() {
        current.push(part);
        match fs::symlink_metadata(&current) {
            Ok(metadata) if metadata.file_type().is_dir() => {}
            Ok(_) => {
                return Err(format!(
                    "Diretório de estado inválido: {} (links não são permitidos).",
                    current.display()
                ));
            }
            Err(error) if error.kind() == io::ErrorKind::NotFound => {
                match fs::create_dir(&current) {
                    Ok(()) => {}
                    Err(error) if error.kind() == io::ErrorKind::AlreadyExists => {
                        if !fs::symlink_metadata(&current)
                            .is_ok_and(|metadata| metadata.file_type().is_dir())
                        {
                            return Err("O diretório de estado mudou durante a criação.".into());
                        }
                    }
                    Err(error) => {
                        return Err(format!(
                            "Não foi possível criar o diretório dos recentes: {error}"
                        ));
                    }
                }
            }
            Err(error) => {
                return Err(format!(
                    "Não foi possível acessar o diretório dos recentes: {error}"
                ));
            }
        }
    }
    Ok(())
}

fn validate_path(path: &Path) -> Result<(), &'static str> {
    let text = path.to_str().ok_or("o caminho deve ser UTF-8")?;
    if !path.is_absolute() || text.is_empty() || text.contains('\0') || text.len() > MAX_PATH_BYTES
    {
        return Err("o caminho deve ser absoluto, UTF-8 e limitado a 16384 bytes");
    }
    if path
        .components()
        .any(|part| matches!(part, Component::ParentDir | Component::CurDir))
    {
        return Err("o caminho deve estar normalizado");
    }
    let normalized: PathBuf = path.components().collect();
    if normalized.as_os_str() != path.as_os_str() {
        return Err("o caminho deve estar normalizado");
    }
    Ok(())
}

fn encode(entries: &[RecentEntry]) -> Vec<u8> {
    let mut bytes = Vec::new();
    bytes.extend_from_slice(MAGIC);
    bytes.extend_from_slice(&VERSION.to_le_bytes());
    bytes.extend_from_slice(
        &u32::try_from(entries.len())
            .expect("bounded snapshot entry count")
            .to_le_bytes(),
    );
    for entry in entries {
        let text = entry.path.to_str().expect("validated UTF-8 snapshot");
        bytes.extend_from_slice(
            &u32::try_from(text.len())
                .expect("validated bounded path length")
                .to_le_bytes(),
        );
        bytes.extend_from_slice(text.as_bytes());
        // Zero is reserved for "unknown"; a real opening at the epoch is not
        // distinguishable and is displayed as unknown.
        bytes.extend_from_slice(&entry.opened.unwrap_or(0).to_le_bytes());
        bytes.push(u8::from(entry.pinned));
    }
    bytes
}

fn decode(bytes: &[u8]) -> Result<Vec<RecentEntry>, ReadError> {
    let invalid = |reason: &str| ReadError::Corrupt(reason.into());
    if bytes.get(..8) != Some(MAGIC) {
        return Err(invalid("assinatura inválida ou truncada"));
    }
    let mut cursor = 8;
    let mut number = || {
        let slice = bytes.get(cursor..cursor + 4)?;
        cursor += 4;
        Some(u32::from_le_bytes(slice.try_into().ok()?))
    };
    let version = number().ok_or_else(|| invalid("versão truncada"))?;
    if version != VERSION && version != LEGACY_VERSION {
        return Err(ReadError::Unsupported(version));
    }
    let count = number().ok_or_else(|| invalid("contagem truncada"))? as usize;
    if count > MAX_ENTRIES || bytes.len() > MAX_SNAPSHOT_BYTES {
        return Err(invalid("limite de tamanho excedido"));
    }
    let mut entries: Vec<RecentEntry> = Vec::with_capacity(count);
    for _ in 0..count {
        let length = bytes
            .get(cursor..cursor + 4)
            .ok_or_else(|| invalid("tamanho truncado"))?;
        cursor += 4;
        let length = u32::from_le_bytes(length.try_into().expect("four-byte slice")) as usize;
        if length == 0 || length > MAX_PATH_BYTES {
            return Err(invalid("tamanho de caminho inválido"));
        }
        let text = bytes
            .get(cursor..cursor + length)
            .ok_or_else(|| invalid("caminho truncado"))?;
        cursor += length;
        let text = std::str::from_utf8(text).map_err(|_| invalid("UTF-8 inválido"))?;
        let path = PathBuf::from(text);
        validate_path(&path).map_err(invalid)?;
        if entries.iter().any(|entry| entry.path == path) {
            return Err(invalid("caminho duplicado"));
        }
        let (opened, pinned) = if version == LEGACY_VERSION {
            (None, false)
        } else {
            let opened = bytes
                .get(cursor..cursor + 8)
                .ok_or_else(|| invalid("data truncada"))?;
            cursor += 8;
            let opened = u64::from_le_bytes(opened.try_into().expect("eight-byte slice"));
            let flags = *bytes
                .get(cursor)
                .ok_or_else(|| invalid("marcação truncada"))?;
            cursor += 1;
            if flags > 1 {
                return Err(invalid("marcação desconhecida"));
            }
            ((opened != 0).then_some(opened), flags == 1)
        };
        entries.push(RecentEntry {
            path,
            opened,
            pinned,
        });
    }
    if cursor != bytes.len() {
        return Err(invalid("bytes excedentes"));
    }
    if entries.iter().filter(|entry| entry.pinned).count() > MAX_PINNED {
        return Err(invalid("fixados acima do limite"));
    }
    Ok(entries)
}

pub(super) fn create_project(parent: &Path, name: &str) -> Result<PathBuf, String> {
    if name.trim().is_empty() || name.contains(['/', '\\', '\0']) {
        return Err("Escolha um nome não vazio, sem separadores de caminho.".into());
    }
    let mut components = Path::new(name).components();
    if !matches!(components.next(), Some(Component::Normal(_))) || components.next().is_some() {
        return Err("O nome deve ser um único componente; '.' e '..' não são permitidos.".into());
    }
    let parent =
        fs::canonicalize(parent).map_err(|error| format!("A pasta pai deve existir: {error}"))?;
    if !parent.is_dir() {
        return Err("A pasta pai deve ser um diretório existente.".into());
    }
    let destination = parent.join(name);
    fs::create_dir(&destination).map_err(|error| {
        format!(
            "Não foi possível criar {}: {error}. Nenhum destino existente foi substituído.",
            destination.display()
        )
    })?;
    Ok(destination)
}

#[cfg(test)]
mod tests {
    use super::*;
    use std::process::Command;
    use std::sync::{Arc, Barrier};

    struct Fixture(PathBuf);

    fn paths(entries: Vec<RecentEntry>) -> Vec<PathBuf> {
        entries.into_iter().map(|entry| entry.path).collect()
    }

    fn plain(paths: &[PathBuf]) -> Vec<RecentEntry> {
        paths
            .iter()
            .map(|path| RecentEntry::new(path.clone(), None, false))
            .collect()
    }

    fn encode_v1(paths: &[&str]) -> Vec<u8> {
        let mut bytes = MAGIC.to_vec();
        bytes.extend_from_slice(&LEGACY_VERSION.to_le_bytes());
        bytes.extend_from_slice(&u32::try_from(paths.len()).unwrap().to_le_bytes());
        for path in paths {
            bytes.extend_from_slice(&u32::try_from(path.len()).unwrap().to_le_bytes());
            bytes.extend_from_slice(path.as_bytes());
        }
        bytes
    }

    impl Fixture {
        fn new() -> Self {
            let path = std::env::temp_dir().join(format!(
                "ox-project-store-tests-{}-{}",
                std::process::id(),
                NEXT_FILE.fetch_add(1, Ordering::Relaxed)
            ));
            fs::create_dir(&path).unwrap();
            Self(fs::canonicalize(path).unwrap())
        }

        fn store(&self) -> RecentStore {
            RecentStore::new(self.0.join("state/recent-projects.v1"))
        }

        fn project(&self, name: &str) -> PathBuf {
            create_project(&self.0, name).unwrap()
        }

        fn child(&self, kind: &str) {
            let status = Command::new(std::env::current_exe().unwrap())
                .args(["--ignored", "subprocess_store_child", "--nocapture"])
                .env("OX_RECENTS_TEST_ROOT", &self.0)
                .env("OX_RECENTS_TEST_KIND", kind)
                .status()
                .unwrap();
            assert!(status.success());
        }
    }

    impl Drop for Fixture {
        fn drop(&mut self) {
            fs::remove_dir_all(&self.0).unwrap();
        }
    }

    #[test]
    fn state_location_requires_absolute_root_and_preserves_precedence() {
        assert_eq!(
            state_path(Some("/state".into()), Some("/home/u".into())).unwrap(),
            PathBuf::from("/state/ox/recent-projects.v1")
        );
        assert_eq!(
            state_path(None, Some("/home/u".into())).unwrap(),
            PathBuf::from("/home/u/.local/state/ox/recent-projects.v1")
        );
        assert_eq!(
            state_path(Some("".into()), Some("/home/u".into())).unwrap(),
            state_path(None, Some("/home/u".into())).unwrap()
        );
        assert!(state_path(Some("relative".into()), Some("/home/u".into())).is_err());
        assert!(state_path(None, None).is_err());
        assert!(state_path(None, Some("relative".into())).is_err());
        // Reading configuration performs no filesystem IO or process-wide env mutation.
        let _ = history_path();
    }

    #[test]
    fn restart_mru_dedup_and_missing_removal_preserve_project_content() {
        let fixture = Fixture::new();
        let first = fixture.project("first");
        let second = fixture.project("second");
        fs::write(first.join("sentinel"), b"keep").unwrap();
        let store = fixture.store();
        assert_eq!(store.load().map(paths).unwrap(), Vec::<PathBuf>::new());
        store.record(&first).map(paths).unwrap();
        store.record(&second).map(paths).unwrap();
        assert_eq!(
            store.record(&first).map(paths).unwrap(),
            vec![first.clone(), second.clone()]
        );
        assert_eq!(
            fixture.store().load().map(paths).unwrap(),
            vec![first.clone(), second.clone()]
        );
        fs::remove_dir(&second).unwrap();
        assert_eq!(
            fixture.store().remove(&second).map(paths).unwrap(),
            vec![first.clone()]
        );
        assert_eq!(fs::read(first.join("sentinel")).unwrap(), b"keep");
        assert_eq!(
            fixture.store().remove(&second).map(paths).unwrap(),
            vec![first]
        );
        assert_eq!(
            fixture.store().reset().map(paths).unwrap(),
            Vec::<PathBuf>::new()
        );
    }

    #[test]
    fn metadata_cap_evicts_only_oldest_reference() {
        let fixture = Fixture::new();
        let mut projects = Vec::new();
        for index in 0..23 {
            let path = fixture.project(&format!("project-{index}"));
            fixture.store().record(&path).map(paths).unwrap();
            projects.push(path);
        }
        let expected: Vec<_> = projects.iter().rev().take(20).cloned().collect();
        assert_eq!(fixture.store().load().map(paths).unwrap(), expected);
        assert!(projects.iter().all(|path| path.is_dir()));
    }

    #[cfg(unix)]
    #[test]
    fn canonical_alias_dedup_and_non_utf8_rejection() {
        use std::os::unix::ffi::OsStringExt;
        use std::os::unix::fs::symlink;
        let fixture = Fixture::new();
        let real = fixture.project("real");
        let alias = fixture.0.join("alias");
        symlink(&real, &alias).unwrap();
        fixture.store().record(&real).map(paths).unwrap();
        assert_eq!(
            fixture.store().record(&alias).map(paths).unwrap(),
            vec![real]
        );
        let invalid = fixture.0.join(OsString::from_vec(vec![255]));
        fs::create_dir(&invalid).unwrap();
        let before = fs::read(fixture.store().path).unwrap();
        assert!(fixture.store().record(&invalid).is_err());
        assert_eq!(fs::read(fixture.store().path).unwrap(), before);
    }

    #[test]
    fn invalid_record_has_no_history_mutation() {
        let fixture = Fixture::new();
        let file = fixture.0.join("file");
        fs::write(&file, "keep").unwrap();
        assert!(fixture.store().record(&file).is_err());
        assert!(fixture.store().record(&fixture.0.join("missing")).is_err());
        assert!(!fixture.store().path.exists());
        assert_eq!(fs::read(file).unwrap(), b"keep");
    }

    #[test]
    fn corrupt_history_requires_explicit_reset_with_exact_retained_backups() {
        let fixture = Fixture::new();
        let store = fixture.store();
        store.load().map(paths).unwrap();
        let project = fixture.project("project");
        let corrupt = b"damaged\0history";
        fs::write(&store.path, corrupt).unwrap();
        assert!(store.load().unwrap_err().contains("Redefinir"));
        assert!(store.record(&project).is_err());
        assert!(store.remove(&project).is_err());
        assert_eq!(fs::read(&store.path).unwrap(), corrupt);
        store.reset().map(paths).unwrap();
        assert_eq!(store.load().map(paths).unwrap(), Vec::<PathBuf>::new());
        let backups = || {
            fs::read_dir(store.parent().unwrap())
                .unwrap()
                .map(|entry| entry.unwrap().path())
                .filter(|path| path.to_string_lossy().contains("corrupt-backup"))
                .collect::<Vec<_>>()
        };
        let original_backup = backups().pop().unwrap();
        assert_eq!(fs::read(&original_backup).unwrap(), corrupt);
        fs::write(&store.path, b"second corruption").unwrap();
        store.reset().map(paths).unwrap();
        assert_eq!(backups().len(), 2);
        assert_eq!(fs::read(original_backup).unwrap(), corrupt);
        store.reset().map(paths).unwrap();
        assert_eq!(backups().len(), 2);
    }

    #[test]
    fn unknown_version_is_never_overwritten_even_by_reset() {
        let fixture = Fixture::new();
        let store = fixture.store();
        store.load().map(paths).unwrap();
        let project = fixture.project("project");
        for version in [0u32, 3, u32::MAX] {
            let mut bytes = MAGIC.to_vec();
            bytes.extend_from_slice(&version.to_le_bytes());
            // An incomplete future format must still be recognized as unsupported.
            fs::write(&store.path, &bytes).unwrap();
            assert!(store.load().unwrap_err().contains("não suportada"));
            assert!(store.reset().is_err());
            assert!(store.record(&project).is_err());
            assert!(store.remove(&project).is_err());
            assert_eq!(fs::read(&store.path).unwrap(), bytes);
        }
        assert_eq!(fs::read_dir(store.parent().unwrap()).unwrap().count(), 2);
    }

    #[test]
    fn every_truncation_and_malformed_bound_is_rejected() {
        let snapshot = encode(&plain(&[PathBuf::from("/one"), PathBuf::from("/two")]));
        for length in 0..snapshot.len() {
            assert!(
                decode(&snapshot[..length]).is_err(),
                "prefix length {length}"
            );
        }
        assert_eq!(decode(&snapshot).ok().unwrap().len(), 2);
        let mut trailing = snapshot.clone();
        trailing.push(0);
        assert!(decode(&trailing).is_err());
        for count in [21u32, u32::MAX] {
            let mut bytes = encode(&[]);
            bytes[12..16].copy_from_slice(&count.to_le_bytes());
            assert!(decode(&bytes).is_err());
        }
        for length in [0u32, u32::try_from(MAX_PATH_BYTES).unwrap() + 1, u32::MAX] {
            let mut bytes = snapshot.clone();
            bytes[16..20].copy_from_slice(&length.to_le_bytes());
            assert!(decode(&bytes).is_err());
        }
        assert!(decode(&encode(&plain(&["/same".into(), "/same".into()]))).is_err());
        assert!(decode(&encode(&plain(&["relative".into()]))).is_err());
        assert!(decode(&encode(&plain(&["/path/../escape".into()]))).is_err());
        assert!(decode(&encode(&plain(&["/path/./child".into()]))).is_err());
        assert!(decode(&encode(&plain(&["/path//child".into()]))).is_err());
        assert!(decode(&encode(&plain(&["/null\0value".into()]))).is_err());
        let longest = PathBuf::from(format!("/{}", "a".repeat(MAX_PATH_BYTES - 1)));
        assert!(decode(&encode(&plain(&[longest]))).is_ok());
        let excessive = PathBuf::from(format!("/{}", "a".repeat(MAX_PATH_BYTES)));
        assert!(decode(&encode(&plain(&[excessive]))).is_err());
        let mut invalid_utf8 = encode(&plain(&["/a".into()]));
        // The last path byte precedes the eight-byte date and the flag byte.
        let at = invalid_utf8.len() - 10;
        invalid_utf8[at] = 255;
        assert!(decode(&invalid_utf8).is_err());
    }

    #[test]
    fn legacy_format_is_read_without_loss_and_rewritten_as_format_two() {
        let fixture = Fixture::new();
        let store = fixture.store();
        store.load().unwrap();
        let old = fixture.project("old");
        let missing = fixture.0.join("gone");
        let legacy = encode_v1(&[old.to_str().unwrap(), missing.to_str().unwrap()]);
        fs::write(&store.path, &legacy).unwrap();
        assert_eq!(
            store.load().unwrap(),
            vec![
                RecentEntry::new(old.clone(), None, false),
                RecentEntry::new(missing.clone(), None, false)
            ]
        );
        assert_eq!(
            fs::read(&store.path).unwrap(),
            legacy,
            "reading never rewrites"
        );
        let new = fixture.project("new");
        let entries = store.record_at(&new, 1_765_000_000).unwrap();
        assert_eq!(
            entries,
            vec![
                RecentEntry::new(new, Some(1_765_000_000), false),
                RecentEntry::new(old, None, false),
                RecentEntry::new(missing, None, false)
            ]
        );
        let bytes = fs::read(&store.path).unwrap();
        assert_eq!(bytes[8..12], VERSION.to_le_bytes());
        assert_eq!(store.load().unwrap(), entries);
    }

    #[test]
    fn opening_time_and_pin_persist_and_reopening_keeps_the_pin() {
        let fixture = Fixture::new();
        let store = fixture.store();
        let first = fixture.project("first");
        let second = fixture.project("second");
        store.record_at(&first, 100).unwrap();
        store.record_at(&second, 200).unwrap();
        let pinned = store.pin(&first, true).unwrap();
        assert_eq!(
            pinned,
            vec![
                RecentEntry::new(second.clone(), Some(200), false),
                RecentEntry::new(first.clone(), Some(100), true)
            ]
        );
        assert_eq!(fixture.store().load().unwrap(), pinned);
        let reopened = store.record_at(&first, 300).unwrap();
        assert_eq!(
            reopened[0],
            RecentEntry::new(first.clone(), Some(300), true)
        );
        assert_eq!(
            store.pin(&first, false).unwrap()[0],
            RecentEntry::new(first, Some(300), false)
        );
        let before = fs::read(&store.path).unwrap();
        assert!(store.pin(&fixture.0.join("absent"), true).is_err());
        assert!(store.pin(Path::new("relative"), true).is_err());
        assert_eq!(fs::read(&store.path).unwrap(), before);
        let now = now_seconds();
        let recorded = store.record(&second).unwrap();
        assert!(recorded[0].opened.is_some_and(|opened| opened >= now));
    }

    #[test]
    fn pin_cap_is_enforced_and_eviction_never_drops_a_pin() {
        let fixture = Fixture::new();
        let store = fixture.store();
        let mut projects = Vec::new();
        for index in 0..=MAX_PINNED {
            let path = fixture.project(&format!("pinned-{index}"));
            store.record_at(&path, 10 + index as u64).unwrap();
            projects.push(path);
        }
        for path in &projects[..MAX_PINNED] {
            store.pin(path, true).unwrap();
        }
        let before = fs::read(&store.path).unwrap();
        assert!(
            store
                .pin(&projects[MAX_PINNED], true)
                .unwrap_err()
                .contains("Limite")
        );
        assert_eq!(fs::read(&store.path).unwrap(), before);
        for index in 0..30u64 {
            let path = fixture.project(&format!("later-{index}"));
            store.record_at(&path, 1_000 + index).unwrap();
        }
        let entries = store.load().unwrap();
        assert_eq!(entries.len(), MAX_ENTRIES);
        for path in &projects[..MAX_PINNED] {
            assert!(
                entries
                    .iter()
                    .any(|entry| &entry.path == path && entry.pinned)
            );
        }
        // The unpinned oldest reference is evicted first; the newest stays first.
        assert!(
            !entries
                .iter()
                .any(|entry| entry.path == projects[MAX_PINNED])
        );
        assert_eq!(entries[0].opened, Some(1_029));
    }

    #[test]
    fn format_two_rejects_unknown_flags_and_excess_pins() {
        let mut flags = encode(&[RecentEntry::new("/one", Some(5), true)]);
        assert_eq!(decode(&flags).ok().unwrap()[0].opened, Some(5));
        *flags.last_mut().unwrap() = 2;
        assert!(decode(&flags).is_err());
        let excessive: Vec<_> = (0..=MAX_PINNED)
            .map(|index| RecentEntry::new(format!("/p{index}"), Some(1), true))
            .collect();
        assert!(decode(&encode(&excessive)).is_err());
        let zero = encode(&[RecentEntry::new("/z", Some(0), false)]);
        assert_eq!(decode(&zero).ok().unwrap()[0].opened, None);
    }

    #[test]
    fn oversized_corruption_is_bounded_and_reset_preserves_original_without_copy() {
        let fixture = Fixture::new();
        let store = fixture.store();
        store.load().map(paths).unwrap();
        let mut oversized = encode(&[]);
        oversized.resize(MAX_SNAPSHOT_BYTES + 4096, 42);
        fs::write(&store.path, &oversized).unwrap();
        assert!(store.load().is_err());
        assert!(store.reset().unwrap_err().contains("manualmente"));
        assert_eq!(fs::read(&store.path).unwrap(), oversized);
        assert_eq!(fs::read_dir(store.parent().unwrap()).unwrap().count(), 2);
    }

    #[test]
    fn two_instances_read_fresh_and_contention_never_loses_successful_writes() {
        let fixture = Fixture::new();
        let first = fixture.project("first");
        let second = fixture.project("second");
        let a = fixture.store();
        let b = fixture.store();
        a.load().map(paths).unwrap();
        b.load().map(paths).unwrap();
        a.record(&first).map(paths).unwrap();
        assert_eq!(
            b.record(&second).map(paths).unwrap(),
            vec![second.clone(), first.clone()]
        );
        let third = fixture.project("third");
        let fourth = fixture.project("fourth");
        let barrier = Arc::new(Barrier::new(2));
        // Array::map eagerly starts both workers before either is joined.
        let threads = [third, fourth].map(|path| {
            let barrier = barrier.clone();
            let store = fixture.store();
            std::thread::spawn(move || {
                barrier.wait();
                (path.clone(), store.record(&path))
            })
        });
        let successful: Vec<_> = threads
            .into_iter()
            .map(|thread| thread.join().unwrap())
            .filter_map(|(path, result)| result.ok().map(|_| path))
            .collect();
        assert_ne!(successful, Vec::<PathBuf>::new());
        let loaded = fixture.store().load().map(paths).unwrap();
        assert_eq!(loaded.len(), 2 + successful.len());
        assert!(loaded.contains(&first) && loaded.contains(&second));
        assert!(successful.iter().all(|path| loaded.contains(path)));
    }

    #[test]
    fn stable_os_lock_blocks_all_operations_and_releases_on_close() {
        let fixture = Fixture::new();
        let project = fixture.project("project");
        let store = fixture.store();
        let lock = store.lock().unwrap();
        assert!(store.load().is_err());
        assert!(store.record(&project).is_err());
        assert!(store.remove(&project).is_err());
        assert!(store.reset().is_err());
        fixture.child("busy");
        drop(lock);
        fixture.child("record");
        assert_eq!(store.load().map(paths).unwrap(), vec![project]);
    }

    #[test]
    fn process_exit_before_and_after_rename_preserves_committed_snapshot() {
        let fixture = Fixture::new();
        let first = fixture.project("first");
        let second = fixture.project("second");
        fixture.store().record(&first).map(paths).unwrap();
        fixture.child("exit-before-rename");
        assert_eq!(fixture.store().load().map(paths).unwrap(), vec![first]);
        fixture.child("exit-after-rename");
        assert_eq!(fixture.store().load().map(paths).unwrap(), vec![second]);
        // The abandoned stage is retained and never automatically promoted/deleted.
        assert!(
            fs::read_dir(fixture.store().parent().unwrap())
                .unwrap()
                .any(|entry| entry.unwrap().path().to_string_lossy().contains(".stage-"))
        );
    }

    #[test]
    #[ignore = "subprocess helper, launched by parent tests with isolated paths"]
    fn subprocess_store_child() {
        let root = PathBuf::from(std::env::var_os("OX_RECENTS_TEST_ROOT").unwrap());
        let kind = std::env::var("OX_RECENTS_TEST_KIND").unwrap();
        let store = RecentStore::new(root.join("state/recent-projects.v1"));
        match kind.as_str() {
            "busy" => assert!(store.load().unwrap_err().contains("ocupados")),
            "record" => {
                store.record(&root.join("project")).unwrap();
            }
            "exit-before-rename" | "exit-after-rename" => {
                let _lock = store.lock().unwrap();
                let (stage, mut file) = store.exclusive_file("stage").unwrap();
                file.write_all(&encode(&plain(&[root.join("second")])))
                    .unwrap();
                file.sync_all().unwrap();
                if kind == "exit-after-rename" {
                    fs::rename(stage, &store.path).unwrap();
                }
                // Abrupt exit skips Rust destructors and closes the OS lock.
                // This exercises publication windows, not power-loss durability.
                std::process::exit(0);
            }
            _ => panic!("unknown child mode"),
        }
    }

    #[cfg(unix)]
    #[test]
    fn symlink_and_special_snapshot_lock_and_state_directory_are_rejected() {
        use std::os::unix::fs::symlink;
        use std::os::unix::net::UnixListener;
        let fixture = Fixture::new();
        let store = fixture.store();
        store.load().map(paths).unwrap();
        let sentinel = fixture.0.join("sentinel");
        fs::write(&sentinel, b"keep").unwrap();
        symlink(&sentinel, &store.path).unwrap();
        assert!(store.load().is_err());
        assert!(store.reset().is_err());
        assert_eq!(fs::read(&sentinel).unwrap(), b"keep");
        fs::remove_file(&store.path).unwrap();
        let socket = UnixListener::bind(&store.path).unwrap();
        assert!(store.load().is_err());
        assert!(store.reset().is_err());
        drop(socket);
        fs::remove_file(&store.path).unwrap();
        fs::remove_file(store.lock_path()).unwrap();
        symlink(&sentinel, store.lock_path()).unwrap();
        assert!(store.load().is_err());
        fs::remove_file(store.lock_path()).unwrap();
        let _socket = UnixListener::bind(store.lock_path()).unwrap();
        assert!(store.load().is_err());
        let alias = fixture.0.join("state-alias");
        symlink(store.parent().unwrap(), &alias).unwrap();
        assert!(RecentStore::new(alias.join("recents")).load().is_err());
    }

    #[test]
    fn create_produces_only_empty_directory_and_rejects_collisions_without_mutation() {
        let fixture = Fixture::new();
        let project = fixture.project("Olá project");
        assert_eq!(fs::read_dir(&project).unwrap().count(), 0);
        fs::write(project.join("sentinel"), b"keep").unwrap();
        assert!(create_project(&fixture.0, "Olá project").is_err());
        let file = fixture.0.join("file");
        fs::write(&file, b"keep file").unwrap();
        assert!(create_project(&fixture.0, "file").is_err());
        assert_eq!(fs::read(project.join("sentinel")).unwrap(), b"keep");
        assert_eq!(fs::read(file).unwrap(), b"keep file");
        assert!(create_project(&fixture.0.join("missing"), "child").is_err());
        assert!(!fixture.0.join("missing").exists());
    }

    #[test]
    fn invalid_project_names_reject_traversal_and_leave_parent_unchanged() {
        let fixture = Fixture::new();
        for name in [
            "",
            " ",
            ".",
            "..",
            "../outside",
            "/absolute",
            "a/b",
            "a\\b",
            "null\0name",
        ] {
            assert!(create_project(&fixture.0, name).is_err(), "name {name:?}");
        }
        assert_eq!(fs::read_dir(&fixture.0).unwrap().count(), 0);
    }

    #[cfg(unix)]
    #[test]
    fn create_collision_including_dangling_symlink_preserves_target() {
        use std::os::unix::fs::symlink;
        let fixture = Fixture::new();
        let target = fixture.project("target");
        fs::write(target.join("sentinel"), b"keep").unwrap();
        symlink(&target, fixture.0.join("alias")).unwrap();
        symlink(fixture.0.join("missing"), fixture.0.join("dangling")).unwrap();
        assert!(create_project(&fixture.0, "alias").is_err());
        assert!(create_project(&fixture.0, "dangling").is_err());
        assert_eq!(fs::read(target.join("sentinel")).unwrap(), b"keep");
        assert!(!fixture.0.join("missing").exists());
        assert!(
            fs::symlink_metadata(fixture.0.join("dangling"))
                .unwrap()
                .file_type()
                .is_symlink()
        );
    }

    #[test]
    fn simultaneous_project_creators_have_exactly_one_winner() {
        let fixture = Fixture::new();
        let barrier = Arc::new(Barrier::new(2));
        // Eagerly start both contenders before joining either one.
        let threads = [(); 2].map(|()| {
            let parent = fixture.0.clone();
            let barrier = barrier.clone();
            std::thread::spawn(move || {
                barrier.wait();
                create_project(&parent, "shared")
            })
        });
        let successes = threads
            .into_iter()
            .flat_map(|thread| thread.join().unwrap())
            .count();
        assert_eq!(successes, 1);
        assert_eq!(fs::read_dir(fixture.0.join("shared")).unwrap().count(), 0);
    }
}
