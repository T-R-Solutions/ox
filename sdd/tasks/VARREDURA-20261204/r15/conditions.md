# Condições de retomada da varredura

O fechamento permanece incompleto. O [parecer r14](../r14/validation/independent-verdict.md)
aprovou AC-08, AC-11 e AC-12 nos inputs examinados. AC-03 ficou REJECTED;
AC-02 e AC-09, UNVERIFIED; os demais critérios, INCONCLUSIVE. A execução da CLI
terminou com código 0, que não representa aprovação da entrega.

A análise não identificou requisito omitido nem novo defeito de implementação
reproduzível a partir do parecer. Nenhuma nova alteração de produto, regra ou
baseline foi atribuída. Isso não estabelece inocuidade dos alertas nem esgota
possíveis defeitos que novos insumos permitidos venham a demonstrar.

| Critério e dependência | Material ou recurso mínimo | Condição verificável de retomada |
|---|---|---|
| AC-01, AC-04 e AC-05: integridade e efeitos históricos incompletos | Entrega positivamente qualificada pelo canal permitido, com origem, coordenadas, bytes ou recortes suficientes, vínculos de integridade e limites. Conteúdo protegido e history bruto continuam fora do alcance. | Qualificar os membros antes de acessá-los; demonstrar quais conclusões cada recorte permite. Se não preservar contexto suficiente para uma conclusão, mantê-la pendente. Não renovar hashes ou aceites antigos. |
| AC-03: 535 ocorrências Bandit | Coordenadas e fontes atuais, valores e consumidores pertinentes, premissas de instalação/ambiente e contraprovas específicas dos efeitos ainda inconclusivos. Para ensaios históricos, material ou ambiente nominal autorizado que permita observar essas premissas. | Identificar defeito causal ou revisão contextual sustentada por ocorrência/grupo homogêneo demonstrado. Planejar reparo quando comprovado, testar positivos/negativos e obter nova observação independente. Nenhuma mudança de política/baseline está autorizada por este registro. |
| AC-02: Clippy, Deny, OSV, Trivy e Grype atuais | Runtime e ferramentas por identidade, cache/bases offline válidos, políticas, grafo efetivo, conjunto de inputs e recursos exigidos pelo método. | Qualificar uma observação independente efetivamente viável e permitida, capturar códigos e diagnósticos nativos e conferir estabilidade. Descrição do método ou sucesso local anterior não satisfaz o gate. |
| AC-06: jornadas e budgets das 12 células | Binários e protocolo nominados, ambiente gráfico, saídas/amostras, janela de medição pertinente e limites vigentes. | Observar as 12 células e jornadas, invalidade das amostras, latência, frames, memória e demais limites; vincular a fonte e o ambiente. Buffers equivalentes e execução própria anterior preservam seu alcance limitado. |
| AC-07: integração física Cargo | Cópia autorizada, seleção e configurações nominais, espaço de saída permitido, execução com argv/cwd vinculados e controles de concorrência/finalização. | Observar a cadeia física de cópia, consumo, verificação final e publicação. Os modelos em memória e o trace seletivo não substituem os efeitos restantes. |
| AC-09: complete estabilizado | Recibo público atual do mantenedor para os 26 checks, códigos/estados e vínculos de integridade dos inputs, com extratos sanitizados permitidos para qualquer conclusão dependente. | Conferir exit 0, ausência de finding/falha/bloqueio e nenhuma alteração de input durante a coleta. Um arquivo existente ou um plano de execução não satisfaz esse requisito. |
| AC-10: contexto independente insuficientemente qualificado | Condição nova e verificável que permita a observação independente com somente o pacote permitido, configuração técnica necessária e controles canônicos preservados. | Qualificar o mecanismo e a informação efetivamente fornecida antes de nova rodada. Não explorar a categoria/fonte não informada na interrupção r14, nem repetir um contexto idêntico como prova de exclusividade. |

O [contrato de viabilidade](../r14/native-feasibility/native-feasibility.md)
documenta os efeitos que os métodos nativos exigem. O workflow mantém ferramentas
somente leitura e veda criar wrapper, lançador ou sandbox para resolver essa
limitação. Portanto, disponibilizar um cache ou diretório gravável, isoladamente,
não torna o método admissível. Enquanto não houver uma observação própria viável
sob os controles aplicáveis, a parte dependente permanece bloqueada. Este registro
não autoriza mudança desses controles nem nova execução de Cargo, Docker, GUI,
adapters ou complete.

No Bandit, a distribuição atual é 329 referências temporárias, 90 imports e
116 chamadas de subprocesso. As propriedades de 50 comparações lexicais,
14 alocadores e 29 guardas precedentes foram examinadas, mas não aprovam efeitos
posteriores ou ambientes históricos. A ausência antes observada de 53 raízes
temporárias também não dispõe individualmente dos 329 alertas temporários.
Criar diretórios substitutos ou trocar literais para silenciar regras não
reconstitui o ensaio. A baseline nativa agrupa ocorrências sem distinguir todas
as coordenadas: inserir uma ocorrência isolada pode esconder outras ainda não
julgadas e não é uma ação deste plano.

O [recorte público r3](../r3/retained-run.json) registra 26 checks e agregado 2:
11 passed, 2 failed, 1 findings, 11 error e 1 recorded. Dez entradas têm motivo
explícito de alteração de input/snapshot; history conserva somente o agregado.
A raiz comunicou constatação por metadados do path publicado de 4 de dezembro
como arquivo regular e ausência do path original de 3 de dezembro, sem abrir
nenhum dos brutos. A existência não comprova conteúdo, integridade ou sucesso
atual; a ausência não comprova remediação. A documentação consultada não forneceu
um novo recibo completo bem-sucedido e estável.

Não há nova rodada de scans ou pacote independente idêntico planejada. Quando
uma condição mudar, o fluxo retoma a análise do material pertinente, passa pelo
planejamento e matriz, executa apenas o trabalho autorizado, testa e obtém nova
validação qualificada. Os critérios aprovados conservam seus inputs observados;
alterações relevantes exigem revalidação, não renovação automática de aceite.
