# REPLICACAO-GOVERNANCA-20261125 — Guia para replicar SDD, AGENTS.md e auditoria em outros projetos

- Data de abertura: 2026-11-25
- Rota: Local — acrescenta um guia em `docs/` e uma linha no índice; não altera gate, checker, autorização, skill, workflow nem o kit; reversível
- Revisão atual: r1
- Spec(s): NOT APPLICABLE — rota Local; nenhuma capacidade de produto muda
- Estado: concluída

## 1. Prompt

Pedido original (literal): "Preciso replicar toda essa nova configuração do sdd, agents.md, auditoria em outros projetos. Cada projeto sem sua stack, então as skills podem mudar, mas como se comporta a IA não (por isso o sdd, agents.md e auditoria). Faça um arquivo detalhado de como tem que ser para reproduzir em outros projetos"

### 1 - Objetivos

Dar ao mantenedor (ou a um agente que ele instrua) um roteiro para reproduzir em outro repositório
a governança de IA do Ox: SDD, `AGENTS.md`, perfis de agente, ferramentas de governança, auditoria
independente (kit) e conferência do registro. A stack e as skills técnicas mudam; o comportamento
da IA, os gates e a auditoria não. Insumos: working tree do Ox e do kit `~/Projetos/ox-auditoria/`
em 2026-11-25 (inclui as mudanças não commitadas de `sdd/workflow.md`, `sdd/project.md` e
`.claude/skills/codex-task-audit/`).

### 2 - Requisitos

- Um arquivo Markdown, `docs/development/replicar-governanca.md`, com os títulos `## ` (fora de
  blocos cercados), nesta ordem: `O que é igual em todo projeto e o que muda`, `Visão geral`,
  `Pré-requisitos`, `Passo 1 — Copiar o núcleo invariante`, `Passo 2 — Escrever AGENTS.md`,
  `Passo 3 — Escrever a constituição`, `Passo 4 — Escrever sdd/project.md e o índice de specs`,
  `Passo 5 — Montar o catálogo de skills`, `Passo 6 — Ajustar o workflow e os checks`,
  `Passo 7 — Perfis de agente`, `Passo 8 — Conferir a replicação`,
  `Passo 9 — Auditoria independente: um kit por projeto`,
  `Passo 10 — Conferência do registro (terceira sessão)`, `Primeira task no projeto novo`,
  `Armadilhas conhecidas`, `Limites deste guia`.
- Separar o que é copiado sem edição do que é escrito ou adaptado por projeto.
- Blocos executáveis (cópia, ajuste do workflow, conferência) e modelos de `AGENTS.md`,
  `sdd/constitution.md`, `sdd/project.md` e `sdd/specs/README.md` marcados para ensaio mecânico.
- Para o kit de auditoria: o que não muda e cada arquivo que fixa o Ox ou o Rust, com o que pôr.
- Declarar o que foi testado e o que não foi.
- Uma linha no índice `docs/README.md` apontando para o guia.

### 3 - Restrições

- NÃO alterar `sdd/workflow.md`, `sdd/project.md`, `sdd/constitution.md`, `AGENTS.md`, `.codex/`,
  `.claude/`, ferramentas de `sdd/tools/` e `tools/governance/`, nem arquivos do kit (a alteração
  de arquivos com impressão digital derrubaria a qualificação).
- NÃO criar arquivos fora do Ox além do scratchpad da sessão (ensaio).
- NÃO fazer stage, commit, push, download nem verificação completa.
- NÃO declarar testado o que não foi executado.
- Permissões: criar o guia, a linha do índice, este registro e `sdd/tasks/REPLICACAO-GOVERNANCA-20261125/`;
  rodar ensaios no scratchpad.

### 4 - Critérios de Aceitação

- AC-01: o guia tem exatamente os 16 títulos `## ` da divisão 2, nesta ordem, fora de blocos cercados | método: `python3 -I sdd/tasks/REPLICACAO-GOVERNANCA-20261125/conferir.py.txt titulos docs/development/replicar-governanca.md` | esperado: `16 títulos; iguais à lista esperada (16)`, exit 0
- AC-02: os blocos marcados do guia, aplicados como estão num repositório Git vazio, produzem uma governança que passa nos checks | método: `python3 -I sdd/tasks/REPLICACAO-GOVERNANCA-20261125/ensaio.py.txt docs/development/replicar-governanca.md <diretório novo no scratchpad>` | esperado: `validate.py`, `check-ox.py` e `run-tests.py` com exit 0, `resultado: PASS`, exit 0
- AC-03: o ensaio reprova cópias do guia com um defeito cada (título de âncora do `AGENTS.md`, ajuste do `run-tests.py`, filtro da tabela de skills) | método: `bash sdd/tasks/REPLICACAO-GOVERNANCA-20261125/sensibilidade.sh.txt docs/development/replicar-governanca.md <diretório no scratchpad>` | esperado: `M1 exit 1`, `M2 exit 1`, `M3 exit 1`
- AC-04: a seção do passo 9 cita cada arquivo de `bin/`, `imagem/` e `auditor/` do kit que fixa o Ox ou o Rust | método: `python3 -I sdd/tasks/REPLICACAO-GOVERNANCA-20261125/conferir.py.txt kit docs/development/replicar-governanca.md ../ox-auditoria` | esperado: `0 ausentes`, exit 0
- AC-05: os links do guia e do índice resolvem no Ox, com âncora, e não há conteúdo externo proibido | método: `python3 -I sdd/tasks/REPLICACAO-GOVERNANCA-20261125/conferir.py.txt links docs/development/replicar-governanca.md docs/README.md` (funções `link_errors` e `external_errors` de `check-ox.py`) | esperado: `0 falha(s)`, exit 0
- AC-06: só mudam o guia, o índice e os arquivos desta task | método: `git status --short` comparado com o estado do início da task | esperado: além das 7 linhas iniciais, só ` M docs/README.md`, `?? docs/development/replicar-governanca.md`, `?? sdd/tasks/REPLICACAO-GOVERNANCA-20261125.md` e `?? sdd/tasks/REPLICACAO-GOVERNANCA-20261125/`
- AC-07: o guia declara o que não foi executado | método: `grep -n '^- \*\*Não executado:\*\*' docs/development/replicar-governanca.md` | esperado: 1 linha, na seção `Limites deste guia`

### 5 - Entrega

- Arquivos/saídas: `docs/development/replicar-governanca.md`, linha em `docs/README.md`, este
  registro e os roteiros e logs em `sdd/tasks/REPLICACAO-GOVERNANCA-20261125/`.
- Regra de conclusão: a task está concluída quando AC-01…AC-07 estiverem APPROVED
  ou NOT APPLICABLE e a seção 9 estiver preenchida.

## 2. Esclarecimentos

| Q | Pergunta | Resposta do usuário | AC/etapa afetados |
|---|---|---|---|

Suposições: `SUPOSIÇÃO:` o arquivo fica no Ox, em `docs/development/`, porque descreve a
governança do Ox e é mantido junto dela; o pedido não nomeia o lugar. `SUPOSIÇÃO:` um kit de
auditoria por projeto, porque o kit atual fixa o Ox e o Rust em 8 arquivos e torná-lo genérico
seria uma task própria; o guia declara essa escolha.

## 3. Especificação

NOT APPLICABLE — rota Local

## 4. Plano

Skills lidas:

| SKILL.md | Motivo | Contribuição |
|---|---|---|
| `.codex/skills/prompt/SKILL.md` | etapas 1–2 | cinco divisões, guardrails em NÃO, AC em uma linha com método e esperado, suposições rotuladas em vez de perguntas para lacunas menores |
| `.codex/skills/technical-documentation/SKILL.md` | etapa 7, documento | leitor e tarefa definidos; pré-requisitos reais; verificar o caminho documentado num ambiente isolado (ensaio) e separar o executado do não executado; uma fonte canônica com indicação de quando atualizar |

## 5. Itens de trabalho

NOT APPLICABLE — rota Local

## 6. Coerência

NOT APPLICABLE — rota Local

## 7. Execução

| Item | Arquivos alterados | Teste executado | Exit | Observação |
|---|---|---|---|---|
| Guia | `docs/development/replicar-governanca.md` | métodos de AC-01 a AC-05 e AC-07 (seção 8) | 0 | 16 títulos; 4 modelos e 3 blocos executáveis marcados com comentário HTML; tabela de 11 linhas para o kit |
| Índice | `docs/README.md` | método de AC-05 | 0 | uma linha na tabela "Desenvolver e verificar" |
| Roteiros | `sdd/tasks/REPLICACAO-GOVERNANCA-20261125/` | os próprios ensaios | 0 | `ensaio.py.txt`, `sensibilidade.sh.txt` e `conferir.py.txt` com os logs |

Falhas e tentativas abandonadas:

- Um ensaio preliminar, com cópia integral do Ox, mostrou duas incompatibilidades fora do Ox:
  links para arquivos do produto e `run-tests.py` exigindo `scripts/tests`. O guia passou a ter o
  bloco de ajuste do passo 6.
- A primeira versão do passo 8 incluía `sddtask.py new` seguido de `validate.py`. O ensaio deu
  exit 1, com 5 falhas das etapas 5 e 6 no registro recém-criado. Isso é o gate funcionando, não
  defeito. O passo 8 ficou com os três checks, e o comportamento do registro novo passou a ser
  explicado em prosa.
- O AC-05 usava o `check-ox.py` inteiro, que também lê este registro: o log nunca ficaria atual
  diante dos hashes do próprio registro. O método passou a aplicar só as funções de links e de
  conteúdo externo aos dois arquivos entregues; o `check-ox.py` inteiro está na seção 9.
- `conferir.py.txt` falhou na primeira execução (`AttributeError` do `dataclass`), porque o módulo
  carregado pelo caminho não estava em `sys.modules`. Foi corrigido no roteiro, sem mudar o guia.

## 8. Validação

| Input | Caminho ou saída | Papel | SHA-256 |
|---|---|---|---|
| I-01 | `docs/development/replicar-governanca.md` | material | `fd7fd91baf40ac252ffe78b37a7bd3f0d624cd64f662febb43442a2690daa72a` |
| I-02 | `sdd/tasks/REPLICACAO-GOVERNANCA-20261125/conferir.py.txt` | oráculo | `657e857ae5dbe9626c51f17e685d09fb965a93f86e5bd58792b5f63e7e9f7c86` |
| I-03 | `sdd/tasks/REPLICACAO-GOVERNANCA-20261125/titulos.log` | material | `b00c741d015fe8af1a252829f16a925e570c7e7d8184e7688153368a999ed50b` |
| I-04 | `sdd/tasks/REPLICACAO-GOVERNANCA-20261125/ensaio.py.txt` | oráculo | `1b68da28fee5b6a327a389f456c9b8024054e0142648c0ece5db7df4f69a27a4` |
| I-05 | `sdd/tasks/REPLICACAO-GOVERNANCA-20261125/ensaio.log` | material | `f53870dc114324bf7f6f01e7770dd07c7f9765aaedc30692d91ff9698703cd6f` |
| I-06 | `sdd/tasks/REPLICACAO-GOVERNANCA-20261125/sensibilidade.sh.txt` | oráculo | `8282a9f0de85c6527bd8c21028765c292c107ddc0e63a99bd7199ba5f9717814` |
| I-07 | `sdd/tasks/REPLICACAO-GOVERNANCA-20261125/sensibilidade.log` | material | `4976e793962ef7a8ad52361cba3aae824afd730aa743048b02fce6bbec19372a` |
| I-08 | `sdd/tasks/REPLICACAO-GOVERNANCA-20261125/kit.log` | material | `3a3fdaed7400b6434f5dae54a535e2d004e94469b7f36766a3264ca6327766f2` |
| I-09 | `docs/README.md` | material | `b7eb4d6abbfa9435b3425d81f4672d79e98dde6e1e3966faa1e98dbecb2367a7` |
| I-10 | `tools/governance/scripts/check-ox.py` | oráculo | `a7dfbe0d7571dbde89626a6fe867ddff905ee4dad71f313d86563e9f27bd6604` |
| I-11 | `sdd/tasks/REPLICACAO-GOVERNANCA-20261125/links.log` | material | `7f16eca0dd7ebf92a5985f9908ec6b93416299391a09eed83b8390869ecd747c` |
| I-12 | `sdd/tasks/REPLICACAO-GOVERNANCA-20261125/git-status.log` | material | `defe2cf861c4be4ee57da8d7c24e0776ce7123d34dd10d24ea1d8cceffb405ae` |

| AC | Critério (SHA-256) | Método executado | Inputs | Resultado observado | Estado |
|---|---|---|---|---|---|
| AC-01 | `f5188c0171dc6fc046e595c7c8d58d92d0dfb441652ec52d9ed828243a03d5b0` | `python3 -I sdd/tasks/REPLICACAO-GOVERNANCA-20261125/conferir.py.txt titulos docs/development/replicar-governanca.md` | I-01, I-02, I-03 | os 16 títulos, de `O que é igual em todo projeto e o que muda` a `Limites deste guia`; `16 títulos; iguais à lista esperada (16)`; exit 0 | APPROVED |
| AC-02 | `c58bd7c8962e9200f1f5187bf6e16cb76c0708950bf3793ebf4fa52ef108b06a` | `python3 -I sdd/tasks/REPLICACAO-GOVERNANCA-20261125/ensaio.py.txt docs/development/replicar-governanca.md` com um diretório novo no scratchpad | I-01, I-04, I-05 | 7 blocos; `copiar-nucleo` e `ajustar` com exit 0 e 14 skills na tabela; `validate.py`, `check-ox.py` e `run-tests.py` com exit 0; `resultado: PASS`; exit 0. Numa execução à parte no mesmo tipo de destino, `run-tests.py` rodou 88 testes, `OK` | APPROVED |
| AC-03 | `16003a71ae9c442191b5a4d7d7ca3c7c9b61bb4ce66de5bf7214303240bb7961` | `bash sdd/tasks/REPLICACAO-GOVERNANCA-20261125/sensibilidade.sh.txt docs/development/replicar-governanca.md` com um diretório no scratchpad | I-01, I-04, I-06, I-07 | M1: `check-ox.py` exit 1 (link para `#permissões-que-exigem-pedido-explícito` quebrado); M2: `run-tests.py` exit 1 (`scripts/tests` não importável); M3: `check-ox.py` exit 1 (skill mapeada não instalada); `M1 exit 1`, `M2 exit 1`, `M3 exit 1` | APPROVED |
| AC-04 | `65318831dad26ca88691c2964cc77dbd1ae8f4bd85330cc51a5658ebe8615d6b` | `python3 -I sdd/tasks/REPLICACAO-GOVERNANCA-20261125/conferir.py.txt kit docs/development/replicar-governanca.md ../ox-auditoria` | I-01, I-02, I-08 | 8 arquivos acoplados (`auditor/CLAUDE.md`, `bin/ambiente.sh`, `bin/auditar.sh`, `bin/impressao.py`, `bin/isolamento.sh`, `bin/mcp_executor.py`, `bin/preparar-vendor.sh`, `imagem/entrada.sh`), todos citados; `0 ausentes`; exit 0 | APPROVED |
| AC-05 | `5dd46f93babe7d8385f9c1cf46f2c63a24ad67359d3e37eb115bd32c1d6a77de` | `python3 -I sdd/tasks/REPLICACAO-GOVERNANCA-20261125/conferir.py.txt links docs/development/replicar-governanca.md docs/README.md` | I-01, I-02, I-09, I-10, I-11 | `2 arquivo(s); 0 falha(s) de link ou de conteúdo externo`; exit 0. Controle: as mesmas funções, na cópia M1 do ensaio, apontam o link quebrado para `#permissões-que-exigem-pedido-explícito` | APPROVED |
| AC-06 | `e2b6a8f9b9a34e1ef84ae6d6610feec1dbb7f9b62488c834e642c2ae1d6c8364` | `git status --short`, comparado com a saída gravada no início da task | I-12; sem oráculo separado: a saída é comparada literalmente ao esperado | as 7 linhas iniciais mais ` M docs/README.md`, `?? docs/development/replicar-governanca.md`, `?? sdd/tasks/REPLICACAO-GOVERNANCA-20261125.md` e `?? sdd/tasks/REPLICACAO-GOVERNANCA-20261125/` | APPROVED |
| AC-07 | `536b770154a695ba86fcd695c1f223a35b47e2c5dd852d22a65f2413cbc04db6` | `grep -n '^- \*\*Não executado:\*\*' docs/development/replicar-governanca.md` | I-01; sem oráculo separado: a frase esperada está no próprio critério | 1 linha (588), dentro de `## Limites deste guia` | APPROVED |

Contexto do validador: mesmo contexto — rota Local (etapa 8, passo 1)

## 9. Fechamento

- Documentação: `docs/development/replicar-governanca.md`, que é a própria entrega, e a linha
  nova em `docs/README.md`.
- `sdd/project.md`: sem mudança — a task não altera escopo de produto nem estado de capacidade.
- Inputs da seção 8 alterados no fechamento: nenhum.
- Checks de governança: `python3 sdd/tools/validate.py --root .` exit 0;
  `python3 tools/governance/scripts/run-tests.py` exit 0; `python3 tools/governance/scripts/check-ox.py`
  exit 0; `python3 sdd/tools/sddtask.py evidence --task REPLICACAO-GOVERNANCA-20261125 --check --require-all`
  exit 0. Rodados depois da última edição deste registro.
- Pendências: auditoria independente → aguarda o mantenedor (`bin/auditar.sh`) → parecer e
  revisão rN; passos 9.3 e 10 do guia não executados → só um projeto real com stack diferente os
  testa → task própria nesse projeto; kit genérico com perfil por projeto → não pedido → task
  própria se desejado; stage e commit → exigem pedido explícito.
- Estado final: concluída
