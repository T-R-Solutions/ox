# Aplicação independente de cenários — AC-01

Observação de 2026-11-30. Material: `sdd/workflow.md`, seções Entrada e leitura comum,
Triagem, Rotas e Papel orquestrador. Oráculo: AC-01/REQ-01 e a exigência de risco novo
do pedido, aplicados aos fatos abaixo pelo verificador, sem usar a implementação
do teste para escolher o resultado esperado.

| Caso concreto e fatos relevantes | Esperado pelo requisito | Regra observada e decisão |
|---|---|---|
| Perguntar qual é o comando documentado de teste, sem alterar arquivo | Consulta, raiz | Rotas define pergunta sem alterar arquivos; Triagem atribui Consulta à raiz |
| Corrigir um link em um único documento, com destino conhecido, mudança reversível, sem layout, autorização, evidência ou coordenação | Local, raiz | Todos os predicados de Local são satisfeitos; Triagem mantém execução direta com verificação focada |
| Implementar um ajuste que exige mudanças coordenadas em dois componentes consumidores, cujos contratos já foram definidos, sem mudar compatibilidade, autorização, persistência ou evidência; dependências de execução e teste conjunto conhecidos | Completa normal | Coordenação entre componentes com contratos conhecidos, dependências e verificação conjunta é caso expresso de Completa sem risco material; Triagem seleciona ec_orquestrador_normal |
| Alterar a autorização para execução de comandos de um agente, mesmo em diff pequeno | Completa alta | Autorização é risco material expresso; Triagem seleciona ec_orquestrador_alta; tamanho do diff não classifica |
| Uma correção inicialmente Local revela que precisa mudar o mecanismo de conferência de evidência | Reclassificar Completa alta | Evidência/gates é risco material e a regra de risco novo exige Completa com perfil alto, mesmo quando começou como Local |
| Um trabalho Completa normal descobre risco de recuperação antes desconhecido | Completa alta, continuidade devolvida à raiz | Recuperação incerta é material; risco novo exige alta; Papel orquestrador exige devolver resumo à raiz para trocar o perfil |

Todos os seis casos têm rota, responsável e transição determináveis. Não há
experimento de produtividade, benchmark de tokens nem prova de seleção automática
de perfil por runtime: a seleção aqui é aplicação humana do contrato normativo.
Não há layout criado ou alterado nessa task.
