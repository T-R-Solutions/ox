//! Catálogo fechado do que pode ser executado e as mudanças de cada controle.

use std::fs;
use std::io::Write;
use std::path::Path;

use crate::pacote::Pacote;

pub const VALIDADOR: &str = "sdd/tools/validate.py";
/// Documento vivo que recebe o link inexistente do controle `link-quebrado`.
pub const DOCUMENTO: &str = "scripts/README.md";

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Item {
    /// Bytes atuais, sem mudança.
    Atual,
    /// `validate.py` trocado pela versão de `insumos/ac09/antes/`.
    ValidadorAnterior,
    /// Link para `ausente-<valor>.md` acrescentado a [`DOCUMENTO`].
    LinkQuebrado,
    /// Remoção do item da n-ésima linha de dados de `atestado-inputs-ausentes.tsv`.
    InputAusente(usize),
}

impl Item {
    #[must_use]
    pub fn interpretar(texto: &str, ausentes: usize) -> Option<Self> {
        match texto {
            "atual" => Some(Self::Atual),
            "validador-anterior" => Some(Self::ValidadorAnterior),
            "link-quebrado" => Some(Self::LinkQuebrado),
            _ => {
                let numero = texto.strip_prefix("input-ausente ")?;
                let n: usize = numero.parse().ok()?;
                (n.to_string() == numero && (1..=ausentes).contains(&n))
                    .then_some(Self::InputAusente(n))
            }
        }
    }

    #[must_use]
    pub fn nome(self) -> String {
        match self {
            Self::Atual => "atual".to_owned(),
            Self::ValidadorAnterior => "validador-anterior".to_owned(),
            Self::LinkQuebrado => "link-quebrado".to_owned(),
            Self::InputAusente(n) => format!("input-ausente {n}"),
        }
    }

    /// Aplica a mudança do controle à cópia descartável.
    ///
    /// # Errors
    /// Falha de escrita ou item do pacote ausente.
    pub fn aplicar(self, copia: &Path, pacote: &Pacote, valor: &str) -> Result<(), String> {
        let erro = |e: std::io::Error| format!("controle não aplicado: {}", e.kind());
        match self {
            Self::Atual => Ok(()),
            Self::ValidadorAnterior => {
                let origem = pacote.raiz.join("insumos/ac09/antes").join(VALIDADOR);
                let dados = fs::read(origem).map_err(erro)?;
                fs::write(copia.join(VALIDADOR), dados).map_err(erro)
            }
            Self::LinkQuebrado => {
                let mut arquivo = fs::OpenOptions::new()
                    .append(true)
                    .open(copia.join(DOCUMENTO))
                    .map_err(erro)?;
                writeln!(arquivo, "\n[controle](ausente-{valor}.md)").map_err(erro)
            }
            Self::InputAusente(n) => {
                let ausente = pacote.ausentes.get(n - 1).ok_or("linha inexistente")?;
                fs::remove_file(copia.join(&ausente.caminho)).map_err(erro)
            }
        }
    }
}
