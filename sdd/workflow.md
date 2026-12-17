# Workflow do Ox

Contrato de execução do Ox (GOV-02): o que cada rota e fase entrega e quando está pronta.
O **como** técnico vem das skills. Autoridade: [constituição](constitution.md#governança-do-processo).
Permissões: POL-10, POL-11 e [operações Git e permissões](#operações-git-e-permissões).
Decisão desta forma: [ADR do SDD proporcional](decisions/sdd-proporcional.md).
**Vigência:** enquanto [project.md](project.md#fluxo-de-trabalho) indicar ativação pendente,
vale a transição da [GOV-11](constitution.md#governança-do-processo), não este texto. Núcleo de leitura
diária: da entrada até [Convergência](#convergência); as demais seções são lidas sob demanda.

## Entrada e leitura comum

Identificar o pedido, o escopo autorizado e a rota. Ler só o necessário e reaproveitar o
contexto já carregado enquanto continuar atual e suficiente; após compactação, mudança de
autoridade ou dúvida de validade, recuperar apenas o trecho afetado.

| Fonte | Quando ler |
|---|---|
| [constitution.md](constitution.md) | Políticas aplicáveis antes de qualquer ação, em toda rota |
| Este workflow | Triagem e rotas sempre; demais seções pelo assunto. Consulta não carrega as fases |
| [project.md](project.md), specs, ADRs | Escopo, estado e contratos tocados pelo pedido; nunca todos os históricos |
| Registro da task | Na retomada ou quando a rota o exige; outras tasks só com dependência concreta |
| Skills e relatórios | Pela necessidade da fase ([Skills](#skills)); detalhe só para decidir ou diagnosticar |

Antes de editar, conferir bases e mudanças existentes somente nos caminhos permitidos
(POL-05, POL-11), com status/diff delimitados por pathspec positivo. Delimitar o alcance de
toda ferramenta antes de buscar ou ler; nunca varrer tudo para filtrar depois.

| Quando precisar | Seção |
|---|---|
| Abrir ou revisar um registro | [Identificação e revisões](#identificação-e-revisões) |
| Executar ou concluir uma fase | [Fases](#fases) e [estados e conclusão](#estados-e-conclusão) |
| Repetir correções | [Convergência](#convergência) |
| Registrar, reusar ou reter evidência | [Evidência e retomada](#evidência-e-retomada) |
| Escolher checks | [Verificação](#verificação) e [qualidade por impacto](#qualidade-por-impacto) |
| Delegar ou assumir um papel | [Agentes](#agentes) e [delegação](#delegação) |

### Triagem

Feita pela raiz por risco, impacto, reversibilidade e força do oráculo ([Rotas](#rotas)).

| Situação | Quem executa |
|---|---|
| Rota Consulta | A raiz, diretamente, com fontes e limites |
| Rota Local | A raiz, no escopo autorizado, com aceite pela regra da rota |
| Rota Completa sem complexidade, coordenação entre componentes ou paralelismo real que justifique orquestrador | A raiz coordena, com o verificador em contexto novo |
| Rota Completa cuja coordenação entre componentes, complexidade ou paralelismo real justifica orquestrador, sem risco material | `ec_orquestrador_normal` |
| Rota Completa com orquestrador justificado e risco material, inclusive risco novo | `ec_orquestrador_alta` |
| Contexto independente exigido e indisponível | Concluir análise e plano; bloquear a execução dependente e registrar a retomada |

## Rotas

| | Consulta | Local | Completa |
|---|---|---|---|
| Quando | Pergunta, diagnóstico ou status, sem alterar arquivos do projeto | Mudança delimitada e reversível, consumidores conhecidos, sem necessidade de coordenação e sem risco material | Coordenação entre componentes/consumidores com execução e verificação conjunta, ou risco material, ou incerteza relevante |
| Registro | Não | Só para rastreabilidade duradoura, requisito afetado, evidência necessária ou retomada ([template](templates/task-local.md)) | Obrigatório ([template](templates/task.md)) |
| Critérios | — | ACs curtos com método e esperado | REQ, ACs, escopo e restrições no registro |
| Plano | — | Implícito ou breve | D-n e T-n proporcionais; matriz gerada por ferramenta |
| Checks | Diagnóstico autorizado, se pertinente | Rápido e controles específicos | Rápido durante a execução; Padrão na entrega; Completo quando exigido |
| Aceite | — | Oráculo objetivo suficiente, ou um verificador em contexto novo se o oráculo for subjetivo ou fraco | [Verificador](#papel-verificador) em contexto novo; [revisor visual](#papel-revisor-visual) quando houver AC visual |
| Auditoria externa | Não | Não; reclassificar se surgir gatilho | Pelos gatilhos de [auditoria](#auditoria-independente) |

Risco material afeta autorização, evidência/gates, integridade, segurança, dados persistidos,
concorrência, migração, dependências, compatibilidade pública, recuperação, governança,
fronteiras arquiteturais ou coordenação entre componentes. Tocar um arquivo relacionado não
é alterar seu contrato ou risco. Tamanho do diff não classifica; na dúvida material, usar a
Completa. Risco novo leva à Completa; se houver orquestrador justificado, ele usa o perfil alto
(`ec_orquestrador_alta`); reclassificar antes do trabalho que depende do risco, reaproveitando
contexto e evidência válidos e mantendo o orçamento já consumido.

Na Local continuam valendo as políticas aplicáveis, a atualização da spec afetada, a conferência
do pedido integral e o que RQ-01 exige registrar em trabalho visual. Correção trivial sem
registro informa critérios e resultado na resposta; não se cria arquivo só para repeti-los.
Se uma política exige registro duradouro, manter esse mínimo na fonte pertinente.

## Fases

Toda rota com alteração percorre as cinco fases; o registro, quando existe, guarda a saída
de cada uma uma única vez. Specs, matriz, logs e histórico não são copiados: uma referência
estável basta quando o conteúdo pode ser recuperado de forma autorizada. Na Local, não criar
seções para preencher `NOT APPLICABLE`.

| Fase | Saída mínima | Gate |
|---|---|---|
| 1. Entender | Pedido literal ou referência, escopo, rota, restrições e critérios observáveis | Ambiguidade que muda o resultado resolvida antes do trabalho dependente |
| 2. Especificar e planejar | Local: implícito ou breve. Completa: specs afetadas, REQ, D-n, T-n e testes | Matriz da Completa gerada e válida; estrutura válida não prova correção |
| 3. Implementar | Mudança incremental, testes pertinentes, documentação e `project.md` afetados | Trabalho preexistente preservado; verificar no momento útil, não a cada edição mecânica |
| 4. Verificar | Estado por AC, evidência, cobertura do pedido original e limites | AC obrigatório aprovado ou inaplicável com motivo; gates obrigatórios satisfeitos |
| 5. Entregar | Resultado, checks realmente executados, estado, pendências e retomada | [Regra de conclusão](#estados-e-conclusão) cumprida; commit e publicação continuam separados |

Na Completa, `python3 sdd/tools/validate.py --root . --task <ID> --matrix` deriva a matriz
`REQ → D → T → AC` do registro e falha em órfão, item sem teste ou decisão que não atende o REQ
do AC testado; o registro cita o exit, sem redigir a matriz à mão.

Toda task que cria ou altera layout tem ao menos um AC visual ligado às superfícies e estados
afetados, à regra visual aplicável e ao método de observação nativa. Impacto visual descoberto
durante a execução atualiza os critérios antes da fase 4.

### Critérios observáveis

Cada AC tem condição observável, método e esperado; avaliação qualitativa nomeia
`oráculo: <referência>`. Inspeção qualitativa com oráculo, método, esperado e limites é válida
sem pontuação artificial. Condição, oráculo, método ou esperado essencial e desconhecido vira
AC provisório `- AC-02: <condição> | PENDENTE: Q-1`, com a pergunta registrada (1 a 3 por
rodada); lacuna menor vira `SUPOSIÇÃO:` rotulada. A fase 4 nunca começa com AC pendente.

| Termo sem condição verificável | Possível condição observável |
|---|---|
| bonito, elegante, moderno, limpo | aderência a seção nomeada de `DESIGN.md`/`surfaces.md`; contraste ≥ valor; tokens usados |
| sem erros, robusto, estável | quais testes/checks, com exit 0; quais casos de erro são cobertos |
| rápido, performático, leve | operação, cenário, métrica, unidade e limite (ex.: p95 < 200 ms em N itens) |
| completo, tudo, exaustivo | lista enumerada do que entra |
| simples, intuitivo, fácil | percurso nomeado e resultado observável; passos ou cliques só se pertinentes |
| adequado, correto, bom | o oráculo que decide (teste, spec, comando) |

O validador detecta termos sintaticamente; número com unidade não prova pertinência. Não
inventar números nem impor métrica a avaliação qualitativa. Não reduzir critérios para
acomodar a implementação. AC herdado sem evidência fica `UNVERIFIED` até verificação;
exclusão só por decisão explícita de produto.

### Estados e conclusão

`APPROVED` (evidência atual suficiente), `REJECTED` (não conformidade observada), `UNVERIFIED`
(sem observação), `INCONCLUSIVE` (observação insuficiente ou conflitante) e `NOT APPLICABLE`
(motivo ligado ao escopo). Estado pendente não equivale a aceite e um check aprovado não prova
o pedido inteiro. APPROVED/REJECTED na Completa citam ao menos um input `material` e um
`oráculo`, ou `sem oráculo separado: <motivo>`.

**Regra de conclusão:** concluída somente com todo AC obrigatório APPROVED ou NOT APPLICABLE,
gates aplicáveis satisfeitos e o pedido original conferido. Caso contrário, a task é
**incompleta** (limite ou pendência reparável) ou **bloqueada** (impedimento externo), com
ACs pendentes, motivo e condição de retomada. Com auditoria obrigatória pendente, distinguir
implementação e validação internas da conclusão definitiva. No registro, a linha canônica
`Regra de conclusão: AC-01…AC-NN` delimita os ACs obrigatórios; a camada mais recente que a
declara vale, e ausência, duplicata na camada, outro formato ou intervalo que não coincida com
o primeiro e o último AC falham na validação.

## Convergência

Uma rodada é um ciclo de correção e nova avaliação dos critérios afetados, não cada comando.

| Limite inicial | Local | Completa |
|---|---:|---:|
| Rodadas de correção após a primeira verificação | 2 | 3 |
| Rodadas consecutivas sem progresso | 1 | 2 |
| Reauditorias externas | — | 2 |

Progresso é reduzir pendência, resolver causa concreta ou obter evidência decisiva para um
AC; novos logs, regras, reescritas ou critérios mais fáceis não contam. Troca de agente,
retomada de sessão ou reclassificação não reiniciam contadores; a reclassificação aplica o
orçamento da nova rota sobre o histórico conservado. O registro mantém
`- Rodadas de correção: <n>` no cabeçalho. Acima do limite, só vale uma linha
`Continuação autorizada: até <N> rodadas — <decisão do usuário>`, fora de blocos cercados e
comentários, e o validador recusa `<n>` maior que o maior `N` registrado.

Ao atingir um limite ou bloqueio externo, interromper o ciclo dependente, informar ACs
pendentes, motivo e condição de retomada e encerrar como incompleta ou bloqueada. Trabalho
independente segue só no escopo autorizado e sem contornar o limite. Continuar além do
orçamento exige decisão expressa do usuário. Evidência é preservada; risco e requisitos não
são rebaixados.

## Qualidade por impacto

Mapa de seleção de controles, não checklist. Na triagem, escolher só as dimensões impactadas
e ligá-las aos ACs ou à spec afetada; na Completa, explicitar riscos e testes; na Local, não
analisar todas. Specs, constituição, DESIGN.md e ADRs definem as metas; não inventar números
de desempenho nem requisitos de nuvem incompatíveis com POL-02.

| Dimensão | Quando e como verificar |
|---|---|
| Correção e arquitetura | Requisitos, contratos, invariantes, regressões e fronteiras dos componentes afetados |
| Segurança e privacidade | Autorizações, limites de acesso, entradas não confiáveis, segredos, dados transmitidos, dependências; casos negativos |
| Persistência e recuperação | Integridade, migração, falha parcial, cancelamento, preservação de alterações, recuperação não destrutiva |
| Concorrência e recursos | Corridas, sincronização, cancelamento, ciclo de vida, limites de memória e processos |
| Desempenho e responsividade | Benchmark reproduzível no ambiente representativo, com baseline e métrica pertinente |
| UI e acessibilidade | RQ-01, DESIGN.md, renderização nativa, foco, teclado, legibilidade, estados de erro e interação |
| Compatibilidade e distribuição | Contratos públicos, formatos, versões, plataformas, licenças, inventário e release |
| Manutenibilidade e observabilidade | Testabilidade, diagnósticos, métricas com origem e unidade (POL-09), documentação, dependências justificadas |

Nenhum scanner, cobertura numérica ou build isolado equivale a qualidade enterprise.

## Evidência e retomada

Registrar uma vez por AC: método, esperado, observado, estado, limites e referência ao
resultado efetivamente produzido, com comando e exit quando houver. Relatórios do runner são
referenciados, não transcritos.

**Identidade.** O commit só situa o histórico (GOV-05). Identificar os
inputs materiais efetivamente usados: base, conteúdo rastreado (staged e unstaged quando
material), não rastreados necessários, configuração, lockfile, toolchain, versão da ferramenta
e ambiente quando influenciam o resultado; `git diff` sozinho não basta. Não enumerar material
vedado para calcular identidade. Na Local, referência compacta à execução (por exemplo o
`results.json` do runner com `inputs_sha256`), sem tabela manual de hashes. Na Completa, a
tabela de inputs do registro é o manifesto: o escritor roda
`python3 sdd/tools/sddtask.py evidence --task <ID> --write` e depois
`--check --require-all` (exit 0). `--write` preenche só células vazias ou `<…>` e nunca renova
hash registrado; o próprio registro não é input. Input derivado registra comando e sha256 da
saída; conferir bytes não recompõe o comando, e essa limitação é declarada. No fechamento,
`sddtask.py evidence --task <ID> --close` repete a conferência completa e só grava o selo
`Evidência conferida no fechamento:` sem evidência ausente, alterada, inválida ou
indisponível; `concluída` sem selo válido falha no validador. O selo é integridade
procedimental: deriva só do registro, não prova que `--close` rodou nem autentica execução ou
evidência; antes do aceite, o verificador confere o fechamento e a validade da evidência
obrigatória.

**Reuso.** Resultado anterior vale se método, abrangência, oráculo, inputs materiais,
condições e atualidade ainda satisfazem o AC. Input alterado reabre só os ACs dependentes
(`evidence --check` lista os inputs alterados e `validate.py --task` os ACs que dependem deles,
que ficam UNVERIFIED até nova observação); dependência incerta
revalida o escopo pertinente. Nunca renovar hash fingindo nova execução; hash prova bytes, não
veracidade. Observação substituída vai, com o motivo, para uma subseção `### … (obsoletas)`.
Em task concluída, input alterado depois da entrega é retomada, não falha do validador.

| Artefato | Destino e retenção |
|---|---|
| Registro e manifesto | Git, com referências estruturadas e sem duplicar relatórios |
| Bruto ordinário, stderr, JSON e capturas intermediárias | `.local/evidence/<ID>/`, fora do Git, retenção inicial de 30 dias |
| Dumps RGBA e temporários | Só durante a execução, salvo se material ao oráculo, baseline ou investigação |
| Baselines, evidência irreproduzível, incidentes e auditorias críticas | Armazenamento durável autorizado com integridade e referência; PNG final pequeno essencial pode ficar no Git |
| Evidência de auditoria pendente ou retomada dependente (task incompleta ou bloqueada) | Fixada com `.pin` em `.local/evidence/<ID>/` até a resolução; nunca podada automaticamente; o validador exige o `.pin` |

Input em `.local/evidence/<ID>/` registra sha256; se a retenção o removeu, `evidence --check`
o declara `unavailable`, nunca aprovado. Antes do selo, isso impede a conclusão; depois de um
fechamento com selo válido, a poda de bruto descartável é retomada declarada. Orçamento inicial: 5 MiB de evidência versionada por
task (formato 2); excedente vai para armazenamento autorizado com referência, hash e motivo, ou
para `Exceção de evidência: <motivo>` no registro. Bruto retirado da árvore permanece no
histórico Git, recuperável por commit e caminho; perda histórica é declarada, nunca
reconstruída. Dados sensíveis seguem as políticas de acesso.

### Auditoria independente

Gatilhos na Completa: alteração material de governança, permissões, segurança, integridade de
evidência, gates, dados persistidos, migrações e fronteiras arquiteturais críticas. O registro
traz a classificação e o motivo. Tasks anteriores mantêm a exigência original salvo decisão
do mantenedor; auditoria pendente não é dispensada retroativamente.

- O kit e suas representações são vedados ao executor e a tudo que ele aciona, salvo a
  [exceção de commits](#commits-tags-e-publicação)
  ([POL-11](constitution.md#integridade-evidência-e-autorização)). A separação é por
  instruções, com [limites explícitos](decisions/coesao-governanca-separacao-instrucoes.md),
  sem lançador ou wrapper; isso não prova bloqueio técnico (POL-10).
- O executor não prepara, não seleciona e não instrui o material do auditor; quem monta o
  pacote é o mantenedor. O parecer chega como cópia em `sdd/tasks/<ID>.review.md`, que o
  executor não altera.
- O executor responde numa revisão `rN`, uma linha por correção `C<n>`: **ACEITA** (correção
  mínima e o teste que falharia sem ela) ou **CONTESTADA** (evidência técnica). A contestação
  é decidida pelo usuário. O limite de reauditorias está em [Convergência](#convergência).

## Verificação

Perfis do runner existente ([scripts/README.md](../scripts/README.md)); perfil Completo não
é sinônimo de rota Completa.

| Perfil | Uso | Comando |
|---|---|---|
| Rápido | Feedback incremental e Local | `./scripts/automate.sh run --profile quick` |
| Padrão | Entrega da Completa e CI autorizado | `./scripts/automate.sh run --profile standard` |
| Completo | Marcos, releases e auditoria ampla, só pelo mantenedor | [Verificação completa](#verificação-completa) |

O Rápido seleciona os checks das superfícies alteradas (status Git limitado às raízes
permitidas), sem Docker; documentação não dispara Rust. O Padrão acrescenta as superfícies
pertinentes por completo e os controles de segurança e dependências, menos os exclusivos do
Completo. `plan` em vez de `run` mostra a seleção sem executar; `--surface` amplia
explicitamente e `--reuse-from <results.json>` marca `reused` o check aprovado cujo
`inputs_sha256` (bytes de toda a árvore permitida, runner inteiro e versões de ferramenta) não mudou, dentro
da idade máxima do catálogo; checks com base de vulnerabilidades ou toolbox nunca são
reusados. A saída traz uma linha por check (estado, duração, referência);
falha, truncamento, indisponibilidade e erro de parser aparecem explícitos e
`product_acceptance` é sempre `false`.

Executar checks no momento útil, sem repetir mecanicamente o Rápido no Padrão. Check
obrigatório indisponível é lacuna ou bloqueio registrado, e o AC dependente não é aprovado;
nada de instalação, rede, Docker ou ampliação automática de permissões.

Checks de governança: quando a task altera `AGENTS.md`, `sdd/`, `.codex/` ou skills,
inspecionar antes o alcance dos comandos. `check-ox.py` e a suíte de governança sem
`--group fast` enumeram o repositório inteiro e só cabem se esse alcance for permitido; caso
contrário, usar o caminho focado: `validate.py --root . --task <ID>`, testes selecionados e
inspeções delimitadas. Registrar comandos, exits, motivo, caminhos cobertos, exclusões, limites
e ACs ligados; lacuna vira pendência. Não presumir que filtro de saída ou opção chamada `fast`
restringe acessos. Falha de gate aplicável impede a conclusão; o caminho focado não é dispensa
silenciosa nem verificação completa.

## Verificação completa

Somente com autorização explícita, o mantenedor executa da raiz do Ox exatamente:

```bash
TOOLBOX_BIN="$SHARED_TOOLBOX_BIN" \
TOOLBOX_SELINUX_LABEL=shared \
CARGO_HOME="$PWD/.cache/ox/cargo-home" \
  ./scripts/automate.sh run --scope complete
```

`SHARED_TOOLBOX_BIN` é o caminho absoluto do executável do Shared Toolbox na máquina do
mantenedor; não presumir `toolbox` no PATH. O Toolbox usa Docker, indisponível no sandbox do
Codex; o mantenedor executa no checkout canônico, com `tools/auditor` fora das raízes
varridas. `--scope complete` equivale a `--profile complete`. Autorização para testes focados
não autoriza esta execução.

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
  auditoria independente, se os [gatilhos](#auditoria-independente) a exigirem, ou da regra
  de conclusão cumprida, se não exigirem; em ambos os casos, decisão registrada do usuário a
  substitui. Aceite SDD e validações mantêm seus estados reais; commit não prova
  funcionamento do produto.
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

### Automação antes do commit

Padrão aprovado pelo mantenedor: não executar `automate.sh` antes de commits e não perguntar.
O commit cita os checks já registrados na task, sem alegar aprovação que eles não deram. Se o
próprio pedido de commit solicitar a verificação integral, encaminhar ao mantenedor a
[receita completa](#verificação-completa), conferir pré-requisitos em
[scripts/README.md](../scripts/README.md) e aguardar o resultado; o Codex não a aciona.
Exigir exit 0 sem erro, finding ou check falho/bloqueado; falha, interrupção ou execução
incompleta bloqueia todos os commits desse pedido, sem reduzir o escopo silenciosamente.
A automação observa o working tree, não o índice: ao atribuir resultado a commit parcial,
conferir bytes staged contra os inputs observados ou declarar a lacuna. Este padrão não
amplia autorização nem dispensa conferência de escopo, conflitos, segredos ou aceite.

## Identificação e revisões

`<ID>` = `<TEMA>-<AAAAMMDD>` em maiúsculas, ex.: `IDE-SHELL-20261123`; sufixo `-2`, `-3` se
repetir no mesmo dia. Correção do usuário sobre o **mesmo escopo** é revisão `r2`, `r3` no
mesmo arquivo; escopo novo é task nova que cita a anterior.
`python3 sdd/tools/sddtask.py new --task <ID> --route <Local|Completa> --title "<título>"` cria
o registro (formato 2) a partir do template da rota e nunca sobrescreve um existente.
Registros de formato 1 (nove etapas) continuam válidos e não são reescritos.

Após a entrega, correções entram ao final como `## Revisão rN — <data>`, com uma linha
`Motivo:` e as seções afetadas como subseções `### <n>. <nome>`; por ID vale a revisão mais
recente. IDs `I-n` são únicos no registro inteiro. Blocos cercados e comentários HTML não
contam como estrutura. Um só escritor por registro: a raiz, ou o orquestrador quando houver.

## Skills

Catálogo único (GOV-04), com as skills em `.codex/skills/<nome>/SKILL.md`. Uma skill primária
por assunto; auxiliares só para questão distinta, sem carregamento recursivo. Skill
indisponível é lacuna registrada e o AC dependente fica UNVERIFIED.

| Skill | Fase | Usar quando |
|---|---|---|
| `prompt` | 1 | Formalizar pedido da Completa ou criar/revisar prompt; Local e Consulta não exigem |
| `domain-modeling` | 2 | Regras de negócio, linguagem, invariantes ou estados de significado incerto; não mapeamento mecânico |
| `software-architecture` | 2 | Escolher fronteiras, ownership e integrações ou mudar estrutura; não interface local sem questão estrutural |
| `software-design` | 2 | Responsabilidades, coesão, acoplamento, interfaces e refatoração local; não cosmética isolada |
| `database-engineering` | 2 | Persistência, esquema, transações, consultas ou migração com consequência de dados |
| `software-evolution` | 2 | Substituição relevante, compatibilidade, coexistência ou migração de contrato/dados; não toda alteração de dependência |
| `software-delivery` | 2, 3 | Build, verificação de entrega, empacotamento, pipeline e release; não edição comum |
| `software-testing` | 2, 3, 4 | Estratégia, oráculos, casos de regressão ou suíte fraca/flaky; não toda edição |
| `rust` | 2, 3 | Implementar, refatorar, depurar ou revisar Rust e suas APIs |
| `iced-engineering` | 2, 3 | Estado, mensagens, tasks, subscriptions e widgets específicos de Iced |
| `design-review` | 2, 4 | Jornadas, comportamento, hierarquia e usabilidade ou comunicação de decisão visual; não design backend |
| `design-system` | 2, 3 | Tokens, componentes reutilizáveis, direção visual e composição entre telas; não cosmética isolada |
| `application-security` | 2, 3, 4 | Decisão concreta sobre fronteiras de segurança, permissões, identidade, dados não confiáveis ou configuração |
| `api-testing` | 2, 4 | Garantias testáveis de contrato, autorização, compatibilidade e efeitos de fronteira; não cálculo interno |
| `performance-engineering` | 2, 4 | Objetivo explícito ou evidência de gargalo, com workload e medição; não otimização especulativa |
| `reliability-engineering` | 2 | Contenção, retry/recursos limitados, degradação ou recuperação sob falha; não erro comum |
| `observability-and-diagnostics` | 2, 3 | Investigação operacional ou instrumentação com questão diagnóstica; não mero logging |
| `distributed-systems` | 2 | Garantias entre processos/stores que falham independentemente: consistência, ordem, replicação ou recuperação |
| `plugin-protocol-engineering` | 2, 3 | Protocolo versionado host-plugin, negociação ou fronteira de falha; não cliente de SDK inalterado |
| `agent-runtime-engineering` | 2, 3 | Supervisão CLI, sessões, ordem de eventos, cancelamento e recuperação; não prompt ou qualidade sem efeito de processo |
| `autonomous-verification-engineering` | 2, 3 | Gates de aceite autônomo ligados a inputs e oráculos independentes; não teste unitário comum |
| `workspace-integrity-engineering` | 2, 3 | Escrita concorrente, watchers ou worktrees com precondições e recuperação; não migração de esquema comum |
| `code-context-engineering` | 2, 3 | Indexação/recuperação incremental de código com snapshots, símbolos e invalidação; não RAG genérico |
| `code-knowledge-graph-engineering` | 2, 3 | Semântica tipada de relações de código, evidências, invalidação e impacto; não mera similaridade |
| `tool-output-engineering` | 2, 3 | Transformar saída CLI preservando bruto, exit, falhas e perdas; não reescrita destrutiva de logs |
| `agent-usage-accounting` | 2, 3 | Uso, cache e custo entre sessões com proveniência e idempotência; não CPU genérica nem progresso |
| `ai-engineering` | 2, 3 | Implementar/avaliar aplicação de modelos, RAG, agentes e inferência; não prompt isolado nem software determinístico |
| `engineering-productivity` | 2, 4 | Avaliar ferramentas, experiência e fluxo de engenharia com critérios/evidências; não profiling nem ranking individual |
| `technical-documentation` | 3 | Tutoriais, how-to, referência e explicação técnica de fonte conferida; não comentário rotineiro ou ADR isolado |
| `readme-lifecycle-engineering` | 3 | Entrada README, onboarding executável, navegação e drift; não toda documentação técnica |
| `commit-governance` | fora do fluxo | Pedido explícito de criar, organizar, verificar ou inspecionar commits/tags; publicação só autorizada |

Fora do perfil: `gleam`, `kotlin` e `postgresql` não são instaladas. Registro de skills na
Completa: GOV-04.

## Agentes

Perfis em `.codex/config.toml` (raiz) e `.codex/agents/ec_*.toml`, separados do Agent Runtime do
produto e carregados por sessão nova `codex --strict-config`. A sessão roda no checkout e não acessa
`tools/auditor`, salvo para criar commits pedidos pelo usuário (POL-11). Modelo e esforço vivem só
nos TOML; cada perfil aponta para o seu papel abaixo. Separar planejador, implementador e
orquestrador só quando especialização, paralelismo ou coordenação compensarem.

| Papel | Perfil | Alternativa e quando |
|---|---|---|
| Raiz (controlador) | sessão raiz | — |
| Orquestrador | `ec_orquestrador_normal` | `ec_orquestrador_alta` ([Triagem](#triagem)) |
| Planejador | `ec_planejador` | — |
| Implementador | `ec_implementador` | `ec_implementador_extra_alto` ([Papel implementador](#papel-implementador)) |
| Verificador | `ec_verificador` | — |
| Revisor visual | Subagente com separação por instruções ([papel](#papel-revisor-visual)) | Contexto novo sem histórico e somente insumos visuais permitidos |

### Delegação

- Vagas: a raiz mais `max_concurrent_threads_per_session` de `.codex/config.toml`, contando o
  orquestrador; limite menor do host prevalece. Com 1 vaga, implementar e verificar em sequência,
  cada um em contexto novo.
- Delegação de planejamento ou execução recebe por escrito o ID, pedido e permissões, itens
  `T-n`, arquivos atribuídos, critérios, fatos, hipóteses e resultado esperado. Verificador e
  revisor visual recebem só o pacote do seu papel, em contexto novo sem histórico da execução.
- Paralelizar só itens com escrita disjunta. Especialistas não subdelegam. O mesmo perfil não
  torna independente um contexto que implementou. Não finalizar com trabalho delegado ativo.

### Coordenação da validação

A raiz ou o orquestrador prepara cada rodada conforme o [papel verificador](#papel-verificador),
sem enviar o registro integral, e qualifica o mecanismo real de contexto novo e a informação
efetivamente recebida. Contexto herdado, metadados de equipe, mensagens, configuração e
instruções automáticas também podem revelar a execução; declarar contexto novo não prova
isolamento. Registrar mecanismo, insumos e limites reais como input de `configuração` da
rodada. Contato indevido interrompe a validação dependente até nova rodada qualificada.

Na CLI, iniciar `codex exec` em diretório separado, fora do checkout, com cópia somente dos
arquivos autorizados; sessão efêmera, sem retomada, sem configuração de usuário ou de projeto,
sem agentes, apps, plugins, hooks, memória ou busca web, com ferramentas nativas em somente
leitura e modelo/esforço lidos do perfil de validação. O recorte do papel, pedido, critérios,
escopo e destino opaco seguem pela entrada padrão. A
[qualificação de referência](tasks/VALIDACAO-CODEX-20261203.md#8-validação) registra versão e
opções observadas; requalificar se a versão ou o ambiente mudar.

O canal de retorno é opaco e não expõe nomes, perfis ou autoria. Rejeição, requisito omitido,
lacuna, conflito, evidência ausente ou desatualizada e falha de contexto impedem a entrega e
voltam à análise: confrontar o achado com o pedido, ajustar critérios sem reduzir a exigência
original, reavaliar a rota, corrigir, testar e validar de novo em contexto novo, dentro dos
limites de [Convergência](#convergência). Impedimento concreto de ambiente, acesso ou
dependência interrompe só o trabalho dependente, com estado, ACs afetados e retomada.

### Papel orquestrador

Quando a triagem o justifica, recebe a coordenação das fases 2–5 até aceite ou bloqueio: atribui itens e arquivos,
integra os retornos, grava o registro, reavalia a rota e escolhe o perfil do implementador. Não
cria outro orquestrador nem simula troca de modelo; para trocar de perfil (ex.: risco material
novo no perfil normal), devolve à raiz um resumo de continuidade.

### Papel planejador

Fase 2: lê autoridades, contratos, consumidores e as skills do assunto; devolve REQ, decisões
com alternativas, itens com donos, dependências e testes, e o resultado da matriz. Não edita
código nem decide política nova.

### Papel implementador

Fase 3: edita só os arquivos atribuídos (POL-05) e devolve arquivos, comandos, exits e
pendências. Não altera critérios nem evidência. Item que exige esforço extra alto volta com a
evidência da dificuldade e um resumo de continuidade; o orquestrador usa o perfil extra alto só
no item cuja dificuldade registrou.

### Papel verificador

Agente Codex de observação e aceite técnico, sempre em contexto novo por rodada: obrigatório
na Completa e, na Local, quando o oráculo é subjetivo ou fraco ou a revisão independente é
necessária. Na Local de baixo risco, oráculo determinístico pertinente sustenta o aceite sem
segundo agente, depois de conferido o pedido original; quem implementou nunca aprova por
autodeclaração. A entrada é este contrato e o pacote abaixo.

- Recebe: pedido original e esclarecimentos com origem; ACs e contratos vigentes; regras
  pertinentes recortadas; material atual; oráculos e configuração; resultados brutos ou
  estruturados pertinentes; caminhos e ferramentas delimitados; destino opaco; limites de
  contexto e acesso. Testes existentes podem ser material de exame crítico.
- Não recebe: conclusão persuasiva de quem implementou, planos narrativos, itens `T-n`,
  pareceres, histórico irrelevante, identidades ou autoria. Se o pedido trata de governança de
  agentes, nomes genéricos de perfis podem constar só como objeto julgado. Material com
  informação excluída é recortado antes do envio; impossibilidade de avaliar com o pacote
  permitido impede o aceite.

Mapear cada parte do pedido aos critérios e à observação; requisito omitido nos ACs é achado
que impede aceite. Pode obter informação técnica adicional dentro do alcance permitido e faz
observações próprias quando falta evidência ou o oráculo exige independência, sem repetir a
suíte mecanicamente. Não edita implementação, critérios, entradas do gate nem registro e não
subdelega. Devolve a matriz pedido → critério → observação com estado por AC, achados,
observado e esperado, método, inputs com papel, comandos e exits, cobertura e lacunas. Falta de
ferramenta, permissão ou teste não vira aprovação. Contexto novo é separação por instruções,
sem promessa de sandbox (POL-10); contato incidental interrompe a observação dependente, é
comunicado só como limite e exige nova rodada, sem explorar nem reproduzir o conteúdo.

### Papel revisor visual

Separado do verificador na Completa com AC visual; fora disso, o verificador em contexto novo
combina a avaliação técnica e a visual. Julga o resultado renderizado nativo com a skill
`design-review`; screenshot isolado não comprova comportamento. RQ-01 continua exigindo
registrar fonte, versão, superfícies e adaptações.

Antes da delegação, registrar protocolo de separação, insumos e limites reais (POL-10). O
revisor não acessa checkout, código, diffs, decisões ou histórico por arquivos, ferramentas,
rede, pontes ou mensagens. Recebe somente: objetivo visual, ACs, superfícies e estados, regras
do SDD, [DESIGN.md](../DESIGN.md), [surfaces](../docs/design/surfaces.md) e, ao integrar
fontes fornecidas, [reference coverage](../docs/design/reference-coverage.md), com origem e
versão; capturas ou registros nativos atuais com estado, tamanho lógico, escala e tema; e,
quando necessário, navegação na instância com fixtures e alcance delimitado, sem editor,
terminal ou diálogos de arquivo. Cada captura sustenta só os critérios nela observáveis.

O parecer devolve por AC método, inputs, cobertura e limites, regra citada, observado e estado;
cada achado traz superfície/estado, evidência, impacto e severidade.

| Severidade | Impacto observado |
|---|---|
| Crítica | Impede concluir a tarefa principal ou oculta informação essencial para uma decisão |
| Alta | Compromete uma ação essencial ou a leitura de informação necessária, com recuperação restrita |
| Média | Prejudica leitura, hierarquia ou operação de uma parte do fluxo, com recuperação disponível |
| Baixa | Defeito localizado com impacto limitado no fluxo |

Falha média ou superior, ou não conformidade com regra obrigatória, produz `REJECTED` no AC
afetado e volta pela [coordenação da validação](#coordenação-da-validação). Após correção, nova
evidência renderizada segue ao mesmo tipo de revisão, preservando a observação anterior.
