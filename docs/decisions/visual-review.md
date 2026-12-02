# ADR — Revisão visual independente — 2026-11-26

Estado adotado pelo pedido do mantenedor na task
[REVISAO-VISUAL-20261126](../../sdd/tasks/REVISAO-VISUAL-20261126.md).

## Motivo

O mantenedor exige que toda criação ou alteração de layout receba parecer de um subagente
que observe a interface sem acesso ao código e devolva falhas médias ou críticas e não
conformidades ao implementador para refatoração. RQ-01 define as referências visuais,
POL-06 exige evidência atual e POL-10 exige mecanismos reais para restringir o acesso.

## Decisão

O contrato de acionamento, isolamento, parecer e retorno para correção vive no
[workflow](../../sdd/workflow.md#papel-revisor-visual), com vínculo à triagem e ao aceite.
A decisão abrange a rota Local e mantém a restrição efetiva ao material visual e aos
critérios autorizados. O limiar médio inclui os graus superiores da escala adotada.

## Alternativas consideradas

- Revisão opcional conforme a rota permite que alterações locais de layout cheguem ao
  aceite sem o parecer pedido pelo mantenedor.
- Instrução para ignorar fontes, contexto novo ou checkout somente leitura conservam
  meios de acesso ao código e exigem um mecanismo adicional de restrição.
- Aceite baseado em declaração de correção conserva uma observação do resultado anterior
  e exige nova evidência renderizada para sustentar o parecer atual.

## Consequências

A coordenação precisa disponibilizar evidência nativa e ambiente com acesso restrito antes
da revisão visual. A indisponibilidade desse ambiente bloqueia a revisão dependente.
A refatoração gera evidência nova e retorna ao revisor antes do fechamento.
A implementação de um mecanismo de isolamento tem escopo próprio. Esta alteração documental
estabelece o contrato e sua verificação documental, com execução do isolamento ainda pendente.

## Gatilho de revisão

Reabrir quando um mecanismo de isolamento for disponibilizado ou alterado, quando fontes
ficarem expostas por ferramentas ou canais, ou quando a cobertura do parecer divergir das
superfícies alteradas.
