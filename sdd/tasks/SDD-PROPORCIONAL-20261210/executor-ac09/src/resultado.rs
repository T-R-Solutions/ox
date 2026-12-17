//! Leitura das saídas dos dois comandos, reduzida a totais e estados por teste.

use std::collections::BTreeMap;

#[derive(Clone, Copy, Debug, PartialEq, Eq, PartialOrd, Ord)]
pub enum Estado {
    Ok,
    Ignorado,
    Falha,
    Erro,
}

impl Estado {
    #[must_use]
    pub const fn as_str(self) -> &'static str {
        match self {
            Self::Ok => "ok",
            Self::Ignorado => "ignorado",
            Self::Falha => "falha",
            Self::Erro => "erro",
        }
    }
}

/// Totais gravados por `run-tests.py --timings` e estado de cada teste.
#[derive(Debug, Default, PartialEq, Eq)]
pub struct Suites {
    pub executados: u64,
    pub falhas: u64,
    pub erros: u64,
    pub ignorados: u64,
    pub testes: BTreeMap<String, Estado>,
}

/// Linhas `FAIL:` de `check-ox.py`.
pub fn falhas_check_ox(stdout: &str) -> impl Iterator<Item = &str> {
    stdout.lines().filter(|l| l.starts_with("FAIL:"))
}

/// Junta o JSON de tempos (quais testes rodaram) ao relatório do `unittest` (estado de cada um).
#[must_use]
pub fn suites(tempos: &str, stderr: &str) -> Option<Suites> {
    let numero = |chave: &str| -> Option<u64> {
        tempos
            .lines()
            .find_map(|l| l.trim().strip_prefix(&format!("\"{chave}\": ")))
            .and_then(|v| v.trim_end_matches(',').parse().ok())
    };
    let mut testes: BTreeMap<String, Estado> = tempos
        .lines()
        .filter_map(|l| l.trim().strip_prefix("\"test\": \"")?.strip_suffix("\","))
        .map(|id| (id.to_owned(), Estado::Ok))
        .collect();
    for (id, estado) in estados(stderr) {
        let atual = testes.entry(id).or_insert(estado);
        *atual = (*atual).max(estado);
    }
    Some(Suites {
        executados: numero("executed")?,
        falhas: numero("failures")?,
        erros: numero("errors")?,
        ignorados: numero("skipped")?,
        testes,
    })
}

/// Cabeçalhos do relatório: `FAIL: nome (id)` logo após a linha de 70 `=`, e os ignorados.
fn estados(stderr: &str) -> Vec<(String, Estado)> {
    let separador = "=".repeat(70);
    let mut anterior = "";
    let mut achados = Vec::new();
    for linha in stderr.lines() {
        if anterior == separador {
            let estado = match linha.split(": ").next() {
                Some("FAIL") => Some(Estado::Falha),
                Some("ERROR") => Some(Estado::Erro),
                _ => None,
            };
            achados.extend(estado.and_then(|e| Some((id(linha)?, e))));
        } else if let Some((antes, _)) = linha.split_once(" ... skipped ") {
            // Com docstring, o unittest escreve o id na linha anterior.
            let achado = id(antes).or_else(|| id(anterior));
            achados.extend(achado.map(|i| (i, Estado::Ignorado)));
        }
        anterior = linha;
    }
    achados
}

fn id(linha: &str) -> Option<String> {
    let (_, resto) = linha.split_once(" (")?;
    let (id, _) = resto.split_once(')')?;
    let aceito = id.contains('.')
        && id
            .chars()
            .all(|c| c.is_ascii_alphanumeric() || c == '_' || c == '.');
    aceito.then(|| id.to_owned())
}
