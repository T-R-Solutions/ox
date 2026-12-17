# Governança: log sanitizado das 206 linhas de `ox` em `ox-run-45Xv7TUa` (S9)

Feito em 2026-12-15 só com dois materiais autorizados: a projeção estruturada `progress-governance.json`
da própria execução e a reprodução de `check-ox.py` em cópia isolada, montada por lista positiva de
caminhos, sem `tools/auditor` e sem `.claude/`. O log bruto de `ox` não foi aberto.

| Grupo | Linhas | Origem | Situação |
|---|---:|---|---|
| Links de pareceres para o pacote temporário removido | 160 | `sdd/tasks/`: 24 pareceres e `r4-solicitacao-ao-mantenedor.md` | Declarados indisponíveis, presos ao sha256 |
| Link para a proposta original | 1 | Registro desta task | Resolvido: cópia byte a byte na raiz |
| Inputs alterados ou ausentes | 28 | REDESIGN-DESKTOP-20261212 e MIGRACAO-AUDITOR-20260822 | Critérios reabertos como UNVERIFIED |
| REQ sem AC | 2 | `sdd/specs/ide-shell.md` (REQ-11, REQ-12) | Corrigido no leitor de `validate.py` |
| Membros não regulares do TAR selado | 5 | `VARREDURA-20261204/r17/validation/sealed-material.tar.gz` | Declarados por nome, presos ao sha256 |
| Links para etapas removidas de `sdd/workflow.md` | 10 | `.claude/skills/codex-task-audit`: 1 em `SKILL.md`, 9 em `references/ox-governance.md` | **Aberto**: a correção é na skill exclusiva do auditor |
| Total | 206 | | 196 resolvidas, 10 abertas |

## As 10 linhas antes sem explicação

T-02 desta refatoração tirou de `sdd/workflow.md` os títulos numerados das etapas. A skill do auditor
ainda aponta para as âncoras deles (`#1-prompt` duas vezes e `#2-…` a `#9-fechar` uma vez cada). É uma
regressão desta refatoração, não um defeito de `check-ox.py`, que também não percorre `tools/auditor`.

Sete linhas aparecem na projeção. As três com acento (etapas 3, 4 e 6) não estavam no formato que ela
reconhece: foram **inferidas** pela contagem e pela sequência das âncoras, não lidas. Uma fixture
sintética com esses dez destinos dá dez falhas, sete ASCII e três com acento, o mesmo padrão.

Correção proposta, ensaiada só na fixture (10 falhas antes, 0 depois): apontar as dez âncoras para
`sdd/tasks/SDD-PROPORCIONAL-20261210/preimages/sdd__workflow.md`, o workflow em vigor até a ativação.
Excluir a skill da checagem foi descartado, porque esconderia links realmente quebrados.
