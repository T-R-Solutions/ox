# Workflow do Ox

Contrato de execução do Ox (GOV-02). Cada etapa diz **o que** entrega e **quando** está pronta; o
**como** técnico vem da skill. Autoridade: [constituição](constitution.md#governança-do-processo).
Permissões: POL-10 e [operações Git e permissões](#operações-git-e-permissões).

## Entrada e leitura comum

### 0. Entrada

Ler [constitution.md](constitution.md) e [project.md](project.md), identificar o pedido,
seu escopo e a rota. Para edições, conferir bases e mudanças existentes somente nos caminhos
permitidos (POL-05, POL-11), com status/diff delimitados; nunca usar varredura global seguida
de exclusão. Outras fontes só quando o pedido as toca. Consulta termina com resposta
fundamentada; não abre registro nem executa as etapas 1–9.

Rotas, triagem e etapas abaixo formam o núcleo comum. Leia os detalhes por etapa,
assunto ou papel quando aplicáveis. Proporcionalidade preserva autorização e evidência.

| Quando precisar | Fonte canônica neste workflow |
|---|---|
| Abrir ou revisar um registro | [Identificação e revisões](#identificação-e-revisões) e [prompt](#1-prompt) |
| Executar uma etapa | [Detalhes por etapa](#detalhes-por-etapa), conforme a tabela de gates |
| Selecionar método técnico | [Skills](#skills), pelo assunto da etapa |
| Delegar ou assumir um papel | [Agentes](#agentes), [delegação](#delegação) e o papel atribuído |
| Validar, retomar ou responder a parecer | [Etapa 8](#8-validar) e [evidência e retomada](#evidência-e-retomada) |

### Triagem

Feita pela raiz, por ambiguidade, alcance, risco, reversibilidade, dependências e
verificabilidade ([Rotas](#rotas)).

| Situação | Quem executa |
|---|---|
| Rota Consulta | A raiz, diretamente, com fontes e limites |
| Rota Local | A raiz executa no escopo autorizado e o aceite cabe ao verificador em contexto novo |
| Rota Completa por coordenação conhecida, sem risco material | `ec_orquestrador_normal` |
| Rota Completa com risco material, inclusive risco novo | `ec_orquestrador_alta` |
| Contexto independente indisponível | Concluir análise e plano; bloquear a execução dependente e registrar a condição de retomada |

Em qualquer rota com criação ou alteração de layout, a raiz ou o orquestrador também delega
a revisão ao [revisor visual](#papel-revisor-visual). A rota Local mantém essa exigência.

## Rotas

Consulta é isenta de registro, skills obrigatórias e etapas 1–9. Local e Completa registram
as etapas; dispensas da Local recebem `NOT APPLICABLE — <motivo em uma linha>`.
Nenhum gate aplicável é dispensado silenciosamente.

| Rota | Quando | Registro |
|---|---|---|
| **Consulta** | Pergunta, explicação, diagnóstico ou status, sem alterar arquivos do projeto | Sem registro, etapas 1–9 ou skills obrigatórias; resposta com fontes e limites |
| **Local** | Objetivo e aceite claros, superfície e consumidores conhecidos, mudança reversível, sem necessidade de coordenação entre componentes ou consumidores e sem risco material | Seções 1, 2, 7, 8 e 9; seções 3, 5 e 6 em `NOT APPLICABLE`; seção 4 só com **Skills lidas** |
| **Completa** | Coordenação entre componentes/consumidores, execução e verificação conjunta; ou risco material/incerteza relevante | Todas as seções |

Risco material afeta autorização, evidência/gates, integridade, dados persistidos,
concorrência, migração, compatibilidade ou recuperação. Tamanho do diff não classifica;
incerteza relevante conta como risco. Risco novo exige Completa com perfil alto.

## Etapas

Nas rotas com registro, cada etapa preenche sua seção e exige seu gate aplicável.
A tabela de rotas define dispensas; os blocos só agrupam a leitura.

| Bloco (papel) | Etapa | Gate |
|---|---|---|
| A. Entender (raiz) | 0. Entrada | escopo autorizado identificado no pedido ou em `project.md` |
| | 1. Prompt | cinco divisões, regra de conclusão, AC com método e esperado ou `PENDENTE: Q-n` |
| | 2. Esclarecer | nenhum AC `PENDENTE` usado pela etapa seguinte |
| B. Planejar (planejador) | 3. Especificar | todo AC liga-se a um REQ; todo REQ tem AC |
| | 4. Planejar | todo REQ tem decisão; nenhuma decisão viola a constituição |
| | 5. Itens | todo item tem teste, condição de pronto e skill; todo D é coberto |
| | 6. Coerência | matriz sem falha (exit 0) |
| C. Executar (implementador) | 7. Executar | teste de cada item passando, ou falha registrada; documentação atualizada |
| D. Validar (verificador observa; escritor do registro grava) | 8. Validar | todo AC com estado; evidência atual para todos (exit 0) |
| E. Fechar (raiz ou orquestrador) | 9. Fechar | regra de conclusão cumprida |

## Detalhes por etapa

### 1. Prompt

Preencher as cinco divisões do [template](templates/task.md) com a skill `prompt`:
objetivos, requisitos, restrições, critérios de aceitação e entrega. O template define os
campos; a skill ensina a formular o pedido. Cada AC tem condição observável, método e
esperado; avaliação qualitativa nomeia `oráculo: <referência>`. A entrega inclui regra
de conclusão.

Toda task que cria ou altera layout inclui ao menos um AC visual obrigatório, vinculado às
superfícies e estados afetados, à regra visual aplicável e ao método de observação do resultado
renderizado pelo [revisor visual](#papel-revisor-visual). Se o impacto visual for descoberto
durante a execução, atualizar os critérios antes da etapa 8.

Traduza termos subjetivos em condições verificáveis (GOV-09). Inspeção qualitativa com
oráculo nomeado, método, esperado e limites é válida sem pontuação ou limiar artificial:

| Termo sem condição verificável | Possível condição observável |
|---|---|
| bonito, elegante, moderno, limpo | aderência a seção nomeada de `DESIGN.md`/`surfaces.md`; contraste ≥ valor; tokens usados |
| sem erros, robusto, estável | quais testes/checks, com exit 0; quais casos de erro são cobertos |
| rápido, performático, leve | operação, cenário, métrica, unidade e limite (ex.: p95 < 200 ms em N itens) |
| completo, tudo, exaustivo | lista enumerada do que entra |
| simples, intuitivo, fácil | percurso nomeado e resultado observável; revisão do fluxo por regra citada; passos ou cliques só se pertinentes |
| adequado, correto, bom | o oráculo que decide (teste, spec, comando) |

O validador de critérios é um detector sintático auxiliar: número com unidade não prova
pertinência. O verificador confere a condição observável, o oráculo e a adequação do método
e esperado ao critério.

Não invente números nem imponha métrica a uma avaliação qualitativa. Condição, oráculo,
método ou esperado essencial e desconhecido vira AC provisório,
`- AC-02: <condição> | PENDENTE: Q-1`, com a pergunta na seção 2.

### 2. Esclarecer

Perguntas da GOV-09: 1 a 3 por rodada, com opções quando útil, registradas com a resposta.
Lacuna menor vira `SUPOSIÇÃO:` rotulada. Cada resposta reescreve o AC pendente na forma completa.
O trabalho que não depende de AC pendente segue. A etapa 8 nunca começa com AC pendente.

### 3. Especificar (o quê e por quê)

Registrar motivação, atores, cenários normais e rejeitados, requisitos `REQ-n` e ligar cada AC
a um REQ (`- AC-01 → REQ-01`). Spec viva (GOV-10): criar ou atualizar
`sdd/specs/<capacidade>.md` ([template](templates/spec.md)), citá-la na task e registrar a task na
tabela de estado da spec.

### 4. Planejar (decisões técnicas)

Arquitetura, modelo de dados, módulos e interfaces, bibliotecas e versões. Cada decisão `D-n`:
escolha, alternativa descartada e motivo, REQ atendido.

### 5. Quebrar em itens de trabalho

Cada item `T-n`: decisão atendida, arquivos e seu dono (um por arquivo), dependências, teste que o
verifica (cita os AC), condição de pronto e skill (nome do catálogo entre crases ou
`nenhuma: <motivo>`). Cada item pode ser implementado e testado sozinho.

### 6. Verificar coerência

`python3 sdd/tools/validate.py --root . --task <ID> --matrix` deriva a matriz `REQ → D → T → AC`
das seções 3–5 e falha em órfão, item sem teste ou decisão que não atende o REQ do AC testado.
A seção 6 registra o exit e os conflitos com POL/GOV/RQ; a matriz não é redigida à mão.

### 7. Executar

Implementar item a item, na ordem das dependências, com a skill do item. Registrar por item:
arquivos alterados, teste executado, exit code, falhas e tentativas abandonadas. O último item
atualiza a documentação afetada e `sdd/project.md`, ou registra o motivo de não impacto.

### 8. Validar

1. O [verificador Codex](#papel-verificador), em contexto novo a cada rodada, inclusive na rota
   Local, analisa o pedido inteiro e executa seus próprios testes sobre a entrega atual. Devolve,
   por AC, método executado, inputs com papel, observado e esperado, estado e achados, sem hashes,
   além de comandos, exits, cobertura e lacunas. O pacote e os limites são os do seu papel.
   O teste ou parecer da execução não substitui essa observação.
   Toda task que cria ou altera layout também exige o parecer do
   [revisor visual](#papel-revisor-visual) sobre o resultado renderizado antes do aceite.
2. O escritor do registro grava as linhas, roda `python3 sdd/tools/sddtask.py evidence --task <ID>`
   com `--write` e depois com `--check --require-all`. Pendência de critério, contexto ou evidência,
   inclusive exit 1, segue o [retorno à análise](#coordenação-da-validação).

- Inputs mínimos: registre só o que sustenta o AC — o `material` julgado, o `oráculo` que decide
  (teste, script ou referência) e `configuração` (lockfile, perfil, flags) apenas quando altera o
  resultado. Um `I-n` serve a vários ACs da mesma camada; a saída de `evidence` mostra o próximo
  livre. Input derivado (lista gerada) registra comando e sha256 da saída. Conferir os bytes
  arquivados não recompõe o comando: a observação independente registra se a saída foi
  recomposta e comparada, ou somente inspecionada, com seus limites. Quando o formato só
  permite conferir bytes, declarar explicitamente essa limitação; hash sozinho não prova
  resultado atual do comando. Preservar aprovações históricas e a exceção acima de 1 MiB
  de [Evidência e retomada](#evidência-e-retomada). O próprio registro da task não é input.
- Célula de caminho com um único `caminho` entre crases (relativo à raiz) ou um link é conferida
  por bytes; outra forma não é verificável. Método e resultado nunca ficam vazios.
- `--write` preenche só células vazias ou `<…>`, com o sha256 da linha do AC e dos bytes de cada
  input; nunca renova hash registrado. `--check` sai com 1 se algum
  estiver desatualizado; `--require-all` exige observação atual para cada AC.
- Estados (GOV-05): `NOT APPLICABLE` exige motivo. APPROVED/REJECTED citam ao menos um input
  `material` e um `oráculo`, ou `sem oráculo separado: <motivo>`.

### 9. Fechar

1. Registrar a documentação e o `sdd/project.md` atualizados na etapa 7.
2. Se a task mudou `AGENTS.md`, `sdd/`, `.codex/` ou skills, verificar governança.
   Antes de executar, inspecionar o alcance dos comandos e seus consumidores em caminhos
   permitidos. Os comandos globais `python3 sdd/tools/validate.py --root .` e
   `python3 tools/governance/scripts/run-tests.py` só cabem quando seu alcance inteiro é
   permitido. Se puderem alcançar conteúdo vedado, usar o caminho focado: task nomeada
   (`validate.py --root . --task <ID>`), testes selecionados e inspeções delimitadas cujo
   alcance tenha sido conferido. Registrar comandos, exits, motivo, caminhos cobertos,
   exclusões e limites; ligar a seleção aos ACs e registrar qualquer lacuna como pendência.
   Não executar checks globais para descobrir o alcance, nem presumir que um filtro de
   saída ou opção chamada `fast` restringe acessos. Falha de gate aplicável impede a
   conclusão; o caminho focado não é dispensa silenciosa nem verificação completa.
3. Conferir o parecer obrigatório do [revisor visual](#papel-revisor-visual) quando houver
   criação ou alteração de layout. Repetir `evidence --check --require-all` com exit 0.
   Conferir também a cobertura do pedido inteiro e a resolução das pendências pelo
   [ciclo de validação](#coordenação-da-validação). Se o fechamento revelar pendência de
   aceite, aplicar o retorno à análise.
4. Marcar `Estado:` no cabeçalho e responder ao usuário com o resultado, os checks realmente
   executados e as pendências, incluindo a auditoria independente ainda pendente
   ([Evidência e retomada](#evidência-e-retomada)).

**Regra de conclusão:** a da divisão `5 - Entrega`. Se um AC obrigatório não está
APPROVED/NOT APPLICABLE, a task é reportada como **incompleta** ou **bloqueada**, com a condição
que falta e o passo de retomada.

## Operações Git e permissões

Esta é a política local; a skill `commit-governance` fornece o método Git reutilizável.
Ler a skill antes de stage de um commit autorizado. Implementar, testar ou documentar
não autoriza stage/commit, tag, push ou publicação. Downloads, manutenção central de
ferramentas e verificação completa também exigem pedido explícito. Autorização vigente
continua válida no seu escopo; não repetir confirmação já resolvida pelo usuário.

### Commits, tags e publicação

- Commit de task inclui só mudanças atribuíveis à task; commit de área inclui só a área
  pedida. Pedido de todo o repositório, ou sem task nem área delimitada, cobre todos os
  diretórios, inclusive `tools/auditor` e arquivos não versionados. Preservar mudanças
  alheias, inclusive staged; usar paths explícitos, sem `git add -A` no Ox.
- A exceção de commits e seus limites estão na
  [POL-11](constitution.md#integridade-evidência-e-autorização). Operações cobertas: status,
  diff, leitura de conferência, stage, commit e conferência do commit criado. Arquivo de
  `tools/auditor` ignorado pelo Git não é lido nem adicionado (`git add -f` vedado ali).
- Commit ou tag da task só depois de parecer APROVADA ou APROVADA COM RESSALVAS da
  auditoria independente, ou decisão registrada do usuário. Aceite SDD e validações
  mantêm seus estados reais; commit não prova funcionamento do produto.
- Conventional Commits: `<type>(<escopo opcional>): <assunto imperativo conciso em inglês
  americano>`. Tipos: `fix`, `feat`, `docs`, `style`, `refactor`, `test`, `perf`, `build`,
  `ci`, `chore`, `revert`. `bugfix` corresponde a `fix`, `feature` a `feat`; tipos não
  são tags Git. `style` cobre formatação sem mudança de comportamento; `chore` só
  quando categoria mais específica não cabe. Incompatibilidade tem `!` ou rodapé
  `BREAKING CHANGE:` com impacto/migração. Revert identifica o commit revertido no corpo.
- Escopos recomendados quando representativos: `app`, `ui`, `core`, `agent`, `plugin`,
  `context`, `graph`, `verification`, `workspace`, `storage`, `sdd`, `skills`, `governance`,
  `docs`, `ci`. Agrupar por propósito; feature atômica pode atravessar UI, core e SDD.
- Labels GitHub não substituem tipos: `fix` corresponde semanticamente a `bug`, `feat`
  a `enhancement` e `docs` a `documentation`. Aplicar labels somente quando autorizado,
  conferindo os existentes; não criar ou alterar labels como efeito de commit local.
- Tag de versão: `vMAJOR.MINOR.PATCH` (SemVer, com pré-release quando aplicável), anotada,
  mensagem `Ox <tag>`, alvo e nome exatos autorizados. Outro padrão exige convenção ou
  autorização explícita. Não substituir tags existentes. Assinatura só é declarada
  após verificação com identidade aprovada. Tag local, push de commits, publicação da
  tag e GitHub Release exigem autorizações distintas; sem publicação implícita de refs.
- Não incluir segredos, estado local ignorado, build ou distribuição sem autorização
  específica e revisão. Manter fontes, manifests/lockfile e evidência oficial pertinentes.
  Reescrita destrutiva (amend, rebase, reset, force-push, remoção/substituição de tags)
  exige pedido específico. O método nunca contorna hooks ou controles aplicáveis.

### Escolha antes do stage

Para cada pedido explícito de criar commits, preparar escopo e agrupamento. Se o usuário
já decidiu a automação para esse pedido, aplicar a decisão sem perguntar novamente.
Caso contrário, perguntar **“Deseja executar o script automate.sh antes de criar os
commits?”**, com **Sim** e **Não**, sem opção recomendada, e aguardar resposta antes do
stage ou commit. Silêncio, timeout e seleção prévia não são consentimento. Esta seção,
não a skill, exige a pergunta; ao explicá-la, apontar para este contrato.

- **Sim:** conferir CLI e pré-requisitos em [scripts/README.md](../scripts/README.md),
  encaminhar ao mantenedor a execução da [receita completa](#verificação-completa) e
  aguardar seu resultado. O Codex não aciona essa execução. Exigir exit 0 sem erro,
  finding ou check falho/bloqueado. Falha, interrupção ou execução incompleta bloqueia
  todos os commits desse pedido até a execução completa passar; não reduzir o escopo
  silenciosamente. Se inputs mudarem, repetir sob a mesma autorização afirmativa.
- **Não:** seguir o commit autorizado sem automação, registrar a recusa e não alegar
  aprovação nem substituir a execução recusada por validadores automáticos avulsos.

A escolha vale para os commits agrupados no pedido. Inspeção de commits ou criação de
uma tag não a dispara. A automação observa o working tree, não o índice: ao atribuir
resultado a commit parcial, conferir bytes/dependências staged contra inputs observados
ou declarar a lacuna. Verificar árvore isolada só quando necessário, autorizado e seguro
sob POL-11. A escolha não dispensa conferência de escopo, conflitos, segredos ou aceite.

## Verificação completa

Somente com autorização explícita, o mantenedor executa da raiz do Ox exatamente:

```bash
TOOLBOX_BIN=/home/rodrigo/Projetos/dev_audit/shared-toolbox/bin/toolbox \
TOOLBOX_SELINUX_LABEL=shared \
CARGO_HOME="$PWD/.cache/ox/cargo-home" \
  ./scripts/automate.sh run --scope complete
```

Não omitir `TOOLBOX_BIN` nem presumir `toolbox` no PATH. Manter o contrato portátil de
override/PATH do wrapper público. O Toolbox usa Docker, indisponível no sandbox do Codex;
o mantenedor executa no checkout canônico, com `tools/auditor` fora das raízes varridas.
Autorização para testes focados de governança não autoriza esta execução.

## Identificação e revisões

`<ID>` = `<TEMA>-<AAAAMMDD>` em maiúsculas, ex.: `IDE-SHELL-20261123`; sufixo `-2`, `-3` se
repetir no mesmo dia. Correção do usuário sobre o **mesmo escopo** é uma revisão `r2`, `r3` no
mesmo arquivo. Escopo novo (objetivo ou requisito novo) é task nova, que cita a anterior.
`python3 sdd/tools/sddtask.py new --task <ID> --route <Local|Completa> --title "<título>"` cria o
registro da rota a partir do [template](templates/task.md) e nunca sobrescreve um existente.

## Evidência e retomada

- Log ou artefato citado na seção 8 é versionado em `sdd/tasks/<ID>/`, até 1 MiB por arquivo;
  acima disso, a seção guarda comando, sha256 e motivo. `.local/tasks/<ID>/` (ignorado pelo Git)
  só guarda saída não citada; o `validate.py` reprova input ali.
- Observação substituída (GOV-05) vai, com o motivo, para uma subseção `### … (obsoletas)`.
- Após o fechamento, correções entram ao final como `## Revisão rN — <data>`, com uma linha
  `Motivo:` e as etapas afetadas como subseções `### <n>. <nome>`. Por ID vale a revisão mais
  recente. IDs `I-n` são únicos no registro inteiro. Blocos cercados e comentários HTML não contam
  como estrutura.
- Retomada (GOV-03, GOV-05): `evidence --check` lista os ACs a reobservar, que ficam UNVERIFIED
  até a nova observação. Em task concluída, input alterado depois do fechamento é retomada, não
  falha do `validate.py`.
- Auditoria independente: toda task fechada aguarda o parecer externo, feito por outra IA sem
  contato com o executor.
  - O kit e suas representações são vedados ao executor e a tudo que ele aciona, salvo a
    [exceção de commits](#commits-tags-e-publicação)
    ([POL-11](constitution.md#integridade-evidência-e-autorização)). A separação vigente é
    por instruções, com [limites explícitos](decisions/coesao-governanca-separacao-instrucoes.md),
    sem lançador ou wrapper adicional. Isso não prova bloqueio técnico do ambiente (POL-10).
  - O executor não prepara, não seleciona e não instrui o material do auditor; quem monta o
    pacote é o mantenedor.
  - O parecer chega pelo mantenedor como cópia em `sdd/tasks/<ID>.review.md`, regenerada das
    rodadas congeladas; o executor não altera esse arquivo.
  - O executor responde numa revisão `rN` do registro, com uma linha por correção `C<n>`:
    **ACEITA** (correção mínima e o teste que falharia sem ela) ou **CONTESTADA** (evidência
    técnica). A contestação é decidida pelo usuário, não pelo auditor.
  - Cabem no máximo 2 reauditorias por task; o que restar depois disso é decidido pelo usuário.
  - Condições de commit e tag: [operações Git e permissões](#operações-git-e-permissões).

## Skills

Catálogo e mapa etapa → skill da GOV-04, com as skills em `.codex/skills/<nome>/SKILL.md`.

- Uma skill primária por assunto; auxiliares só para questão distinta, sem carregamento recursivo.
- Skill indisponível: registrar a lacuna; o AC dependente fica UNVERIFIED.

| Skill | Etapa | Usar quando |
|---|---|---|
| `prompt` | 1–2 | Pedido com registro; criar ou revisar prompt; Consulta não exige skill |
| `domain-modeling` | 3 | Regras de negócio, linguagem, invariantes ou estados de significado incerto; não mapeamento mecânico |
| `software-architecture` | 4 | Escolher fronteiras, ownership e integrações ou mudar estrutura; não interface local sem questão estrutural |
| `software-design` | 4 | Responsabilidades, coesão, acoplamento, interfaces e refatoração local; não cosmética isolada |
| `database-engineering` | 4 | Persistência, esquema, transações, consultas ou migração com consequência de dados |
| `software-evolution` | 4 | Substituição relevante, compatibilidade, coexistência ou migração de contrato/dados; não toda alteração de dependência |
| `software-delivery` | 4, 7 | Build, verificação de entrega, empacotamento, pipeline e release; não edição comum |
| `software-testing` | 5, 7, 8 | Estratégia, oráculos, casos de regressão ou suíte fraca/flaky; não toda edição |
| `rust` | 4, 7 | Implementar, refatorar, depurar ou revisar Rust e suas APIs |
| `iced-engineering` | 4, 7 | Estado, mensagens, tasks, subscriptions e widgets específicos de Iced |
| `design-review` | 4, 8 | Jornadas, comportamento, hierarquia e usabilidade ou comunicação de decisão visual; não design backend |
| `design-system` | 4, 7 | Tokens, componentes reutilizáveis, direção visual e composição entre telas; não cosmética isolada |
| `application-security` | 4, 7, 8 | Decisão concreta sobre fronteiras de segurança, permissões, identidade, dados não confiáveis ou configuração |
| `api-testing` | 5, 8 | Garantias testáveis de contrato, autorização, compatibilidade e efeitos de fronteira; não cálculo interno |
| `performance-engineering` | 4, 8 | Objetivo explícito ou evidência de gargalo, com workload e medição; não otimização especulativa |
| `reliability-engineering` | 4 | Contenção, retry/recursos limitados, degradação ou recuperação sob falha; não erro comum |
| `observability-and-diagnostics` | 4, 7 | Investigação operacional ou instrumentação com questão diagnóstica; não mero logging |
| `distributed-systems` | 4 | Garantias entre processos/stores que falham independentemente: consistência, ordem, replicação ou recuperação |
| `plugin-protocol-engineering` | 4, 7 | Protocolo versionado host-plugin, negociação ou fronteira de falha; não cliente de SDK inalterado |
| `agent-runtime-engineering` | 4, 7 | Supervisão CLI, sessões, ordem de eventos, cancelamento e recuperação; não prompt ou qualidade sem efeito de processo |
| `autonomous-verification-engineering` | 4, 7 | Gates de aceite autônomo ligados a inputs e oráculos independentes; não teste unitário comum |
| `workspace-integrity-engineering` | 4, 7 | Escrita concorrente, watchers ou worktrees com precondições e recuperação; não migração de esquema comum |
| `code-context-engineering` | 4, 7 | Indexação/recuperação incremental de código com snapshots, símbolos e invalidação; não RAG genérico |
| `code-knowledge-graph-engineering` | 4, 7 | Semântica tipada de relações de código, evidências, invalidação e impacto; não mera similaridade |
| `tool-output-engineering` | 4, 7 | Transformar saída CLI preservando bruto, exit, falhas e perdas; não reescrita destrutiva de logs |
| `agent-usage-accounting` | 4, 7 | Uso, cache e custo entre sessões com proveniência e idempotência; não CPU genérica nem progresso |
| `ai-engineering` | 4, 7 | Implementar/avaliar aplicação de modelos, RAG, agentes e inferência; não prompt isolado nem software determinístico |
| `engineering-productivity` | 4, 8 | Avaliar ferramentas, experiência e fluxo de engenharia com critérios/evidências; não profiling nem ranking individual |
| `technical-documentation` | 7 | Tutoriais, how-to, referência e explicação técnica de fonte conferida; não comentário rotineiro ou ADR isolado |
| `readme-lifecycle-engineering` | 7 | Entrada README, onboarding executável, navegação e drift; não toda documentação técnica |
| `commit-governance` | fora do fluxo | Pedido explícito de criar, organizar, verificar ou inspecionar commits/tags; publicação só autorizada |

Fora do perfil: `gleam`, `kotlin` e `postgresql` não são instaladas.

## Agentes

Perfis em `.codex/config.toml` (raiz) e `.codex/agents/ec_*.toml`, separados do Agent Runtime do
produto e carregados por sessão nova `codex --strict-config`. A sessão roda no checkout e não acessa
`tools/auditor`, salvo para criar commits pedidos pelo usuário (POL-11). Modelo e esforço vivem só nos TOML;
cada perfil aponta para o seu papel abaixo.

| Papel | Perfil | Alternativa e quando |
|---|---|---|
| Raiz (controlador) | sessão raiz | — |
| Orquestrador | `ec_orquestrador_normal` | `ec_orquestrador_alta` ([Triagem](#triagem)) |
| Planejador | `ec_planejador` | — |
| Implementador | `ec_implementador` | `ec_implementador_extra_alto` ([Papel implementador](#papel-implementador)) |
| Verificador | `ec_verificador` | — |
| Revisor visual | Subagente com separação por instruções ([papel](#papel-revisor-visual)) | Contexto novo sem histórico e somente insumos visuais permitidos; declarar limites |

### Delegação

- Vagas: a raiz mais `max_concurrent_threads_per_session` de `.codex/config.toml`, contando o
  orquestrador; limite menor do host prevalece. Com 1 vaga, implementar e verificar em sequência,
  cada um em contexto novo.
- Delegação de planejamento ou execução recebe por escrito o ID da task, pedido e permissões,
  itens `T-n` com a skill, arquivos atribuídos, critérios, fatos, hipóteses e resultado esperado.
  O verificador recebe exclusivamente o pacote do seu
  [papel](#papel-verificador); o revisor visual recebe os insumos do
  [seu papel](#papel-revisor-visual). Ambos começam em contexto novo sem histórico da execução.
- Paralelizar só itens com escrita disjunta. O orquestrador (ou a raiz, na rota Local) é o único
  escritor de `sdd/tasks/<ID>.md`.
- Especialistas não subdelegam. O mesmo perfil não torna independente um contexto que implementou.
  Não finalizar com trabalho delegado ativo.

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

### Papel orquestrador

Recebe a triagem e coordena as etapas 3–9 até aceite ou bloqueio: atribui itens e arquivos,
integra os retornos (etapa 8, passo 2), reavalia a rota e escolhe o perfil do implementador. Não
cria outro orquestrador nem simula troca de modelo; para trocar de perfil (ex.: risco material
novo no perfil normal), devolve à raiz um resumo de continuidade.

### Papel planejador

Etapas 3–6: lê autoridades, contratos, consumidores e as skills do assunto; devolve REQ, decisões
com alternativas, itens com donos, dependências, testes e skill, e a saída da etapa 6. Não edita
código nem decide política nova.

### Papel implementador

Etapa 7: edita só os arquivos atribuídos (POL-05) e devolve arquivos, comandos, exits e
pendências. Não altera critérios nem evidência. Item que exige esforço extra alto volta com a
evidência da dificuldade e um resumo de continuidade; o orquestrador usa o perfil extra alto só no
item cuja dificuldade registrou.

### Papel verificador

Agente Codex de observação e aceite técnico. Toda rodada começa em contexto novo, nas rotas
Local e Completa. Sua entrada é somente este contrato e o pacote abaixo. Não precisa ler
o inventário, a delegação nem os papéis dos outros agentes. Não busca nem recebe informações
sobre quem analisou, planejou, executou ou testou a entrega.

#### Pacote mínimo autorizado

- Pedido original e esclarecimentos autorizados, com a origem preservada, ACs vigentes,
  requisitos de aceite e regras pertinentes recortadas das autoridades, sem encaminhar a
  task inteira ou fontes que exponham a coordenação.
- Material atual a julgar, oráculos independentes e configuração necessária para os métodos,
  caminhos e ferramentas permitidos explicitamente delimitados antes de usá-los. Inclui
  `software-testing` e skills técnicas pertinentes, sem atribuições de itens ou pessoas.
  Testes existentes podem ser material de exame crítico. Resultados prévios da execução
  ficam fora do pacote.
- Destino opaco para devolver o resultado e limites efetivos do contexto e do acesso.

Excluir identidades operacionais, autoria e instruções dos demais agentes, conversas,
planos, itens `T-n`, pareceres e histórico da execução. Se o próprio pedido tratar de
governança de agentes, nomes genéricos de perfis podem constar do material julgado somente
como objeto desse pedido. A exceção não expõe identidades nem atribuições da rodada.
Material com informação excluída deve ser recortado antes do envio, preservando origem e
conteúdo necessário ao aceite. Impossibilidade de avaliar com o pacote permitido impede o
aceite. Contexto novo é separação por instruções, sem promessa de sandbox (POL-10).
Contato incidental exige interromper a observação dependente, comunicar somente o limite
e solicitar nova rodada sem explorar nem reproduzir o conteúdo indevido.

Mapear cada parte do pedido original aos critérios e à observação correspondente. Requisito
omitido nos ACs é achado que impede aceite, mesmo que todos os critérios enumerados passem.
Examinar o material real (consumidores, invariantes, segurança e falhas pertinentes), escolher
oráculos adequados e executar análises e testes próprios. Declarações de conclusão e testes
da execução não provam atendimento. Não editar implementação, critérios, entradas do gate
nem registro, e não subdelegar.

Devolver ao destino opaco uma matriz pedido → critério → observação, com estado por AC,
achado, observado e esperado, método, inputs com seus papéis, comandos e exits efetivos,
cobertura e lacunas. Registrar requisitos sem critério separadamente. Usar os cinco estados.
`APPROVED` exige observação atual suficiente. `REJECTED` indica não conformidade observada.
`UNVERIFIED` indica observação ausente. `INCONCLUSIVE` indica evidência insuficiente ou
conflitante. `NOT APPLICABLE` exige motivo vinculado ao escopo. Falta de ferramenta, permissão
ou teste executado não vira aprovação. Só declarar cobertura integral quando cada requisito
do pedido e cada AC obrigatório estiverem atendidos ou tiverem inaplicabilidade justificada.
Toda pendência retorna no parecer, com condição de retomada quando houver impedimento.

### Papel revisor visual

Subagente obrigatório na etapa 8 de toda task que cria ou altera layout, inclusive Local.
Atua em contexto independente do implementador e julga exclusivamente o resultado visual
com a skill `design-review`. A verificação técnica e a auditoria independente posterior
seguem seus gates e evidências próprios.

Antes da delegação, a raiz ou o orquestrador registra o protocolo de separação por instruções,
os insumos autorizados e os limites reais do ambiente (POL-10). O contexto começa sem
histórico herdado (`fork_turns="none"` quando disponível); o revisor não acessa checkout,
código, diffs, decisões ou histórico de implementação por arquivos, ferramentas, rede,
pontes ou mensagens. Contexto novo e instruções não constituem sandbox nem demonstram
impossibilidade técnica de acesso. Se não for possível entregar somente os insumos
permitidos ou surgir contato incidental, interromper a revisão dependente e registrar
retomada em novo contexto, sem explorar nem reproduzir o material indevido. O protocolo
entra como input de `configuração` dos ACs visuais na seção 8; o escritor calcula e confere
os hashes com `sddtask.py evidence`. Não implantar lançador, wrapper ou camada adicional.

O revisor recebe somente os seguintes insumos, identificados para a observação e armazenados
conforme [Evidência e retomada](#evidência-e-retomada), inclusive a exceção para arquivos acima
de 1 MiB.

- Objetivo visual, ACs, superfícies e estados afetados, com as regras aplicáveis do SDD,
  [DESIGN.md](../DESIGN.md) para composição e linguagem visual,
  [surfaces](../docs/design/surfaces.md) para os contratos das superfícies e `design-review`
  para o método de avaliação, com suas referências necessárias. Ao integrar fontes fornecidas, incluir
  [reference coverage](../docs/design/reference-coverage.md). Trechos preservam origem e versão.
- Capturas ou registros visuais nativos atuais, com estado, tamanho lógico, escala e tema,
  cobrindo os critérios das superfícies afetadas. Sanitizar exposições de fontes e histórico
  conservando a evidência visual necessária ao julgamento.
- Quando necessária, navegação na instância com fixtures e ferramentas de alcance
  previamente delimitado. O revisor não usa editor, terminal, diálogos de arquivo ou pontes
  para acessar fontes do Ox; alcance incerto bloqueia a interação dependente. Registrar
  restrições efetivas do ambiente sem presumir isolamento técnico. Evidência de uma captura
  sustenta apenas os critérios observáveis nessa captura.

O parecer usa um destino opaco fornecido pela coordenação e devolve,
por AC, método, inputs, cobertura e limites, regra citada, resultado observado e estado do SDD.
Cada achado inclui superfície/estado, evidência, impacto e severidade justificada. Usar a
escala abaixo, vinculando o impacto à tarefa do usuário e aos critérios aplicáveis.

| Severidade | Impacto observado |
|---|---|
| Crítica | Impede concluir a tarefa principal ou oculta informação essencial para uma decisão |
| Alta | Compromete uma ação essencial ou a leitura de informação necessária, com recuperação restrita |
| Média | Prejudica leitura, hierarquia ou operação de uma parte do fluxo, com recuperação disponível |
| Baixa | Defeito localizado com impacto limitado no fluxo |

Falha média ou superior, ou qualquer não conformidade com regra obrigatória aplicável,
independentemente da severidade, produz `REJECTED` no AC afetado. A raiz ou o orquestrador
encaminha as pendências pelo [retorno à análise](#coordenação-da-validação). O revisor observa
e emite parecer, sem editar a implementação, os critérios ou o registro.

Evidência ausente deixa o AC `UNVERIFIED`. Evidência insuficiente ou conflitante resulta em
`INCONCLUSIVE`. `NOT APPLICABLE` exige motivo vinculado ao escopo. `APPROVED` exige observação
atual suficiente e ausência de achado bloqueante no critério. Todos os ACs visuais obrigatórios
precisam de `APPROVED` ou `NOT APPLICABLE` justificado antes do fechamento.

Após refatoração, o responsável produz nova evidência renderizada. A raiz ou o orquestrador
reencaminha apenas os insumos visuais e critérios permitidos ao revisor, preservando sua
restrição de acesso e a observação anterior. A etapa 8 é repetida para os ACs afetados até
veredito aceito ou bloqueio documentado. Mudança nos inputs invalida o parecer dependente
conforme GOV-05. O escritor do registro integra os pareceres e seus inputs e executa a
sequência canônica de evidência da [etapa 8](#8-validar).
