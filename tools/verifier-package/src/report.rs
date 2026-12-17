//! Resultado estruturado: violações, entradas observadas e JSON determinístico.

use std::fmt::Write as _;

use crate::json;
use crate::manifest::{FORMAT, Manifest};
use crate::sha256;

/// Estado final da validação.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Status {
    /// Pacote conforme: único estado que permite envio.
    Valid,
    /// Pacote recusado por uma ou mais violações.
    Invalid,
    /// Validação impossível (uso ou E/S); também impede envio.
    Error,
}

impl Status {
    #[must_use]
    pub const fn as_str(self) -> &'static str {
        match self {
            Self::Valid => "valid",
            Self::Invalid => "invalid",
            Self::Error => "error",
        }
    }

    #[must_use]
    pub const fn exit_code(self) -> u8 {
        match self {
            Self::Valid => 0,
            Self::Invalid => 1,
            Self::Error => 2,
        }
    }
}

/// Violação de regra do pacote, com código estável.
#[derive(Clone, Debug, PartialEq, Eq, PartialOrd, Ord)]
pub struct Violation {
    pub code: &'static str,
    pub subject: String,
    pub detail: String,
}

impl Violation {
    pub fn new(code: &'static str, subject: impl Into<String>, detail: impl Into<String>) -> Self {
        Self {
            code,
            subject: subject.into(),
            detail: detail.into(),
        }
    }
}

/// Entrada declarada, com o que foi observado no pacote.
pub struct EntryView {
    pub path: String,
    pub role: &'static str,
    pub origin: String,
    /// SHA-256 do original quando o arquivo entregue é uma representação.
    pub original: Option<String>,
    pub sha256: String,
    pub bytes: Option<u64>,
    pub textual: Option<bool>,
}

#[derive(Default)]
pub struct Report {
    pub task: Option<String>,
    pub round: Option<u32>,
    pub manifest_digest: Option<String>,
    pub package_digest: Option<String>,
    pub entries: Vec<EntryView>,
    pub violations: Vec<Violation>,
    pub error: Option<(&'static str, String)>,
}

impl Report {
    /// Relatório de erro de uso ou E/S: nada foi aceito.
    pub fn failure(code: &'static str, detail: impl Into<String>) -> Self {
        Self {
            error: Some((code, detail.into())),
            ..Self::default()
        }
    }

    pub const fn status(&self) -> Status {
        if self.error.is_some() {
            Status::Error
        } else if self.violations.is_empty() {
            Status::Valid
        } else {
            Status::Invalid
        }
    }

    /// Ordena, remove duplicatas e calcula o digest do pacote somente se válido.
    pub fn finish(mut self, manifest: Option<&Manifest>) -> Self {
        self.violations.sort();
        self.violations.dedup();
        self.entries.sort_by(|a, b| a.path.cmp(&b.path));
        self.package_digest = match (self.status(), manifest) {
            (Status::Valid, Some(m)) => Some(package_digest(m)),
            _ => None,
        };
        self
    }

    pub fn render(&self) -> String {
        let mut out = String::new();
        out.push_str("{\n");
        out.push_str("  \"ferramenta\": \"ox-verifier-package\",\n");
        let _ = writeln!(
            out,
            "  \"versao\": {},",
            json::string(env!("CARGO_PKG_VERSION"))
        );
        let _ = writeln!(out, "  \"formato\": {},", json::string(FORMAT));
        let _ = writeln!(
            out,
            "  \"status\": {},",
            json::string(self.status().as_str())
        );
        let _ = writeln!(out, "  \"task\": {},", json::optional(self.task.as_deref()));
        let round = self
            .round
            .map_or_else(|| "null".to_owned(), |r| r.to_string());
        let _ = writeln!(out, "  \"rodada\": {round},");
        let _ = writeln!(
            out,
            "  \"digest_manifesto\": {},",
            json::optional(self.manifest_digest.as_deref())
        );
        let _ = writeln!(
            out,
            "  \"digest_pacote\": {},",
            json::optional(self.package_digest.as_deref())
        );
        out.push_str("  \"entradas\": [");
        for (index, entry) in self.entries.iter().enumerate() {
            out.push_str(if index == 0 { "\n" } else { ",\n" });
            let bytes = entry
                .bytes
                .map_or_else(|| "null".to_owned(), |b| b.to_string());
            let textual = entry
                .textual
                .map_or_else(|| "null".to_owned(), |t| t.to_string());
            let _ = write!(
                out,
                "    {{\"caminho\": {}, \"papel\": {}, \"origem\": {}, \"sha256_original\": {}, \"sha256\": {}, \"bytes\": {bytes}, \"textual\": {textual}}}",
                json::string(&entry.path),
                json::string(entry.role),
                json::string(&entry.origin),
                json::optional(entry.original.as_deref()),
                json::string(&entry.sha256),
            );
        }
        out.push_str(if self.entries.is_empty() {
            "],\n"
        } else {
            "\n  ],\n"
        });
        out.push_str("  \"violacoes\": [");
        for (index, v) in self.violations.iter().enumerate() {
            out.push_str(if index == 0 { "\n" } else { ",\n" });
            let _ = write!(
                out,
                "    {{\"codigo\": {}, \"sujeito\": {}, \"detalhe\": {}}}",
                json::string(v.code),
                json::string(&v.subject),
                json::string(&v.detail),
            );
        }
        out.push_str(if self.violations.is_empty() {
            "],\n"
        } else {
            "\n  ],\n"
        });
        match &self.error {
            Some((code, detail)) => {
                let _ = writeln!(
                    out,
                    "  \"erro\": {{\"codigo\": {}, \"detalhe\": {}}}",
                    json::string(code),
                    json::string(detail)
                );
            }
            None => out.push_str("  \"erro\": null\n"),
        }
        out.push_str("}\n");
        out
    }
}

/// Digest canônico do pacote validado: task, rodada e entradas ordenadas por caminho.
fn package_digest(manifest: &Manifest) -> String {
    let mut canonical = String::new();
    let _ = writeln!(canonical, "formato\t{FORMAT}");
    let _ = writeln!(
        canonical,
        "task\t{}",
        manifest.task.as_deref().unwrap_or("")
    );
    let _ = writeln!(canonical, "rodada\t{}", manifest.round.unwrap_or(0));
    let mut entries: Vec<_> = manifest.entries.iter().collect();
    entries.sort_by(|a, b| a.path.cmp(&b.path));
    for e in entries {
        let _ = writeln!(
            canonical,
            "entrada\t{}\t{}\t{}\t{}\t{}",
            e.path.as_str(),
            e.role.as_str(),
            e.origin.render(),
            e.original,
            e.sha256
        );
    }
    sha256::hex(&sha256::digest(canonical.as_bytes()))
}
