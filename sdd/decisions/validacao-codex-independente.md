# Validação Codex independente

- Data: 2026-12-03
- Estado: adotada; qualificação prática registrada na task
- Task: [VALIDACAO-CODEX-20261203](../tasks/VALIDACAO-CODEX-20261203.md)

## Motivo

O pedido exige avaliar o atendimento integral sem conhecer a equipe responsável pela entrega.
A antiga exceção de validação pela raiz na rota Local e a opção de mesmo contexto no template
permitiam autoaceite. Critérios incompletos também podiam ocultar parte do pedido original.

## Decisão e autoridade

Adotar observação por Codex com contexto renovado e devolução das lacunas à análise. O contrato
único, incluindo pacote, limites, retorno e fechamento, permanece no
[workflow](../workflow.md#papel-verificador) e na
[coordenação da validação](../workflow.md#coordenação-da-validação). Este ADR registra o motivo da decisão.

## Alternativas consideradas

- Herdar a conversa ou reusar o contexto executor conserva conclusões e identidades que o
  pedido excluiu.
- Aceitar somente pelos ACs enumerados deixa requisito omitido sem observação.
- Criar um runtime ou sandbox próprio amplia o escopo sem demonstrar a separação pedida.
- Encerrar a tarefa na primeira rejeição deixa a correção e a nova observação sem continuidade.

## Consequências

Cada rodada tem custo de inicialização e precisa de material suficiente sem histórico da equipe.
Resultados documentais e regressões estáticas sustentam somente o contrato. A qualificação de
sessão e os cenários reais têm evidência própria na task. Contexto novo e ausência de herança
não demonstram impossibilidade técnica de acesso nem ausência de metadados. A auditoria externa
e seus limites continuam distintos da validação interna. Não há alteração de POL-11, das
permissões Git, da revisão visual ou dos cinco estados de aceite.

## Gatilho de revisão

Revisar se uma atualização do Codex alterar o contexto recebido, se houver contato indevido,
se o pacote mínimo impedir observação suficiente ou se casos reais revelarem falso aceite.
A revisão preserva evidência e critérios originais. Qualquer nova fronteira exige decisão própria.
