# Replicar a governança de IA do Ox em outro projeto

Guia para levar a outro repositório o que define **como a IA trabalha** no Ox: o SDD (`sdd/`), a
entrada `AGENTS.md`, os perfis de agente, as ferramentas de governança e a auditoria independente
(kit em `tools/auditor` e conferência do registro). A stack muda de projeto para projeto e as skills técnicas
acompanham; o comportamento da IA, os gates e a auditoria são os mesmos.

- Estado descrito: working tree do Ox em 2026-11-25 e, para a auditoria (passos 7, 9 e 10), em
  2026-11-29, com o kit em `tools/auditor/` (task `MIGRACAO-AUDITOR-20260822`) **ainda não
  commitado**. Copie do working tree, não de `HEAD`, até as mudanças serem commitadas.
- Leitor: mantenedor ou IA autorizada, no escopo permitido. O Codex pode atuar no núcleo
  de governança do checkout canônico; não replica nem acessa o kit, suas cópias ou
  representações, salvo para criar commits pedidos pelo usuário ([POL-11](../../sdd/constitution.md#integridade-evidência-e-autorização)).
- Atualização de 2026-12-01: autoridade, rotas e separação seguem o
  [ADR vigente](../../sdd/decisions/coesao-governanca-separacao-instrucoes.md).
  Os procedimentos do kit nos passos 9–10 permanecem históricos, exclusivos do mantenedor
  e fora da replicação executável pelo Codex; não foram inspecionados ou requalificados nesta revisão.
- Atualize este guia quando mudar alguma regra que ele copia (workflow, constituição, ferramentas
  de `sdd/tools/` e `tools/governance/`, kit de auditoria).
- O que foi testado e o que não foi está em [Limites deste guia](#limites-deste-guia).

## O que é igual em todo projeto e o que muda

| Parte | Igual em todo projeto (copiar sem editar) | Muda por projeto (escrever ou adaptar) |
|---|---|---|
| Entrada | estrutura de `AGENTS.md`: encaminha às autoridades do SDD | nome e destinos aplicáveis |
| Constituição | cadeia de autoridade, regras `GOV-02` a `GOV-10`, `POL-05`, `POL-06`, `POL-10`, cinco estados de aceite | princípios do produto (`POL-*` restantes), requisitos inegociáveis (`RQ-*`) |
| Estado | formato de `sdd/project.md` | identidade, fase, escopo autorizado, stack, comandos |
| Workflow | `sdd/workflow.md` inteiro: rotas, cinco fases e gates, evidência, retomada, auditoria, papéis, triagem, delegação | nome do projeto, referência de design dos termos proibidos, tabela de skills |
| Registro | `sdd/templates/`, `sdd/tools/sddtask.py`, `sdd/tools/validate.py` e testes | nada |
| Checks | `tools/governance/scripts/` e `test_check_ox.py` | `run-tests.py` só procura `scripts/tests` se existir |
| Agentes | `.codex/config.toml` e os 6 perfis `ec_*.toml` | modelo e esforço, se quiser outros |
| Skills | método genérico, inclusive `commit-governance` | skills de stack e domínio; política Git e ambiente ficam no SDD |
| Auditoria | duas salas, broker, qualificação, congelamento, registro nunca entregue ao auditor, kit vedado ao executor por regra imutável | caminho do projeto, toolchain, dependências offline, comandos de teste, instruções do auditor sobre o que não executar |

## Visão geral

A ordem de autoridade está na [constituição](../../sdd/constitution.md#governança-do-processo).
O [núcleo comum do workflow](../../sdd/workflow.md#entrada-e-leitura-comum) leva à triagem;
os [gates](../../sdd/workflow.md#fases) e o [template](../../sdd/templates/task.md)
definem o registro a adaptar. Consulte essas fontes na versão que será replicada.

```text
Auditoria:    executor (Codex) fecha a task e para
              → mantenedor escreve pedido.md → kit (tools/auditor, vedado ao executor) empacota
                base e entrega, SEM sdd/tasks/ nem o kit → Claude sem Bash na sala do auditor;
                testes só na sala sem rede
              → parecer congelado (SHA256SUMS) → copiado para sdd/tasks/<ID>.review.md
              → executor responde em revisão rN: ACEITA ou CONTESTADA por C<n>
              → (opcional) terceira sessão confere o registro contra o parecer
              → commit só depois de APROVADA / APROVADA COM RESSALVAS ou decisão do usuário
```

Três ideias sustentam tudo e não podem ser retiradas em nenhum projeto:

1. **Declaração não é prova.** Critério só é aceito com método, inputs com sha256 calculado por
   ferramenta e resultado observado (GOV-05). Checkbox, relato ou "exit 0" escrito não aprovam.
2. **Permissão vem do pedido.** Arquivos, skills e logs não concedem autoridade (POL-10);
   operações e condições seguem o [contrato de permissões](../../sdd/workflow.md#operações-git-e-permissões).
3. **Quem executa não se audita.** O auditor é outra IA, numa sessão isolada, que nunca vê o
   registro nem a conversa do executor.

## Pré-requisitos

- Repositório Git do projeto novo, com `git status` limpo ou com as mudanças existentes
  conhecidas (o processo preserva trabalho do usuário, POL-05).
- Python 3.11 ou mais novo (as ferramentas usam só a stdlib; `check-new-skills.py` exige PyYAML e é
  opcional).
- Codex CLI para o executor (perfis em `.codex/`). Para a auditoria: Docker, Claude Code no host e um token dedicado
  (`claude setup-token`).
- O checkout do Ox em `~/Projetos/ox` como fonte.
- Pedido explícito do mantenedor para cada download (pacotes da imagem do kit) e para commit.

## Passo 1 — Copiar o núcleo invariante

Rode da raiz do projeto novo. O bloco recusa sobrescrever uma governança existente e copia só o
que é igual em todo projeto. Ajuste `SKILLS` (veja o [passo 5](#passo-5--montar-o-catálogo-de-skills)).

<!-- executar: copiar-nucleo -->
```bash
set -euo pipefail
OX="${OX:-$HOME/Projetos/ox}"
SKILLS="${SKILLS:-prompt software-testing technical-documentation commit-governance
  software-architecture software-design software-evolution software-delivery
  application-security reliability-engineering observability-and-diagnostics
  performance-engineering domain-modeling readme-lifecycle-engineering}"

cd "$(git rev-parse --show-toplevel)"
for f in AGENTS.md sdd .codex/config.toml .codex/skills tools/governance; do
  [[ ! -e "$f" ]] || { echo "já existe: $f (integre à mão, não sobrescreva)" >&2; exit 2; }
done

mkdir -p sdd/tasks sdd/specs sdd/templates sdd/tools/tests/fixtures \
  tools/governance/scripts tools/governance/config tools/governance/tests \
  .codex/agents .codex/skills
cp "$OX/sdd/workflow.md" sdd/
cp "$OX"/sdd/templates/{task,task-local,spec}.md sdd/templates/
cp "$OX"/sdd/tools/{sddtask,validate}.py sdd/tools/
cp "$OX"/sdd/tools/tests/test_{sddtask,validate,format2}.py sdd/tools/tests/
cp "$OX/sdd/tools/tests/fixtures/task-format1.md" sdd/tools/tests/fixtures/
cp "$OX"/tools/governance/scripts/{check-ox,governance_support,run-tests,check-new-skills,skill-quick-validate}.py \
  tools/governance/scripts/
cp "$OX/tools/governance/config/external-fingerprints.json" tools/governance/config/
cp "$OX/tools/governance/tests/test_check_ox.py" tools/governance/tests/
cp "$OX/.codex/config.toml" .codex/
cp "$OX"/.codex/agents/ec_*.toml .codex/agents/
for s in $SKILLS; do cp -r "$OX/.codex/skills/$s" .codex/skills/; done
find sdd tools .codex -name __pycache__ -prune -exec rm -rf {} +

# Evidência local não citada fica fora do Git; credenciais nunca entram.
touch .gitignore
for p in '.local/' '.env'; do grep -qxF "$p" .gitignore || printf '%s\n' "$p" >> .gitignore; done
```

O que fica idêntico ao Ox e por quê:

- `sdd/workflow.md` é o único contrato de execução (GOV-02). Preserve os IDs citados
  da constituição, os destinos dos links e as seções canônicas de permissões e ambiente.
  AGENTS encaminha ao SDD; não coloque política na entrada nem nas skills.
- `sdd/tools/` lê o registro (`sddtask.py`) e confere os gates (`validate.py`); não depende de
  nada do produto. Exige `.codex/skills/prompt/SKILL.md` em toda task com registro.
- `check-ox.py` confere o SDD, IDs únicos da constituição, catálogo de skills igual a
  `.codex/skills/`, links locais com âncora e a regra GOV-01 do Ox (três documentos externos).
  Em outro projeto essa última verificação não encontra nada e passa; mantenha o arquivo para não
  divergir do Ox. O nome do script fica `check-ox.py` porque o teste o carrega por esse caminho.

## Passo 2 — Escrever AGENTS.md

Parta do [AGENTS.md vigente](../../AGENTS.md), ajuste nome e links de entrada.
Adapte política local de permissões e receita de ambiente nas seções próprias do
[workflow](../../sdd/workflow.md#operações-git-e-permissões), mantendo AGENTS como encaminhamento.
Confira também os destinos de `project.md`. Se houver regras visuais, adote primeiro
a fonte correspondente na constituição do projeto.

Se o Claude Code também trabalhar no checkout (por exemplo, na conferência do registro), ele lê
`CLAUDE.md`, não `AGENTS.md`. O Ox não tem `CLAUDE.md`: a conferência é guiada pela skill. Não use
o Claude como executor se ele também for o auditor (veja [Armadilhas](#armadilhas-conhecidas)).

## Passo 3 — Escrever a constituição

Use a [constituição vigente](../../sdd/constitution.md) como fonte e registre a adoção por ADR.
A [governança do processo](../../sdd/constitution.md#governança-do-processo) fornece os IDs e
os contratos citados pelo workflow; preserve essas referências ao integrar as autoridades locais.

| Parte a adaptar | Fonte e revisão no projeto de destino |
|---|---|
| Direção técnica e requisitos | [Produto e fronteiras](../../sdd/constitution.md#produto-e-fronteiras) e [requisitos inegociáveis](../../sdd/constitution.md#requisitos-inegociáveis-do-produto): substituir decisões próprias do Ox pelas decisões locais |
| Preservação, evidência e autorização | [Integridade](../../sdd/constitution.md#integridade-evidência-e-autorização): conferir cada política com o mantenedor, sem presumir que a stack muda suas garantias |
| Autoridade, registros e aceite | [Governança](../../sdd/constitution.md#governança-do-processo): manter a ligação entre IDs, workflow, templates e checks |

As diferenças do projeto entram no ADR. Evite uma segunda versão das regras neste guia;
compare o destino com as fontes escolhidas e rode os checks do [passo 8](#passo-8--conferir-a-replicação).

## Passo 4 — Escrever sdd/project.md e o índice de specs

Adapte o [estado atual](../../sdd/project.md) e o [índice de specs](../../sdd/specs/README.md),
com a estrutura do [template de spec](../../sdd/templates/spec.md). Preencha identidade,
fase, autorização vigente, stack, capacidades, comandos e decisões do projeto de destino.
O histórico de autorizações permanece no Git; os ACs de produto exigem observação própria.

O trecho de auditoria do modelo anterior é conservado abaixo, sem revisão nesta tarefa;
as instruções de adaptação continuam no [passo 9](#passo-9--auditoria-independente-um-kit-por-projeto).

~~~markdown
## Auditoria independente

Kit do mantenedor em `tools/auditor/`, no Git do projeto e vedado ao executor (regra imutável da
constituição). Uso, isolamento e limites estão no README do kit. A regra para o executor está no
[workflow](workflow.md#evidência-e-retomada).
~~~

## Passo 5 — Montar o catálogo de skills

O catálogo vive só na seção `## Skills` do workflow e precisa ser igual a `.codex/skills/`
(`check-ox.py` reprova diferença nos dois sentidos). Classificação das skills do Ox:

| Grupo | Skills | Regra |
|---|---|---|
| Fluxo e método | `prompt`, `software-testing`, `technical-documentation`, `commit-governance` | `prompt` é exigida nas rotas com registro; as demais dependem do assunto/gate. Consulta não exige skills; Git exige pedido explícito |
| Gerais | `software-architecture`, `software-design`, `software-evolution`, `software-delivery`, `application-security`, `reliability-engineering`, `observability-and-diagnostics`, `performance-engineering`, `domain-modeling`, `readme-lifecycle-engineering` | copiar sem editar; o texto não cita o Ox |
| Conforme o projeto | `database-engineering`, `api-testing`, `design-review`, `design-system`, `distributed-systems`, `ai-engineering`, `engineering-productivity` | copiar só se o projeto tiver o assunto |
| Stack e domínio do Ox | `rust`, `iced-engineering`, `agent-runtime-engineering`, `autonomous-verification-engineering`, `workspace-integrity-engineering`, `code-context-engineering`, `code-knowledge-graph-engineering`, `tool-output-engineering`, `agent-usage-accounting`, `plugin-protocol-engineering` | não copiar; criar as equivalentes da stack do projeto |

Para criar uma skill de stack (por exemplo `python`, `typescript`, `react`, `postgresql`):

1. Diretório `.codex/skills/<nome>/` com `SKILL.md` (frontmatter `name` igual ao diretório e
   `description` que diga quando usar), `agents/openai.yaml` (metadados de interface do Codex, no
   formato das skills copiadas) e `references/` se precisar.
2. Só método técnico, nunca política do projeto (GOV-04): permissões, gates e escopo continuam no
   SDD.
3. Uma linha na tabela de skills do workflow com fase e "Usar quando".
4. Fora da adoção inicial, adicionar ou remover skill exige ADR (GOV-04).
5. Conferência opcional de formato: `python3 tools/governance/scripts/check-new-skills.py` (exige
   PyYAML).

`commit-governance` fornece método reutilizável de Git. Convenção, escopos recomendados,
permissões e escolha antes do stage pertencem ao SDD do projeto de destino: adapte a
[política canônica](../../sdd/workflow.md#operações-git-e-permissões), sem recopiá-la para a skill.
Confronte cada gatilho do catálogo com a responsabilidade e as exclusões do frontmatter;
instalação não obriga carregamento em todo pedido.

Depois de copiar as skills, ajuste o workflow com o bloco do passo 6, que também mantém na tabela
só as skills instaladas. Para cada skill de stack criada, acrescente a linha à mão.

## Passo 6 — Ajustar o workflow e os checks

O bloco faz as únicas edições que o workflow e o `run-tests.py` precisam. Cada troca exige que o
trecho do Ox apareça exatamente uma vez; se o Ox mudou e o trecho não existe mais, o bloco para
sem gravar nada.

<!-- executar: ajustar -->
```bash
PROJETO="${PROJETO:-<Projeto>}" python3 -I - <<'PY'
import os
import re
from pathlib import Path

nome = os.environ["PROJETO"]
arquivos = {p: Path(p).read_text(encoding="utf-8")
            for p in ("sdd/workflow.md", "tools/governance/scripts/run-tests.py")}

def troca(caminho, velho, novo):
    n = arquivos[caminho].count(velho)
    if n != 1:
        raise SystemExit(f"{caminho}: trecho encontrado {n} vez(es), esperado 1: {velho[:70]!r}")
    arquivos[caminho] = arquivos[caminho].replace(velho, novo)

w = "sdd/workflow.md"
troca(w, "# Workflow do Ox", f"# Workflow do {nome}")
troca(w, "Contrato de execução do Ox (GOV-02)", f"Contrato de execução do {nome} (GOV-02)")
troca(w, "aderência a seção nomeada de `DESIGN.md`/`surfaces.md`",
      "aderência a seção nomeada da referência de design do projeto")
troca(w, ", separados do Agent Runtime do\nproduto e carregados", ", carregados")
troca(w, "Fora do perfil: `gleam`, `kotlin` e `postgresql` não são instaladas.",
      "Fora do perfil: nenhuma.")

# Tabela de skills: só as instaladas em .codex/skills/.
instaladas = {p.parent.name for p in Path(".codex/skills").glob("*/SKILL.md")}
saida, na_secao = [], False
for linha in arquivos[w].splitlines(keepends=True):
    if linha.startswith("## "):
        na_secao = linha.strip() == "## Skills"
    m = re.match(r"^\| `([a-z0-9-]+)` \|", linha)
    if na_secao and m and m.group(1) not in instaladas:
        continue
    saida.append(linha)
arquivos[w] = "".join(saida).replace("superfície visual (RQ-01)", "superfície visual")

# run-tests.py: scripts/tests é do Ox; só entra se existir.
troca("tools/governance/scripts/run-tests.py",
      '        directory, top_level = SUITES[name]\n',
      '        directory, top_level = SUITES[name]\n'
      '        if name == "scripts" and not (ROOT / directory).is_dir():\n'
      '            continue\n')

for caminho, texto in arquivos.items():
    Path(caminho).write_text(texto, encoding="utf-8")
print("workflow e run-tests.py ajustados; skills na tabela:", len(instaladas))
PY
```

O resto do workflow fica como está. Se o projeto tiver testes próprios de governança (como o
`scripts/tests` do Ox), ponha-os em `scripts/tests/` e eles entram no `run-tests.py`. A
seção [Verificação](../../sdd/workflow.md#verificação) do workflow define o gate de governança e
seu caminho focado quando o alcance global puder violar uma vedação. Nunca execute uma varredura
para descobrir seu alcance.

## Passo 7 — Perfis de agente

`.codex/config.toml` (sessão raiz) e `.codex/agents/ec_*.toml` (orquestrador normal e alto,
planejador, implementador normal e extra alto, verificador) foram copiados no passo 1. Cada perfil
só aponta para o papel em `sdd/workflow.md#agentes`; modelo e esforço vivem só nos TOML. Mude
modelo ou esforço ali, nunca o papel.

O executor pode trabalhar no checkout canônico, com separação por instruções e limites
explícitos no [ADR vigente](../../sdd/decisions/coesao-governanca-separacao-instrucoes.md).
Isso não prova sandbox; não replica nem autoriza acesso ao kit. A delegação visual usa
o [protocolo próprio](../../sdd/workflow.md#papel-revisor-visual).

## Passo 8 — Conferir a replicação

Os contratos do [workflow](../../sdd/workflow.md#fases) continuam sendo a referência dos gates.
O teste de instruções em
[test_instruction_routes.py](../../tools/governance/tests/test_instruction_routes.py)
confere a navegação comum e detecta cópias extensas das autoridades relevantes neste guia;
o escopo desse teste exclui os blocos de auditoria preservados. O check existente
[check-ox.py](../../tools/governance/scripts/check-ox.py) confere os caminhos e âncoras locais.
Ao replicar os testes de instruções, adapte também os testes dos comandos próprios do Ox.

Somente no projeto novo cujo alcance inteiro seja permitido, os comandos abaixo são o
roteiro global. Antes de executá-los, confira consumidores e destinos em material permitido.
No Ox, use o [fechamento focado](../../sdd/workflow.md#verificação) quando houver risco de
alcançar material vedado, com task nomeada, testes selecionados, cobertura e lacunas explícitas.
Os comandos abaixo não foram executados nesta revisão.

<!-- executar: conferir -->
```bash
python3 sdd/tools/validate.py --root .
python3 tools/governance/scripts/check-ox.py
python3 tools/governance/scripts/run-tests.py
```

- `check-ox.py` reprova link quebrado: confira os `<…>` que viraram links e os links para
  arquivos que o projeto ainda não tem.
- `run-tests.py` roda os testes de `sdd/tools/tests` e `tools/governance/tests` (88 no ensaio
  deste guia). Dois deles conferem o repositório real: todo registro em `sdd/tasks/` precisa
  passar no `validate.py`.
- Por isso, logo depois de `sddtask.py new`, o `validate.py` e o `run-tests.py` saem com 1 até o
  registro ser preenchido (em 2026-12-16, um registro Completo novo deu 1 falha do plano: item sem
  condição de pronto).
  É o gate funcionando, não defeito da replicação.

## Passo 9 — Auditoria independente: um kit por projeto

Recomendação: **um kit por projeto**, em `<projeto>/tools/auditor/`, como arquivos comuns do Git do
projeto, sem Git aninhado nem submódulo, como no Ox desde 2026-11-29
([ADR](../decisions/isolamento-do-auditor.md)). Cada kit tem a própria qualificação, o próprio
`.env` e os próprios pareceres, todos ignorados pelo Git. A constituição do projeto recebe a regra
imutável equivalente à POL-11 do Ox. O kit do Ox ainda não é genérico: vários arquivos fixam o
Ox e o Rust (tabela abaixo). Torná-lo um kit único com perfil por projeto seria uma task própria,
não feita.

### 9.1 Copiar sem estado

Só o mantenedor ou o Claude fazem a cópia (POL-11). Copie sem credencial, caches, execuções,
relatórios, qualificações nem pareceres:

```bash
KIT_OX=~/Projetos/ox/tools/auditor
KIT=~/Projetos/<projeto>/tools/auditor
mkdir -p "$KIT"
tar -C "$KIT_OX" --exclude=.env --exclude=cache --exclude=execucoes --exclude=isolamento \
  --exclude=pareceres --exclude=qualificacao --exclude=qualificacao.json \
  --exclude=__pycache__ --exclude=.git -cf - . | tar -C "$KIT" -xf -
```

O `.gitignore` copiado mantém o estado fora do índice. O executor não acessa o kit por regra
(equivalente à POL-11), sem isolamento imposto pelo ambiente.

### 9.2 O que não muda

Mantenha sem editar: as duas salas (auditor com credencial e sem Bash; testes sem rede e sem
credencial), o broker que mede o exit no host e roda uma cópia privada do pedido, o servidor MCP
`executar`, o empacotador (`bin/empacotar.py`), a exclusão de `sdd/tasks/**` do pacote, o
congelamento (`bin/congelar.py`), a decisão de qualificação (`bin/qualificacao.py`), a impressão
digital (`bin/impressao.py`, salvo o toolchain), `bin/gravar-credencial.sh` e os testes de
`tests/`. As variáveis `OX_AUDITORIA_*` mantêm o nome: renomeá-las exige mudar scripts e testes.

### 9.3 O que adaptar

| Arquivo do kit | O que fixa o Ox ou o Rust | O que pôr |
|---|---|---|
| `bin/auditar.sh` | `OX` padrão: dois níveis acima do kit, quando ele está em `<checkout>/tools/auditor`; chama `preparar-vendor.sh` | nada, se o kit ficar em `tools/auditor`; senão, sempre `--ox <checkout>` |
| `bin/isolamento.sh` | `OX` padrão derivado do kit, como em `auditar.sh`; marcadores no kit (I-12), em `<ox>/.local/` e em `<ox>/sdd/tasks/`; teste I-2 roda `sdd/tools/tests` e `cargo test` em `application/` (bloco do pedido 000001) | caminho do projeto; I-2 com os testes reais do projeto pelo caminho real (pedido → broker → sala de testes), exigindo exit 0 de cada um |
| `bin/preparar-vendor.sh` | `application/Cargo.lock`, `cargo vendor` do toolchain fixado, cache `.cache/ox/cargo-home/registry` do Ox | preparo das dependências offline da stack, no host, a partir do lockfile da entrega, sem rodar código nem toolchain escolhido pela entrega; imprime o diretório que vira `/deps/vendor` (vazio se não houver dependências) |
| `bin/ambiente.sh` | copia o toolchain Rust 1.99.1 para a imagem (linhas 27, 56, 73), `cargo-config.toml`, `PATH` com `rust/bin`, `CARGO_HOME` na sala de testes | toolchain da stack (ou só os `.deb`), configuração que aponte o gerenciador de pacotes para `/deps/vendor` em modo offline |
| `bin/impressao.py` | impressão de `cargo` e `rustc` (linhas 40 a 58) | binários do toolchain da stack, para a qualificação cair quando ele mudar |
| `bin/mcp_executor.py` | descrição da ferramenta cita o vendor Rust e `cargo --offline` (linha 37) | como as dependências chegam na stack do projeto |
| `imagem/pacotes.txt`, `imagem/base.txt` | `python3`, `git`, `gcc`, `ripgrep` sobre Debian trixie com digest fixo | pacotes que a stack precisa; mantenha `python3` (servidor MCP e fixture da qualificação) e o digest fixo |
| `imagem/cargo-config.toml`, `imagem/entrada.sh` | vendor Cargo em `/deps/vendor`, `CARGO_HOME` | equivalente da stack (`pip.conf` com `--no-index`, `.npmrc` offline etc.) |
| `regras-inclusao.json` | exclusões de build Rust (`**/target/**`); `sdd/specs/**` e `sdd/project.md` com limite | exclusões de build e caches da stack (`node_modules/`, `.venv/`, `build/`…); mantenha `sdd/tasks/**`, `.git`, `.local/**`, `.env` e estado de agentes |
| `auditor/CLAUDE.md` | título "entrega do Ox"; lista de regras do projeto (`DESIGN.md`, `docs/design/`); comandos do passo 4; vendor Rust; "Proibido executar" com `scripts/` e testes do Ox que chamam `scripts/` | autoridades do projeto novo; comandos de teste offline; tudo que exige rede, Docker, credencial ou ferramenta do host entra em "Proibido executar" |
| `README.md` | descreve o Ox e a task que criou o kit | descreva o projeto; mantenha as seções de salas, qualificação e limitações |

Depois de adaptar, nesta ordem:

1. `python3 -I -m unittest discover -s tests -v` (sem Docker, sem token).
2. `bin/baixar-pacotes.sh`, com pedido explícito do mantenedor (download).
3. Token dedicado: num terminal próprio, fora de sessões de agente, `claude setup-token` e depois
   `bin/gravar-credencial.sh` **sem argumento**; o token é colado no prompt e não aparece na tela.
4. `bin/isolamento.sh` sem `--fase`. Só a bateria completa em PASS (o I-10 do auditor pode ser
   LIMITE) grava `qualificacao.json`; sem ela, `bin/auditar.sh` recusa começar.
5. Registre no `sdd/project.md` do projeto o caminho do kit (seção Auditoria independente).

### 9.4 Usar em cada task

```bash
bin/auditar.sh --task <ID> --rodada r1 --base <commit anterior à task> --pedido pedido.md \
  --ox ~/Projetos/<projeto>
bin/congelar.py --task <ID> --rodada r1 --publicar ~/Projetos/<projeto>
```

O mantenedor escreve `pedido.md` com as próprias palavras; o executor nunca prepara nem instrui o
material do auditor. A resposta do executor ao parecer, os limites de reauditoria e a regra de
commit estão no workflow copiado (seção Evidência e retomada).

## Passo 10 — Conferência do registro (terceira sessão)

Opcional. Copie `.claude/skills/codex-task-audit/` do Ox (do working tree; a versão em `HEAD` é
anterior ao kit) para `.claude/skills/` do projeto e adapte:

- `SKILL.md`: troque `tools/auditor` pelo caminho do kit, se for outro, e "Ox" pelo nome do projeto.
- `references/ox-governance.md`: a tabela por seção do registro vale como está; troque a lista de
  políticas que mais geram achados pelas do projeto e retire a seção sobre tasks anteriores a
  2026-11-23, que é histórico do Ox.
- `scripts/`: `task_inventory.py` e `diff_signals.py` usam o `sdd/tools/sddtask.py` do checkout;
  rode `python3 -I .claude/skills/codex-task-audit/scripts/test_scripts.py -v`.

Essa skill fica em `.claude/skills/`, fora do catálogo de `.codex/skills/`: o executor não a usa e
o `check-ox.py` não a confere. A sessão que a usa lê o registro e, por isso, **nunca** pode ser a
auditora da mesma task.

## Primeira task no projeto novo

A adoção é ela mesma uma task do SDD, na rota Completa (muda gates, autorização e
`AGENTS.md`):

1. `sddtask.py new --task ADOCAO-SDD-<AAAAMMDD> --route Completa --title "Adoção do SDD"`.
2. Prompt com o pedido literal do mantenedor; ACs como "os comandos do [passo 8](#passo-8--conferir-a-replicação)
   saem com 0" e "o catálogo de skills é igual a `.codex/skills/`".
3. ADR de adoção em `docs/decisions/`, com o catálogo inicial de skills, os `POL`/`RQ` do projeto e
   o que fica fora do perfil. Cite-o na constituição.
4. Specs vivas em `sdd/specs/` para as capacidades que já existem, com ACs `UNVERIFIED` até haver
   evidência.
5. Entrega normal (fase 5). A auditoria independente dessa task só é possível depois de o kit
   do projeto estar qualificado.

## Armadilhas conhecidas

Observadas no Ox até 2026-11-25:

- **Campos do fechamento.** `validate.py` lê a **primeira** ocorrência de cada campo da seção 9
  entre o fechamento original e as revisões, mas o **último** `Estado final`. Um `Pendências:`
  vazio na r1 reprova a r4. Escreva sempre um valor, mesmo que seja "as da revisão mais recente".
- **Barra vertical em célula.** Um `|` dentro de célula de tabela quebra a linha, mesmo entre
  crases. Escreva em prosa.
- **IDs de input.** `I-n` é único no registro inteiro, inclusive entre revisões; `sddtask.py
  evidence` mostra o próximo livre.
- **Item e REQ.** O `validate.py` exige que a decisão de cada item atenda a todos os REQ dos ACs
  que o item testa. Um AC que cobre dois REQ costuma precisar virar dois ACs.
- **Evidência fora do Git.** Input citado em `.local/` reprova; log citado vai em
  `sdd/tasks/<ID>/`, até 1 MiB por arquivo.
- **Ordem do fechamento.** `run-tests.py` e `check-ox.py` rodados antes da versão final do registro
  observaram outro texto; rode de novo depois da última edição.
- **Exit code.** Nunca `|| true` em gate. Confira o exit de cada etapa, não só a ausência de
  `FAIL` na saída; um "exit 0" escrito num texto não é o exit medido.
- **Token.** Nunca como argumento de comando nem colado no chat: fica no histórico do shell e na
  transcrição. Se vazar, revogue em claude.ai (Configurações → Claude Code), gere outro e grave-o
  com `gravar-credencial.sh` sem argumento.
- **Qualificação.** Qualquer mudança em `bin/`, `auditor/`, `imagem/`, `regras-inclusao.json`, na
  imagem-base, nos `.deb`, no Claude Code ou no toolchain invalida a qualificação; rode
  `bin/isolamento.sh` de novo.
- **Mesma IA dos dois lados.** O kit põe o Claude como auditor. Se o executor também for o Claude,
  a independência fica reduzida a sessões separadas do mesmo modelo, com pontos cegos em comum.
- **Custódia de leitura.** O executor roda como o mesmo usuário do sistema e nada no ambiente o
  impede de ler o kit e o `.env`; a vedação depende das instruções. A fronteira mais forte seria
  outro usuário do sistema (não implementado).
- **`scripts/` do projeto.** A sala de testes contém os efeitos, mas não há garantia mecânica de
  que o auditor não peça um script proibido: a proibição está só em `auditor/CLAUDE.md`.
- **Política na skill.** Não transporte permissões ou convenção local para uma skill;
  mantenha o método Git reutilizável e a política no SDD, com links de entrada.

## Limites deste guia

- A revisão documental de 2026-11-30 substitui os modelos de autoridades por links e roteiro.
  Os checks focados dessa revisão não repetem a adoção num projeto novo nem requalificam
  qualquer procedimento de auditoria. Os ensaios abaixo descrevem a versão anterior do guia.
- **Testado** em 2026-11-25, num repositório Git vazio no scratchpad da sessão: blocos dos passos
  1 a 6 aplicados como estão, com `PROJETO=Ensaio`, e os comandos do passo 8 com exit 0. O
  roteiro do ensaio e o log ficam em `sdd/tasks/REPLICACAO-GOVERNANCA-20261125/`.
- **Testado** em 2026-12-16, em repositório Git vazio e descartável: blocos dos passos 1 e 6 com
  `PROJETO=Replica` e exit 0, `task-local.md` usado por `sddtask.py new --route Local` e os 125
  testes de `sdd/tools/tests` com exit 0, depois de copiar do Ox `sdd/constitution.md` e
  `sdd/project.md`, que os testes leem. Os passos 2 a 5 e os comandos do passo 8 não foram repetidos
  por inteiro.
- **Não executado:** a adaptação do kit a outra stack (passo 9.3), a qualificação de um kit
  adaptado, a adaptação de `commit-governance` e da `codex-task-audit`, o carregamento dos perfis
  por `codex --strict-config` num projeto novo e o `sandbox_mode` sugerido no passo 7.
- A tabela do passo 9.3 vem da leitura dos arquivos do kit em 2026-11-25, revista em 2026-11-29
  (busca por `OX_AUDITORIA_OX`, Rust, Cargo, `application/` e `sdd/`). Linhas citadas mudam quando
  o kit muda.
- Projeto que já tenha `AGENTS.md`, `sdd/` ou `.codex/` próprios exige integração à mão; o bloco do
  passo 1 recusa sobrescrever.
