//! Leitura do pacote original: o que o verificador tem e, portanto, o que pode ser citado.

use std::collections::{BTreeMap, BTreeSet};
use std::fs;
use std::path::{Path, PathBuf};

use crate::copia;

/// Suítes descobertas por `run-tests.py`.
const SUITES: [&str; 3] = ["tools/governance/tests", "sdd/tools/tests", "scripts/tests"];
pub const GITLEAKS: &str = "insumos/ac09/ferramentas/gitleaks";
const ATESTADO: &str = "insumos/ac09/atestado-inputs-ausentes.tsv";
const INDICE: &str = "REPRESENTACOES.tsv";

/// Item citado no atestado do pacote, cujo conteúdo não é entregue.
#[derive(Debug)]
pub struct Ausente {
    pub caminho: String,
}

#[derive(Debug)]
pub struct Pacote {
    pub raiz: PathBuf,
    /// Arquivos de `material/` com os bytes do original.
    pub iguais: Vec<String>,
    /// Arquivos de `material/` entregues como representação.
    pub representados: BTreeSet<String>,
    pub ausentes: Vec<Ausente>,
    modulos: BTreeMap<String, Modulo>,
}

#[derive(Debug, Default)]
struct Modulo {
    classes: BTreeSet<String>,
    metodos: BTreeSet<String>,
}

impl Pacote {
    /// # Errors
    /// Pacote incompleto ou ilegível.
    pub fn abrir(raiz: &Path) -> Result<Self, String> {
        let ler =
            |nome: &str| fs::read_to_string(raiz.join(nome)).map_err(|e| format!("{nome}: {e}"));
        let representados: BTreeSet<String> = ler(INDICE)?
            .lines()
            .filter_map(|l| l.split('\t').next()?.strip_prefix("material/"))
            .map(str::to_owned)
            .collect();
        let ausentes = ler(ATESTADO)?
            .lines()
            .skip(1)
            .filter_map(|l| l.split('\t').nth(2))
            .map(|c| {
                copia::permitido(c)
                    .then(|| Ausente {
                        caminho: c.to_owned(),
                    })
                    .ok_or("atestado com caminho vedado")
            })
            .collect::<Result<Vec<_>, _>>()?;
        let iguais = copia::arvore(&raiz.join("material"))?
            .into_iter()
            .filter(|c| !representados.contains(c))
            .collect();
        let mut modulos = BTreeMap::new();
        for suite in SUITES {
            for nome in copia::arvore(&raiz.join("material").join(suite))? {
                let Some(modulo) = nome.strip_suffix(".py") else {
                    continue;
                };
                let texto = ler(&format!("material/{suite}/{nome}"))?;
                modulos.insert(modulo.replace('/', "."), simbolos(&texto));
            }
        }
        Ok(Self {
            raiz: raiz.to_path_buf(),
            iguais,
            representados,
            ausentes,
            modulos,
        })
    }

    /// Verdadeiro se `modulo.Classe.metodo` está escrito nos testes entregues no pacote.
    #[must_use]
    pub fn conhece_teste(&self, id: &str) -> bool {
        let mut partes = id.rsplitn(3, '.');
        let (Some(metodo), Some(classe), Some(modulo)) =
            (partes.next(), partes.next(), partes.next())
        else {
            return false;
        };
        let classe_do_modulo = self
            .modulos
            .get(modulo)
            .is_some_and(|m| m.classes.contains(classe));
        // O método pode vir de uma classe-base escrita em outro módulo das mesmas suítes.
        classe_do_modulo && self.modulos.values().any(|m| m.metodos.contains(metodo))
    }
}

fn simbolos(texto: &str) -> Modulo {
    let nome = |linha: &str, prefixo: &str| {
        let resto = linha.trim_start().strip_prefix(prefixo)?;
        let fim = resto.find(|c: char| !(c.is_ascii_alphanumeric() || c == '_'))?;
        (fim > 0).then(|| resto[..fim].to_owned())
    };
    let mut modulo = Modulo::default();
    for linha in texto.lines() {
        modulo.classes.extend(nome(linha, "class "));
        modulo
            .metodos
            .extend(nome(linha, "def ").filter(|m| m.starts_with("test")));
    }
    modulo
}
