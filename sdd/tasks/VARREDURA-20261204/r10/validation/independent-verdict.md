**Veredito global: REJECTED — fechamento integral impedido.**

O gate Bandit falhou na observação atual. Também permanecem lacunas históricas, gates nativos sem observação, jornadas gráficas ausentes e falta do recibo de `run --scope complete`. Os resultados positivos abaixo não demonstram “100% corrigido e verificado”.

A verificação usou o pacote autorizado e os métodos delimitados, sem rede, Git/histórico, GUI, subdelegação ou edição da implementação. Os 1.055 materiais listados conservaram seus hashes entre as conferências inicial e final.

| Pedido → critério | Estado | Observado versus esperado; condição de retomada |
|---|---|---|
| Documentação e retomada → **AC-01** | **INCONCLUSIVE** | Fixtures detectaram link quebrado, escape, symlink, snapshot alterado, input obsoleto e hash malformado. Os quatro snapshots íntegros passaram. Das 94 ocorrências originais, 92 têm destino/fragmento presente na inspeção lexical e duas correspondem a links removidos do README. As oito projeções não comprovam integridade histórica. Retomar com material histórico qualificável e cobertura semântica dos registros reabertos. |
| Dependências → **AC-02** | **UNVERIFIED** | O lock atual contém `bytes 1.12.1`, um único `kurbo 0.11.3`, um único `miniz_oxide 0.9.1` e não contém `rustybuzz`. Examinei separadamente o universo do lock e as seleções efetivas fornecidas; duplicidades inativas não foram tratadas como falhas do grafo selecionado. Faltam Clippy estrito, Deny completo e observações atuais de OSV, Trivy e Grype. Retomar em runtime qualificado, com os efeitos de escrita necessários autorizados. |
| Entradas dos controles → **AC-03** | **REJECTED** | Ruff e Cargo Audit retornaram 0. Os 290 arquivos Python têm correspondência exata com a lista absoluta do Bandit. Os pins estáticos conferem, e a projeção da baseline preserva suas 97 ocorrências, alterando somente o prefixo dos filenames. **Bandit retornou 1, com 532 ocorrências e nenhum erro de parser.** É necessário concluir suas disposições contextuais e obter o gate exigido sob a política vigente. |
| Segurança e proveniência → **AC-04** | **INCONCLUSIVE** | Gitleaks, Opengrep e YARA ficaram sem achados no pacote. Os controles Gitleaks rejeitaram mutações. Contudo, somente 174 das 195 coordenadas originais de Gitleaks têm campos fornecidos; 21 continuam ausentes. History permanece apenas agregado. Os dois métodos locais de origem passaram, mas não autenticam novamente a origem externa. Retomar com os recortes históricos faltantes e decisões externas aplicáveis. |
| Correspondência das 14 fases → **AC-05** | **INCONCLUSIVE** | A matriz fornecida preserva as 330 coordenadas originais, inclusive multiplicidade, e enumera as 14 fases. Existem observações atuais parciais, mas não fechamento comprovado de todas elas. Preservação em modelos de memória não comprova integração ou durabilidade real. Retomar cada lacuna indicada neste parecer, mantendo os registros anteriores. |
| Renderer, SVG e comportamento nativo → **AC-06** | **UNVERIFIED** | Passaram PNG, shaping, 19 testes permitidos do renderer, 20 buffers offscreen e 12 pares SVG de pixels/metadados. Os cinco controles negativos falharam como esperado. Faltam as jornadas e a matriz GUI vigente de **12 células**, com seus budgets e protocolo de amostragem. Nenhuma medição de custo sem asserção temporal foi contada como gate de desempenho. |
| Integridade do consumo Cargo → **AC-07** | **INCONCLUSIVE** | A seleção física incluiu vendor e excluiu outputs; o comparador correspondeu ao oráculo independente nos 29 casos modelados. Machete standalone retornou 0. O objeto nativo fornecido tem 415 bindings, sendo 414 arquivos da aplicação e a configuração, e 513 entradas selecionadas; falta o argv nativo. Não foi reproduzida a integração de cópia, comparação e publicação do adapter. Retomar essa integração em fixture gravável autorizada. |
| Exclusão Opengrep → **AC-08** | **APPROVED** | Com os dois arquivos de regras e `/application/vendor`, somente `application/vendorized/control.rs` e `scripts/vendor/control.rs` foram detectados. Sem exclusão, os três arquivos foram detectados. Ambos os controles retornaram 1 por achados esperados, com `errors=[]`. O plano do adapter preserva a exclusão ancorada. |
| Coleta completa estabilizada → **AC-09** | **UNVERIFIED** | O plano público retornou 0, selecionou 26 checks e preservou todos os 24 da seleção legada, acrescentando `scripts-syntax` e `scripts-tests`. **Não foi fornecido recibo da execução completa.** Estabilidade dos hashes nesta sessão não substitui estabilidade durante aquela coleta. Retomar com o recibo publicado, resultados individuais e bindings da execução estabilizada. |
| Repetição obrigatória do fluxo → **AC-10** | **INCONCLUSIVE** | Os sete eventos atuais registram retornos à análise e ordenação parcial. Nos ciclos anteriores, R4/R5 não têm eventos de etapas; os demais também apresentam lacunas. `planned-native-cli.json` é configuração prospectiva. Não há observação suficiente de todas as opções efetivas de contexto/isolation nem de todos os ciclos. Retomar com qualificação factual do contexto e rastreabilidade suficiente das etapas, sem reconstruir fatos ausentes. |

Não identifiquei requisito adicional claramente omitido dos dez ACs. A exigência transversal de conclusão integral continua sem atendimento.

**Comandos e observações efetivas.** Caminhos de executáveis, ambientes e listas extensas correspondem aos campos nomeados de `tools.json`; a lista Python foi expandida integralmente, sem substituição por subconjunto.

| Método executado e entradas | Resultado efetivo |
|---|---|
| `tools.bandit.executable` + `tools.bandit.argv`, com `tools.bandit.env`; `python-sources.json`, lista absoluta, configuração e baseline projetada | **Exit 1; 532 ocorrências; `errors=[]`** |
| Ruff `check --config scripts/config/native/ruff/ruff.toml --ignore-noqa --no-fix --no-cache --output-format json` + 290 nomes absolutos | Exit 0; nenhum achado |
| Gitleaks `dir . --config scripts/config/native/gitleaks/gitleaks.toml --redact=100 --ignore-gitleaks-allow --exit-code 10 --report-format json --report-path -` | Exit 0; nenhum achado no pacote |
| Gitleaks nos corpora autorizados, com cwd em cada corpus e relatório em stdout | Positivos: exit 0. Mutações sintéticas: exit 10/22 achados; históricas: exit 10/28; ampliadas: exit 10/174. Controle builtin histórico: exit 10/28 |
| YARA `scan --output-format json --recursive scripts/rules/yara-x/ox.yar .` | Exit 0; nenhuma correspondência |
| Opengrep com os dois configs, ambiente e flags restritivas autorizadas | Pacote: exit 0, nenhum achado, `errors=[]`, 366 fontes analisadas. Fixtures AC-08: exits 1, dois/três achados esperados, sem erros |
| ShellCheck com o argv exato de `tools.shellcheck` | Exit 0; JSON vazio |
| Cargo Audit com o argv, cwd e `CARGO_HOME` exatos de `tools.cargo_audit` | Exit 0; 1.597 advisories, 338 dependências, zero vulnerabilidades e warnings. `last-commit`/`last-updated` nulos; data e validade dependem do trust record separado |
| Cargo Machete `--skip-target-dir --no-ignore .`, cwd `application`, PATH fornecido | Exit 0; nenhuma dependência sem uso |
| Cargo Deny `--version` | Exit 0; versão 0.20.2. **Nenhum gate completo executado** |
| `python3 -B …/verify_origin.py <archive-local>` e `python3 -B …/reobserve_origin.py <diretório-origin>` | Exits 0; 15 membros, 14 blobs e recomposição de 786 entradas/211 objetos de árvore |
| `png18_codec --nocapture`; `shaping --nocapture`, com a fonte explícita | Exits 0; três testes PNG e um de shaping |
| `renderer-tests --test-threads=1 --skip f0_offscreen_equivalence --skip f0_svg_embedded_branding_integral_rgba`, com os envs autorizados | Exit 0; 19 testes |
| `renderer-integral-readonly --exact f0_offscreen::f0_offscreen_equivalence --nocapture --test-threads=1`, referências explícitas, estratégias `union` e `grouped` | Exits 0; comparação integral dos 20 buffers em cada execução |
| `renderer-integral-readonly --exact vector::f0_svg::f0_svg_embedded_branding_integral_rgba --nocapture --test-threads=1`, assets e controles explícitos | Exit 0; 12 buffers RGBA e 12 metadados |
| Controles integral-renderer: referência ausente, truncada, offscreen alterado, SVG RGBA alterado e SVG metadata alterado | **Exit 101 nos cinco**, por referência ilegível/diferente |
| Rustfmt com o argv exato, stdin, ambiente substituído e configuração fornecida | Exits 0; quatro fontes reconstruídas e três vistas de runtime. Vistas retidas de C frozen/current equivalentes; mutações de runtime continuaram distinguíveis |
| `bash scripts/checks/run.sh --root <pacote> --check opengrep --plan` | Exit 0; exclusão `/application/vendor` |
| `bash scripts/automate.sh plan --root <pacote> --scope complete` | Exit 0; seleção de 26 checks. **Não foi executado `run`** |

As observações próprias em `python3 -B` também verificaram: seleção física de 19 caminhos; 29 casos do comparador, com exits 0/1 conforme igualdade/rejeição; 60 controles R5 e 144 R4; 36 colisões do finalize; 48 controles de sufixos; 336 controles de metadados desktop; 34 colisões de preparação do client; e propagação de retornos 7, 9, −15 e `OSError` no `init`. Esses resultados são **simulações ou observações focadas**, sem comprovação de concorrência real, durabilidade, execução histórica ou GUI.

Houve tentativas auxiliares malsucedidas: `python` indisponível, exit 127; leitura de caminho inicialmente incorreto da política Deny, exit 1; e Opengrep com `--metrics`, exit 2 por opção desconhecida. Foram corrigidas usando `python3`, o caminho do catálogo e o ambiente autorizado. Esses erros não foram contados como resultados do produto.

**Pendências específicas preservadas.**

- **Histórico Gitleaks:** faltam `migration-evidence-r2.json` de FLUXO, linhas 1349, 1355, 1358, 1386 e 1506; e `full-verification-inputs.json` de SDD-ENXUTO/R5 e SDD-AJUSTES/R4, linhas 65, 141, 147, 150, 158, 296, 369 e 504 em cada arquivo. Esses caminhos são coordenadas de proveniência; não foram abertos.
- **Evidência reaberta:** os recortes mostram estados `UNVERIFIED`, sem renovar aprovações. Os inputs completos de Cargo e os inputs FLUXO I-55/I-65 puderam ser recomputados. Projeções documentais e hashes capturados não comprovam os bytes completos, a semântica ou o histórico omitido.
- **Cobertura de fontes:** as fixtures detectaram mudanças em fonte, manifesto, `build.rs` de usvg e asset; mudança documental externa não invalidou o inventário. Root ausente, symlink e patch desconhecido foram rejeitados. O backend de referência difere do atual em `main`; seus resultados não foram transferidos indiscriminadamente.
- **Consumidor de coverage:** na simulação, filho com exit 0 e JSON inválido deixa a coleta retornar 0. O consumidor posterior usa `json.loads(...)[“data”][0]`. Portanto, o exit da coleta não qualifica sozinho o conteúdo; faltam observação nativa da saída e qualificação do consumidor completo.
- **Inventário do pacote:** `manifest.json` declara `application_inputs=416`, enquanto lista 419 caminhos únicos sob `application/`. O objeto nativo contém 414 arquivos selecionados da aplicação; cinco `.orig` adicionais estão entregues. A definição/contagem declarada precisa ser conciliada, sem confundir arquivos de referência com inputs consumidos.
- **14 fases:** Ruff/Audit têm observação nativa positiva delimitada; Bandit falhou; Opengrep tem observação positiva do pacote e dos controles; Gitleaks/malware têm observação positiva do recorte, com limites de remediação histórica; `ox`/`governance-tests`, Clippy, Deny, history, OSV, Trivy e Grype permanecem com lacunas específicas. O mapa de 330 coordenadas não é prova de fechamento dessas fases.
- **Integração e ambiente:** faltam gates Cargo integrados, comparação/publicação real do adapter, qualificação nativa dos executáveis/ambiente históricos, matriz GUI, jornadas e recibo completo estabilizado. Fixtures intermediárias de toolchain/runner não aprovam automaticamente suas versões sucessoras.

**Disposição contextual do Bandit.** As 532 ocorrências não equivalem a 532 vulnerabilidades demonstradas:

- **I — 88 B404:** imports literais de `subprocess`; o import isolado não demonstra execução insegura.
- **C — 50 B108:** comparações lexicais rederivadas e exercitadas; não acessam o caminho comparado. As nove comparações de campos estão incluídas nessas 50.
- **T — 279 B108 restantes:** incluem caminhos históricos, limites de diretório, configuração, fixtures e criação temporária. Há controles positivos de guardas e reservas, mas **não foi concluída disposição individual suficiente de todos os consumidores**. Permanecem **INCONCLUSIVE**.
- **P — 115 B603:** os callsites examinados usam argv, sem `shell=True`; isso afasta a inferência automática de injeção de shell. Ainda não qualifica individualmente origem do executável, inputs e efeitos de todos os consumidores. Permanecem **INCONCLUSIVE**.

A revisão contextual restante e a falha efetiva do gate devem retornar à análise. Não há autorização neste parecer para alterar baseline, regras ou supressões.

A relação abaixo preserva todas as coordenadas observadas. `F0/`, `D14/`, `VAR/` e `PERSIST/` expandem, respectivamente, para `sdd/tasks/FECHAMENTO-F0-20261201/`, `sdd/tasks/INTEGRACAO-D14-20261202/`, `sdd/tasks/VARREDURA-20261204/` e `sdd/tasks/PREFLIGHT-PERSISTENCIA-20261201/`. Números são linhas; `linha:coluna` distingue duas ocorrências na mesma linha.

```text
scripts/tests/test_gitleaks_manifest_exceptions.py I:11 P:45
scripts/tests/test_snapshots.py I:8 P:64
F0/gui/ox-f0-mutter-probe-bound.py I:11 T:75 P:123,156,239,332,362
F0/gui/ox-f0-mutter-probe-final.py I:9 T:72 P:120,153,236,329,359
F0/gui/ox-f0-mutter-probe-union.py I:11 T:75 P:124,157,244,338,368
F0/gui/ox-f0-mutter-probe.py I:9 T:72 P:106,139,191,278,308
F0/gui/ox-f0-private-bus-probe.py I:5 P:72,126
F0/gui/ox-f0-wayland-journey-final.py I:3 P:202,213,352,364,377
F0/gui/ox-f0-wayland-journey.py I:3 P:202,213,321,333,346
F0/gui/ox-f0-wayland-matrix.py I:6 P:139,194,348,360
F0/r2/verification/observe.py T:335
F0/r3/candidate/build.py I:10 T:20 P:96
F0/r3/candidate/finalize.py T:191
F0/r3/candidate/prepare.py T:16,21,59
F0/r3/candidate/runtime_bindings.py I:9 T:240 P:315
F0/r3/equivalence/replay.py I:6 T:26 P:46
F0/r3/gui/archive_measurements.py T:45 C:66
F0/r3/gui/compare_pixels.py T:35
F0/r3/gui/run_native.py I:12 T:46,54,60:73,287 C:60:33 P:133,180,238
F0/r3/measurements/summarize.py T:10
F0/r3/measurements/summarize_wayland.py T:10
F0/r3/verification/reobserve_archives.py T:8,9
F0/r3/verification/reobserve_candidate.py I:8 T:61,62 P:90
F0/r3/verification/reobserve_impact.py T:9,10
F0/r3/verification/reobserve_measurements.py T:9
F0/r3/verification/replay_metadata.py I:6 T:12,25 P:50
F0/r3/verification/replay_renderer.py I:7 T:13,14 P:53
F0/r4/candidate/finalize_d2.py T:10,45
F0/r4/candidate/patch.py T:10 C:183
F0/r4/candidate/patch_text_damage.py T:8 C:28
F0/r4/candidate/prepare.py T:12,13,14,15,49,87
F0/r4/candidate/prepare_d2.py T:8,9,33
F0/r4/candidate/report.py T:10
F0/r4/candidate/run.py I:6 T:12,15 P:41
F0/r4/candidate/run_d2.py I:6 T:12,15 P:42
F0/r4/gui/probe_wayland.py C:22 T:40
F0/r4/gui/probe_x11.py C:22 T:40
F0/r4/optimization/finalize_d12.py T:9,10,11
F0/r4/optimization/patch_d11.py T:5 C:25
F0/r4/optimization/patch_d12.py T:5 C:26
F0/r4/optimization/patch_d4.py T:6 C:26
F0/r4/optimization/patch_d5.py T:6 C:26
F0/r4/optimization/patch_d6.py T:6,7 C:27
F0/r4/optimization/patch_restricted_fill.py T:6,7 C:27
F0/r4/optimization/prepare_d10.py T:6,7,185
F0/r4/optimization/prepare_d11.py T:8,9
F0/r4/optimization/prepare_d12.py T:6,7
F0/r4/optimization/prepare_d4.py T:11,12 C:39
F0/r4/optimization/prepare_d7.py T:6,7
F0/r4/optimization/prepare_d8.py T:6,7,165
F0/r4/optimization/run_d10.py I:6 T:12,15 P:42
F0/r4/optimization/run_d11.py I:6 T:12,15 P:42
F0/r4/optimization/run_d12.py I:6 T:12,15 P:42
F0/r4/optimization/run_d3.py I:6 T:12,15 P:42
F0/r4/optimization/run_d4.py I:6 T:12,15 P:42
F0/r4/optimization/run_d5.py I:6 T:12,15 P:42
F0/r4/optimization/run_d6.py I:6 T:12,15 P:42
F0/r4/optimization/run_d7.py I:6 T:12,15 P:42
F0/r4/optimization/run_d8.py I:6 T:12,15 P:42
F0/r4/optimization/run_d9.py I:6 T:12,15 P:42
F0/r4/verification/d11_source.py T:11,34,81
F0/r4/verification/d12_source.py T:11,34,83
F0/r4/verification/d2.py C:69
F0/r4/verification/d5_source.py T:11,34,81
F0/r4/verification/d_gui.py T:11
F0/r4/verification/final_bindings.py T:12,48,69,77,90
F0/r4/verification/matrix.py T:11
F0/r4/verification/metadata_d10.py I:5 T:12,44 P:49 C:71
F0/r4/verification/metadata_d11.py I:5 T:12,44 P:49 C:65,71
F0/r4/verification/metadata_d12.py I:5 T:12,44 P:49 C:65,71
F0/r4/verification/metadata_d5.py I:5 T:12,44 P:49 C:65,71
F0/r4/verification/metadata_d6.py I:5 T:12,44 P:49 C:71
F0/r4/verification/metadata_d8.py I:5 T:12,44 P:49 C:71
F0/r4/verification/origin.py T:11
F0/r4/verification/patches.py T:11,84
F0/r4/verification/prepare_renderer.py T:9
F0/r4/verification/replay_d10.py I:7 T:13 C:27 P:42
F0/r4/verification/replay_d11.py I:7 T:13 C:27 P:42
F0/r4/verification/replay_d12.py I:7 T:13 C:27 P:42
F0/r4/verification/replay_d5.py I:7 T:13 C:27 P:42
F0/r4/verification/replay_d6.py I:7 T:13 C:27 P:42
F0/r4/verification/replay_d8.py I:7 T:13 C:27 P:42
F0/r4/verification/x11_metrics.py T:9
F0/r5/implementation/finalize.py T:10,11
F0/r5/implementation/finalize_d13.py T:9,10,186
F0/r5/implementation/finalize_d14.py T:10,11,12,13
F0/r5/implementation/prepare.py T:10,11
F0/r5/implementation/prepare_d13.py T:9,10
F0/r5/implementation/prepare_d14.py T:9,10
F0/r5/implementation/prepare_diagnostic.py T:9,10
F0/r5/implementation/rebuild_d14.py T:9,10 C:12
F0/r5/implementation/replay.py I:8 T:14 C:30 P:43
F0/r5/implementation/replay_d13.py I:8 T:14 C:30 P:43
F0/r5/implementation/replay_d14.py I:8 T:14 C:30 P:43
F0/r5/implementation/replay_diagnostic.py I:8 T:14 C:30 P:43
F0/r5/implementation/run.py I:7 T:13 P:49
F0/r5/implementation/run_d13.py I:7 T:13,16 P:49
F0/r5/implementation/run_d14.py I:7 T:13,16,289 P:49
F0/r5/implementation/run_diagnostic.py I:7 T:13,16 P:49
F0/r5/verification/bindings.py T:12,13
F0/r5/verification/candidate_sources.py T:24,25
F0/r5/verification/cargo_review.py C:30,91 T:99
F0/r5/verification/impact.py T:9,10,11
F0/r5/verification/journeys.py T:10
F0/r5/verification/patch_replay.py T:10,11
F0/r5/verification/replay_renderer.py I:8 T:33,44 P:60
F0/runner_backend.py I:11 P:164,168,321,417 T:474
F0/runner_client.py I:10 P:221,712,889,1407
F0/runner_x11.py I:13 P:368,569,750,1002
F0/verification/recompose-r3.py T:23,77,80,101,105,109,113,117 C:51,61
D14/gui/matrix-runner.py I:7 P:204 T:207,266 C:267
D14/gui/native-round.py I:8 P:228 T:231,289,318 C:290,295,319
D14/implementation/native-cancel-oxd14-native-cancel-build.py I:7 T:25,26,28,36,91,94,182,188,196 P:109
D14/implementation/native-cancel-oxd14-native-cancel-resume.py I:6 T:24,25,28,38,56,117,123,131 P:88
D14/implementation/oxd14-backend.py T:15,16
D14/implementation/oxd14-build.py I:7 T:28,31,36 P:69
D14/implementation/oxd14-cache.py T:9
D14/implementation/oxd14-check-freeze.py T:18
D14/implementation/oxd14-coverage-analyze.py T:15
D14/implementation/oxd14-dependencies.py T:92
D14/implementation/oxd14-impact.py T:19
D14/implementation/oxd14-instrument.py P:92,152 T:109,135
D14/implementation/source-integrate.py I:5 T:31 P:57,87
D14/preflight/recover-renderer.py I:4 P:73 C:162
D14/verification/backend_replay.py I:9 T:16,17 P:50
D14/verification/bridge_replay.py T:15,16,155
D14/verification/controls_replay.py I:7 T:13,14 P:83
D14/verification/coverage_replay.py T:134,232
D14/verification/final_gates_replay.py I:7 P:106
D14/verification/journeys_replay.py C:113 T:116
D14/verification/matrix_replay.py C:30 T:71
D14/verification/native_rebound_replay.py T:84,88,102,104,108,121,124 C:92
D14/verification/notices_replay.py T:11
D14/verification/origin_replay.py T:10
D14/verification/patches_replay.py T:108
D14/verification/renderer_replay.py I:7 T:15 C:27 P:46
D14/verification/zune_replay.py T:32
PERSIST/dependencies.py I:13 P:32
PERSIST/neutral/execute.py I:11 P:145
PERSIST/neutral/supervisor.py I:14 P:105
PERSIST/prepare.py I:12 P:84
VAR/r10/init-propagation/run_checks.py I:8 P:28
VAR/r10/init-propagation/test_init.py I:13
VAR/r10/r4-freeze-preservation/test_preservation.py I:12
VAR/r10/r5-preservation/prepare_readonly.py T:236
VAR/r10/r5-preservation/test_preservation.py I:12 T:39
VAR/r4/candidate-paths/test_candidate_paths.py I:11 P:293 C:308,312
VAR/r4/f0-paths/test_paths.py T:302
VAR/r5/artifact-boundary/test_artifact_boundary.py T:105,107,149
VAR/r5/preservation/d14/test_main_preservation.py I:10 T:44,45,46
VAR/r5/preservation/extended/test_backend_preservation.py I:10 P:37
VAR/r5/preservation/extended/test_renderer_preservation.py I:9 T:44,161
VAR/r6/gitleaks/prepare_readonly_corpus.py T:21
VAR/r6/gitleaks/test_receipt_exceptions.py I:7 P:91
VAR/r6/metadata-preservation/test_metadata_preservation.py I:10 T:45,65,66,137
VAR/r6/producers-preservation/test_preservation.py I:15 T:29,121,198,200
VAR/r6/snapshot/test_legacy_regressions.py C:29
VAR/r6/snapshot/test_snapshot.py T:76,77,78
VAR/r6/test-loader/check_loader_scanners.py I:6 P:22 T:43
VAR/r6/wayland-helpers/prepare_readonly_helpers.py T:21
VAR/r7/desktop-commands/prepare_readonly_oracle.py T:122
VAR/r7/desktop-commands/test_desktop_commands.py I:12 T:124,168
VAR/r7/runner-preservation/test_preservation.py I:11
VAR/r7/toolchain-commands/test_toolchain.py I:13
VAR/r8/run-preservation/test_runs.py I:10 T:26
VAR/r8/runner-final-outputs/test_final_outputs.py I:11
VAR/r8/rustfmt/prepare_readonly.py T:248
VAR/r8/rustfmt/test_rustfmt.py I:12 T:35
VAR/r8/source-boundaries/readonly_oracle.py I:10
VAR/r8/source-boundaries/test_sources.py I:13
VAR/r9/runtime-comparison/prepare_readonly.py T:123
VAR/r9/runtime-comparison/test_comparison.py T:35
```

As coordenadas de `recompose-r3.py` mantêm as linhas originais na projeção entregue; seu conteúdo integral original não foi presumido.

Todas as pendências devem retornar à análise, seguida de planejamento, correção, testes e nova validação em contexto qualificado. Os impedimentos de ambiente mantêm os ACs dependentes incompletos; não autorizam fechamento por declaração ou reenvio deste mesmo resultado.