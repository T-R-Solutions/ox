//! Interface dos adaptadores e utilidades comuns de leitura de campos.

use std::collections::HashMap;
use std::collections::hash_map::Entry;

use crate::json::Value;
use crate::model::{Ctx, Facts, Metric, label};

/// Adaptador de um formato: observa registros já validados como objetos com `type`.
pub trait Adapter {
    fn observe(&mut self, ctx: &mut Ctx, line: u64, kind: &str, record: &Value, digest: &[u8; 32]);
    fn finish(self: Box<Self>, ctx: &mut Ctx) -> Facts;
}

/// Resultado da conferência de identidade de um evento.
#[derive(Debug, PartialEq, Eq)]
pub enum Dedup {
    New,
    Duplicate,
    Conflict,
}

/// Identidades já vistas, com o SHA-256 dos bytes do registro.
#[derive(Debug, Default)]
pub struct Seen {
    map: HashMap<String, [u8; 32]>,
}

impl Seen {
    pub fn check(&mut self, key: String, digest: &[u8; 32]) -> Dedup {
        match self.map.entry(key) {
            Entry::Vacant(slot) => {
                slot.insert(*digest);
                Dedup::New
            }
            Entry::Occupied(slot) if slot.get() == digest => Dedup::Duplicate,
            Entry::Occupied(_) => Dedup::Conflict,
        }
    }
}

/// Aplica a deduplicação e registra duplicata ou conflito. `true` = registro novo.
pub fn admit(ctx: &mut Ctx, seen: &mut Seen, line: u64, key: String, digest: &[u8; 32]) -> bool {
    match seen.check(key, digest) {
        Dedup::New => true,
        Dedup::Duplicate => {
            ctx.duplicates += 1;
            ctx.diagnose(
                line,
                "evento-duplicado",
                "réplica idêntica de evento já contado; ignorada",
            );
            false
        }
        Dedup::Conflict => {
            ctx.conflict(
                line,
                "evento-conflitante",
                "mesma identidade com conteúdo diferente; mantido o primeiro",
            );
            false
        }
    }
}

/// Campo inteiro não negativo opcional. Ausente ou `null` → `None`; outro tipo →
/// registro incompleto e `None`.
pub fn uint(ctx: &mut Ctx, line: u64, object: &Value, key: &'static str) -> Option<u64> {
    match object.get(key) {
        None | Some(Value::Null) => None,
        Some(value) => {
            let parsed = value.as_u64();
            if parsed.is_none() {
                ctx.incomplete(
                    line,
                    "campo-invalido",
                    format!("{key}: inteiro não negativo esperado"),
                );
            }
            parsed
        }
    }
}

/// Rótulo seguro de um campo de texto; inválido → registro incompleto.
pub fn text(ctx: &mut Ctx, line: u64, object: &Value, key: &'static str) -> Option<String> {
    let raw = object.get(key)?.as_str();
    let safe = raw.and_then(label);
    if safe.is_none() {
        ctx.incomplete(
            line,
            "rotulo-invalido",
            format!("{key}: texto ausente ou fora do alfabeto seguro"),
        );
    }
    safe
}

/// Contagem observada; indisponível quando a fonte não teve registros válidos.
pub fn count(ctx: &Ctx, value: u64, source: &str) -> Metric<u64> {
    if ctx.parsed == 0 {
        Metric::unavailable("fonte sem registros válidos")
    } else {
        Metric::available(value, source)
    }
}
