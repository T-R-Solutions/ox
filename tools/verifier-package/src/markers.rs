//! Marcadores complementares de informação excluída pelo contrato do verificador.
//!
//! A garantia principal é a lista positiva com hashes e origens. Os marcadores só
//! detectam formas conhecidas de vazamento (itens de trabalho, perfis operacionais, seções
//! de execução de registros e narrativa de revisão ou de execução), sem regex.

use crate::jsontree::{self, Value};
use crate::manifest::{Entry, Manifest, Used};
use crate::report::Violation;

#[derive(Clone, Copy, Debug, PartialEq, Eq, PartialOrd, Ord)]
pub enum Marker {
    /// Nome de perfil operacional de agente.
    Perfil,
    /// Identificador de item de trabalho (`T-` seguido de dígitos).
    ItemTn,
    /// Cabeçalho de seção de planejamento, execução, validação ou fechamento.
    SecaoExecucao,
    /// Narrativa de execução, revisão, parecer ou coordenação.
    Historico,
    /// Fonte mantida num diretório de verificação, necessária por hash fixado.
    FonteFixada,
}

impl Marker {
    pub const ALL: [Self; 5] = [
        Self::Perfil,
        Self::ItemTn,
        Self::SecaoExecucao,
        Self::Historico,
        Self::FonteFixada,
    ];

    pub fn parse(raw: &str) -> Option<Self> {
        Self::ALL.into_iter().find(|m| m.as_str() == raw)
    }

    pub const fn as_str(self) -> &'static str {
        match self {
            Self::Perfil => "perfil",
            Self::ItemTn => "item-tn",
            Self::SecaoExecucao => "secao-execucao",
            Self::Historico => "historico",
            Self::FonteFixada => "fonte-fixada",
        }
    }
}

#[derive(Debug, PartialEq, Eq)]
pub struct Hit {
    pub marker: Marker,
    pub line: usize,
    pub token: String,
}

const PROFILES: [&str; 4] = [
    "ec_orquestrador",
    "ec_planejador",
    "ec_implementador",
    "ec_verificador",
];

/// Seções de registro de task (formatos 1 e 2) que expõem coordenação ou execução.
const SECTIONS: [&str; 11] = [
    "plano",
    "itens de trabalho",
    "coerência",
    "execução",
    "validação",
    "fechamento",
    "especificação e plano",
    "implementação",
    "verificação",
    "verificação e entrega",
    "entrega",
];

/// Expressões, em minúsculas, de narrativa que o contrato exclui do pacote.
const HISTORY: [&str; 26] = [
    "re-pinned",
    "repinned",
    "independent review",
    "independent re-review",
    "independent security review",
    "independent occurrence review",
    "fresh context",
    "corrective round",
    "were not executed",
    "subagent",
    "parecer do verificador",
    "parecer independente",
    "parecer da rodada",
    "parecer-r",
    "parecer r",
    "parecer-verificador",
    "rodada final",
    "rodada corretiva",
    "validador aprovou",
    "validação codex aprovou",
    "aprovados na rodada",
    "ox-run-",
    "ox-security-bandit-",
    "claude-opus",
    "codex static review",
    "executor's own",
];

pub fn scan(text: &str) -> Vec<Hit> {
    let mut hits = Vec::new();
    for (index, line) in text.lines().enumerate() {
        let number = index + 1;
        scan_items(line, number, &mut hits);
        scan_profiles(line, number, &mut hits);
        scan_history(line, number, &mut hits);
        if let Some(token) = section_heading(line) {
            hits.push(Hit {
                marker: Marker::SecaoExecucao,
                line: number,
                token,
            });
        }
    }
    hits
}

const fn is_word(byte: u8) -> bool {
    byte.is_ascii_alphanumeric() || byte == b'_'
}

fn scan_items(line: &str, number: usize, hits: &mut Vec<Hit>) {
    let bytes = line.as_bytes();
    let mut i = 0;
    while i + 2 < bytes.len() {
        let starts = bytes[i] == b'T'
            && bytes[i + 1] == b'-'
            && bytes[i + 2].is_ascii_digit()
            && (i == 0 || !(is_word(bytes[i - 1]) || bytes[i - 1] == b'-'));
        if !starts {
            i += 1;
            continue;
        }
        let mut end = i + 2;
        while end < bytes.len() && bytes[end].is_ascii_digit() {
            end += 1;
        }
        if end == bytes.len() || !is_word(bytes[end]) {
            hits.push(Hit {
                marker: Marker::ItemTn,
                line: number,
                token: line[i..end].to_owned(),
            });
        }
        i = end;
    }
}

fn scan_profiles(line: &str, number: usize, hits: &mut Vec<Hit>) {
    let bytes = line.as_bytes();
    for profile in PROFILES {
        for (start, _) in line.match_indices(profile) {
            if start > 0 && is_word(bytes[start - 1]) {
                continue;
            }
            let mut end = start + profile.len();
            while end < bytes.len() && is_word(bytes[end]) {
                end += 1;
            }
            hits.push(Hit {
                marker: Marker::Perfil,
                line: number,
                token: line[start..end].to_owned(),
            });
        }
    }
}

fn scan_history(line: &str, number: usize, hits: &mut Vec<Hit>) {
    let folded = line.to_lowercase();
    let found = HISTORY
        .iter()
        .filter(|token| folded.contains(**token))
        .map(|token| (*token).to_owned());
    hits.extend(found.chain(decided_state(line)).map(|token| Hit {
        marker: Marker::Historico,
        line: number,
        token,
    }));
}

/// Resultado de verificação narrado: `AC-<n> APPROVED` ou `AC-<n> REJECTED`.
fn decided_state(line: &str) -> Option<String> {
    ["APPROVED", "REJECTED", "INCONCLUSIVE"]
        .into_iter()
        .find_map(|state| {
            line.match_indices(state).find_map(|(at, _)| {
                let before = line[..at].strip_suffix(' ')?;
                let start = before.rfind("AC-")?;
                let digits = &before[start + 3..];
                let listed = digits
                    .chars()
                    .all(|c| c.is_ascii_digit() || matches!(c, '-' | '–' | '…' | '/' | ','));
                (!digits.is_empty() && listed).then(|| format!("{} {state}", &before[start..]))
            })
        })
}

fn section_heading(line: &str) -> Option<String> {
    let trimmed = line.trim_start();
    let level = trimmed.bytes().take_while(|b| *b == b'#').count();
    if !(1..=6).contains(&level) || trimmed.as_bytes().get(level) != Some(&b' ') {
        return None;
    }
    let title = trimmed[level..].trim();
    let digits = title.bytes().take_while(u8::is_ascii_digit).count();
    let unnumbered = if digits > 0 && title.as_bytes().get(digits) == Some(&b'.') {
        title[digits + 1..].trim_start()
    } else {
        title
    };
    let folded = unnumbered.to_lowercase();
    SECTIONS
        .contains(&folded.as_str())
        .then(|| trimmed.trim_end().to_owned())
}

/// Texto a varrer: num JSON, chaves e valores decodificados, para que escapes não escondam nada.
fn decoded(text: &str) -> std::borrow::Cow<'_, str> {
    if !jsontree::looks_structured(text) {
        return text.into();
    }
    let Ok(leaves) = jsontree::leaves(text) else {
        return text.into();
    };
    let mut out = String::with_capacity(text.len());
    let mut previous: &[String] = &[];
    for leaf in &leaves {
        // Cada chave entra uma vez por ocorrência no documento, não uma vez por folha.
        let shared = previous.iter().zip(&leaf.path).take_while(|(a, b)| a == b);
        for key in &leaf.path[shared.count()..] {
            out.push_str(key);
            out.push('\n');
        }
        if let Value::Text(value) = &leaf.value {
            out.push_str(value);
            out.push('\n');
        }
        previous = &leaf.path;
    }
    out.into()
}

/// Varre uma entrada observada; devolve se o conteúdo é texto UTF-8.
pub fn check(
    entry: &Entry,
    content: &[u8],
    manifest: &Manifest,
    used: &mut Used,
    out: &mut Vec<Violation>,
) -> bool {
    let Ok(text) = std::str::from_utf8(content) else {
        if entry.role.is_control() {
            out.push(Violation::new(
                "texto-invalido",
                entry.path.as_str(),
                format!("papel {} exige UTF-8", entry.role.as_str()),
            ));
        }
        return false;
    };
    for hit in scan(&decoded(text)) {
        if manifest.allows(&entry.path, entry.role, hit.marker) {
            *used.entry((entry.path.clone(), hit.marker)).or_insert(0) += 1;
        } else {
            out.push(Violation::new(
                "marcador-excluido",
                entry.path.as_str(),
                format!(
                    "{} na linha {}: {}",
                    hit.marker.as_str(),
                    hit.line,
                    hit.token
                ),
            ));
        }
    }
    true
}

#[cfg(test)]
mod tests {
    use super::*;

    fn tokens(text: &str) -> Vec<(Marker, String)> {
        scan(text)
            .into_iter()
            .map(|h| (h.marker, h.token))
            .collect()
    }

    #[test]
    fn detecta_itens_com_fronteira() {
        assert_eq!(
            tokens("item T-1, `T-02` e (T-117)."),
            [
                (Marker::ItemTn, "T-1".to_owned()),
                (Marker::ItemTn, "T-02".to_owned()),
                (Marker::ItemTn, "T-117".to_owned()),
            ]
        );
        assert_eq!(tokens("T-01…T-09").len(), 2);
    }

    #[test]
    fn ignora_formas_que_nao_sao_itens() {
        for text in [
            "itens `T-n`",
            "AT-1",
            "T-1a",
            "x-T-1",
            "T-",
            "T-x",
            "t-1",
            "T_1",
        ] {
            assert_eq!(tokens(text), [], "{text}");
        }
    }

    #[test]
    fn detecta_perfis_operacionais() {
        assert_eq!(
            tokens("perfil `ec_orquestrador_normal` e ec_verificador"),
            [
                (Marker::Perfil, "ec_orquestrador_normal".to_owned()),
                (Marker::Perfil, "ec_verificador".to_owned()),
            ]
        );
        assert_eq!(tokens("spec_verificador"), []);
    }

    #[test]
    fn detecta_secoes_de_execucao_dos_dois_formatos() {
        for heading in [
            "## 7. Execução",
            "### 4. Plano",
            "## 9. Fechamento",
            "## 3. Implementação",
            "  ## Validação  ",
        ] {
            assert_eq!(tokens(heading).len(), 1, "{heading}");
        }
        for heading in [
            "### 5 - Entrega",
            "## 1. Prompt",
            "##7. Execução",
            "Execução",
            "####### 7. Execução",
            "## 4 - Critérios de Aceitação",
        ] {
            assert_eq!(tokens(heading), [], "{heading}");
        }
    }

    #[test]
    fn detecta_narrativa_de_execucao_e_resultado() {
        for text in [
            "validate.py re-pinned after diffs",
            "Independent review approved it",
            "ver Parecer-R4",
            "AC-03 REJECTED pelas ocorrências",
            "AC-01–08 APPROVED",
            "execução ox-run-Im1oED2X",
        ] {
            assert_eq!(scan(text).len(), 1, "{text}");
            assert_eq!(scan(text)[0].marker, Marker::Historico, "{text}");
        }
        for text in [
            "`APPROVED` exige observação atual suficiente",
            "Aceite exige parecer",
            "REQ-01 APPROVED",
            "| AC-01 | APPROVED |",
        ] {
            assert_eq!(scan(text), [], "{text}");
        }
    }

    #[test]
    fn escape_json_nao_esconde_narrativa() {
        let text = r#"{"reason": "re-\u0070inned", "a\u0054-1": 1}"#;
        assert_eq!(scan(text), []);
        assert_eq!(scan(&decoded(text)).len(), 1);
        let item = r#"{"T\u002d7": 1}"#;
        assert_eq!(scan(&decoded(item))[0].token, "T-7");
    }

    #[test]
    fn numera_linhas_a_partir_de_um() {
        let hits = scan("a\nb\n## 8. Validação\n");
        assert_eq!(hits.len(), 1);
        assert_eq!(hits[0].line, 3);
    }
}
