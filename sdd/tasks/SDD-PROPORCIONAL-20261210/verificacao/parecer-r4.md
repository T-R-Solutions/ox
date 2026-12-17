# Parecer do verificador — rodada 4, final (subagente em contexto novo; desvio autorizado)

Cópia condensada do parecer devolvido pelo destino opaco; estados e achados sem alteração.

Resultado: AC-01 a AC-14 APPROVED pelos métodos declarados (AC-06 com ressalva F-1; AC-07 e
AC-10 limitados). Aceite impedido por F-2, requisito do pedido sem critério e não declarado.

| AC | Estado | Observação resumida |
|---|---|---|
| AC-01 | APPROVED | Local sem registro valida com 0 tasks; template Local sem hashes nem skills |
| AC-02 | APPROVED | Reclassificação antes do trabalho dependente; contadores não reiniciam |
| AC-03 | APPROVED | Matriz exit 0 e quebra sem elo; verificador obrigatório; auditoria por gatilho |
| AC-04 | APPROVED | Limites 2/3; continuação só estrutural, com teto e decisão |
| AC-05 | APPROVED | 14 POL/RQ idênticos; GOV-01/02/06/07 idênticos |
| AC-06 | APPROVED | Só o AC dependente reabre; `unavailable` bloqueia task aberta (ressalva F-1) |
| AC-07 | APPROVED | Inventário 9.259 arquivos, nada removido (Q-6/Q-7); 25/25 amostras; inventário defasado em 2 arquivos (baixa) |
| AC-08 | APPROVED | `test_profiles` 15/15; estados explícitos; `product_acceptance=false`; reuso com identidade igual |
| AC-09 | APPROVED | Só a falha preexistente de MIGRACAO antes e depois; scripts 159 → 176 OK |
| AC-10 | APPROVED | Anti-duplicação, rotas, catálogo e âncoras ok nos alvos presentes |
| AC-11 | APPROVED | Cenários de qualidade e de perfis; RQ-01 só textual (baixa) |
| AC-12 | APPROVED | Moratória datada; métricas estimadas rotuladas e coerentes com sha256 |
| AC-13 | APPROVED | Receita só por pedido, executada pelo mantenedor; não amplia autorização |
| AC-14 | APPROVED | AGENTS → workflow → GOV-11 → project; `new --template` gera formato 1; templates fora de `sdd/` recusados |

| # | Sev. | Achado |
|---|---|---|
| F-2 | alta | `scripts/config/automation.json:266,268,269` fixa sha de fontes revisadas (`scripts/tests/test_local_lifecycle.py`, `sdd/tools/validate.py`, `tools/governance/tests/test_instruction_routes.py`) que a task alterou; `backends.sh:75-84` falha Ruff e Bandit com `Reviewed static source changed`, quebrando Padrão e Completo; testes novos com `subprocess` também exigirão disposição Bandit |
| F-1 | média | Evidência podada entre a observação e o fechamento deixa de bloquear quando a task vira `concluída`; `.pin` só é exigido com auditoria pendente, não com retomada dependente |
| F-3 | média | Regra de conclusão do pedido cita AC-01…AC-13; AC-14 fica fora |
| F-4 | média | Completa sempre atribui orquestrador (`workflow.md:46-47,357`), contra "separar só quando compensar" (`:407-408`) e proposta §6 |
| F-5 | média | `profiles.sh:46-47` lista nomes de primeiro nível de `tools/` (inclui o nome do kit, sem ler conteúdo); decisão do mantenedor sobre o alcance |
| F-6 | baixa | Autorreferência na GOV-11; links de `project.md` e `.codex/config.toml` para seções ainda não vigentes; catálogo sem coluna "resultado" (§10); guia de replicação com "etapa 9"; `retain_evidence` aborta no meio do laço após podas; `.review.md` tratado como auditoria resolvida (suposição declarada) |

Requisitos sem critério: regressão de gates de scanner (F-2); encerramento da VARREDURA e
condensação de `project.md` (cumpridos); orçamento de 5 MiB e retenção (testados, sem AC
próprio); troca de `/home/rodrigo` (feita); conformidade literal do AGENTS com a minuta;
revisão das skills (Q-2); amostra comparativa (moratória).

Limites: sem registro, checkout, Git, `application/` nem ShellCheck/Ruff/Bandit; nenhum
contato com `tools/auditor`; separação por instruções (POL-10).
