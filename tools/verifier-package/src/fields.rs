//! Lista positiva de campos e conteúdos de arquivos JSON.
//!
//! Todo valor de um JSON entregue precisa casar com um campo declarado. `dado` não aceita
//! texto livre; `texto` foi lido e autorizado; `omitido` só existe como marca de omissão.

use std::collections::BTreeSet;

use crate::jsontree::{self, Leaf, Value};
use crate::report::Violation;

/// Marca que ocupa o lugar do conteúdo excluído na representação entregue.
pub const OMITTED: &str = "[omitido do pacote do verificador]";

/// Palavras a partir das quais uma string deixa de ser dado e passa a ser texto livre.
const FREE_TEXT_WORDS: usize = 4;

#[derive(Clone, Copy, Debug, PartialEq, Eq, PartialOrd, Ord)]
pub enum Class {
    Dado,
    Texto,
    Omitido,
}

impl Class {
    pub const ALL: [Self; 3] = [Self::Dado, Self::Texto, Self::Omitido];

    pub fn parse(raw: &str) -> Option<Self> {
        Self::ALL.into_iter().find(|c| c.as_str() == raw)
    }

    pub const fn as_str(self) -> &'static str {
        match self {
            Self::Dado => "dado",
            Self::Texto => "texto",
            Self::Omitido => "omitido",
        }
    }
}

/// Ponteiro no estilo RFC 6901 em que `*` casa com qualquer chave ou índice do nível.
#[derive(Clone, Debug, PartialEq, Eq, PartialOrd, Ord)]
pub struct Pointer(Vec<String>);

impl Pointer {
    pub fn parse(raw: &str) -> Option<Self> {
        let rest = raw.strip_prefix('/')?;
        let parts: Vec<String> = rest
            .split('/')
            .map(|p| p.replace("~1", "/").replace("~0", "~"))
            .collect();
        (!parts.iter().any(String::is_empty)).then_some(Self(parts))
    }

    pub fn render(&self) -> String {
        render(&self.0)
    }

    fn matches(&self, path: &[String]) -> bool {
        self.0.len() == path.len() && self.0.iter().zip(path).all(|(p, c)| p == "*" || p == c)
    }
}

fn render(path: &[String]) -> String {
    path.iter().fold(String::new(), |mut out, part| {
        out.push('/');
        out.push_str(&part.replace('~', "~0").replace('/', "~1"));
        out
    })
}

#[derive(Clone, Debug, PartialEq, Eq)]
pub struct Field {
    pub line: usize,
    pub class: Class,
    pub pointer: Pointer,
}

pub fn is_free_text(text: &str) -> bool {
    text.contains('\n') || text.split_whitespace().count() >= FREE_TEXT_WORDS
}

/// Classe única do ponteiro; `Err` se nenhuma ou mais de uma classe casar.
fn class_of(fields: &[&Field], path: &[String]) -> Result<Class, &'static str> {
    let classes: BTreeSet<Class> = fields
        .iter()
        .filter(|f| f.pointer.matches(path))
        .map(|f| f.class)
        .collect();
    let mut classes = classes.into_iter();
    match (classes.next(), classes.next()) {
        (Some(class), None) => Ok(class),
        (None, _) => Err("campo-nao-autorizado"),
        (Some(_), Some(_)) => Err("campo-ambiguo"),
    }
}

/// Troca pela marca só os valores declarados `omitido`; os demais bytes não mudam.
pub fn project(text: &str, fields: &[&Field]) -> Result<String, String> {
    let leaves = jsontree::leaves(text).map_err(|at| format!("JSON inválido no byte {at}"))?;
    let mut out = String::with_capacity(text.len());
    let mut from = 0;
    for leaf in &leaves {
        let class = class_of(fields, &leaf.path)
            .map_err(|code| format!("{code}: {}", render(&leaf.path)))?;
        if class == Class::Omitido {
            if !matches!(leaf.value, Value::Text(_)) {
                return Err(format!(
                    "omissão de valor não textual: {}",
                    render(&leaf.path)
                ));
            }
            out.push_str(&text[from..leaf.span.start]);
            out.push_str(&crate::json::string(OMITTED));
            from = leaf.span.end;
        }
    }
    out.push_str(&text[from..]);
    Ok(out)
}

/// Confere um JSON entregue contra os campos declarados.
pub fn check(subject: &str, text: &str, fields: &[&Field], out: &mut Vec<Violation>) {
    let leaves = match jsontree::leaves(text) {
        Ok(leaves) => leaves,
        Err(at) => {
            out.push(Violation::new(
                "json-invalido",
                subject,
                format!("byte {at}"),
            ));
            return;
        }
    };
    for leaf in &leaves {
        check_leaf(subject, leaf, fields, out);
    }
    for field in fields {
        if !leaves.iter().any(|l| field.pointer.matches(&l.path)) {
            out.push(Violation::new(
                "campo-sem-uso",
                subject,
                field.pointer.render(),
            ));
        }
    }
}

fn check_leaf(subject: &str, leaf: &Leaf, fields: &[&Field], out: &mut Vec<Violation>) {
    // Chave também é conteúdo: narrativa não entra pelo curinga.
    if leaf.path.iter().any(|key| is_free_text(key)) {
        out.push(Violation::new(
            "chave-com-texto-livre",
            subject,
            "chave com texto livre",
        ));
        return;
    }
    let at = render(&leaf.path);
    match class_of(fields, &leaf.path) {
        Err(code) => out.push(Violation::new(code, subject, at)),
        Ok(Class::Dado) => {
            if matches!(&leaf.value, Value::Text(t) if is_free_text(t)) {
                out.push(Violation::new("texto-livre-nao-autorizado", subject, at));
            }
        }
        Ok(Class::Texto) => {}
        Ok(Class::Omitido) => {
            if !matches!(&leaf.value, Value::Text(t) if t == OMITTED) {
                out.push(Violation::new("conteudo-nao-omitido", subject, at));
            }
        }
    }
}

/// Ponteiros observados com índices de lista e chaves com `/` generalizados, para redigir a receita.
pub fn observed(text: &str) -> Result<BTreeSet<(String, bool)>, usize> {
    Ok(jsontree::leaves(text)?
        .iter()
        .map(|leaf| {
            let path: Vec<String> = leaf
                .path
                .iter()
                .map(|key| {
                    let variable =
                        key.contains(['/', '.']) || key.bytes().all(|b| b.is_ascii_digit());
                    if variable {
                        "*".to_owned()
                    } else {
                        key.clone()
                    }
                })
                .collect();
            let free = matches!(&leaf.value, Value::Text(t) if is_free_text(t));
            (render(&path), free)
        })
        .collect())
}

#[cfg(test)]
mod tests {
    use super::*;

    const CONFIG: &str =
        "{\n  \"nota\": \"uma revisão longa feita ontem\",\n  \"pins\": {\"a/b.py\": \"00\"}\n}\n";

    fn fields(raw: &[(Class, &str)]) -> Vec<Field> {
        raw.iter()
            .map(|(class, pointer)| Field {
                line: 1,
                class: *class,
                pointer: Pointer::parse(pointer).unwrap_or_else(|| panic!("{pointer}")),
            })
            .collect()
    }

    fn codes(text: &str, raw: &[(Class, &str)]) -> Vec<&'static str> {
        let fields = fields(raw);
        let mut out = Vec::new();
        check("x.json", text, &fields.iter().collect::<Vec<_>>(), &mut out);
        out.into_iter().map(|v| v.code).collect()
    }

    #[test]
    fn exige_todo_campo_declarado_e_usado() {
        assert_eq!(
            codes(CONFIG, &[(Class::Dado, "/pins/*")]),
            ["campo-nao-autorizado"]
        );
        assert_eq!(
            codes(
                CONFIG,
                &[
                    (Class::Texto, "/nota"),
                    (Class::Dado, "/pins/*"),
                    (Class::Dado, "/x")
                ]
            ),
            ["campo-sem-uso"]
        );
        assert_eq!(
            codes(
                CONFIG,
                &[
                    (Class::Texto, "/nota"),
                    (Class::Omitido, "/*"),
                    (Class::Dado, "/pins/*")
                ]
            ),
            ["campo-ambiguo"]
        );
    }

    #[test]
    fn narrativa_nao_passa_como_dado_nem_como_chave() {
        assert_eq!(
            codes(CONFIG, &[(Class::Dado, "/nota"), (Class::Dado, "/pins/*")]),
            ["texto-livre-nao-autorizado"]
        );
        assert_eq!(
            codes(
                "{\"revisto por alguém em contexto\": 1}",
                &[(Class::Dado, "/*")]
            ),
            ["chave-com-texto-livre"]
        );
    }

    #[test]
    fn projecao_altera_so_o_valor_omitido() {
        let fields = fields(&[(Class::Omitido, "/nota"), (Class::Dado, "/pins/*")]);
        let refs: Vec<&Field> = fields.iter().collect();
        let projected = project(CONFIG, &refs).unwrap_or_else(|e| panic!("{e}"));
        assert_eq!(
            projected,
            CONFIG.replace("uma revisão longa feita ontem", OMITTED)
        );
        let mut out = Vec::new();
        check("x.json", &projected, &refs, &mut out);
        assert_eq!(out, []);
        check("x.json", CONFIG, &refs, &mut out);
        assert_eq!(out[0].code, "conteudo-nao-omitido");
    }
}
