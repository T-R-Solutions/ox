# Spec — Auditoria independente

## O quê

O mantenedor opera o kit de auditoria em `tools/auditor`, com as fontes no Git
canônico do Ox. Claude audita entregas em sessão independente, com insumos
preparados pelo mantenedor. O Codex recebe o parecer pelo SDD e não acessa o kit, salvo
para criar commits pedidos pelo usuário (exceção única da POL-11,
[ADR](../decisions/excecao-commits-auditor.md)). A separação vigente é por instruções, sem
alegação de sandbox ([ADR vigente](../decisions/coesao-governanca-separacao-instrucoes.md)).

## Por quê

Preservar a independência da auditoria e a custódia do mantenedor, distinguindo regra
obrigatória de acesso e permissões reais do ambiente (POL-10). O Codex trabalha somente
no material permitido e recebe o parecer publicado pelo SDD.

## Atores e cenários

| Cenário | Ator | Pré-condição | Ação | Resultado esperado |
|---|---|---|---|---|
| Manter ou operar kit | Mantenedor ou IA auditora autorizada | Contexto próprio sob sua responsabilidade | Operar fora do executor | Custódia preservada; nenhum acesso pelo Codex |
| Auditar entrega | Outra IA, atualmente Claude | Pedido e insumos preparados pelo mantenedor | Observar entrega em contexto independente | Parecer disponibilizado pelo mantenedor no SDD |
| Trabalhar no produto/governança | Codex e tudo que ele aciona | Caminhos permitidos e alcance conhecido | Ler, editar e validar somente esses caminhos | Nenhuma enumeração ou acesso direto/indireto ao vedado |
| Criar commits | Codex, com pedido explícito do usuário | Pedido de commits vigente | Acessar todos os diretórios, inclusive `tools/auditor` e não versionados, somente para criar os commits | Commits criados; nenhum outro uso do kit; ignorados de `tools/auditor` fora |
| Alcance incerto ou contato incidental | Executor/coordenação | Ferramenta sem alcance conhecido ou retorno indevido | Bloquear operação dependente ou interromper sem explorar/reproduzir conteúdo | Comunicar ocorrência/limites e retomar com escopo seguro |

Cenários rejeitados: testar acesso real ao kit, buscar globalmente e filtrar depois,
recuperar representações via Git/remoto/cache (salvo REQ-05), preparar material do auditor pelo executor
ou afirmar que instruções impedem tecnicamente acesso. Cenários de acesso são avaliados
com material fictício; não se ensaia o kit.

## Requisitos

- REQ-01: as fontes do kit usam o Git do Ox e a transição preserva o estado recuperável do repositório anterior.
- REQ-02: consumidores ativos e instruções operacionais usam o novo caminho.
- REQ-03: o acesso do Codex e de tudo que ele aciona ao kit e às suas representações é permanentemente vedado, salvo a exceção de REQ-05; a execução usa escopo permitido explícito e declara os limites da separação por instruções.
- REQ-04: a auditoria usa outra IA, atualmente Claude, com a preparação e a publicação sob controle do mantenedor.
- REQ-05: com pedido explícito do usuário para criar commits, o Codex acessa todos os diretórios do projeto, inclusive `tools/auditor` e arquivos não versionados, exceto os de `tools/auditor` ignorados pelo Git, somente para criar esses commits.

## Critérios de aceitação

- AC-01 → REQ-01: propriedade Git e recuperação | método: inspeção do índice e ensaio de restauração privado pelo mantenedor | esperado: arquivos comuns no Ox e estado anterior recuperável.
- AC-02 → REQ-02: resolução dos consumidores ativos | método: inventário e ensaio das entradas documentadas e automatizadas | esperado: consumidores usam o novo caminho e as evidências históricas mantêm seus bytes.
- AC-03 → REQ-03: isolamento efetivo e permanente (contrato técnico anterior, histórico; herdado) | método e resultado: preservados na task de migração; não reexecutar pelo Codex. (herdado)
- AC-05 → REQ-03: separação por instruções com vedação integral (a exceção de REQ-05 é julgada em AC-06) | método: inspeção das autoridades e cenários fictícios delimitados | esperado: alcance conhecido antes de ferramentas, interrupção em contato incidental e limites técnicos declarados.
- AC-04 → REQ-04: fluxo independente no caminho novo | método: requalificação e rodada fictícia selada pelo mantenedor | esperado: pacote sem acesso ao kit pelo executor e parecer disponível pelo canal público do SDD.
- AC-06 → REQ-05: exceção restrita à criação de commits | método: inspeção de POL-11, workflow, AGENTS e ADR | esperado: POL-11 define gatilho, alcance, finalidade, término e exclusão dos ignorados de `tools/auditor`; as demais autoridades não a contradizem nem criam outra exceção.

## Estado atual

| AC | Estado | Decidido por (task) | Data |
|---|---|---|---|
| AC-01 | INCONCLUSIVE | [MIGRACAO-AUDITOR-20260822](../tasks/MIGRACAO-AUDITOR-20260822.md) | 2026-11-29 |
| AC-02 | APPROVED | [MIGRACAO-AUDITOR-20260822](../tasks/MIGRACAO-AUDITOR-20260822.md) | 2026-11-29 |
| AC-03 | REJECTED | [MIGRACAO-AUDITOR-20260822](../tasks/MIGRACAO-AUDITOR-20260822.md) | 2026-11-29 |
| AC-04 | REJECTED | [MIGRACAO-AUDITOR-20260822](../tasks/MIGRACAO-AUDITOR-20260822.md) | 2026-11-29 |
| AC-05 | APPROVED | [COESAO-SDD-20261201](../tasks/COESAO-SDD-20261201.md) | 2026-12-01 |
| AC-06 | APPROVED | [COMMITS-AUDITOR-20261203](../tasks/COMMITS-AUDITOR-20261203.md) | 2026-12-03 |

## Limites e questões abertas

- O [ADR vigente](../decisions/coesao-governanca-separacao-instrucoes.md) substitui o mecanismo
  normativo antigo; os AC-01–04 e seus resultados históricos não são nova evidência.
  AC-03 histórico não é requisito de aprovação técnica do protocolo novo (AC-05).
- Instruções não impedem mecanicamente acesso nem provam ausência de contaminação não
  detectada. O protocolo depende de observância por todos que o executor aciona.
- A auditoria independente posterior continua pendente até parecer do mantenedor; esta
  task não opera nem requalifica o kit. Revisão visual tem protocolo próprio no workflow.
- A verificação completa usa Docker, exige autorização e execução pelo mantenedor;
  não é substituída pelas verificações focadas de governança.
