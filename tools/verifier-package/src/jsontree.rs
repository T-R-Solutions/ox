//! Leitura estrita de JSON que devolve cada folha com ponteiro, tipo e intervalo de bytes.
//!
//! O intervalo permite omitir um valor sem reescrever o resto do arquivo: a representação
//! entregue difere do original só nos bytes das folhas omitidas.

use std::ops::Range;

/// Profundidade máxima aceita; evita estouro de pilha com entrada hostil.
const MAX_DEPTH: usize = 64;

#[derive(Clone, Debug, PartialEq, Eq)]
pub enum Value {
    /// Texto já decodificado.
    Text(String),
    /// Número, booleano ou nulo.
    Scalar,
    /// Objeto ou lista sem elementos.
    Empty,
}

#[derive(Clone, Debug, PartialEq, Eq)]
pub struct Leaf {
    pub path: Vec<String>,
    pub value: Value,
    pub span: Range<usize>,
}

struct Reader<'a> {
    text: &'a str,
    at: usize,
    path: Vec<String>,
    leaves: Vec<Leaf>,
}

/// Verdadeiro se o conteúdo se apresenta como objeto ou lista JSON, qualquer que seja o nome.
pub fn looks_structured(text: &str) -> bool {
    text.trim_start().starts_with(['{', '['])
}

/// Folhas do documento, na ordem do texto. Erro traz a posição em bytes.
pub fn leaves(text: &str) -> Result<Vec<Leaf>, usize> {
    let mut reader = Reader {
        text,
        at: 0,
        path: Vec::new(),
        leaves: Vec::new(),
    };
    reader.value()?;
    reader.blank();
    if reader.at == text.len() {
        Ok(reader.leaves)
    } else {
        Err(reader.at)
    }
}

impl Reader<'_> {
    fn peek(&self) -> Option<u8> {
        self.text.as_bytes().get(self.at).copied()
    }

    fn blank(&mut self) {
        while matches!(self.peek(), Some(b' ' | b'\n' | b'\r' | b'\t')) {
            self.at += 1;
        }
    }

    fn expect(&mut self, byte: u8) -> Result<(), usize> {
        if self.peek() == Some(byte) {
            self.at += 1;
            Ok(())
        } else {
            Err(self.at)
        }
    }

    fn push(&mut self, value: Value, start: usize) {
        self.leaves.push(Leaf {
            path: self.path.clone(),
            value,
            span: start..self.at,
        });
    }

    fn value(&mut self) -> Result<(), usize> {
        self.blank();
        let start = self.at;
        match self.peek() {
            Some(b'{') => self.container(b'}'),
            Some(b'[') => self.container(b']'),
            Some(b'"') => {
                let text = self.string()?;
                self.push(Value::Text(text), start);
                Ok(())
            }
            Some(_) => self.scalar(),
            None => Err(self.at),
        }
    }

    fn container(&mut self, close: u8) -> Result<(), usize> {
        let start = self.at;
        if self.path.len() >= MAX_DEPTH {
            return Err(start);
        }
        self.at += 1;
        self.blank();
        if self.peek() == Some(close) {
            self.at += 1;
            self.push(Value::Empty, start);
            return Ok(());
        }
        let mut keys = std::collections::BTreeSet::new();
        let mut index = 0_usize;
        loop {
            self.blank();
            let key = if close == b'}' {
                let at = self.at;
                let key = self.string()?;
                // Chave repetida tornaria a leitura ambígua entre ferramentas.
                if !keys.insert(key.clone()) {
                    return Err(at);
                }
                self.blank();
                self.expect(b':')?;
                key
            } else {
                index.to_string()
            };
            self.path.push(key);
            self.value()?;
            self.path.pop();
            index += 1;
            self.blank();
            if self.peek() == Some(b',') {
                self.at += 1;
            } else {
                return self.expect(close);
            }
        }
    }

    fn scalar(&mut self) -> Result<(), usize> {
        let start = self.at;
        while self
            .peek()
            .is_some_and(|b| b.is_ascii_alphanumeric() || matches!(b, b'+' | b'-' | b'.'))
        {
            self.at += 1;
        }
        let raw = &self.text[start..self.at];
        let number = raw
            .strip_prefix('-')
            .unwrap_or(raw)
            .starts_with(|c: char| c.is_ascii_digit())
            && raw.parse::<f64>().is_ok();
        if number || matches!(raw, "true" | "false" | "null") {
            self.push(Value::Scalar, start);
            Ok(())
        } else {
            Err(start)
        }
    }

    fn string(&mut self) -> Result<String, usize> {
        self.expect(b'"')?;
        let mut out = String::new();
        loop {
            let rest = &self.text[self.at..];
            let ch = rest.chars().next().ok_or(self.at)?;
            match ch {
                '"' => {
                    self.at += 1;
                    return Ok(out);
                }
                '\\' => {
                    self.at += 1;
                    out.push(self.escape()?);
                }
                c if u32::from(c) < 0x20 => return Err(self.at),
                c => {
                    out.push(c);
                    self.at += c.len_utf8();
                }
            }
        }
    }

    fn escape(&mut self) -> Result<char, usize> {
        let at = self.at;
        let byte = self.peek().ok_or(at)?;
        self.at += 1;
        Ok(match byte {
            b'"' => '"',
            b'\\' => '\\',
            b'/' => '/',
            b'b' => '\u{8}',
            b'f' => '\u{c}',
            b'n' => '\n',
            b'r' => '\r',
            b't' => '\t',
            b'u' => {
                let high = self.hex()?;
                let code = if (0xd800..0xdc00).contains(&high) {
                    self.expect(b'\\')?;
                    self.expect(b'u')?;
                    let low = self.hex()?;
                    if !(0xdc00..0xe000).contains(&low) {
                        return Err(at);
                    }
                    0x1_0000 + ((high - 0xd800) << 10) + (low - 0xdc00)
                } else {
                    high
                };
                char::from_u32(code).ok_or(at)?
            }
            _ => return Err(at),
        })
    }

    fn hex(&mut self) -> Result<u32, usize> {
        let digits = self
            .text
            .get(self.at..self.at + 4)
            .filter(|d| d.bytes().all(|b| b.is_ascii_hexdigit()))
            .ok_or(self.at)?;
        self.at += 4;
        u32::from_str_radix(digits, 16).map_err(|_| self.at)
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn le_folhas_com_ponteiro_e_intervalo() {
        let text = r#"{"a": {"b/c": "x\u00e7\n"}, "l": [1, null, {}]}"#;
        let found = leaves(text).unwrap_or_else(|at| panic!("posição {at}"));
        let seen: Vec<(String, &Value, &str)> = found
            .iter()
            .map(|l| (l.path.join("|"), &l.value, &text[l.span.clone()]))
            .collect();
        assert_eq!(
            seen,
            [
                (
                    "a|b/c".to_owned(),
                    &Value::Text("xç\n".to_owned()),
                    r#""x\u00e7\n""#
                ),
                ("l|0".to_owned(), &Value::Scalar, "1"),
                ("l|1".to_owned(), &Value::Scalar, "null"),
                ("l|2".to_owned(), &Value::Empty, "{}"),
            ]
        );
    }

    #[test]
    fn recusa_documento_malformado_ou_ambiguo() {
        for bad in [
            "",
            "{",
            "{\"a\":1,}",
            "{\"a\":1,\"a\":2}",
            "[1 2]",
            "{\"a\":tru}",
            "[\"\\x\"]",
            "[\"\\ud800\"]",
            "[1] extra",
            "[\"\n\"]",
        ] {
            assert!(leaves(bad).is_err(), "{bad:?}");
        }
        assert!(leaves(&"[".repeat(5000)).is_err());
    }
}
