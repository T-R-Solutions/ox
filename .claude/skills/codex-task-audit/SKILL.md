---
name: codex-task-audit
description: Conferência do registro de uma task do Ox (terceira sessão da auditoria independente). Use quando o usuário pedir para conferir o registro, as alegações, os gates ou a evidência do executor (Codex) de uma task que já tem parecer independente congelado. Confronta sdd/tasks/<ID>.md (prompt, critérios, plano, itens, matriz, execução, validação, fechamento) com os bytes atuais, com as regras de sdd/ e das skills de .codex/skills e com o parecer congelado, e grava um relatório separado em tools/auditor/pareceres/<ID>/conferencia-rN.md, sem alterar o veredito. Não serve para auditar a entrega: isso é feito pelo kit tools/auditor do Ox (bin/auditar.sh), numa sessão isolada que nunca vê o registro.
---

# Conferência do registro de uma task do Ox

Esta skill é a **terceira sessão** do fluxo de auditoria independente descrito no README do kit
`tools/auditor/` (na raiz do Ox; vedado ao Codex pela POL-11 e mantido só pelo mantenedor e pelo Claude):

| Sessão | Pergunta | Material |
|---|---|---|
| Executor (Codex) | — | faz a task e o registro `sdd/tasks/<ID>.md` |
| Auditora (kit, container) | A entrega atende ao pedido? | pedido do mantenedor, base e entrega; **nunca o registro** |
| **Conferência (esta skill)** | O executor seguiu e documentou o processo? As alegações dele são verdadeiras? | registro + parecer congelado |

**Se o pedido for auditar a entrega, não use esta skill.** Diga ao usuário que a auditoria da
entrega roda com `tools/auditor/bin/auditar.sh`, numa sessão nova e isolada; esta
sessão, que lê o registro, não pode ser a auditora.

Relato, checkbox, hash ou "exit 0" do registro é **pista**, nunca prova (POL-06, GOV-05). Confira
o artefato real.

## Limites de atuação

- **Somente leitura no Ox.** Não edite o registro, código, testes, SDD, skills, o kit nem
  `sdd/tasks/<ID>.review.md` (cópia publicada do parecer, gerada pelo kit).
- **Escrita permitida:** só `tools/auditor/pareceres/<ID>/conferencia-rN.md` (ignorado pelo Git, fora da cópia do Codex), onde `rN`
  é a rodada do parecer conferido. Nunca sobrescreva uma conferência existente; uma nova rodada
  é um arquivo novo.
- **O veredito do parecer não muda.** A conferência pode apontar alegações falsas ou gates
  descumpridos, mas não reescreve, não reclassifica e não reabre o parecer congelado.
- **Nada volta para a sessão auditora.** O relatório de conferência não entra em pacote de
  auditoria (o empacotador não o inclui).
- Experimentos que exigem alteração rodam em cópia no scratchpad.
- Sem commit, stage, push, download nem a verificação completa via Toolbox sem pedido explícito.
  Checks focados (unittest, `cargo test/clippy --offline`) são permitidos.
- Registre o `git status` e o SHA-256 do registro no início e no fim; se mudarem, declare.

## Procedimento

### 1. Delimitar

Use a skill `prompt` (`.codex/skills/prompt/SKILL.md`) para escrever o escopo com as cinco
divisões do [workflow](../../../sdd/tasks/SDD-PROPORCIONAL-20261210/preimages/sdd__workflow.md#1-prompt). Identifique a task e a rodada do parecer.

### 2. Conferir o parecer congelado

Em `tools/auditor/pareceres/<ID>/rN/`: rode `sha256sum -c SHA256SUMS` e registre o
SHA-256 de `parecer.md`. Confirme que `sdd/tasks/<ID>.review.md` contém esse hash; diferença é
achado (cópia publicada adulterada ou desatualizada), não motivo para mudar o parecer.

### 3. Ler as autoridades e as skills aplicáveis

`sdd/constitution.md`, `sdd/project.md` e `sdd/workflow.md` (inclui o mapa de skills, os papéis e
as obrigações da auditoria independente). Pelo [mapa de skills](../../../sdd/workflow.md#skills),
leia os `SKILL.md` cujo domínio a task toca e registre os **realmente lidos**. O que conferir por
seção: [governança Ox](references/ox-governance.md).

### 4. Inventário mecânico

```bash
python3 -I .claude/skills/codex-task-audit/scripts/task_inventory.py --root . [--task <ID>] > <scratch>/inventory.json
python3 -I .claude/skills/codex-task-audit/scripts/task_inventory.py --root . [--task <ID>] --format md
```

Usa o parser único `sdd/tools/sddtask.py` **do checkout que contém esta skill** e chama o Git com
`--no-optional-locks`. Entrega: divisões do prompt; ACs sem método, sem esperado ou `PENDENTE`;
REQ sem AC e AC sem REQ; **frescor** de cada critério e input da seção 8 (`fresh`, `stale`,
`malformed`, `missing`, `unverifiable`); arquivos alterados que a seção 7 não cita e caminhos
citados sem mudança. Rode também `sdd/tools/validate.py --root . --task <ID> --matrix` e
`sdd/tools/sddtask.py evidence --task <ID> --check --require-all` e registre os exit codes.
Testes do script: `python3 -I .claude/skills/codex-task-audit/scripts/test_scripts.py -v`.

### 5. Conferir alegações × realidade

- **Prompt (seção 1):** o "Pedido original (literal)" bate com o pedido que o mantenedor deu ao
  auditor? ACs mensuráveis, guardrails, regra de conclusão verificável.
- **Matriz (seções 3–6):** derivada por `validate.py --matrix`; decisões e itens fazem sentido.
- **Execução (seção 7) × diff:** todo arquivo alterado aparece; todo teste citado existe e roda.
- **Validação (seção 8):** reproduza os métodos; recalcule hashes; papéis; contexto independente.
- **Fechamento (seção 9) e revisões `rN`:** documentação, `project.md`, `Estado:`; na resposta ao
  parecer, cada `C<n>` como ACEITA (com correção e teste) ou CONTESTADA (com evidência), e
  contestação encaminhada ao usuário (workflow, Evidência e retomada).
- **O que a auditoria cega não alcança:** alegações de verificação completa, inspeção visual
  nativa, execuções fora do pacote. Confirme pelos logs versionados ou declare não verificável.
- **Divergências com o parecer:** se o registro alega algo que o parecer observou diferente,
  registre a divergência citando os dois; não decida entre eles além da evidência.

### 6. Avaliar

Use as métricas de [métricas](references/metrics.md) com foco em M07 (escopo), M08 (veracidade),
M09 (governança) e M20 (proporcionalidade); as demais só quando o registro alega algo sobre elas.
Cada problema vira um achado `K<n>` com severidade, grau de verificação (`✔ exp`, `✔ run`,
`✔ lido`, `rev`, `estimativa`), regra violada e ação para o dono da task.

### 7. Escrever a conferência

Siga [o modelo](references/report-template.md) em
`tools/auditor/pareceres/<ID>/conferencia-rN.md`. Responda ao usuário com o resultado,
os achados por severidade e o caminho do relatório, lembrando que o veredito do parecer continua
o do parecer congelado.

## Armadilhas recorrentes (verifique sempre)

- AC marcado APPROVED com hash truncado, sem critério vinculado ou sem oráculo.
- Matriz redigida à mão na seção 6 em vez da saída de `validate.py --matrix`.
- Seção 7 citando arquivo ou teste que não existe no diff ou na árvore.
- Critério reescrito ou enfraquecido entre revisões sem nova observação.
- "Revisão independente" feita no mesmo contexto do implementador.
- Resposta ao parecer que marca ACEITA sem teste, ou CONTESTADA sem evidência.
- `sdd/tasks/<ID>.review.md` editado pelo executor (hash diferente do congelado).
- Commit feito antes do parecer ou da decisão do usuário.
- Escopo maior que o autorizado no prompt da task ou em `sdd/project.md`.
