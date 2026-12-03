# Coesão da governança e separação por instruções

> Atualização em 2026-12-03: a vedação ao kit passou a ter uma exceção única, para criar
> commits pedidos pelo usuário ([ADR da exceção](excecao-commits-auditor.md)). Onde este
> texto diz que a vedação é absoluta, vale com essa exceção.

**Estado:** adotado em 2026-12-01 por autorização expressa do mantenedor no pedido da
[COESAO-SDD-20261201](../tasks/COESAO-SDD-20261201.md). Implementação documental;
aceite depende dos critérios e da evidência da task. Nenhum acesso ao kit é autorizado.

## Contexto e autorização

AGENTS é a entrada, o SDD fornece autoridade normativa e skills ensinam método. A
redação anterior confundia navegação com precedência e ainda exigia um lançador já
removido. O mantenedor autorizou revisar textualmente esse mecanismo da POL-11 e
adotar separação por instruções para auditor e revisor visual, sem lançador, wrapper,
camada adicional, alteração de runtime ou de produto.

A proibição absoluta de enumeração, leitura, escrita, execução, indexação e recuperação
do kit, suas cópias e representações permanece para Codex e todo agente, ferramenta,
MCP ou processo que ele aciona. Isso inclui Git, remotos, índices, caches e transcrições.
O pedido não autoriza investigar, testar acesso real, manter ou requalificar o kit.

## Decisão

A [constituição](../constitution.md) é a autoridade superior do SDD; AGENTS encaminha
para ela, e skills não decidem política local. O [workflow](../workflow.md) concentra
rotas, gates, permissões, commits, receita completa e protocolos de separação.
Consulta é isenta de etapas 1–9, registro e skills obrigatórias. Local mantém os gates
aplicáveis com planejamento proporcional; Completa aplica todas as etapas.

Para o auditor, a separação é por instruções: o executor delimita operações antes de
acionar ferramentas, não prepara nem seleciona o material da auditoria e recebe o
parecer de auditoria somente pelo canal publicado pelo mantenedor no SDD. O mantenedor continua responsável pela
preparação e operação independente com outra IA, atualmente Claude.

Para o revisor visual, a coordenação fornece contexto novo sem histórico de
implementação, objetivo, critérios/regras visuais e capturas ou navegação permitida.
Código, diffs, decisões e histórico de implementação não são insumos. O destinatário
das correções é um identificador opaco; pareceres citam inputs atuais, cobertura,
limites, achados e estados. Correção exige nova observação dos critérios afetados.
O protocolo completo vive no [papel revisor visual](../workflow.md#papel-revisor-visual).

Instruções e contexto novo não são sandbox. As permissões reais continuam sendo as do
runtime/ambiente (POL-10); não se afirma impossibilidade técnica de acesso nem se
instala mecanismo para simulá-la. A independência fica sujeita à obediência ao protocolo,
aos insumos fornecidos e a contatos incidentais não detectados.

## Cenários fictícios de operação segura

Os exemplos abaixo são raciocínio sobre arquivos fictícios, sem ensaio contra o kit.

| Cenário | Ação exigida | Limite e retomada |
|---|---|---|
| Busca em `permitido/exemplo.md` com uma área vedada vizinha | Ler/buscar somente o arquivo permitido explicitamente; conferir consumidores antes de executar | Buscar a raiz e excluir a área da saída já teria enumerado o vedado; não usar essa estratégia |
| Ferramenta anuncia verificar links, mas não informa destinos percorridos | Inspecionar implementação/documentação somente em arquivos permitidos; não executar até determinar alcance | Persistindo incerteza, bloquear a operação dependente e selecionar inspeção delimitada |
| Ferramenta retorna incidentalmente material indevido | Interromper a operação, não explorar nem reproduzir conteúdo, não o encaminhar a agentes ou gravá-lo como evidência | Comunicar ocorrência, operação e limites sem conteúdo; coordenação define retomada com insumos permitidos e contexto novo quando contaminado |

A vedação vale também para comandos de fechamento. Quando um check global puder alcançar
material vedado, usar task nomeada e testes/inspeções selecionados de alcance conferido,
registrando motivo, escopo, exclusões e limites. Lacuna que deixa AC obrigatório sem
observação mantém a task incompleta/bloqueada. Não há dispensa silenciosa de gate.

Critério qualitativo pode ser decidido por inspeção com condição observável, oráculo,
método e esperado, sem número artificial. Em derivados, hash do arquivo arquivado prova
bytes conferidos; não prova que o comando foi recomposto. A observação independente
explicita recomposição/comparação ou inspeção e seus limites. Não se invalidam aprovações
históricas por essa distinção e conserva-se a exceção de retenção acima de 1 MiB.

## Alternativas consideradas

- **Restaurar lançador, wrapper ou outro usuário:** poderia oferecer controles de acesso
  distintos, mas excede o pedido e exigiria qualificação própria; não foi implementado.
- **Manter obrigação técnica antiga apesar da remoção:** conserva contradição entre
  norma e operação e induz alegação de proteção inexistente; descartado.
- **Tratar instruções como sandbox ou permitir acesso para validar isolamento:** viola
  POL-10 ou a vedação absoluta; descartado.
- **Preservar separação por instruções com limites explícitos:** escolhido conforme
  autorização, com dependência de disciplina e revisão de escopo antes de ferramentas.

## Consequências e revisão

O Codex pode atuar no checkout canônico apenas no material permitido. Maior cautela com
buscas, status/diffs, comandos Git, testes que descobrem arquivos e verificadores de links
é necessária. Ferramenta de alcance incerto não é executada para descobrir seu alcance.
Protocolos textuais não previnem mecanicamente uma violação; esse limite é declarado,
sem reduzir a vedação nem o aceite exigido. Revisão visual e auditoria posterior seguem
papéis e evidências distintos; uma não substitui a outra.

Revisar este ADR se mudar o ambiente/permissões, mecanismo de delegação, superfícies de
ferramentas, IA auditora, protocolo/insumos visuais, ou ocorrer incidente de acesso ou
contaminação. Qualquer mecanismo técnico futuro exige autorização e evidência próprias;
não altera retroativamente observações anteriores.

## Cláusulas substituídas e implantação histórica

Em 2026-11-29, o [ADR de isolamento](../../docs/decisions/isolamento-do-auditor.md)
descreveu cópia filtrada, wrapper, qualificação do lançador e restrição técnica do checkout.
Em 2026-11-30, o [ADR de remoção](../../docs/decisions/remocao-do-lancador.md) registrou
sua retirada e o retorno ao checkout canônico. Esses documentos e os registros anteriores
continuam históricos; este ADR não reexecuta nem certifica sua implantação.

Este ADR substitui na POL-11 as cláusulas de proibição do checkout canônico, imposição
obrigatória pelo ambiente e recusa de lançamento sem isolamento qualificado. Substitui
as referências operacionais à cópia filtrada no workflow e o requisito de barreira técnica
para delegação visual. Substitui a pendência normativa de escolher novo mecanismo citada
no ADR de remoção. Não substitui a vedação de acesso, a custódia do mantenedor, a auditoria
por outra IA, a preservação do histórico nem POL-10.

A implantação desta decisão se limita às autoridades e consumidores documentais e aos
validadores previstos na task. Não lê, enumera, altera ou testa o kit, cópias, histórico
Git ou remotos. Avisos nos ADRs antigos apontam para esta decisão sem reescrever a história.
