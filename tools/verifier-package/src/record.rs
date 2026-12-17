//! Projeção estrutural de um registro de task do formato 1.
//!
//! Mantém, por lista positiva, só o que o validador do SDD lê: cabeçalho, seções, critérios,
//! ligações REQ/AC/D, identidade de inputs e estado vigente por AC. Todo o resto vira marca
//! de omissão na mesma linha, de modo que a numeração de linhas não muda. Itens de trabalho
//! perdem identificador e conteúdo: sobra a ligação anônima entre decisão e critério.

use std::collections::{BTreeMap, BTreeSet};

/// Marca usada em células e linhas; tem palavra reconhecível, como o validador exige.
pub const MARK: &str = "[omitido]";

const SECTIONS: [(char, &str); 13] = [
    ('1', "Prompt"),
    ('2', "Esclarecimentos"),
    ('3', "Especificação"),
    ('3', "Especificação e análise"),
    ('4', "Plano"),
    ('4', "Decisões"),
    ('5', "Itens de trabalho"),
    ('5', "Plano"),
    ('6', "Coerência"),
    ('7', "Execução"),
    ('8', "Validação"),
    ('8', "Validação (obsoletas)"),
    ('9', "Fechamento"),
];

const DIVISIONS: [(char, &str); 5] = [
    ('1', "Objetivos"),
    ('2', "Requisitos"),
    ('3', "Restrições"),
    ('4', "Critérios de Aceitação"),
    ('5', "Entrega"),
];

/// Campos de fechamento que o validador procura pelo nome.
const CLOSURE: [&str; 6] = [
    "Documentação",
    "`sdd/project.md`",
    "Inputs da seção 8 alterados no fechamento",
    "Checks de governança",
    "Pendências",
    "Estado final",
];

const STATES: [&str; 5] = [
    "APPROVED",
    "REJECTED",
    "UNVERIFIED",
    "INCONCLUSIVE",
    "NOT APPLICABLE",
];

/// Posição de uma linha no registro.
#[derive(Clone, Copy, Default)]
struct Place {
    revision: usize,
    stage: Option<char>,
    division: Option<char>,
    obsolete: bool,
}

struct Table {
    header: Vec<String>,
    first: usize,
    end: usize,
}

struct Record<'a> {
    lines: Vec<&'a str>,
    live: Vec<bool>,
    places: Vec<Place>,
    tables: Vec<Table>,
}

pub fn project(text: &str) -> Result<String, String> {
    if text.contains(['\r', '\u{b}', '\u{c}', '\u{85}', '\u{2028}', '\u{2029}']) {
        return Err("quebra de linha não suportada".to_owned());
    }
    if text.lines().any(|l| l.starts_with("- Formato: ")) {
        return Err("projeção só suporta registro do formato 1".to_owned());
    }
    let record = Record::read(text)?;
    let mut out = record.lines_projected().join("\n");
    if text.ends_with('\n') {
        out.push('\n');
    }
    Ok(out)
}

impl<'a> Record<'a> {
    fn read(text: &'a str) -> Result<Self, String> {
        let lines: Vec<&str> = text.lines().collect();
        if !lines.first().is_some_and(|l| l.starts_with("# ")) {
            return Err("registro sem título".to_owned());
        }
        let live = live_lines(&lines);
        let places = places(&lines, &live);
        let tables = tables(&lines, &live);
        Ok(Self {
            lines,
            live,
            places,
            tables,
        })
    }

    fn lines_projected(&self) -> Vec<String> {
        let mut out: Vec<String> = (0..self.lines.len()).map(|i| self.line(i)).collect();
        let effective = self.effective();
        let sustained = self.sustained_inputs(&effective);
        for table in &self.tables {
            for (index, slot) in out.iter_mut().enumerate().take(table.end).skip(table.first) {
                *slot = self.table_line(table, index, &effective, &sustained);
            }
        }
        out
    }

    /// Linha fora de tabela.
    fn line(&self, index: usize) -> String {
        let line = self.lines[index];
        if line.trim().is_empty() {
            return String::new();
        }
        if !self.live[index] {
            return MARK.to_owned();
        }
        if index == 0 {
            let id = line.split(" — ").next().unwrap_or(line);
            return format!("{id} — {MARK}");
        }
        let place = self.places[index];
        if let Some(level) = heading_level(line) {
            return heading(line, level);
        }
        if place.stage.is_none() && place.revision == 0 {
            return metadata(line);
        }
        if kept_verbatim(line, place) {
            return line.to_owned();
        }
        if let Some(kept) = kept_prefix(line, place) {
            return kept;
        }
        if line.trim_start().starts_with('|') {
            return format!("| {MARK} |");
        }
        let bullet = line.starts_with("- ") || line.starts_with("* ");
        if bullet {
            format!("- {MARK}")
        } else {
            MARK.to_owned()
        }
    }

    /// Linha da observação vigente de cada AC: a da camada mais recente, como no validador.
    fn effective(&self) -> BTreeSet<usize> {
        let mut by_ac: BTreeMap<String, usize> = BTreeMap::new();
        let mut layer_of: BTreeMap<String, usize> = BTreeMap::new();
        for table in self.tables.iter().filter(|t| t.header[0] == "AC") {
            let place = self.places[table.first];
            if place.stage != Some('8') || place.obsolete {
                continue;
            }
            for index in table.first + 2..table.end {
                let cells = split_row(self.lines[index]);
                let ac = strip_code(&cells[0]);
                let repeated = layer_of.get(ac) == Some(&place.revision);
                if is_id(ac, "AC") && !repeated {
                    by_ac.insert(ac.to_owned(), index);
                    layer_of.insert(ac.to_owned(), place.revision);
                }
            }
        }
        by_ac.into_values().collect()
    }

    /// Inputs citados por observação vigente decidida: só eles mantêm o caminho.
    fn sustained_inputs(&self, effective: &BTreeSet<usize>) -> BTreeSet<String> {
        let mut out = BTreeSet::new();
        for table in self.tables.iter().filter(|t| t.header[0] == "AC") {
            for &index in effective.range(table.first..table.end) {
                let cells = split_row(self.lines[index]);
                let state = cell(&table.header, &cells, "Estado");
                let state = state.split('(').next().unwrap_or("").trim();
                if matches!(state, "APPROVED" | "REJECTED") {
                    out.extend(ids(cell(&table.header, &cells, "Inputs"), "I"));
                }
            }
        }
        out
    }

    fn table_line(
        &self,
        table: &Table,
        index: usize,
        effective: &BTreeSet<usize>,
        sustained: &BTreeSet<String>,
    ) -> String {
        let line = self.lines[index];
        let known = known_table(&table.header);
        if index == table.first + 1 {
            return if known {
                line.to_owned()
            } else {
                "|---|".to_owned()
            };
        }
        if !known {
            return format!("| {MARK} |");
        }
        if index == table.first {
            return line.to_owned();
        }
        let cells = split_row(line);
        let id = strip_code(cells.first().map_or("", String::as_str)).to_owned();
        let projected: Vec<String> = table
            .header
            .iter()
            .enumerate()
            .map(|(column, name)| {
                let raw = cells.get(column).map_or("", String::as_str);
                match (table.header[0].as_str(), name.as_str()) {
                    ("AC", "Estado") if !effective.contains(&index) => mark(raw),
                    ("Input", "Caminho ou saída" | "Path") if !sustained.contains(&id) => {
                        mark(raw)
                    }
                    (_, name) => column_value(name, raw),
                }
            })
            .collect();
        format!("| {} |", projected.join(" | "))
    }
}

/// Tabelas cujo cabeçalho o validador reconhece; as demais saem inteiras.
fn known_table(header: &[String]) -> bool {
    let has = |name: &str| header.iter().any(|h| h == name);
    match header[0].as_str() {
        "AC" => has("Estado") && has("Inputs"),
        "Input" => has("Papel") && has("SHA-256"),
        "Decisão" => has("REQ"),
        "Item" => has("D") && has("Teste"),
        "SKILL.md" => true,
        "Q" => header.len() > 1,
        _ => false,
    }
}

/// Valor mantido de uma coluna, por lista positiva; coluna sem regra é omitida.
fn column_value(name: &str, raw: &str) -> String {
    if is_empty_cell(raw) {
        return raw.to_owned();
    }
    let value = strip_code(raw);
    match name {
        "AC" => keep_if(raw, is_id(value, "AC")),
        "Input" => keep_if(raw, is_id(value, "I")),
        "Decisão" | "D" => keep_if(raw, is_id(value, "D")),
        "Q" => keep_if(raw, is_id(value, "Q")),
        "Item" => value.strip_prefix("T-").map_or_else(
            || mark(raw),
            |rest| {
                let number = !rest.is_empty() && rest.bytes().all(|b| b.is_ascii_alphanumeric());
                if number {
                    format!("linha-{rest}")
                } else {
                    mark(raw)
                }
            },
        ),
        "REQ" => joined(&ids(raw, "REQ"), raw),
        "Teste" => joined(&ids(raw, "AC"), raw),
        "Critério (SHA-256)" | "Critério (sha256 da linha)" | "SHA-256" => {
            keep_if(raw, crate::sha256::is_hex_digest(value))
        }
        "Papel" => keep_if(raw, raw.split_whitespace().count() <= 2),
        "Estado" => {
            let state = raw.split('(').next().unwrap_or("").trim();
            if STATES.contains(&state) {
                state.to_owned()
            } else {
                mark(raw)
            }
        }
        "Inputs" => inputs(raw),
        "Skill" => skill(raw),
        "SKILL.md" => keep_if(raw, !raw.contains(char::is_whitespace)),
        "Caminho ou saída" | "Path" => source(raw),
        _ => mark(raw),
    }
}

fn mark(raw: &str) -> String {
    if is_empty_cell(raw) {
        raw.to_owned()
    } else {
        MARK.to_owned()
    }
}

fn keep_if(raw: &str, keep: bool) -> String {
    if keep { raw.to_owned() } else { mark(raw) }
}

fn joined(found: &[String], raw: &str) -> String {
    if found.is_empty() {
        mark(raw)
    } else {
        found.join(", ")
    }
}

fn inputs(raw: &str) -> String {
    let refs = ids(raw, "I").join(", ");
    if raw.contains("sem oráculo separado:") {
        let separator = if refs.is_empty() { "" } else { "; " };
        format!("{refs}{separator}sem oráculo separado: {MARK}")
    } else {
        joined(&ids(raw, "I"), raw)
    }
}

fn skill(raw: &str) -> String {
    if strip_code(raw).starts_with("nenhuma:") {
        return format!("`nenhuma: {MARK}`");
    }
    let names: Vec<String> = raw
        .split('`')
        .skip(1)
        .step_by(2)
        .filter(|n| {
            n.bytes()
                .all(|b| b.is_ascii_lowercase() || b.is_ascii_digit() || b == b'-')
        })
        .map(|n| format!("`{n}`"))
        .collect();
    joined(&names, raw)
}

/// Caminho citado: só o trecho que identifica o arquivo, sem o texto ao redor.
fn source(raw: &str) -> String {
    let trimmed = raw.trim();
    let whole_code = trimmed.len() > 2
        && trimmed.starts_with('`')
        && trimmed.ends_with('`')
        && !trimmed[1..trimmed.len() - 1].contains(|c: char| c == '`' || c.is_whitespace());
    if whole_code {
        return trimmed.to_owned();
    }
    let target = trimmed
        .strip_prefix('[')
        .and_then(|rest| rest.split_once("]("))
        .and_then(|(_, rest)| rest.split_once(')'))
        .map(|(target, _)| target)
        .filter(|t| !t.is_empty() && !t.contains(char::is_whitespace));
    target.map_or_else(|| mark(raw), |t| format!("[origem]({t})"))
}

/// Linhas lidas pelo validador palavra a palavra: critérios, requisitos e regra de conclusão.
fn kept_verbatim(line: &str, place: Place) -> bool {
    let original = place.revision == 0 && place.stage == Some('1');
    if original && matches!(place.division, Some('2' | '4')) {
        return true;
    }
    let rule = line.strip_prefix("- ").unwrap_or(line);
    if place.stage == Some('1') && rule.starts_with("Regra de conclusão") {
        return true;
    }
    match place.stage {
        Some('1') => place.revision > 0 && line.starts_with("- AC-"),
        Some('3') => line
            .strip_prefix("- ")
            .and_then(|rest| rest.split_once(" → "))
            .is_some_and(|(ac, req)| is_id(ac, "AC") && is_id(req.trim(), "REQ")),
        _ => false,
    }
}

/// Linhas de que só o rótulo e o valor estrutural permanecem.
fn kept_prefix(line: &str, place: Place) -> Option<String> {
    let body = line
        .trim()
        .strip_prefix("- ")
        .unwrap_or_else(|| line.trim());
    if body.starts_with("Evidência conferida no fechamento:") {
        return Some(line.to_owned());
    }
    if let Some(rest) = body.strip_prefix("Continuação autorizada: até ") {
        let digits: String = rest.chars().take_while(char::is_ascii_digit).collect();
        return (!digits.is_empty())
            .then(|| format!("- Continuação autorizada: até {digits} rodadas — {MARK}"));
    }
    if place.stage == Some('3') {
        let (id, _) = line.strip_prefix("- ")?.split_once(": ")?;
        return is_id(id, "REQ").then(|| format!("- {id}: {MARK}"));
    }
    if place.stage == Some('9') {
        let rest = line.strip_prefix("- ")?;
        let field = CLOSURE
            .iter()
            .find(|f| rest.strip_prefix(**f).is_some_and(|r| r.starts_with(':')))?;
        let value = rest[field.len() + 1..].trim();
        let kept = if *field == "Estado final" {
            let word = value.split_whitespace().next().unwrap_or("");
            word.trim_end_matches([',', ';', '.', ':']).to_owned()
        } else {
            mark(value)
        };
        return Some(format!("- {field}: {kept}"));
    }
    None
}

fn metadata(line: &str) -> String {
    let Some((key, value)) = line.strip_prefix("- ").and_then(|r| r.split_once(": ")) else {
        return MARK.to_owned();
    };
    let first = value.split_whitespace().next().unwrap_or("");
    let first = first.trim_end_matches([',', ';', '.', ':']);
    match key {
        "Data de abertura" | "Revisão atual" | "Rodadas de correção" | "Rota" | "Estado" => {
            format!("- {key}: {first}")
        }
        _ => format!("- {MARK}"),
    }
}

fn heading(line: &str, level: usize) -> String {
    let hashes = "#".repeat(level);
    let title = line[level..].trim();
    if level == 2
        && let Some(rest) = title.strip_prefix("Revisão r")
    {
        let digits: String = rest.chars().take_while(char::is_ascii_digit).collect();
        if !digits.is_empty() {
            let date = rest[digits.len()..]
                .strip_prefix(" — ")
                .and_then(|r| r.get(..10))
                .filter(|d| is_date(d));
            return date.map_or_else(
                || format!("## Revisão r{digits}"),
                |d| format!("## Revisão r{digits} — {d}"),
            );
        }
    }
    let mut chars = title.chars();
    if let Some(number) = chars.next().filter(char::is_ascii_digit) {
        let rest = chars.as_str();
        let section = rest
            .strip_prefix(". ")
            .is_some_and(|name| SECTIONS.contains(&(number, name)));
        let division = rest
            .strip_prefix(" - ")
            .is_some_and(|name| DIVISIONS.contains(&(number, name)));
        if section || division {
            return format!("{hashes} {title}");
        }
    }
    if title.to_lowercase().contains("obsolet") {
        format!("{hashes} {MARK} (obsoletas)")
    } else {
        format!("{hashes} {MARK}")
    }
}

fn is_date(raw: &str) -> bool {
    raw.bytes().enumerate().all(|(i, b)| match i {
        4 | 7 => b == b'-',
        _ => b.is_ascii_digit(),
    })
}

fn heading_level(line: &str) -> Option<usize> {
    let level = line.bytes().take_while(|b| *b == b'#').count();
    ((1..=6).contains(&level) && line.as_bytes().get(level) == Some(&b' ')).then_some(level)
}

/// Linhas fora de blocos cercados e de comentários, com a mesma regra do validador.
fn live_lines(lines: &[&str]) -> Vec<bool> {
    let mut fence: Option<(char, usize)> = None;
    let mut comment = false;
    lines
        .iter()
        .map(|line| {
            if comment {
                comment = !line.contains("-->");
                return false;
            }
            let trimmed = line.trim_start();
            if fence.is_none() && trimmed.starts_with("<!--") {
                comment = !line.contains("-->");
                return false;
            }
            let indent = line.len() - trimmed.len();
            let mark = trimmed.chars().next().filter(|c| matches!(c, '`' | '~'));
            let run = mark.map_or(0, |m| trimmed.chars().take_while(|c| *c == m).count());
            let delimiter = mark.filter(|_| indent <= 3 && run >= 3).map(|m| (m, run));
            match (fence, delimiter) {
                (None, Some(found)) => {
                    fence = Some(found);
                    false
                }
                (Some((open, size)), Some((found, run))) => {
                    if found == open && run >= size && trimmed[run..].trim().is_empty() {
                        fence = None;
                    }
                    false
                }
                (Some(_), None) => false,
                (None, None) => true,
            }
        })
        .collect()
}

fn places(lines: &[&str], live: &[bool]) -> Vec<Place> {
    let mut place = Place::default();
    let mut obsolete: Option<usize> = None;
    lines
        .iter()
        .zip(live)
        .map(|(line, live)| {
            let level = heading_level(line).filter(|_| *live);
            if let Some(level) = level {
                let title = line[level..].trim();
                let number = title.chars().next().filter(|c| ('1'..='9').contains(c));
                let staged = title.get(1..3) == Some(". ");
                if level == 2 && title.starts_with("Revisão r") {
                    place = Place {
                        revision: place.revision + 1,
                        ..Place::default()
                    };
                } else if staged
                    && number.is_some()
                    && level == if place.revision == 0 { 2 } else { 3 }
                {
                    place.stage = number;
                    place.division = None;
                } else if level == 3 && title.get(1..4) == Some(" - ") {
                    place.division = number;
                }
                if obsolete.is_some_and(|open| level <= open) {
                    obsolete = None;
                }
                if obsolete.is_none() && title.to_lowercase().contains("obsolet") {
                    obsolete = Some(level);
                }
            }
            place.obsolete = obsolete.is_some();
            place
        })
        .collect()
}

fn tables(lines: &[&str], live: &[bool]) -> Vec<Table> {
    let row = |i: usize| live[i] && lines[i].trim_start().starts_with('|');
    let mut out = Vec::new();
    let mut i = 0;
    while i + 1 < lines.len() {
        if !(row(i) && row(i + 1) && is_separator(lines[i + 1])) {
            i += 1;
            continue;
        }
        let mut end = i + 2;
        while end < lines.len() && row(end) {
            end += 1;
        }
        out.push(Table {
            header: split_row(lines[i]),
            first: i,
            end,
        });
        i = end;
    }
    out
}

fn is_separator(line: &str) -> bool {
    let trimmed = line.trim();
    trimmed.len() > 2
        && trimmed.starts_with('|')
        && trimmed.ends_with('|')
        && trimmed
            .chars()
            .all(|c| matches!(c, '|' | ':' | '-') || c.is_whitespace())
}

fn split_row(line: &str) -> Vec<String> {
    let body = line.trim();
    let body = body.strip_prefix('|').unwrap_or(body);
    let body = body.strip_suffix('|').unwrap_or(body);
    let (mut cells, mut current) = (Vec::new(), String::new());
    let (mut code, mut previous) = (false, ' ');
    for ch in body.chars() {
        if ch == '`' {
            code = !code;
        }
        if ch == '|' && !code && previous != '\\' {
            cells.push(current.trim().to_owned());
            current.clear();
        } else {
            current.push(ch);
        }
        previous = ch;
    }
    cells.push(current.trim().to_owned());
    cells
}

fn cell<'c>(header: &[String], cells: &'c [String], name: &str) -> &'c str {
    header
        .iter()
        .position(|h| h == name)
        .and_then(|i| cells.get(i))
        .map_or("", String::as_str)
}

fn strip_code(raw: &str) -> &str {
    raw.trim().trim_matches('`').trim()
}

fn is_empty_cell(raw: &str) -> bool {
    matches!(raw.trim(), "" | "—" | "-" | "–")
}

fn is_id(raw: &str, prefix: &str) -> bool {
    raw.strip_prefix(prefix)
        .and_then(|r| r.strip_prefix('-'))
        .is_some_and(|n| !n.is_empty() && n.bytes().all(|b| b.is_ascii_digit()))
}

/// Identificadores `<prefixo>-<n>` com fronteira de palavra, na ordem do texto.
fn ids(raw: &str, prefix: &str) -> Vec<String> {
    raw.split(|c: char| !(c.is_alphanumeric() || c == '-' || c == '_'))
        .filter(|token| is_id(token, prefix))
        .map(str::to_owned)
        .collect()
}

#[cfg(test)]
mod tests {
    use super::*;

    const SHA: &str = "0000000000000000000000000000000000000000000000000000000000000000";

    fn fixture() -> String {
        format!(
            "# X-20990101 — conversa com o subagente\n\
             - Rota: Completa — porque alguém decidiu\n\
             - Estado: incompleta\n\
             ## 1. Prompt\n\
             ### 2 - Requisitos\n\
             - Requisito literal.\n\
             ### 3 - Restrições\n\
             - Narrativa de quem executa.\n\
             ### 4 - Critérios de Aceitação\n\
             - AC-01: roda | método: teste | esperado: exit 0\n\
             ## 3. Especificação\n\
             - REQ-01: narrativa\n\
             - AC-01 → REQ-01\n\
             ## 5. Itens de trabalho\n\
             | Item | D | Arquivos (dono) | Depende de | Teste | Pronto quando | Skill |\n\
             |---|---|---|---|---|---|---|\n\
             | T-01 | D-01 | `a.rs` (raiz) | — | AC-01 no CI | pronto | `rust` |\n\
             ## 7. Execução\n\
             O subagente fez T-01.\n\
             ```\n\
             ## 8. Validação\n\
             ```\n\
             | Item | Exit |\n\
             |---|---|\n\
             | T-01 | 0 |\n\
             ## 8. Validação\n\
             | Input | Caminho ou saída | Papel | SHA-256 |\n\
             |---|---|---|---|\n\
             | I-01 | `a.rs` | material | `{SHA}` |\n\
             | I-02 | `sdd/parecer-r1.md` | oráculo | `{SHA}` |\n\
             \n\
             | AC | Critério (SHA-256) | Método executado | Inputs | Resultado observado | Estado |\n\
             |---|---|---|---|---|---|\n\
             | AC-01 | `{SHA}` | leitura | I-02 | recusado na rodada 1 | REJECTED |\n\
             ## Revisão r2 — 2099-01-02 — retorno após o parecer\n\
             ### 8. Validação\n\
             | AC | Critério (SHA-256) | Método executado | Inputs | Resultado observado | Estado |\n\
             |---|---|---|---|---|---|\n\
             | AC-01 | `{SHA}` | teste | I-01; sem oráculo separado: motivo | passou | APPROVED (local) |\n"
        )
    }

    #[test]
    fn projeta_so_estrutura_por_lista_positiva() {
        let text = fixture();
        let out = project(&text).unwrap_or_else(|e| panic!("{e}"));
        assert_eq!(out.lines().count(), text.lines().count());
        for kept in [
            "# X-20990101 — [omitido]\n",
            "- Rota: Completa\n",
            "- Requisito literal.\n",
            "- AC-01: roda | método: teste | esperado: exit 0\n",
            "- REQ-01: [omitido]\n- AC-01 → REQ-01\n",
            "| linha-01 | D-01 | [omitido] | — | AC-01 | [omitido] | `rust` |\n",
            "| I-01 | `a.rs` | material |",
            "## Revisão r2 — 2099-01-02\n",
            "| I-01; sem oráculo separado: [omitido] | [omitido] | APPROVED |\n",
        ] {
            assert!(out.contains(kept), "{kept}\n{out}");
        }
        for gone in [
            "subagente",
            "T-01",
            "parecer",
            "REJECTED",
            "rodada",
            "Narrativa",
            "alguém",
            "passou",
        ] {
            assert!(!out.contains(gone), "{gone}\n{out}");
        }
    }

    #[test]
    fn projecao_e_deterministica() {
        let once = project(&fixture()).unwrap_or_else(|e| panic!("{e}"));
        assert_eq!(project(&fixture()).as_deref(), Ok(once.as_str()));
    }

    #[test]
    fn recusa_registro_que_nao_sabe_projetar() {
        assert!(project("sem título\n").is_err());
        assert!(project("# A-20990101 — x\n- Formato: 2\n").is_err());
        assert!(project("# A-20990101 — x\r\n").is_err());
    }
}
