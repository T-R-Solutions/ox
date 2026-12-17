# Solicitação ao mantenedor — r6, 2026-12-15

Duas decisões bloqueiam os gates da etapa 08. As demais (S1 a S9) foram executadas.

## S10 — Gitleaks: 18 achados anteriores a esta revisão

São 8 linhas distintas, todas no formato `caminho do arquivo: SHA-256`, em dois registros de 2026-12-07:
`VARREDURA-20261204/r24/process/ge-native-01/execution.json` (2 linhas, 6 achados) e
`.../required-package-qa-01/execution.json` (6 linhas, 12 achados). A regra `generic-api-key` dispara
porque o nome do arquivo contém `token`, `password` ou `key`. Nenhum é segredo. Os arquivos não foram
alterados aqui; S1 a S9 não autorizam mudar `gitleaks.toml`.

Pedido: autorizar 8 exceções no formato das 221 existentes, cada uma ligando uma linha exata a um arquivo
exato, sem excluir regra, caminho ou família de hash.
Ensaio em projeção temporária, com o scanner real: 18 achados antes, 0 com as 8 exceções, 9 depois de
trocar um dígito nos hashes de `token*`. Recomendação: autorizar.

## S11 — Dez links da skill do auditor

`.claude/skills/codex-task-audit` aponta para dez âncoras que T-02 desta task removeu de `sdd/workflow.md`
(ver [log sanitizado](governanca-sanitizado.md)). Enquanto isso, `check-ox.py` no checkout real e
`test_real_repository_passes` continuam falhando.

Pedido: o mantenedor, ou quem ele designar para a etapa 05, troca nos dois arquivos da skill o destino
`sdd/workflow.md#N-…` por `sdd/tasks/SDD-PROPORCIONAL-20261210/preimages/sdd__workflow.md#N-…`, ou
autoriza expressamente o executor a fazer só essa troca. Recomendação: autorizar. Ensaiado em fixture
sintética: 10 falhas antes, 0 depois.
