//! Manifesto `ox-verifier-package/2`: lista positiva de arquivos, campos e conteúdos do
//! pacote, uma linha por registro e campos separados por um único TAB (aqui `→`).
//!
//! ```text
//! formato → ox-verifier-package/2
//! task → <ID>
//! rodada → <n>
//! entrada → <caminho no pacote> → <papel> → <origem> → <sha256>
//! representacao → <caminho no pacote> → <papel> → <projeção> → <sha256 do original> → <sha256 entregue>
//! campo → <caminho no pacote> → <dado | texto | omitido> → <ponteiro>
//! omissao → <caminho no pacote> → <início>-<fim> → <motivo>
//! excecao → <caminho no pacote> → <marcador> → <ocorrências> → <motivo>
//! ```
//!
//! Origem: `gerado`, `indice`, `copia:<caminho>`, `recorte:<caminho>`, `anterior:<caminho>`.
//! Projeção: `json:`, `linhas:`, `registro:`, `anterior-json:` e `anterior-linhas:`.
//! A receita tem a mesma gramática com `-` no lugar de cada sha256.

use std::collections::{BTreeMap, BTreeSet};

use crate::fields::{Class, Field, Pointer};
use crate::markers::Marker;
use crate::paths::RelPath;
use crate::report::Violation;
use crate::sha256;

pub const FORMAT: &str = "ox-verifier-package/2";

/// Papéis do Pacote mínimo autorizado do contrato vigente.
#[derive(Clone, Copy, Debug, PartialEq, Eq, PartialOrd, Ord)]
pub enum Role {
    Contrato,
    Pedido,
    Criterios,
    Regras,
    Material,
    Oraculo,
    Configuracao,
    Skill,
    Limites,
}

impl Role {
    pub const ALL: [Self; 9] = [
        Self::Contrato,
        Self::Pedido,
        Self::Criterios,
        Self::Regras,
        Self::Material,
        Self::Oraculo,
        Self::Configuracao,
        Self::Skill,
        Self::Limites,
    ];

    pub fn parse(raw: &str) -> Option<Self> {
        Self::ALL.into_iter().find(|role| role.as_str() == raw)
    }

    pub const fn as_str(self) -> &'static str {
        match self {
            Self::Contrato => "contrato",
            Self::Pedido => "pedido",
            Self::Criterios => "criterios",
            Self::Regras => "regras",
            Self::Material => "material",
            Self::Oraculo => "oraculo",
            Self::Configuracao => "configuracao",
            Self::Skill => "skill",
            Self::Limites => "limites",
        }
    }

    /// Documentos de controle redigidos pelo controlador: exigem UTF-8 e nunca recebem exceção.
    pub const fn is_control(self) -> bool {
        matches!(
            self,
            Self::Contrato
                | Self::Pedido
                | Self::Criterios
                | Self::Regras
                | Self::Limites
                | Self::Skill
        )
    }
}

/// Origem declarada de uma entrada.
#[derive(Clone, Debug, PartialEq, Eq)]
pub enum Origin {
    /// Texto produzido pelo controlador (por exemplo, destino opaco e limites).
    Generated,
    /// Cópia byte a byte de um arquivo do checkout.
    Copy(RelPath),
    /// Documento com trechos literais de um arquivo do checkout, conferidos linha a linha.
    Excerpt(RelPath),
    /// Cópia byte a byte de um arquivo do pacote anterior, que é imutável.
    Previous(RelPath),
    /// Índice das representações, derivado do próprio manifesto.
    Index,
    /// Representação derivada de um original, que não é entregue.
    Projected {
        rule: Rule,
        previous: bool,
        path: RelPath,
    },
}

/// Como uma representação é derivada do original.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Rule {
    /// Omite os valores declarados `omitido` num JSON.
    Json,
    /// Omite as linhas declaradas em `omissao`.
    Lines,
    /// Mantém só a estrutura de um registro de task.
    Record,
}

impl Rule {
    pub const fn as_str(self) -> &'static str {
        match self {
            Self::Json => "json",
            Self::Lines => "linhas",
            Self::Record => "registro",
        }
    }
}

impl Origin {
    pub const fn source(&self) -> Option<&RelPath> {
        match self {
            Self::Generated | Self::Index => None,
            Self::Copy(path)
            | Self::Excerpt(path)
            | Self::Previous(path)
            | Self::Projected { path, .. } => Some(path),
        }
    }

    /// Verdadeiro se o arquivo entregue tem todos os bytes da origem.
    pub const fn is_whole(&self) -> bool {
        matches!(self, Self::Copy(_) | Self::Previous(_))
    }

    /// Verdadeiro se o original vem do pacote anterior, e não do checkout.
    pub const fn is_previous(&self) -> bool {
        matches!(
            self,
            Self::Previous(_) | Self::Projected { previous: true, .. }
        )
    }

    pub const fn rule(&self) -> Option<Rule> {
        match self {
            Self::Projected { rule, .. } => Some(*rule),
            _ => None,
        }
    }

    pub fn render(&self) -> String {
        match self {
            Self::Generated => "gerado".to_owned(),
            Self::Copy(path) => format!("copia:{}", path.as_str()),
            Self::Excerpt(path) => format!("recorte:{}", path.as_str()),
            Self::Previous(path) => format!("anterior:{}", path.as_str()),
            Self::Index => "indice".to_owned(),
            Self::Projected {
                rule,
                previous,
                path,
            } => {
                let source = if *previous { "anterior-" } else { "" };
                format!("{source}{}:{}", rule.as_str(), path.as_str())
            }
        }
    }
}

#[derive(Clone, Debug)]
pub struct Entry {
    pub line: usize,
    pub path: RelPath,
    pub role: Role,
    pub origin: Origin,
    /// SHA-256 do original; igual ao entregue quando não há projeção.
    pub original: String,
    /// SHA-256 do arquivo entregue.
    pub sha256: String,
}

/// Linhas de um original que não são entregues.
#[derive(Clone, Debug)]
pub struct Omission {
    pub line: usize,
    pub path: RelPath,
    pub first: usize,
    pub last: usize,
}

#[derive(Clone, Debug)]
pub struct Exception {
    pub line: usize,
    pub path: RelPath,
    pub marker: Marker,
    pub count: usize,
}

/// Ocorrências autorizadas por (arquivo, marcador). Zero: só o caminho exigiu a exceção.
pub type Used = BTreeMap<(RelPath, Marker), usize>;

#[derive(Debug, Default)]
pub struct Manifest {
    pub task: Option<String>,
    pub round: Option<u32>,
    pub entries: Vec<Entry>,
    pub exceptions: Vec<Exception>,
    pub fields: Vec<(RelPath, Field)>,
    pub omissions: Vec<Omission>,
}

impl Manifest {
    /// Exceção vale só para `material` e só para o marcador declarado.
    pub fn allows(&self, path: &RelPath, role: Role, marker: Marker) -> bool {
        role == Role::Material
            && self
                .exceptions
                .iter()
                .any(|e| &e.path == path && e.marker == marker)
    }

    pub fn fields_of(&self, path: &RelPath) -> Vec<&Field> {
        self.fields
            .iter()
            .filter(|(p, _)| p == path)
            .map(|(_, field)| field)
            .collect()
    }

    pub fn omissions_of(&self, path: &RelPath) -> Vec<&Omission> {
        self.omissions.iter().filter(|o| &o.path == path).collect()
    }
}

#[derive(Default)]
struct Parser {
    manifest: Manifest,
    recipe: bool,
    significant: usize,
    format_ok: bool,
    task_lines: usize,
    round_lines: usize,
    exact: BTreeSet<String>,
    folded: BTreeMap<String, String>,
}

/// Lê o manifesto inteiro, acumulando todas as violações.
pub fn parse(text: &str, out: &mut Vec<Violation>) -> Manifest {
    read(text, false, out)
}

/// Lê uma receita: o manifesto ainda sem hashes.
pub fn parse_recipe(text: &str, out: &mut Vec<Violation>) -> Manifest {
    read(text, true, out)
}

fn read(text: &str, recipe: bool, out: &mut Vec<Violation>) -> Manifest {
    let mut parser = Parser {
        recipe,
        ..Parser::default()
    };
    for (index, raw) in text.split('\n').enumerate() {
        parser.line(index + 1, raw, out);
    }
    parser.finish(out)
}

impl Parser {
    fn line(&mut self, number: usize, raw: &str, out: &mut Vec<Violation>) {
        if raw.is_empty() || raw.starts_with('#') {
            return;
        }
        let subject = format!("manifesto:{number}");
        self.significant += 1;
        let first = self.significant == 1;
        if raw.chars().any(|c| c.is_control() && c != '\t') {
            out.push(Violation::new(
                "manifesto-linha-invalida",
                subject,
                "caractere de controle",
            ));
            return;
        }
        let fields: Vec<&str> = raw.split('\t').collect();
        match fields[0] {
            "formato" => self.format(first, &fields, subject, out),
            "task" => self.task(&fields, subject, out),
            "rodada" => self.round(&fields, subject, out),
            "entrada" | "representacao" => self.entry(number, &fields, subject, out),
            "campo" => self.field(number, &fields, subject, out),
            "omissao" => self.omission(number, &fields, subject, out),
            "excecao" => self.exception(number, &fields, subject, out),
            _ => out.push(Violation::new(
                "manifesto-linha-desconhecida",
                subject,
                "palavra-chave desconhecida",
            )),
        }
    }

    fn format(&mut self, first: bool, fields: &[&str], subject: String, out: &mut Vec<Violation>) {
        if !first {
            out.push(Violation::new(
                "manifesto-formato-fora-de-ordem",
                subject,
                "formato deve ser a primeira linha significativa",
            ));
        } else if fields.len() != 2 || fields[1] != FORMAT {
            out.push(Violation::new(
                "manifesto-formato-desconhecido",
                subject,
                format!("esperado {FORMAT}"),
            ));
        } else {
            self.format_ok = true;
        }
    }

    fn task(&mut self, fields: &[&str], subject: String, out: &mut Vec<Violation>) {
        self.task_lines += 1;
        if self.task_lines > 1 {
            out.push(Violation::new("manifesto-campo-duplicado", subject, "task"));
        } else if fields.len() == 2 && valid_task_id(fields[1]) {
            self.manifest.task = Some(fields[1].to_owned());
        } else {
            out.push(Violation::new(
                "manifesto-task-invalida",
                subject,
                "ID <TEMA>-<AAAAMMDD>[-n] em maiúsculas",
            ));
        }
    }

    fn round(&mut self, fields: &[&str], subject: String, out: &mut Vec<Violation>) {
        self.round_lines += 1;
        if self.round_lines > 1 {
            out.push(Violation::new(
                "manifesto-campo-duplicado",
                subject,
                "rodada",
            ));
            return;
        }
        match (fields.len(), fields.get(1).and_then(|v| parse_round(v))) {
            (2, Some(round)) => self.manifest.round = Some(round),
            _ => out.push(Violation::new(
                "manifesto-rodada-invalida",
                subject,
                "inteiro de 1 a 9999 sem zero à esquerda",
            )),
        }
    }

    fn entry(&mut self, number: usize, fields: &[&str], subject: String, out: &mut Vec<Violation>) {
        let projected = fields[0] == "representacao";
        if fields.len() != if projected { 6 } else { 5 } {
            out.push(Violation::new(
                "manifesto-campos",
                subject,
                "entrada exige 4 campos e representacao exige 5",
            ));
            return;
        }
        let before = out.len();
        let path = RelPath::parse(fields[1])
            .map_err(|e| {
                out.push(Violation::new(
                    "caminho-invalido",
                    subject.clone(),
                    e.to_string(),
                ));
            })
            .ok();
        let role = Role::parse(fields[2]);
        if role.is_none() {
            out.push(Violation::new(
                "papel-desconhecido",
                subject.clone(),
                "papel fora do contrato",
            ));
        }
        let origin = parse_origin(fields[3])
            .map_err(|detail| {
                out.push(Violation::new("origem-malformada", subject.clone(), detail));
            })
            .ok();
        let digest = |raw: &str| {
            if self.recipe {
                raw == "-"
            } else {
                sha256::is_hex_digest(raw)
            }
        };
        if !fields[4..].iter().all(|raw| digest(raw)) {
            out.push(Violation::new(
                "sha256-malformado",
                subject.clone(),
                "64 dígitos hexadecimais minúsculos; na receita, -",
            ));
        }
        if origin
            .as_ref()
            .is_some_and(|o| o.rule().is_some() != projected)
        {
            out.push(Violation::new(
                "representacao-nao-distinguida",
                subject.clone(),
                "projeção só em linha representacao; cópia e gerado só em linha entrada",
            ));
        }
        let (Some(path), Some(role), Some(origin)) = (path, role, origin) else {
            return;
        };
        if out.len() != before {
            return;
        }
        if !self.exact.insert(path.as_str().to_owned()) {
            out.push(Violation::new("entrada-duplicada", path.as_str(), subject));
            return;
        }
        if let Some(previous) = self.folded.insert(path.folded(), path.as_str().to_owned()) {
            out.push(Violation::new(
                "colisao-de-caixa",
                path.as_str(),
                format!("difere só por caixa de {previous}"),
            ));
            return;
        }
        self.manifest.entries.push(Entry {
            line: number,
            path,
            role,
            origin,
            original: fields[4].to_owned(),
            sha256: fields[fields.len() - 1].to_owned(),
        });
    }

    fn field(&mut self, number: usize, fields: &[&str], subject: String, out: &mut Vec<Violation>) {
        let parsed = (fields.len() == 4)
            .then(|| {
                Some((
                    RelPath::parse(fields[1]).ok()?,
                    Field {
                        line: number,
                        class: Class::parse(fields[2])?,
                        pointer: Pointer::parse(fields[3])?,
                    },
                ))
            })
            .flatten();
        match parsed {
            Some(field) => self.manifest.fields.push(field),
            None => out.push(Violation::new(
                "campo-malformado",
                subject,
                "campo <caminho> <dado|texto|omitido> </ponteiro>",
            )),
        }
    }

    fn omission(
        &mut self,
        number: usize,
        fields: &[&str],
        subject: String,
        out: &mut Vec<Violation>,
    ) {
        let parsed = (fields.len() == 4 && !fields[3].trim().is_empty())
            .then(|| {
                let (first, last) = parse_range(fields[2])?;
                Some(Omission {
                    line: number,
                    path: RelPath::parse(fields[1]).ok()?,
                    first,
                    last,
                })
            })
            .flatten();
        match parsed {
            Some(omission) => self.manifest.omissions.push(omission),
            None => out.push(Violation::new(
                "omissao-malformada",
                subject,
                "omissao <caminho> <início>-<fim> <motivo>",
            )),
        }
    }

    fn exception(
        &mut self,
        number: usize,
        fields: &[&str],
        subject: String,
        out: &mut Vec<Violation>,
    ) {
        if fields.len() != 5 {
            out.push(Violation::new(
                "manifesto-campos",
                subject,
                "excecao exige 4 campos",
            ));
            return;
        }
        let Ok(count) = fields[3].parse::<usize>() else {
            out.push(Violation::new(
                "excecao-contagem-invalida",
                subject,
                "número de ocorrências obrigatório",
            ));
            return;
        };
        let path = RelPath::parse(fields[1]);
        let marker = Marker::parse(fields[2]);
        match (&path, marker) {
            (Err(e), _) => out.push(Violation::new("caminho-invalido", subject, e.to_string())),
            (_, None) => out.push(Violation::new(
                "marcador-desconhecido",
                subject,
                "marcador fora da lista",
            )),
            (Ok(_), Some(_)) if fields[4].trim().is_empty() => {
                out.push(Violation::new(
                    "excecao-sem-motivo",
                    subject,
                    "motivo obrigatório",
                ));
            }
            (Ok(path), Some(marker)) => self.manifest.exceptions.push(Exception {
                line: number,
                path: path.clone(),
                marker,
                count,
            }),
        }
    }

    fn finish(self, out: &mut Vec<Violation>) -> Manifest {
        if !self.format_ok {
            out.push(Violation::new(
                "manifesto-sem-formato",
                "manifesto",
                format!("esperado {FORMAT}"),
            ));
        }
        if self.task_lines == 0 {
            out.push(Violation::new(
                "manifesto-sem-task",
                "manifesto",
                "linha task ausente",
            ));
        }
        if self.round_lines == 0 {
            out.push(Violation::new(
                "manifesto-sem-rodada",
                "manifesto",
                "linha rodada ausente",
            ));
        }
        if self.manifest.entries.is_empty() {
            out.push(Violation::new(
                "pacote-vazio",
                "manifesto",
                "nenhuma entrada válida",
            ));
        }
        file_directory_conflicts(&self.folded, out);
        self.manifest
    }
}

/// Um caminho declarado não pode ser diretório de outro (comparação sem caixa).
fn file_directory_conflicts(folded: &BTreeMap<String, String>, out: &mut Vec<Violation>) {
    for (key, exact) in folded {
        let prefix = format!("{key}/");
        if let Some((_, other)) = folded
            .range(prefix.clone()..)
            .next()
            .filter(|(k, _)| k.starts_with(&prefix))
        {
            out.push(Violation::new(
                "conflito-arquivo-diretorio",
                exact.as_str(),
                format!("também é diretório de {other}"),
            ));
        }
    }
}

fn parse_origin(raw: &str) -> Result<Origin, String> {
    match raw {
        "gerado" => return Ok(Origin::Generated),
        "indice" => return Ok(Origin::Index),
        _ => {}
    }
    let (kind, path) = raw
        .split_once(':')
        .ok_or_else(|| "use gerado, indice ou <tipo>:<caminho>".to_owned())?;
    let path = RelPath::parse(path).map_err(|e| format!("origem: {e}"))?;
    let (rule, previous) = match kind {
        "copia" => return Ok(Origin::Copy(path)),
        "recorte" => return Ok(Origin::Excerpt(path)),
        "anterior" => return Ok(Origin::Previous(path)),
        "json" => (Rule::Json, false),
        "linhas" => (Rule::Lines, false),
        "registro" => (Rule::Record, false),
        "anterior-json" => (Rule::Json, true),
        "anterior-linhas" => (Rule::Lines, true),
        _ => return Err("tipo de origem desconhecido".to_owned()),
    };
    Ok(Origin::Projected {
        rule,
        previous,
        path,
    })
}

/// Intervalo `a-b` de linhas, a partir de 1 e em ordem.
pub fn parse_range(raw: &str) -> Option<(usize, usize)> {
    let (first, last) = raw.split_once(['-', '–'])?;
    let (first, last) = (first.parse().ok()?, last.parse().ok()?);
    (1..=last).contains(&first).then_some((first, last))
}

fn parse_round(raw: &str) -> Option<u32> {
    let valid = !raw.is_empty()
        && raw.len() <= 4
        && raw.bytes().all(|b| b.is_ascii_digit())
        && !raw.starts_with('0');
    if valid { raw.parse().ok() } else { None }
}

fn valid_task_id(raw: &str) -> bool {
    let segments: Vec<&str> = raw.split('-').collect();
    raw.len() <= 80
        && raw.starts_with(|c: char| c.is_ascii_uppercase())
        && raw
            .bytes()
            .all(|b| b.is_ascii_uppercase() || b.is_ascii_digit() || b == b'-')
        && segments.iter().all(|s| !s.is_empty())
        && segments
            .iter()
            .any(|s| s.len() == 8 && s.bytes().all(|b| b.is_ascii_digit()))
}

/// Exceções devem apontar para entrada `material` existente, ser únicas e efetivamente usadas.
pub fn check_exceptions(manifest: &Manifest, used: &Used, out: &mut Vec<Violation>) {
    let roles: BTreeMap<&RelPath, Role> =
        manifest.entries.iter().map(|e| (&e.path, e.role)).collect();
    let mut seen = BTreeSet::new();
    for exception in &manifest.exceptions {
        let subject = format!("manifesto:{}", exception.line);
        let key = (exception.path.clone(), exception.marker);
        if !seen.insert(key.clone()) {
            out.push(Violation::new(
                "excecao-duplicada",
                subject,
                exception.marker.as_str(),
            ));
            continue;
        }
        match roles.get(&exception.path) {
            None => out.push(Violation::new(
                "excecao-sem-entrada",
                subject,
                "caminho sem entrada",
            )),
            Some(role) if *role != Role::Material => out.push(Violation::new(
                "excecao-fora-de-material",
                subject,
                format!("papel {}", role.as_str()),
            )),
            Some(_) => match used.get(&key) {
                None => out.push(Violation::new(
                    "excecao-sem-uso",
                    subject,
                    exception.marker.as_str(),
                )),
                // Contagem presa: conteúdo novo do mesmo tipo volta a exigir revisão.
                Some(found) if *found != exception.count => out.push(Violation::new(
                    "excecao-contagem-divergente",
                    subject,
                    format!(
                        "{}: declaradas {}, observadas {found}",
                        exception.marker.as_str(),
                        exception.count
                    ),
                )),
                Some(_) => {}
            },
        }
    }
}

/// Campos e omissões só valem para entrada existente e compatível com a projeção declarada.
pub fn check_projections(manifest: &Manifest, out: &mut Vec<Violation>) {
    let entries: BTreeMap<&RelPath, &Entry> =
        manifest.entries.iter().map(|e| (&e.path, e)).collect();
    let mut refuse = |code, line: usize, detail: &str| {
        out.push(Violation::new(code, format!("manifesto:{line}"), detail));
    };
    let mut seen = BTreeSet::new();
    for (path, field) in &manifest.fields {
        let rule = entries.get(path).map(|e| e.origin.rule());
        if rule.is_none() {
            refuse("campo-sem-entrada", field.line, "caminho sem entrada");
        } else if field.class == Class::Omitido && rule != Some(Some(Rule::Json)) {
            refuse(
                "omissao-sem-representacao",
                field.line,
                "omitido exige projeção json",
            );
        }
        if !seen.insert((path, &field.pointer)) {
            refuse("campo-duplicado", field.line, "ponteiro repetido");
        }
    }
    for omission in &manifest.omissions {
        let rule = entries.get(&omission.path).map(|e| e.origin.rule());
        if rule != Some(Some(Rule::Lines)) {
            refuse(
                "omissao-sem-representacao",
                omission.line,
                "omissao exige projeção linhas",
            );
        }
    }
    let projected = manifest.entries.iter().any(|e| e.origin.rule().is_some());
    let indexes = manifest
        .entries
        .iter()
        .filter(|e| e.origin == Origin::Index)
        .count();
    if projected && indexes != 1 {
        out.push(Violation::new(
            "indice-de-representacoes",
            "pacote",
            "representações exigem exatamente um índice no pacote",
        ));
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    const SHA: &str = "0000000000000000000000000000000000000000000000000000000000000000";

    fn codes(text: &str) -> Vec<&'static str> {
        let mut out = Vec::new();
        parse(text, &mut out);
        let mut codes: Vec<_> = out.into_iter().map(|v| v.code).collect();
        codes.sort_unstable();
        codes
    }

    fn header() -> String {
        format!("formato\t{FORMAT}\ntask\tFIXTURE-20990101\nrodada\t1\n")
    }

    fn with(lines: &str) -> String {
        format!("{}{lines}", header())
    }

    #[test]
    fn aceita_manifesto_minimo_com_comentarios() {
        let text = format!(
            "# comentário\n\n{}entrada\tp/a.md\tpedido\tgerado\t{SHA}\n",
            header()
        );
        let mut out = Vec::new();
        let m = parse(&text, &mut out);
        assert_eq!(out, Vec::new());
        assert_eq!(m.task.as_deref(), Some("FIXTURE-20990101"));
        assert_eq!(m.round, Some(1));
        assert_eq!(m.entries.len(), 1);
    }

    #[test]
    fn recusa_formato_ausente_desconhecido_ou_fora_de_ordem() {
        assert!(
            codes(&format!(
                "task\tFIXTURE-20990101\nrodada\t1\nentrada\ta\tpedido\tgerado\t{SHA}\n"
            ))
            .contains(&"manifesto-sem-formato")
        );
        assert!(
            codes("formato\tox-verifier-package/1\n").contains(&"manifesto-formato-desconhecido")
        );
        assert!(
            codes(&format!("task\tFIXTURE-20990101\nformato\t{FORMAT}\n"))
                .contains(&"manifesto-formato-fora-de-ordem")
        );
        assert!(codes("").contains(&"manifesto-sem-formato"));
    }

    #[test]
    fn recusa_task_e_rodada_invalidas_ou_duplicadas() {
        for bad in [
            "fixture-20990101",
            "FIXTURE",
            "FIXTURE--20990101",
            "-FIXTURE-20990101",
            "FIX TURE-20990101",
        ] {
            let text = format!(
                "formato\t{FORMAT}\ntask\t{bad}\nrodada\t1\nentrada\ta\tpedido\tgerado\t{SHA}\n"
            );
            assert!(codes(&text).contains(&"manifesto-task-invalida"), "{bad}");
        }
        for bad in ["0", "01", "10000", "-1", "um", ""] {
            let text = format!(
                "formato\t{FORMAT}\ntask\tFIXTURE-20990101\nrodada\t{bad}\nentrada\ta\tpedido\tgerado\t{SHA}\n"
            );
            assert!(
                codes(&text).contains(&"manifesto-rodada-invalida"),
                "{bad:?}"
            );
        }
        assert!(codes(&with("task\tFIXTURE-20990102\n")).contains(&"manifesto-campo-duplicado"));
        assert!(codes(&with("rodada\t2\n")).contains(&"manifesto-campo-duplicado"));
        let missing = format!("formato\t{FORMAT}\nentrada\ta\tpedido\tgerado\t{SHA}\n");
        let found = codes(&missing);
        assert!(found.contains(&"manifesto-sem-task") && found.contains(&"manifesto-sem-rodada"));
    }

    #[test]
    fn recusa_linhas_e_campos_malformados() {
        assert!(codes(&with("desconhecida\tx\n")).contains(&"manifesto-linha-desconhecida"));
        assert!(codes(&with("entrada\ta\tpedido\tgerado\n")).contains(&"manifesto-campos"));
        assert!(
            codes(&with(&format!(
                "entrada\ta\tpedido\tgerado\t{SHA}\textra\n"
            )))
            .contains(&"manifesto-campos")
        );
        assert!(
            codes(&with(&format!("entrada\ta\tpedido\tgerado\t{SHA}\r\n")))
                .contains(&"manifesto-linha-invalida")
        );
        assert!(
            codes(&with(&format!("entrada\t/abs\tpedido\tgerado\t{SHA}\n")))
                .contains(&"caminho-invalido")
        );
        assert!(
            codes(&with(&format!("entrada\ta/../b\tpedido\tgerado\t{SHA}\n")))
                .contains(&"caminho-invalido")
        );
        assert!(
            codes(&with(&format!("entrada\ta\\b\tpedido\tgerado\t{SHA}\n")))
                .contains(&"caminho-invalido")
        );
        assert!(
            codes(&with(&format!("entrada\ta\tdesconhecido\tgerado\t{SHA}\n")))
                .contains(&"papel-desconhecido")
        );
        assert!(
            codes(&with(&format!("entrada\ta\tpedido\tbaixado:x\t{SHA}\n")))
                .contains(&"origem-malformada")
        );
        assert!(
            codes(&with(&format!("entrada\ta\tpedido\tcopia:../x\t{SHA}\n")))
                .contains(&"origem-malformada")
        );
        assert!(
            codes(&with(&format!(
                "entrada\ta\tpedido\tsemdoispontos\t{SHA}\n"
            )))
            .contains(&"origem-malformada")
        );
        assert!(codes(&with("entrada\ta\tpedido\tgerado\tABC\n")).contains(&"sha256-malformado"));
    }

    #[test]
    fn recusa_duplicata_colisao_de_caixa_e_conflito_de_diretorio() {
        let dup = format!("entrada\ta\tpedido\tgerado\t{SHA}\nentrada\ta\tpedido\tgerado\t{SHA}\n");
        assert!(codes(&with(&dup)).contains(&"entrada-duplicada"));
        let case = format!(
            "entrada\tdir/A.md\tpedido\tgerado\t{SHA}\nentrada\tdir/a.md\tpedido\tgerado\t{SHA}\n"
        );
        assert!(codes(&with(&case)).contains(&"colisao-de-caixa"));
        let conflict =
            format!("entrada\ta\tpedido\tgerado\t{SHA}\nentrada\tA/b\tpedido\tgerado\t{SHA}\n");
        assert!(codes(&with(&conflict)).contains(&"conflito-arquivo-diretorio"));
    }

    #[test]
    fn recusa_excecao_malformada() {
        let base = format!("entrada\tm\tmaterial\tgerado\t{SHA}\n");
        assert!(
            codes(&with(&format!("{base}excecao\tm\titem-tn\n"))).contains(&"manifesto-campos")
        );
        assert!(
            codes(&with(&format!("{base}excecao\tm\tnenhum\t1\tmotivo\n")))
                .contains(&"marcador-desconhecido")
        );
        assert!(
            codes(&with(&format!("{base}excecao\tm\titem-tn\t1\t  \n")))
                .contains(&"excecao-sem-motivo")
        );
        assert!(
            codes(&with(&format!("{base}excecao\t../m\titem-tn\t1\tmotivo\n")))
                .contains(&"caminho-invalido")
        );
    }

    #[test]
    fn excecoes_exigem_material_unicidade_e_uso() {
        let text = with(&format!(
            "entrada\tm\tmaterial\tgerado\t{SHA}\nentrada\tp\tpedido\tgerado\t{SHA}\n\
             excecao\tm\titem-tn\t2\tobjeto do pedido\nexcecao\tm\titem-tn\t2\tobjeto do pedido\n\
             excecao\tp\titem-tn\t1\tobjeto\nexcecao\tx\tperfil\t1\tobjeto\nexcecao\tm\tperfil\t1\tobjeto\n"
        ));
        let mut out = Vec::new();
        let m = parse(&text, &mut out);
        assert_eq!(out, Vec::new());
        let path = RelPath::parse("m").unwrap_or_else(|e| panic!("{e}"));
        assert!(m.allows(&path, Role::Material, Marker::ItemTn));
        assert!(!m.allows(&path, Role::Pedido, Marker::ItemTn));
        let used = Used::from([((path, Marker::ItemTn), 1)]);
        check_exceptions(&m, &used, &mut out);
        let mut found: Vec<_> = out.iter().map(|v| v.code).collect();
        found.sort_unstable();
        assert_eq!(
            found,
            [
                "excecao-contagem-divergente",
                "excecao-duplicada",
                "excecao-fora-de-material",
                "excecao-sem-entrada",
                "excecao-sem-uso"
            ]
        );
    }

    #[test]
    fn representacao_e_distinguida_de_copia() {
        let wrong = [
            format!("entrada\tm.json\tmaterial\tjson:m.json\t{SHA}\n"),
            format!("representacao\tm.json\tmaterial\tcopia:m.json\t{SHA}\t{SHA}\n"),
        ];
        for line in wrong {
            assert!(
                codes(&with(&line)).contains(&"representacao-nao-distinguida"),
                "{line}"
            );
        }
        let one_hash = format!("representacao\tm.json\tmaterial\tjson:m.json\t{SHA}\n");
        assert!(codes(&with(&one_hash)).contains(&"manifesto-campos"));
        let right = format!("representacao\tm.json\tmaterial\tjson:m.json\t{SHA}\t{SHA}\n");
        assert_eq!(codes(&with(&right)), Vec::<&str>::new());
    }

    #[test]
    fn campos_e_omissoes_exigem_projecao_compativel() {
        let text = with(&format!(
            "entrada\ta.json\tmaterial\tcopia:a.json\t{SHA}\n\
             representacao\tb.md\tmaterial\tlinhas:b.md\t{SHA}\t{SHA}\n\
             campo\ta.json\tomitido\t/x\ncampo\ta.json\tdado\t/y\ncampo\ta.json\tdado\t/y\n\
             campo\tz.json\tdado\t/y\nomissao\ta.json\t1-2\tmotivo\nomissao\tb.md\t1-2\tmotivo\n"
        ));
        let mut out = Vec::new();
        let m = parse(&text, &mut out);
        assert_eq!(out, Vec::new());
        check_projections(&m, &mut out);
        let found: Vec<_> = out.iter().map(|v| v.code).collect();
        assert_eq!(
            found,
            [
                "omissao-sem-representacao",
                "campo-duplicado",
                "campo-sem-entrada",
                "omissao-sem-representacao",
                "indice-de-representacoes"
            ]
        );
        for bad in [
            "campo\ta\tx\t/y\n",
            "campo\ta\tdado\ty\n",
            "campo\ta\tdado\n",
        ] {
            assert!(codes(&with(bad)).contains(&"campo-malformado"), "{bad}");
        }
        for bad in [
            "omissao\ta\t2-1\tm\n",
            "omissao\ta\t0-1\tm\n",
            "omissao\ta\t1-2\t \n",
        ] {
            assert!(codes(&with(bad)).contains(&"omissao-malformada"), "{bad}");
        }
    }
}
