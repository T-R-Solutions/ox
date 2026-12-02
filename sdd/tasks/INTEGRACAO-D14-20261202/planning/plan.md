# Proposta das etapas 3–6 — INTEGRACAO-D14-20261202

Planejador em contexto independente, 2026-12-02. Este documento é insumo do escritor
único da task, não outro registro de task. Não altera critérios, política, código ou
aceite. O gate da etapa 6 deve ser executado pelo escritor após integrar as tabelas.

## Fontes lidas e alcance

Lidos AGENTS.md; constituição; project; workflow (entrada, etapas, permissões,
skills e papéis); task nova (etapas 1–2); spec f0-gate; ADRs f0-boundary-20261102
e version-update-policy; task FECHAMENTO-F0-20261201 (base e r3–r5); contratos
recuperados contract-quality-proposal.md, contract-gui-decision-proposal.md e
clause-map.md; manifest/lock/toolchain e manifests de ox-app/ox-ui. Artefatos exatos
de produto abaixo foram consultados; nenhum acesso Git, ao kit auditor, varredura
global, execução GUI, download, build ou execução de testes ocorreu neste papel.
As inspeções de disponibilidade/hashes são leitura, não replay nem requalificação.
Ampliação delimitada posterior: lidos os dois manifestos
`preflight/prior-source-bindings.json` e `preflight/candidate-source-bindings.json`
da nova task e `sdd/tasks/NAVEGACAO-MARCA-20261201.md`, para impacto de SVG/UI.

Skills lidas para integrar em **Skills lidas** da task:

| SKILL.md | Motivo | Contribuição |
|---|---|---|
| `.codex/skills/software-delivery/SKILL.md` | Planejador, promoção local e inputs | Fontes, patches, notices, perfil, freeze e correspondência entre material e binário; referências build-inputs-and-trust e release-and-state lidas |
| `.codex/skills/rust/SKILL.md` | Planejador, integração Cargo | Pins existentes, workspace, overrides por pacote, checks offline e limitações de versão |
| `.codex/skills/iced-engineering/SKILL.md` | Planejador, compositor Iced | Preservação de raster, transform/clip/cache, fluxo nativo e foco; sem layout novo |
| `.codex/skills/software-testing/SKILL.md` | Planejador, estratégia/oráculos | Regressões, negativos, igualdade integral e cobertura; referência visual-regression lida |
| `.codex/skills/performance-engineering/SKILL.md` | Planejador, Q08 | Workload, fronteiras, identificação de configuração e validade das doze células; referência changes-and-comparisons lida |

## Achados que condicionam execução

1. Manifest canônico: Rust 1.99.1 pinado; rust-version 1.99 (piso declarado, não
   MSRV demonstrado), edition 2024, Iced =0.14.0, features tiny-skia/x11/wayland/
   fira-sans/thread-pool/advanced/svg, dev debug=0, tiny-skia opt3. Lock canônico
   ainda contém iced_tiny_skia 0.14.1 registry e tiny-skia 0.11.4 registry.
2. D14 exige **dois forks**: iced_tiny_skia 0.14.0 e tiny-skia 0.11.4. Integrar
   somente engine.rs ou somente o override dev não reproduz D14. O renderer usa a
   API acrescentada por painter.rs e pipeline/blitter.rs do tiny-skia D12.
3. D12-rebuild real está em `r4/optimization/D12-rebuild.json`, não em
   `r4/implementation/`. Ele contém cinco diffs pristine, configuração, módulos
   de teste, fontes e notice. D14-rebuild liga esse material a dois snapshots
   finais e ao perfil opt3. O `rebuild_d14.py` antigo depende de D13 em /tmp;
   não deve ser executado como se bastasse o checkout retido.
4. A raiz informou que candidatos/frozen antigos /tmp desapareceram. Inspeção
   nominal autorizada confirmou renderer archive/src 0.14.0 ausentes no cache
   `.cache/ox/cargo-home/registry/{cache,src}/index.crates.io-1949cf8c6b5b557f/`.
   Tiny-skia 0.11.4 archive e src estão presentes; archive sha256
   `83d13394d44dae3207b52a326c0c85a8bf87f1541f23b0d143811088497b09ab`.
   Nenhum ancestral dos quatro caminhos nominais conferidos é symlink.
   Recuperar o archive faltante é bloqueio independente: o pedido atual exclui
   downloads; a raiz trata autorização. Fontes adquiridas só são usadas após
   confronto com checksum/identidade já qualificados, sem fonte substituta.
5. O D14 experimental anterior passou 12/12; máximo X11 resposta/frame
   102,326516/69,312662 ms; Wayland 67,986930/48,765254 ms. É evidência do
   experimento, não observação do build que esta task vai integrar. D12P e D13
   falharam resposta e permanecem negativos, sem nova busca de hipótese exigida
   antes de integrar o D14 já qualificado.
6. O antigo freeze ocorre após `cargo test ... native --no-run`, que unifica
   x11rb/xtest. `D14-graph-profiles-independent.json` confirma perfil normal
   renderer opt3 na compilação nativa, mas registra
   `ordinary_dev_normal_renderer_opt3_confirmed=false`. O build oficial normal
   exige identidade própria e freeze imediato antes de compilar testes nativos.
7. Os 213 pacotes Linux de referência têm versões/features/arestas/licenças
   normalizadas iguais no D14 e D12. A diferença canônico→D14 inclui versão e
   source do renderer e source do tiny-skia. Normalizar identidade só na tabela
   de comparação, preservando também o inventário integral sem normalização.
   Não impor 213 como contagem artificial caso o grafo integrado explique outro
   denominador; qualquer diferença relevante exige revisão antes do aceite.
8. Snapshot RustSec retido: commit `8b46c1ad6c00f8bf237b4b12a64652364eb3b2e8`,
   31 arquivos oficiais e 33 comparações recompostas na r3 (30 patched, 2
   unaffected, 1 affected). Único affected foi RUSTSEC-2026-0192 de ttf-parser
   0.25.1, informational unmaintained, coberto pela disposição F0. Data de coleta
   e data do snapshot devem ser recuperadas dos metadados retidos. Revisar contra
   esses bytes não demonstra ausência de avisos publicados depois; não chamar
   essa revisão de atualização online. Nome novo fora da seleção exige ampliar
   a seleção do snapshot retido, não presumir zero advisories.
9. **Integrar sobre o produto atual**, não importar application/ do D14 antigo.
   Preflight registra deltas de manifest/lock, ox-ui/Cargo.toml, desktop.rs,
   desktop/{chrome,dock,identity,views}.rs e assets/identity/README.md. A task
   NAVEGACAO-MARCA registra navegação direta e SVG habilitado, resvg 0.45.1 e lock
   atualizado; seus ACs aprovam Claro/X11 em 100/200%, janela 1280×820. Isso não
   cobre automaticamente as doze células F0 nem o renderer recém-integrado.
   O grafo atual pode exceder 213: comparar referência histórica, pré-integração
   atual e pós-integração, preservando feature SVG e alterações legítimas. Nunca
   substituir Cargo.lock pelo lock antigo do D14. Para pacotes novos comparar a
   seleção com a árvore RustSec completa retida (1.574 advisories, informação da
   coordenação), além dos 31 arquivos previamente selecionados; recuperar notices
   exatos dos novos pacotes atuais. Mudanças UI anteriores entram na análise de
   cobertura/impacto Q03/Q05/Q06 sem atribuí-las como edição desta task.

## Inventário mínimo de reconstrução

Prefixo abaixo: `sdd/tasks/FECHAMENTO-F0-20261201/`. Todos os arquivos listados
como presentes tiveram bytes/hash confrontados nesta leitura com o manifesto.

| Destino proposto | Material retido / base | Condição |
|---|---|---|
| pristine iced_tiny_skia 0.14.0 | archive qualificado `fe0acf8b75a3bc914aff5f2329fdffc1b36eeaea29dda0e4bd232f1c62e9cc3d`; r3/origin/registry-index.jsonl, upstream-bindings.json | archive faltante; não reconstruir publicação por aproximação |
| renderer src/lib.rs | r4/optimization/D12-pristine-renderer-src_lib.rs.diff | presente; hash 10ece89a…32e812; aplicar ao pristine validando hunk/base e hash alvo |
| renderer src/layer.rs | r4/optimization/D12-pristine-renderer-src_layer.rs.diff | presente; hash 4087acef…5b936 |
| renderer src/engine.rs | r5/implementation/D14-final-engine.rs | presente; `63bd9cecee35d1f4042a3fb4180377e23f0df3731e21f32edf21c90784f45c14`; confrontar cadeia pristine→D12→D14 e snapshot final |
| renderer src/f0_repaint.rs | r5/implementation/D14-final-f0_repaint.rs | presente; `60b84c0922a1d66d6bfd8a496b8c3ea06eeab51523d154bd05a4caa5a164be08` |
| renderer src/f0_offscreen.rs | r4/equivalence/D2-f0_offscreen.rs | presente; `0f74c84e5b0a5a753ada1e0841dd18a844eafabd4e29ff39964211e2a7c19b7c` |
| renderer src/f0_mask.rs | r4/equivalence/D2-f0_mask.rs | presente; `3260031a5eb41a7058d0cfeef5818b2623b7d00f0ee1379f8ca95231099d52fb` |
| renderer src/f0_text_damage.rs | r4/equivalence/D2-f0_text_damage.rs | presente; `8baf6ce49c4c7b260aa79e924827edb254a55c21830a510ddca9f6255edb183a` |
| renderer LICENSE | r3/origin/upstream-LICENSE | presente; `fc9086ba4eba4b77e4c603906362742bc3715ffa2c7810c6074fe7780d3a0398` |
| tiny-skia src/painter.rs | archive 0.11.4 + r4/optimization/D12-tiny-skia-src_painter.rs.diff | presente; alvo `f4b6fca26db3a799883a67432f2db418f1e8b0a8e1963aa8f1610575ee4edaef` |
| tiny-skia src/pipeline/blitter.rs | archive + r4/optimization/D12-tiny-skia-src_pipeline_blitter.rs.diff | presente; alvo `cd73bfad362b51c35b7815c76c7041ae869f64d32adf1ee4312e4c9b5cf0deba` |
| tiny-skia LICENSE/VCS | archive; r4/optimization/D12-tiny-skia-origin.json | BSD-3-Clause, LICENSE `6d41e05f1d54fe726997cb0334ec539f1dff50600b1d5d90462ec2b392770ced`; commit ce3fe9bab0659fb928d6c22c03b74e009a8a2b77 |
| font fixture | application/vendor/cryoglyph-0.1.0/examples/Inter-Bold.ttf | presente; `2ad83f2446566c5ecf7c261cc07884a5d5f71965b5df8fd7bb809f83a42bf470` |

Fontes restantes do renderer permanecem pristine. São onze fontes Rust publicadas,
manifest normalizado, manifesto original e VCS ligados ao commit
`3997291f318a8bc06fa522f5579836fb3feb94df`, subdir `tiny_skia`, árvore
`a62bb0d2cffc7a0f747090fd074cc54f46aa4846`. Archive tem quinze arquivos e não
contém LICENSE: preservar atribuição ao blob exato já arquivado, não copiar licença
de versão vizinha. O notice novo do fork registra origem, commit, checksum da
publicação, patches, autoria local e diferença entre upstream e código integrado.
O notice antigo hash b6e35…3f45 consta do manifesto, mas o plano não depende de
recuperar seu /tmp: o texto exato MIT retido permanece sem alteração e a descrição
do fork atual recebe identidade própria. Manter notices do tiny-skia e de outros
vendors sem sobrescrever o trabalho anterior.

## 3. Especificação proposta

Motivação: Q08 e Q10 continuam abertos no produto porque o D14 e seu notice
qualificado ainda vivem como entrega experimental. O novo pedido autoriza corrigir
localmente esses dois itens e obter aceite; essa autorização não é o veredito.
Atores: implementador integra e congela, raiz opera GUI, verificador independente
observa, orquestrador integra task/decisões/spec; mantenedor conserva custódia da
auditoria externa e das permissões excluídas.

- REQ-01: Integrar fontes e configuração locais identificadas, com decisão RQ-03
  sobre versões, origem, patches, perfil, manutenção e retorno preservador.
- REQ-02: Preservar raster, transformação/clip/cache/dano e jornadas exercitadas,
  com corpus e negativos da r5 e novos binários vinculados ao produto integrado.
- REQ-03: Satisfazer Q08 no build dev oficial nas doze células do envelope adotado,
  identificando a variante instrumental e preservando todas as amostras válidas.
- REQ-04: Resolver Q10 no grafo Linux efetivo com origem, notices, diferenças,
  native/unsafe e advisories/disposições verificados no snapshot disponível.
- REQ-05: Reavaliar toda cláusula F0 afetada e a validade de suas dependências,
  inclusive Q03; registrar lacunas, sucessores, pareceres e gates sem transferir
  aceitação experimental ou apagar observações anteriores.
- AC-01 → REQ-01
- AC-02 → REQ-02
- AC-03 → REQ-03
- AC-04 → REQ-04
- AC-05 → REQ-05

Cenários rejeitados: uso de /tmp/cache como path de dependência do produto; fonte
próxima ou texto de licença de revisão vizinha; versão upstream atribuída ao fork
sem delta; profile release/global usado para aprovar dev; freeze mutável sobrescrito
após testes; `xtest` instrumental confundido com features do dev normal; retorno de
foco aceito por tolerância nova; cobertura dispensada por nome vendor; amostra válida
retirada; piloto como matriz; aprovação de cláusula por hash de artefato cujo input
necessário desapareceu; Q08/Q10 aprovados como sinônimo automático de F0 fechado.

Spec viva: `sdd/specs/f0-gate.md`, registrar task e sucessão atual sem reescrever
os contratos históricos como autorizações presentes. Nenhum layout novo previsto.
Se houver mudança de layout, atualizar ACs e delegar revisor visual antes de aceite.

## 4. Plano proposto

| Decisão | REQ | Escolha | Alternativa descartada e motivo |
|---|---|---|---|
| D-01 | REQ-01 | ADR local e adoção técnica condicionada à evidência; vendors versionados de iced_tiny_skia 0.14.0 e tiny-skia 0.11.4, patches relativos | Manter 0.14.1 não resolve notice/latência observados; migrar para versão nova exige insumos e avaliação que não estão no pedido |
| D-02 | REQ-01, REQ-02, REQ-04 | Reconstruir pristine→cinco patches D12→engine/test final D14; notices exatos e manifesto integral | Copiar pasta pós-build/cache ou engine isolado perde procedência ou omite API tiny-skia |
| D-03 | REQ-01, REQ-03 | Dev debug0; tiny-skia opt3 e iced_tiny_skia opt3; app opt0; freeze dev normal antes de native/test; separar variante de coleta | Release/opt3 global altera mais variáveis; binário após native-compile tem features instrumentais a explicar |
| D-04 | REQ-02 | Reexecutar dezenove testes, vinte RGBA integrais, doze controles D2 e dezesseis metadados; negativos/fallbacks retidos e jornadas reais | Screenshot geral ou novo limiar de pixels não observa equivalência exigida |
| D-05 | REQ-03 | Doze células atuais, 3 warmups/20 amostras/3 janelas ociosas; build congelado, sem Cargo concorrente e recomposição independente | Piloto crítico/rerun seletivo não cobre a matriz nem substitui máximo reprovado |
| D-06 | REQ-04 | Grafo bruto e comparação normalizada separados; revisão de notices/unsafe/nativo/advisories do snapshot oficial retido | Só dependências diretas ou scanner sem base não cobre Q10; revisão offline não representa atualização online |
| D-07 | REQ-02, REQ-05 | Contar linhas elegíveis dos patches locais dos forks como componente próprio na cobertura alterada; relatório total próprio separado, exclusões explícitas | Excluir automaticamente toda pasta vendor ou aplicar todo upstream como código próprio mascara denominador e responsabilidade |
| D-08 | REQ-05 | Inventário de retenção/input por cláusula e sucessor P01–P07/Q01–Q13; independente revisa material real e gates focados | Apenas ligar o mapa r5 não prova validade dos inputs que desapareceram |

ADR proposto: `docs/decisions/integracao-d14-f0-20261202.md`, minuta ao fim.

## 5. Itens de trabalho propostos

Prefixo da nova evidência: `sdd/tasks/INTEGRACAO-D14-20261202/`. Um dono por arquivo:
implementador para produto e implementation/; raiz para gui/ e project.md;
orquestrador para ADR, task, spec e decisões abertas; verificador só verification/.
Não subdelegar os especialistas. Registrar snapshots pré/pós e recusar divergência
inesperada antes de sobrescrever. Manter cada path nominal autorizado.

| Item | D | Arquivos (dono) | Depende de | Teste | Pronto quando | Skill |
|---|---|---|---|---|---|---|
| T-01 | D-01, D-02 | application/vendor/iced_tiny_skia-0.14.0/, application/vendor/tiny-skia-0.11.4/, implementation/source-* (implementador); ADR (orquestrador) | Gate etapa 6; archive qualificado disponível por aquisição autorizada separadamente | SHA/publicação/VCS/notices, replay exato patches, comparação fontes AC-01, AC-02, AC-04 | Fontes reconstruídas, notices próprios e nenhum runtime path em /tmp/cache; todas diferenças identificadas |
| T-02 | D-01, D-03 | application/Cargo.toml, Cargo.lock e implementation/build-* (implementador) | T-01 | metadata/build offline, perfis/features efetivos, lock e freeze normal AC-01, AC-03 | Overrides/paths/exclude declarados e lock resolvido; dev normal congelado antes de native/test e entregue à raiz |
| T-03 | D-02, D-03, D-04 | Módulos cfg(test) do vendor e implementation/raster-*; cópia instrumental nominal/helper/native/collector (implementador) | T-01, T-02; CPU liberada pela raiz | fmt/check/Clippy/test workspace, renderer f0_ e patches tiny-skia; 19 testes/20 RGBA/12 D2/16 metadados AC-01, AC-02, AC-03 | Checks exit0 sem skip inexplicado; negativos preservados; freeze variante instrumental/nativa/helpers/coletor entregue cedo com bindings |
| T-04 | D-02, D-06 | implementation/dependencies-* e notices dos novos vendors (implementador) | T-01, T-02 | Recompôr metadata Linux atual versus 213 históricos e pré-integração, inclusive SVG; seleção sobre árvore RustSec completa; sources/arestas/features/licenças/native/unsafe AC-04 | Ausência 0.14.1 no grafo efetivo demonstrada; novos pacotes/notices e todos deltas explicados, riscos aplicáveis dispostos no escopo existente | `software-delivery` |
| T-05 | D-04 | gui/journeys/ e gui/focus/ (raiz) | Freeze T-02, T-03 | Sucesso/falha/verificação/cancelamento/reap/stale, Tab/Shift+Tab e comparação integral do retorno de foco em X11; jornada Wayland AC-02 | Estados e binários correlacionados, exits0 e foco com zero pixels diferentes sem tolerância nova |
| T-06 | D-03, D-05 | gui/matrix/, gui/manifest, gui/report (raiz) | T-02, T-03, T-05; Cargo parado | 12 células instrumentais com resposta/frame/RSS/CPU e ponte comprovada para dev normal; correlação PID/geometria, 36 warmups, 240 medições e 36 janelas AC-03 | Todas configurações observadas e limites satisfeitos; deltas somente timer/geometria, features/flags/renderer iguais ao dev normal | `performance-engineering` |
| T-07 | D-07, D-08 | implementation/coverage-* e implementation/impact-* (implementador) | T-01–04; CPU liberada pela raiz | Cobertura total e alterada com numerador/denominador/mapeamento; precondições e dependências das cláusulas AC-02, AC-05 | Deltas próprios elegíveis dos forks medidos com alvo >=80% ou exceção nominal justificada; lacunas críticas não dispensadas; observações antigas válidas identificadas |
| T-08 | D-01, D-02, D-03, D-04, D-05, D-06, D-07, D-08 | verification/ (verificador independente) | T-01–07 por AC | Revisão real ADR/fontes/patches/grafo/perfis; replay renderer; recomposição nativa e revisão por cláusula AC-01, AC-02, AC-03, AC-04, AC-05 | Parecer por AC com método, material/oráculo/configuração, observação e limites; sem aceitar apenas declarações/logs como execução própria |
| T-09 | D-08 | task, clause-successor.md, spec f0-gate, docs/decisions/open-questions.md e ADR final (orquestrador); sdd/project.md (raiz) | T-08 | validate --task --matrix, spec focada e evidence --write/--check --require-all, revisão das 20 cláusulas AC-05 | Estados e pendências coerentes, gates exit0 e seção9 precisa; fechar F0 só com todas cláusulas obrigatórias aceitas |

T-01–03 devem entregar **fontes/configuração e frozen normal/instrumental cedo**;
antes de Cargo, informar raiz do custo/duração e aguardar sua janela de CPU. T-04
pode iniciar por inspeção enquanto GUI mede, mas metadata/Cargo e cobertura com
carga relevante não concorrem com janelas cronometradas. Atribuir nenhuma escrita
de gui/project ao implementador. Os nomes de itens acima cobrem todas decisões;
o escritor integra antes de executar a matriz derivada.

### Checks de build sugeridos (a executar após gate, não executados aqui)

Em application/, com toolchain pinado, CARGO_HOME offline qualificado, target
nominal novo, wrappers/RUSTFLAGS ambientes registrados, TMPDIR curto controlado:

- `cargo metadata --format-version 1 --filter-platform x86_64-unknown-linux-gnu --locked --offline`
- `cargo build --workspace --bins --locked --offline --message-format=json`
- freeze imediato do dev normal e dos helpers; registrar executable/profile/features
  dos eventos Cargo, versão rustc/Cargo, linker e ambiente realmente utilizados.
- `cargo fmt --all -- --check`
- `cargo check --workspace --all-targets --locked --offline`
- `cargo clippy --workspace --all-targets --locked --offline -- -D warnings`
- `cargo test --workspace --locked --offline`
- `cargo test -p iced_tiny_skia --lib --locked --offline f0_ -- --nocapture --test-threads=1`
  com OX_F0_OFFSCREEN_OUT novo, OX_F0_OFFSCREEN_FONT fixture vinculada e estratégia
  grouped. Não contar testes gráficos ignorados no agregado como execução nativa.

Patches no tiny-skia devem ser testados pelos testes existentes aplicáveis e pelo
corpus conjunto. Como novos vendors são excluídos dos membros próprios, fmt/clippy
do workspace não prova automaticamente cobertura dos fontes alterados desses
pacotes: registrar também comandos focados pelo manifest/package, sem all-features
arbitrário nem flags incompatíveis com o conjunto adotado. Registrar qualquer
incapacidade real e o critério afetado.

### Requisitos para a raiz: GUI e identidade

Usar sessões descartáveis identificadas como nested, workspace/XDG/bus próprios,
Xwayland com Xauthority específico e sem TCP, mesmo monitor/corpus/ROI/poll adotados.
Não usar a sessão gráfica do usuário. Registrar host atual, OS/GPU/compositor,
fontes/tema, escala e dimensões lógicas/físicas. Confirmar 640×480 e 900×700 úteis
em 100/150/200% em cada backend, sem mudar workload para compensar alguma falha.

Binários normal e instrumental não têm o mesmo digest e não são intercambiáveis.
Normal oficial: congelar logo após build normal, antes da unificação xtest.
Instrumental: cópia delimitada dos mesmos fontes/lock/profile com apenas timer
iced_winit e seleção de geometria/helper/native preexistentes; inventário explícito
de cada delta e features efetivas. Compilar native-desktop respeitando OX_F0_BINARY
e helpers exatos; coletor reconstruído de
`client/x11-sampler-collector.after.rs` (raiz informou sha prefixo 671e…), jamais
aceitar antigo executável só porque o path/hash consta de um manifesto histórico.
Tanto variante instrumental quanto normal recebem novos manifestos pré/pós.

Executar a matriz com a variante instrumental do protocolo adotado, com ponte
comprovada para dev normal: mesmas features, flags, toolchain, fontes/patches do
renderer e perfil, apenas timer iced_winit e fixture de geometria como deltas
explicitamente listados. Não impor segunda matriz do normal: o normal Wayland não
aceita dimensão por env e o protocolo adotado já mede a variante instrumental.
Jornadas usam o dev normal. Diferença não explicada em features/configuração ou
resultado impede AC-01/03. Não alegar frame diretamente medido no binário normal;
explicar a ponte e o custo/limites do observador no parecer.

Contrato de entrega GUI informado pela raiz: wrapper `/tmp/ox-d14-native-round.py`;
artifact JSON regular em /tmp, binários no mesmo diretório ou descendente, campos
app_binary/test_binary para matriz e native_app_binary/native_test_binary para
jornadas, todos com *_sha256. Sem extra_env; helpers local-task/task-oracle/
held-task-oracle irmãos de cada app. Registrar artefatos normal/instrumental separados
antes de testes posteriores alterarem target/debug. Coordenar o freeze com a raiz.

Em cada célula: 3 warmups, 20 amostras válidas completas, 3 janelas ociosas de no
mínimo 10s, CPU de um núcleo por delta/wall-time, RSS em KiB convertido para MiB;
resposta <=120ms, frame <=125ms, RSS<=64MiB, CPU<=5% em cada janela. Preservar
captura/poll/resolução, timestamps monotônicos, PID, dimensões e todos frames
associados à resposta, inclusive pesado seguido de leve. Não usar só o último
retorno. Captura mede pixels observados e retorno do cliente, não scanout físico.
Preservar stderr bruto separado e brutos grandes com caminho/digest/limite de
retenção; recompor independentemente a estatística por amostra/célula.

### Q03, retenção e fechamento de cláusulas

Contrato Q03 permite exclusões vendor somente por regra documentada. Total da
fundação própria deve ser informado separadamente (5318/7156 da base não é uma nova
medição). Linhas próprias novas/alteradas dos dois forks formam componente adicional:
definir base pristine e linhas executáveis por diff+LLVM, distinguir adições runtime
de cfg(test), reportar executadas/elegíveis, exclusões e lacunas. Não usar o número
de testes nem contagem total de linhas upstream como cobertura dos deltas locais.
Alvo inicial >=80% alteradas, ou exceção explícita por arquivo/linhas com risco,
alternativa, dono e revisão conforme o contrato; comportamento crítico obrigatório.
Denominador zero significa métrica NOT APPLICABLE, nunca 100%. A raiz concordou
com medir os deltas efetivamente escritos, sem tratar upstream inteiro como próprio.

Inventariar as vinte cláusulas com seu material/oráculo/configuração real atual.
Por input anterior indicar: retido e byte-idêntico; alterado com sucessor; externo
ausente; ou inaplicável com motivo. Hash arquivado não recupera fonte/binário
ausente. Para observado histórico cuja preservação de inputs é suficiente e mudança
não o afeta, justificar por fontes/arestas/configuração e conservar estado/limites.
Para cláusula dependente de renderer/lock/build/GUI, reobservar no integrado.
Para efeito anterior que requer input desaparecido, reconstruir e reexecutar quando
autorizado ou deixar UNVERIFIED/INCONCLUSIVE com condição de retomada.

P01/P02/P05/P06 e Q01/Q02/Q03/Q04/Q06/Q08/Q10/Q13 recebem revisão explícita do
impacto. P03/P04/P07/Q07/Q09/Q11/Q12 não recebem dispensa automática: mapear
fontes/backend/helpers/arestas e honestidade das afirmações atuais. Nenhum path
backend/histórico do D14 alterado na r5 prova automaticamente que os inputs atuais
continuam iguais; confrontar a allowlist relevante. Se não impactados, preservar
observações com a justificativa. Se impactados ou faltantes, reexecutar corpus
correspondente ou registrar lacuna. Perda de evidência visual herdada pode exigir
nova captura/revisão em contexto visual separado mesmo sem layout novo; não atribuir
aceite visual a testes de renderer. Não acessar o material vedado para preencher
lacunas, nem executar gate global para descobri-las.

## 6. Coerência proposta

Matriz: **não executada neste papel**; aguarda integração das seções 3–5 pelo
escritor. Comando previsto após confirmar alcance:
`python3 sdd/tools/validate.py --root . --task INTEGRACAO-D14-20261202 --matrix`.
Conflitos normativos identificados: nenhum na proposta. RQ-03 atendida por ADR
próprio; POL-05 por bases/precondições; GOV-05 por nova observação de inputs mudados;
POL-11 por allowlists anteriores à operação; F0 e permissões excluídas preservados.
O archive faltante impede T-01 completo até disponibilidade autorizada; planejar e
inspecionar material retido seguem possíveis. Não declarar etapa 6 concluída sem
exit0 derivado do registro efetivo.

## Minuta de ADR para o escritor integrar

**Título:** Integração local do renderer D14 no F0.

**Estado proposto:** decisão técnica de adoção local no escopo autorizado de
INTEGRACAO-D14-20261202, com aceite operacional dependente dos AC-01–05. Não é
publicação, distribuição nem alteração da política de versões/F0. O novo pedido
“Efetue todo fluxo para correção desses dois itens...” sucede, para esta task,
a exclusão de promoção experimental das r3–r5. Manter o registro dessas exclusões
históricas. Somente o escritor marca a decisão vigente ao integrar a análise.

**Contexto:** 0.14.1 registry conserva Q08 reprovado e notice exato inconclusivo.
D14 qualificado passou corpus e doze células, com fonte 0.14.0 de notice rastreado,
tiny-skia 0.11.4 patchado e override dev do renderer opt3. Os ensaios não são aceite
do produto e suas fontes /tmp não estão retidas integralmente no ambiente atual.

**Escolha:** preservar Rust 1.99.1, edition2024, rust-version1.99 declarado e Iced
=0.14.0 com features atuais; justificar o pin exato Iced pelo lote estreito de
qualificação e revisar no próximo ciclo mensal/pré-release. Vendor versionado
iced_tiny_skia 0.14.0 com MIT da revisão exata e delta próprio D12+D14, e tiny-skia
0.11.4 com BSD-3-Clause e delta painter/blitter D12. Adicionar ambos em exclude do
workspace próprio; `[patch.crates-io]` aponta paths relativos em application/vendor.
Não publicar forks como releases upstream nem alterar sua identidade declarada sem
motivo; identificar versão + origem path + manifesto SHA + cadeia de patches.
Preservar patches cryoglyph/png existentes. Dev debug0, app opt0, tiny-skia opt3 e
iced_tiny_skia opt3, debug assertions/overflow checks ativos como configuração
efetivamente observada. Nada depende de /tmp para resolver/buildar esses forks.

**Procedência e direitos:** ligar arquivo publicado ao índice checksum, VCS/commit,
fontes pristine e LICENSE exato; aplicar e identificar deltas locais separadamente.
Notices acompanham vendors. O notice 0.14.1 deixa de ser bloqueador deste build
somente quando sua ausência no grafo Linux efetivo estiver demonstrada; a task não
declara resolvidos os direitos da revisão antiga. Grafo completo/licenças/unsafe/
nativo/advisories reavaliados no snapshot oficial retido com limites temporais.
Exceção ttf-parser permanece estritamente F0 controlado, dono mantenedor, revisão
mensal e vencimento para distribuição/fontes não confiáveis; nenhuma exceção nova.

**Invariantes do patch:** preservar damage::group, regiões e ordem de clear/desenho,
transform/clip/cache/texto corrigidos, máscara validada por bytes no uso, clears
futuros e restrição de destinos tiny-skia. D14 rápido apenas LP, Color opaco alfa1,
retângulo físico inteiro, transformação finita positiva elegível, sem raio no fill,
mask/bounds/buffer/dimensões atuais e suporte todo255/demais0. HQ, translucidez,
fração, máscara alheia/parcial/mutada e demais falhas de guard conservam fallback.
Zero diferença final RGBA; diferenças intermediárias somente na área exata dos
clears futuros já permitida no D12. Máscara gerada válida compara D2; adversarial
mantém prova de limitação herdada D13 e igualdade D14 fallback==D13 literal. Não
generalizar microcorpus para equivalência universal nem introduzir cache de confiança.

**Alternativas:** manter canônico 0.14.1 deixa os dois itens abertos; obter notice
0.14.1 sozinho não prova orçamento. Upgrade novo/pacote diferente precisa fonte,
qualificação e autorização de aquisição próprias. Perfil isolado D12P e AA isolado
D13 já falharam máximo; release/global opt3 mudam o perfil do contrato. Copiar só o
renderer omite a API local tiny-skia. Deixar forks fora do repositório impede build
identificável após limpeza de temporários. Aceitar diretamente o frozen r5 não
observa produto integrado e binário indisponível. Nenhuma dessas alternativas é
selecionada neste lote.

**Consequências:** Ox mantém dois deltas de terceiros e assume custo de manutenção,
tests/notices e confronto com futuros upstreams. Maior custo de compilação renderer
dev, sem otimizá-lo globalmente. Sem promessa de MSRV1.99.0, build hermético ou
reprodução binária bit a bit. O produto permanece Linux x86_64 nos estados/corpus do
F0; sem agentes remotos, persistência, distribuição ou suporte de plataforma novo.

**Aceite e retorno:** antes de editar manifest/lock, preservar bytes observados
e manifesto delimitado, inclusive mudanças alheias. Congelar dev normal e variante
instrumental separadamente. Aceitar só com reexecução corpus, native, matriz,
grafo/notice, cobertura/impacto e parecer independente/gates. Falha material mantém
task/F0 abertos; a existência de negativo não impede corrigir dentro do lote
autorizado. Retorno seguro é restauração condicional apenas de arquivos atribuídos
e bytes de base conferidos, sem reset/remover trabalho concorrente. Antigo build
não volta a ser aprovado: retorna também ao estado Q08/Q10 pendente. Conservar
vendors/evidências até esclarecer concorrência, sem rollback destrutivo automático.

**Dono e revisão:** mantenedor dono da promoção/manutenção e ciclo mensal/pré-release;
reabrir por advisory aplicável, alteração de renderer/tiny-skia/Iced/Rust/features/
host/workload/plataforma, regressão visual/performance, disponibilização de sucessor
upstream com equivalência demonstrada ou dificuldade recorrente de manter os patches.
Revisão não instala, baixa nem publica automaticamente. Substituição futura exige
novo lote de evidência e decisão correspondente, preservando este baseline.
