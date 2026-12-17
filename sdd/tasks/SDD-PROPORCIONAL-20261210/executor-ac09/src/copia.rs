//! Cópia isolada: só arquivos comuns de uma lista positiva, com vetos antes de qualquer leitura.

use std::fs;
use std::path::{Component, Path};

/// Decide pelo texto do caminho, sem tocar no sistema de arquivos.
#[must_use]
pub fn permitido(caminho: &str) -> bool {
    let partes: Vec<String> = Path::new(caminho)
        .components()
        .map(|c| match c {
            Component::Normal(p) => p.to_str().map(str::to_lowercase).unwrap_or_default(),
            _ => String::new(),
        })
        .collect();
    // Raiz, `.` e `..` viram componente vazio e recusam o caminho.
    let limpo = !partes.is_empty()
        && partes.iter().all(|p| !p.is_empty())
        && !caminho.chars().any(char::is_control)
        && partes.join("/") == caminho.to_lowercase();
    let vedado = partes.iter().any(|p| p == ".git")
        || partes
            .windows(2)
            .any(|par| par[0] == "tools" && par[1] == "auditor")
        || matches!(
            partes.first().map(String::as_str),
            Some(".local" | ".cache" | ".inputs" | ".aws" | ".idea")
        );
    limpo && !vedado
}

/// Interpreta a lista separada por NUL e recusa a lista inteira se um caminho for vedado.
///
/// # Errors
/// Lista vazia, não UTF-8, repetida ou com caminho vedado (informado só pela posição).
pub fn lista(dados: &[u8]) -> Result<Vec<String>, String> {
    let mut caminhos = Vec::new();
    for (n, bruto) in dados
        .split(|b| *b == 0)
        .filter(|b| !b.is_empty())
        .enumerate()
    {
        let caminho = std::str::from_utf8(bruto)
            .ok()
            .filter(|c| permitido(c))
            .ok_or_else(|| format!("caminho recusado na posição {}", n + 1))?;
        caminhos.push(caminho.to_owned());
    }
    caminhos.sort();
    let total = caminhos.len();
    caminhos.dedup();
    if caminhos.is_empty() || caminhos.len() != total {
        return Err("lista vazia ou com repetição".to_owned());
    }
    Ok(caminhos)
}

/// Copia os arquivos da lista, recusando link em qualquer componente.
///
/// # Errors
/// Origem que não seja arquivo comum ou falha de cópia.
pub fn copiar(origem: &Path, destino: &Path, caminhos: &[String]) -> Result<(), String> {
    for (n, caminho) in caminhos.iter().enumerate() {
        let erro = |motivo: &str| format!("cópia do item {}: {motivo}", n + 1);
        let mut atual = origem.to_path_buf();
        for parte in Path::new(caminho).components() {
            atual.push(parte);
            let tipo = fs::symlink_metadata(&atual).map_err(|_| erro("inexistente"))?;
            if tipo.is_symlink() {
                return Err(erro("link simbólico"));
            }
        }
        if !atual.is_file() {
            return Err(erro("não é arquivo comum"));
        }
        let alvo = destino.join(caminho);
        let pasta = alvo.parent().ok_or_else(|| erro("sem diretório"))?;
        fs::create_dir_all(pasta).map_err(|e| erro(&e.kind().to_string()))?;
        fs::copy(&atual, &alvo).map_err(|e| erro(&e.kind().to_string()))?;
    }
    Ok(())
}

/// Caminhos relativos de todos os arquivos de uma árvore, em ordem.
///
/// # Errors
/// Diretório ilegível.
pub fn arvore(raiz: &Path) -> Result<Vec<String>, String> {
    let mut pendentes = vec![raiz.to_path_buf()];
    let mut caminhos = Vec::new();
    while let Some(pasta) = pendentes.pop() {
        for item in fs::read_dir(&pasta).map_err(|e| e.kind().to_string())? {
            let item = item.map_err(|e| e.kind().to_string())?;
            let caminho = item.path();
            if item.file_type().map_err(|e| e.kind().to_string())?.is_dir() {
                pendentes.push(caminho);
            } else if let Ok(relativo) = caminho.strip_prefix(raiz) {
                caminhos.push(relativo.to_string_lossy().into_owned());
            }
        }
    }
    caminhos.sort();
    Ok(caminhos)
}
