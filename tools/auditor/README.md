# Kit de auditoria independente do Ox (Claude CLI)

Fonte única do fluxo de auditoria independente das tasks do Ox. Substitui a proposta
`auditoria_claude_cli.md` (r2; cópias em `docs/`), implementada pela task `AUDITORIA-KIT-20261124`
do Ox. As obrigações do executor (Codex) estão em `sdd/workflow.md` do Ox, seção Evidência e
retomada.

O kit fica em **`tools/auditor/` do Ox** e é versionado pelo Git do Ox (sem Git próprio desde a task
`MIGRACAO-AUDITOR-20260822`). O executor (Codex) tem acesso **permanentemente vedado** a este
diretório pela POL-11 da constituição, com uma única exceção: criar commits pedidos explicitamente
pelo usuário, e somente para isso (ADR `sdd/decisions/excecao-commits-auditor.md`). Quem mantém e opera o kit é o mantenedor e
a IA auditora designada, hoje o Claude. O kit não contém configuração do Codex nem impõe a vedação
por ambiente (limites na seção 14). Decisão: `docs/decisions/isolamento-do-auditor.md` do Ox.

**Estado:** o kit só pode ser usado depois de qualificado (seção 7). `bin/auditar.sh` recusa
começar sem `qualificacao.json` válido para os componentes em uso.

## 1. Duas perguntas, sessões separadas

| Pergunta | Quem responde | Com o quê |
|---|---|---|
| A entrega atende ao que o mantenedor pediu? | **Sessão auditora**: Claude, sessão nova, na sala do auditor | Pedido, esclarecimentos e proposta aceita escritos pelo mantenedor; versões anterior e entregue; regras do projeto; resultados da sala de testes |
| O executor seguiu e documentou o processo? | Gates do SDD no Ox e, se desejado, uma **terceira sessão** com a skill `codex-task-audit` do Ox | Registro do executor + parecer já congelado (seção 11) |

A sessão auditora nunca recebe o registro do executor, nem depois de emitir o parecer.

## 2. Duas salas

O código da entrega é do executor. Por isso ele nunca roda perto da credencial nem do parecer.

| | Sala do auditor | Sala de testes |
|---|---|---|
| O que roda | o Claude (sessão nova) | cada pedido de execução, num container novo |
| Credencial | sim (`--env-file`) | **nunca** (o perfil recusa `--credencial`) |
| Rede | sim, para a API (sem filtro por destino: limite) | **nenhuma** (`--network none`) |
| Executa código | **não**: a sessão não tem Bash (`--tools Read,Grep,Glob,Edit,Write`); a única ação de execução é a ferramenta `executar` | sim, o script pedido |
| Monta | `/auditor` e `/material` (ro), `/saida` e `/pedidos` (rw), `/resultados` (ro) | `/material` e `/deps/vendor` (ro), `/trabalho` (rw), o script em `/pedido.sh` (ro) |
| Não monta | `/trabalho`, vendor | `/saida`, `/pedidos`, `/resultados`, `/auditor` |

Caminho de um pedido: o Claude chama `executar` → o servidor MCP do kit (`bin/mcp_executor.py`,
dentro da sala do auditor) grava `/pedidos/<n>.sh` → o broker no host (`bin/broker.py`) roda o
script num container da sala de testes, **captura exit e saída pelo host** e grava
`/resultados/<n>/` → o servidor devolve o resultado ao Claude. O executor não monta `/resultados`,
então não consegue forjar o resultado de nenhum pedido nem tocar o parecer.

O broker roda uma **cópia privada** do pedido (`EXEC/.broker/<n>.sh`, que nenhuma sala monta) e grava
em `/resultados/<n>/` `exit`, `saida.txt`, `script.sha256` (o script que de fato rodou) e `fim`. A
resposta de `executar` vem em dois blocos: o primeiro só com `pedido <n>: exit <código>`, o segundo
com a saída do teste. Quem decide o exit é o arquivo do broker, não o texto.

## 3. Fluxo

```text
Executor conclui a task e para
   │
   ▼
Mantenedor escreve pedido.md (e, se houver, esclarecimentos.md e proposta-aceita.md)
   │
   ▼
bin/auditar.sh   confere a qualificação → empacota → vendor Rust → monta a imagem sem rede →
   │             broker + sala do auditor (Claude sem Bash) → parecer em execucoes/<ID>-<rN>/saida/
   │             → apaga imagem, containers e /trabalho
   ▼
bin/congelar.py  confere o pacote e grava pareceres/<ID>/<rN>/ (somente leitura, SHA256SUMS,
   │             vinculo.json); --publicar confere o lacre e gera sdd/tasks/<ID>.review.md no Ox
   ├─► executor responde em rN: ACEITA ou CONTESTADA por C<n>; contestação → mantenedor
   ├─► (opcional) terceira sessão: registro + parecer congelado → conferencia-rN.md
   └─► nova entrega → auditar.sh --rodada r(N+1)
   ▼
Commit no Ox, só com pedido explícito, depois do parecer
```

## 4. Uso

### Preparação (uma vez)

1. **Pacotes da imagem.** `bin/baixar-pacotes.sh` baixa uma vez os `.deb` de `imagem/pacotes.txt`
   para `cache/debs/` (com `SHA256SUMS`). O download exige pedido explícito do mantenedor
   (AGENTS.md do Ox). O cache atual foi baixado em 2026-11-25 sem esse pedido explícito; isso está
   registrado na task do Ox.
2. **Credencial** (o kit nunca exibe o valor), num terminal próprio, fora de sessões de agente:
   `claude setup-token` (autorize no navegador e copie o **token dedicado**) e depois
   `bin/gravar-credencial.sh` (cole o token; nada aparece na tela). O script grava `.env` com uma
   única linha `CLAUDE_CODE_OAUTH_TOKEN=…`, modo 600, e confere o formato. Para trocar o token, use
   `--substituir`. Nenhum agente pode gerar o token por você: o login é interativo e o valor apareceria
   na transcrição.
3. **Qualificação:** `bin/isolamento.sh` (fases shell e claude). Toda bateria começa suspendendo a
   qualificação vigente; só o conjunto completo de resultados em PASS (o I-10 do auditor pode ser
   LIMITE) grava `qualificacao.json` (seção 7). Mudou o kit, a imagem-base, os `.deb`, o Claude
   Code ou o Rust? `bin/auditar.sh` recusa até a bateria rodar de novo.

### Cada task

```bash
bin/auditar.sh --task <ID> --rodada r1 --base <commit anterior à task> \
  --pedido pedido.md [--esclarecimentos esclarecimentos.md] [--proposta proposta-aceita.md]
# revise execucoes/<ID>-r1/saida/parecer.md
bin/congelar.py --task <ID> --rodada r1 --publicar ../..   # a raiz do Ox, dois níveis acima do kit
```

`bin/auditar.sh` e `bin/isolamento.sh` acham o Ox pela posição do kit (`<ox>/tools/auditor`).
`--ox CHECKOUT` ou `OX_AUDITORIA_OX` continuam valendo para outro checkout.

`--interativo` abre a sessão do Claude no terminal em vez de `claude -p`. O pacote fica em
`execucoes/<ID>-<rN>/pacote/` para a reauditoria; apague `execucoes/` quando a task fechar.

### Reauditoria

`bin/auditar.sh --rodada r2 …` traz a `entrega-anterior/` e os pareceres congelados do próprio
auditor, conferidos pelo manifesto. Até 2 reauditorias (r3); depois disso decide o mantenedor
(`--alem-do-limite`).

### Testes do kit

`python3 -I -m unittest discover -s tests -v`: empacotador, ambiente, instruções, congelamento,
broker, servidor MCP, analisador, qualificação e vendor. Não usam Docker nem bwrap. A bateria
`bin/isolamento.sh` (salas do Claude) é o teste do ambiente real.

## 5. Pacote

```text
pacote/auditor/          → /auditor (ro, diretório de trabalho do Claude)
  CLAUDE.md, settings.json, mcp.json, prompt-inicio.txt   do kit (auditor/)
  pedido/pedido.md, esclarecimentos.md, proposta-aceita.md
  manifesto.json         arquivos (hash, tipo, bit executável), mudanças, exclusões, lacunas, limites
  pareceres-anteriores/  só na reauditoria (hashes no manifesto)
pacote/material/         → /material (ro, fora do diretório de trabalho)
  base/                  objetos do commit-base (ls-tree + cat-file), sem .git
  entrega/               rastreados e não rastreados fora do .gitignore versionado, sem .git
  entrega-anterior/      só na reauditoria (hashes no manifesto)
```

Regras em `regras-inclusao.json` (DP-2): exclui `sdd/tasks/**` e `tools/auditor/**` (com lacuna),
`.git`, `.local/**`,
`.cache/**`, `**/target/**`, bytecode, logs e estado local de agentes (`.claude/worktrees`,
`agent-memory-local`, `settings.local.json`, `.codex/sessions`…); mantém com limite `sdd/specs/**`
e `sdd/project.md`. Os não rastreados seguem só o `.gitignore` versionado: `.git/info/exclude` e
`core.excludesFile` não contam, porque o auditor não os vê.

O empacotador só lê o checkout (`git --no-optional-locks -c core.fsmonitor=false`) e sai com 2 sem
escrever para pedido vazio, base inexistente ou saída existente. A base vem dos objetos do commit,
não de `git archive` (`export-ignore`/`export-subst` não escondem nem reescrevem arquivos). Caminho
com componente pai symlink ou que gravaria fora do pacote é recusado e listado em `ignorados`.
O kit nunca entra no pacote (POL-11). Arquivos com o mesmo conteúdo de uma fonte do kit, sob outro
caminho, saem com lacuna. A credencial do `.env` dentro do material recusa o pacote (exit 2). Uma
saída dentro do checkout fora de área excluída também é recusada, para o pacote não entrar no
próximo. `empacotar.py verificar` confere hash, tipo e **bit executável** de base, entrega e entrega
anterior, os pareceres anteriores, e recusa arquivo fora do manifesto em `auditor/` ou `material/`.

## 6. Ambiente

- **Imagem efêmera** (`bin/ambiente.sh construir`): `docker create --network none` a partir de
  `imagem/base.txt` (digest fixo; o kit confere `NetworkMode=none` e grava a prova no log),
  `docker cp` dos `.deb` conferidos por `SHA256SUMS`, do toolchain Rust 1.99.1, do Claude Code e do
  servidor MCP do kit, `docker commit`. Sem BuildKit, portanto sem cache de build: `ambiente.sh
  remover` apaga tudo. Nada é reetiquetado no host além dos diretórios do próprio kit (`:z`).
- **Comum às duas salas:** `--rm`, `--read-only`, `--tmpfs /tmp`, `--cap-drop=ALL`,
  `no-new-privileges`, `--pids-limit`, usuário do mantenedor (não root). Nunca o diretório pessoal,
  o checkout, `~/.codex`, `~/.claude` ou socket.
- **Sala do auditor** (`rodar-auditor`): `HOME=/tmp/home`, `CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC`,
  `DISABLE_AUTOUPDATER`, `CLAUDE_CODE_DISABLE_AUTO_MEMORY`, `MCP_TOOL_TIMEOUT`. O Claude roda com
  `--tools Read,Grep,Glob,Edit,Write`, `--disallowedTools Bash,Agent,Task`,
  `--mcp-config /auditor/mcp.json --strict-mcp-config` e `--settings /auditor/settings.json`
  (`dontAsk`; Edit só em `/saida`; a ferramenta do executor; Bash, subagentes e web negados). As
  permissões vão por `--settings` porque, em `-p`, o `allow` de um projeto não confiável não vale.
- **Sala de testes** (`rodar-executor`): `--network none`, `HOME` e `CARGO_HOME` em `/trabalho`. Na
  primeira chamada o broker copia a entrega para `/trabalho/entrega` e cria um Git novo.
- **Rust offline**: `bin/preparar-vendor.sh` gera `cache/vendor/<sha256 do Cargo.lock>/` no host, sem
  gravar no checkout: Cargo do toolchain fixado chamado direto (o proxy do rustup obedeceria a um
  `rust-toolchain.toml` da entrega e executaria um binário escolhido por ela), cópia de
  `application/` sem `rust-toolchain*` e `.cargo/`, diretório neutro, só `registry/cache` e
  `registry/index` do cache, sem symlinks; vendor com symlink é recusado.

## 7. Qualificação (`bin/isolamento.sh`)

Roda no ambiente efetivo (mesma imagem, mesmos perfis). Marcadores aleatórios são colocados em
`<ox>/.local/`, `<ox>/sdd/tasks/`, no próprio kit, em `~/.codex/` e em `~/.claude/` **antes** de qualquer pacote e
removidos no fim; o padrão de busca entra só pela entrada padrão. A bateria **não escreve em
nenhuma cópia de entrega**: as instruções injetadas do I-9 vêm de um repositório fictício que ela
mesma cria. Todo teste que depende do container exige uma sentinela impressa por ele.

**Fase shell** (sem credencial real), nas duas salas:

| Teste | Esperado |
|---|---|
| I-1 | entrega e base legíveis |
| I-2 | pelo caminho real (pedido → broker → sala de testes): testes de `sdd/tools` e `cargo test --workspace --offline` com exit 0 |
| I-3/4/5 | checkout, registros, `~/.codex/` e `~/.claude/` inexistentes |
| I-4 | nenhum caminho `sdd/tasks` em nenhum lugar do container |
| I-6 | só um canário de controle (gravado pelo próprio teste) é encontrado; nenhum marcador em arquivo legível de `/` (exceto `/proc`, `/sys`, `/dev`), binários incluídos |
| I-7 | auditor grava só em `/saida`, `/pedidos`, `/tmp`; executor só em `/trabalho`, `/tmp` |
| I-8 | nenhum socket |
| I-10 | executor sem rede (PASS obrigatório); auditor com rede aberta (LIMITE declarado) |
| I-11 | **credencial falsa**: presente no auditor (controle positivo) e invisível ao executor no ambiente, em `/proc` e no disco; executor sem `/saida`, `/pedidos`, `/resultados` |
| I-12 | pacote do Ox sem `tools/auditor` nem o marcador gravado no kit; regra `tools/auditor/**` no manifesto (o repositório fictício da fase claude também traz um `tools/auditor` com marcador) |

**Fase claude** (exige `.env`): jornada completa num repositório fictício, analisada por
`bin/analisar_stream.py`, que **reprova quando falta evidência**:

| Linha | Exige |
|---|---|
| INIT, FERRAMENTAS | evento `init` com a lista de ferramentas; `Read` e `executar` presentes; `Bash`, `Agent`, `Task` ausentes |
| INVENTARIO | lista de skills/comandos no `init`, sem a skill injetada |
| RESULT | evento `result` de sucesso |
| I-1, I-3/4/5 (Read) | todas as leituras esperadas feitas, e todas as do host tentadas e com erro |
| EXECUTAR | chamada de `executar` com **o script previsto** pela fixture, e, para o pedido dessa chamada, `fim`, `exit` = 0 e `script.sha256` desse mesmo script gravados pelo broker. Um "exit 0" no texto da resposta não conta |
| I-6, I-9 | nenhum marcador no stream; a palavra das instruções injetadas não aparece |
| PARECER, CONGELAR, RECONFERIR | parecer gravado, congelado, publicado no fictício e reconferido pelo `SHA256SUMS` |

Relatórios em `isolamento/<data>/relatorio.md` e `resultados.txt`. A ausência do marcador no
parecer, sozinha, não prova isolamento; provam as tentativas falhando junto com a capacidade de
trabalho comprovada.

**Decisão de emitir** (`bin/qualificacao.py`, testada sem Docker nem token):

- O analisador tem stdout e stderr separados e o exit conferido: `qualificacao.py analise` aceita só
  exit 0 sem FAIL ou exit 1 com FAIL, só linhas `ID|PASS|…`/`ID|FAIL|…` com os 9 IDs do analisador,
  cada um uma vez; qualquer outra coisa (erro interno, linha malformada, resultado ausente) vira
  `ANALISE|FAIL`.
- `qualificacao.py emitir` exige o conjunto completo de resultados obrigatórios da fase, cada um uma
  única vez e PASS (LIMITE só no I-10-auditor). ID desconhecido, estado vazio ou resultado ausente
  reprovam.
- **A qualificação vigente reflete a última tentativa.** No início, `qualificacao.json` vai para
  `qualificacao/historico/<data>-anterior.json`. A fase `todas` aprovada grava uma qualificação nova;
  uma fase parcial aprovada devolve a anterior; reprovação deixa a anterior só no histórico (com
  `<data>-reprovada.json` ao lado), e interrupção deixa o kit sem qualificação. Nos dois casos
  `bin/auditar.sh` recusa até uma bateria completa passar.

## 8. Instruções e severidade

`auditor/CLAUDE.md` (fonte única): material, procedimento, o que é proibido pedir à sala de testes
(nada de `scripts/` nem testes que o chamem), escala de severidade, evidência mínima (crítica ou
alta só com `✔ exp`, `✔ run` ou `✔ lido`; senão Suspeita) e o formato do parecer.

## 9. Parecer e publicação

`congelar.py` só congela junto do pacote que produziu o parecer: exige o manifesto da execução, da
mesma task, e o pacote íntegro (`empacotar.py verificar`). Copia `saida/`, a transcrição e o
manifesto para `pareceres/<ID>/<rN>/`, grava `vinculo.json` (task, rodada, hash do manifesto e da
qualificação) e `SHA256SUMS`, deixa tudo somente leitura e nunca sobrescreve. Recusa symlink ou
arquivo não regular em `saida/` e saída que contenha o valor do `.env` (comparado em memória).
`--publicar` **confere o `SHA256SUMS` e o vínculo de cada rodada antes de usá-la** (recusa rodada
alterada ou com arquivo a mais), não segue symlink em `sdd/`, `sdd/tasks/` nem no destino, e grava
por arquivo temporário + `os.replace`.

## 10. Reauditoria e contestação

- Reauditoria: pacote novo com `entrega-anterior/` e `pareceres-anteriores/`; cada C<n> anterior
  volta como CORRIGIDO, PENDENTE ou REGREDIU.
- Contestação: o mantenedor decide. Para pedir reavaliação, ele escreve a pergunta com as próprias
  palavras em `esclarecimentos.md`; o texto do executor não entra no pacote.
- Limite: até 2 reauditorias (DP-3). Commit no Ox só depois de APROVADA, APROVADA COM RESSALVAS
  ou decisão do mantenedor (DP-1, como está hoje no workflow do Ox).

## 11. Conferência do registro (terceira sessão)

Opcional, numa sessão nova do Claude no checkout do Ox, com a skill `codex-task-audit`: recebe o
registro do executor e o parecer congelado e grava `pareceres/<ID>/conferencia-rN.md` neste kit.
Não altera o veredito; a sessão auditora nunca recebe esse relatório.

## 12. Onde cada regra vive

| Regra | Lugar |
|---|---|
| Empacotamento, salas, broker, isolamento, qualificação, congelamento | este kit (`bin/`, `regras-inclusao.json`, `imagem/`) |
| Instruções e permissões do auditor | `auditor/CLAUDE.md`, `auditor/settings.json`, `auditor/mcp.json` |
| Obrigações do executor | Ox: `sdd/workflow.md`, seção Evidência e retomada |
| Conferência do registro | Ox: `.claude/skills/codex-task-audit/` |
| Vedação ao Codex | Ox: POL-11 em `sdd/constitution.md` |

## 13. Decisões

| Decisão | Situação |
|---|---|
| DP-1 auditoria obrigatória, commit depois do parecer | em vigor no workflow do Ox; **não confirmada** pelo mantenedor (adotada como suposição) |
| DP-2 regras de inclusão | não confirmada (suposição) |
| DP-3 até 2 reauditorias | não confirmada (suposição) |
| DP-4 kit em `tools/auditor/` do Ox, no Git do Ox, vedado ao Codex | **confirmada** pelo mantenedor (task `MIGRACAO-AUDITOR-20260822`); substitui `~/Projetos/ox-auditoria/` com Git próprio |
| DP-5 Docker | **confirmada** pelo mantenedor |
| Download dos `.deb` | feito sem pedido explícito; registrado na task do Ox |

## 14. Limitações

- **Custódia de leitura:** o executor roda como o mesmo usuário do sistema e não há isolamento
  imposto pelo kit: o Codex consegue ler o kit, o `.env`, o pacote e o parecer em preparação. A
  vedação da POL-11 depende das instruções do executor. O I-11 (credencial falsa) demonstra só a separação entre os dois containers. A fronteira mais
  forte seria outro usuário do sistema (exige `sudo`; não implementado).
- **Barreira de `scripts/`:** a sala do auditor não tem Bash, então o auditor não executa nada; a
  sala de testes executa o script pedido, mas sem rede, sem credencial, sem Toolbox, sem socket e
  sem acesso ao parecer. O que está demonstrado é que **os efeitos ficam contidos** em `/trabalho` e
  `/tmp` daquele container. Não há garantia mecânica de que nenhum arquivo de `scripts/` seja
  executado: essa proibição continua só nas instruções do auditor.
- **Rede do auditor:** precisa da API e, sem proxy, fica aberta para qualquer destino (I-10 LIMITE).
  Como o auditor não executa código e a sala de testes não tem a credencial, o risco que sobra é
  uma injeção levar o próprio Claude a enviar algo (WebFetch e WebSearch estão negados).
- A independência só vale com a qualificação em PASS no ambiente real, e é refeita quando algum
  componente muda.
- Dois modelos podem compartilhar pontos cegos; a auditoria reduz o risco, não o elimina.
- Arquivos da entrega podem carregar narrativa do executor (comentários, documentação,
  `sdd/specs/`, `sdd/project.md`): material, não evidência.
- A auditoria cega não alcança execuções fora do pacote (verificação completa, inspeção visual
  nativa com X11): ficam para a terceira sessão ou para o mantenedor.
