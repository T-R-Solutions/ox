# Conferência complementar de licenças da resolução Linux

Dos 14 pacotes sem texto localizado na coleta inicial, 13 têm material de origem localizado ou declaração exata associada ao texto oficial da licença. A conferência se limita aos pacotes e revisões do inventário. A revisão independente de Q10 continua necessária. [Inventário inicial](../license-files.json) · [Identidade dos pacotes rechecados](package-origin.json) · [URLs, hashes e códigos de saída](observations.json)

| Pacotes | Vínculo observado |
|---|---|
| Sete componentes Iced 0.14.0, `iced_widget` 0.14.2 e `iced_winit` 0.14.1 | Manifests originais com herança de licença e notices raiz das revisões exatas conferidos na preparação de persistência. [Conferência primária da preparação](../../PREFLIGHT-PERSISTENCIA-20261201/notice-review.md) |
| `iced_wgpu` 0.14.0 | O VCS do pacote registra `3997291f318a8bc06fa522f5579836fb3feb94df`, a mesma revisão de sete componentes Iced. O manifesto declara MIT e o notice raiz dessa revisão foi preservado no preflight. [Notice da revisão](../../PREFLIGHT-PERSISTENCIA-20261201/notice-sources/3997291f318a8bc06fa522f5579836fb3feb94df-LICENSE) |
| `profiling` 1.0.18 | A revisão `8271551172eb6fa4cba47369aedd93790c623df9` fornece ambos os textos que correspondem à declaração `MIT OR Apache-2.0`. [MIT](profiling-LICENSE-MIT) · [Apache-2.0](profiling-LICENSE-APACHE) |
| `svg_fmt` 0.4.5 | O manifesto da revisão `93f414cd572b5c2781df93dbdc068ed13443d05a` declara `MIT/Apache-2.0`. O texto MIT aplicável está em `LICENSE` na raiz. A revisão usa essa opção respaldada pelo notice. [Manifesto](svg_fmt-Cargo.toml) · [Notice MIT](svg_fmt-LICENSE) |
| `hexf-parse` 0.2.1 | O manifesto `parse/Cargo.toml` na revisão `4225763d744183d720f575ae96d04161b4d08ea0` declara `CC0-1.0`, igual ao pacote. A árvore exata contém o manifesto e carece de arquivo de licença separado. O texto é o CC0 1.0 oficial. [Manifesto](hexf-parse-Cargo.toml) · [Árvore](hexf-tree.json) · [CC0 1.0 Universal](https://creativecommons.org/publicdomain/zero/1.0/legalcode.en) |
| `iced_tiny_skia` 0.14.1 | O VCS publicado confirma `0ecf60664df7b8ac7d7aef5f7279d5323027f693`. Acesso ao `LICENSE` retornou 404, API de commit retornou 422 e busca GitHub pelo hash retornou zero entradas públicas. O notice dessa revisão permanece indisponível. [Identidade da revisão](../../PREFLIGHT-PERSISTENCIA-20261201/notice-sources/tiny-skia-source-recheck.json) · [Observações](observations.json) |

A revisão transitiva de advisories continua pendente. Esta checagem textual preserva o código e o lockfile do produto.
