//! Pedido do verificador: formato fechado, sem comando, caminho nem código.

use std::fs::{self, OpenOptions};
use std::io::Read;
use std::os::unix::fs::OpenOptionsExt;
use std::path::Path;

use crate::FORMATO;
use crate::catalogo::Item;
use crate::sha256::is_hex_digest;

pub const MAX_BYTES: u64 = 2048;
pub const MAX_ITENS: usize = 6;
/// `O_NOFOLLOW | O_NONBLOCK` no Linux x86-64: link não é seguido e FIFO não bloqueia.
const ABERTURA_SEGURA: i32 = 0o400_000 | 0o4_000;

#[derive(Debug, PartialEq, Eq)]
pub struct Pedido {
    pub valor: String,
    pub itens: Vec<Item>,
}

/// Motivos de recusa. O texto do pedido nunca é reproduzido.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Recusa {
    NaoEArquivoComum,
    TamanhoExcedido,
    Ilegivel,
    FormatoDesconhecido,
    ValorInvalido,
    ValorRepetido,
    LinhaNaoReconhecida,
    ItemForaDoCatalogo,
    ItensDemais,
    SemItens,
    LimiteDaSessao,
}

impl Recusa {
    #[must_use]
    pub const fn as_str(self) -> &'static str {
        match self {
            Self::NaoEArquivoComum => "nao-e-arquivo-comum",
            Self::TamanhoExcedido => "tamanho-excedido",
            Self::Ilegivel => "ilegivel",
            Self::FormatoDesconhecido => "formato-desconhecido",
            Self::ValorInvalido => "valor-invalido",
            Self::ValorRepetido => "valor-repetido",
            Self::LinhaNaoReconhecida => "linha-nao-reconhecida",
            Self::ItemForaDoCatalogo => "item-fora-do-catalogo",
            Self::ItensDemais => "itens-demais",
            Self::SemItens => "sem-itens",
            Self::LimiteDaSessao => "limite-da-sessao",
        }
    }
}

/// Lê um pedido sem seguir links, sem bloquear e com tamanho limitado.
///
/// # Errors
/// Arquivo que não seja comum, grande demais ou ilegível.
pub fn ler(caminho: &Path) -> Result<Vec<u8>, Recusa> {
    let tipo = fs::symlink_metadata(caminho).map_err(|_| Recusa::Ilegivel)?;
    if !tipo.is_file() {
        return Err(Recusa::NaoEArquivoComum);
    }
    let arquivo = OpenOptions::new()
        .read(true)
        .custom_flags(ABERTURA_SEGURA)
        .open(caminho)
        .map_err(|_| Recusa::NaoEArquivoComum)?;
    // Confere de novo no descritor aberto: o nome pode ter sido trocado entre os dois passos.
    if !arquivo.metadata().is_ok_and(|m| m.is_file()) {
        return Err(Recusa::NaoEArquivoComum);
    }
    let mut dados = Vec::new();
    arquivo
        .take(MAX_BYTES + 1)
        .read_to_end(&mut dados)
        .map_err(|_| Recusa::Ilegivel)?;
    if dados.len() as u64 > MAX_BYTES {
        return Err(Recusa::TamanhoExcedido);
    }
    Ok(dados)
}

/// Verdadeiro quando a última linha é `fim`: antes disso o pedido ainda está sendo escrito.
#[must_use]
pub fn completo(dados: &[u8]) -> bool {
    dados.ends_with(b"\nfim\n")
}

/// Interpreta o pedido inteiro; qualquer linha fora do formato recusa tudo.
///
/// # Errors
/// A primeira divergência encontrada.
pub fn interpretar(dados: &[u8], ausentes: usize) -> Result<Pedido, Recusa> {
    let texto = std::str::from_utf8(dados).map_err(|_| Recusa::FormatoDesconhecido)?;
    let corpo = texto
        .strip_prefix(FORMATO)
        .and_then(|t| t.strip_prefix('\n'))
        .and_then(|t| t.strip_suffix("fim\n"))
        .ok_or(Recusa::FormatoDesconhecido)?;
    let mut linhas = corpo.split_terminator('\n');
    let valor = linhas
        .next()
        .and_then(|l| l.strip_prefix("valor "))
        .filter(|v| valor_aceito(v))
        .ok_or(Recusa::ValorInvalido)?
        .to_owned();
    let mut itens = Vec::new();
    for linha in linhas {
        let nome = linha
            .strip_prefix("executar ")
            .ok_or(Recusa::LinhaNaoReconhecida)?;
        itens.push(Item::interpretar(nome, ausentes).ok_or(Recusa::ItemForaDoCatalogo)?);
    }
    if itens.is_empty() {
        return Err(Recusa::SemItens);
    }
    if itens.len() > MAX_ITENS {
        return Err(Recusa::ItensDemais);
    }
    Ok(Pedido { valor, itens })
}

/// 64 hexadecimais minúsculos, com variedade mínima para recusar valores de exemplo.
fn valor_aceito(valor: &str) -> bool {
    let mut vistos: Vec<u8> = valor.bytes().collect();
    vistos.sort_unstable();
    vistos.dedup();
    is_hex_digest(valor) && vistos.len() >= 8
}
