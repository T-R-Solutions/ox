# Instruções operacionais — Ox

A [constituição](sdd/constitution.md) prevalece. Leia as políticas aplicáveis
antes de agir. Specs definem requisitos; [project.md](sdd/project.md) delimita o
escopo vigente; skills fornecem método. Instruções de subdiretórios seguem o SDD.

## Entrada

Consulta: pergunta ou diagnóstico sem alteração. Local: alteração delimitada
de baixo risco. Completa: risco material ou coordenação complexa.
A classificação canônica, os gatilhos e os limites estão na
[triagem do workflow](sdd/workflow.md#entrada-e-leitura-comum).
Leia somente as seções pertinentes e reutilize contexto atual. Com ativação
pendente em project.md, siga a transição da GOV-11 antes de tudo.

## Permissões

Respeite POL-10 e [POL-11](sdd/constitution.md#integridade-evidência-e-autorização),
inclusive a vedação direta e indireta ao auditor, a exceção única de commits
explicitamente solicitados e a delimitação prévia do alcance de ferramentas.
A política Git está em [operações Git](sdd/workflow.md#operações-git-e-permissões);
para Git autorizado, consulte a skill
[commit-governance](.codex/skills/commit-governance/SKILL.md).

## Verificação

Perfis Rápido e Padrão conforme a [verificação do workflow](sdd/workflow.md#verificação),
com a CLI documentada em [scripts/README.md](scripts/README.md):

```bash
./scripts/automate.sh run --profile quick
./scripts/automate.sh run --profile standard
```

Não repita checks ainda válidos. A [verificação completa](sdd/workflow.md#verificação-completa)
segue receita e autorização próprias. Trabalho visual segue RQ-01, DESIGN.md e o
[papel revisor visual](sdd/workflow.md#papel-revisor-visual).
Concluir somente com critérios e gates aplicáveis satisfeitos.
