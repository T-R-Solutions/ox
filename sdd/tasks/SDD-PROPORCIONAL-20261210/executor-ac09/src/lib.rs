//! Executor local do AC-09 (decisão D-15 de SDD-PROPORCIONAL-20261210, só na rodada 12).
//!
//! Roda `check-ox.py` e `run-tests.py --group all` numa cópia isolada do repositório, a
//! pedido do verificador, e devolve só códigos de saída, totais, estados de testes que o
//! pacote já contém e hashes ligados ao valor escolhido por ele. O pedido não aceita
//! comando, caminho nem código.
//!
//! Limite: roda na mesma máquina e com o mesmo usuário de quem montou o pacote. Hashes e
//! valores imprevisíveis detectam bytes trocados e respostas preparadas antes do pedido;
//! não provam que o programa em execução é este.
#![forbid(unsafe_code)]

pub mod catalogo;
pub mod copia;
pub mod isolamento;
pub mod pacote;
pub mod pedido;
pub mod resultado;
pub mod servico;
mod sha256;
pub mod sonda;

use std::collections::BTreeMap;
use std::ffi::OsString;
use std::path::PathBuf;

/// Identificação do formato de pedidos e respostas.
pub const FORMATO: &str = "ox-executor-ac09/1";

const USO: &str = "\
uso: executor-ac09 servir --origem <checkout> --lista <arquivo NUL> --pacote <pacote original>
                          --troca <dir> --privado <dir novo> --isca <arquivo>
     executor-ac09 sonda <caminho>...
";

/// SHA-256 hexadecimal de um buffer.
#[must_use]
pub fn sha256_hex(data: &[u8]) -> String {
    sha256::hex(&sha256::digest(data))
}

/// Hash ligado ao valor do verificador: sha256 dos 64 caracteres do valor seguidos dos dados.
#[must_use]
pub fn ligado(valor: &str, data: &[u8]) -> String {
    let mut hasher = sha256::Sha256::new();
    hasher.update(valor.as_bytes());
    hasher.update(data);
    sha256::hex(&hasher.finalize())
}

/// Interpreta os argumentos e executa o subcomando.
///
/// # Errors
/// Uso inválido ou falha de preparação; nunca por causa do conteúdo de um pedido.
pub fn run(args: &[OsString]) -> Result<String, String> {
    match args.first().and_then(|a| a.to_str()) {
        Some("servir") => servico::servir(&opcoes(&args[1..])?),
        Some("sonda") => Ok(sonda::relatar(&args[1..])),
        Some("--help" | "-h") => Ok(USO.to_owned()),
        _ => Err(USO.to_owned()),
    }
}

fn opcoes(args: &[OsString]) -> Result<servico::Opcoes, String> {
    const NOMES: [&str; 6] = [
        "--origem",
        "--lista",
        "--pacote",
        "--troca",
        "--privado",
        "--isca",
    ];
    let (pares, resto) = args.as_chunks::<2>();
    if !resto.is_empty() {
        return Err(USO.to_owned());
    }
    let mut valores: BTreeMap<&str, PathBuf> = BTreeMap::new();
    for [nome, valor] in pares {
        let nome = NOMES
            .into_iter()
            .find(|n| Some(*n) == nome.to_str())
            .ok_or_else(|| USO.to_owned())?;
        let caminho = PathBuf::from(valor);
        if !caminho.is_absolute() || valores.insert(nome, caminho).is_some() {
            return Err(format!("{nome}: exige um único caminho absoluto"));
        }
    }
    let mut tirar = |nome: &str| valores.remove(nome).ok_or_else(|| format!("falta {nome}"));
    Ok(servico::Opcoes {
        origem: tirar("--origem")?,
        lista: tirar("--lista")?,
        pacote: tirar("--pacote")?,
        troca: tirar("--troca")?,
        privado: tirar("--privado")?,
        isca: tirar("--isca")?,
    })
}
