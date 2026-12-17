//! Derivação das representações e do índice que as distingue dos originais.

use std::fmt::Write as _;

use crate::fields::{self, OMITTED};
use crate::manifest::{Entry, Manifest, Rule};
use crate::record;

/// Deriva a representação de `entry` a partir dos bytes do original.
pub fn derive(entry: &Entry, original: &[u8], manifest: &Manifest) -> Result<Vec<u8>, String> {
    let rule = entry.origin.rule().ok_or("entrada sem projeção")?;
    let text = std::str::from_utf8(original).map_err(|_| "original não UTF-8".to_owned())?;
    match rule {
        Rule::Json => fields::project(text, &manifest.fields_of(&entry.path)),
        Rule::Lines => omit_lines(
            text,
            &manifest
                .omissions_of(&entry.path)
                .iter()
                .map(|o| (o.first, o.last))
                .collect::<Vec<_>>(),
        ),
        Rule::Record => record::project(text),
    }
    .map(String::into_bytes)
}

/// Troca cada intervalo pela marca, com linhas vazias até o fim, sem mudar a numeração.
fn omit_lines(text: &str, ranges: &[(usize, usize)]) -> Result<String, String> {
    if ranges.is_empty() {
        return Err("projeção linhas sem omissao".to_owned());
    }
    let mut lines: Vec<&str> = text.split('\n').collect();
    let mut taken = vec![false; lines.len()];
    for &(first, last) in ranges {
        if last > lines.len() || taken[first - 1..last].iter().any(|t| *t) {
            return Err(format!(
                "omissao {first}-{last} fora do arquivo ou sobreposta"
            ));
        }
        for (offset, slot) in lines[first - 1..last].iter_mut().enumerate() {
            *slot = if offset == 0 { OMITTED } else { "" };
        }
        taken[first - 1..last].fill(true);
    }
    Ok(lines.join("\n"))
}

/// Índice entregue ao verificador: uma linha por representação, com os dois hashes.
pub fn index(manifest: &Manifest) -> String {
    let mut out = String::from(
        "# Arquivos deste pacote que NÃO são o original: são representações com conteúdo omitido.\n\
         # Todos os demais arquivos copiados têm os bytes do original.\n\
         caminho\toriginal\tprojecao\tsha256_original\tsha256_entregue\tomitido\n",
    );
    let mut entries: Vec<&Entry> = manifest.entries.iter().collect();
    entries.sort_by(|a, b| a.path.cmp(&b.path));
    for entry in entries {
        let (Some(rule), Some(source)) = (entry.origin.rule(), entry.origin.source()) else {
            continue;
        };
        let omitted = match rule {
            Rule::Json => manifest
                .fields_of(&entry.path)
                .iter()
                .filter(|f| f.class == fields::Class::Omitido)
                .map(|f| f.pointer.render())
                .collect::<Vec<_>>()
                .join(" "),
            Rule::Lines => manifest
                .omissions_of(&entry.path)
                .iter()
                .map(|o| format!("{}-{}", o.first, o.last))
                .collect::<Vec<_>>()
                .join(" "),
            Rule::Record => "tudo que o validador do SDD não lê".to_owned(),
        };
        let _ = writeln!(
            out,
            "{}\t{}\t{}\t{}\t{}\t{omitted}",
            entry.path.as_str(),
            if entry.origin.is_previous() {
                format!("anterior:{}", source.as_str())
            } else {
                source.as_str().to_owned()
            },
            rule.as_str(),
            entry.original,
            entry.sha256
        );
    }
    out
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn omite_linhas_sem_mudar_a_numeracao() {
        let text = "a\nb\nc\nd\n";
        assert_eq!(
            omit_lines(text, &[(2, 3)]).as_deref(),
            Ok(format!("a\n{OMITTED}\n\nd\n").as_str())
        );
        for bad in [&[][..], &[(2, 9)], &[(1, 2), (2, 3)]] {
            assert!(omit_lines(text, bad).is_err(), "{bad:?}");
        }
    }
}
