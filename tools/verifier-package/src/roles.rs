//! Completude do Pacote mínimo autorizado.

use crate::manifest::{Entry, Origin, Role};
use crate::report::Violation;

/// Papéis que o contrato vigente exige em todo pacote.
pub const REQUIRED: [Role; 7] = [
    Role::Contrato,
    Role::Pedido,
    Role::Criterios,
    Role::Regras,
    Role::Material,
    Role::Limites,
    Role::Skill,
];

/// Skill que o contrato inclui em todo pacote do verificador.
pub const REQUIRED_SKILL: &str = ".codex/skills/software-testing/SKILL.md";

pub fn check(entries: &[Entry], out: &mut Vec<Violation>) {
    for role in REQUIRED {
        if !entries.iter().any(|e| e.role == role) {
            out.push(Violation::new(
                "papel-obrigatorio-ausente",
                "pacote",
                role.as_str(),
            ));
        }
    }
    for entry in entries.iter().filter(|e| e.role == Role::Skill) {
        if !matches!(&entry.origin, Origin::Copy(path) if is_skill_file(path.as_str())) {
            out.push(Violation::new(
                "origem-de-skill-invalida",
                entry.path.as_str(),
                "skill exige copia: de .codex/skills/<nome>/",
            ));
        }
    }
    let has_testing = entries.iter().any(|e| {
        e.role == Role::Skill
            && matches!(&e.origin, Origin::Copy(path) if path.as_str() == REQUIRED_SKILL)
    });
    if !has_testing {
        out.push(Violation::new(
            "skill-obrigatoria-ausente",
            "pacote",
            REQUIRED_SKILL,
        ));
    }
}

fn is_skill_file(path: &str) -> bool {
    let parts: Vec<&str> = path.split('/').collect();
    parts.len() >= 4 && parts[0] == ".codex" && parts[1] == "skills"
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::paths::RelPath;

    fn entry(path: &str, role: Role, origin: Origin) -> Entry {
        Entry {
            line: 1,
            path: RelPath::parse(path).unwrap_or_else(|e| panic!("{e}")),
            role,
            origin,
            original: String::new(),
            sha256: String::new(),
        }
    }

    fn copy(path: &str) -> Origin {
        Origin::Copy(RelPath::parse(path).unwrap_or_else(|e| panic!("{e}")))
    }

    fn complete() -> Vec<Entry> {
        let mut entries: Vec<Entry> = REQUIRED
            .into_iter()
            .filter(|r| *r != Role::Skill)
            .map(|r| entry(r.as_str(), r, Origin::Generated))
            .collect();
        entries.push(entry("skills/st.md", Role::Skill, copy(REQUIRED_SKILL)));
        entries
    }

    fn codes(entries: &[Entry]) -> Vec<&'static str> {
        let mut out = Vec::new();
        check(entries, &mut out);
        out.into_iter().map(|v| v.code).collect()
    }

    #[test]
    fn aceita_papeis_completos() {
        assert_eq!(codes(&complete()), Vec::<&str>::new());
    }

    #[test]
    fn exige_cada_papel_obrigatorio() {
        for missing in REQUIRED.into_iter().filter(|r| *r != Role::Skill) {
            let entries: Vec<Entry> = complete()
                .into_iter()
                .filter(|e| e.role != missing)
                .collect();
            assert_eq!(
                codes(&entries),
                ["papel-obrigatorio-ausente"],
                "{missing:?}"
            );
        }
    }

    #[test]
    fn exige_software_testing_copiada_do_catalogo() {
        let mut entries: Vec<Entry> = complete()
            .into_iter()
            .filter(|e| e.role != Role::Skill)
            .collect();
        entries.push(entry(
            "skills/rust.md",
            Role::Skill,
            copy(".codex/skills/rust/SKILL.md"),
        ));
        assert_eq!(codes(&entries), ["skill-obrigatoria-ausente"]);
        let mut generated = complete();
        generated.push(entry("skills/falsa.md", Role::Skill, Origin::Generated));
        assert_eq!(codes(&generated), ["origem-de-skill-invalida"]);
    }
}
