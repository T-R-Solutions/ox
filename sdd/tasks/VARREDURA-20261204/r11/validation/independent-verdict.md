**Veredito global: REJECTED. O pedido não está integralmente corrigido e verificado.**

Há uma falha atual no gate Bandit e pendências de observação, proveniência e integração. Somente AC-08 possui evidência suficiente para aprovação integral nesta rodada. Nenhum critério foi considerado inaplicável.

Examinei os documentos solicitados, o material autorizado e os dez critérios. Os 1.103 arquivos do manifesto corresponderam aos hashes declarados no início e no fim da observação. Isso demonstra estabilidade do pacote examinado; não demonstra estabilidade de uma execução completa no repositório original.

| Pedido → critério | Estado | Observado, esperado e pendência |
|---|---|---|
| Documentação e retomada → **AC-01** | **INCONCLUSIVE** | Os controles de links válidos, inválidos, alterados, symlinks e escape responderam corretamente. Os quatro snapshots íntegros passaram. Das 94 ocorrências originais, duas referências obsoletas foram removidas e 92 possuem destino lexical no material entregue. Entretanto, oito snapshots e vários destinos são projeções: sua integridade histórica integral não foi reobservada. Os controles de freshness distinguiram `fresh`, `stale` e hash malformado. A reabertura documental das 31 coordenadas não comprova sua revalidação funcional. |
| Dependências e scanners → **AC-02** | **UNVERIFIED** | O lock contém `bytes 1.12.1`, uma versão de `kurbo` e de `miniz_oxide`, e não contém `rustybuzz`. As árvores técnicas fornecidas não mostraram duplicidades remanescentes fora das exceções examinadas. Faltam Clippy estrito, Deny completo e observações atuais de Trivy, Grype e OSV. `cargo-deny --version` não satisfaz esses gates. |
| Entradas Ruff/Bandit/RustSec → **AC-03** | **REJECTED** | Os 23 bindings estáticos e dois bindings de políticas configurados correspondem ao material. Ruff passou sobre as 307 fontes. Cargo Audit offline passou com a base fornecida. **Bandit retornou exit 1, com 535 ocorrências e nenhum erro de parsing.** O esperado é aceitação pelas políticas vigentes; essa condição não foi atendida. |
| Segurança e causas dos achados → **AC-04** | **INCONCLUSIVE** | Gitleaks, Opengrep e YARA passaram no pacote autorizado. Os controles negativos de Gitleaks continuaram detectáveis. Recomputei os digests de 174 campos históricos; faltam os campos de 21 ocorrências originais e a disposição verificável do achado agregado de history. A revisão contextual dos avisos Bandit permanece parcialmente inconclusiva. |
| Rastreabilidade das 14 fases → **AC-05** | **INCONCLUSIVE** | Todas as fases originais foram confrontadas com material atual, observação própria ou lacuna, conforme a tabela abaixo. Persistem ausência de recibos completos, campos históricos omitidos e limitações das projeções. Nenhuma aprovação histórica foi renovada. |
| SVG, renderer e comportamento nativo → **AC-06** | **UNVERIFIED** | Passaram PNG, shaping, 19 testes do renderer e as comparações integrais de raster/SVG. Referências ausentes, truncadas ou alteradas foram rejeitadas. **Faltam as jornadas e as 12 células GUI X11/Wayland**, com os budgets adotados. Equivalência raster não demonstra desempenho GUI. |
| Integridade do consumo Cargo → **AC-07** | **INCONCLUSIVE** | O seletor incluiu vendor, excluiu outputs e preservou nomes especiais. O comparador, com colaboradores em memória, rejeitou alterações de conteúdo, conjunto, modo, tipo e falha de enumeração. Machete standalone passou. Os conjuntos foram reconciliados: 414 arquivos consumidos da aplicação, uma configuração, cinco referências exclusivas e 513 entradas selecionadas. **O objeto nativo declara `argv_recorded: false`; cópia, execução e publicação integradas não foram reproduzidas.** |
| Exclusão Opengrep → **AC-08** | **APPROVED** | O argv publicado contém `--project-root /project --exclude /application/vendor`. A fixture nativa excluiu somente `application/vendor`; detectou `application/vendorized` e `scripts/vendor`. Sem exclusão, detectou os três arquivos. Nenhum erro do scanner. |
| Coleta completa estabilizada → **AC-09** | **UNVERIFIED** | O planejamento público foi observado, com 26 checks; contém os 24 da seleção legada e acrescenta os dois checks de scripts. **Não foi fornecido o recibo exigido de `run --scope complete`**, com resultados e integridade durante toda a coleta. Planejamento e estabilidade deste pacote não substituem esse recibo. |
| Ciclo obrigatório de correção → **AC-10** | **INCONCLUSIVE** | Os eventos fornecidos registram retornos à análise e etapas posteriores. Porém, os recortes r4–r10 têm lacunas de etapas/timestamps; r4 e r5 não possuem eventos nominais de processo fornecidos. A configuração CLI é prospectiva e não comprova todas as opções efetivas. Esta sessão também recebeu instruções automáticas e catálogo de skills: não certifico contexto composto exclusivamente pelo pacote. Falta qualificação suficiente para declarar o ciclo integralmente cumprido. |

As observações nativas tiveram estes resultados. Os exits abaixo pertencem às ferramentas, independentemente do exit do script que capturou suas saídas.

| Método efetivamente executado | Resultado |
|---|---|
| Bandit com o argv completo de `tools.json`, baseline absoluto e lista conferida contra `python-sources.json` | **Exit 1**; 535 ocorrências: B108=329, B603=116, B404=90; `errors=[]`. |
| Ruff `check`, configuração entregue, `--ignore-noqa --no-fix --no-cache --output-format json`, mesmas 307 fontes | **Exit 0**; `[]`. |
| Gitleaks `dir .`, política entregue, redação integral, `--ignore-gitleaks-allow --exit-code 10 --report-path -` | **Exit 0**; nenhum finding no pacote. |
| YARA `scan --output-format json --recursive scripts/rules/yara-x/ox.yar .` | **Exit 0**; `matches=[]`. |
| Opengrep com flags autorizadas, regras locais e exclusão ancorada | Pacote: **exit 0**, zero findings, zero erros. Fixture: **exit 1**, dois findings; sem exclusão: **exit 1**, três findings, ambos esperados. |
| ShellCheck com o argv e rcfile de `tools.json` | **Exit 0**; `[]`. |
| Cargo Audit com argv/cwd/CARGO_HOME de `tools.json`, sem fetch e sem lookup de yanked | **Exit 0**; 1.597 advisories, zero vulnerabilidades e warnings sob a política existente. |
| Cargo Machete `--skip-target-dir --no-ignore .` em `application` | **Exit 0**; nenhuma dependência não utilizada. |
| Cargo Deny `--version` | **Exit 0**; versão 0.20.2. Nenhum check Deny executado. |
| `bash scripts/automate.sh plan --root /tmp/material-r11-r3zvqxmn --scope complete` | **Exit 0**; somente planejamento. |
| `bash scripts/checks/run.sh --root /tmp/material-r11-r3zvqxmn --check opengrep --plan` | **Exit 0**; argv examinado. |
| `verify_origin.py <archive-local>` e `reobserve_origin.py <diretório-origin>` | Ambos **exit 0**; consistência local do archive, 14 blobs e recomposição de 211 árvores. Não houve reautenticação externa. |
| Binários autorizados `png18_codec`, `shaping` e `renderer-tests` com as exclusões exigidas | **Exit 0**; respectivamente 3, 1 e 19 testes passaram. |
| `renderer-integral-readonly`, testes exatos de offscreen e SVG | Positivos: **exit 0**. Cinco controles negativos: **exit 101**, conforme esperado. |
| Métodos de contexto lexical | **Exit 0**; 50 comparações/150 controles; 14 allocators e 29 chamadas com guards vinculados; mutações dos 43 sites rejeitadas. |

A primeira tentativa de Opengrep acrescentou indevidamente `--metrics` e retornou exit 2. Descartei essa tentativa e repeti com o argv autorizado, usando o ambiente de métricas desligadas.

As verificações próprias de seleção, inventário, parser, preservação e guards também produziram resultados favoráveis dentro de seus limites: 16 casos físicos de artefato; 80 controles simulados de metadados desktop; 80 casos de preservação r4/r5; 13 de reserva em `finalize`; 36 controles de sufixos; e rejeição de sete mutações do inventário. O parser rejeitou JSON vazio, inválido, não finito, com encoding inválido e com estrutura insuficiente, preservando os bytes coletados no modelo. Essas observações em memória não demonstram concorrência ou durabilidade nativa.

A correspondência das 14 fases originais permanece assim:

| Fase original | Correspondência atual e pendência |
|---|---|
| `ox` | 94 links e 31 coordenadas de evidência examinados; projeções e revalidação semântica impedem fechamento. |
| `governance-tests` | Mesmas coordenadas de governança, preservadas como ocorrências desta fase; controles focados passaram, suíte global não executada. |
| `ruff` | Bloqueio original de binding confrontado; bindings configurados correspondem e scan atual passou. |
| `rust-clippy` | Quatro coordenadas originais de duplicidades confrontadas com lock/árvores; gate estrito ausente. |
| `deny` | Mesmas quatro coordenadas confrontadas com política e seleção efetiva; gate completo ausente. |
| `audit` | Base positiva de 1.600 arquivos conferida; audit offline passou. Geração revisada e projeção conservam identidades distintas. |
| `gitleaks` | 174/195 coordenadas com campos examináveis; 21 continuam sem material suficiente. |
| `history` | Somente o agregado original de findings está autorizado; quantidade e disposição por ocorrência permanecem desconhecidas. |
| `opengrep` | Duas coordenadas originais confrontadas com fontes atuais/transcrições; scan atual e controles de exclusão passaram. |
| `osv` | Alvo original `rustybuzz 0.20.1` ausente do lock atual; resolução pelo scanner não reobservada. |
| `trivy` | Coordenada original no lock aninhado confrontada com inventário atual; scan atual ausente. |
| `grype` | Mesmo alvo original confrontado; scan próprio atual ausente, sem transpor conclusão de Trivy. |
| `bandit` | Bloqueio original confrontado; scan atual válido **falha com 535 ocorrências**. |
| `malware` | Workflow original confrontado com inventário atual; YARA passou no recorte, sem equivaler a varredura integral do repositório. |

As pendências que devem retornar à análise são:

1. **Bandit e revisão contextual.** O exit 1 é uma falha atual do gate, não prova de 535 vulnerabilidades. As 50 comparações vinculadas são operações lexicais; os 90 B404 são imports, sem execução de processo por si mesmos. Os 14 sites de allocator e 29 chamadas com guard tiveram forma e bindings conferidos, mas isso não autentica o ambiente, todos os argumentos ou efeitos posteriores. As demais fronteiras de caminhos/processos não receberam disposição contextual suficiente para aceite. O inventário completo abaixo preserva todas as coordenadas observadas.
2. **Vinte e uma ocorrências Gitleaks sem campos fornecidos:** `FLUXO-SDD-20261130/migration-evidence-r2.json`, linhas 1349, 1355, 1358, 1386 e 1506; e `full-verification-inputs.json` de `SDD-ENXUTO-20261123/r5` e `SDD-AJUSTES-20261124/r4`, cada um nas linhas 65, 141, 147, 150, 158, 296, 369 e 504. Também permanece pendente a disposição do agregado de history. Retomada exige material recortado permitido ou decisão externa verificável.
3. **Integridade histórica e freshness.** Faltam bytes integrais dos oito snapshots projetados e observação funcional suficiente das coordenadas reabertas. Os hashes históricos não devem ser renovados para acomodar bytes atuais.
4. **Gates de dependências.** Retomar Clippy, Deny, OSV, Trivy e Grype em ambiente qualificado, com permissões e recibos adequados. Inspeção de grafo e versão de ferramenta não satisfazem esses gates.
5. **GUI e budgets.** Observar as 12 células X11/Wayland, jornadas e limites adotados: resposta ≤120 ms, RSS ≤64 MiB, draw/present-return ≤125 ms e CPU idle ≤5%, com a amostragem prescrita.
6. **Integração do consumo Cargo.** Fornecer observação nativa da seleção, cópia, consumo, comparação e finalização, incluindo argv efetivo. Os modelos e o Machete standalone cobrem apenas partes dessa cadeia.
7. **Execução completa.** Publicar o recibo atual de `run --scope complete`, com cada check, exits, findings, falhas/bloqueios e vínculos que detectem mudanças durante a coleta.
8. **Coordenação e contexto.** Qualificar as configurações efetivas e os limites de cada rodada; registrar as etapas faltantes sem reconstruí-las por inferência. Toda pendência deve seguir análise → planejamento → execução → testes → nova validação. Impedimentos mantêm o trabalho incompleto.

Não identifiquei requisito textual adicional claramente omitido dos dez ACs. Isso não permite afirmar cobertura integral das pendências do repositório além do recorte fornecido.

Para preservar todas as ocorrências Bandit, seguem as coordenadas. `108`, `603` e `404` significam B108, B603 e B404. As repetições de linha foram mantidas. Prefixos:

- `F` = `sdd/tasks/FECHAMENTO-F0-20261201`
- `D` = `sdd/tasks/INTEGRACAO-D14-20261202`
- `P` = `sdd/tasks/PREFLIGHT-PERSISTENCIA-20261201`
- `V` = `sdd/tasks/VARREDURA-20261204`

```text
scripts/tests/test_gitleaks_manifest_exceptions.py 404=11; 603=45
scripts/tests/test_snapshots.py 404=8; 603=64
F/gui/ox-f0-mutter-probe-bound.py 404=11; 108=75; 603=123,156,239,332,362
F/gui/ox-f0-mutter-probe-final.py 404=9; 108=72; 603=120,153,236,329,359
F/gui/ox-f0-mutter-probe-union.py 404=11; 108=75; 603=124,157,244,338,368
F/gui/ox-f0-mutter-probe.py 404=9; 108=72; 603=106,139,191,278,308
F/gui/ox-f0-private-bus-probe.py 404=5; 603=72,126
F/gui/ox-f0-wayland-journey-final.py 404=3; 603=202,213,352,364,377
F/gui/ox-f0-wayland-journey.py 404=3; 603=202,213,321,333,346
F/gui/ox-f0-wayland-matrix.py 404=6; 603=139,194,348,360
F/r2/verification/observe.py 108=335
F/r3/candidate/build.py 404=10; 108=20; 603=96
F/r3/candidate/finalize.py 108=191
F/r3/candidate/prepare.py 108=16,21,59
F/r3/candidate/runtime_bindings.py 404=9; 108=240; 603=315
F/r3/equivalence/replay.py 404=6; 108=26; 603=46
F/r3/gui/archive_measurements.py 108=45,66
F/r3/gui/compare_pixels.py 108=35
F/r3/gui/run_native.py 404=12; 108=46,54,60,60,287; 603=133,180,238
F/r3/measurements/summarize.py 108=10
F/r3/measurements/summarize_wayland.py 108=10
F/r3/verification/reobserve_archives.py 108=8,9
F/r3/verification/reobserve_candidate.py 404=8; 108=61,62; 603=90
F/r3/verification/reobserve_impact.py 108=9,10
F/r3/verification/reobserve_measurements.py 108=9
F/r3/verification/replay_metadata.py 404=6; 108=12,25; 603=50
F/r3/verification/replay_renderer.py 404=7; 108=13,14; 603=53
F/r4/candidate/finalize_d2.py 108=10,45
F/r4/candidate/patch.py 108=10,183
F/r4/candidate/patch_text_damage.py 108=8,28
F/r4/candidate/prepare.py 108=12,13,14,15,49,87
F/r4/candidate/prepare_d2.py 108=8,9,33
F/r4/candidate/report.py 108=10
F/r4/candidate/run.py 404=6; 108=12,15; 603=41
F/r4/candidate/run_d2.py 404=6; 108=12,15; 603=42
F/r4/gui/probe_wayland.py 108=22,40
F/r4/gui/probe_x11.py 108=22,40
F/r4/optimization/finalize_d12.py 108=9,10,11
F/r4/optimization/patch_d11.py 108=5,25
F/r4/optimization/patch_d12.py 108=5,26
F/r4/optimization/patch_d4.py 108=6,26
F/r4/optimization/patch_d5.py 108=6,26
F/r4/optimization/patch_d6.py 108=6,7,27
F/r4/optimization/patch_restricted_fill.py 108=6,7,27
F/r4/optimization/prepare_d10.py 108=6,7,185
F/r4/optimization/prepare_d11.py 108=8,9
F/r4/optimization/prepare_d12.py 108=6,7
F/r4/optimization/prepare_d4.py 108=11,12,39
F/r4/optimization/prepare_d7.py 108=6,7
F/r4/optimization/prepare_d8.py 108=6,7,165
F/r4/optimization/run_d10.py 404=6; 108=12,15; 603=42
F/r4/optimization/run_d11.py 404=6; 108=12,15; 603=42
F/r4/optimization/run_d12.py 404=6; 108=12,15; 603=42
F/r4/optimization/run_d3.py 404=6; 108=12,15; 603=42
F/r4/optimization/run_d4.py 404=6; 108=12,15; 603=42
F/r4/optimization/run_d5.py 404=6; 108=12,15; 603=42
F/r4/optimization/run_d6.py 404=6; 108=12,15; 603=42
F/r4/optimization/run_d7.py 404=6; 108=12,15; 603=42
F/r4/optimization/run_d8.py 404=6; 108=12,15; 603=42
F/r4/optimization/run_d9.py 404=6; 108=12,15; 603=42
F/r4/verification/d11_source.py 108=11,34,81
F/r4/verification/d12_source.py 108=11,34,83
F/r4/verification/d2.py 108=69
F/r4/verification/d5_source.py 108=11,34,81
F/r4/verification/d_gui.py 108=11
F/r4/verification/final_bindings.py 108=12,48,69,77,90
F/r4/verification/matrix.py 108=11
F/r4/verification/metadata_d10.py 404=5; 108=12,44,71; 603=49
F/r4/verification/metadata_d11.py 404=5; 108=12,44,65,71; 603=49
F/r4/verification/metadata_d12.py 404=5; 108=12,44,65,71; 603=49
F/r4/verification/metadata_d5.py 404=5; 108=12,44,65,71; 603=49
F/r4/verification/metadata_d6.py 404=5; 108=12,44,71; 603=49
F/r4/verification/metadata_d8.py 404=5; 108=12,44,71; 603=49
F/r4/verification/origin.py 108=11
F/r4/verification/patches.py 108=11,84
F/r4/verification/prepare_renderer.py 108=9
F/r4/verification/replay_d10.py 404=7; 108=13,27; 603=42
F/r4/verification/replay_d11.py 404=7; 108=13,27; 603=42
F/r4/verification/replay_d12.py 404=7; 108=13,27; 603=42
F/r4/verification/replay_d5.py 404=7; 108=13,27; 603=42
F/r4/verification/replay_d6.py 404=7; 108=13,27; 603=42
F/r4/verification/replay_d8.py 404=7; 108=13,27; 603=42
F/r4/verification/x11_metrics.py 108=9
F/r5/implementation/finalize.py 108=10,11
F/r5/implementation/finalize_d13.py 108=9,10,186
F/r5/implementation/finalize_d14.py 108=10,11,12,13
F/r5/implementation/prepare.py 108=10,11
F/r5/implementation/prepare_d13.py 108=9,10
F/r5/implementation/prepare_d14.py 108=9,10
F/r5/implementation/prepare_diagnostic.py 108=9,10
F/r5/implementation/rebuild_d14.py 108=9,10,12
F/r5/implementation/replay.py 404=8; 108=14,30; 603=43
F/r5/implementation/replay_d13.py 404=8; 108=14,30; 603=43
F/r5/implementation/replay_d14.py 404=8; 108=14,30; 603=43
F/r5/implementation/replay_diagnostic.py 404=8; 108=14,30; 603=43
F/r5/implementation/run.py 404=7; 108=13; 603=49
F/r5/implementation/run_d13.py 404=7; 108=13,16; 603=49
F/r5/implementation/run_d14.py 404=7; 108=13,16,289; 603=49
F/r5/implementation/run_diagnostic.py 404=7; 108=13,16; 603=49
F/r5/verification/bindings.py 108=12,13
F/r5/verification/candidate_sources.py 108=24,25
F/r5/verification/cargo_review.py 108=30,91,99
F/r5/verification/impact.py 108=9,10,11
F/r5/verification/journeys.py 108=10
F/r5/verification/patch_replay.py 108=10,11
F/r5/verification/replay_renderer.py 404=8; 108=33,44; 603=60
F/runner_backend.py 404=11; 603=204,208,366,482; 108=539
F/runner_client.py 404=10; 603=221,712,889,1407
F/runner_x11.py 404=13; 603=368,569,750,1002
F/verification/recompose-r3.py 108=23,51,61,77,80,101,105,109,113,117
D/gui/matrix-runner.py 404=7; 603=204; 108=207,266,267
D/gui/native-round.py 404=8; 603=228; 108=231,289,290,295,318,319
D/implementation/native-cancel-oxd14-native-cancel-build.py 404=7; 108=25,26,28,36,91,94,182,188,196; 603=109
D/implementation/native-cancel-oxd14-native-cancel-resume.py 404=6; 108=24,25,28,38,56,117,123,131; 603=88
D/implementation/oxd14-backend.py 108=15,16
D/implementation/oxd14-build.py 404=7; 108=28,31,36; 603=69
D/implementation/oxd14-cache.py 108=9
D/implementation/oxd14-check-freeze.py 108=18
D/implementation/oxd14-coverage-analyze.py 108=15
D/implementation/oxd14-dependencies.py 108=92
D/implementation/oxd14-impact.py 108=19
D/implementation/oxd14-instrument.py 603=92,152; 108=109,135
D/implementation/source-integrate.py 404=5; 108=31; 603=57,87
D/preflight/recover-renderer.py 404=4; 603=73; 108=162
D/verification/backend_replay.py 404=9; 108=16,17; 603=50
D/verification/bridge_replay.py 108=15,16,155
D/verification/controls_replay.py 404=7; 108=13,14; 603=83
D/verification/coverage_replay.py 108=134,232
D/verification/final_gates_replay.py 404=7; 603=106
D/verification/journeys_replay.py 108=113,116
D/verification/matrix_replay.py 108=30,71
D/verification/native_rebound_replay.py 108=84,88,92,102,104,108,121,124
D/verification/notices_replay.py 108=11
D/verification/origin_replay.py 108=10
D/verification/patches_replay.py 108=108
D/verification/renderer_replay.py 404=7; 108=15,27; 603=46
D/verification/zune_replay.py 108=32
P/dependencies.py 404=13; 603=32
P/neutral/execute.py 404=11; 603=145
P/neutral/supervisor.py 404=14; 603=105
P/prepare.py 404=12; 603=84
V/r10/init-propagation/run_checks.py 404=8; 603=28
V/r10/init-propagation/test_init.py 404=13
V/r10/r4-freeze-preservation/test_preservation.py 404=12
V/r10/r5-preservation/prepare_readonly.py 108=236
V/r10/r5-preservation/test_preservation.py 404=12; 108=39
V/r11/coverage-contract/checks.py 404=8; 603=30
V/r11/coverage-contract/test_contract.py 404=8
V/r4/candidate-paths/test_candidate_paths.py 404=11; 603=293; 108=308,312
V/r4/f0-paths/test_paths.py 108=302
V/r5/artifact-boundary/test_artifact_boundary.py 108=105,107,149
V/r5/preservation/d14/test_main_preservation.py 404=10; 108=44,45,46
V/r5/preservation/extended/test_backend_preservation.py 404=10; 603=37
V/r5/preservation/extended/test_renderer_preservation.py 404=9; 108=44,161
V/r6/gitleaks/prepare_readonly_corpus.py 108=21
V/r6/gitleaks/test_receipt_exceptions.py 404=7; 603=91
V/r6/metadata-preservation/test_metadata_preservation.py 404=10; 108=45,65,66,137
V/r6/producers-preservation/test_preservation.py 404=15; 108=29,121,198,200
V/r6/snapshot/test_legacy_regressions.py 108=29
V/r6/snapshot/test_snapshot.py 108=76,77,78
V/r6/test-loader/check_loader_scanners.py 404=6; 603=22; 108=43
V/r6/wayland-helpers/prepare_readonly_helpers.py 108=21
V/r7/desktop-commands/prepare_readonly_oracle.py 108=122
V/r7/desktop-commands/test_desktop_commands.py 404=12; 108=124,168
V/r7/runner-preservation/test_preservation.py 404=11
V/r7/toolchain-commands/test_toolchain.py 404=13
V/r8/run-preservation/test_runs.py 404=10; 108=26
V/r8/runner-final-outputs/test_final_outputs.py 404=11
V/r8/rustfmt/prepare_readonly.py 108=248
V/r8/rustfmt/test_rustfmt.py 404=12; 108=35
V/r8/source-boundaries/readonly_oracle.py 404=10
V/r8/source-boundaries/test_sources.py 404=13
V/r9/runtime-comparison/prepare_readonly.py 108=123
V/r9/runtime-comparison/test_comparison.py 108=35
```