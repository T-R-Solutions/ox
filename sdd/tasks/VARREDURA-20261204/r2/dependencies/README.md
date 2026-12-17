# Manutenção real do grafo — VARREDURA r2

A resolução atual usa apenas kurbo 0.11.3, miniz_oxide 0.9.1 e PNG 0.18.1.
Rustybuzz deixou o lockfile porque sua implementação opcional foi substituída
por HarfRust 0.3.2 no fork usvg 0.45.1, sem apagar o recurso de texto. Resvg e
as gerações de tiny-skia/tiny-skia-path permanecem em 0.45.1 e 0.11.4.

## Mudanças e origem

- Renderer: o manifesto normalizado seleciona kurbo 0.11; engine.rs e os guards
  D14 não mudaram. Cargo.toml.orig continua o manifesto upstream com herança
  de workspace, sem uma versão literal própria para kurbo.
- Tiny-skia: ambos os manifests selecionam PNG 0.18. A entrada do decoder usa
  Cursor e a ausência de um tamanho de buffer representável retorna o erro
  de decoding existente. Não há alteração do pipeline de rasterização.
- Usvg: o arquivo publicado 0.45.1 foi conferido contra o checksum do índice
  Cargo oficial; origem e licença estão em usvg-provenance.json e no notice.
  ShaperData/FontRef/Shaper::shape substituem o shaper anterior. Métricas,
  outlines e glyphs de cor usam ttf-parser 0.25.1 explicitamente, a mesma
  versão já transitiva e sob a disposição F0 existente. A fonte e a
  funcionalidade opcional de texto permanecem presentes. O lock standalone
  upstream da biblioteca é omitido; o build usa application/Cargo.lock.
- O MSRV do fork usvg é 1.82 por HarfRust; o produto permanece em Rust 1.99.1.
  README e os dois manifests refletem o requisito real. O perfil SVG vigente
  continua sem texto, com raster-images. Texto da interface conserva cosmic-text.

HarfRust 0.3.2, read-fonts e ttf-parser já estão no grafo do produto. Não há
nova geração de parser de fontes, licença, backend ou unsafe próprio neste
backport. A revisão de advisories e das fronteiras transitivas permanece uma
verificação separada; ausência de um advisory não é prova de segurança completa.
A alternativa upstream ampla muda outras gerações geométricas; a mudança de
shaping upstream está documentada no
[changelog oficial](https://github.com/linebender/resvg/blob/v0.48.0/CHANGELOG.md).
O adendo técnico do ADR D14 registra a escolha e seus gatilhos de manutenção.

## Observações executadas

- candidate/resolve-check: Cargo check de workspace/all-targets/all-features,
  offline, exit 0, depois da resolução real do lock.
- candidate/build: build normal workspace/bins/locked/offline, exit 0.
- candidate/clippy-corrected: flags Clippy estritas vigentes, all-targets e
  all-features, locked/offline, exit 0. A primeira tentativa revelou um main
  de 124 linhas em f0_measure.rs; extrair measure_task resolveu o lint sem allow.
- candidate/workspace-tests: workspace/all-targets/all-features/locked/offline,
  exit 0; stdout e stderr preservam os testes efetivamente executados.
- baseline/f0-tests e candidate/f0-tests: 21 testes F0 atuais por configuração,
  ambos exit 0. Selecionar a dependência com -p dentro do workspace usa o grafo
  vigente e não exige transformar o renderer em um workspace root ou remover
  features inativas. Fonte IBM Plex, assets e outputs foram explícitos.
- raster-comparison.json: os 20 buffers RGBA offscreen, 12 buffers RGBA SVG
  (2 logos x 3 escalas x 2 filtros) e os 12 metadados SVG são byte-exatos entre
  baseline e candidato. Ambos os conjuntos brutos estão em rasters/; cada
  arquivo tem no máximo 1 MiB. Os SVGs são não vazios e a fronteira sem texto
  passou no teste próprio. Não se infere scanout físico deste teste offscreen.
- port-tests-corrected: três testes PNG verificam os quatro modelos de cor,
  dimensões e premultiplicação; Mask grayscale/rejeição de cor; roundtrip e
  erro em entradas inválidas/truncadas. Um teste de shaping percorre oito
  casos reais de fonte explícita com kerning e small-caps. Todos passaram.
- f0-measure-refactor: build e execução do exemplo refatorado passaram; o CSV
  tem header exato, 20 amostras e três aquecimentos. Os oráculos internos de
  execução, verificação, identidade/resultados e ambos os cancelamentos com
  filhos encerrados passaram. Nenhum limiar de desempenho é inferido do CSV.

A primeira tentativa do teste de shaping contou nós como se cada glyph fosse
um path; usvg agrupa outlines. O oráculo foi corrigido para observar segmentos
reais dos paths, sem alterar a implementação. A falha inicial e a repetição
ficam separadas em port-tests/ e port-tests-corrected/.

## Reexecução focada

port-harness/Cargo.toml usa caminhos relativos ao código canônico e conserva
os fontes dos testes. O manifesto absoluto efetivamente observado na cópia
isolada está preservado como observed-Cargo.toml.txt; os fontes testados são
os mesmos. Executar com CARGO_HOME aprovado, CARGO_TARGET_DIR isolado e
OX_TEXT_TEST_FONT apontando explicitamente para
application/crates/ox-ui/assets/fonts/IBMPlexSans-Regular.ttf. O comando é
cargo test --manifest-path <harness>/Cargo.toml --locked --offline.

Os logs result.json registram argv, diretório, ambiente delimitado e exits.
Integration.json registra as bases conferidas e os hashes dos arquivos
promovidos. Não houve alteração das evidências r1 ou D14 anteriores, supressão
de scanner, ampliação de risco aceito ou renovação de hashes históricos.

## Ponte e limites atuais

O candidato GUI congelado conserva os fontes Rust, features e lockfile usados
pelos testes. A promoção canônica acrescenta notices/documentação e corrige
somente a metadata de MSRV/README do novo usvg de 1.65 para 1.82. Não foi feita
escrita no candidato nem compilação durante a medição da matriz nativa.
Após a liberação, a metadata atual foi sincronizada e o build repetido no mesmo
path/target. O executável é byte-exato ao normal congelado da qualificação,
conforme metadata-binary-bridge.json. Não há delta executável dessa correção.

Clippy e Deny canônicos passaram com as políticas estritas, all-features,
locked/offline; logs em canonical/clippy/ e canonical/deny/. O corpus upstream
tiny-skia passou 61 testes unitários e 150 testes de integração, incluindo os
quatro modelos PNG; um doctest upstream declarado ignored conserva esse estado.
O harness portátil também passou contra o código canônico/MSRV final em
canonical-port-tests/. A segunda fixture já continha um escape Unicode Rust
válido; não houve mudança de fixture, como esclarece o registro da execução.

readonly-runner-bindings.json contém somente fontes/configurações/fixture,
SHA-256 dos binários, argv/env, perfil, features e rustflags para observação
independente. Os runners podem executar 19 testes F0 sem outputs em disco,
três testes PNG e os oito casos do teste de shaping, lendo apenas a fonte
explicitamente indicada. Os dois testes F0 que exportam rasters requerem um
output autorizado ou exame dos buffers atuais arquivados; essa limitação não
é escondida pelo filtro readonly.

Cargo metadata --all-features --locked --offline passou. O JSON bruto é somente
configuração e tem 1.728.768 bytes; por exceder 1 MiB fica fora do registro
versionado. metadata-record.json guarda comando, localização atual, SHA-256 e
motivo, conforme a exceção do workflow. Não foi truncado nem transformado em
um resultado. A qualificação gráfica e os scanners nativos têm registros
próprios e não são declarados aprovados por este texto.
