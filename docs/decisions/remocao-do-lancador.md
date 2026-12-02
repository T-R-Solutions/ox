# Remover o lançador isolado do Codex

> Atualização normativa em 2026-12-01: mecanismo vigente e cláusulas substituídas no
> [ADR do SDD](../../sdd/decisions/coesao-governanca-separacao-instrucoes.md).
> O texto abaixo é histórico e permanece preservado; não autoriza acesso ao kit.

**Estado** · Aceito em 2026-11-30 pelo mantenedor. Substitui a parte **Lançador isolado** e a
**Qualificação** do lançador do [ADR de isolamento do auditor](isolamento-do-auditor.md). O
restante daquele ADR (Git único, auditoria do Claude) continua valendo.

## Motivo

O lançador `tools/auditor/lancador/codex_isolado.py` instalava um wrapper global `codex`
(`~/.local/share/ox-guarda/bin/codex`, no PATH e no alias do `~/.bashrc`). Todo Codex passava por
ele, e na prática o Codex deixou de funcionar no Ox: o wrapper recusava o checkout canônico e
recusava o lançamento sempre que um binário mudava em relação à qualificação, o que bloqueava a
atualização do Codex. O mantenedor pediu a remoção de toda configuração do Codex em
`tools/auditor`, mantendo só a configuração da auditoria feita por outra IA.

## Decisão

- Removidos de `tools/auditor`: `lancador/` (lançador, política e estado da qualificação) e
  `tests/test_lancador.py`. O wrapper global foi desinstalado e o alias original do `~/.bashrc`
  restaurado (backup em `~/.bashrc.antes-remocao-lancador-20261130`).
- O kit fica só com a auditoria do Claude: salas, broker, empacotador, qualificação
  (`bin/isolamento.sh`) e congelamento. As verificações de que o auditor não enxerga `~/.codex`
  continuam.
- O Codex volta a rodar no checkout canônico, sem sandbox imposto pelo kit. A vedação a
  `tools/auditor` fica nas instruções do executor (`AGENTS.md`) e no empacotador, que continua
  excluindo `tools/auditor/**` do pacote do auditor.

## Consequências

- **Conflito com a POL-11.** A [POL-11](../../sdd/constitution.md#integridade-evidência-e-autorização)
  exige que o ambiente imponha a vedação, que o Codex não trabalhe no checkout canônico e que perfil
  sem isolamento qualificado não seja lançado. Sem o lançador, essas três cláusulas não são
  impostas: o Codex roda como o mesmo usuário e consegue ler o kit, o `.env`, os pareceres e o
  pacote em preparação. A POL-11 é imutável e não foi alterada; até o mantenedor decidir um novo
  mecanismo ou rever a regra, a independência da auditoria depende de o executor obedecer às
  instruções.
- O Codex da IDE, que já escapava do wrapper, deixa de ser um caso especial.
- Os registros da task [MIGRACAO-AUDITOR-20260822](../../sdd/tasks/MIGRACAO-AUDITOR-20260822.md)
  descrevem o lançador como estava em 2026-11-29 e ficam como histórico.

## Gatilho de revisão

Revisar quando o mantenedor escolher outro mecanismo de imposição (por exemplo, outro usuário do
sistema para o checkout canônico) ou alterar a POL-11.
