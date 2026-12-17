# INTEGRACAO-D14-20261202 — Corrigir Q08 e Q10 no build do produto e reavaliar o F0

- Data de abertura: 2026-12-02
- Rota: Completa — promoção de dependências e configuração de build, com risco de procedência, compatibilidade e revalidação nativa
- Revisão atual: r2
- Spec(s): `sdd/specs/f0-gate.md`
- Estado: incompleta

## 1. Prompt

Pedido original (literal): "Efetue todo fluxo para correção desses dois itens, com critérios muito bem definidos, de aceite, de término"

### 1 - Objetivos

Corrigir Q08 (desempenho nativo) e Q10 (revisão de dependências, procedência e notices) no build oficial do Ox. Avaliar a adoção do D14 qualificado na [r5 do F0](FECHAMENTO-F0-20261201.md#revisão-r5--2026-12-01) e demonstrar os resultados no produto integrado. Reavaliar o fechamento do F0 conforme a spec e o ADR de fronteira.

### 2 - Requisitos

- Registrar decisão RQ-03 sobre versões, fontes, patches, perfil, manutenção e retorno seguro, conforme o ciclo de atualização adotado.
- Integrar fontes e configuração identificáveis, independentes de `/tmp` e caches experimentais no produto. Vincular manifest, lockfile, grafo, flags, binários e evidência nativa.
- Reobservar cláusulas F0 afetadas pela mudança e preservar observações anteriores com inputs válidos e aplicáveis.

### 3 - Restrições

- NÃO acessar caminhos e representações vedados pela POL-11, inclusive via agentes, ferramentas, Git, caches, logs ou varreduras indiretas.
- NÃO mudar limites, corpus, matriz ou oráculos, nem ampliar a fronteira F0. Usar sessões descartáveis e fixtures. Preservar alterações alheias e observações históricas.
- Permissões: decisão técnica, correção local do produto e validação focada de Q08/Q10, com ADR e documentação afetada. Usar insumos já adquiridos e Cargo offline. Persistência, publicação, stage/commit, downloads de dependências, instalação e verificação completa estão fora do pedido.

### 4 - Critérios de Aceitação

- AC-01: Versões, delta do renderizador, perfil dev e retorno estão decididos e correspondem ao produto | método: revisão independente do ADR RQ-03, fontes upstream exatas, cadeia de patches, manifest, lockfile e metadados e flags Cargo efetivos | esperado: toda mudança tem origem verificável, justificativa e gatilho de revisão, e corresponde ao ADR; diferenças de versão, features ou configuração ficam limitadas às justificadas na decisão.
- AC-02: O build integrado conserva a renderização e as jornadas dos consumidores atuais | método: rebuild offline/locked, testes existentes do workspace, replay dos oráculos da r5, comparação SVG antes/depois de ambos assets em 100/150/200% com e sem filtro pelo pipeline efetivo, negativo textual documentado, jornadas nativas X11 via Xwayland e Wayland e comparação integral do retorno de foco X11 | esperado: checks e jornadas exit 0, 19 testes de raster da r5 aprovados, igualdade RGBA final e de metadados nos controles aplicáveis, rasters SVG não vazios e byte-idênticos ao controle, fallbacks e negativos preservados, zero pixels diferentes no retorno de foco X11; fontes e binário vinculados à matriz.
- AC-03: Q08 passa no build dev oficial nas doze configurações adotadas | método: coletor e workload do ADR de fronteira no host controlado, Wayland e X11 via Xwayland × 100/150/200% × 640×480/900×700 lógico, três aquecimentos, vinte amostras e três janelas ociosas de 10 s por célula, sem compilação concorrente e com recomposição independente | esperado: 12/12 células, máximos de resposta visual ≤120 ms, frame cliente ≤125 ms, RSS amostrado ≤64 MiB e CPU ≤5% de um núcleo em cada janela, todas as amostras válidas preservadas e vinculadas ao build.
- AC-04: Q10 está resolvido para o grafo Linux do build oficial | método: recompor identidades, fontes, features e arestas pelo Cargo.lock e metadata, distinguindo o superset das units efetivamente compiladas e suas features; comparar com os 213 pacotes de referência; conferir procedência, notices aplicáveis e advisories no snapshot oficial disponível, com data, cobertura e diferenças registradas | esperado: origens e notices exatos verificados para fontes alteradas, diferenças explicadas, nenhum aviso aplicável sem disposição, exceção vigente de `ttf-parser` limitada ao escopo aprovado e presença ou ausência da revisão anterior demonstrada no grafo.
- AC-05: Q08, Q10 e o estado do F0 refletem evidência vigente | método: revisão independente do sucessor do mapa P01–P07/Q01–Q13 por cláusula contra a spec e os oráculos, seguida de `validate --task --matrix` e `evidence --check --require-all` focados | esperado: gates exit 0, cada cláusula com estado, cobertura e limites, e qualquer lacuna obrigatória mantém o marco aberto com condição de retomada explícita.

### 5 - Entrega

- Arquivos/saídas: ADR, fontes/manifest/lockfile e configuração efetivos, resultados de checks e ensaios, parecer por AC, mapa F0 sucessor, task, spec e estado do projeto.
- Regra de conclusão: Q08 e Q10 aprovados no build oficial, AC-01–05 APPROVED ou NOT APPLICABLE justificado onde couber, gates focados exit 0 e seção 9 preenchida. Fechar F0 somente com toda cláusula obrigatória aceita e evidência válida. Registrar falhas, condições de retomada e situação da auditoria externa conforme o workflow.

## 2. Esclarecimentos

| Q | Pergunta | Resposta do usuário | AC/etapa afetados |
|---|---|---|---|

Suposições: SUPOSIÇÃO: executar todo o fluxo de correção após a discussão do D14 autoriza sua integração local se a decisão e o aceite técnico a sustentarem. D14 é a base preferencial já qualificada. Manter envelope, host, perfil dev, workload e oráculos do F0. O escopo prevê equivalência do renderizador sem intervenção no layout.

## 3. Especificação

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

## 4. Plano

| Decisão | REQ | Escolha | Alternativa descartada e motivo |
|---|---|---|---|
| D-01 | REQ-01, REQ-02, REQ-04 | ADR local e adoção técnica condicionada à evidência; vendors versionados de iced_tiny_skia 0.14.0 e tiny-skia 0.11.4, patches relativos | Manter 0.14.1 não resolve notice/latência observados; migrar para versão nova exige insumos e avaliação que não estão no pedido |
| D-02 | REQ-01, REQ-02, REQ-03, REQ-04 | Reconstruir pristine→cinco patches D12→engine/test final D14; notices exatos e manifesto integral | Copiar pasta pós-build/cache ou engine isolado perde procedência ou omite API tiny-skia |
| D-03 | REQ-01, REQ-03 | Dev debug0; tiny-skia opt3 e iced_tiny_skia opt3; app opt0; freeze dev normal antes de native/test; separar variante de coleta | Release/opt3 global altera mais variáveis; binário após native-compile tem features instrumentais a explicar |
| D-04 | REQ-02 | Reexecutar dezenove testes, vinte RGBA integrais, doze controles D2 e dezesseis metadados; negativos/fallbacks retidos e jornadas reais | Screenshot geral ou novo limiar de pixels não observa equivalência exigida |
| D-05 | REQ-03 | Doze células atuais, 3 warmups/20 amostras/3 janelas ociosas; build congelado, sem Cargo concorrente e recomposição independente | Piloto crítico/rerun seletivo não cobre a matriz nem substitui máximo reprovado |
| D-06 | REQ-04 | Grafo bruto e comparação normalizada separados; revisão de notices/unsafe/nativo/advisories do snapshot oficial retido | Só dependências diretas ou scanner sem base não cobre Q10; revisão offline não representa atualização online |
| D-07 | REQ-02, REQ-05 | Contar linhas elegíveis dos patches locais dos forks como componente próprio na cobertura alterada; relatório total próprio separado, exclusões explícitas | Excluir automaticamente toda pasta vendor ou aplicar todo upstream como código próprio mascara denominador e responsabilidade |
| D-08 | REQ-01, REQ-02, REQ-03, REQ-04, REQ-05 | Inventário de retenção/input por cláusula e sucessor P01–P07/Q01–Q13; independente revisa material real e gates focados | Apenas ligar o mapa r5 não prova validade dos inputs que desapareceram |
| D-09 | REQ-01, REQ-02, REQ-04 | Desabilitar features text/system-fonts/memmap-fonts de resvg no fork e manter raster-images, ajustando o cache SVG ao contrato atual dos dois assets embutidos | Manter rustybuzz no executável exige disposição de risco adicional ausente; remover SVG inteiro perderia a marca vigente; fonte nova exige qualificação própria |

ADR: `docs/decisions/integracao-d14-f0-20261202.md`.

Skills lidas:

| SKILL.md | Motivo | Contribuição |
|---|---|---|
| `.codex/skills/prompt/SKILL.md` | Raiz, etapas 1–2 | Critérios observáveis e regra de término |
| `.codex/skills/software-delivery/SKILL.md` | Planejador, promoção local e inputs | Fontes, patches, notices, perfil, freeze e correspondência entre material e binário; referências build-inputs-and-trust e release-and-state lidas |
| `.codex/skills/rust/SKILL.md` | Planejador, integração Cargo | Pins existentes, workspace, overrides por pacote, checks offline e limitações de versão |
| `.codex/skills/iced-engineering/SKILL.md` | Planejador, compositor Iced | Preservação de raster, transform/clip/cache, fluxo nativo e foco; sem layout novo |
| `.codex/skills/software-testing/SKILL.md` | Planejador, estratégia/oráculos | Regressões, negativos, igualdade integral e cobertura; referência visual-regression lida |
| `.codex/skills/performance-engineering/SKILL.md` | Planejador, Q08 | Workload, fronteiras, identificação de configuração e validade das doze células; referência changes-and-comparisons lida |
| `.codex/skills/application-security/SKILL.md` | Orquestrador, risco de dependência novo | Avaliação dos consumidores, retirada da dependência sem disposição vigente e verificação dos efeitos permitidos |

Orquestrador também leu software-delivery e performance-engineering, incluindo referências de build, promoção, medição e comparação.

A raiz leu prompt, iced-engineering e performance-engineering, incluindo as referências de responsividade e medição, para critérios e coleta nativa.


## 5. Itens de trabalho

Prefixo da nova evidência: `sdd/tasks/INTEGRACAO-D14-20261202/`. Um dono por arquivo:
implementador para produto e implementation/; raiz para gui/ e project.md;
orquestrador para ADR, task, spec e decisões abertas; verificador só verification/.
Não subdelegar os especialistas. Registrar snapshots pré/pós e recusar divergência
inesperada antes de sobrescrever. Manter cada path nominal autorizado.

| Item | D | Arquivos (dono) | Depende de | Teste | Pronto quando | Skill |
|---|---|---|---|---|---|---|
| T-01 | D-01 | application/vendor/iced_tiny_skia-0.14.0/, application/vendor/tiny-skia-0.11.4/, implementation/source-* (implementador); ADR (orquestrador) | Gate etapa 6; fontes exatas qualificadas disponíveis por recuperação offline comprovada ou aquisição autorizada separadamente | SHA/publicação/VCS/notices, replay exato patches, comparação fontes AC-01, AC-02, AC-04 | Fontes reconstruídas, notices próprios e nenhum runtime path em /tmp/cache; todas diferenças identificadas | `software-delivery` |
| T-02 | D-03 | application/Cargo.toml, Cargo.lock e implementation/build-* (implementador) | T-01 | metadata/build offline, perfis/features efetivos, lock e freeze normal AC-01, AC-03 | Overrides/paths/exclude declarados e lock resolvido; dev normal congelado antes de native/test e entregue à raiz | `software-delivery` |
| T-03 | D-02 | Módulos cfg(test) do vendor e implementation/raster-*; cópia instrumental nominal/helper/native/collector (implementador) | T-01, T-02; sem concorrência com janelas cronometradas | fmt/check/Clippy/test workspace, renderer f0_ e patches tiny-skia; 19 testes/20 RGBA/12 D2/16 metadados AC-01, AC-02, AC-03 | Checks exit 0 sem skip inexplicado; negativos preservados; freeze variante instrumental/nativa/helpers/coletor entregue cedo com bindings | `rust` |
| T-04 | D-06 | implementation/dependencies-* e notices dos novos vendors (implementador) | T-01, T-02 | Recompôr metadata Linux atual versus 213 históricos e pré-integração, inclusive SVG; seleção sobre árvore RustSec completa; sources/arestas/features/licenças/native/unsafe AC-04 | Ausência 0.14.1 no grafo efetivo demonstrada; novos pacotes/notices e todos deltas explicados, riscos aplicáveis dispostos no escopo existente | `software-delivery` |
| T-05 | D-04 | gui/journeys/ e gui/focus/ (raiz) | Freeze T-02, T-03 | Sucesso/falha/verificação/cancelamento/reap/stale, Tab/Shift+Tab e comparação integral do retorno de foco em X11; jornada Wayland AC-02 | Estados e binários correlacionados, exits0 e foco com zero pixels diferentes sem tolerância nova | `software-testing` |
| T-06 | D-05 | gui/matrix/, gui/manifest, gui/report (raiz) | T-02, T-03, T-05; Cargo parado | 12 células instrumentais com resposta/frame/RSS/CPU e ponte comprovada para dev normal; correlação PID/geometria, 36 warmups, 240 medições e 36 janelas AC-03 | Todas configurações observadas e limites satisfeitos; deltas somente timer/geometria, features/flags/renderer iguais ao dev normal | `performance-engineering` |
| T-07 | D-07 | implementation/coverage-* e implementation/impact-* (implementador) | T-01–04; sem concorrência com janelas cronometradas | Cobertura total e alterada com numerador/denominador/mapeamento; precondições e dependências das cláusulas AC-02, AC-05 | Deltas próprios elegíveis dos forks medidos com alvo >=80% ou exceção nominal justificada; lacunas críticas não dispensadas; observações antigas válidas identificadas | `software-testing` |
| T-08 | D-08 | verification/ (verificador independente) | T-01–07 por AC | Revisão real ADR/fontes/patches/grafo/perfis; replay renderer; recomposição nativa e revisão por cláusula AC-01, AC-02, AC-03, AC-04, AC-05 | Parecer por AC com método, material/oráculo/configuração, observação e limites; sem aceitar apenas declarações/logs como execução própria | `software-testing` |
| T-09 | D-08 | task, clause-successor.md, spec f0-gate, docs/decisions/open-questions.md e ADR final (orquestrador); sdd/project.md (raiz) | T-08 | validate --task --matrix, spec focada e evidence --write/--check --require-all, revisão das 20 cláusulas AC-05 | Estados e pendências coerentes, gates exit 0 e seção9 precisa; fechar F0 só com todas cláusulas obrigatórias aceitas | nenhuma: integração conforme workflow |
| T-10 | D-09 | vendor renderer Cargo.toml, vector.rs, teste SVG e notices, Cargo.lock, implementation/svg-* e novos frozen (implementador); ADR (orquestrador) | T-01–04 e revisão de consumidores | Grafo efetivo sem rustybuzz, comparação integral de ambos assets em 3 escalas com/sem filtro, negativo textual e novo freeze AC-01, AC-02, AC-04 | Consumidores vigentes preservados por raster, limite de texto SVG explícito, grafo/notices/build revistos e todos controles anteriores conservados | `software-testing` |

T-01–03 devem entregar **fontes/configuração e frozen normal/instrumental cedo**;
antes de Cargo, informar a raiz e coordenar exclusividade durante janelas cronometradas. T-04
pode iniciar por inspeção enquanto GUI mede, mas metadata/Cargo e cobertura com
carga relevante não concorrem com janelas cronometradas. Preparação e controle funcional podem avançar com carga limitada e condições ambientais registradas. Atribuir nenhuma escrita
de gui/project ao implementador. Os nomes de itens acima cobrem todas decisões;
o escritor integra antes de executar a matriz derivada.

A matriz segue a instrumentação de geometria e timer do protocolo F0 adotado. A ponte com o dev normal exige inventário de deltas, perfis, features e código efetivos. O freeze normal antecede native/test. As jornadas usam também o build normal. Divergência relevante de configuração requer diagnóstico antes de atribuir a medição ao produto.

A integração parte dos fontes atuais, com navegação e SVG presentes. O baseline experimental fornece somente os dois forks e seus oráculos. A revisão de Q10 cobre todo o grafo atual, inclusive dependências SVG preexistentes. A recuperação offline das fontes upstream é aceitável mediante confronto byte-exato com os bindings publicados retidos, com omissões de arquivos sem uso registradas.

Adição de T-10 antes do aceite: o grafo SVG atual alcança rustybuzz por usvg/text. A raiz identificou RUSTSEC-2026-0206 como unmaintained sem correção publicada. Implementador e verificador inspecionaram independentemente os consumidores atuais, encontrando somente os dois SVGs embutidos em identity.rs, ambos formados por contornos e sem texto SVG. O ADR registra a restrição do fork a esse contrato e o gatilho para qualquer consumidor futuro de texto SVG. Reexecutar T-02–08 afetados depois de T-10, com frozen novo, conservando os anteriores como controles.


Disposição de precisão do grafo D-09: metadata e lock conservam rustybuzz pela aresta opcional inativa de iced_wgpu/svg. T-10 exige ausência nas units efetivamente compiladas e features finais; o superset continua inventariado em Q10, com a disposição de inatividade demonstrada.

## 6. Coerência

Matriz (`validate.py --matrix`): exit 0, registro em `gates/matrix-plan.log` e `gates/matrix-plan.json`. A primeira passagem retornou exit 1 por múltiplos IDs na coluna D e células Skill ausentes. A atribuição foi normalizada para uma decisão principal por item e sete células por linha, mantendo cobertura semântica e os critérios.

Após a descoberta do advisory rustybuzz e a disposição D-09/T-10, o gate foi repetido com exit 0 em `gates/matrix-svg.log` e `gates/matrix-svg.json`, antes de implementar a restrição SVG.

Conflitos com POL/GOV/RQ: nenhum identificado. RQ-03 atendida pelo ADR dedicado. Escopo de gate inspecionado em validate.py e sddtask.py, usando somente task nominal, autoridades/templates/skills explícitos e inputs nominados. Sem gate global.

## 7. Execução

| Item | Arquivos alterados | Teste executado | Exit | Observação |
|---|---|---|---|---|
| T-01 preflight | preflight/recover-renderer.py, renderer-recovery.json; fontes nominais em /tmp/oxd14-pristine | Recuperação dos 15 membros e LICENSE por deltas retidos e confronto com upstream-bindings; replay independente e patches em verification/ | 0 | Fontes recompostas byte-exatas, 14 blobs de origem confirmados. Container .crate histórico ausente e identificado como limite. |
| T-01 integração | Dois vendors, manifests e notices locais; implementation/source-integration.json | Cinco patches D12 sem fuzz e dois deltas D14 contra snapshots finais; revisão independente dos vendors | 0 | Controle de origem e do delta local preservados. Nova revisão SVG será vinculada a material sucessor. |
| T-02 controle inicial | Cargo.toml, Cargo.lock, CARGO_HOME delimitado, frozen normal e instrumental anteriores ao SVG restrito | metadata e build workspace/bins locked/offline, comparação de perfis/features antes de native/test | 0 | Cache composto de entradas nominais checksum-qualificadas. Arestas Windows preexistentes preservadas após primeira resolução intermediária. |

| T-10 SVG | Renderer Cargo.toml/vector.rs e teste f0_svg; implementation/raster-svg-* | Pipeline Cache::draw, 2 assets × 3 escalas × com/sem filtro; negativo textual com Inter explícita no controle | 0 | 12 RGBA e 12 metadados byte-idênticos, rasters não vazios; verificador recompôs buffers e fontes. SVG textual deixa de ser suportado conforme ADR, sem mudar texto da UI. |
| T-02/T-03 freeze final | implementation/final/ e /tmp/oxd14-final-frozen/artifact.json | Builds locked/offline normal e instrumental antes de testes nativos; confronto das units, perfis/features e deltas de medição | 0 | Novos freezes preservam controles anteriores; resvg somente raster-images e usvg sem text nas units. Root recebe artefato para jornadas/matriz; Cargo pausado na janela cronometrada. |
| T-04 complemento notices | preflight/zune-notices.json, textos LICENSE-ZLIB e bindings API | Consulta textual primária pinada nos commits VCS dos dois crates; igualdade raw/API-base64 e SHA1 blob, mais SHA256 | 0 | Escolha Zlib do OR declarado; textos818 bytes coincidem nos commits exatos. Copyright/headers de cada publicação conservados. Sem download de pacote. |
| T-04 complemento advisories | preflight/rustsec-new-bindings.json e três bodies RustSec | Consulta textual no mesmo commit oficial retido; comparação de tamanho/blob com árvore completa | 0 | base64/rgb em faixas corrigidas; rustybuzz inativo no build final, ainda inventariado no superset. Snapshot não afirma atualidade após 2026-12-01. |

| T-08 equivalência independente | verification/renderer-* e /tmp/oxd14-v-raster | Execução própria do binário renderer atual com env explícito e confronto integral com controles | 0 | 21 testes aprovados: 19 anteriores e 2 SVG; 20 RGBA D12, 12 controles D2, 16 metadados e 12 SVG iguais. |
| T-08 ponte independente | verification/bridge-independent.json, bridge_replay.py | Leitura real de 380 fontes normais e 393 instrumentais, rebuild bindings e confronto das 210 units/181 pacotes | 0 | Mesmos perfis/features; delta somente geometria/timer e binding de winit. Native posterior altera desktoptest/coletor. |
| T-08 advisories independente | verification/advisories-independent.json | Seleção própria sobre 2667 entradas de árvore e conferência dos 33 bodies/35 comparações | 0 | 31 faixas corrigidas, 2 não afetadas; ttf-parser ativo com disposição vigente e rustybuzz inativo nas units. |

| T-03 checks finais | implementation/checks-*.json/stdout/stderr | fmt --all --check; check/clippy workspace all-targets locked/offline; testes workspace; Clippy renderer+ox-ui; 61 testes lib tiny-skia; build dos exemplos de medição | 0 | Sete comandos passaram. Oito avisos upstream tiny-skia retidos exigem atribuição explícita; sete testes desktop requerem sessão própria, e helper subprocess é exercitado pelos testes pais. |

| T-07 cobertura | implementation/coverage-summary.json e brutos LLVM/LCOV | Workspace all-targets e renderer instrumental; união por arquivo/linha, delta contra pristine e exclusões cfg(test) explícitas | 0 | Implementador mede 646/767 linhas alteradas próprias dos forks (84,224%) e 3536/5232 de produção própria (67,584%); convenção ampla comparável também registrada. Recomposição independente pendente. |
| T-08 controles próprios | verification/controls-independent.json e controls-*.log | Execução independente dos binários atuais Host 5, Runtime 4, Engine 14 e Controller 4 | 0 | 27 testes, zero ignorados; negação de efeitos, cancelamento/reap/socket, stale, FIFO e reinício sem aceite. Tempos funcionais não entram em Q08. |
| T-07 backend/histórico | implementation/backend-current-binding.json e corpus congelado nominal | Backend 3 warmups/20 amostras e 3 históricos com 2 inputs de15 MiB em janela exclusiva sem Cargo/cobertura | 0 | Binários/inputs conferidos pré/pós; replay próprio confirmou os limites, incluindo recusa de 128 MiB. |

| T-06 matriz final | gui/matrix, matrix-runner.py e matrix-execution.json | Doze células com o frozen instrumental final, sem Cargo concorrente; recomposição independente dos brutos | 0 | 12/12,240 medidas,36 aquecimentos e36 janelas. X11 máx 98,351768 ms/68,863963 ms/40764 KiB; Wayland 68,526899 ms/48,122479 ms/55516 KiB; CPU 0% à resolução do contador. Vínculos finais em revisão. |
| T-05 predecessor de jornadas | gui/journeys e artefato final original | Seis casos X11 e jornada Wayland; revisão independente do vínculo do executável no cancelamento | 0; vínculo inconclusivo | O caso held/cancel copiava um app por caminho compile-time não coberto pelo digest do normal frozen. Não sustenta cancelamento canônico; logs permanecem como predecessor. |
| T-03 correção de harness | implementation/native-cancel-* e novo /tmp/oxd14-native-cancel-frozen/artifact.json | Novo desktop test com mesmo código/asserts/timeouts, exceto picker OX_F0_BINARY e helpers irmãos; rustc --test reutilizando rlibs nominados | 0 | Apps normal/instrumental e coletor copiados byte-idênticos; sem rebuild/mudança do produto. Fonte/configuração/extern e vínculo em revisão independente; jornadas completas repetidas em gui/journeys_rebound. |

Falhas e tentativas abandonadas: a primeira chamada de gravação final combinou opções mutuamente exclusivas --write/--check e saiu 2, sem gravar hashes; o sucessor as executou sequencialmente, conforme gates/final-usage-error.json. O gate intermediário matrix-nongui retornou exit 1 porque o parecer parcial APPROVED ainda não tinha hashes finais. Os estados registrais foram mantidos UNVERIFIED até estabilizar os inputs; o parecer técnico favorável foi preservado separadamente. erro de formato inicial da matriz corrigido antes da implementação. Archive temporário ausente, com fontes recuperadas offline e verificadas pela raiz em `preflight/renderer-recovery.json`. Primeiro update offline encontrou resvg ausente no cache antigo e retornou 101. A composição nominal dos caches já adquiridos resolveu o insumo. A resolução intermediária alterou três arestas Windows e foi conservada como tentativa; os bytes dessas arestas foram restabelecidos e metadata/build locked passaram. O grafo SVG revelou rustybuzz unmaintained e exigiu D-09 antes do aceite. O primeiro controle textual SVG não encontrou fonte no host; o setup de teste passou a carregar explicitamente a Inter já retida, e o negativo foi reexecutado antes/depois da mudança. A falha e os erros iniciais de seleção de features/workspace foram preservados em raster-svg-control-*-failure.*. A primeira instrumentação ampla de cobertura ativou cfg(coverage) incompatível com stable em tiny-xlib (E0554); o método foi corrigido com wrapper dep-coverage limitado ao código próprio e aos dois forks. O relatório padrão omitiu o objeto de teste da dependência excluída, exigindo exportação LLVM explícita do renderer com o mesmo profdata; tentativas e brutos foram preservados. O primeiro agregado gráfico passou funcionalmente, mas a revisão detectou vínculo insuficiente do app usado pelo teste held/cancel. A correção ficou restrita ao picker do harness; a tentativa standalone Cargo registrou E0433 por ox_ui ausente e foi substituída por rustc --test com os rlibs já qualificados. Produtos e matriz permaneceram invariantes; o sucessor repete todas as jornadas.

## 8. Validação

Parecer técnico e parecer complementar dos gates integrados. AC-01–05 aprovados; inputs estabilizados e hashes preservados. O parecer complementar sucede a pendência administrativa de AC-05, sem alterar produto ou oráculos. Inputs derivados conservam comandos nos relatórios e limites de inspeção/recomposição no parecer.

| Input | Caminho ou saída | Papel | SHA-256 |
|---|---|---|---|
| I-1 | `application/vendor/iced_tiny_skia-0.14.0/src/engine.rs` | material | `63bd9cecee35d1f4042a3fb4180377e23f0df3731e21f32edf21c90784f45c14` |
| I-2 | `application/vendor/iced_tiny_skia-0.14.0/src/layer.rs` | material | `d5f3dd037620fabd7f55b4792820f6357c18a2dfb6fa80e77511fb54f148afa9` |
| I-3 | `application/vendor/iced_tiny_skia-0.14.0/src/vector.rs` | material | `39f60620e6c09d2ad565b8109dbcac1057c1f0367cf898c6856f54c3dc7853ec` |
| I-4 | `application/vendor/iced_tiny_skia-0.14.0/src/lib.rs` | material | `636de6b8c40980117674fe6ad1bac281cbd4d40207ededd090ad588b2be6b6e0` |
| I-5 | `application/vendor/tiny-skia-0.11.4/src/painter.rs` | material | `f4b6fca26db3a799883a67432f2db418f1e8b0a8e1963aa8f1610575ee4edaef` |
| I-6 | `application/vendor/tiny-skia-0.11.4/src/pipeline/blitter.rs` | material | `cd73bfad362b51c35b7815c76c7041ae869f64d32adf1ee4312e4c9b5cf0deba` |
| I-7 | `application/Cargo.toml` | configuração | `a288d09e05e71801034ff82747d5d9864e0bbc8af7b574641395a80d232dc845` |
| I-8 | `application/Cargo.lock` | configuração | `c3066acf099183b579ed4591eb3555ade7198b9fac1485b95027def8c8b480dd` |
| I-9 | `application/rust-toolchain.toml` | configuração | `d13306be0ecda81ce779baa290ffb417380d525928477f16200884b5169cca33` |
| I-10 | `sdd/tasks/INTEGRACAO-D14-20261202/implementation/source-integration.json` | material | `e52004743102b7ea91c94b02141d67ec4d6232382be7f87cb0acafbcadaedfae` |
| I-11 | `sdd/tasks/INTEGRACAO-D14-20261202/implementation/source-svg-change.json` | material | `f27b04847165cb132a04ead7083432a4e0de833004c19be95e7c8ad5fa88d385` |
| I-12 | `sdd/tasks/INTEGRACAO-D14-20261202/implementation/final/build-normal-pre-inputs.json` | configuração | `e1ea2eedf2a23b233aeda44bbac0a87f6c891364df6c6e0015ccd815d366c4d6` |
| I-13 | `sdd/tasks/INTEGRACAO-D14-20261202/implementation/final/build-instrumental-pre-inputs.json` | configuração | `bb9519f6188c9473cdcf2a66897982403b50117798701170c5edefc3491a5e8e` |
| I-14 | `sdd/tasks/INTEGRACAO-D14-20261202/verification/origin_replay.py` | oráculo | `0cafb9eaa935d37704f0d4fa76105d18bf9fc01623536fc306f60c695ec89488` |
| I-15 | `sdd/tasks/INTEGRACAO-D14-20261202/verification/patches_replay.py` | oráculo | `36506e9f64d2cebe397eaa1ccd3c1545629dfbb384780f6b98b10238d0d36444` |
| I-16 | `sdd/tasks/INTEGRACAO-D14-20261202/verification/bridge_replay.py` | oráculo | `26a29c56074935895d6500960e21fa7e1b5a2586223d11c0aa55289afc941f72` |
| I-17 | `sdd/tasks/INTEGRACAO-D14-20261202/verification/origin-independent.json` | material | `eb3257aa16a559a3eb46b54b1a54fb1057d0d4cc255bd3e72dcd704e243fa7e3` |
| I-18 | `sdd/tasks/INTEGRACAO-D14-20261202/verification/patches-svg-final-independent.json` | material | `56bcb4c6791442b7266cb547c8cbe9f76b5f4864cf2efad1fefe937ca351bcb7` |
| I-19 | `sdd/tasks/INTEGRACAO-D14-20261202/verification/bridge-independent.json` | material | `38a892a97e0f7914c255ae25403b00dbb515a5581f18ce196fa2703f46431cea` |
| I-20 | `docs/decisions/integracao-d14-f0-20261202.md` | oráculo | `1479d7fd6df369394078e159b6159ae55fcd78d463f54450de2a8ef8d1663f99` |
| I-21 | `sdd/tasks/INTEGRACAO-D14-20261202/verification/renderer_replay.py` | oráculo | `edfbb992ec02513f6a7c6f9e6d565fcb26fed73efbf90e3ca3958c6f8197f2af` |
| I-22 | `sdd/tasks/INTEGRACAO-D14-20261202/verification/renderer-independent.json` | material | `e44cf556fbf45c9c83bc4538d2a76432ca1cbb0d649abe449d465b500eca1d36` |
| I-23 | `sdd/tasks/INTEGRACAO-D14-20261202/verification/svg-independent.json` | material | `db78f61a951c0398c20e8172440d98332dae3f4fd56727e7810c2680772810e5` |
| I-24 | `sdd/tasks/INTEGRACAO-D14-20261202/implementation/raster-final-test-artifact.json` | configuração | `b0dd2f9d10f438e2876cfc3e0c58220b05626c82ccb71bc329c97943598a8498` |
| I-25 | `sdd/tasks/INTEGRACAO-D14-20261202/implementation/checks-summary.json` | material | `2536562c2ed7583d8f93843e5370396d4bb61eb2e6ff04f9fe9ff049c9a39e9f` |
| I-26 | `sdd/tasks/INTEGRACAO-D14-20261202/implementation/dependencies-report.md` | material | `bee093045599bdb98de95e97ae72c21a13e8d0be55df19e9a3f984cb0725641a` |
| I-27 | `sdd/tasks/INTEGRACAO-D14-20261202/implementation/final/dependencies-metadata-final.stdout` | material | `172622177ec65cd498bca36faed7896a91859fcb4923ad69eb5fd32da05bff58` |
| I-28 | `sdd/tasks/INTEGRACAO-D14-20261202/implementation/dependencies-identities-notices.json` | material | `9114db18366b58d79822e71249705c397bbfb921991838ff0bb6ade80589cad9` |
| I-29 | `sdd/tasks/INTEGRACAO-D14-20261202/verification/graph_replay.py` | oráculo | `1a291f7b7375e82eeab0e3f30d67649ce5aa1079cd9e7bfa3b42ed6e966bac1e` |
| I-30 | `sdd/tasks/INTEGRACAO-D14-20261202/verification/advisories_replay.py` | oráculo | `5be0f3a1b19655396b8d6d12302012854c4245bae823b5d179f310b982f8baa5` |
| I-31 | `sdd/tasks/INTEGRACAO-D14-20261202/verification/notices_replay.py` | oráculo | `12797fa0143ec903d7e8c3ae894549af0ea1b81036b08734f640a397994d5e0b` |
| I-32 | `sdd/tasks/INTEGRACAO-D14-20261202/verification/inherited_notices_replay.py` | oráculo | `76830fc290a0bed89377885a50486e802ea503488a6e138a6585a4d502c36681` |
| I-33 | `sdd/tasks/INTEGRACAO-D14-20261202/verification/advisories-independent.json` | material | `fe97d763cd4d5029e447001a4847267ae15ccba13fcd972b4855dafcc6a36953` |
| I-34 | `sdd/tasks/INTEGRACAO-D14-20261202/verification/notices-retention-independent.json` | material | `c0de6973a9bdecf2c7ad9c61de5fdbe745ebfe4a376e593eb6fd817e125f621b` |
| I-35 | `sdd/tasks/INTEGRACAO-D14-20261202/implementation/dependencies-actual-build.json` | material | `d0dba5f6ab2490d825579cc58f26a30fa99a45445784b6d4564f850a5ddb906d` |
| I-36 | `sdd/tasks/FECHAMENTO-F0-20261201/r2/dependencies/sources/tree.json` | oráculo | `d780ae772c75fce4892b557100ee12efc160a8e5f485709a85184e38b7299410` |
| I-37 | `sdd/tasks/INTEGRACAO-D14-20261202/implementation/coverage-summary.json` | material | `b14992af37abacb122e6e1318eebc17957905126a2c95a2ecd84b5210a6c121a` |
| I-38 | `sdd/tasks/INTEGRACAO-D14-20261202/verification/backend-independent.json` | material | `6861a9e7b835a1745027fb139079be349f609ff4e898469f32f6ee6912b38341` |
| I-39 | `sdd/tasks/INTEGRACAO-D14-20261202/verification/backend_replay.py` | oráculo | `ce418f4dca2bd7fbb262d75273922c89a8c2befdbe67a7a1786846fbce1b8f57` |
| I-40 | `sdd/tasks/INTEGRACAO-D14-20261202/verification/controls-independent.json` | material | `34708fc69d14c27acd4e2fca11e409cd8c5b44286eb84c38701a7fe841ce440b` |
| I-41 | `sdd/tasks/INTEGRACAO-D14-20261202/verification/controls_replay.py` | oráculo | `c63d64b6744cd439e0655a824ed58c10a7b1c07439ab2d9230826f04955d991a` |
| I-42 | `sdd/tasks/INTEGRACAO-D14-20261202/clause-successor.md` | material | `95aa765583d014608c6ad7d2ad2f4f4b73903a0f7d1283007005c755e4309076` |
| I-43 | `sdd/specs/f0-gate.md` | oráculo | `2b3007de781b63702299b42e47b24b0147fe31f6c23a3e1daaa81a32888871b0` |
| I-44 | `docs/decisions/f0-boundary-20261102.md` | oráculo | `31eed4f9f33f5a78068867b084b20f59d36491e270f581472ab3ad05b5bb82b3` |
| I-45 | `sdd/tasks/INTEGRACAO-D14-20261202/verification/review.md` | material | `d443ce99ed5e1b91b4bd74bb86929eee155d13ac070102af13789ba12787c16a` |
| I-46 | `sdd/tasks/INTEGRACAO-D14-20261202/verification/source-impact-independent.json` | material | `97394fb25b14b2906afa43870eda6b6ff033f8c86aa00c1dc54c8629ef24e355` |
| I-47 | `sdd/tasks/INTEGRACAO-D14-20261202/implementation/retained-large-artifacts.json` | material | `445eabdd6f9ed504f09e0fcb21ccbb789ad05ae6e0f614d640b888865f2109db` |
| I-48 | `sdd/tasks/INTEGRACAO-D14-20261202/implementation/implementation-report.md` | material | `b14e768e32201b20ca0d497118cc1963c1f824a7bc1d7bfb2b48b967e0082a3d` |
| I-49 | `sdd/tasks/INTEGRACAO-D14-20261202/implementation/coverage-report.md` | material | `ec7f604e156c3cced8889506827007ae60ff43f40b3bd1d2e99a62a449b132c2` |
| I-50 | `sdd/tasks/INTEGRACAO-D14-20261202/implementation/delivery-manifest.json` | material | `89004307268b6aac7c86f62669802cfab1481e0b1d40500dd7921aa47478bc40` |
| I-51 | `sdd/tasks/INTEGRACAO-D14-20261202/implementation/source-final-bindings.json` | material | `cedd94c0637fd4e1a334ed2ddeb18b7c8851797548948c3554fb8f156446097e` |
| I-52 | `sdd/tasks/INTEGRACAO-D14-20261202/implementation/attempts.json` | material | `3060bc98ea0e6c674f4cf6491a70986a5bfc02f967f56d250a3978acae9d8dfd` |
| I-53 | `sdd/tasks/INTEGRACAO-D14-20261202/verification/coverage_replay.py` | oráculo | `9450fbcc00f324b1c59bcfeb3a5408b0dde0c436f742179c6b7e0c89a1b70df8` |
| I-54 | `sdd/tasks/INTEGRACAO-D14-20261202/verification/coverage-independent.json` | material | `ee381cde7579ecc8868aa6484a3c8e6936bed19a03ce8155654c51a2881f4c12` |
| I-55 | `sdd/tasks/INTEGRACAO-D14-20261202/gui/matrix/summary.json` | material | `8a35bd368809d9c889041c2a3c17d9497a1a5fae881372a7274f16a531751603` |
| I-56 | `sdd/tasks/INTEGRACAO-D14-20261202/gui/matrix/manifest.json` | material | `9446ec9e97e1de93eb805658c94509270ad1a7abbbc0464e399a3131e334c787` |
| I-57 | `sdd/tasks/INTEGRACAO-D14-20261202/gui/matrix-runner.py` | oráculo | `ee872f2c7fcb7b0bd66bf55e5ce65e11b5dd109f5779be77fb169fcf1d9e59d7` |
| I-58 | `sdd/tasks/INTEGRACAO-D14-20261202/gui/matrix-execution.json` | configuração | `6d3fc762debb29e43e48548d621bf6994fd3341b718ff088b98e4afaf9723afb` |
| I-59 | `sdd/tasks/INTEGRACAO-D14-20261202/gui/matrix-report.md` | material | `111fa9556604d6e6c03156f934e7d33b4021766f1f3cb6f30bd685bf26c33139` |
| I-60 | `sdd/tasks/INTEGRACAO-D14-20261202/implementation/native-cancel-binding.json` | material | `f8628c2c86ef97d3416f7821ecd3f74a9f5f113331c7061b5dc51394ba60a11a` |
| I-61 | `sdd/tasks/INTEGRACAO-D14-20261202/implementation/native-cancel-delivery.json` | material | `582e305ae33d9381cf09f99522ddb70ab5a6dc156842bde30d93b704f66e68c3` |
| I-62 | `sdd/tasks/INTEGRACAO-D14-20261202/implementation/native-cancel-report.md` | material | `4142194ea12fddc27b4a851016f71ba7728015b03b2d0886d74843e9fc40c661` |
| I-63 | `sdd/tasks/INTEGRACAO-D14-20261202/gui/journeys_rebound/summary.json` | material | `ebeda09ebc514f0c8d75f3f40a6ff4f574e2d69dd378edfbf74bb76fe121d134` |
| I-64 | `sdd/tasks/INTEGRACAO-D14-20261202/gui/journeys_rebound/manifest.json` | material | `f313dfb08ecfffcae1b2edc34b237e5d930c51422bf637c645ee9257f84a54a9` |
| I-65 | `sdd/tasks/INTEGRACAO-D14-20261202/gui/native-round.py` | oráculo | `22e7eeb0fb625e6b58bca5f1043932fe1952ccfd0b77df223af78d56276ef488` |
| I-66 | `sdd/tasks/INTEGRACAO-D14-20261202/gui/journeys-report.md` | material | `bbe37dd95fcceec77999edd2a4335a81db615e2aa14a2a1266e75de84b1b837b` |
| I-67 | `sdd/tasks/INTEGRACAO-D14-20261202/verification/native_rebound_replay.py` | oráculo | `772e2bb86a1ddd31e5740fc410f6478072f6e16347ef0b66fb44f308d8e13369` |
| I-68 | `sdd/tasks/INTEGRACAO-D14-20261202/verification/native-rebound-independent.json` | material | `c89341569cf847f76100205555442026951c0b9296a6941d75698d9d8f9ec2e0` |
| I-69 | `sdd/tasks/INTEGRACAO-D14-20261202/verification/journeys_replay.py` | oráculo | `c8ce4f8e94e167f1330f5f365680e569d734ecaa8b2500493c3922452f3c727f` |
| I-70 | `sdd/tasks/INTEGRACAO-D14-20261202/verification/journeys-independent.json` | material | `1ea3b5694dfce556e4a88af4f509257845b18fdd060e7de00ef7aad09d6bb241` |
| I-71 | `sdd/tasks/INTEGRACAO-D14-20261202/verification/matrix_replay.py` | oráculo | `354a7138a674e8569710c69ce3d3d4407f04fdc8c1ee90d92d3f04eaea932beb` |
| I-72 | `sdd/tasks/INTEGRACAO-D14-20261202/verification/matrix-independent.json` | material | `8601b422addf834b7076c2a2751c8cdf9f27a892963f86393f3ec8a2bf326069` |
| I-73 | `sdd/project.md` | material | `c93d7b187ce5a72c4ae55217f4ad9704994e18f8afc7ebb5f10c44765267ebff` |
| I-74 | `sdd/tools/validate.py` | oráculo | `1b84cb367e705f711dd485f9f36e29f6d97369f0f4303d7388095e107a7757e2` |
| I-75 | `sdd/tools/sddtask.py` | oráculo | `f520759afc04624e3e0a144966663e19ff250cb28a90e2eebc55747cf4394565` |
| I-76 | `sdd/tasks/INTEGRACAO-D14-20261202/verification/checks-independent.json` | material | `cbbeb381fcacd5f691db7e4ad4fd45aec0dad350618392a5ed9e5864b8d451a0` |
| I-77 | `sdd/tasks/INTEGRACAO-D14-20261202/gui/journeys_rebound/keyboard-before-focus.png` | material | `31d63745c2e0b508cd98ce783b4597bd96f37753f623e9d71d1600530a61b516` |
| I-78 | `sdd/tasks/INTEGRACAO-D14-20261202/gui/journeys_rebound/keyboard-file-focus-backward.png` | material | `31d63745c2e0b508cd98ce783b4597bd96f37753f623e9d71d1600530a61b516` |
| I-79 | `docs/decisions/open-questions.md` | material | `6dbf90911fc1562c9cfbb8c076a9ec9d194712cb326db2832e2ec50a3c1d82e5` |
| I-80 | `sdd/tasks/INTEGRACAO-D14-20261202/verification/final-gates.md` | material | `95760933953d25693b32ddbaeff55a04f4cb0e49ef43917898e02210132a5670` |

| AC | Critério (SHA-256) | Método executado | Inputs | Resultado observado | Estado |
|---|---|---|---|---|---|
| AC-01 | `f3553a38b977a360a83a34307219eeae6b055fd7ca1602c503827645385bb983` | Reconstrução própria pristine/patches/SVG; confronto upstream e leitura real de fontes/perfis/features/frozen, mais revisão do harness sucessor | I-1, I-2, I-3, I-4, I-5, I-6, I-7, I-8, I-9, I-10, I-11, I-12, I-13, I-14, I-15, I-16, I-17, I-18, I-19, I-20, I-45, I-51, I-60, I-61, I-62, I-67, I-68 | Origem/delta/decisão correspondem aos forks; 210 units/181 identidades com mesmos perfis/features. Harness mudou somente picker, app/coletor/helpers byte-idênticos. Archive ausente explícito; sem alegação de rebuild independente bit a bit. | APPROVED |
| AC-02 | `a6fd1e300988a59ba9a3ef71afddc993299e3230817ecc22fc74e747c2f82f94` | Replay próprio renderer 21 e 27 controles, inspeção dos sete checks; recomposição de seis jornadas X11 e Wayland, PPM/PNG integrais e binding corrigido | I-21, I-22, I-23, I-24, I-25, I-40, I-41, I-45, I-48, I-50, I-60, I-61, I-62, I-63, I-64, I-65, I-66, I-67, I-68, I-69, I-70, I-76, I-77, I-78 | 21 testes renderer,20 RGBA/12 D2/16 metadados/12 SVG exatos;27 controles próprios e checks passam. Seis casos X11 e Wayland exit 0;35 raws e30 correlações conferidos; foco 1280×820 zero diferenças. Predecessor sem binding não aprova cancelamento canônico. | APPROVED |
| AC-03 | `0a927a53376f14779c9a26593bc9bd9381cfe7508b169a34297839e4802edddc` | Recompôs ponte fonte/perfil/features e corpus backend/histórico; leu brutos das 12 células e conferiu binários, launcher interno e wrapper externo | I-16, I-19, I-38, I-39, I-44, I-45, I-55, I-56, I-57, I-58, I-59, I-71, I-72 | 12/12,240 medidas,36 warmups,36 janelas. X11 máx 98,351768 ms/68,863963 ms/40764 KiB; Wayland 68,526899 ms/48,122479 ms/55516 KiB. CPU 0% à resolução do contador. Backend/histórico atuais também passam. | APPROVED |
| AC-04 | `2f1c130c24246a0dfb98a09f6e9f80a753abcd3cb7111f96e6827476262d66c6` | Recomposição própria metadata/units, seleção na árvore RustSec completa, leitura fontes/notices/VCS e revisão native/unsafe | I-7, I-8, I-20, I-26, I-27, I-28, I-29, I-30, I-31, I-32, I-33, I-34, I-35, I-36, I-45 | 239 pacotes/181 compilados/210 units;33 corpos/35 comparações;414 registros de notices conferidos. ttf-parser sob disposição vigente, rustybuzz inativo; nenhum aviso aplicável sem disposição no snapshot 2026-12-01. Sem clearance de distribuição. | APPROVED |
| AC-05 | `648da6e7e8c75b84fef35979b1304f0fc8b5bf08c57eccbac86c6054575b951e` | Integração do mapa 20/spec/decisões/projeto, replays próprios e cobertura recomposta; gates focados executados pelo escritor e repetidos independentemente | I-20, I-37, I-40, I-41, I-42, I-43, I-44, I-45, I-46, I-47, I-48, I-49, I-50, I-51, I-52, I-53, I-54, I-55, I-56, I-58, I-59, I-61, I-63, I-64, I-66, I-68, I-70, I-72, I-73, I-74, I-75, I-79, I-80 | Vinte cláusulas favoráveis; cobertura alterada 646/767=84,224%, totais separados. Matriz/spec/evidence focados exit 0 em ambos contextos; parecer complementar aprova AC-05. Auditoria externa permanece sob o mantenedor. | APPROVED |

Exceção de retenção acima de 1 MiB: o JSON LLVM integral tem 1.520.458 bytes e foi preservado byte a byte em `/tmp/oxd14-retained-large/coverage-own.json`, SHA-256 `e57c48798ca41d7b1ad3570041dc245bdc8e8489d80aaf78bdf59fca0cfa4d24`. Foi gerado por `cargo llvm-cov report --locked --offline --json --skip-functions --output-path /home/rodrigo/Projetos/ox/sdd/tasks/INTEGRACAO-D14-20261202/implementation/coverage-own.json`, no diretório `application/`, com ambiente e exit 0 retidos em `implementation/coverage-own-report.json`. O motivo é permitir recomposição integral de denominadores/linhas; não foi truncado nem dividido para contornar o limite. I-47 registra a relocação e o vínculo. O sumário pequeno não substitui esse bruto na recomposição independente.

Contexto do validador: independente — agente ec_verificador separado do implementador, com execuções e recomposições próprias, sem escrita nos critérios/produto. Auditoria externa permanece sob o mantenedor.



### Observação de AC-05 antes dos gates (obsoletas)

Substituída após execução dos gates do escritor e repetição independente em
`verification/final-gates.md`. Os inputs e o hash do critério permaneceram
idênticos; o novo parecer foi acrescentado como I-80, sem renovar hashes.

| AC | Critério (SHA-256) | Método executado | Inputs | Resultado observado | Estado |
|---|---|---|---|---|---|
| AC-05 | `648da6e7e8c75b84fef35979b1304f0fc8b5bf08c57eccbac86c6054575b951e` | Integração do mapa 20/spec/decisões/projeto com replays próprios e cobertura recomposta; gates focados preparados para execução | I-20, I-37, I-40, I-41, I-42, I-43, I-44, I-45, I-46, I-47, I-48, I-49, I-50, I-51, I-52, I-53, I-54, I-55, I-56, I-58, I-59, I-61, I-63, I-64, I-66, I-68, I-70, I-72, I-73, I-74, I-75, I-79 | Todas parcelas operacionais favoráveis; cobertura alterada 646/767=84,224%, denominadores totais separados. Aceite registrado ainda aguarda observação dos gates e parecer complementar. | UNVERIFIED |

## 9. Fechamento

- Documentação: ADR `docs/decisions/integracao-d14-f0-20261202.md`, spec `sdd/specs/f0-gate.md`, `docs/decisions/open-questions.md` e `clause-successor.md` atualizados. AC-02/05 operacionais da spec têm sucessor atual; critérios documentais herdados conservam seus estados históricos, sem reaceite fora do pedido.
- `sdd/project.md`: atualizado e estabilizado pela raiz; F0 fechado no envelope adotado, Q08/Q10 aprovados. O preflight de persistência conserva a necessidade de aceite do próprio congelamento, sem autorização de implementação neste lote.
- Inputs da seção 8 alterados no fechamento: nenhum. I-80 foi acrescentado como parecer dos gates; observação provisória de AC-05 arquivada, sem renovação de hashes. O parecer técnico, fontes, binários e brutos ficaram estáveis.
- Checks de governança: escritor e verificador executaram matriz focada, spec f0-gate e evidence --check --require-all com exit 0. Comandos e brutos em `gates/*-final-preclose.*`, `gates/preclose-results.json` e `verification/final-gates-execution.json`. A repetição sobre o sucessor administrativo está registrada em `gates/final-results.json`.
- Escopo: task nomeada, spec f0-gate, autoridades/templates e inputs explicitamente nominados; alcance dos validadores/imports conferido. Sem gate global por POL-11 e sem verificação completa. Sem layout novo; o recorte Claro anterior e os controles atuais não são ampliados a outras plataformas ou acessibilidade integral.
- Pendências: nenhuma para os cinco ACs e o fechamento operacional F0. Auditoria externa permanece sob custódia do mantenedor, sem acesso por esta execução. Persistência, distribuição, stage/commit/push e decisões amplas do produto permanecem fora deste aceite.
- Estado final: concluída — AC-01–05 APPROVED, Q08/Q10 resolvidos no build dev integrado e vinte cláusulas tecnicamente aceitas no envelope delimitado, com critérios e oráculos preservados.

## Revisão r2 — 2026-12-04

Motivo: scripts referenciados pelas observações efetivas receberam correções de qualidade na revisão r3 de `VARREDURA-20261204`. A dependência foi mapeada por caminho e os originais foram preservados antes das edições; esta revisão registra a retomada sem renovar a observação histórica.

### 7. Execução

O mapa dos inputs efetivos identifica 5 critérios dependentes dos scripts alterados. Para cada dependência, o SHA-256 dos bytes da transcrição original preservada foi comparado com o hash histórico registrado, com igualdade, e a fonte atual foi constatada diferente. Nenhum caminho ou hash histórico deste registro foi reescrito.

A proveniência está em `sdd/tasks/VARREDURA-20261204/r3/scripts/originals-receipt.json`; cada campo `path` identifica a fonte e `original` identifica a transcrição byte-idêntica em `r3/scripts/originals/`. A correspondência deste registro está em `sdd/tasks/VARREDURA-20261204/r3/governance/script-dependent-retomada.json`. Essas referências documentam preservação; não constituem novo aceite dos critérios.

### 8. Validação

#### Observações vigentes da retomada

| AC | Critério (SHA-256) | Método executado | Inputs | Resultado observado | Estado |
|---|---|---|---|---|---|
| AC-01 | `f3553a38b977a360a83a34307219eeae6b055fd7ca1602c503827645385bb983` | Retomada documental pelo mapa nominal de scripts alterados e conferência dos originais preservados; nenhuma reobservação funcional | — | Scripts históricos I-14, I-15, I-16 mudaram; seus bytes originais conferem com os hashes registrados e permanecem em VARREDURA r3. Reobservar o critério sobre as fontes atuais antes de decidir novamente | UNVERIFIED |
| AC-02 | `a6fd1e300988a59ba9a3ef71afddc993299e3230817ecc22fc74e747c2f82f94` | Retomada documental pelo mapa nominal de scripts alterados e conferência dos originais preservados; nenhuma reobservação funcional | — | Scripts históricos I-21, I-41, I-65, I-69 mudaram; seus bytes originais conferem com os hashes registrados e permanecem em VARREDURA r3. Reobservar o critério sobre as fontes atuais antes de decidir novamente | UNVERIFIED |
| AC-03 | `0a927a53376f14779c9a26593bc9bd9381cfe7508b169a34297839e4802edddc` | Retomada documental pelo mapa nominal de scripts alterados e conferência dos originais preservados; nenhuma reobservação funcional | — | Scripts históricos I-16, I-39, I-57, I-71 mudaram; seus bytes originais conferem com os hashes registrados e permanecem em VARREDURA r3. Reobservar o critério sobre as fontes atuais antes de decidir novamente | UNVERIFIED |
| AC-04 | `2f1c130c24246a0dfb98a09f6e9f80a753abcd3cb7111f96e6827476262d66c6` | Retomada documental pelo mapa nominal de scripts alterados e conferência dos originais preservados; nenhuma reobservação funcional | — | Scripts históricos I-29, I-30, I-31, I-32 mudaram; seus bytes originais conferem com os hashes registrados e permanecem em VARREDURA r3. Reobservar o critério sobre as fontes atuais antes de decidir novamente | UNVERIFIED |
| AC-05 | `648da6e7e8c75b84fef35979b1304f0fc8b5bf08c57eccbac86c6054575b951e` | Retomada documental pelo mapa nominal de scripts alterados e conferência dos originais preservados; nenhuma reobservação funcional | — | Scripts históricos I-41, I-53 mudaram; seus bytes originais conferem com os hashes registrados e permanecem em VARREDURA r3. Reobservar o critério sobre as fontes atuais antes de decidir novamente | UNVERIFIED |

As linhas UNVERIFIED registram ausência de reobservação sobre as fontes atuais. As reprovações e aprovações anteriores continuam preservadas com seu domínio e seus inputs originais. Critérios sem dependência identificada conservam suas observações e limites anteriores.

#### Observações substituídas por alteração de scripts (obsoletas)

Cópias literais das linhas anteriormente efetivas, conservadas também nas camadas de origem. A preservação dos bytes anteriores não recompõe os comandos nem renova suas conclusões.

| AC | Critério (SHA-256) | Método executado | Inputs | Resultado observado | Estado |
|---|---|---|---|---|---|
| AC-01 | `f3553a38b977a360a83a34307219eeae6b055fd7ca1602c503827645385bb983` | Reconstrução própria pristine/patches/SVG; confronto upstream e leitura real de fontes/perfis/features/frozen, mais revisão do harness sucessor | I-1, I-2, I-3, I-4, I-5, I-6, I-7, I-8, I-9, I-10, I-11, I-12, I-13, I-14, I-15, I-16, I-17, I-18, I-19, I-20, I-45, I-51, I-60, I-61, I-62, I-67, I-68 | Origem/delta/decisão correspondem aos forks; 210 units/181 identidades com mesmos perfis/features. Harness mudou somente picker, app/coletor/helpers byte-idênticos. Archive ausente explícito; sem alegação de rebuild independente bit a bit. | APPROVED |
| AC-02 | `a6fd1e300988a59ba9a3ef71afddc993299e3230817ecc22fc74e747c2f82f94` | Replay próprio renderer 21 e 27 controles, inspeção dos sete checks; recomposição de seis jornadas X11 e Wayland, PPM/PNG integrais e binding corrigido | I-21, I-22, I-23, I-24, I-25, I-40, I-41, I-45, I-48, I-50, I-60, I-61, I-62, I-63, I-64, I-65, I-66, I-67, I-68, I-69, I-70, I-76, I-77, I-78 | 21 testes renderer,20 RGBA/12 D2/16 metadados/12 SVG exatos;27 controles próprios e checks passam. Seis casos X11 e Wayland exit 0;35 raws e30 correlações conferidos; foco 1280×820 zero diferenças. Predecessor sem binding não aprova cancelamento canônico. | APPROVED |
| AC-03 | `0a927a53376f14779c9a26593bc9bd9381cfe7508b169a34297839e4802edddc` | Recompôs ponte fonte/perfil/features e corpus backend/histórico; leu brutos das 12 células e conferiu binários, launcher interno e wrapper externo | I-16, I-19, I-38, I-39, I-44, I-45, I-55, I-56, I-57, I-58, I-59, I-71, I-72 | 12/12,240 medidas,36 warmups,36 janelas. X11 máx 98,351768 ms/68,863963 ms/40764 KiB; Wayland 68,526899 ms/48,122479 ms/55516 KiB. CPU 0% à resolução do contador. Backend/histórico atuais também passam. | APPROVED |
| AC-04 | `2f1c130c24246a0dfb98a09f6e9f80a753abcd3cb7111f96e6827476262d66c6` | Recomposição própria metadata/units, seleção na árvore RustSec completa, leitura fontes/notices/VCS e revisão native/unsafe | I-7, I-8, I-20, I-26, I-27, I-28, I-29, I-30, I-31, I-32, I-33, I-34, I-35, I-36, I-45 | 239 pacotes/181 compilados/210 units;33 corpos/35 comparações;414 registros de notices conferidos. ttf-parser sob disposição vigente, rustybuzz inativo; nenhum aviso aplicável sem disposição no snapshot 2026-12-01. Sem clearance de distribuição. | APPROVED |
| AC-05 | `648da6e7e8c75b84fef35979b1304f0fc8b5bf08c57eccbac86c6054575b951e` | Integração do mapa 20/spec/decisões/projeto, replays próprios e cobertura recomposta; gates focados executados pelo escritor e repetidos independentemente | I-20, I-37, I-40, I-41, I-42, I-43, I-44, I-45, I-46, I-47, I-48, I-49, I-50, I-51, I-52, I-53, I-54, I-55, I-56, I-58, I-59, I-61, I-63, I-64, I-66, I-68, I-70, I-72, I-73, I-74, I-75, I-79, I-80 | Vinte cláusulas favoráveis; cobertura alterada 646/767=84,224%, totais separados. Matriz/spec/evidence focados exit 0 em ambos contextos; parecer complementar aprova AC-05. Auditoria externa permanece sob o mantenedor. | APPROVED |

### 9. Fechamento

- Documentação: retomada dos critérios dependentes registrada; evidências, caminhos, hashes e critérios anteriores preservados.
- `sdd/project.md`: integração do estado atual a cargo do escritor de VARREDURA; esta revisão não executa novo aceite funcional.
- Inputs da seção 8 alterados no fechamento: nenhum hash ou caminho histórico renovado; observações dependentes sucedidas por UNVERIFIED sem novos inputs de aceitação.
- Checks de governança: conferência de originais, mapeamento de dependências e integridade do prefixo histórico passaram; `validate.py --root . --task INTEGRACAO-D14-20261202 --matrix` e `sddtask.py evidence --root . --task INTEGRACAO-D14-20261202 --check --require-all` passaram com exit 0. A conferência nominal registra formato, critérios e hashes vigentes; não recompõe comandos nem aprova critérios UNVERIFIED. Nenhum check global ou nova sessão independente foi iniciado nesta revisão.
- Pendências: executar reobservação independente qualificada dos critérios UNVERIFIED com fontes atuais, oráculos e configuração identificados; conservar as limitações funcionais e a auditoria externa pendentes.
- Estado final: incompleta — retomada documental aplicada; não há nova conclusão funcional.
