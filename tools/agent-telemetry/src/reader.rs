//! Leitura incremental de JSONL com memória limitada por linha.
//!
//! Cada linha é entregue isoladamente; uma linha acima do limite é descartada sem ser
//! acumulada. Todos os bytes lidos alimentam o SHA-256 da fonte numa única passada.

use std::io::{self, BufRead, ErrorKind};

use crate::sha256::{self, Sha256};

/// Unidade entregue pelo leitor.
#[derive(Debug, PartialEq, Eq)]
pub enum Item {
    /// Linha completa (sem `\n` nem `\r` final). `terminated` é falso só na última
    /// linha de um arquivo que não termina em `\n`.
    Line {
        number: u64,
        bytes: Vec<u8>,
        terminated: bool,
    },
    /// Linha acima do limite: descartada, com o comprimento observado.
    Oversized { number: u64, length: u64 },
}

/// Identidade da fonte lida por inteiro.
#[derive(Debug, PartialEq, Eq)]
pub struct SourceIdentity {
    pub sha256: String,
    pub bytes: u64,
    pub lines: u64,
}

pub struct JsonlReader<R> {
    inner: R,
    max_line: usize,
    hasher: Sha256,
    bytes: u64,
    lines: u64,
    done: bool,
}

impl<R: BufRead> JsonlReader<R> {
    pub const fn new(inner: R, max_line: usize) -> Self {
        Self {
            inner,
            max_line,
            hasher: Sha256::new(),
            bytes: 0,
            lines: 0,
            done: false,
        }
    }

    /// Próxima linha, ou `None` no fim da fonte.
    pub fn next_item(&mut self) -> io::Result<Option<Item>> {
        if self.done {
            return Ok(None);
        }
        let mut line = Vec::new();
        let mut length: u64 = 0;
        let mut oversized = false;
        loop {
            let available = match self.inner.fill_buf() {
                Ok(available) => available,
                Err(e) if e.kind() == ErrorKind::Interrupted => continue,
                Err(e) => return Err(e),
            };
            if available.is_empty() {
                self.done = true;
                if length == 0 {
                    return Ok(None);
                }
                self.lines += 1;
                return Ok(Some(self.item(line, length, oversized, false)));
            }
            let newline = available.iter().position(|&b| b == b'\n');
            let chunk = &available[..newline.unwrap_or(available.len())];
            length += chunk.len() as u64;
            if !oversized {
                if line.len() + chunk.len() > self.max_line {
                    oversized = true;
                    line = Vec::new();
                } else {
                    line.extend_from_slice(chunk);
                }
            }
            let consumed = newline.map_or(available.len(), |p| p + 1);
            self.hasher.update(&available[..consumed]);
            self.bytes += consumed as u64;
            self.inner.consume(consumed);
            if newline.is_some() {
                self.lines += 1;
                return Ok(Some(self.item(line, length, oversized, true)));
            }
        }
    }

    fn item(&self, mut bytes: Vec<u8>, length: u64, oversized: bool, terminated: bool) -> Item {
        let number = self.lines;
        if oversized {
            return Item::Oversized { number, length };
        }
        if bytes.last() == Some(&b'\r') {
            bytes.pop();
        }
        Item::Line {
            number,
            bytes,
            terminated,
        }
    }

    /// Identidade da fonte; só é completa depois que `next_item` devolveu `None`.
    pub fn finish(self) -> SourceIdentity {
        SourceIdentity {
            sha256: sha256::hex(&self.hasher.finalize()),
            bytes: self.bytes,
            lines: self.lines,
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use std::io::BufReader;

    fn collect(data: &[u8], max_line: usize, capacity: usize) -> (Vec<Item>, SourceIdentity) {
        let mut reader = JsonlReader::new(BufReader::with_capacity(capacity, data), max_line);
        let mut items = Vec::new();
        while let Some(item) = reader.next_item().unwrap() {
            items.push(item);
        }
        (items, reader.finish())
    }

    fn line(number: u64, text: &str, terminated: bool) -> Item {
        Item::Line {
            number,
            bytes: text.as_bytes().to_vec(),
            terminated,
        }
    }

    #[test]
    fn separa_linhas_com_buffer_minimo_e_hash_da_fonte() {
        let data = b"{\"a\":1}\r\n\n{\"b\":2}";
        for capacity in [1, 2, 3, 64] {
            let (items, identity) = collect(data, 64, capacity);
            assert_eq!(
                items,
                vec![
                    line(1, "{\"a\":1}", true),
                    line(2, "", true),
                    line(3, "{\"b\":2}", false)
                ]
            );
            assert_eq!(identity.bytes, data.len() as u64);
            assert_eq!(identity.lines, 3);
            assert_eq!(identity.sha256, sha256::hex(&sha256::digest(data)));
        }
    }

    #[test]
    fn descarta_linha_excessiva_sem_perder_as_seguintes() {
        let mut data = vec![b'x'; 1000];
        data.extend_from_slice(b"\n{}\n");
        for capacity in [1, 7, 4096] {
            let (items, identity) = collect(&data, 10, capacity);
            assert_eq!(
                items,
                vec![
                    Item::Oversized {
                        number: 1,
                        length: 1000
                    },
                    line(2, "{}", true)
                ]
            );
            assert_eq!(identity.lines, 2);
        }
    }

    #[test]
    fn limite_exato_e_aceito() {
        let (items, _) = collect(b"0123456789\n", 10, 3);
        assert_eq!(items, vec![line(1, "0123456789", true)]);
    }

    #[test]
    fn fonte_vazia() {
        let (items, identity) = collect(b"", 10, 3);
        assert_eq!(items, Vec::new());
        assert_eq!(identity.lines, 0);
        assert_eq!(identity.bytes, 0);
    }
}
