//! Modelo comum: métrica com proveniência ou indisponibilidade explícita, contadores de
//! registros, diagnósticos limitados e fatos extraídos por um adaptador.

use std::collections::BTreeMap;

use crate::json::Out;

/// Métrica observada com origem, ou indisponível com causa. Nunca zero por omissão.
#[derive(Debug, Clone, PartialEq, Eq)]
pub enum Metric<T> {
    Available { value: T, source: String },
    Unavailable { cause: String },
}

impl<T> Metric<T> {
    pub fn available(value: T, source: impl Into<String>) -> Self {
        Self::Available {
            value,
            source: source.into(),
        }
    }

    pub fn unavailable(cause: impl Into<String>) -> Self {
        Self::Unavailable {
            cause: cause.into(),
        }
    }

    pub const fn value(&self) -> Option<&T> {
        match self {
            Self::Available { value, .. } => Some(value),
            Self::Unavailable { .. } => None,
        }
    }

    pub fn render(&self, value_out: impl Fn(&T) -> Out) -> Out {
        match self {
            Self::Available { value, source } => Out::obj([
                ("estado", Out::str("AVAILABLE")),
                ("valor", value_out(value)),
                ("origem", Out::str(source.as_str())),
            ]),
            Self::Unavailable { cause } => Out::obj([
                ("estado", Out::str("UNAVAILABLE")),
                ("causa", Out::str(cause.as_str())),
            ]),
        }
    }
}

impl Metric<u64> {
    pub fn out(&self) -> Out {
        self.render(|v| Out::Int(*v))
    }
}

impl Metric<String> {
    pub fn out(&self) -> Out {
        self.render(|v| Out::str(v.as_str()))
    }
}

impl Metric<Vec<String>> {
    pub fn out(&self) -> Out {
        self.render(|v| Out::Arr(v.iter().map(|s| Out::str(s.as_str())).collect()))
    }
}

/// Soma com overflow explícito.
pub fn add(a: &Metric<u64>, b: &Metric<u64>, source: &str) -> Metric<u64> {
    match (a.value(), b.value()) {
        (Some(x), Some(y)) => x.checked_add(*y).map_or_else(
            || Metric::unavailable("overflow na soma"),
            |sum| Metric::available(sum, source),
        ),
        _ => Metric::unavailable(format!("parcela indisponível em: {source}")),
    }
}

/// Conjunto ordenado de rótulos como métrica; vazio é indisponível.
pub fn labels(
    set: &std::collections::BTreeSet<String>,
    source: &str,
    cause: &str,
) -> Metric<Vec<String>> {
    if set.is_empty() {
        Metric::unavailable(cause)
    } else {
        Metric::available(set.iter().cloned().collect(), source)
    }
}

/// Rótulo de dado externo (modelo, versão, sessão, ferramenta): só caracteres seguros
/// e até 128 bytes, para não reproduzir conteúdo bruto na saída.
pub fn label(text: &str) -> Option<String> {
    let safe = !text.is_empty()
        && text.len() <= 128
        && text
            .bytes()
            .all(|b| b.is_ascii_alphanumeric() || b"._:/@+-<>[]".contains(&b));
    safe.then(|| text.to_owned())
}

/// Máximo de diagnósticos listados; os demais só são contados.
pub const MAX_DIAGNOSTICS: usize = 200;
/// Máximo de tipos distintos listados em `por_tipo`.
const MAX_TYPES: usize = 64;

#[derive(Debug, Clone, PartialEq, Eq, PartialOrd, Ord)]
pub struct Diagnostic {
    pub line: u64,
    pub code: &'static str,
    pub detail: String,
}

/// Contadores de registros e diagnósticos de uma fonte.
#[derive(Debug, Default)]
pub struct Ctx {
    pub parsed: u64,
    pub blank: u64,
    pub invalid_json: u64,
    pub oversized: u64,
    pub truncated: u64,
    pub duplicates: u64,
    pub conflicts: u64,
    pub incomplete: u64,
    pub ignored: u64,
    pub by_type: BTreeMap<String, u64>,
    diagnostics: Vec<Diagnostic>,
    omitted: u64,
}

impl Ctx {
    pub fn diagnose(&mut self, line: u64, code: &'static str, detail: impl Into<String>) {
        if self.diagnostics.len() < MAX_DIAGNOSTICS {
            self.diagnostics.push(Diagnostic {
                line,
                code,
                detail: detail.into(),
            });
        } else {
            self.omitted += 1;
        }
    }

    pub fn incomplete(&mut self, line: u64, code: &'static str, detail: impl Into<String>) {
        self.incomplete += 1;
        self.diagnose(line, code, detail);
    }

    pub fn conflict(&mut self, line: u64, code: &'static str, detail: impl Into<String>) {
        self.conflicts += 1;
        self.diagnose(line, code, detail);
    }

    pub fn note_type(&mut self, kind: &str) {
        let key = label(kind).unwrap_or_else(|| "<invalido>".to_owned());
        if self.by_type.contains_key(&key) || self.by_type.len() < MAX_TYPES {
            *self.by_type.entry(key).or_default() += 1;
        } else {
            *self.by_type.entry("<outros>".to_owned()).or_default() += 1;
        }
    }

    /// Problemas que comprometem a contagem (duplicatas neutralizadas não entram).
    pub const fn degraded(&self) -> bool {
        self.invalid_json + self.oversized + self.truncated + self.conflicts + self.incomplete > 0
    }

    pub fn diagnostics_out(&self) -> (Out, u64) {
        let mut sorted = self.diagnostics.clone();
        sorted.sort();
        let items = sorted
            .into_iter()
            .map(|d| {
                Out::obj([
                    ("linha", Out::Int(d.line)),
                    ("codigo", Out::str(d.code)),
                    ("detalhe", Out::Str(d.detail)),
                ])
            })
            .collect();
        (Out::Arr(items), self.omitted)
    }
}

/// Valor nativo de um fornecedor: inteiro ou lexema numérico preservado.
#[derive(Debug, Clone, PartialEq, Eq)]
pub enum Native {
    Int(u64),
    Lexeme(String),
}

/// Categorias normalizadas, sem dupla contagem (`total = entrada_total + saida_total`).
#[derive(Debug, Clone)]
pub struct Tokens {
    pub input_total: Metric<u64>,
    pub input_uncached: Metric<u64>,
    pub cache_read: Metric<u64>,
    pub cache_write: Metric<u64>,
    pub output_total: Metric<u64>,
    pub reasoning: Metric<u64>,
    pub total: Metric<u64>,
}

impl Tokens {
    pub fn unavailable(cause: &str) -> Self {
        Self {
            input_total: Metric::unavailable(cause),
            input_uncached: Metric::unavailable(cause),
            cache_read: Metric::unavailable(cause),
            cache_write: Metric::unavailable(cause),
            output_total: Metric::unavailable(cause),
            reasoning: Metric::unavailable(cause),
            total: Metric::unavailable(cause),
        }
    }

    /// Nome de saída e métrica, na ordem do esquema.
    pub const fn fields(&self) -> [(&'static str, &Metric<u64>); 7] {
        [
            ("entrada_total", &self.input_total),
            ("entrada_sem_cache", &self.input_uncached),
            ("cache_leitura", &self.cache_read),
            ("cache_escrita", &self.cache_write),
            ("saida_total", &self.output_total),
            ("raciocinio", &self.reasoning),
            ("total", &self.total),
        ]
    }
}

/// Fatos extraídos de uma fonte por um adaptador, antes dos valores declarados.
#[derive(Debug, Clone)]
pub struct Facts {
    pub agent: &'static str,
    pub contract: &'static str,
    pub versions: Metric<Vec<String>>,
    pub models: Metric<Vec<String>>,
    pub sessions: Metric<Vec<String>>,
    pub vendor_duration_ms: Metric<u64>,
    pub vendor_api_duration_ms: Metric<u64>,
    pub native_contract: &'static str,
    pub native: Vec<(String, Metric<Native>)>,
    pub tokens: Tokens,
    pub external_turns: Metric<u64>,
    pub internal_requests: Metric<u64>,
    pub tool_calls: Metric<u64>,
    pub tools_by_kind: BTreeMap<String, u64>,
    pub compactions: Metric<u64>,
    pub context_peak: Metric<u64>,
    pub context_window: Metric<u64>,
    pub outcome: Metric<String>,
    pub interventions: Metric<u64>,
}

impl Facts {
    pub fn native_out(&self) -> Out {
        Out::Obj(
            self.native
                .iter()
                .map(|(name, metric)| {
                    let out = metric.render(|v| match v {
                        Native::Int(n) => Out::Int(*n),
                        Native::Lexeme(lexeme) => Out::Number(lexeme.clone()),
                    });
                    (name.clone(), out)
                })
                .collect(),
        )
    }
}

/// Acumulador de um campo inteiro somado entre requisições ou turnos: indisponível se
/// algum registro contribuinte não trouxe o campo.
#[derive(Debug, Default, Clone, Copy)]
pub struct Sum {
    pub total: u64,
    pub present: u64,
    pub missing: u64,
    pub overflow: bool,
}

impl Sum {
    pub const fn push(&mut self, value: Option<u64>) {
        match value {
            Some(v) => {
                self.present += 1;
                match self.total.checked_add(v) {
                    Some(total) => self.total = total,
                    None => self.overflow = true,
                }
            }
            None => self.missing += 1,
        }
    }

    pub fn metric(&self, source: &str) -> Metric<u64> {
        if self.overflow {
            Metric::unavailable("overflow na soma")
        } else if self.missing > 0 {
            Metric::unavailable(format!(
                "campo ausente em {} de {} registros contribuintes ({source})",
                self.missing,
                self.missing + self.present
            ))
        } else if self.present == 0 {
            Metric::unavailable(format!("nenhum registro contribuinte ({source})"))
        } else {
            Metric::available(self.total, source)
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn soma_com_campo_ausente_e_indisponivel_nunca_zero() {
        let mut sum = Sum::default();
        assert!(matches!(sum.metric("x"), Metric::Unavailable { .. }));
        sum.push(Some(3));
        sum.push(Some(4));
        assert_eq!(sum.metric("x").value(), Some(&7));
        sum.push(None);
        assert!(matches!(sum.metric("x"), Metric::Unavailable { .. }));
        let mut big = Sum::default();
        big.push(Some(u64::MAX));
        big.push(Some(1));
        assert!(matches!(big.metric("x"), Metric::Unavailable { .. }));
    }

    #[test]
    fn soma_de_metricas_propaga_indisponibilidade() {
        let a = Metric::available(2_u64, "a");
        let b = Metric::available(3_u64, "b");
        assert_eq!(add(&a, &b, "a+b").value(), Some(&5));
        assert!(add(&a, &Metric::unavailable("x"), "a+b").value().is_none());
        assert!(
            add(&Metric::available(u64::MAX, "a"), &b, "a+b")
                .value()
                .is_none()
        );
    }

    #[test]
    fn rotulos_seguros() {
        assert_eq!(label("claude-opus-5-5").as_deref(), Some("claude-opus-5-5"));
        assert_eq!(label("<synthetic>").as_deref(), Some("<synthetic>"));
        assert_eq!(label("mcp__srv__tool").as_deref(), Some("mcp__srv__tool"));
        assert_eq!(label(""), None);
        assert_eq!(label("com espaço"), None);
        assert_eq!(label("a\"b"), None);
        assert_eq!(label(&"a".repeat(129)), None);
    }

    #[test]
    fn diagnosticos_limitados_e_ordenados() {
        let mut ctx = Ctx::default();
        for line in (0..=MAX_DIAGNOSTICS as u64).rev() {
            ctx.incomplete(line, "x", "y");
        }
        let (out, omitted) = ctx.diagnostics_out();
        assert_eq!(omitted, 1);
        let Out::Arr(items) = out else { panic!() };
        assert_eq!(items.len(), MAX_DIAGNOSTICS);
        assert!(ctx.degraded());
    }

    #[test]
    fn tipos_distintos_limitados() {
        let mut ctx = Ctx::default();
        for index in 0..100 {
            ctx.note_type(&format!("t{index}"));
        }
        ctx.note_type("com espaço");
        assert_eq!(ctx.by_type.len(), MAX_TYPES + 1);
        assert_eq!(ctx.by_type.get("<outros>"), Some(&37));
    }
}
