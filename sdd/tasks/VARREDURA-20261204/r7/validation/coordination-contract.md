### Coordenação da validação

A raiz ou o orquestrador é o controlador do fluxo e prepara cada rodada conforme o
[papel verificador](#papel-verificador), sem enviar o registro integral da task. Qualifica
o mecanismo real de contexto novo e a informação efetivamente recebida. Contexto herdado,
metadados de equipe, mensagens, configuração e instruções automáticas também podem revelar
a execução. `fork_turns="none"`, quando disponível, evita herança da conversa, mas pode
receber metadados. Declarar contexto novo não prova isolamento. Se o mecanismo não entregar
somente o pacote permitido, usar uma sessão Codex nova sem equipe ou histórico, com o perfil
de validação existente e o contrato deste workflow. Não criar wrapper, lançador nem sandbox.
Registrar mecanismo, insumos e limites reais como input de configuração da rodada. Qualquer
contato indevido interrompe a validação dependente até uma nova rodada qualificada.

Na CLI, iniciar `codex exec` em diretório de trabalho separado, fora do checkout, com uma
cópia somente dos arquivos autorizados. Ler modelo e esforço do perfil de validação e
fornecê-los à sessão. Usar sessão efêmera, sem retomada, sem configuração de usuário ou
de projeto, sem agentes, apps, plugins, hooks, memória ou busca web, e com o controle nativo
de ferramentas em somente leitura. Enviar pela entrada padrão o recorte do papel verificador,
pedido, critérios, escopo e destino opaco. Preservar requisitos gerenciados e regras de
execução aplicáveis. A [qualificação de referência](tasks/VALIDACAO-CODEX-20261203.md#8-validação)
registra a versão e as opções observadas. Requalificar se a versão ou o ambiente mudar.

O canal de retorno é opaco para o verificador e fornece somente um destino de entrega, sem
nomes, perfis, identidades ou autoria dos participantes. O controlador recebe o parecer e
encaminha toda pendência à raiz no papel de análise, preservando as observações anteriores.
Rejeição, requisito omitido, lacuna, conflito, ausência ou desatualização de evidência e falha
de contexto impedem fechamento. Não se resolvem apenas reenviando o mesmo resultado.

A análise confronta o achado com o pedido e esclarecimentos autorizados, atualiza requisitos
e critérios quando faltar cobertura e reavalia a rota. Seguem planejamento proporcional,
execução da correção, testes e nova validação em contexto novo. Na Local, preservar as
dispensas documentadas e revisar o plano proporcional antes da correção. Risco novo exige
retriagem. Mudança de critério não pode reduzir a exigência original para acomodar a entrega.
Repetir esse ciclo até cobertura integral com evidência atual. O limite de reauditorias
externas em [Evidência e retomada](#evidência-e-retomada) não limita este ciclo interno.
Um impedimento concreto de ambiente, acesso ou dependência interrompe somente o trabalho
dependente. Registrar estado incompleto ou bloqueado, motivo, ACs afetados e condição
verificável de retomada. Retomar pelo ponto necessário e obter nova validação antes de fechar.

