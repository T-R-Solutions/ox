//! Vetos lexicais de caminho e origem, decididos antes de qualquer acesso ao sistema de arquivos.

use std::collections::BTreeSet;

use crate::manifest::{Entry, Manifest, Origin, Rule, Used};
use crate::markers::Marker;
use crate::paths::RelPath;
use crate::report::Violation;

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Veto {
    /// Vedação da POL-11: nunca acessar, enumerar nem reproduzir.
    Prohibited(&'static str),
    /// Excluído do pacote pelo contrato do verificador.
    Excluded(&'static str),
    /// Permitido só como `material` com exceção declarada para o marcador.
    Restricted(Marker),
}

/// Classifica um caminho relativo; `whole_copy` indica cópia integral (origem `copia:`).
pub fn classify(path: &RelPath, whole_copy: bool) -> Option<Veto> {
    let folded = path.folded_components();
    // O prefixo do pacote (`material/`, `insumos/…/atual/`) não esconde a origem real.
    (0..folded.len()).find_map(|from| classify_from(&folded[from..], whole_copy))
}

#[allow(
    clippy::case_sensitive_file_extension_comparisons,
    reason = "os componentes já foram dobrados para minúsculas"
)]
fn classify_from(parts: &[String], whole_copy: bool) -> Option<Veto> {
    let first = parts.first().map(String::as_str);
    let second = parts.get(1).map(String::as_str);
    if first == Some("tools") && second == Some("auditor") {
        return Some(Veto::Prohibited("kit do auditor (POL-11)"));
    }
    match first {
        Some(".git") => return Some(Veto::Excluded("metadados e objetos Git")),
        Some(".local" | ".cache") => {
            return Some(Veto::Excluded("saída bruta ou resultado da execução"));
        }
        Some(".claude") => return Some(Veto::Excluded("configuração de agente não classificada")),
        _ => {}
    }
    if parts
        .iter()
        .any(|p| p.strip_suffix(".review.md").is_some() || p.starts_with("parecer"))
    {
        return Some(Veto::Excluded("parecer"));
    }
    if first == Some("sdd") && second == Some("tasks") {
        if parts.len() == 3 && whole_copy && parts[2].ends_with(".md") {
            return Some(Veto::Excluded("registro integral de task"));
        }
        if parts.len() > 4 && parts[3] == "verificacao" {
            return Some(if parts[parts.len() - 1].ends_with(".py") {
                Veto::Restricted(Marker::FonteFixada)
            } else {
                Veto::Excluded("histórico de verificação")
            });
        }
    }
    if first == Some(".codex")
        && (second == Some("agents") || (second == Some("config.toml") && parts.len() == 2))
    {
        return Some(Veto::Restricted(Marker::Perfil));
    }
    None
}

/// Verdadeiro se caminho ou origem da entrada estão sob vedação da POL-11.
pub fn prohibited(entry: &Entry) -> bool {
    [Some(&entry.path), entry.origin.source()]
        .into_iter()
        .flatten()
        .any(|path| matches!(classify(path, false), Some(Veto::Prohibited(_))))
}

/// Aplica os vetos a caminho e origem de cada entrada. Devolve as entradas cuja origem
/// pode ser resolvida no checkout; vetadas nunca são tocadas.
pub fn screen(manifest: &Manifest, used: &mut Used, out: &mut Vec<Violation>) -> BTreeSet<RelPath> {
    let mut allowed = BTreeSet::new();
    for entry in &manifest.entries {
        // Registro de task só sai como recorte conferido ou projeção estrutural.
        let whole_copy = entry.origin.is_whole()
            || matches!(entry.origin.rule(), Some(Rule::Json | Rule::Lines));
        let delivered_whole = entry.origin.rule() != Some(Rule::Record);
        let mut blocked = false;
        let targets = [
            ("caminho", Some(&entry.path), delivered_whole),
            ("origem", entry.origin.source(), whole_copy),
        ];
        for (label, target, copy) in targets {
            let Some(target) = target else { continue };
            match classify(target, copy) {
                None => {}
                Some(Veto::Prohibited(reason)) => {
                    blocked = true;
                    // Não reproduz o caminho vedado: cita só a linha do manifesto.
                    out.push(Violation::new(
                        "origem-vedada",
                        format!("manifesto:{}", entry.line),
                        format!("{label}: {reason}"),
                    ));
                }
                Some(Veto::Excluded(reason)) => {
                    blocked = true;
                    out.push(Violation::new(
                        "origem-excluida",
                        entry.path.as_str(),
                        format!("{label}: {reason}"),
                    ));
                }
                Some(Veto::Restricted(marker)) => {
                    if manifest.allows(&entry.path, entry.role, marker) {
                        used.entry((entry.path.clone(), marker)).or_insert(0);
                    } else {
                        blocked = true;
                        out.push(Violation::new(
                            "origem-restrita",
                            entry.path.as_str(),
                            format!("{label}: só como material com excecao {}", marker.as_str()),
                        ));
                    }
                }
            }
        }
        if !blocked && entry.origin != Origin::Generated {
            allowed.insert(entry.path.clone());
        }
    }
    allowed
}

#[cfg(test)]
mod tests {
    use super::*;

    fn veto(raw: &str, copy: bool) -> Option<Veto> {
        classify(&RelPath::parse(raw).unwrap_or_else(|e| panic!("{e}")), copy)
    }

    #[test]
    fn veda_kit_em_qualquer_caixa() {
        for raw in [
            "tools/auditor",
            "tools/auditor/x",
            "TOOLS/Auditor/bin/x",
            "Tools/AUDITOR",
            "material/tools/auditor/x",
        ] {
            assert!(
                matches!(veto(raw, false), Some(Veto::Prohibited(_))),
                "{raw}"
            );
        }
        assert_eq!(veto("tools/governance/x.py", true), None);
        assert_eq!(veto("tools/auditoria/x", true), None);
    }

    #[test]
    fn exclui_historico_parecer_e_registro_integral() {
        for (raw, copy) in [
            (".git/HEAD", false),
            (".local/tasks/X/log", false),
            (".cache/ox/x", false),
            (".claude/settings.json", false),
            ("sdd/tasks/X-20990101.review.md", false),
            ("sdd/tasks/X-20990101/verificacao/parecer-r1.md", false),
            ("sdd/tasks/X-20990101/verificacao/manifesto.sha256", false),
            ("docs/Parecer-final.md", false),
            ("sdd/tasks/X-20990101.md", true),
            ("material/sdd/tasks/X-20990101.md", true),
            ("insumos/ac07/atual/sdd/tasks/X-20990101.review.md", false),
            ("material/.local/x", false),
        ] {
            assert!(matches!(veto(raw, copy), Some(Veto::Excluded(_))), "{raw}");
        }
        assert_eq!(veto("sdd/tasks/X-20990101.md", false), None);
        assert_eq!(veto("sdd/tasks/X-20990101/gui/captura.png", true), None);
    }

    #[test]
    fn perfis_sao_restritos() {
        assert_eq!(
            veto(".codex/agents/ec_x.toml", true),
            Some(Veto::Restricted(Marker::Perfil))
        );
        assert_eq!(
            veto(".codex/config.toml", true),
            Some(Veto::Restricted(Marker::Perfil))
        );
        assert_eq!(veto(".codex/skills/rust/SKILL.md", true), None);
        assert_eq!(
            veto("material/sdd/tasks/X-20990101/verificacao/oraculo.py", true),
            Some(Veto::Restricted(Marker::FonteFixada))
        );
    }
}
