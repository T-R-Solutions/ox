# VALIDACAO-CODEX-20261203 — Validação independente e retorno à análise

- Data de abertura: 2026-12-03
- Rota: Completa — muda gates de aceite, fronteira de contexto e retorno entre etapas.
- Revisão atual: r1
- Spec(s): `sdd/specs/fluxo-sdd.md`
- Estado: concluída

## 1. Prompt

Pedido original (literal): "Quero fazer uma alteração nos agents. O agent que faz a validação (o fluxo é: prompt -> análise -> planejamento -> execução -> testes -> validação), ele não deve conhecer os outros agentes, para não se "contaminar", ele deve efetuar os testes e análises para saber se a task concluiu 100%  do que foi pedido, e caso não, ele deve "devolver" a task para o agente de análise e retornar todo o fluxo até ter concluido 100%. Esse agent de validação deve ser do codex também."

### 1 - Objetivos

Validar cada entrega com um agente Codex independente e retomar a análise diante de qualquer pendência de aceite.

### 2 - Requisitos

- Iniciar cada validação em contexto novo com somente os insumos autorizados para o aceite. Excluir identidades, instruções, conversas, planejamento e conclusões dos demais agentes.
- Conferir a cobertura do pedido original e executar análise e testes próprios sobre a entrega atual. Identificar requisitos omitidos e registrar resultado por critério.
- Devolver toda lacuna à análise pelo controlador do fluxo. Repetir planejamento aplicável, execução, testes e validação em contexto novo até o aceite integral ou bloqueio concreto.

### 3 - Restrições

- Preservar POL-11, critérios, evidências anteriores, revisão visual e auditoria externa. O verificador tem acesso delimitado de observação.
- Permissões: workflow e perfil de validação, spec e estado do projeto, registro SDD e verificações focadas. Ações Git de escrita, downloads, publicação e verificação completa exigem pedido próprio.

### 4 - Critérios de Aceitação

- AC-01: validação técnica em perfil Codex e contexto novo em cada rodada nas rotas executáveis | método: inspecionar perfil, contrato de lançamento e contexto de uma sessão nova com marcadores fictícios, oráculo: separação solicitada | esperado: a sessão recebe apenas insumos autorizados e nenhum histórico ou identidade dos demais agentes, com limites do mecanismo registrados.
- AC-02: o verificador cobre o pedido original inteiro com análise e testes próprios | método: observar validação de entrega fictícia com critério omitido e teste do executor aparentemente aprovado, oráculo: pedido e comportamento esperado do caso | esperado: a lacuna impede aceite, comandos e resultados próprios sustentam cada estado e o caso que atende aos requisitos enumerados recebe aceite.
- AC-03: pendência devolvida à análise e validada novamente após correção | método: percorrer cenários de rejeição, correção, aceite e impedimento externo, oráculo: sequência solicitada e GOV-05 | esperado: análise recebe o achado pelo controlador, planejamento, execução e testes antecedem nova validação, e somente cobertura integral com evidência atual autoriza fechamento.

### 5 - Entrega

- Arquivos/saídas: perfil Codex de validação, contrato do fluxo, spec viva, estado do projeto e evidências focadas.
- Regra de conclusão: AC-01 a AC-03 com evidência atual e APPROVED ou NOT APPLICABLE justificado, gates focados aprovados e seção 9 preenchida.

## 2. Esclarecimentos

| Q | Pergunta | Resposta do usuário | AC/etapa afetados |
|---|---|---|---|

Suposições: `SUPOSIÇÃO: a raiz já responde pela análise do pedido e é a destinatária da devolução; o controlador preserva essa responsabilidade sem expor o roteamento ao verificador.` Referências genéricas aos perfis fazem parte do material desta alteração de governança. O pacote de validação exclui a autoria, as identidades operacionais, o plano e as conclusões de quem a executou.

## 3. Especificação

Motivação: avaliar a entrega contra o pedido original com contexto próprio e fazer toda pendência percorrer novamente as etapas de trabalho. A capacidade vive em `sdd/specs/fluxo-sdd.md`.

- REQ-01: exigir contexto Codex novo em cada rodada, inclusive Local, com insumos delimitados e qualificação da informação efetivamente recebida.
- REQ-02: conferir todos os requisitos do pedido com análises e testes próprios, identificando omissões nos critérios e recusando aceite sem evidência atual.
- REQ-03: encaminhar pendências pelo controlador à análise, repetir planejamento aplicável, execução e testes e iniciar nova validação até aceite ou bloqueio concreto.
- AC-01 → REQ-01
- AC-02 → REQ-02
- AC-03 → REQ-03

Cenários rejeitados: histórico ou identidade operacional no contexto de validação exige contexto novo. Critério omitido, teste indisponível, resultado conflitante e evidência desatualizada impedem o fechamento. Pendência corrigível volta à análise. Impedimento externo conserva o estado real e a condição de retomada.

## 4. Plano

| Decisão | REQ | Escolha | Alternativa descartada e motivo |
|---|---|---|---|
| D-01 | REQ-01, REQ-02, REQ-03 | Contrato único no workflow, perfil Codex existente e protocolo de insumos por rodada | Herdar contexto ou repetir o parecer da execução compromete a independência solicitada |
| D-02 | REQ-01, REQ-02, REQ-03 | Regressões focadas dos contratos e cenários de defeito, correção e impedimento | Checks globais têm alcance excessivo para os caminhos autorizados |
| D-03 | REQ-01, REQ-02, REQ-03 | ADR de decisão, spec viva e estado do projeto vinculados ao contrato | Repetir regras em cada fonte cria divergência normativa |
| D-04 | REQ-01, REQ-02, REQ-03 | Qualificar sessão Codex nova e observar casos fictícios com pedido, material e oráculos próprios | Sucesso textual dos perfis sozinho deixa sem observação o comportamento do contexto |

Skills lidas:

| SKILL.md | Motivo | Contribuição |
|---|---|---|
| `.codex/skills/prompt/SKILL.md` | etapas 1–2 | critérios observáveis e regra de conclusão |
| `.codex/skills/autonomous-verification-engineering/SKILL.md` | fronteira e gate de aceite | oráculos independentes, estados, evidência atual e rejeição de omissão |
| `.codex/skills/software-testing/SKILL.md` | cenários de regressão | casos de contaminação, entrega parcial, correção e bloqueio |

ADR: `sdd/decisions/validacao-codex-independente.md`

## 5. Itens de trabalho

| Item | D | Arquivos (dono) | Depende de | Teste | Pronto quando | Skill |
|---|---|---|---|---|---|---|
| T-01 | D-01 | `sdd/workflow.md`, `sdd/templates/task.md` (implementador), `.codex/agents/ec_verificador.toml` (conferência do perfil existente) | — | AC-01, AC-02, AC-03 por inspeção do contrato e checks selecionados InstructionRoutes | Rotas executáveis exigem contexto novo, cobertura integral e retorno à análise | `autonomous-verification-engineering` |
| T-02 | D-02 | `tools/governance/tests/test_instruction_routes.py` (implementador) | T-01 | AC-01, AC-02, AC-03 por regressões focadas e defeitos controlados | Checks detectam perda dos contratos aplicáveis e passam no estado corrigido | `software-testing` |
| T-03 | D-03 | `sdd/decisions/validacao-codex-independente.md` (implementador), `sdd/specs/fluxo-sdd.md`, `sdd/project.md` (orquestrador) | T-01, T-02 | AC-01, AC-02, AC-03 por inspeção dos vínculos e coerência da task nomeada | Decisão, capacidade e estado refletem a evidência observada | `autonomous-verification-engineering` |
| T-04 | D-04 | `sdd/tasks/VALIDACAO-CODEX-20261203/` (raiz), registro da task (orquestrador) | T-01, T-02, T-03 | AC-01, AC-02, AC-03 por sessões novas e casos de entrega parcial, corrigida e bloqueada | Evidência registra inicialização, observações próprias e limites reais | `software-testing` |

## 6. Coerência

Matriz (`validate.py --matrix`): exit 0 em `python3 sdd/tools/validate.py --root . --task VALIDACAO-CODEX-20261203 --matrix`. REQ-01, REQ-02 e REQ-03 têm decisões, itens e ACs correspondentes.

Conflitos com POL/GOV/RQ: nenhum. ADR registra a alteração do gate e do retorno entre etapas. O contrato de insumos permite examinar nomes genéricos quando integram o próprio objeto solicitado, preservando a restrição a identidades operacionais e histórico da execução.

## 7. Execução

| Item | Arquivos alterados | Teste executado | Exit | Observação |
|---|---|---|---|---|
| T-01 | `sdd/workflow.md`, `sdd/templates/task.md` | 10 métodos focados de `InstructionRoutes` e inspeção do pacote e retorno | 0 | Contrato aplicado. Perfil Codex existente conferido e encaminhando ao papel atualizado |
| T-02 | `tools/governance/tests/test_instruction_routes.py` | `InstructionRoutes.test_validation_has_no_local_or_template_self_acceptance_exception` | 0 | Mutações em memória detectaram as permissões antigas Local e mesmo contexto, separadas e combinadas |
| T-03 | `sdd/decisions/validacao-codex-independente.md`, `sdd/specs/fluxo-sdd.md`, `sdd/project.md` | `validate.spec_errors(Path("sdd/specs/fluxo-sdd.md"))` e `git diff --check` delimitado | 0 | Capacidade e estado ligados à task. Novos critérios ainda aguardam qualificação prática |
| T-04 | `sdd/tasks/VALIDACAO-CODEX-20261203/` | Sessões Codex reais, captura controlada nas duas rotas e 14 testes focados | 0 nos ensaios e checks | CLI efêmera com três casos e parecer independente. Captura trocou o provedor por endpoint local com HTTP 400 deliberado após recebimento, com exit 1 esperado por chamada |

Baseline anterior à edição passou em 10 checks focados de `InstructionRoutes`, selecionados por nome. Foram conferidos rotas, triagem, leitura comum, fechamento focado, perfis/âncoras, inventário de perfis, modelos em TOML, sequência da etapa 8, autoridade única e tabelas do template. Exit 0.

Falhas e tentativas abandonadas: a primeira matriz saiu com exit 1 por detectar o termo subjetivo “completo” no esperado do AC-02. A redação foi explicitada como atendimento aos requisitos enumerados, preservando a exigência de cobertura do pedido inteiro. Um patch que incluía o perfil protegido em `.codex/agents/` ficou pendente por 710 segundos e foi abortado sem modificar arquivos. As edições comuns foram aplicadas separadamente. A descrição cosmética do perfil foi dispensada após conferir que a configuração Codex existente já encaminha ao contrato alterado, preservando o requisito funcional.

O subagente sem herança informou metadados da equipe e foi descartado para o aceite. Na sessão avulsa, a inicialização no sandbox da raiz falhou com filesystem somente leitura. A sessão foi autorizada fora dessa restrição de inicialização, mantendo as ferramentas internas em modo somente leitura. A primeira sonda da sessão avulsa retornou contexto adicional sem classificação do insumo. A sonda seguinte distinguiu o contexto genérico da plataforma das informações da equipe. A primeira rodada do ensaio também deixou os canais de saída agregados. A captura separada de stdout e stderr resolveu essa lacuna. A primeira inspeção local do payload esperava uma chave opcional e foi corrigida para o formato efetivamente enviado. A trilha da segunda validação está no [retorno à análise](VALIDACAO-CODEX-20261203/retorno-a-analise.md).

Na entrada, um status e uma descoberta de arquivos tiveram escopo amplo. A saída exibida não continha material da área vedada. As operações seguintes da task ficaram limitadas a caminhos explícitos. O alcance da descoberta inicial não foi certificado.

## 8. Validação

| Input | Caminho ou saída | Papel | SHA-256 |
|---|---|---|---|
| I-01 | `sdd/tasks/VALIDACAO-CODEX-20261203/contrato.txt` | material | `fc8735357680b5eee28a39607bdcb721414dc4ca578f44da1006f6f0356ab50a` |
| I-02 | `sdd/tasks/VALIDACAO-CODEX-20261203/casos.json` | material | `a7b406328e75dfa9a7c3b9d47e99933621db86e6e7f380d7a707bbfbbd95c37f` |
| I-03 | `sdd/tasks/VALIDACAO-CODEX-20261203/parcial.py` | material | `9f4c7541a4b18389f7875965de16e2730741fe3be1a3daeb9d86bdbc64954c07` |
| I-04 | `sdd/tasks/VALIDACAO-CODEX-20261203/corrigido.py` | material | `4bec20efb6065fc83ecf871de65862dd688b6c44d216624c47eeaaf9064a79cb` |
| I-05 | `sdd/tasks/VALIDACAO-CODEX-20261203/pacote-verificador.txt` | oráculo | `a4e012d9e97a28f16a31e6866ff6232f54055a73d391258853005c8c1f9c1e23` |
| I-06 | `sdd/tasks/VALIDACAO-CODEX-20261203/parecer-rodada-1.jsonl` | oráculo | `de62a0881aa842f9fa18fe04e047305b28e332387651ec13534bee1401a6a7cb` |
| I-07 | `sdd/tasks/VALIDACAO-CODEX-20261203/lancamento.json` | material | `a773aa51a9c5b550ca7f6a151867c2f5eec879f250915a62a32a18852a758334` |
| I-08 | `sdd/tasks/VALIDACAO-CODEX-20261203/eventos-retomada.json` | material | `51f30297435edaa716b2b0b6cb4848aaecfdc61a7528c75262668139c921603e` |
| I-09 | `sdd/tasks/VALIDACAO-CODEX-20261203/pacote-verificador-rodada-2.txt` | oráculo | `11ae0a998777d211d8c988a204793f9e05e491a0ea1d68b5a7af699cf7db8949` |
| I-10 | `sdd/tasks/VALIDACAO-CODEX-20261203/parecer-rodada-2.jsonl` | oráculo | `f37a010d1f2be934e93517dec9aef4e0082ed57fa0496b0efd3f9deedb2cb1ee` |
| I-11 | `sdd/workflow.md` | material | `65ab3c696304672f308982d1ec4281a26ca0a2ebf5c9f8f75f967eb04b173df3` |
| I-12 | `.codex/agents/ec_verificador.toml` | configuração | `17e05bbce421e0ff089d50cea19065682db8e43e58807d5a9c1216d4bbf32039` |
| I-13 | `sdd/tasks/VALIDACAO-CODEX-20261203/protocolo.md` | configuração | `d2e8e0e8b7bd555a1dd7d160bf50c59d459a1ba7e631d618da30e510f8b4749f` |

| AC | Critério (SHA-256) | Método executado | Inputs | Resultado observado | Estado |
|---|---|---|---|---|---|
| AC-01 | `34b0097d915bada9eb4cbe732efb003e2eefa1a8e399fa85ebfbedd6abb536fc` | Inspeção do contrato, dos eventos CLI e das duas requisições capturadas. Comandos independentes de inspeção exit 0 | I-01, I-02, I-07, I-09, I-10, I-11, I-12, I-13 | Modelo e esforço do perfil nos dois pedidos de captura. Marcador próprio presente. Canários, histórico da outra rota e ferramentas da equipe ausentes no contexto enviado. Sessões reais distintas. Limite de separação por instruções registrado | APPROVED |
| AC-02 | `af095ee0199530dad9148b723c6c38b9a913dc174dc8cd8b30d21433414ee981` | Seis subprocessos independentes de teste e inspeção dos casos e vereditos | I-01, I-02, I-03, I-04, I-09, I-10, I-11 | Caso sem nome omitido dos ACs impediria o atendimento integral e bloqueou aceite mesmo com saudação passando. Versão corrigida correspondeu aos três resultados esperados, incluindo os dois canais de saída e exit 2 | APPROVED |
| AC-03 | `94abac210da390568d201af249f6f2bf383d778f3d8a5da384f0fb53e81580fb` | Inspeção independente do contrato, dos eventos de retomada e do cenário sem material, exit 0 | I-01, I-02, I-08, I-09, I-10, I-11 | Pendências do primeiro parecer voltaram à análise. Captura e testes após replanejamento precederam nova sessão com aceite. A fixture sem material ficou UNVERIFIED. Validador SDD rejeitou fechamento com AC em aberto na regressão focada | APPROVED |

Contexto do validador: sessão efêmera Codex em diretório próprio, com pacote recortado e restrição nativa de ferramentas em modo somente leitura. O lançamento foi observado com provedor local de captura. A execução de testes e os vereditos foram observados separadamente com o provedor Codex. [Protocolo](VALIDACAO-CODEX-20261203/protocolo.md).

Cobertura do pedido e pendências: o segundo parecer confirmou os três requisitos e os três ACs vigentes. A qualificação limita-se à CLI, configuração e cenários observados. O controlador opera as transições descritas no workflow.

### Observações da primeira rodada (obsoletas)

O primeiro parecer fica preservado. As lacunas de AC-01 e AC-03 motivaram a captura de lançamento nas duas rotas e a verificação do retorno à análise. A segunda rodada também reobservou AC-02.

| AC | Critério (SHA-256) | Método executado | Inputs | Resultado observado | Estado |
|---|---|---|---|---|---|
| AC-01 | `34b0097d915bada9eb4cbe732efb003e2eefa1a8e399fa85ebfbedd6abb536fc` | Inspeção independente do contrato e dos eventos CLI | I-01, I-02, I-05, I-06 | Três sessões distintas, com prompts recortados. Evidência inicial não expôs configuração efetiva nem a requisição construída pelo cliente | INCONCLUSIVE |
| AC-02 | `af095ee0199530dad9148b723c6c38b9a913dc174dc8cd8b30d21433414ee981` | Seis subprocessos com captura separada e confronto com o pedido original fictício | I-01, I-02, I-03, I-04, I-05, I-06 | Saudação passa na versão parcial. Caso sem nome que ficou fora do AC falha. A versão corrigida passa nos três testes e foi aprovada em contexto novo | APPROVED |
| AC-03 | `94abac210da390568d201af249f6f2bf383d778f3d8a5da384f0fb53e81580fb` | Inspeção independente do contrato, vereditos e caso bloqueado | I-01, I-02, I-05, I-06 | O caso parcial volta com pendência e o corrigido recebe aceite. A ausência de material gera UNVERIFIED sem execução. Evidência inicial insuficiente do encaminhamento e do gate | INCONCLUSIVE |

## 9. Fechamento

- Documentação: workflow, template, ADR e spec do fluxo atualizados. Perfil Codex existente conferido.
- `sdd/project.md`: atualizado com resultado e alcance observado.
- Inputs da seção 8 alterados no fechamento: nenhum. Os três ACs foram reobservados na segunda rodada.
- Checks de governança: 11 testes de rotas, perfis, gates e template e 3 casos de validação SDD, todos exit 0, com comando registrado nos [eventos](VALIDACAO-CODEX-20261203/eventos-retomada.json). `validate.py --root . --task VALIDACAO-CODEX-20261203 --matrix`, inspeção de `spec_errors` em `sdd/specs/fluxo-sdd.md`, `git diff --check` delimitado e `sddtask.py evidence --check --require-all`, todos exit 0. Seleção cobre AC-01 a AC-03 com verificação por task e caminhos permitidos. Checks globais e verificação completa ficaram fora do escopo.
- Pendências: auditoria independente posterior pelo mantenedor, conforme Evidência e retomada.
- Estado final: concluída
