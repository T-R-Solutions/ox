# Origem e elegibilidade de iced_tiny_skia 0.14.1 — T-07

Observação de 2026-12-01, implementador, sem veredito independente. Identidade
documental confirmada; elegibilidade ainda depende de disposição da lacuna de
notice. Não houve aquisição de pacote, alteração de produto ou aceitação de risco.

`review.py` confrontou o Cargo.lock atual, os três arquivos locais explicitamente
autorizados em `license-source-recheck/package-origin.json` e respostas públicas
textuais. `summary.json` registra os resultados e hashes locais;
`acquisition.json` registra URL, horário UTC, HTTP, bytes e SHA-256 de cada corpo.
Os corpos completos estão em `sources/`, todos menores que 1 MiB.

| Elemento | Observado |
|---|---|
| Publicação | crates.io, iced_tiny_skia 0.14.1, não retirada (`yanked=false`) na consulta |
| Checksum declarado | Cargo.lock = crates.io = `c267596d742714b1853cc10c3983a367762816fc4836bd3b79f76ce76787d6f8` |
| VCS declarado | `.cargo_vcs_info.json`: `0ecf60664df7b8ac7d7aef5f7279d5323027f693`, `path_in_vcs=tiny_skia`; Docs.rs coincide semanticamente com o local |
| Manifesto original | Bytes publicados pelo Docs.rs coincidem com o local; `license.workspace = true`, `repository.workspace = true` |
| Licença declarada | Manifesto normalizado local e metadado crates.io: MIT |
| Fonte Git exata | API oficial de commit: HTTP 422; LICENSE da revisão: HTTP 404 |
| Lista pública do pacote | Docs.rs mostra `.cargo_vcs_info.json`, `Cargo.lock`, `Cargo.toml`, `Cargo.toml.orig` e `src/`; nenhum LICENSE/NOTICE top-level nessa lista |

Fontes primárias: [metadado da publicação](https://crates.io/api/v1/crates/iced_tiny_skia/0.14.1),
[manifesto original](https://docs.rs/crate/iced_tiny_skia/0.14.1/source/Cargo.toml.orig),
[VCS publicado](https://docs.rs/crate/iced_tiny_skia/0.14.1/source/.cargo_vcs_info.json),
[lista do pacote](https://docs.rs/crate/iced_tiny_skia/0.14.1/source/),
[LICENSE exato consultado](https://raw.githubusercontent.com/iced-rs/iced/0ecf60664df7b8ac7d7aef5f7279d5323027f693/LICENSE).

Checksum de registro é declaração de identidade da publicação. Não se adquiriu
nem recalculou o checksum de um archive nesta rodada. Metadado VCS não prova,
isoladamente, igualdade byte a byte entre archive e checkout Git. As leituras
locais repetiram os hashes anteriormente arquivados; componentes de caminho com
symlink são recusados pelo script.

MIT declarado, ausência de notice nas consultas e existência jurídica de direitos
são afirmações diferentes. HTTP 404/422 e a lista do pacote fundamentam a lacuna
documental; não demonstram ausência de licença, violação ou impossibilidade de uso.
O notice de revisões vizinhas preservado no preflight não foi atribuído à revisão
0ecf606 por proximidade de versão, autor ou texto.

Alternativas para disposição concreta pelo mantenedor:

1. Obter do titular/editor o notice e a fonte atribuíveis à publicação exata;
   documentar a resposta e julgar a aplicabilidade. Contato externo não foi feito.
2. Adotar expressamente uma disposição jurídica/documental fundamentada para os
   fatos acima, se admitida pelo SDD. O executor não determina se a declaração MIT
   sozinha basta nem infere adoção ou dispensa.
3. Qualificar fonte alternativa identificável, incluindo licença/notice exatos,
   grafo, equivalência e decisão aplicável RQ-03. iced_tiny_skia 0.14.0 é hipótese;
   nenhum pacote alternativo foi adquirido nem se declarou sua elegibilidade.

Uma correção em cópia modificada tem identidade própria: a base pode continuar
referenciando o checksum da publicação, mas o checksum não identifica o fork.
São necessários hashes dos inputs, diff, decisão aplicável e vínculo da cópia
congelada com testes/medições. Nenhum candidato está qualificado por este relatório.

`python3 -B sdd/tasks/FECHAMENTO-F0-20261201/r2/origin/review.py`: exit 0.
Aquisição textual conjunta:
`python3 sdd/tasks/FECHAMENTO-F0-20261201/r2/dependencies/acquire.py --fetch`: exit 0;
HTTP 404/422 são resultados arquivados, não testes aprovados de elegibilidade.
O script foi escrito e seu alcance revisado antes de executar; não usa Cargo,
subprocessos, instalação, clone nem endpoints de download de pacote.

AC-06 observado: identidade e lacunas demonstradas; conclusão de elegibilidade
**INCONCLUSIVE**, até fonte suficiente ou disposição expressa aplicável. T-09
permanece condicionado. Esta indicação do implementador não substitui a etapa 8.
