# Parecer independente T-08 — sucessor técnico final

Parecer técnico APPROVED para AC-01, AC-02, AC-03 e AC-04 no produto e no envelope observados. AC-05 permanece UNVERIFIED somente quanto à integração documental, aos vínculos finais e aos três gates focados. Nenhuma nova execução de Cargo ou GUI é necessária pelos resultados atualmente conhecidos. O registro da task continua distinto deste parecer: a integração pelo escritor e os gates finais ainda não foram observados.

Esta abertura sucede os pareceres parciais preservados abaixo. Não transfere os estados históricos nem aprova o cancelamento da primeira rodada `gui/journeys`. A evidência canônica atual é `gui/journeys_rebound`, vinculada ao harness corrigido; `gui/journeys_control` é apenas controle anterior.

## Parecer técnico por AC

| AC | Material, oráculo, configuração e método executado | Resultado e limite | Parecer |
|---|---|---|---|
| AC-01 | `origin_replay.py`, `patches_replay.py --svg-final` e `bridge_replay.py`; pristine recuperado, árvore/commit upstream retidos, publicação tiny-skia, patches e fontes/manifests/lock reais; streams normais/instrumentais e frozen final, toolchain pinada e perfil dev | Quinze membros do renderer recompostos com origem atribuível, sem fingir recuperar o archive-container ausente. 380 inputs normais e 393 instrumentais conferidos. 210 units de 181 identidades têm perfis/features iguais; renderer/tiny opt 3, app opt 0, debug 0 e assertions/overflow ativos. Somente deltas instrumentais atribuídos antes do freeze; testes/xtest separados. Fontes próprias, SVG e demais patches preservados; retorno descrito. Não houve rebuild independente nem prova de binários reproduzíveis | APPROVED |
| AC-02 | Execução própria `renderer_replay.py`, `controls_replay.py`; recomposição `svg_recompose.py` e `journeys_replay.py`; comparação exata de buffers, metadados, logs/assertivas nativas e PPM/PNG completos. Configurações explícitas do renderer final e normal frozen do harness sucessor | 21 testes renderer (19 históricos + 2 SVG), 20 RGBA, 12 controles D2, 16 metadados e 12 SVG exatos; negativos HQ/máscara/limites/tiling/fallback/texto preservados. 27 controles próprios passaram; 61 tiny-skia e 105 workspace inspecionados, com skips explicados. Seis jornadas X11 e jornada Wayland passaram; 30 correlações de ponteiro e teclado/Shift verificadas. Foco 1280 × 820 tem zero pixels diferentes; ambos PNGs decodificados coincidem integralmente com PPMs. Fonte/harness corrigido e app/helpers reais vinculados por `native_rebound_replay.py`. Não operei GUI; não inferi semântica de uma imagem isolada | APPROVED |
| AC-03 | Execução própria `backend_replay.py` em janela exclusiva, ponte dev recomposta e execução própria `matrix_replay.py` sobre todos os raws manifestados. Oráculo: protocolo F0 original, sem tolerância ou orçamento novo. Configuração: frozen instrumental, X11/Wayland × 100/150/200% × 640×480/900×700, wrapper snapshot e launcher interno separados | 12/12 células passaram, com 36 aquecimentos, 240 medidas e 36 janelas ociosas. Máximos X11: 98,351768 ms resposta, 68,863963 ms frame, 40764 KiB RSS; Wayland: 68,526899 ms, 48,122479 ms, 55516 KiB. CPU 0% na resolução do contador, dentro de 5%. Backend/histórico próprios passaram. 40 raws lidos e comparados integralmente, sem retirar amostra válida. Mede retorno do cliente e pixels em sessão nested, sem alegar scanout físico, RSS máximo não amostrado ou suporte universal | APPROVED |
| AC-04 | `graph_replay.py`, `advisories_replay.py`, `notices_replay.py`, `inherited_notices_replay.py` e `zune_replay.py`; lock/metadata/compiler-artifacts, publicações/manifestos/VCS/notices reais, árvore RustSec e 33 corpos retidos. Configuração Linux e snapshot de 2026-12-01 | Metadata 239 pacotes, 181 identidades/210 units efetivas; rustybuzz retido como opcional inativo, sem iced_wgpu nas units. 35 comparações: 31 patched, 2 unaffected, ttf-parser ativo sob exceção F0 e rustybuzz unmaintained inativo, com gatilho de reabertura. 414 registros de textos de notices conferidos, denominadores reconciliados; Zune Zlib e CC0 padrão explicitamente delimitados. Sem claim de ausência futura de advisories, soundness ou clearance de distribuição | APPROVED |
| AC-05 | Revisão das vinte cláusulas abaixo, confronto das fontes atuais com baseline e inventário completo, `coverage_replay.py` sobre dois LCOVs e deltas reais, inspeção do alcance nominal dos gates. Oráculos de domínio e execução separados de permissão | Operação atual e cenários críticos observados; 646/767 linhas alteradas (84,224%) e produção 3536/5232 separados, lacunas nominais preservadas. Os dez acréscimos próprios são assets/fontes/README; RecentStore persistido não é histórico/aceite de tarefa. Restam somente integração dos documentos/inputs, cálculo/conferência dos bindings pelo escritor e gates focados com exit 0. Nenhum hash de lista renova evidência desaparecida | UNVERIFIED |

## Vinte cláusulas — resultado operacional atual

Os métodos detalhados e seus limites constam nos relatórios próprios abaixo e nos scripts citados. APPROVED significa parecer técnico no envelope observado; a task ainda depende dos vínculos e gates finais. As condições/oráculos originais do `clause-map.md` e dos ADRs não foram relaxadas.

| Cláusula | Inputs/método atual | Observação e limite | Parecer técnico |
|---|---|---|---|
| P01 | Fonte/toolchain/bridge/checks, cobertura, renderer, controles e jornadas/matriz atuais | Base Linux identificada; cenários críticos e budgets atuais passam, sem suporte universal ou MSRV diferente presumidos | APPROVED |
| P02 | ADR de risco, controles negados próprios e Q10 recomposto | Riscos adotados/dispostos e efeitos negados observados; contrato de API não é sandbox do SO | APPROVED |
| P03 | Host/Runtime próprios e protocolo atual | 5 Host + 4 Runtime passaram: grants, framing/correlação, timeout, cancelamento/reap/socket; fixtures confiáveis, sem SDK geral | APPROVED |
| P04 | ADR F0-D2, Engine/Controller/UI/RecentStore e replay de reinício | Novo Engine sem aprovação e adiamento durável explícito. Recentes persistidos separados de histórico/aceite de tarefa | APPROVED |
| P05 | Engine/Controller próprios, estados/stale e revisão semântica por critério, negativos e sucessores retidos | Operação e oráculos adequados observados; falta integrar bindings/documentos e conferir os gates finais da task | UNVERIFIED — somente integração |
| P06 | ADRs de integração/versões, origem/notices, comparação documental e sucessão das tentativas | Retorno/manutenção e distribuição excluída claros; falta coerência final de task/project/decisões e gates automatizados | UNVERIFIED — somente integração |
| P07 | ADR F0-D3 e contratos locais exercitados | Adiamentos/gatilhos explícitos e contratos limitados passam, sem aceitar SDK, distribuição ou promessa de zero redesign | APPROVED |
| Q01 | Sete comandos inspecionados e bridge atual | Todos exit 0; oito warnings upstream e oito ignores explicados; seis testes gráficos selecionados executados em sessão própria e medição gráfica coberta pelo coletor. Inspeção de Cargo distinta de execução própria | APPROVED |
| Q02 | Renderer e 27 controles executados por mim; logs workspace/tiny-skia e jornadas atuais inspecionados/recompostos | Sucesso, rejeição, falha, cancelamento, recuperação e negativos sensíveis preservados | APPROVED |
| Q03 | Dois LCOVs, fonte pristine/deltas reais e lexer próprio, cenários críticos atuais | 646/767 alteradas; produção 3536/5232. Três convenções de total separadas; ausência de hits nominal não oculta lacuna crítica nova D14. Jornadas exercitam UI mas não geram cobertura; não há alvo 80% total | APPROVED |
| Q04 | Replay raster exato, negativos D13 e comparação integral do foco, matriz atual | Guard/clip/dano/cor/fallback sensíveis e resultados atuais passam. Falhas antes/sucessores legítimos preservados, incluindo harness textual e vínculo nativo | APPROVED |
| Q05 | Fonte atual UI, parecer NAVEGACAO publicado, SVG exato, seis jornadas nativas e capturas Wayland | Explorer troca cabeçalho e retorna; render/toggle/saída e estados de verificação observados. Inspecionei capturas atuais de aprovação/cancelamento com mensagens honestas. Conserva recorte Claro anterior; não é novo projeto ou aceite de layout universal | APPROVED |
| Q06 | Parecer visual/contraste publicado e invariantes próprios, SVG em três escalas, matriz 12 e foco/teclado X11/Wayland atuais | Retorno de foco integral zero e superfícies atuais observados. Sem nova tolerância, renovação de contraste por fórmula ou claim AT/WCAG integral; alcance Claro já publicado é preservado | APPROVED |
| Q07 | Barreiras/PID/reap/stale dos controles próprios, jornada held/cancel sucessora e Wayland | Interface responde com oracle vivo; cancelamento/fechamento recolhem trabalho controlado, eventos tardios rejeitados. Contrato de filhos diretos e I/O cooperante, sem garantia de descendentes arbitrários | APPROVED |
| Q08 | Backend/histórico próprios e matriz recomposta dos 40 raws | Backend/histórico passam; 12 células atuais dentro de 120 ms/125 ms/64 MiB/5%, com todas as 240 medidas válidas. Sem inferir desempenho físico universal | APPROVED |
| Q09 | Modelo de ameaça retido e controles de grants, marker, sentinela e FIFO atuais | Efeitos proibidos recusados/preservação observada; sem inferir isolamento do SO ou binário malicioso | APPROVED |
| Q10 | Grafos reais, lock/publicações, 33 corpos/35 faixas, 414 registros de notices e fonte native/unsafe delimitada | Exceção ttf-parser e rustybuzz metadata-only explícitos; data/limites mantidos, sem clearance ou prova de soundness | APPROVED |
| Q11 | Host/protocolo/fixtures executados e fonte dos contratos atuais | Compatibilidade, autorização, correlação, cancelamento, bounded admission e cleanup passam no contrato adotado | APPROVED |
| Q12 | Engine/Controller/UI atuais, reinício e limites próprios, capturas atuais | Histórico em memória/atualização explícita comunicados, recentes separados; nenhuma aprovação restaurada pelo Engine novo. Durabilidade futura permanece fora deste aceite | APPROVED |
| Q13 | Replays/recomposições próprios, bindings reais, negativos e sucessores preservados | Independência e adequação técnica atuais observadas; integrar inputs finais e executar gates antes de aprovação registrada | UNVERIFIED — somente integração |

## Evidência gráfica sucessora e vínculo corrigido

`native_rebound_replay.py` passou por leitura dos bytes reais: substituição única do picker held/cancel; demais assertivas intactas; rustc 1.99.1 `--test`, edição 2024, opt 0, debug 0, assertions/overflow ativos e features vazias iguais ao native anterior. Os dois externs nominados são os `.rlib` exatos identificados nos compiler-artifacts originais. A resolução transitiva usa metadata do rustc e a ponte anterior, sem nova auditoria do linker. A tentativa standalone Cargo exit 101 está preservada; nenhuma compilação de app/renderer ocorreu nesta correção. Todos os sete caminhos de lançamento foram inspecionados; os seis canônicos usam `OX_F0_BINARY`, inclusive o fixture held após copiar o app escolhido e helpers irmãos. O fallback compile-time também aponta ao normal frozen. Apps, coletor e seis cópias de helpers são byte-idênticos ao frozen anterior.

`journeys_replay.py gui/journeys_rebound --raw-root /tmp/oxd14-c69fk_px --artifact /tmp/oxd14-native-cancel-frozen/artifact.json` passou. Li os 35 raws manifestados e comparei integralmente as cópias retidas, artifact, executáveis, drivers e comandos. Os seis casos X11 em workspaces/XDG próprios passaram; 30 alvos de ponteiro coincidem e Shift pressionado/solto foi reconhecido. A jornada Wayland passou, preservou sentinela e registrou reap do produtor. Os dois PPMs completos de foco coincidem em todos os canais de 1280 × 820; os PNGs derivados foram decodificados com parser stdlib, CRC/filtros e todos os RGBs comparados aos respectivos PPMs. Não aceitei o predecessor com vínculo inconclusivo nem usei os antigos controles como resultado final. Inspecionei também as imagens Wayland `wayland-approved-evidence.png` e `wayland-cancelled-evidence.png`: aprovação técnica limitada aos inputs, histórico em memória e cancelamento sem aprovação inventada aparecem nas telas atuais. Isso complementa as assertivas; imagens sozinhas não demonstram execução.

`matrix_replay.py gui/matrix --raw-root /tmp/oxd14-b312rdio` passou novamente após entrega de `gui/matrix-execution.json`. O argv/cwd/exit e snapshot do wrapper externo correspondem à versão executada antes de ampliar as jornadas. `gui/matrix-runner.py` e launcher interno r3 são distintos e vinculados separadamente. Apps/coletores permanecem congelados; não houve Cargo concorrente. O raw não foi modificado. A recomposição não usa as células espelho como oráculo.

Inputs novos mínimos para integração: `native_rebound_replay.py`, `native-rebound-independent.json`, `journeys_replay.py`, `journeys-independent.json`, `matrix_replay.py`, `matrix-independent.json`, os manifests/summaries gráficos atuais, `matrix-execution.json` e bindings/fontes do harness sucessor. O escritor integra referências e hashes finais; este parecer não calcula aceite por hashes históricos.

## Pendência exata antes do aceite registrado

Restam integração coerente de task/project/ADR/clause-successor, bindings finais dos inputs efetivamente usados e execução dos gates focados: `validate --task INTEGRACAO-D14-20261202 --matrix`, `sddtask evidence --task INTEGRACAO-D14-20261202 --check --require-all` e `spec_errors` somente da spec f0-gate. Os gates ainda não foram executados por mim contra documentos finais. Falha ou mudança material exige nova avaliação; auditoria externa do mantenedor é posterior. Não executar verificação completa ou outra task.

## Histórico dos pareceres parciais — preservado

As pendências e estados abaixo descrevem etapas anteriores. Foram sucedidos pela abertura atual, conservando métodos, falhas, correções e limites; não são pendências novas do produto.

# Parecer independente T-08 — parcial histórico

Parecer técnico favorável (APPROVED) para AC-01 e AC-04 no material final
observado. AC-02, AC-03 e AC-05 permanecem UNVERIFIED: faltam jornadas, matriz
gráfica e gates finais. O registro da task mantém todos os ACs UNVERIFIED até
o escritor integrar os inputs e calcular/conferir seus vínculos finais. Este
parecer parcial não conclui a task nem F0.

Contexto independente do implementador, sem subdelegação. Escrita somente em
verification/ e saídas nominais próprias. Não alterei implementação, critérios,
entradas dos gates ou registro. Sem Git, rede, downloads, instalação, GUI,
persistência de produto ou verificação completa. Separação por instruções,
sem afirmação de sandbox ou auditoria externa do mantenedor.

Skills lidas: software-testing, software-delivery, rust,
performance-engineering e application-security. Referências de build/trust,
promotion/state, visual-regression e changes/comparisons lidas. Autoridades,
spec, ADRs F0/versões/integração, contratos, consumidores reais e oráculos foram
revistos no escopo nominal permitido.

## Parecer por AC

| AC | Método executado; material, oráculo e configuração | Resultado observado e limites | Estado |
|---|---|---|---|
| AC-01 | Reconstrução própria de pristine, confronto direto com árvore/commit/índice upstream retidos, aplicação estrita em memória dos cinco patches D12 e dois D14, reconstrução do delta SVG; leitura real de manifests/lock/fontes e comparação dos dois streams Cargo/frozen. Material: vendors e final/. Oráculos: origin_replay.py, patches_replay.py --svg-final, bridge_replay.py e ADR. Configuração: Rust/Cargo pinados, dev, flags e features efetivas | Fontes locais atribuíveis; renderer archive original ausente explicitamente, quinze membros recuperados. Tiny-skia publicado e notices exatos. Dois forks identificados, delta SVG mínimo decidido, retorno preservador descrito. 380 fontes normais e 393 instrumentais atuais; 210 unidades de 181 identidades têm perfis/features iguais. Renderer/tiny opt 3; app opt 0, debug 0, assertions/overflow ativos. Somente geometria/timer/override winit diferem antes do freeze; xtest é posterior e separado. Não houve rebuild independente nem afirmação de binários reproduzíveis | APPROVED |
| AC-02 | Execução própria do renderer-test final, com ambiente explícito, e comparação de todos os buffers exportados; SVG recomposto também dos outputs do implementador. Oráculos: renderer_replay.py, svg_recompose.py, fontes D2/D13, D12-offscreen e controles SVG; configuração do manifesto raster-final-test-artifact | Replay próprio exit 0 em aproximadamente 4 s: 21 testes, dos quais 19 da r5; 20 RGBA iguais a D12, 12 controles D2 e 16 metadados exatos; 12 SVG iguais ao controle/sucessor e não vazios. HQ, máscara adversarial, limites 32/33, tiling e fallback retidos. Falha inicial textual por fonte ausente foi preservada e controle posterior usa fixture explícita. Checks do workspace inspecionados passaram, com 61 testes tiny-skia e 27 controles funcionais executados por mim; jornadas/foco finais ainda pendentes | UNVERIFIED |
| AC-03 | Ponte normal/instrumental já recomposta por fonte/perfil/features; parser independente da matriz revisado e preparado. Oráculo: ADR F0 e matrix_replay.py/reduce_gui.py; configuração: final frozen e doze células originais | Backend/histórico executados por mim na janela exclusiva passaram: máximos 10,353 ms de execução, 2,684 ms de verificação, 0,064/2,025 ms de cancelamento; RSS 6256 KiB, histórico máximo 33440 KiB em três execuções. Sem matriz gráfica final observada. Nenhum resultado experimental anterior ou piloto foi transferido. Limites 120 ms/125 ms/64 MiB/5% permanecem intactos | UNVERIFIED |
| AC-04 | Recomposição própria de metadata Linux contra raw 213, lock e fontes; comparação dos raw compiler-artifacts; seleção dos advisories na árvore oficial completa, leitura/verificação dos 33 corpos e avaliação independente de 35 faixas; leitura de notices originais, herança/VCS, arquivos retidos e fontes native/unsafe pertinentes. Oráculos: graph_replay.py, advisories_replay.py, notices_replay.py, inherited_notices_replay.py, zune_replay.py; configuração final Cargo e snapshot retido | Metadata 239, tree normal/build 192 conforme artefato inspecionado e 181 identidades/210 unidades compiladas recompostas; renderer 0.14.1 ausente. Rustybuzz é metadata-only, não compilado; resvg efetivo sem text/system/memmap e usvg sem features. 35 comparações: 31 patched, 2 unaffected e 2 unmaintained; ttf-parser ativo sob exceção F0 vigente, rustybuzz inativo com gatilho explícito. 239 pacotes/414 registros de notices retidos conferidos; 55 originais afetados + 329 herdados comuns + 14 associações suplementares e 16 cópias GPL próprias. Zune usa Zlib dos commits exatos; hexf usa texto padrão CC0 declarado, sem inventar LICENSE upstream. Nenhum novo links/build-script nos 28 pares novos. Revisão não prova soundness, clearance de distribuição ou advisories posteriores ao snapshot 2026-12-01 | APPROVED |
| AC-05 | Revisão da spec/ADR/contratos e sucessor por vinte cláusulas; inspeção de fontes atuais além da interseção histórica; alcance dos gates focados inspecionado. Oráculos: cláusulas recuperadas, workflow, source-impact-independent.json e métodos técnicos próprios |120/129 inputs históricos iguais por leitura real; nove deltas de navegação/configuração identificados. Conjunto atual cobre 96 paths próprios versus 86 anteriores; dez acréscimos são assets/fontes tipográficas/README, sem fonte Rust própria nova ou remoção. Controles atuais passaram; cobertura foi recomposta em 646/767 linhas alteradas e 3536/5232 linhas próprias de produção, com convenções e lacunas separadas. Jornadas/matriz gráfica e gates finais permanecem pendentes. Manifestos ou hashes históricos sozinhos não renovam execução | UNVERIFIED |

## Observação por cláusula — trabalho em curso

Os estados abaixo não são a transferência do mapa r5. Q10 já tem observação
adequada nesta revisão; os demais compostos permanecem pendentes até as camadas
indicadas. O escritor integrará o parecer final com os inputs efetivamente usados.

| Cláusula | Material e método próprio já observado | Observação e restante |
|---|---|---|
| F0-P01 | Fontes/toolchain/manifests, bridge e raster atuais | Base identificada; faltam checks, cobertura, jornadas e orçamento atual |
| F0-P02 | ADR de risco e revisão Q10 atual; leitura dos oráculos de negação/preservação | Riscos de dependência dispostos no envelope; falta replay dos controles atuais |
| F0-P03 | Host/protocol e testes reais, invariantes em relação à baseline | Assertivas de grant sem CALL, framing/correlação, timeout, cancelamento/reap/socket adequadas; falta execução própria atual |
| F0-P04 | ADR F0-D2 e fonte real de Engine/Controller/UI/RecentStore | Adiamento de histórico/aceite durável continua; recentes de projetos têm persistência própria preexistente e separada. Falta replay de reinício sem aceite |
| F0-P05 | Fonte de Engine/Controller e oráculos de evidência/invalidação; contrato dos cinco estados | Fonte preserva fronteiras, mas teste atual e gates finais ainda pendentes |
| F0-P06 | ADR de integração/versões e notices atuais; leitura da sucessão histórica | Manutenção/retorno e limites de distribuição claros; fechamento depende do conjunto obrigatório |
| F0-P07 | ADR F0-D3 e contratos de extensão nominados | Adiamentos explícitos, sem promessa de SDK/zero redesign; falta replay atual do contrato local Q11 |
| Q01 | Produção e bridge finais, flags e sequência antes de testes | Build offline passou nos registros inspecionados; checks globais do workspace e skips ainda por observar |
| Q02 | Raster 21 próprio e assertivas de Runtime/Host/Engine/Controller | Raster/negativos passam; sucesso/rejeição/cancelamento/recuperação atuais ainda por executar |
| Q03 | Contrato de cobertura e deltas locais dos forks | Total e alteradas separados; nenhuma meta 80% total inventada. Aguardar numeradores/denominadores e lacunas críticas |
| Q04 | Pristine→D12→D14 real, referências literais e negativos do replay 21 | Guard/clip/dano/cor/fallback observados; foco e orçamento atuais pendentes |
| Q05 | Fonte atual de navegação/marca e parecer NAVEGACAO publicado; raster SVG próprio | Nenhum layout novo desta integração; escopo visual anterior deve ser preservado, jornadas atuais pendentes |
| Q06 | Metadados/raster/12 SVG atuais e contratos de teclado/foco | Sem tolerância nova; falta retorno de foco X11 e jornada Wayland atuais |
| Q07 | Assertivas reais de barreira/PID/reap/stale, fontes invariantes | Contrato de filhos diretos e I/O cooperante explícito; falta replay atual e jornadas |
| Q08 | Ponte dev atual; brutos históricos backend/histórico inspecionados | Requer matriz 12 e repetição backend/histórico atuais; corpus/binaries antigos não foram inferidos de listas |
| Q09 | Fontes de testes grant/marker/sentinela/FIFO e modelo de ameaça retido | Assertivas observam efeitos negados; falta execução própria atual. Não é sandbox/descendant containment |
| Q10 | Grafo, unidades, sources/notices/advisories e fronteiras revistos pelos métodos próprios | APPROVED no build e snapshot delimitados, conforme AC-04 |
| Q11 | Host/protocolo/fixtures e limites atuais revistos | Compatibilidade/autorização/correlação/cancelamento/cleanup serão observados no replay atual |
| Q12 | Engine novo vazio, UI evidencia histórico em memória e atualização explícita; RecentStore separado | Não confunde lista de projetos persistida com histórico/aceite de tarefa. Falta execução própria de reinício/limites |
| Q13 | Parecer independente e bindings reais; alcance de gates focados | Preservação dos negativos já observada; gates finais e todas camadas obrigatórias ainda pendentes |

## Inputs mínimos para integração pelo escritor

Prefixo impl: `sdd/tasks/INTEGRACAO-D14-20261202/implementation/`.
Prefixo próprio: `sdd/tasks/INTEGRACAO-D14-20261202/verification/`.

| Papel | Material/configuração | Oráculo e saída próprios |
|---|---|---|
| Origem/delta | preflight/recover-renderer.py, renderer-recovery.json; source-integration.json, source-svg-change.json e vendors atuais | origin_replay.py/origin-independent.json; patches_replay.py/patches-svg-final-independent.json; recovery-replay.json |
| Build/configuração | final/build-{normal,instrumental}-{pre,post}-inputs.json; final/build-{normal,instrumental}.stdout/json; final/build-artifact.json; raster-final-test-artifact.json; lock/toolchain e ADR | bridge_replay.py/bridge-independent.json |
| Raster/SVG | renderer frozen e font fixture nominados; D12-offscreen, controles D2; raster-svg-control/after e fontes cfg(test) | renderer_replay.py, renderer-execution.json, renderer-replay.log, renderer-independent.json; svg_recompose.py/svg-independent.json; buffers próprios em `/tmp/oxd14-v-raster` |
| Grafo e avisos | final/dependencies-metadata-final.stdout, dependencies-actual-build.json, dependencies-effective-tree.stdout, dependencies-advisory-selection/review.json; árvore/corpos RustSec retidos | graph_replay.py/graph-final-independent.json; advisories_replay.py/advisories-independent.json |
| Notices | dependencies-report.md, dependencies-identities-notices.json, dependencies-notices-summary.json e414 cópias nominadas; notices primários exatos e declarações herdadas | notices_replay.py/notices-independent.json; inherited_notices_replay.py/inherited-notices-independent.json; zune_replay.py/zune-independent.json; notices-retention-independent.json |
| Impacto/cláusulas | clause-successor.md, spec/ADR, baseline de fontes e fontes atuais/parecer NAVEGACAO | source-impact-independent.json e este parecer, com limites explícitos de execução pendente |

Leitura adicional publicada, especificamente autorizada para os notices Iced:
`PREFLIGHT-PERSISTENCIA-20261201/notice-review.md`, os três JSONs
`notice-sources/{observations,workspace-observations,manifest-inheritance}.json`
e somente os três pares `<commit>-LICENSE`/`<commit>-Cargo.toml` identificados
nesse relatório. Os nomes exatos constam em inherited-notices-independent.json.
Não foi lida a task inteira nem enumerado seu diretório.

Falhas próprias: cache_replay inicial exit 1 por igualdade excessivamente estrita
dos conjuntos cache/lock; corrigido para reportar a retenção inativa 0.14.1 e
validar todos os 325 pacotes registry resolvidos. Não houve alteração de cache/lock.
Minha leitura inicial do inventário de notices olhou os campos comuns e não os
campos notices dos pacotes afetados; a conferência posterior corrigiu a avaliação
e validou originais/cópias. Falhas do implementador e sucessores permanecem nos
artefatos, sem conversão de falha/skip em aprovação.

## Sucessor não gráfico — métodos concluídos

Esta seção sucede as pendências não gráficas da tabela de trabalho acima.
Não aprova integralmente AC-02, AC-03 ou AC-05.

`controls_replay.py` executou Host 5, Runtime 4, Engine 14 e Controller 4:
27 casos, nenhum ignorado, todos exit 0. Executáveis e seis helpers, inclusive
os paths embutidos pelo compilador, foram conferidos antes e depois. TMPDIR e
XDG_STATE_HOME próprios delimitam as fixtures. Os logs completos mostram grant
sem CALL, efeitos negados, sentinela, framing/correlação, cancelamento real,
reap/socket, stale, FIFO e reinício sem aprovação. Esses tempos funcionais não
entram em Q08, pois havia cobertura concorrente.

`backend_replay.py` executou o corpus atual em janela exclusiva, após Cargo e
cobertura e antes de GUI: três aquecimentos internos, vinte medidas e três
corpora de histórico com duas entradas de 15 MiB. Todos os limites passaram:
execução 10,353 ms, verificação 2,684 ms, cancelamento Runtime 0,064 ms,
cancelamento oráculo 2,025 ms; RSS backend 6256 KiB e histórico máximo 33440 KiB.
Cada execução de histórico reteve duas observações e recusou admissão pelo
orçamento de 128 MiB. Brutos, comandos e configuração próprios estão em
`backend-independent.json` e `backend-current*`/`history-current-*`.

`checks-independent.json` registra a inspeção dos sete comandos Cargo atuais,
todos exit 0. Eu não repeti Cargo. Os oito casos ignorados têm motivos explícitos:
sete desktop e um helper acionado por teste pai. Há oito warnings de tiny-skia
em código upstream preservado; nenhuma afirmação de ausência global de warnings.
Os 61 testes tiny-skia passaram. Os replays próprios de 21 testes renderer e
27 controles permanecem distintos dessa inspeção.

### Q03: denominadores e lacunas

`coverage_replay.py` recompôs os dois LCOVs reais, as linhas modificadas contra
o pristine próprio e o archive tiny-skia e as exclusões lexicais `cfg(test)`.
Cada lista de linhas elegíveis/cobertas/excluídas concorda com o mapper:

| Delta | Executadas / elegíveis |
|---|---:|
| renderer lib.rs | 42 / 47 |
| renderer layer.rs | 32 / 36 |
| renderer engine.rs | 374 / 456 |
| renderer vector.rs | 1 / 1 |
| tiny-skia painter.rs | 68 / 77 |
| tiny-skia pipeline/blitter.rs | 129 / 150 |
| Total alterado | 646 / 767 (84,224%) |

O alvo agregado de 80% das linhas alteradas passa, sem exceção ao percentual.
Os 121 mapeamentos sem hit permanecem identificados. Não há alvo de 80% total.

| Componente próprio | Produção DA sem testes inline |
|---|---:|
| ox-agent | 145 / 165 |
| ox-app | 6 / 6 |
| ox-plugin | 243 / 276 |
| ox-task | 7 / 7 |
| ox-ui | 2848 / 4468 |
| ox-verification | 282 / 302 |
| ox-workspace | 5 / 8 |
| Total | 3536 / 5232 (67,584%) |

As outras nove crates não têm linhas executáveis mapeadas nesta exportação;
isso não significa 100%. DA incluindo testes inline é 5110/6811. Pela convenção
JSON histórica, o atual é 5239/7034 e o anterior 5318/7156. Recompus esses números
separadamente. As diferenças JSON aparecem somente em desktop.rs, chrome.rs,
dock.rs, identity.rs e views.rs, afetados pela navegação/marca anterior;
dock.rs explica 103 das 122 linhas de diferença do denominador. Fonte, corpus
e convenções diferem, portanto percentuais não demonstram ganho ou regressão.

A revisão dos mapeamentos sem hit distingue os seguintes casos:

- Os guards e o caminho opaco D14 foram exercitados com negativos sensíveis a
  HQ, máscara alterada, identidade/dimensões/bounds, cor, omissões e fallback.
  Não identifiquei lacuna crítica nova desse caminho no corpus requerido.
- O ramo upstream de borda com raio pequeno em engine.rs permanece sem hit,
  assim como alguns caminhos Paragraph/Editor e desenho SVG externo ao Cache.
  Não se infere execução por estarem compilados. A observação gráfica atual
  das superfícies e do texto ainda é necessária.
- `fill_path_omitting` não é chamado pelo consumidor atual, que usa
  `fill_path_clipped_omitting`; não recebe aprovação universal por esse corpus.
- Os retornos defensivos de ArrayVec conservam fallback antes da primeira
  escrita. No máximo 32 peças geram 2 + 2×32 limites Y, para capacidade 66.
  Os testes 32/33 e de tiling passaram; isso não significa atingir os ramos de
  falha de capacidade que a própria admissão impede.

Essas lacunas não são ocultadas pelo alvo agregado. Jornadas gráficas não
produziram perfis nesta coleta; filhos encerrados por kill podem perder perfis.
Mudar consumidor, fonte, features, renderer ou plataforma exige revisão conforme
o ADR. Os cenários de negação/cancelamento/reinício foram observados nos testes
atuais, independentemente da porcentagem.

O primeiro lexer próprio falhou ao distinguir campo `cfg(test)` de função
genérica por procurar longe demais no cabeçalho. A correção restringiu a busca
ao item imediato e acrescentou um self-check de fronteira; a segunda execução
passou. A falha está em `coverage-independent.json`, sem alteração dos inputs.
O bruto grande permanece byte-exato em
`/tmp/oxd14-retained-large/coverage-own.json`; `retained-large-artifacts.json`
identifica comando, integridade, motivo e retenção acima de 1 MiB.

### Cláusulas com observação não gráfica concluída

P03, P04, P07, Q09, Q11 e Q12 têm parecer técnico APPROVED no envelope limitado
descrito: contratos locais, adiamento durável, efeitos negados e reinício sem
aceite. Q10 mantém o parecer favorável anterior. As demais cláusulas compostas
continuam pendentes das parcelas gráficas e/ou dos gates finais. Fontes
invariáveis não substituíram execução.

| Cláusula | Parecer técnico atual e dependência restante |
|---|---|
| P01 | UNVERIFIED — falta observação gráfica e Q08 completo |
| P02 | APPROVED — controles negados atuais e Q10 observados no envelope adotado |
| P03 | APPROVED — Host/Runtime reais atuais passaram |
| P04 | APPROVED — adiamento explícito e reinício sem aceite observados |
| P05 | UNVERIFIED — faltam evidência gráfica e vínculos/gates finais |
| P06 | UNVERIFIED — decisão/notices revistos, fechamento rastreável ainda pendente |
| P07 | APPROVED — adiamentos explícitos e contrato local atual observado |
| Q01 | APPROVED — checks, configuração, warnings e skips explicados |
| Q02 | APPROVED — corpus funcional atual e raster/negativos observados |
| Q03 | UNVERIFIED — métrica alterada passa; parcela crítica de UI ainda depende da observação gráfica |
| Q04 | UNVERIFIED — regressões raster passam; foco/orçamento gráfico pendentes |
| Q05 | UNVERIFIED — jornada gráfica atual pendente |
| Q06 | UNVERIFIED — X11/Wayland, teclado/foco e capturas atuais pendentes |
| Q07 | UNVERIFIED — backend/reap/stale passam; integração gráfica pendente |
| Q08 | UNVERIFIED — backend/histórico passam; matriz gráfica pendente |
| Q09 | APPROVED — efeitos negados/preservação reais passaram, sem claim de sandbox |
| Q10 | APPROVED — fontes, grafo, notices e avisos dispostos no snapshot delimitado |
| Q11 | APPROVED — negociação/autorização/correlação/cancelamento/cleanup passaram |
| Q12 | APPROVED — histórico de tarefas volátil e recentes separados, reinício sem aceite |
| Q13 | UNVERIFIED — faltam camada gráfica e gates de integração finais |

Inputs novos mínimos para o escritor: `checks-frozen-tests-examples.json`,
`backend-current-binding.json`, `coverage-summary.json`, `coverage-report.md`,
os dois LCOVs, o manifesto de retenção grande e os oráculos/resultados próprios
`controls_replay.py`, `controls-independent.json`, `backend_replay.py`,
`backend-independent.json`, `coverage_replay.py` e `coverage-independent.json`.

## Retomada precisa

Faltam os seguintes itens para aprovar integralmente AC-02, AC-03 e AC-05:

1. Jornadas atuais com dev normal congelado: sucesso/falha/verificação,
   cancelamento/reap/stale, Tab/Shift+Tab e saída em X11 via Xwayland, jornada
   Wayland e comparação integral do retorno de foco X11 com zero pixels
   diferentes. Conferir binários, geometria, configurações e imagens reais.
2. Matriz final das doze células X11/Wayland × 100/150/200% × 640×480/900×700,
   vinculada ao frozen instrumental: 36 aquecimentos, 240 medidas e 36 janelas
   ociosas, sem compilação concorrente. Recomputar resposta/frame/RSS/CPU de todos
   os brutos, preservando cada amostra válida e os limites originais.
3. Sucessor das vinte cláusulas e documentos finais, integração pelo escritor,
   cálculo/conferência dos vínculos finais e gates focados `validate --task
   --matrix`, `evidence --check --require-all` e spec_errors de f0-gate, exit 0.

Os gates finais não foram executados por mim: o material gráfico ainda não foi
entregue e a seção 8 está em integração. O alcance foi inspecionado. A rejeição
intermediária de APPROVED sem vínculos foi controle correto; estados registrais
permanecem UNVERIFIED até a integração final. Auditoria externa é posterior.

## Sucessor gráfico — matriz concluída, jornadas em revisão

`matrix_replay.py gui/matrix --raw-root /tmp/oxd14-b312rdio` foi executado
independentemente, exit 0. Os 40 arquivos manifestados foram lidos no raw nominal
e comparados integralmente às cópias retidas. Launcher interno, artifact e
executáveis frozen coincidem com os bindings; a ponte fonte/perfil/features já
foi observada separadamente. O wrapper externo preservado é
`gui/matrix-runner.py`; ele é distinto do launcher interno
`FECHAMENTO-F0-20261201/r3/gui/run_native.py` registrado no summary.

| Backend | Células | Resposta máxima | Frame máximo | RSS máximo amostrado |
|---|---:|---:|---:|---:|
| X11 via Xwayland | 6/6 | 98,351768 ms | 68,863963 ms | 40764 KiB |
| Wayland | 6/6 | 68,526899 ms | 48,122479 ms | 55516 KiB |

As 240 medidas, 36 aquecimentos e 36 janelas ociosas foram recompostos. Todas
as janelas respeitam 5%; o contador registrou 0% à sua resolução, sem afirmar
ausência absoluta de CPU. Nenhuma amostra válida foi retirada. PID, geometria,
timestamps e frames foram correlacionados antes de confrontar os espelhos do
coletor. O relatório completo está em `matrix-independent.json`; não executei GUI.
Retorno de cliente, RSS amostrado e sessão nested não provam scanout físico ou
suporte universal. O binding separado do wrapper externo será integrado pelo
escritor antes do parecer final de AC-03.

### Achado de vínculo no caso de cancelamento nativo

Os três testes adicionais Explorer/fechamento/toggle usam `launch()`, que
resolve `OX_F0_BINARY` na cópia de teste atual. Contudo,
`cancel_verification_observes_oracle_exit_in_ui` copia
`env!(CARGO_BIN_EXE_ox).parent()/ox` e chama `launch_in_workspace` nessa cópia,
sem passar por `launch()`. Conferi o path nos compiler-artifacts e como literal
embutido no native_test frozen. O app atualmente nesse path difere dos dois
apps frozen. Os manifests pré/pós cobrem fontes, sem vincular esse app gerado
ao instante da cópia; nenhum digest da cópia held foi entregue.

Esse fato não demonstra retroativamente quais eram os bytes naquele instante,
nem uma regressão de comportamento do produto. Impede aceitar esse caso como
execução do normal frozen apenas pelo manifest externo. A evidência está em
`native-cancel-binding-independent.json`. A coordenação recebeu a retomada:
corrigir somente a resolução do fixture, congelar nova cópia do teste e repetir
o caso afetado com binding próprio, preservando esta tentativa. Produto,
instrumentação e resultado da matriz permanecem inalterados. AC-02 e AC-05
continuam sem aprovação integral até a evidência sucessora das jornadas/gates.
