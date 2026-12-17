//! Trechos literais citados em documentos redigidos para o pacote.
//!
//! Um bloco começa por `=== origem: <caminho>, linhas <a>–<b> ===` e termina em `=== fim ===`.
//! O corpo tem de ser igual às linhas citadas do arquivo atual do checkout. Com o sufixo
//! `, com cortes`, cada `[…]` do corpo marca um trecho omitido: os pedaços restantes têm de
//! aparecer literalmente e na mesma ordem dentro das linhas citadas.

use crate::manifest::parse_range;
use crate::paths::RelPath;
use crate::report::Violation;

const OPEN: &str = "=== origem: ";
const CLOSE: &str = "=== fim ===";
const CUTS: &str = ", com cortes";
const CUT: &str = "[…]";

struct Source {
    path: RelPath,
    first: usize,
    last: usize,
    cuts: bool,
}

struct Block<'a> {
    line: usize,
    source: Option<Source>,
    body: Vec<&'a str>,
    closed: bool,
}

fn blocks(text: &str) -> Vec<Block<'_>> {
    let mut out: Vec<Block<'_>> = Vec::new();
    let mut open = false;
    for (index, line) in text.lines().enumerate() {
        if let Some(rest) = line.strip_prefix(OPEN) {
            out.push(Block {
                line: index + 1,
                source: source(rest),
                body: Vec::new(),
                closed: false,
            });
            open = true;
        } else if open && let Some(block) = out.last_mut() {
            if line == CLOSE {
                block.closed = true;
                open = false;
            } else {
                block.body.push(line);
            }
        }
    }
    out
}

fn source(rest: &str) -> Option<Source> {
    let (path, range) = rest.strip_suffix(" ===")?.rsplit_once(", linhas ")?;
    let (range, cuts) = range
        .strip_suffix(CUTS)
        .map_or((range, false), |range| (range, true));
    let (first, last) = parse_range(range)?;
    Some(Source {
        path: RelPath::parse(path).ok()?,
        first,
        last,
        cuts,
    })
}

/// Compara o corpo com as linhas citadas; sem `cuts`, exige igualdade.
fn matches(body: &[&str], cited: &[&str], cuts: bool) -> bool {
    if !cuts {
        return body == cited;
    }
    let body = body.join("\n");
    if !body.contains(CUT) {
        return false;
    }
    let original = cited.join("\n");
    let mut from = 0;
    let mut pieces = 0;
    for piece in body.split(CUT).map(str::trim).filter(|p| !p.is_empty()) {
        let Some(at) = original[from..].find(piece) else {
            return false;
        };
        from += at + piece.len();
        pieces += 1;
    }
    pieces > 0
}

/// Confere todos os blocos; `expected` é a origem declarada em `recorte:`.
pub fn check(
    subject: &str,
    text: &str,
    expected: Option<&RelPath>,
    mut load: impl FnMut(&RelPath) -> Result<String, &'static str>,
    out: &mut Vec<Violation>,
) {
    let mut cited = false;
    for block in blocks(text) {
        let at = format!("bloco da linha {}", block.line);
        let Some(Source {
            path,
            first,
            last,
            cuts,
        }) = block.source.filter(|_| block.closed)
        else {
            out.push(Violation::new("recorte-malformado", subject, at));
            continue;
        };
        cited |= expected == Some(&path);
        match load(&path) {
            Err(reason) => out.push(Violation::new(
                "recorte-sem-origem",
                subject,
                format!("{at}: {reason}"),
            )),
            Ok(original) => {
                let lines: Vec<&str> = original.lines().collect();
                let same = lines
                    .get(first - 1..last)
                    .is_some_and(|cited| matches(&block.body, cited, cuts));
                if !same {
                    out.push(Violation::new(
                        "recorte-divergente",
                        subject,
                        format!("{at}: difere das linhas {first}-{last} da origem"),
                    ));
                }
            }
        }
    }
    if expected.is_some() && !cited {
        out.push(Violation::new(
            "recorte-sem-bloco",
            subject,
            "nenhum trecho literal da origem declarada",
        ));
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    fn codes(text: &str, expected: Option<&str>) -> Vec<&'static str> {
        let expected = expected.map(|p| RelPath::parse(p).unwrap_or_else(|e| panic!("{e}")));
        let mut out = Vec::new();
        let load = |path: &RelPath| {
            if path.as_str() == "a.md" {
                Ok("um\ndois\ntrês\n".to_owned())
            } else {
                Err("ausente")
            }
        };
        check("p.md", text, expected.as_ref(), load, &mut out);
        out.into_iter().map(|v| v.code).collect()
    }

    #[test]
    fn confere_linhas_literais() {
        let good = "moldura\n=== origem: a.md, linhas 2–3 ===\ndois\ntrês\n=== fim ===\n";
        assert_eq!(codes(good, Some("a.md")), Vec::<&str>::new());
        assert_eq!(
            codes(&good.replace("dois\n", "2\n"), None),
            ["recorte-divergente"]
        );
        assert_eq!(
            codes(&good.replace("2–3", "2–4"), None),
            ["recorte-divergente"]
        );
        assert_eq!(
            codes(&good.replace("2–3", "3–2"), None),
            ["recorte-malformado"]
        );
        assert_eq!(
            codes(&good.replace("=== fim ===\n", ""), None),
            ["recorte-malformado"]
        );
        assert_eq!(
            codes(&good.replace("a.md", "b.md"), None),
            ["recorte-sem-origem"]
        );
        assert_eq!(codes("moldura\n", Some("a.md")), ["recorte-sem-bloco"]);
    }

    #[test]
    fn cortes_so_omitem_e_nunca_reescrevem() {
        let block = |body: &str| {
            format!("=== origem: a.md, linhas 1–3, com cortes ===\n{body}\n=== fim ===\n")
        };
        for good in ["um […] três", "[…] dois\ntrês", "u […] is […]"] {
            assert_eq!(codes(&block(good), None), Vec::<&str>::new(), "{good}");
        }
        for bad in ["três […] um", "um […] quatro", "um\ndois\ntrês", "[…]"] {
            assert_eq!(codes(&block(bad), None), ["recorte-divergente"], "{bad}");
        }
    }
}
