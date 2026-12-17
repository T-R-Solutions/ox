# Parecer do verificador — rodada 5 (após a rodada corretiva excepcional)

Mecanismo vigente (`codex exec`) indisponível: [stderr](codex-r5-stderr.log), exit 1, limite de
uso até 2026-12-16. Parecer de subagente em contexto novo, alternativa autorizada só para este
pacote e **não equivalente** ao mecanismo vigente; sem sandbox (POL-10). Cópia condensada; estados
e achados sem alteração.

Resultado: aceite impedido. AC-09, AC-15 e AC-19 REJECTED; AC-10 INCONCLUSIVE; demais APPROVED.
Nova governança não ativada; MIGRACAO-AUDITOR com as mesmas 4 falhas antes e depois.

| # | Sev. | Achado |
|---|---|---|
| A1 | alta | `sdd/tools/sddtask.py:831-833` `except ValueError: continue` em `references()`; `bandit.yaml` com `try_except_continue.check_typed_exception: true` → B112 previsto, sem baseline para o arquivo; a varredura estática do executor não cobria B110/B112 |
| A2 | alta | `sdd/tools/tests/test_format2.py:17-22` imports com `# noqa: E402` após atribuições; gate Ruff usa `--ignore-noqa` e seleciona E4 → E402 previsto |
| A3 | alta | Registro com 31 observações APPROVED sobre inputs stale (AC-09 e AC-19 REJECTED por isso) |
| M1 | média | Regra de conclusão só reconhece intervalos; lista, "todos os ACs" e `..` não são conferidos; linha posterior mascara omissão |
| M2 | média | Selo é recomputável a partir do registro; gravado à mão sem `--close` é aceito — garantia procedimental, limite a declarar |
| M3 | média | Pacote trouxe `resultados/` e `notas.txt` com expectativa do executor (contrato vigente exclui resultados prévios) |
| M4 | média | `.py` em `sdd/` e `tools/governance` cai na superfície docs; quick/standard não selecionam Ruff para eles |
| B1–B4 | baixa | `metrics.json` defasado (workflow); autorreferência da GOV-11; frase ambígua sobre risco novo; "auditoria quando exigida" no commit |

| AC | Estado |
|---|---|
| AC-01–08, AC-11–14, AC-16–18 | APPROVED (AC-07 com limite; AC-16 com M2) |
| AC-09 | REJECTED (falha nova: registro desta task com 31 stale) |
| AC-10 | INCONCLUSIVE (links de alvos fora do pacote; `check-ox` não executado) |
| AC-15 | REJECTED (A1, A2; pins legítimos, guarda sem divergência) |
| AC-19 | REJECTED (validate da task exit 1 por A3; regra vigente cobre AC-01…AC-19) |

Requisitos sem critério e limites: ver relatório do verificador (skills §10 não verificáveis,
`/home/rodrigo` feito sem AC, Ruff por superfície, 5 MiB sem AC, VARREDURA e project sem método
próprio; Ruff/Bandit/ShellCheck nativos não executados).
