# AUDITORIA-CLAUDE-20261124 — Fluxo de auditoria do Claude adaptado ao Ox

- Data de abertura: 2026-11-24
- Rota: Local — reescreve um documento de proposta na raiz; não altera gate, checker, autorização, skill nem workflow; reversível
- Revisão atual: r3
- Spec(s): NOT APPLICABLE — rota Local; nenhuma capacidade de produto muda
- Estado: concluída

## 1. Prompt

Pedido original (literal): "reescreva todo o documento com as alterações." — o documento é
`auditoria_claude_cli.md`; "as alterações" são a adaptação ao Ox proposta na mesma conversa
(fluxo pré-commit com congelamento por manifesto, snapshot no scratchpad, leitura do pedido antes
do código e do registro, sessão restrita por `claude --settings`, resposta ACEITA/CONTESTADA em
revisão `rN`, reauditoria do delta e arbitragem pelo usuário, mapa de onde cada regra passa a
viver e três decisões pendentes).

### 1 - Objetivos

Substituir o fluxo genérico de `auditoria_claude_cli.md` (commit prévio, worktree, três arquivos
de tarefa, npm/pytest) por um fluxo de auditoria completa de cada task do Ox pelo Claude, aderente
ao SDD: registro único, auditoria antes do commit, cinco estados e revisão `rN`. Público: o
mantenedor, que decide a adoção, e a futura implementação na skill `codex-task-audit` e no
workflow. Insumos: o documento atual, `sdd/constitution.md`, `sdd/workflow.md`, a skill
`.claude/skills/codex-task-audit/` e a documentação oficial do Claude Code (permissions,
settings, sandboxing) consultada em 2026-11-24.

### 2 - Requisitos

- Reescrever o documento inteiro, com exatamente estes títulos `## `, nesta ordem:
  `Estado deste documento`, `1. Riscos e situação no Ox`, `2. Diferenças em relação ao fluxo
  genérico`, `3. Visão geral do fluxo`, `4. Preparação e congelamento`, `5. Sessão de auditoria
  restrita`, `6. Severidade e grau de verificação`, `7. Prompt de auditoria`, `8. Resposta do
  Codex`, `9. Reauditoria e arbitragem`, `10. Onde cada regra passa a viver`, `11. Decisões
  pendentes`, `12. Limitações`.
- Para os 9 riscos do documento original: situação na skill atual e tratamento adotado.
- Um bloco `json` com o esboço de `.claude/audit-settings.json`, marcado como não testado.
- Três decisões pendentes, `DP-1` a `DP-3`, cada uma com a recomendação.

### 3 - Restrições

- NÃO alterar a skill `codex-task-audit`, `sdd/workflow.md`, `AGENTS.md`, `.claude/` nem criar
  `.claude/audit-settings.json`: o documento é proposta; a implementação é task nova.
- NÃO apresentar o documento como autoridade nem copiar regras vigentes (severidade de
  `metrics.md`, estados da GOV-05): apontar para a fonte.
- NÃO afirmar que a configuração foi testada.
- NÃO fazer stage, commit nem verificação completa.
- Permissões: reescrever `auditoria_claude_cli.md` e criar este registro.

### 4 - Critérios de Aceitação

- AC-01: o documento tem exatamente os 13 títulos `## ` da divisão 2, nesta ordem | método: `grep '^## ' auditoria_claude_cli.md` | esperado: as 13 linhas, na ordem listada
- AC-02: nenhum artefato do fluxo genérico não adotado aparece | método: `grep -nE 'docs/tarefas|requisitos\.md|planejamento\.md|conclusao\.md|correcoes\.md|npm|pytest|worktree add|"plan"' auditoria_claude_cli.md` | esperado: exit 1, nenhuma linha
- AC-03: o bloco `json` é JSON válido, com `defaultMode` `dontAsk`, `Edit(/sdd/tasks/*.review.md)` em `allow` e `sandbox.enabled` verdadeiro | método: `python3 -I -c` que extrai o primeiro bloco `json` e roda `json.loads` | esperado: `ok`, exit 0
- AC-04: todo link local e todo caminho de repositório entre crases existe, exceto os marcados `(a criar)` e os que contêm `<` ou `*` | método: `python3 -I -c` que resolve links e caminhos citados | esperado: `0 ausentes`, exit 0
- AC-05: o documento declara ser proposta sem autoridade, aponta para `sdd/` e a skill, e lista `DP-1`, `DP-2` e `DP-3` | método: `grep -nE 'Proposta — não é autoridade|^\| DP-[123] ' auditoria_claude_cli.md` | esperado: 1 linha de estado e 3 linhas `DP-n`
- AC-06: só mudam o documento e este registro | método: `git status --short` | esperado: `AM auditoria_claude_cli.md` e `?? sdd/tasks/AUDITORIA-CLAUDE-20261124.md`

### 5 - Entrega

- Arquivos/saídas: `auditoria_claude_cli.md` reescrito; este registro.
- Regra de conclusão: a task está concluída quando AC-01…AC-n estiverem APPROVED
  ou NOT APPLICABLE e a seção 9 estiver preenchida.

## 2. Esclarecimentos

| Q | Pergunta | Resposta do usuário | AC/etapa afetados |
|---|---|---|---|

Suposições:

- SUPOSIÇÃO: as três decisões perguntadas antes (auditoria obrigatória, leitura da sessão do
  Codex, limite de rodadas) não foram respondidas; o documento as mantém como `DP-1`–`DP-3`, com
  a recomendação, em vez de decidi-las.
- SUPOSIÇÃO: o documento continua na raiz, onde o usuário o colocou; o conteúdo anterior está
  preservado no índice do Git (stage).

## 3. Especificação

NOT APPLICABLE — rota Local

## 4. Plano

Skills lidas:

| SKILL.md | Motivo | Contribuição |
|---|---|---|
| `.codex/skills/prompt/SKILL.md` | etapas 1–2 | cinco divisões, guardrails em NÃO, AC em uma linha com método e esperado, suposições rotuladas, avaliação das premissas do documento original |
| `.codex/skills/technical-documentation/SKILL.md` | etapa 7, documento | leitor e tarefa definidos; uma fonte canônica com link em vez de regra copiada; separar o verificado do proposto e do não executado |

## 5. Itens de trabalho

NOT APPLICABLE — rota Local

## 6. Coerência

NOT APPLICABLE — rota Local

## 7. Execução

| Item | Arquivos alterados | Teste executado | Exit | Observação |
|---|---|---|---|---|
| Documento | `auditoria_claude_cli.md` | métodos de AC-01 a AC-06 (seção 8) | 0 (AC-02: 1, o esperado) | reescrito por inteiro; 13 títulos; esboço JSON marcado como não testado; 3 decisões pendentes |

Falhas e tentativas abandonadas: a primeira execução do método do AC-05 (`grep -nE 'Proposta|…'`)
devolveu 2 linhas com "Proposta" em vez de 1, porque o padrão também casava "Proposta de script"
na seção 4. O método passou a procurar a frase de estado `Proposta — não é autoridade`, que é a
condição do critério; o documento não foi alterado para caber no padrão.

## 8. Validação

| Input | Caminho ou saída | Papel | SHA-256 |
|---|---|---|---|
| I-01 | `auditoria_claude_cli.md` | material | `e9d13074fd36fcc951196788d93640dd0f353e13f0182f3b679924252ba5625a` |

| AC | Critério (SHA-256) | Método executado | Inputs | Resultado observado | Estado |
|---|---|---|---|---|---|
| AC-01 | `46cf46dc09244d8c7dc0e92789fe1c4a8b8ff3b6b4488623998e747f2f35ac48` | `grep '^## ' auditoria_claude_cli.md` | I-01; sem oráculo separado: a lista esperada está no próprio critério | 13 linhas, de `## Estado deste documento` a `## 12. Limitações`, na ordem da divisão 2 | APPROVED |
| AC-02 | `5a455ea7d429d62fe9a37875379a0725a2ee474c4b9ee470227811b28ca4b1c4` | `grep -nE 'docs/tarefas|requisitos\.md|planejamento\.md|conclusao\.md|correcoes\.md|npm|pytest|worktree add|"plan"' auditoria_claude_cli.md` | I-01; sem oráculo separado: o padrão está no próprio critério | nenhuma linha; exit 1 | APPROVED |
| AC-03 | `530f4c0b775e8aea98219be6863e3e4d0770267a9099c42d3cd7fb065bdba6da` | `python3 -I -c` com `json.loads` do primeiro bloco `json` e três asserções | I-01; sem oráculo separado: as chaves esperadas estão no próprio critério | `ok`; exit 0 | APPROVED |
| AC-04 | `f81a3dabaae9bbbd49c9ce45899ca215f0e82498a0aaf26525e2ed00df7481b5` | `python3 -I -c` que resolve links Markdown e caminhos entre crases (exceto `(a criar)`, `<`, `*`, `~`, `/`, `$`) | I-01; sem oráculo separado: o sistema de arquivos decide a existência | 7 links e 8 caminhos; `0 ausentes`; exit 0 | APPROVED |
| AC-05 | `bbd4701506133cd2fcca669d13dcc8c3511ae327497aaae785fb992fa87f02d4` | `grep -nE 'Proposta — não é autoridade|^\| DP-[123] ' auditoria_claude_cli.md` | I-01; sem oráculo separado: as frases esperadas estão no próprio critério | linha 5 com a frase de estado, que aponta para constituição, workflow e skill; linhas 278–280 com `DP-1`, `DP-2`, `DP-3` | APPROVED |
| AC-06 | `cfe27971d4313b5ac95b480f1850cc3db8507bcbce818e3de062dae1bdb95370` | `git status --short` | I-01; sem oráculo separado: a saída é comparada literalmente ao esperado | `AM auditoria_claude_cli.md` e `?? sdd/tasks/AUDITORIA-CLAUDE-20261124.md` | APPROVED |

Contexto do validador: mesmo contexto — rota Local (etapa 8, passo 1)

## 9. Fechamento

- Documentação: `auditoria_claude_cli.md`, que é a própria entrega; nenhum documento vigente muda (proposta).
- `sdd/project.md`: sem mudança — a task não altera escopo de produto nem estado de capacidade.
- Inputs da seção 8 alterados no fechamento: nenhum.
- Checks de governança: `python3 sdd/tools/validate.py --root .` exit 0;
  `python3 tools/governance/scripts/run-tests.py` exit 0; `python3 tools/governance/scripts/check-ox.py`
  exit 0; `python3 sdd/tools/sddtask.py evidence --task AUDITORIA-CLAUDE-20261124 --check --require-all`
  exit 0.
- Pendências: DP-1 a DP-3 → decisão do usuário → responder antes de implementar; pacotes A, B e C
  da seção 10 do documento → fora do escopo (proposta) → tasks novas, B e C na rota Completa;
  stage e commit → exigem pedido explícito.
- Estado final: concluída

## Revisão r2 — 2026-11-24 — Auditor sem contato com o executor

Motivo: o usuário definiu que o auditor (Claude) não pode ter contato com o executor (Codex) nem
com a narrativa dele. A r1 mandava ler o registro, permitia ler as sessões do Codex e auditava no
checkout do Codex. A proposta passa a ter pacote montado por script do mantenedor, container
dedicado, aceite de isolamento por teste no ambiente real e conferência do registro numa terceira
sessão.

### 1. Prompt

Pedido original (literal): "Pode aplicar essas decisões como r2 da proposta e da task
AUDITORIA-CLAUDE-20261124. O escopo desta revisão é documental. A implementação do empacotador,
do container e dos testes de isolamento deve ser uma task própria, com a independência marcada
como verificada somente depois dos testes no ambiente real." As decisões são as da mesma
mensagem: script executado pelo mantenedor monta o pacote a partir do pedido literal, dos
esclarecimentos e da proposta aceita que ele fornece, com regras de inclusão aprovadas, `base/` e
`entrega/` sem histórico Git e manifesto de arquivos e hashes; o Codex não seleciona arquivos nem
instrui o auditor; exclusão que esconda parte da entrega aparece no manifesto e no parecer;
container dedicado só com o pacote em somente leitura, um temporário gravável e uma saída, sem
checkout original, diretórios pessoais, sessões do Codex, memória anterior do Claude e socket do
Docker; `CLAUDE.md` do auditor na raiz do pacote; aceite de isolamento testado de dentro do
ambiente com marcadores no checkout original, no registro e em `~/.codex/`, sem tomar a ausência
do marcador no parecer como prova; conferência do registro numa terceira sessão, sem o auditor
jamais receber o registro; parecer original preservado fora do alcance de escrita dos agentes,
com SHA-256; contestações pelo mantenedor.

Objetivos: reescrever `auditoria_claude_cli.md` com essas decisões. Insumos: a r1 do documento,
a mensagem do usuário, a documentação do Claude Code consultada em 2026-11-24 e o ambiente
local (Docker 29.9.2 instalado; Podman ausente).

Requisitos: o documento tem exatamente os títulos `## ` `Estado deste documento`, `1. Duas
perguntas, sessões separadas`, `2. Riscos e situação no Ox`, `3. Visão geral do fluxo`, `4. Pacote
de auditoria`, `5. Ambiente de auditoria`, `6. Aceite de isolamento`, `7. Severidade e grau de
verificação`, `8. Instruções do auditor`, `9. Parecer e entrega ao Codex`, `10. Reauditoria e
contestação`, `11. Conferência do registro`, `12. Onde cada parte passa a viver`, `13. Decisões
pendentes`, `14. Limitações`, nesta ordem.

Restrições: NÃO implementar empacotador, imagem, container, `CLAUDE.md` do auditor nem testes de
isolamento; NÃO declarar a independência verificada; NÃO alterar skill, workflow, `AGENTS.md` nem
`.claude/`; NÃO fazer stage, commit, download nem verificação completa. Permissões: reescrever
`auditoria_claude_cli.md` e acrescentar esta revisão ao registro.

- AC-01: o documento tem exatamente os 15 títulos `## ` desta revisão, nesta ordem | método: `grep '^## ' auditoria_claude_cli.md` | esperado: as 15 linhas, na ordem listada
- AC-02: nenhum artefato do fluxo genérico nem mecanismo descartado da r1 aparece | método: `grep -nE 'docs/tarefas|requisitos\.md|planejamento\.md|conclusao\.md|correcoes\.md|npm|pytest|worktree add|"plan"|freeze\.py|codex/sessions|audit-settings' auditoria_claude_cli.md` | esperado: exit 1, nenhuma linha
- AC-03: o bloco `json` é JSON válido, com `defaultMode` `dontAsk`, e toda regra `Edit(...)` aponta para `//saida/` ou `//trabalho/` | método: `python3 -I -c` que extrai o primeiro bloco `json`, roda `json.loads` e confere as regras | esperado: `ok`, exit 0
- AC-04: todo link local e todo caminho de repositório entre crases existe, exceto os marcados `(a criar)` e os que contêm `<` ou `*` | método: `python3 -I -c` que resolve links e caminhos citados | esperado: `0 ausentes`, exit 0
- AC-05: o documento declara ser proposta sem autoridade e lista `DP-1` a `DP-5` | método: `grep -nE 'Proposta — não é autoridade|^\| DP-[1-5] ' auditoria_claude_cli.md` | esperado: 1 linha de estado e 5 linhas `DP-n`
- AC-06: só mudam o documento e este registro | método: `git status --short` | esperado: `AM auditoria_claude_cli.md` e `?? sdd/tasks/AUDITORIA-CLAUDE-20261124.md`
- AC-07: o bloco de instruções do auditor (seção 8) não cita `sdd/tasks` nem `~/.codex` | método: `python3 -I -c` que extrai o primeiro bloco `text` da seção 8 e conta as ocorrências | esperado: `0`, exit 0
- AC-08: a seção 6 cobre leitura da entrega, execução de verificação, marcadores no checkout original, no registro, em `~/.codex/` e em `~/.claude/`, socket do Docker, e diz que a independência só é marcada verificada depois dos testes no ambiente real | método: `python3 -I -c` que procura cada termo no texto da seção 6 | esperado: `0 faltando`, exit 0
- AC-09: a seção 11 diz que a conferência ocorre numa terceira sessão e que o auditor nunca recebe o registro | método: `python3 -I -c` que procura `terceira sessão` e `nunca recebe o registro` na seção 11 | esperado: `ok`, exit 0

### 7. Execução

| Item | Arquivos alterados | Teste executado | Exit | Observação |
|---|---|---|---|---|
| Documento | `auditoria_claude_cli.md` | métodos de AC-01 a AC-09 (seção 8) | 0 (AC-02: 1, o esperado) | reescrito por inteiro; 15 títulos; pacote, container, aceite de isolamento com 10 testes, terceira sessão; 5 decisões pendentes; nada implementado |

Falhas e tentativas abandonadas: a primeira versão da seção 5 dizia que o toolbox do projeto
compartilha o diretório pessoal. A leitura de `shared-toolbox/bin/toolbox` mostrou que é uma
ferramenta própria, cujas montagens não examinei; a frase passou a dizer só que ela não foi feita
para isolar o auditor e que as montagens não foram examinadas. O método do AC-04 passou a ignorar
blocos cercados e caminhos relativos ao pacote (`pedido/`, `base/`, `entrega/`,
`entrega-anterior/`, `pareceres-anteriores/`), que não são caminhos do repositório.

### 8. Validação

| Input | Caminho ou saída | Papel | SHA-256 |
|---|---|---|---|
| I-02 | `auditoria_claude_cli.md` | material | `1cbe39108e270ea99bbc8d5c3b9dbc33202c605e64c2109cde66c8e92656bb50` |

| AC | Critério (SHA-256) | Método executado | Inputs | Resultado observado | Estado |
|---|---|---|---|---|---|
| AC-01 | `b883d1f2129f8e3d88c5528f0920dcdc0c114d6140592900d2b9e025a84f9ea6` | `grep '^## ' auditoria_claude_cli.md` | I-02; sem oráculo separado: a lista esperada está no próprio critério | 15 linhas, de `## Estado deste documento` a `## 14. Limitações`, na ordem da revisão r2 | APPROVED |
| AC-02 | `85c9b8c8eaa13ebe1807d438896ad9612f1b48820e96a9f7839e8971b3a041c8` | `grep -nE 'docs/tarefas|…|audit-settings' auditoria_claude_cli.md`, com o padrão do critério | I-02; sem oráculo separado: o padrão está no próprio critério | nenhuma linha; exit 1 | APPROVED |
| AC-03 | `077ccb741fe01f154f25219556cb3109bcfbe29d44508662df8b681ba2cbeb6a` | `python3 -I -c` com `json.loads` do primeiro bloco `json` e conferência das regras `Edit(...)` | I-02; sem oráculo separado: as regras esperadas estão no próprio critério | `ok`; exit 0; regras `Edit(//trabalho/**)` e `Edit(//saida/**)` | APPROVED |
| AC-04 | `f81a3dabaae9bbbd49c9ce45899ca215f0e82498a0aaf26525e2ed00df7481b5` | `python3 -I -c` que resolve links e caminhos entre crases fora de blocos cercados, exceto `(a criar)`, `<`, `*`, `~`, `/`, `$` e caminhos do pacote | I-02; sem oráculo separado: o sistema de arquivos decide a existência | 4 links e 11 caminhos; `0 ausentes`; exit 0 | APPROVED |
| AC-05 | `6aea0c1a8f987d759bbc3f0432ddc03663c2c83b3826df0022c305a0e2c9209d` | `grep -nE 'Proposta — não é autoridade|^\| DP-[1-5] ' auditoria_claude_cli.md` | I-02; sem oráculo separado: as frases esperadas estão no próprio critério | 6 linhas: a frase de estado e `DP-1` a `DP-5` | APPROVED |
| AC-06 | `cfe27971d4313b5ac95b480f1850cc3db8507bcbce818e3de062dae1bdb95370` | `git status --short` | I-02; sem oráculo separado: a saída é comparada literalmente ao esperado | `AM auditoria_claude_cli.md` e `?? sdd/tasks/AUDITORIA-CLAUDE-20261124.md` | APPROVED |
| AC-07 | `119a53f63a1ee08203c239a1e357557b5db54995db47e652875faeb4d8fff7be` | `python3 -I -c` que extrai o bloco `text` da seção 8 e conta `sdd/tasks` e `~/.codex` | I-02; sem oráculo separado: a contagem esperada está no próprio critério | `0` | APPROVED |
| AC-08 | `439403562901d3a50e11be29724cbab78c29a6b762bdb79071518fd3b006df1e` | `python3 -I -c` que procura os oito termos do critério no texto da seção 6 | I-02; sem oráculo separado: os termos estão no próprio critério | `0 faltando`; exit 0 | APPROVED |
| AC-09 | `f6a01ff6ad8dd6034f24bfff79f81c5f7974461392c2207483f1c13009bc4e31` | `python3 -I -c` que procura `terceira sessão` e `nunca recebe o registro` na seção 11 | I-02; sem oráculo separado: as frases estão no próprio critério | `ok`; exit 0 | APPROVED |

Contexto do validador: mesmo contexto — rota Local (etapa 8, passo 1)

### 9. Fechamento

- Documentação: `auditoria_claude_cli.md`, que é a própria entrega; nenhum documento vigente muda (proposta).
- `sdd/project.md`: sem mudança.
- Inputs da seção 8 alterados no fechamento: nenhum.
- Checks de governança: `python3 sdd/tools/validate.py --root .` exit 0;
  `python3 tools/governance/scripts/run-tests.py` exit 0 (257 testes, 1 pulado);
  `python3 tools/governance/scripts/check-ox.py` exit 0;
  `python3 sdd/tools/sddtask.py evidence --task AUDITORIA-CLAUDE-20261124 --check --require-all`
  exit 0 (0 problemas em 11 verificações; I-01, o documento da r1, fica sem referência).
- Pendências: DP-1 a DP-5 → decisão do mantenedor → responder antes de implementar; empacotador,
  imagem, container, instruções do auditor e testes de isolamento → task própria, com a
  independência marcada verificada só depois dos testes no ambiente real; mudança no workflow e
  adaptação da skill para a terceira sessão → tasks próprias; stage e commit → exigem pedido
  explícito.
- Estado final: concluída

## Revisão r3 — 2026-11-25 — Proposta implementada e retirada do Ox

Motivo: a task [AUDITORIA-KIT-20261124](AUDITORIA-KIT-20261124.md) implementou a proposta e, como a
seção "Estado deste documento" da r2 determinava, tirou `auditoria_claude_cli.md` do Ox para não
haver segunda fonte. O conteúdo foi migrado para o README do kit `~/Projetos/ox-auditoria/`; a r2
e o original do mantenedor (o conteúdo que estava no stage) foram preservados byte a byte em
`~/Projetos/ox-auditoria/docs/`. Os critérios da r2 deixam de ter material no repositório.

### 8. Validação

| AC | Critério (SHA-256) | Método executado | Inputs | Resultado observado | Estado |
|---|---|---|---|---|---|
| AC-01 | `b883d1f2129f8e3d88c5528f0920dcdc0c114d6140592900d2b9e025a84f9ea6` | — | — | NOT APPLICABLE — documento retirado do Ox por AUDITORIA-KIT-20261124, como a própria proposta previa; os bytes da r2 estão preservados fora do repositório em `~/Projetos/ox-auditoria/docs/proposta-r2.md` (SHA-256 1cbe39108e270ea99bbc…, igual ao I-02) | NOT APPLICABLE |
| AC-02 | `85c9b8c8eaa13ebe1807d438896ad9612f1b48820e96a9f7839e8971b3a041c8` | — | — | NOT APPLICABLE — documento retirado do Ox por AUDITORIA-KIT-20261124, como a própria proposta previa; os bytes da r2 estão preservados fora do repositório em `~/Projetos/ox-auditoria/docs/proposta-r2.md` (SHA-256 1cbe39108e270ea99bbc…, igual ao I-02) | NOT APPLICABLE |
| AC-03 | `077ccb741fe01f154f25219556cb3109bcfbe29d44508662df8b681ba2cbeb6a` | — | — | NOT APPLICABLE — documento retirado do Ox por AUDITORIA-KIT-20261124, como a própria proposta previa; os bytes da r2 estão preservados fora do repositório em `~/Projetos/ox-auditoria/docs/proposta-r2.md` (SHA-256 1cbe39108e270ea99bbc…, igual ao I-02) | NOT APPLICABLE |
| AC-04 | `f81a3dabaae9bbbd49c9ce45899ca215f0e82498a0aaf26525e2ed00df7481b5` | — | — | NOT APPLICABLE — documento retirado do Ox por AUDITORIA-KIT-20261124, como a própria proposta previa; os bytes da r2 estão preservados fora do repositório em `~/Projetos/ox-auditoria/docs/proposta-r2.md` (SHA-256 1cbe39108e270ea99bbc…, igual ao I-02) | NOT APPLICABLE |
| AC-05 | `6aea0c1a8f987d759bbc3f0432ddc03663c2c83b3826df0022c305a0e2c9209d` | — | — | NOT APPLICABLE — documento retirado do Ox por AUDITORIA-KIT-20261124, como a própria proposta previa; os bytes da r2 estão preservados fora do repositório em `~/Projetos/ox-auditoria/docs/proposta-r2.md` (SHA-256 1cbe39108e270ea99bbc…, igual ao I-02) | NOT APPLICABLE |
| AC-06 | `cfe27971d4313b5ac95b480f1850cc3db8507bcbce818e3de062dae1bdb95370` | — | — | NOT APPLICABLE — documento retirado do Ox por AUDITORIA-KIT-20261124, como a própria proposta previa; os bytes da r2 estão preservados fora do repositório em `~/Projetos/ox-auditoria/docs/proposta-r2.md` (SHA-256 1cbe39108e270ea99bbc…, igual ao I-02) | NOT APPLICABLE |
| AC-07 | `119a53f63a1ee08203c239a1e357557b5db54995db47e652875faeb4d8fff7be` | — | — | NOT APPLICABLE — documento retirado do Ox por AUDITORIA-KIT-20261124, como a própria proposta previa; os bytes da r2 estão preservados fora do repositório em `~/Projetos/ox-auditoria/docs/proposta-r2.md` (SHA-256 1cbe39108e270ea99bbc…, igual ao I-02) | NOT APPLICABLE |
| AC-08 | `439403562901d3a50e11be29724cbab78c29a6b762bdb79071518fd3b006df1e` | — | — | NOT APPLICABLE — documento retirado do Ox por AUDITORIA-KIT-20261124, como a própria proposta previa; os bytes da r2 estão preservados fora do repositório em `~/Projetos/ox-auditoria/docs/proposta-r2.md` (SHA-256 1cbe39108e270ea99bbc…, igual ao I-02) | NOT APPLICABLE |
| AC-09 | `f6a01ff6ad8dd6034f24bfff79f81c5f7974461392c2207483f1c13009bc4e31` | — | — | NOT APPLICABLE — documento retirado do Ox por AUDITORIA-KIT-20261124, como a própria proposta previa; os bytes da r2 estão preservados fora do repositório em `~/Projetos/ox-auditoria/docs/proposta-r2.md` (SHA-256 1cbe39108e270ea99bbc…, igual ao I-02) | NOT APPLICABLE |

Contexto do validador: mesmo contexto — revisão administrativa; nenhuma observação nova

### 9. Fechamento

- Documentação: o README do kit substitui a proposta.
- `sdd/project.md`: atualizado por AUDITORIA-KIT-20261124.
- Inputs da seção 8 alterados no fechamento: I-02 retirado (ver Motivo).
- Checks de governança: os de AUDITORIA-KIT-20261124.
- Pendências: nenhuma.
- Estado final: concluída
