# Revisão das fontes de notices — 2026-12-01

A raiz autorizou consulta textual às fontes primárias dos notices em versões
exatas durante esta preparação. A consulta observou três revisões oficiais e
preservou os documentos em `notice-sources/`, com URL, commit, bytes, SHA-256 e
exit em `observations.json` e `workspace-observations.json`.

Os manifests originais das dez crates foram lidos dos archives conferidos.
Todos declaram `license.workspace = true` e `repository.workspace = true`.
`manifest-inheritance.json` registra a identidade de cada manifest e o commit
do respectivo pacote.

| Commit | Pacotes vinculados | Resultado |
|---|---|---|
| `3997291f318a8bc06fa522f5579836fb3feb94df` | iced_core, iced_debug, iced_futures, iced_graphics, iced_program, iced_renderer e iced_runtime 0.14.0 | Workspace declara MIT e LICENSE oficial coincide com o texto raiz já disponível. |
| `54abf81d13fec06d4d9ac754b03ce2c3313e8a1f` | iced_widget 0.14.2 | Workspace declara MIT e LICENSE oficial disponível. |
| `38237dd294da3256c2ac4d3f8288fc73956c91e0` | iced_winit 0.14.1 | Workspace declara MIT e LICENSE oficial disponível. |
| `0ecf60664df7b8ac7d7aef5f7279d5323027f693` | iced_tiny_skia 0.14.1 | LICENSE no endpoint oficial retornou HTTP 404 via web e curl; material aplicável continua ausente. |

Os três textos LICENSE disponíveis têm 1073 bytes e SHA-256
`fc9086ba4eba4b77e4c603906362742bc3715ffa2c7810c6074fe7780d3a0398`.
A combinação de commit do pacote, herança explícita do manifest e licença do
workspace sustenta a aplicabilidade dos notices raiz aos nove pacotes nomeados.
O verificador independente deve julgar essa conclusão junto com os artefatos.

A consulta por web teve falhas de cache para alguns manifests. O acesso direto
por curl obteve os três Cargo.toml completos com exit 0. O LICENSE da revisão
iced_tiny_skia permaneceu HTTP 404, exit 22. A conferência conjunta inicial de
hashes retornou exit 1 pelo arquivo ausente e confirmou os três arquivos presentes.

Esta observação sucede o levantamento inicial de dez lacunas em `report.md`.
A lacuna de origem do notice de iced_tiny_skia e as condições executáveis do
experimento continuam na retomada. A revisão de compatibilidade para distribuição
mantém seu escopo próprio.

A conferência adicional de `.cargo_vcs_info.json` no Docs.rs da versão
iced_tiny_skia 0.14.1 confirmou exatamente o commit e o subdiretório registrados
no pacote local. O endpoint de commits do GitHub respondeu HTTP 422. A captura
HTML e os resultados estão vinculados em `tiny-skia-source-recheck.json`.
Essa conferência preserva a lacuna do notice na revisão exata.

Fontes oficiais consultadas em 2026-12-01, identificadas por revisão exata.

- [LICENSE da revisão 3997291](https://raw.githubusercontent.com/iced-rs/iced/3997291f318a8bc06fa522f5579836fb3feb94df/LICENSE)
- [LICENSE da revisão 54abf81](https://raw.githubusercontent.com/iced-rs/iced/54abf81d13fec06d4d9ac754b03ce2c3313e8a1f/LICENSE)
- [LICENSE da revisão 38237dd](https://raw.githubusercontent.com/iced-rs/iced/38237dd294da3256c2ac4d3f8288fc73956c91e0/LICENSE)
- [Endpoint da revisão 0ecf606 com resposta 404](https://raw.githubusercontent.com/iced-rs/iced/0ecf60664df7b8ac7d7aef5f7279d5323027f693/LICENSE)
- [Origem VCS publicada no Docs.rs para iced_tiny_skia 0.14.1](https://docs.rs/crate/iced_tiny_skia/0.14.1/source/.cargo_vcs_info.json)
