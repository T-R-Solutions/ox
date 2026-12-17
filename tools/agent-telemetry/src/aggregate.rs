//! Agregação de resumos `ox-agent-telemetry/1` entre rodadas, sem dupla contagem.
//!
//! Réplica exata (mesma fonte e identidade) é excluída. Mesma identidade com fontes
//! diferentes é conflito e degrada o resultado. Soma de métrica indisponível em parte
//! das rodadas é PARTIAL, nunca completada com zero.

use std::collections::{BTreeMap, BTreeSet};

use crate::json::{Out, Value};
use crate::model::Ctx;
use crate::sha256;

pub const SCHEMA: &str = "ox-agent-telemetry-agregado/1";

/// Métricas somadas: (nome de saída, caminho no resumo).
const SUMMED: [(&str, &[&str]); 13] = [
    ("entrada_total", &["tokens", "normalizado", "entrada_total"]),
    (
        "entrada_sem_cache",
        &["tokens", "normalizado", "entrada_sem_cache"],
    ),
    ("cache_leitura", &["tokens", "normalizado", "cache_leitura"]),
    ("cache_escrita", &["tokens", "normalizado", "cache_escrita"]),
    ("saida_total", &["tokens", "normalizado", "saida_total"]),
    ("raciocinio", &["tokens", "normalizado", "raciocinio"]),
    ("total", &["tokens", "normalizado", "total"]),
    ("turnos_externos", &["atividade", "turnos_externos"]),
    (
        "requisicoes_internas",
        &["atividade", "requisicoes_internas"],
    ),
    (
        "chamadas_ferramentas",
        &["atividade", "chamadas_ferramentas"],
    ),
    ("compactacoes", &["atividade", "compactacoes"]),
    ("intervencoes_humanas", &["intervencoes_humanas"]),
    ("duracao_ms", &["tempo", "duracao_ms"]),
];
/// Métricas agregadas pelo máximo.
const MAXED: [(&str, &[&str]); 1] = [(
    "pico_contexto_tokens",
    &["atividade", "pico_contexto_tokens"],
)];

/// Resumo carregado.
struct Summary {
    file_sha256: String,
    source_sha256: String,
    agent: String,
    task: String,
    role: String,
    round: String,
    degraded: bool,
    metrics: Vec<Option<u64>>,
}

/// Leitura de uma métrica de resumo.
enum Reading {
    Available(u64),
    Unavailable,
}

/// `None` = métrica malformada.
fn metric(summary: &Value, path: &[&str]) -> Option<Reading> {
    let node = summary.path(path)?;
    match node.get("estado")?.as_str()? {
        "AVAILABLE" => Some(Reading::Available(node.get("valor")?.as_u64()?)),
        "UNAVAILABLE" => Some(Reading::Unavailable),
        _ => None,
    }
}

/// Identidade textual: valor declarado ou `UNAVAILABLE`.
fn identity(summary: &Value, key: &str) -> Option<String> {
    let node = summary.path(&["identidade", key])?;
    match node.get("estado")?.as_str()? {
        "AVAILABLE" => {
            let value = node.get("valor")?;
            value
                .as_str()
                .map(str::to_owned)
                .or_else(|| value.as_u64().map(|n| n.to_string()))
        }
        "UNAVAILABLE" => Some("UNAVAILABLE".to_owned()),
        _ => None,
    }
}

fn load(bytes: &[u8]) -> Result<Summary, &'static str> {
    let text = std::str::from_utf8(bytes).map_err(|_| "resumo não é UTF-8")?;
    let summary = crate::json::parse(text).map_err(|_| "resumo não é JSON válido")?;
    if summary.get("esquema").and_then(Value::as_str) != Some(crate::SCHEMA) {
        return Err("esquema diferente de ox-agent-telemetry/1");
    }
    let source_sha256 = summary
        .path(&["fonte", "sha256"])
        .and_then(Value::as_str)
        .filter(|s| sha256::is_hex_digest(s))
        .ok_or("fonte.sha256 ausente ou malformado")?
        .to_owned();
    let degraded = match summary.get("estado").and_then(Value::as_str) {
        Some("ok") => false,
        Some("degradado") => true,
        _ => return Err("estado ausente ou desconhecido"),
    };
    let agent = summary
        .path(&["identidade", "agente"])
        .and_then(Value::as_str)
        .ok_or("identidade.agente ausente")?
        .to_owned();
    let field = |key| identity(&summary, key).ok_or("identidade malformada");
    let mut metrics = Vec::new();
    for (_, path) in SUMMED.iter().chain(MAXED.iter()) {
        metrics.push(match metric(&summary, path).ok_or("métrica malformada")? {
            Reading::Available(value) => Some(value),
            Reading::Unavailable => None,
        });
    }
    Ok(Summary {
        file_sha256: sha256::hex(&sha256::digest(bytes)),
        source_sha256,
        agent,
        task: field("tarefa")?,
        role: field("papel")?,
        round: field("rodada")?,
        degraded,
        metrics,
    })
}

fn summed(values: &[Option<u64>]) -> Out {
    let total = values.len() as u64;
    let known: Vec<u64> = values.iter().flatten().copied().collect();
    let Some(sum) = known.iter().try_fold(0_u64, |acc, v| acc.checked_add(*v)) else {
        return Out::obj([
            ("estado", Out::str("UNAVAILABLE")),
            ("causa", Out::str("overflow na soma")),
        ]);
    };
    match known.len() as u64 {
        0 => Out::obj([
            ("estado", Out::str("UNAVAILABLE")),
            ("causa", Out::str("indisponível em todas as rodadas")),
        ]),
        k if k == total => Out::obj([
            ("estado", Out::str("AVAILABLE")),
            ("valor", Out::Int(sum)),
            ("rodadas", Out::Int(total)),
        ]),
        k => Out::obj([
            ("estado", Out::str("PARTIAL")),
            ("valor_conhecido", Out::Int(sum)),
            ("rodadas_conhecidas", Out::Int(k)),
            ("rodadas", Out::Int(total)),
            (
                "causa",
                Out::Str(format!(
                    "indisponível em {} rodada(s); não somado como zero",
                    total - k
                )),
            ),
        ]),
    }
}

fn maxed(values: &[Option<u64>]) -> Out {
    let total = values.len() as u64;
    let known: Vec<u64> = values.iter().flatten().copied().collect();
    match (known.iter().max(), known.len() as u64) {
        (None, _) => Out::obj([
            ("estado", Out::str("UNAVAILABLE")),
            ("causa", Out::str("indisponível em todas as rodadas")),
        ]),
        (Some(max), k) if k == total => Out::obj([
            ("estado", Out::str("AVAILABLE")),
            ("valor", Out::Int(*max)),
            ("rodadas", Out::Int(total)),
        ]),
        (Some(max), k) => Out::obj([
            ("estado", Out::str("PARTIAL")),
            ("valor_conhecido", Out::Int(*max)),
            ("rodadas_conhecidas", Out::Int(k)),
            ("rodadas", Out::Int(total)),
            (
                "causa",
                Out::Str(format!("indisponível em {} rodada(s)", total - k)),
            ),
        ]),
    }
}

/// (tarefa, papel, rodada, agente).
type Identity = (String, String, String, String);

impl Summary {
    fn identity(&self) -> Identity {
        (
            self.task.clone(),
            self.role.clone(),
            self.round.clone(),
            self.agent.clone(),
        )
    }

    fn order(&self) -> (Identity, &str, &str) {
        (self.identity(), &self.source_sha256, &self.file_sha256)
    }

    fn out(&self, counted: bool) -> Out {
        Out::obj([
            ("arquivo_sha256", Out::str(self.file_sha256.as_str())),
            ("fonte_sha256", Out::str(self.source_sha256.as_str())),
            ("agente", Out::str(self.agent.as_str())),
            ("tarefa", Out::str(self.task.as_str())),
            ("papel", Out::str(self.role.as_str())),
            ("rodada", Out::str(self.round.as_str())),
            (
                "estado",
                Out::str(if self.degraded { "degradado" } else { "ok" }),
            ),
            ("contado", Out::Bool(counted)),
        ])
    }
}

/// Decide se o resumo entra na soma: réplica exata é excluída; mesma identidade
/// declarada com outra fonte é conflito; resumo degradado degrada o agregado.
fn admit(
    ctx: &mut Ctx,
    seen: &mut BTreeMap<Identity, String>,
    exact: &mut BTreeSet<(Identity, String)>,
    round: &Summary,
) -> bool {
    let identity = round.identity();
    if !exact.insert((identity.clone(), round.source_sha256.clone())) {
        ctx.duplicates += 1;
        ctx.diagnose(
            0,
            "resumo-duplicado",
            format!("fonte {} já contada; excluída", round.source_sha256),
        );
        return false;
    }
    let declared = [&identity.0, &identity.1, &identity.2]
        .iter()
        .all(|v| v.as_str() != "UNAVAILABLE");
    if declared
        && let Some(other) = seen.get(&identity)
        && *other != round.source_sha256
    {
        ctx.conflict(
            0,
            "rodada-com-fontes-diferentes",
            format!(
                "tarefa {} papel {} rodada {} agente {}: fontes distintas",
                identity.0, identity.1, identity.2, identity.3
            ),
        );
    }
    seen.entry(identity)
        .or_insert_with(|| round.source_sha256.clone());
    if round.degraded {
        ctx.incomplete(
            0,
            "resumo-degradado",
            format!("fonte {} com estado degradado", round.source_sha256),
        );
    }
    true
}

/// Agrega resumos já lidos. `Err` = resumo inválido (erro de uso, exit 2).
pub fn aggregate(files: &[Vec<u8>]) -> Result<(Out, bool), String> {
    let mut rounds = Vec::new();
    for (index, bytes) in files.iter().enumerate() {
        rounds.push(load(bytes).map_err(|e| format!("resumo {}: {e}", index + 1))?);
    }
    rounds.sort_by(|a, b| a.order().cmp(&b.order()));
    let mut ctx = Ctx::default();
    let mut seen: BTreeMap<Identity, String> = BTreeMap::new();
    let mut exact: BTreeSet<(Identity, String)> = BTreeSet::new();
    let mut counted = Vec::new();
    let mut listed = Vec::new();
    for round in &rounds {
        let count = admit(&mut ctx, &mut seen, &mut exact, round);
        if count {
            counted.push(round);
        }
        listed.push(round.out(count));
    }
    let column =
        |index: usize| -> Vec<Option<u64>> { counted.iter().map(|r| r.metrics[index]).collect() };
    let totals = SUMMED
        .iter()
        .enumerate()
        .map(|(index, (name, _))| ((*name).to_owned(), summed(&column(index))))
        .collect();
    let maxima = MAXED
        .iter()
        .enumerate()
        .map(|(index, (name, _))| ((*name).to_owned(), maxed(&column(SUMMED.len() + index))))
        .collect();
    let agents: BTreeSet<&str> = counted.iter().map(|r| r.agent.as_str()).collect();
    let degraded = ctx.degraded();
    let (diagnostics, omitted) = ctx.diagnostics_out();
    let out = Out::obj([
        ("esquema", Out::str(SCHEMA)),
        (
            "estado",
            Out::str(if degraded { "degradado" } else { "ok" }),
        ),
        (
            "agentes",
            Out::Arr(agents.iter().map(|a| Out::str(*a)).collect()),
        ),
        ("resumos", Out::Arr(listed)),
        ("totais", Out::Obj(totals)),
        ("maximos", Out::Obj(maxima)),
        ("diagnosticos", diagnostics),
        ("diagnosticos_omitidos", Out::Int(omitted)),
    ]);
    Ok((out, degraded))
}
