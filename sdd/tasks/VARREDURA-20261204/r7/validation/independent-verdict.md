**Veredito geral: REJECTED — o pedido permanece incompleto.** Há defeitos reparáveis observados e lacunas que impedem declarar “100% corrigido e verificado”.

A avaliação utilizou o pacote fornecido e os escopos autorizados. Não foram usados pareceres anteriores, histórico de conversa, rede, Git, builds Cargo ou execução gráfica. As 932 entradas de `manifest.json` conferidas coincidiram com os hashes entregues. Isso comprova consistência local do pacote, sem autenticar externamente sua origem.

| Pedido → critério | Estado | Observado, esperado e pendência |
|---|---|---|
| Documentação e retomada → AC-01 | **INCONCLUSIVE** | Os quatro snapshots íntegros passaram; fixtures distinguiram link válido, inválido, escape, symlink e snapshot alterado. O frescor distinguiu `fresh`, `stale` e digest truncado. Faltam integridade histórica dos oito snapshots projetados e bytes do alvo FLUXO. |
| Dependências → AC-02 | **INCONCLUSIVE** | O lock entregue contém versões atualizadas e os forks esperados. Não há observação atual de Clippy estrito, Deny, Trivy, Grype e OSV sobre o grafo efetivamente consumido. |
| Entradas e gates estáticos → AC-03 | **REJECTED** | Os 23 bindings de fontes e dois de políticas conferiram; Ruff passou. RustSec offline passou. **Bandit retornou exit 1, com 564 ocorrências**, sem disposição contextual completa que permita encerrá-las sob a política vigente. |
| Segurança dos scripts e consumidores → AC-04 | **REJECTED** | Gitleaks, Opengrep e YARA passaram no recorte atual, com controles negativos efetivos. Entretanto, reproduzi sobrescrita de recibos em 12 runners históricos. Permanecem lacunas de histórico e de revisão contextual descritas abaixo. |
| Rastreabilidade das 14 fases → AC-05 | **INCONCLUSIVE** | Todas as fases originais foram relacionadas às observações ou lacunas abaixo. As projeções não fornecem cobertura integral das ocorrências nem demonstram preservação de todo o material histórico. |
| SVG, renderer e comportamento nativo → AC-06 | **INCONCLUSIVE** | PNG, shaping, 19 testes do renderer e comparações integrais raster/SVG passaram. Faltam matriz gráfica de 12 células, jornadas e budgets vigentes. |
| Integridade do consumo Cargo → AC-07 | **INCONCLUSIVE** | Seleção física incluiu vendor e excluiu outputs; comparador respondeu às mutações controladas. Machete isolado passou. Faltam integração real de cópia/publicação/finalização e argv nativo registrado no objeto de consumo fornecido. |
| Exclusão do Opengrep → AC-08 | **APPROVED** | O scanner excluiu somente `application/vendor`, detectou `application/vendorized` e `scripts/vendor` e não apresentou erros. O argv planejado preserva `/application/vendor`. |
| Coleta completa estabilizada → AC-09 | **UNVERIFIED** | Não foi fornecido recibo de `run --scope complete`, com resultados de todos os checks e integridade antes/depois. O comando `plan` não substitui essa execução. |
| Repetição integral do fluxo → AC-10 | **INCONCLUSIVE** | Os dois eventos fornecidos não demonstram toda a sequência análise → planejamento → execução → testes → nova validação, nem a configuração efetiva de contexto de cada rodada exigida pelo contrato de coordenação. |

Nenhum critério obrigatório foi considerado `NOT APPLICABLE`.

**Defeitos reparáveis confirmados**

1. **Doze runners sobrescrevem recibos preexistentes.** Em observação com funções reais extraídas e colaboradores exclusivamente em memória, um `.json` anterior, sem o `.log` correspondente, não impediu o callback do processo; depois foi sobrescrito por `save()`.

   A mesma falha foi reproduzida em:

   - `sdd/tasks/FECHAMENTO-F0-20261201/r4/candidate/run.py` e `run_d2.py`;
   - `sdd/tasks/FECHAMENTO-F0-20261201/r4/optimization/run_d3.py` até `run_d12.py`.

   Em todos, `save()` começa na linha 26 e `run()` na linha 30. O esperado por POL-05 é preservar o recibo existente e rejeitar a operação antes do processo dependente. A retomada exige corrigir a reserva conjunta das saídas e verificar novamente colisões, links e concorrência.

2. **O snapshot histórico do backend omite três forks atuais.** A análise de [runner_backend.py](/tmp/material-r7-tbngkubx/sdd/tasks/FECHAMENTO-F0-20261201/runner_backend.py:101), com somente a escrita final substituída por retorno em memória, selecionou 129 inputs e **nenhum arquivo** de:

   - `vendor/iced_tiny_skia-0.14.0`;
   - `vendor/tiny-skia-0.11.4`;
   - `vendor/usvg-0.45.1`.

   Assim, alterações nesses forks não aparecem nesse inventário. O esperado é vincular a observação às entradas consumidas. A retomada exige ampliar a seleção e demonstrar invalidação por mutação relevante.

3. **A preparação histórica do cliente copia apenas dois dos cinco patches declarados.** [runner_client.py](/tmp/material-r7-tbngkubx/sdd/tasks/FECHAMENTO-F0-20261201/runner_client.py:150) seleciona `cryoglyph` e `png`, mas omite os três forks acima, embora copie o `Cargo.toml` atual que os referencia. A inconsistência foi observada em fonte; não executei a preparação nem atribuí um exit nativo hipotético.

Esses defeitos pertencem ao pedido de corrigir scripts históricos e consumidores. Os controles corretos de outros produtores ou dos runners finais não os encerram.

**Observações próprias e exits efetivos**

Os executáveis e ambientes abaixo foram os de `tools.json`; `P` representa a raiz deste pacote e `F` a raiz explicitamente fornecida em `fixtures.json`.

| Método executado | Resultado |
|---|---|
| Ruff: `check --config scripts/config/native/ruff/ruff.toml --ignore-noqa --no-fix --no-cache --output-format json`, expandindo os **260** caminhos de `python-sources.json` | **exit 0**, zero ocorrências |
| Bandit: `--quiet --configfile scripts/config/native/bandit/bandit.yaml --ini scripts/config/native/bandit/bandit.ini --ignore-nosec --baseline bandit-baseline-path-projection.json -f json`, mesmos 260 caminhos | **exit 1**, 564 ocorrências, sem erros de parsing de fontes reportados |
| Gitleaks: `dir . --config scripts/config/native/gitleaks/gitleaks.toml --redact=100 --ignore-gitleaks-allow --exit-code 10 --report-format json --report-path -` | **exit 0**, zero ocorrências no pacote |
| YARA: `scan --output-format json --recursive scripts/rules/yara-x/ox.yar .` | **exit 0**, `matches: []` |
| ShellCheck: argv exato de `tools.json`, sobre `scripts/checks/run.sh` e `scripts/lib/files.sh` | **exit 0**, zero ocorrências |
| Cargo Audit: argv exato autorizado, `--no-fetch --no-yanked`, base entregue e `--deny warnings` | **exit 0**, 338 dependências, zero vulnerabilidades e warnings sob a política existente |
| Machete: `--skip-target-dir --no-ignore .`, em `P/application`, com `PATH=/usr/bin:/bin` | **exit 0**, nenhuma dependência não utilizada |
| Opengrep: `scan`, duas regras locais, flags obrigatórias do escopo e `--project-root P --exclude /application/vendor P` | **exit 0**, zero findings, `errors: []` |
| Mesmo Opengrep na fixture, com exclusão | **exit 1**, exatamente os dois controles próprios detectados |
| Mesmo Opengrep na fixture, sem exclusão | **exit 1**, os três controles detectados |
| `bash scripts/checks/run.sh --root P --check opengrep --plan` | **exit 0**, exclusão ancorada confirmada no argv |
| `bash scripts/automate.sh plan --root P --scope complete` | **exit 0**, 26 checks; nenhum check de `.scopes.complete` omitido |
| `verify_origin.py <archive-local>` e `reobserve_origin.py <diretório-origin>` | Ambos **exit 0** |
| `png18_codec --nocapture` | **exit 0**, três testes |
| `shaping --nocapture`, com a fonte explícita autorizada | **exit 0**, um teste |
| `renderer-tests --test-threads=1 --skip f0_offscreen_equivalence --skip f0_svg_embedded_branding_integral_rgba` | **exit 0**, 19 testes |
| Renderer integral somente leitura: equivalência offscreen, estratégias `union` e `grouped` | Ambos **exit 0**, comparação dos 20 buffers por execução |
| Renderer integral somente leitura: branding SVG | **exit 0**, 12 buffers RGBA e 12 metadados comparados integralmente |
| Referências negativas: ausente, truncada, offscreen alterado, RGBA SVG alterado e metadado SVG alterado | Cada execução retornou **exit 101**, rejeitando a entrada correspondente |

Uma tentativa inicial do Opengrep usou `--metrics`, não reconhecido por esse executável: **exit 2, sem JSON válido**. A chamada foi corrigida para usar o ambiente autorizado, com métricas desligadas, e os resultados válidos estão separados na tabela.

As primeiras exibições extensas de manifest e Bandit sofreram truncamento no transporte. Recolhi separadamente os metadados e o mapa compacto de coordenadas; não tratei as exibições truncadas como evidência completa.

Também observei, sem executar aplicações ou filhos nativos:

- As cinco fixtures de links e três de frescor, com respostas esperadas.
- Os 16 casos de artefatos: dois aceitos; os demais rejeitados antes de ler FIFO ou seguir symlink.
- Os nove casos de helpers Wayland: positivo aceito; oito negativos rejeitados.
- Os oito casos de colisão dos produtores F0/D14: `FileExistsError`.
- As 15 fixtures do snapshot D14: cinco mutações relevantes alteraram os bindings; documento externo e target não alteraram; sete entradas inválidas foram rejeitadas.
- `source_selection` real, com transporte sem escrita: **exit 0**, os 19 caminhos esperados, incluindo nomes incomuns.
- `verify_source_inventory` real com inventários em memória: positivo e alterações excluídas retornaram **0**; alterações relevantes e falhas de produtor modeladas retornaram **1**. Isso verifica o comparador; não comprova enumeração, hashing ou durabilidade reais da integração.
- Guards desktop: 1.872 combinações de metadados e 32 rejeições lexicais, sem divergência do esperado.
- Os helpers atuais de toolchain, vinculados às cópias finais: 58 avaliações em memória sem divergência; sysroot divergente rejeitado pelo consumidor.
- Reservas dos runners finais: colisões impediram callbacks; corridas deixaram somente reservas próprias parciais antes da rejeição. Não foi demonstrada transação ou durabilidade de filesystem.

**Rastreabilidade das 14 fases originais**

A referência é o objeto autorizado `sdd/tasks/VARREDURA-20261204/r2/validation/round3/original-diagnostics.json`. Índices abaixo começam em zero e preservam a multiplicidade original.

| Fase | Correspondência atual ou lacuna |
|---|---|
| `ox` | 94 coordenadas de links e 31 de frescor examinadas por partição. Quatro snapshots íntegros passaram. Oito projeções permitem exame lexical, sem renovar seus pins históricos. `links[76]` depende do alvo FLUXO não fornecido. |
| `governance-tests` | Mesmas coordenadas; controles focados executados. A suíte global não foi executada, conforme o escopo. |
| `ruff` | Bindings conferidos e corpus completo de 260 fontes: exit 0. |
| `rust-clippy` | As quatro coordenadas originais de duplicação foram confrontadas com lock/políticas atuais. Falta gate estrito sobre o grafo efetivo. |
| `deny` | Mesma limitação de grafo; falta execução atual de Deny. |
| `audit` | Projeção positiva de 1.600 arquivos conferida; 1.597 advisories consumidos pelo scan offline, exit 0. |
| `gitleaks` | Das 195 coordenadas originais, 28 têm linhas fornecidas; 167 permanecem ausentes. Controles das 28 passaram conforme descrito abaixo. |
| `history` | Somente o diagnóstico agregado é autorizado. Sem detalhe, remediação ou nova observação histórica demonstrados. |
| `opengrep` | As duas fontes originais com `exec` estão preservadas como `.py.txt`; não encontrei referências a seus nomes no corpus Python atual. Scan atual e controles de exclusão passaram. Isso não executa os consumidores históricos completos. |
| `osv` | O lock atual não contém `rustybuzz 0.20.1`; o fork usa `harfrust`. Falta confirmação pelo scanner e pelo grafo efetivo. |
| `trivy` | O lock entregue contém `bytes 1.12.1`. O lock vendor da coordenada original não foi fornecido; sua ausência no pacote não prova remediação no repositório integral. |
| `grype` | Mesma limitação da coordenada `bytes` original. |
| `bandit` | Bindings válidos, mas scan atual falhou com 564 ocorrências; revisão contextual integral permanece pendente. |
| `malware` | YARA atual passou. O workflow da coordenada original não foi fornecido; sua ausência não demonstra, isoladamente, correção da causa e preservação histórica. |

As 28 coordenadas Gitleaks fornecidas são `gitleaks_worktree[20..21,24..25,28..33,138..147,154..155,161..162,171..174]`. As **167 ausentes** são `[0..19,22..23,26..27,34..137,148..153,156..160,163..170,175..194]`, correspondentes a 76 registros não fornecidos.

Nos controles Gitleaks:

- As 22 linhas dos recibos atuais foram aceitas: exit 0. Cada corpus alterando caminho, chave, digest, aspas, pontuação, indentação ou novo segredo retornou **exit 10 com 22 findings**.
- As 28 linhas históricas foram aceitas: exit 0. Alterações de caminho, chave e digest retornaram **exit 10 com 28 findings**; o controle sem allowlists também detectou as 28.
- Os dois digests de fontes estáticas correspondentes foram recomputados com sucesso.

Isso sustenta a precisão dessas exceções fornecidas, sem provar resolução das 195 ocorrências ou da fase `history`.

Para frescor, `evidence_stale_paths_permitted[0..20]` corresponde ao recorte F0: os hashes históricos de Cargo continuam distintos dos atuais e os campos correntes fornecidos permanecem `UNVERIFIED`. Não renovei aprovação histórica. As dez coordenadas `[21..30]`, de FLUXO, continuam sem material.

**Bandit: alcance da conclusão e pendências**

O resultado foi **564 alertas, não 564 vulnerabilidades demonstradas**: B108=330, B603=138, B404=89, B607=5, B405=1 e B314=1.

A inspeção identificou premissas distintas:

- B404 corresponde a imports de `subprocess`; o import isolado não demonstra exploração.
- Os dois alertas XML em `docs/assets/check.py:6,61` pertencem ao exame de SVGs do repositório. Não demonstrei entrada externa nem exploração nessa fronteira.
- Os guards desktop, de artefatos e de helpers receberam observações próprias positivas e negativas. Isso não demonstra a instalação real nem todas as chamadas posteriores.
- B603 exige qualificar o executável e os valores consumidos; a ausência de shell não encerra essa análise.
- B108 inclui constantes históricas, leituras, diretórios privados e fixtures. O literal `/tmp` isolado não demonstra falha.
- Permanecem dependências de PATH em `runtime_bindings.py:84`, `reobserve_candidate.py:41` e `governance_support.py:50`. Não executei esses comandos nem demonstrei exploração; sua qualificação permanece pendente.

**A revisão contextual de todas as coordenadas não foi concluída.** Portanto, não concedo disposição coletiva por regra nem aceito o gate. O mapa abaixo delimita as ocorrências atuais ainda não encerradas sob a política.

Prefixos: `F=sdd/tasks/FECHAMENTO-F0-20261201/`, `I=sdd/tasks/INTEGRACAO-D14-20261202/`, `V=sdd/tasks/VARREDURA-20261204/`. Os números à esquerda de `:` são os sufixos das regras Bandit.

```text
docs/assets/check.py 314:61 405:6
scripts/tests/support.py 404:7 603:48,97
scripts/tests/test_automation.py 108:175
scripts/tests/test_gitleaks_manifest_exceptions.py 404:11 603:45
scripts/tests/test_preparation.py 404:6 603:21 607:21
scripts/tests/test_process_lifecycle.py 404:5 603:35 607:35
scripts/tests/test_snapshots.py 404:8 603:64
scripts/tests/test_terminal_progress.py 404:15 603:127,353,397,515,550

F/gui/ox-f0-mutter-probe-bound.py 108:75 404:11 603:123,156,239,332,362
F/gui/ox-f0-mutter-probe-final.py 108:72 404:9 603:120,153,236,329,359
F/gui/ox-f0-mutter-probe-union.py 108:75 404:11 603:124,157,244,338,368
F/gui/ox-f0-mutter-probe.py 108:72 404:9 603:106,139,191,278,308
F/gui/ox-f0-private-bus-probe.py 404:5 603:72,126
F/gui/ox-f0-wayland-journey-final.py 404:3 603:202,213,352,364,377
F/gui/ox-f0-wayland-journey.py 404:3 603:202,213,321,333,346
F/gui/ox-f0-wayland-matrix.py 404:6 603:139,194,348,360
F/r2/verification/observe.py 108:335
F/r3/candidate/build.py 108:20 404:10 603:96
F/r3/candidate/finalize.py 108:13
F/r3/candidate/prepare.py 108:16,21,59
F/r3/candidate/runtime_bindings.py 108:14 404:7 603:84 607:84
F/r3/equivalence/replay.py 108:26 404:6 603:46
F/r3/gui/archive_measurements.py 108:45,66
F/r3/gui/compare_pixels.py 108:35
F/r3/gui/run_native.py 108:46,54,60,60,287 404:12 603:133,180,238
F/r3/measurements/summarize.py 108:10
F/r3/measurements/summarize_wayland.py 108:10
F/r3/verification/reobserve_archives.py 108:8,9
F/r3/verification/reobserve_candidate.py 108:13,14 404:6 603:41 607:41
F/r3/verification/reobserve_impact.py 108:9,10
F/r3/verification/reobserve_measurements.py 108:9
F/r3/verification/replay_metadata.py 108:12,25 404:6 603:50
F/r3/verification/replay_renderer.py 108:13,14 404:7 603:53

F/r4/candidate/finalize_d2.py 108:10,45
F/r4/candidate/patch.py 108:10,183
F/r4/candidate/patch_text_damage.py 108:8,28
F/r4/candidate/prepare.py 108:12,13,14,15,49,87
F/r4/candidate/prepare_d2.py 108:8,9,33
F/r4/candidate/report.py 108:10
F/r4/candidate/run.py 108:12,15 404:6 603:35
F/r4/candidate/run_d2.py 108:12,15 404:6 603:36
F/r4/gui/probe_wayland.py 108:22,40
F/r4/gui/probe_x11.py 108:22,40
F/r4/optimization/finalize_d12.py 108:9,10,11
F/r4/optimization/patch_d11.py 108:5,25
F/r4/optimization/patch_d12.py 108:5,26
F/r4/optimization/patch_d4.py 108:6,26
F/r4/optimization/patch_d5.py 108:6,26
F/r4/optimization/patch_d6.py 108:6,7,27
F/r4/optimization/patch_restricted_fill.py 108:6,7,27
F/r4/optimization/prepare_d10.py 108:6,7,185
F/r4/optimization/prepare_d11.py 108:8,9
F/r4/optimization/prepare_d12.py 108:6,7
F/r4/optimization/prepare_d4.py 108:11,12,39
F/r4/optimization/prepare_d7.py 108:6,7
F/r4/optimization/prepare_d8.py 108:6,7,165
F/r4/optimization/run_d3.py 108:12,15 404:6 603:36
F/r4/optimization/run_d4.py 108:12,15 404:6 603:36
F/r4/optimization/run_d5.py 108:12,15 404:6 603:36
F/r4/optimization/run_d6.py 108:12,15 404:6 603:36
F/r4/optimization/run_d7.py 108:12,15 404:6 603:36
F/r4/optimization/run_d8.py 108:12,15 404:6 603:36
F/r4/optimization/run_d9.py 108:12,15 404:6 603:36
F/r4/optimization/run_d10.py 108:12,15 404:6 603:36
F/r4/optimization/run_d11.py 108:12,15 404:6 603:36
F/r4/optimization/run_d12.py 108:12,15 404:6 603:36
F/r4/verification/d11_source.py 108:11,34,81
F/r4/verification/d12_source.py 108:11,34,83
F/r4/verification/d2.py 108:69
F/r4/verification/d5_source.py 108:11,34,81
F/r4/verification/d_gui.py 108:11
F/r4/verification/final_bindings.py 108:12,48,69,77,90
F/r4/verification/matrix.py 108:11
F/r4/verification/metadata_d10.py 108:12,44,71 404:5 603:49
F/r4/verification/metadata_d11.py 108:12,44,65,71 404:5 603:49
F/r4/verification/metadata_d12.py 108:12,44,65,71 404:5 603:49
F/r4/verification/metadata_d5.py 108:12,44,65,71 404:5 603:49
F/r4/verification/metadata_d6.py 108:12,44,71 404:5 603:49
F/r4/verification/metadata_d8.py 108:12,44,71 404:5 603:49
F/r4/verification/origin.py 108:11
F/r4/verification/patches.py 108:11,84
F/r4/verification/prepare_renderer.py 108:9
F/r4/verification/replay_d10.py 108:13,27 404:7 603:42
F/r4/verification/replay_d11.py 108:13,27 404:7 603:42
F/r4/verification/replay_d12.py 108:13,27 404:7 603:42
F/r4/verification/replay_d5.py 108:13,27 404:7 603:42
F/r4/verification/replay_d6.py 108:13,27 404:7 603:42
F/r4/verification/replay_d8.py 108:13,27 404:7 603:42
F/r4/verification/x11_metrics.py 108:9

F/r5/implementation/finalize.py 108:10,11
F/r5/implementation/finalize_d13.py 108:9,10,186
F/r5/implementation/finalize_d14.py 108:10,11,12,13
F/r5/implementation/prepare.py 108:10,11
F/r5/implementation/prepare_d13.py 108:9,10
F/r5/implementation/prepare_d14.py 108:9,10
F/r5/implementation/prepare_diagnostic.py 108:9,10
F/r5/implementation/rebuild_d14.py 108:9,10,12
F/r5/implementation/replay.py 108:14,30 404:8 603:43
F/r5/implementation/replay_d13.py 108:14,30 404:8 603:43
F/r5/implementation/replay_d14.py 108:14,30 404:8 603:43
F/r5/implementation/replay_diagnostic.py 108:14,30 404:8 603:43
F/r5/implementation/run.py 108:13 404:7 603:43
F/r5/implementation/run_d13.py 108:13,16 404:7 603:43
F/r5/implementation/run_d14.py 108:13,16,269 404:7 603:43
F/r5/implementation/run_diagnostic.py 108:13,16 404:7 603:43
F/r5/verification/bindings.py 108:12,13
F/r5/verification/candidate_sources.py 108:24,25
F/r5/verification/cargo_review.py 108:30,91,99
F/r5/verification/impact.py 108:9,10,11
F/r5/verification/journeys.py 108:10
F/r5/verification/patch_replay.py 108:10,11
F/r5/verification/replay_renderer.py 108:33,44 404:8 603:60
F/runner_backend.py 108:396 404:11 603:84,88,242,339
F/runner_client.py 404:10 603:137,588,765,1283
F/runner_x11.py 404:13 603:368,569,750,1002
F/verification/recompose-r3.py 108:23,51,61,77,80,101,105,109,113,117

I/gui/matrix-runner.py 108:207,266,267 404:7 603:204
I/gui/native-round.py 108:231,289,290,295,318,319 404:8 603:228
I/implementation/native-cancel-oxd14-native-cancel-build.py 108:25,26,28,36,91,94,182,188,196 404:7 603:109
I/implementation/native-cancel-oxd14-native-cancel-resume.py 108:24,25,28,38,56,117,123,131 404:6 603:88
I/implementation/oxd14-backend.py 108:15,16
I/implementation/oxd14-build.py 108:28,31,36 404:7 603:69
I/implementation/oxd14-cache.py 108:9
I/implementation/oxd14-check-freeze.py 108:18
I/implementation/oxd14-coverage-analyze.py 108:15
I/implementation/oxd14-dependencies.py 108:92
I/implementation/oxd14-impact.py 108:19
I/implementation/oxd14-instrument.py 108:109,135 603:92,152
I/implementation/source-integrate.py 108:31 404:5 603:57,87
I/preflight/recover-renderer.py 108:162 404:4 603:73
I/verification/backend_replay.py 108:16,17 404:9 603:50
I/verification/bridge_replay.py 108:15,16,155
I/verification/controls_replay.py 108:13,14 404:7 603:83
I/verification/coverage_replay.py 108:134,232
I/verification/final_gates_replay.py 404:7 603:106
I/verification/journeys_replay.py 108:113,116
I/verification/matrix_replay.py 108:30,71
I/verification/native_rebound_replay.py 108:84,88,92,102,104,108,121,124
I/verification/notices_replay.py 108:11
I/verification/origin_replay.py 108:10
I/verification/patches_replay.py 108:108
I/verification/renderer_replay.py 108:15,27 404:7 603:46
I/verification/zune_replay.py 108:32

sdd/tasks/PREFLIGHT-PERSISTENCIA-20261201/dependencies.py 404:13 603:32
sdd/tasks/PREFLIGHT-PERSISTENCIA-20261201/neutral/execute.py 404:11 603:145
sdd/tasks/PREFLIGHT-PERSISTENCIA-20261201/neutral/supervisor.py 404:14 603:105
sdd/tasks/PREFLIGHT-PERSISTENCIA-20261201/prepare.py 404:12 603:84
V/r4/candidate-paths/test_candidate_paths.py 108:308,312 404:11 603:293
V/r4/f0-paths/test_paths.py 108:302
V/r5/artifact-boundary/test_artifact_boundary.py 108:105,107,149
V/r5/preservation/d14/test_main_preservation.py 108:44,45,46 404:10
V/r5/preservation/extended/test_backend_preservation.py 404:10 603:37
V/r5/preservation/extended/test_renderer_preservation.py 108:44,161 404:9
V/r6/gitleaks/prepare_readonly_corpus.py 108:21
V/r6/gitleaks/test_receipt_exceptions.py 404:7 603:91
V/r6/metadata-preservation/test_metadata_preservation.py 108:45,65,66,137 404:10
V/r6/producers-preservation/test_preservation.py 108:29,121,198,200 404:15
V/r6/snapshot/test_legacy_regressions.py 108:29
V/r6/snapshot/test_snapshot.py 108:76,77,78
V/r6/test-loader/check_loader_scanners.py 108:43 404:6 603:22
V/r6/wayland-helpers/prepare_readonly_helpers.py 108:21
V/r7/desktop-commands/prepare_readonly_oracle.py 108:122
V/r7/desktop-commands/test_desktop_commands.py 108:124,168 404:12
V/r7/runner-preservation/test_preservation.py 404:11
V/r7/toolchain-commands/test_toolchain.py 404:13
sdd/tools/tests/test_validate.py 404:11 603:597
tools/governance/scripts/governance_support.py 404:15 603:50 607:50
tools/governance/tests/test_check_ox.py 404:8 603:296,309
tools/governance/tests/test_instruction_routes.py 404:12 603:232,252
tools/governance/tests/test_security_quality.py 108:98,127,283,349 404:6 603:87,116,273,340
tools/governance/tests/test_task_closure.py 108:57,157,168 404:6 603:49,81,116,150,166
```

**Limites restantes e condições de retomada**

- **AC-01/05:** fornecer recortes qualificados suficientes para os oito snapshots projetados, o alvo FLUXO e suas dez coordenadas de frescor, preservando os bindings históricos. O permalink atual do README de tiny-skia coincide com o commit do `.cargo_vcs_info.json` entregue; sua disponibilidade externa não foi observada.
- **AC-02/03:** executar os gates dependentes no ambiente permitido e fornecer evidência do grafo efetivo. A base RustSec positiva conferiu, mas seu digest de projeção identifica bytes diferentes da geração revisada; `last-commit` e `last-updated` nativos foram `null`. Data e proveniência dependem do registro de confiança separado.
- **AC-03/04:** concluir a revisão contextual das coordenadas Bandit, corrigir os defeitos demonstrados e qualificar os consumidores pendentes, sem alterar silenciosamente baseline, política ou supressões.
- **AC-04/05:** fornecer disposição rastreável para as 167 coordenadas Gitleaks ausentes, o diagnóstico agregado de history e os materiais originais não fornecidos de Trivy/Grype/malware.
- **AC-06:** observar as 12 células X11/Wayland, jornadas e budgets: resposta ≤120 ms, RSS ≤64 MiB, draw/present-return ≤125 ms e CPU idle ≤5%, com amostragem e envelope adotados. O timing impresso por `f0_mask_cost` não foi contado como gate. A origem local recomposta — 786 entradas, 211 árvores e 14 blobs — não autentica externamente o archive nem prova promoção do candidato.
- **AC-07:** realizar integração autorizada com escrita descartável para cópia, scanner, comparação e finalização. O objeto fornecido contém 415 bindings e 513 entradas, incluindo 310 bindings vendor, mas não registra o argv nativo. Documentos e configuração projetados impedem reprodução byte a byte de todos os inputs originais.
- **AC-09:** fornecer recibo completo, exit 0, nenhum finding/check falho ou bloqueado e comprovação de inputs estabilizados durante toda a coleta.
- **AC-10:** fornecer sequência factual suficiente e configuração efetiva das rodadas conforme `coordination-contract.md`. Não é necessário um histórico assinado específico, mas os dois eventos prospectivos atuais são insuficientes. Contexto novo declarado, por si só, não comprova todas as condições de isolamento exigidas.

O pedido está coberto pelos dez critérios; os defeitos de preservação e de consumidores detalham exigências já presentes, sem reduzir o escopo. **O fechamento não está autorizado por este parecer: as pendências devem retornar à análise, seguir pelo planejamento, correção, testes e nova validação em contexto qualificado.**