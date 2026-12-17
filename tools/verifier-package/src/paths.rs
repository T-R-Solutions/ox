//! Caminhos relativos normalizados por componentes, sempre com `/`.

use std::fmt;

/// Caminho relativo sem componente vazio, `.` ou `..`.
#[derive(Clone, Debug, PartialEq, Eq, PartialOrd, Ord, Hash)]
pub struct RelPath(String);

/// Motivo de recusa de um caminho.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum PathError {
    Empty,
    Absolute,
    Backslash,
    Control,
    EmptyComponent,
    DotComponent,
}

impl fmt::Display for PathError {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        f.write_str(match self {
            Self::Empty => "caminho vazio",
            Self::Absolute => "caminho absoluto",
            Self::Backslash => "barra invertida",
            Self::Control => "caractere de controle",
            Self::EmptyComponent => "componente vazio",
            Self::DotComponent => "componente '.' ou '..'",
        })
    }
}

impl RelPath {
    pub fn parse(raw: &str) -> Result<Self, PathError> {
        if raw.is_empty() {
            return Err(PathError::Empty);
        }
        if raw.starts_with('/') {
            return Err(PathError::Absolute);
        }
        if raw.contains('\\') {
            return Err(PathError::Backslash);
        }
        if raw.chars().any(char::is_control) {
            return Err(PathError::Control);
        }
        for component in raw.split('/') {
            if component.is_empty() {
                return Err(PathError::EmptyComponent);
            }
            if component == "." || component == ".." {
                return Err(PathError::DotComponent);
            }
        }
        Ok(Self(raw.to_owned()))
    }

    pub fn as_str(&self) -> &str {
        &self.0
    }

    pub fn components(&self) -> std::str::Split<'_, char> {
        self.0.split('/')
    }

    /// Componentes em minúsculas, para decisões que ignoram caixa.
    pub fn folded_components(&self) -> Vec<String> {
        self.components().map(str::to_lowercase).collect()
    }

    pub fn folded(&self) -> String {
        self.0.to_lowercase()
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn aceita_relativos_normalizados() {
        for ok in [
            "a",
            "a/b.md",
            ".codex/skills/x/SKILL.md",
            "dir/arquivo com espaço",
        ] {
            assert_eq!(
                RelPath::parse(ok).map(|p| p.as_str().to_owned()),
                Ok(ok.to_owned())
            );
        }
    }

    #[test]
    fn recusa_formas_ambiguas() {
        let cases = [
            ("", PathError::Empty),
            ("/etc/passwd", PathError::Absolute),
            ("a\\b", PathError::Backslash),
            ("a\tb", PathError::Control),
            ("a\nb", PathError::Control),
            ("a//b", PathError::EmptyComponent),
            ("a/", PathError::EmptyComponent),
            ("./a", PathError::DotComponent),
            ("a/../b", PathError::DotComponent),
            ("..", PathError::DotComponent),
        ];
        for (raw, expected) in cases {
            assert_eq!(RelPath::parse(raw), Err(expected), "{raw:?}");
        }
    }

    #[test]
    fn dobra_caixa_por_componente() {
        let path = RelPath::parse("TOOLS/Auditor/x").unwrap_or_else(|e| panic!("{e}"));
        assert_eq!(path.folded_components(), ["tools", "auditor", "x"]);
        assert_eq!(path.folded(), "tools/auditor/x");
    }
}
