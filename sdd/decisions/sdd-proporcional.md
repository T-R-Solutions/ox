# SDD proporcional ao risco

- Data: 2026-12-10
- Estado: implementada na task; ativação condicionada ao aceite e à auditoria externa
- Task: [SDD-PROPORCIONAL-20261210](../tasks/SDD-PROPORCIONAL-20261210.md)

## Motivo

O custo do processo deixou de ser proporcional ao risco: workflow de 569 linhas, cerca de
13 de 23 registros dedicados ao próprio processo, uma correção (VARREDURA-20261204) na
revisão r24 sem convergir e cerca de 508 MB de evidência em `sdd/tasks`. Esses números
indicam desproporção, mas não medem tokens nem tempo; o ganho será medido, não presumido.

## Decisão e autoridade

1. Rotas por risco, impacto, reversibilidade e força do oráculo. Local sem registro
   obrigatório; Completa com registro em cinco seções, matriz gerada, verificador em
   contexto novo e auditoria por gatilho ([rotas](../workflow.md#rotas)).
2. Fluxo de cinco fases e limites de convergência por rota; esgotamento interrompe e
   devolve a decisão, nunca aprova ([convergência](../workflow.md#convergência)).
3. Identidade de inputs materiais, reuso por impacto, retenção em `.local/evidence/<ID>/`
   e orçamento de evidência versionada por task
   ([evidência e retomada](../workflow.md#evidência-e-retomada)).
4. Perfis Rápido, Padrão e Completo no runner existente
   ([verificação](../workflow.md#verificação)).
5. Antes de commits, o padrão é não executar a automação e não perguntar; a receita
   integral só roda quando o pedido de commit a solicita
   ([Git](../workflow.md#automação-antes-do-commit)). Nenhuma autorização é ampliada.
6. GOV-03, GOV-04, GOV-05, GOV-09 e GOV-10 ajustados e GOV-11 acrescentado na
   [constituição](../constitution.md#governança-do-processo). POL-01–11 e RQ-01–03 inalterados.
7. Moratória de melhorias do processo a partir do aceite deste pacote, com revisão inicial
   em 2027-01-31 (nova data pelo mantenedor se o aceite ocorrer depois). Ficam suspensas
   mudanças normativas, de catálogo, agentes, runner e infraestrutura de governança.
   Specs, ADRs de produto, tasks, evidências e estado do projeto seguem normalmente.
   Exceções: falha de segurança, dados, integridade, autorização ou bloqueio material do
   produto. Atritos vão para a lista única em [project.md](../project.md#atritos-do-processo).
   Ao final, comparar tokens e contexto por tarefa aceita, tempo, intervenções, rodadas por
   rota, regressões ou falsos aceites e bytes de evidência versionada.
8. Transição: até a ativação registrada em `project.md`, vale o contrato anterior (GOV-11).

Os números de convergência e retenção são parâmetros iniciais, revisáveis com dados de uso.

## Alternativas consideradas

- Manter o fluxo de nove etapas para toda rota: preserva o custo que motivou a mudança.
- Quarta rota para correções triviais: multiplica a triagem sem ganho sobre uma Local sem registro.
- Novo runner ou CLI: duplica controles já testados em `scripts/`.
- Apagar bruto e reescrever histórico Git: perde observações e viola a preservação (POL-05, POL-08).
- Dividir o workflow em anexos: aumenta a navegação sem medição que a justifique.

## Consequências

Registros antigos (formato 1, nove seções) continuam válidos e não são reinterpretados.
Novos registros usam o formato 2. A Local de baixo risco pode concluir com oráculo
determinístico sem segundo agente. Reuso de resultado depende de identidade de inputs, não
de commit. Bruto removido da árvore permanece recuperável pelo histórico Git e é listado
no manifesto da task. A redução de custo só será afirmada após medição na moratória.

## Gatilho de revisão

Fim da moratória; falso aceite observado; limite de convergência que interrompa trabalho
reparável com frequência; perda de evidência necessária; ou medição que não mostre
redução de custo com qualidade mantida.
