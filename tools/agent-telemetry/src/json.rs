//! JSON estrito (RFC 8259): leitor com limite de profundidade e escritor determinístico.
//!
//! O leitor guarda números como lexema validado (sem perda por ponto flutuante) e
//! rejeita chaves duplicadas, conteúdo após o valor e sub-rogados UTF-16 isolados.

use std::collections::HashSet;
use std::fmt::Write as _;

/// Profundidade máxima de aninhamento aceita pelo leitor.
pub const MAX_DEPTH: usize = 128;

/// Valor JSON lido.
#[derive(Debug, Clone, PartialEq, Eq)]
pub enum Value {
    Null,
    Bool(bool),
    /// Lexema original do número, já validado pela gramática.
    Number(String),
    String(String),
    Array(Vec<Self>),
    /// Pares na ordem do documento; chaves duplicadas são rejeitadas.
    Object(Vec<(String, Self)>),
}

impl Value {
    /// Membro de um objeto; `None` para outro tipo ou chave ausente.
    #[must_use]
    pub fn get(&self, key: &str) -> Option<&Self> {
        match self {
            Self::Object(pairs) => pairs.iter().find(|(k, _)| k == key).map(|(_, v)| v),
            _ => None,
        }
    }

    /// Caminho de chaves aninhadas.
    #[must_use]
    pub fn path(&self, keys: &[&str]) -> Option<&Self> {
        keys.iter().try_fold(self, |value, key| value.get(key))
    }

    #[must_use]
    pub fn as_str(&self) -> Option<&str> {
        match self {
            Self::String(text) => Some(text),
            _ => None,
        }
    }

    #[must_use]
    pub fn as_array(&self) -> Option<&[Self]> {
        match self {
            Self::Array(items) => Some(items),
            _ => None,
        }
    }

    #[must_use]
    pub const fn as_bool(&self) -> Option<bool> {
        match self {
            Self::Bool(flag) => Some(*flag),
            _ => None,
        }
    }

    #[must_use]
    pub const fn is_null(&self) -> bool {
        matches!(self, Self::Null)
    }

    /// Inteiro não negativo escrito sem sinal, fração nem expoente, que cabe em `u64`.
    #[must_use]
    pub fn as_u64(&self) -> Option<u64> {
        match self {
            Self::Number(lexeme) if lexeme.bytes().all(|b| b.is_ascii_digit()) => {
                lexeme.parse().ok()
            }
            _ => None,
        }
    }

    /// Lexema de número, para preservar o valor original sem conversão.
    #[must_use]
    pub fn as_number_lexeme(&self) -> Option<&str> {
        match self {
            Self::Number(lexeme) => Some(lexeme),
            _ => None,
        }
    }
}

/// Motivo da rejeição de um texto JSON.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum ParseError {
    Syntax,
    Depth,
    DuplicateKey,
    Trailing,
}

impl ParseError {
    #[must_use]
    pub const fn code(self) -> &'static str {
        match self {
            Self::Syntax => "json-sintaxe",
            Self::Depth => "json-profundidade",
            Self::DuplicateKey => "json-chave-duplicada",
            Self::Trailing => "json-conteudo-apos-valor",
        }
    }
}

/// Lê exatamente um valor JSON, com espaços opcionais em volta.
///
/// # Errors
///
/// Devolve o motivo quando o texto não é um único valor JSON válido.
pub fn parse(text: &str) -> Result<Value, ParseError> {
    let mut parser = Parser {
        s: text.as_bytes(),
        i: 0,
    };
    parser.ws();
    let value = parser.value(0)?;
    parser.ws();
    if parser.i == parser.s.len() {
        Ok(value)
    } else {
        Err(ParseError::Trailing)
    }
}

struct Parser<'a> {
    s: &'a [u8],
    i: usize,
}

impl Parser<'_> {
    fn peek(&self) -> Option<u8> {
        self.s.get(self.i).copied()
    }

    fn ws(&mut self) {
        while matches!(self.peek(), Some(b' ' | b'\t' | b'\n' | b'\r')) {
            self.i += 1;
        }
    }

    fn literal(&mut self, text: &[u8], value: Value) -> Result<Value, ParseError> {
        if self.s[self.i..].starts_with(text) {
            self.i += text.len();
            Ok(value)
        } else {
            Err(ParseError::Syntax)
        }
    }

    fn value(&mut self, depth: usize) -> Result<Value, ParseError> {
        match self.peek() {
            Some(b'n') => self.literal(b"null", Value::Null),
            Some(b't') => self.literal(b"true", Value::Bool(true)),
            Some(b'f') => self.literal(b"false", Value::Bool(false)),
            Some(b'"') => self.string().map(Value::String),
            Some(b'[') => self.array(depth + 1),
            Some(b'{') => self.object(depth + 1),
            Some(b'-' | b'0'..=b'9') => self.number(),
            _ => Err(ParseError::Syntax),
        }
    }

    fn array(&mut self, depth: usize) -> Result<Value, ParseError> {
        if depth > MAX_DEPTH {
            return Err(ParseError::Depth);
        }
        self.i += 1;
        self.ws();
        let mut items = Vec::new();
        if self.peek() == Some(b']') {
            self.i += 1;
            return Ok(Value::Array(items));
        }
        loop {
            items.push(self.value(depth)?);
            self.ws();
            match self.peek() {
                Some(b',') => {
                    self.i += 1;
                    self.ws();
                }
                Some(b']') => {
                    self.i += 1;
                    return Ok(Value::Array(items));
                }
                _ => return Err(ParseError::Syntax),
            }
        }
    }

    fn object(&mut self, depth: usize) -> Result<Value, ParseError> {
        // Acima deste tamanho a unicidade usa um conjunto, para não ser quadrática.
        const LINEAR_LIMIT: usize = 32;
        if depth > MAX_DEPTH {
            return Err(ParseError::Depth);
        }
        self.i += 1;
        self.ws();
        let mut pairs: Vec<(String, Value)> = Vec::new();
        let mut seen: Option<HashSet<String>> = None;
        if self.peek() == Some(b'}') {
            self.i += 1;
            return Ok(Value::Object(pairs));
        }
        loop {
            if self.peek() != Some(b'"') {
                return Err(ParseError::Syntax);
            }
            let key = self.string()?;
            let duplicate = seen.as_mut().map_or_else(
                || pairs.iter().any(|(k, _)| *k == key),
                |set| !set.insert(key.clone()),
            );
            if duplicate {
                return Err(ParseError::DuplicateKey);
            }
            self.ws();
            if self.peek() != Some(b':') {
                return Err(ParseError::Syntax);
            }
            self.i += 1;
            self.ws();
            let value = self.value(depth)?;
            pairs.push((key, value));
            if seen.is_none() && pairs.len() >= LINEAR_LIMIT {
                seen = Some(pairs.iter().map(|(k, _)| k.clone()).collect());
            }
            self.ws();
            match self.peek() {
                Some(b',') => {
                    self.i += 1;
                    self.ws();
                }
                Some(b'}') => {
                    self.i += 1;
                    return Ok(Value::Object(pairs));
                }
                _ => return Err(ParseError::Syntax),
            }
        }
    }

    fn digits(&mut self) -> usize {
        let start = self.i;
        while matches!(self.peek(), Some(b'0'..=b'9')) {
            self.i += 1;
        }
        self.i - start
    }

    fn number(&mut self) -> Result<Value, ParseError> {
        let start = self.i;
        if self.peek() == Some(b'-') {
            self.i += 1;
        }
        match self.peek() {
            Some(b'0') => self.i += 1,
            Some(b'1'..=b'9') => {
                self.digits();
            }
            _ => return Err(ParseError::Syntax),
        }
        if self.peek() == Some(b'.') {
            self.i += 1;
            if self.digits() == 0 {
                return Err(ParseError::Syntax);
            }
        }
        if matches!(self.peek(), Some(b'e' | b'E')) {
            self.i += 1;
            if matches!(self.peek(), Some(b'+' | b'-')) {
                self.i += 1;
            }
            if self.digits() == 0 {
                return Err(ParseError::Syntax);
            }
        }
        let lexeme = std::str::from_utf8(&self.s[start..self.i]).map_err(|_| ParseError::Syntax)?;
        Ok(Value::Number(lexeme.to_owned()))
    }

    fn hex4(&mut self) -> Result<u32, ParseError> {
        let digits = self.s.get(self.i..self.i + 4).ok_or(ParseError::Syntax)?;
        let mut unit = 0_u32;
        for &b in digits {
            let nibble = char::from(b).to_digit(16).ok_or(ParseError::Syntax)?;
            unit = unit * 16 + nibble;
        }
        self.i += 4;
        Ok(unit)
    }

    fn escape(&mut self, out: &mut String) -> Result<(), ParseError> {
        let byte = self.peek().ok_or(ParseError::Syntax)?;
        self.i += 1;
        let ch = match byte {
            b'"' => '"',
            b'\\' => '\\',
            b'/' => '/',
            b'b' => '\u{8}',
            b'f' => '\u{c}',
            b'n' => '\n',
            b'r' => '\r',
            b't' => '\t',
            b'u' => {
                let unit = self.hex4()?;
                let code = match unit {
                    0xD800..=0xDBFF => {
                        if !self.s[self.i..].starts_with(b"\\u") {
                            return Err(ParseError::Syntax);
                        }
                        self.i += 2;
                        let low = self.hex4()?;
                        if !(0xDC00..=0xDFFF).contains(&low) {
                            return Err(ParseError::Syntax);
                        }
                        0x10000 + ((unit - 0xD800) << 10) + (low - 0xDC00)
                    }
                    0xDC00..=0xDFFF => return Err(ParseError::Syntax),
                    _ => unit,
                };
                char::from_u32(code).ok_or(ParseError::Syntax)?
            }
            _ => return Err(ParseError::Syntax),
        };
        out.push(ch);
        Ok(())
    }

    fn string(&mut self) -> Result<String, ParseError> {
        self.i += 1;
        let mut out = String::new();
        loop {
            let start = self.i;
            while let Some(b) = self.peek() {
                if b == b'"' || b == b'\\' || b < 0x20 {
                    break;
                }
                self.i += 1;
            }
            // Corte só em bytes ASCII: a fatia continua UTF-8 válida.
            let run =
                std::str::from_utf8(&self.s[start..self.i]).map_err(|_| ParseError::Syntax)?;
            out.push_str(run);
            match self.peek() {
                Some(b'"') => {
                    self.i += 1;
                    return Ok(out);
                }
                Some(b'\\') => {
                    self.i += 1;
                    self.escape(&mut out)?;
                }
                _ => return Err(ParseError::Syntax),
            }
        }
    }
}

/// Valor de saída com ordem de chaves definida por quem o constrói.
#[derive(Debug, Clone, PartialEq, Eq)]
pub enum Out {
    Bool(bool),
    Int(u64),
    /// Lexema de número já validado pelo leitor.
    Number(String),
    Str(String),
    Arr(Vec<Self>),
    Obj(Vec<(String, Self)>),
}

impl Out {
    pub fn str(text: impl Into<String>) -> Self {
        Self::Str(text.into())
    }

    /// Objeto a partir de pares com chaves estáticas.
    #[must_use]
    pub fn obj<const N: usize>(pairs: [(&str, Self); N]) -> Self {
        Self::Obj(pairs.into_iter().map(|(k, v)| (k.to_owned(), v)).collect())
    }

    /// Texto JSON indentado com dois espaços e quebra de linha final.
    #[must_use]
    pub fn render(&self) -> String {
        let mut out = String::new();
        self.write(&mut out, 0);
        out.push('\n');
        out
    }

    fn write(&self, out: &mut String, level: usize) {
        match self {
            Self::Bool(flag) => out.push_str(if *flag { "true" } else { "false" }),
            Self::Int(n) => {
                let _ = write!(out, "{n}");
            }
            Self::Number(lexeme) => out.push_str(lexeme),
            Self::Str(text) => string(out, text),
            Self::Arr(items) if items.is_empty() => out.push_str("[]"),
            Self::Obj(pairs) if pairs.is_empty() => out.push_str("{}"),
            Self::Arr(items) => {
                out.push('[');
                for (index, item) in items.iter().enumerate() {
                    if index > 0 {
                        out.push(',');
                    }
                    newline(out, level + 1);
                    item.write(out, level + 1);
                }
                newline(out, level);
                out.push(']');
            }
            Self::Obj(pairs) => {
                out.push('{');
                for (index, (key, value)) in pairs.iter().enumerate() {
                    if index > 0 {
                        out.push(',');
                    }
                    newline(out, level + 1);
                    string(out, key);
                    out.push_str(": ");
                    value.write(out, level + 1);
                }
                newline(out, level);
                out.push('}');
            }
        }
    }
}

fn newline(out: &mut String, level: usize) {
    out.push('\n');
    for _ in 0..level {
        out.push_str("  ");
    }
}

/// Literal de string JSON com escape.
fn string(out: &mut String, value: &str) {
    out.push('"');
    for ch in value.chars() {
        match ch {
            '"' => out.push_str("\\\""),
            '\\' => out.push_str("\\\\"),
            '\n' => out.push_str("\\n"),
            '\r' => out.push_str("\\r"),
            '\t' => out.push_str("\\t"),
            c if u32::from(c) < 0x20 || c == '\u{7f}' => {
                let _ = write!(out, "\\u{:04x}", u32::from(c));
            }
            c => out.push(c),
        }
    }
    out.push('"');
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn le_valores_e_preserva_lexema_numerico() {
        let value = parse(r#" {"a": [1, -2.5e3, true, false, null], "b": "x\u00e7\n"} "#).unwrap();
        let items = value.get("a").unwrap().as_array().unwrap();
        assert_eq!(items[0].as_u64(), Some(1));
        assert_eq!(items[1].as_number_lexeme(), Some("-2.5e3"));
        assert_eq!(items[1].as_u64(), None);
        assert_eq!(items[2].as_bool(), Some(true));
        assert!(items[4].is_null());
        assert_eq!(value.get("b").unwrap().as_str(), Some("xç\n"));
    }

    #[test]
    fn sub_rogados_validos_e_invalidos() {
        assert_eq!(parse(r#""\ud83d\ude00""#).unwrap().as_str(), Some("😀"));
        assert_eq!(parse(r#""\ud83d""#), Err(ParseError::Syntax));
        assert_eq!(parse(r#""\ude00""#), Err(ParseError::Syntax));
        assert_eq!(parse(r#""\ud83d\u0041""#), Err(ParseError::Syntax));
    }

    #[test]
    fn rejeita_gramatica_invalida() {
        for text in [
            "",
            "{",
            "[1,]",
            "{\"a\":1,}",
            "01",
            "1.",
            "1e",
            "-",
            "+1",
            "tru",
            "\"a",
            "\"\t\"",
            "{ a:1}",
            "[1 2]",
            "\"\\x\"",
            "NaN",
            "{\"a\" 1}",
        ] {
            assert!(parse(text).is_err(), "{text:?}");
        }
        assert_eq!(parse("1 2"), Err(ParseError::Trailing));
        assert_eq!(parse("{} x"), Err(ParseError::Trailing));
    }

    #[test]
    fn rejeita_chave_duplicada_em_objeto_pequeno_e_grande() {
        assert_eq!(parse(r#"{"a":1,"a":2}"#), Err(ParseError::DuplicateKey));
        let mut text = String::from("{");
        for index in 0..100 {
            let _ = write!(text, "\"k{index}\":{index},");
        }
        text.push_str("\"k7\":0}");
        assert_eq!(parse(&text), Err(ParseError::DuplicateKey));
    }

    #[test]
    fn limita_profundidade() {
        let ok = "[".repeat(MAX_DEPTH) + &"]".repeat(MAX_DEPTH);
        assert!(parse(&ok).is_ok());
        let deep = "[".repeat(MAX_DEPTH + 1) + &"]".repeat(MAX_DEPTH + 1);
        assert_eq!(parse(&deep), Err(ParseError::Depth));
        let open = "{\"a\":".repeat(100_000);
        assert_eq!(parse(&open), Err(ParseError::Depth));
    }

    #[test]
    fn inteiro_fora_de_u64_nao_e_inteiro() {
        assert_eq!(
            parse("18446744073709551615").unwrap().as_u64(),
            Some(u64::MAX)
        );
        assert_eq!(parse("18446744073709551616").unwrap().as_u64(), None);
    }

    #[test]
    fn escritor_e_deterministico_e_escapa() {
        let out = Out::obj([
            ("a", Out::Int(1)),
            ("b", Out::Arr(vec![Out::str("x\"\u{1}"), Out::Bool(false)])),
            ("c", Out::Obj(Vec::new())),
            ("d", Out::Number("1.5".to_owned())),
        ]);
        let text = out.render();
        assert_eq!(
            text,
            "{\n  \"a\": 1,\n  \"b\": [\n    \"x\\\"\\u0001\",\n    false\n  ],\n  \"c\": {},\n  \"d\": 1.5\n}\n"
        );
        assert!(parse(&text).is_ok());
    }
}
