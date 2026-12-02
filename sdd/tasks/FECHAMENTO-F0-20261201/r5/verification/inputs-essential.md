# Inputs essenciais para o escritor — sem hashes

Prefixo dos caminhos abreviados abaixo:
`sdd/tasks/FECHAMENTO-F0-20261201/r5/`.
As autoridades já registradas podem reutilizar seus IDs. O registro da task não
é input. Listas/manifests identificam material; a observação própria explicita
quando recompôs o resultado ou apenas conferiu bytes.

| Camada | Material/configuração essencial | Oráculo/método próprio |
|---|---|---|
| Fonte e entrega | implementation/D14-report.md, D14-artifact.json, D14-pre-build-inputs.json, D14-final-bindings.json, D14-delivery.json, D14-rebuild.json, D14-source-deltas.json, três D14-consolidated-*.diff e dois D14-final-*.rs | verification/D14-bindings-independent.json + candidate_sources.py; D14-patches-independent.json + patch_replay.py; D14-delivery-independent.json + delivery.py |
| Grafo/perfil/impacto/notices | implementation/D14-metadata.log, D14-native-compile.log, D14-backend-impact.json; fontes/notices externos nominais nos 389 inputs | verification/D14-graph-profiles-independent.json + graph_profiles.py; D14-impact-independent.json + impact.py |
| Mecanismo | gui/profile-contrast/manifest.json, gui/stage-profile/manifest.json; implementation/diagnostic-plan.json e manifests/diffs diagnósticos; controles D12/D12P/D13 preservados | verification/profile-contrast-independent.json + contrast.py; diagnostic-stages-independent.json + diagnostic_reduce.py; diagnostic-source-independent.json; reduce_gui.py |
| Negativos e sonda final | gui/integer-rect-probe/manifest.json, gui/opaque-rect-probe/manifest.json; negativos D14 na delivery69 | verification/D13-critical-independent.json e D14-critical-independent.json + critical.py/reduce_gui.py; D14-inherited-proof-independent.json e D14-oracle-review.md |
| Raster e Cargo | implementation/D14-renderer-compile.log/artifact; log próprio e RGBA em verification/D14-rendered-home/rendered; comandos/logs Cargo D14 e sucessor D14-test-relocated-short-temp | verification/D14-renderer-independent.json + replay_renderer.py + D14-renderer-replay-home.log; D14-cargo-independent.json + cargo_review.py |
| Perda/recuperação de export | verification/D14-renderer-quota-failure.json, D14-renderer-replay.log e output parcial externo identificado | Mesmo replay_renderer.py e replay sucessor, com distinção explícita entre wrapper exit1, child exit indisponível e sucesso exit0 |
| Jornadas | gui/final-journeys/manifest.json, summary.json e os dois PPMs externos exatos citados no manifesto; registros nativos arquivados | verification/D14-journeys-independent.json + journeys.py |
| Matriz | gui/final-matrix/manifest.json, summary.json e quarenta arquivos nominais vinculados; gui/D14-matrix-report.md | verification/D14-matrix-independent.json + matrix_reduce.py/reduce_gui.py |
| Documental | clause-successor.md, sdd/specs/f0-gate.md, docs/decisions/open-questions.md, sdd/project.md finais; material r4 já registrado | verification/observations.md agora; review.md final após gates; GOV-05/workflow/ADR F0 e material r4 |
| Gates | Autoridades/template, sdd/tools/validate.py e sddtask.py; inputs vigentes após preflight | verification/gates_scope.py; gates independentes finais em JSON/logs separados, sem alterar review.md depois |

Os vinte RGBA próprios podem ser cobertos pelo resultado da comparação inteira
contra os controles já arquivados, com caminhos e retenção explícitos no manifest
do replay; não precisam de vinte novos IDs repetidos. As fontes/frozen externos
requerem nova conferência pelos scripts ao retomar; conferir somente o manifest
declarado não verifica sozinho os bytes externos nem recompõe o comando.
