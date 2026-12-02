# Q10 — integração local D14 e restrição SVG

Este relatório é observação de implementação, sem aprovar AC. A revisão cobre o
build Linux atual com navegação e marca, os dois forks locais e o snapshot RustSec
retido. Não representa consulta online atual, publicação ou clearance de distribuição.

| Conjunto | Resultado observado |
|---|---|
| Cargo metadata, união conservadora Linux | 239 pacotes, incluindo dev/build e alternativas opcionais inativas |
| Referência D14 experimental | 213 pacotes; 28 pares adicionados e 2 removidos no conjunto atual |
| Build normal congelado | 181 identidades compiladas em 210 compiler-artifacts |
| Tree normal/build do workspace | 192 pares; inclui bibliotecas próprias sem binário no build de bins |
| Fontes locais alteradas | iced_tiny_skia 0.14.0 e tiny-skia 0.11.4; revisão 0.14.1 do renderer ausente |
| RustSec | 33 textos selecionados na árvore completa; 35 comparações de versão: 31 patched, 2 unaffected, 2 avisos de manutenção dispostos abaixo |
| Notices | 239 pacotes com texto aplicável vinculado; 414 registros de texto retidos; nenhuma lacuna textual pendente no inventário |

Os números têm denominadores distintos. Metadata e lock conservam a alternativa
`iced_renderer → iced_wgpu?/svg → resvg(default) → usvg/text → rustybuzz` mesmo
quando ela não compõe o build. A função fraca `iced_wgpu?/svg` não ativa GPU no
produto. A árvore normal/build e todos os compiler-artifacts dos dois binários
congelados demonstram a ausência de iced_wgpu e rustybuzz. No produto compilado,
usvg tem features vazias e resvg tem `gif,image-webp,raster-images`. As features e
os perfis de todos os targets correspondentes são iguais entre normal e
instrumental; x11rb/xtest pertence aos testes compilados depois do freeze.

O aviso RUSTSEC-2026-0206 de rustybuzz 0.20.1 continua listado e é disposto como
dependência opcional inativa. Não há nova exceção para uma dependência ativa.
Qualquer ativação dessa cadeia reabre D09/Q10. O aviso de manutenção de ttf-parser
0.25.1 continua sob a exceção já vigente, restrita ao F0 controlado e atribuída ao
mantenedor, com revisão mensal/pré-release e nos gatilhos do ADR. As versões
base64 0.22.1 e rgb 0.8.53 estão nas faixas corrigidas dos dois novos advisories
selecionados. Os 30 textos anteriormente selecionados foram relidos e seus blobs
confrontados com a árvore oficial retida, assim como os três textos complementares.
O snapshot é o commit `8b46c1ad6c00f8bf237b4b12a64652364eb3b2e8`; a data do commit
é `2026-12-01T17:08:24Z`, sem extrapolação para advisories posteriores.

A publicação histórica iced_tiny_skia 0.14.0 teve todos os seus 15 arquivos
recuperados offline e confrontados com os bindings retidos; o container .crate
continua ausente. O notice MIT é o da revisão exata 3997291. Tiny-skia vem do
archive cujo SHA-256 coincide com o lock anterior e conserva o BSD-3-Clause.
Os cinco patches D12 e os dois deltas D14 reproduziram os hashes esperados sem
fuzz. D09 acrescenta a restrição de texto SVG e os testes atuais. As versões
identificam upstream; os notices identificam explicitamente os forks do Ox.
Os demais pacotes e as três arestas Windows intermediariamente alteradas pelo
resolver foram preservados a partir da base; o lock final passou locked/offline.

Os 28 novos pares, as duas remoções e as diferenças de features/arestas estão em
`dependencies-graph-comparison.json`. A revisão manteve todos os 239 nós,
inclusive os não compilados, para não ocultar dependências opcionais. Cada archive
registry foi conferido com seu checksum do lock. O cache composto lê somente
entradas nominais dos dois caches previamente adquiridos; não houve download de
pacotes nesta implementação. `build-offline-cache.json` registra origens e hashes.

Os textos aplicáveis de licença foram lidos e copiados sem mudança para
`dependencies-notices/`; `dependencies-identities-notices.json` fornece path,
bytes, hash, fonte e caminho retido por pacote. O inventário anterior e as fontes
complementares exatas fundamentam os 211 pares comuns. Os dois forks têm notices
próprios. Para zune-core 0.4.12 e zune-jpeg 0.4.21, cujas publicações omitem o
texto completo, foi selecionada expressamente a alternativa Zlib: os textos raiz
dos respectivos commits VCS foram recuperados pela coordenação, conferidos por
blob e preservados com os headers originais. Para hexf-parse, o texto padrão CC0
oficial retido é ligado à declaração do manifesto exato; não se afirma que exista
um LICENSE upstream separado. Os notices Iced compartilhados são ligados à
herança explícita dos manifests e às respectivas revisões VCS.

Nenhum dos 28 novos pares declara `links` nativo ou custom build script. A
inspeção de fonte separa menções em documentação/proibições de unsafe de operações
reais: rgb usa contratos de representação/bytemuck, siphasher usa leitura de
memória em Rust e zune-jpeg inclui intrinsics SIMD sob features de plataforma.
Isso não constitui prova de soundness. As entradas reais SVG são somente dois
assets embutidos formados por contornos, sem texto nem imagem raster. O texto da
interface permanece em cosmic-text. O inventário lexical e a análise de fronteiras
permanecem em `dependencies-control-native-unsafe-review.json`; as fontes antigas
não alteradas conservam sua revisão de fronteira anterior.

Reprodução sem rede, no diretório `application/`, com toolchain pinado:

```bash
export CARGO_HOME=/tmp/oxd14-cargo-home
export CARGO_TARGET_DIR=/home/rodrigo/Projetos/ox/application/target/ox-d14-normal
export CARGO_BUILD_JOBS=2
export TMPDIR=/tmp/oxd14-build
cargo metadata --format-version 1 --filter-platform x86_64-unknown-linux-gnu --locked --offline
cargo tree --locked --offline --target x86_64-unknown-linux-gnu --edges normal,build --prefix none --format '{p}'
cargo build --workspace --bins --locked --offline --message-format=json
```

RUSTFLAGS, CARGO_ENCODED_RUSTFLAGS, RUSTC_WRAPPER e RUSTC_WORKSPACE_WRAPPER não
foram definidos nos builds normais/instrumentais. Reproduzir o cache e os
relatórios usa os scripts retidos `oxd14-cache.py`, `oxd14-dependencies.py`,
`oxd14-review-final.py` e `oxd14-notices.py`, com caminhos explícitos e checksums.
Os scripts de criação exigem destinos novos: não devem sobrescrever a evidência
existente. Os JSONs de comando conservam args, cwd, env relevante, exit e tempo;
stdout/stderr brutos permanecem separados.

Artefato final: `/tmp/oxd14-final-frozen/artifact.json`. Os manifests em `final/`
conservam os inputs pré/pós, os eventos Cargo e o confronto de perfis/features.
`dependencies-actual-build.json` distingue compilação e metadata;
`dependencies-advisory-review.json` contém cada julgamento;
`dependencies-notices-summary.json` resume a retenção. O implementador não
transfere aprovação experimental nem conclui o F0 por este relatório.
