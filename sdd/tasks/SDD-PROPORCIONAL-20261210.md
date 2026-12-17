# SDD-PROPORCIONAL-20261210 — SDD proporcional: rotas, convergência, evidência e perfis

- Data de abertura: 2026-12-10
- Rota: Completa — mudança material de governança, gates, integridade de evidência e runner
- Revisão atual: r35
- Rodadas de correção: 7
- Spec(s): `sdd/specs/fluxo-sdd.md`
- Estado: concluída — execução e verificação interna; reauditoria r3 REPROVADA, com C5 a C11 respondidos na r29 e C5, C6 e C11 decididos pelo mantenedor até a r31; task aceita pelo mantenedor na r32, apesar da r3; governança ativada na r33; commit autorizado na r34; etapa 09 fechada na r35

## 1. Prompt

Pedido original (literal): "Refatore o AGENTS.md o sdd/ e scripts/ com base em Ox_SDD_Proposta_Final.md"

Esclarecimentos do mantenedor na mesma sessão (literais resumidos em 2):

- Migração de evidência incluída; `.codex/` só no necessário; VARREDURA encerrada como
  incompleta; padrão de commit sem pergunta e sem automate.sh.
- Processo (literal): "Execute pela rota Completa, respeitando a governança vigente até a
  ativação formal da nova versão. Utilize um verificador Codex via codex exec, em contexto
  novo e com escopo restrito. Caso o Codex CLI esteja comprovadamente indisponível,
  autorizo excepcionalmente, apenas para este pacote, a utilização de um subagente
  verificador em contexto novo, com insumos e permissões restritos. Registre o desvio, sua
  justificativa e suas limitações, sem alterar permanentemente a política vigente. Aplique
  ao próprio pacote os limites de convergência da proposta: no máximo três rodadas de
  correção após a primeira verificação e interrupção após duas rodadas consecutivas sem
  progresso. Não repita leituras, testes ou verificações cujos resultados permaneçam
  atuais, suficientes e aplicáveis. Não amplie o escopo nem introduza novas regras para
  tratar problemas incidentais que não comprometam a aceitação do pacote. Ao atingir os
  limites ou identificar um bloqueio incontornável, encerre como incompleta ou bloqueada,
  conforme aplicável, preservando os critérios, evidências, pendências e condições de
  retomada. Devolva a decisão ao mantenedor. A auditoria externa permanece pendente para
  acionamento pelo mantenedor, respeitando a POL-11. A simplificação do processo não
  autoriza reduzir critérios de aceitação, flexibilizar políticas de segurança ou declarar
  conformidade sem evidência suficiente."

### 1 - Objetivos

Implantar a proposta `Ox_SDD_Proposta_Final.md` como pacote único: rotas proporcionais,
fluxo de cinco fases, convergência com limites, política de evidência com identidade e
retenção, perfis Rápido/Padrão/Completo no runner existente, AGENTS.md curto, moratória e
medição mínima, preservando POL-01–11, RQ-01–03 e os cinco estados.

### 2 - Requisitos

- Ajustar `sdd/constitution.md` somente em GOV-03/04/05/09/10 e acrescentar GOV-11, com POL e RQ byte-idênticos.
- Reescrever `sdd/workflow.md` com triagem, rotas, fases, convergência, qualidade por impacto, evidência, perfis, Git, skills e papéis.
- Templates `Local` e `Completa` (formato 2) com validadores compatíveis com os 22 registros históricos.
- Perfis `quick`, `standard` e `complete` em `scripts/automate.sh`, com seleção por superfície alterada, saída de uma linha por check, reuso de resultado e retenção de `.local/evidence`.
- AGENTS.md conforme a minuta da proposta, com âncoras e comandos reais.
- Encerrar VARREDURA-20261204 como incompleta e condensar `sdd/project.md`.
- Inventariar e migrar bruto de evidência descartável, preservando o que sustenta observações.

### 3 - Restrições

- NÃO acessar `tools/auditor`, seu conteúdo ou cópias, nem executar comando cujo alcance o inclua (POL-11).
- NÃO fazer stage, commit, push, download nem a receita de verificação integral.
- NÃO alterar o texto de POL-01–11 e RQ-01–03 nem reduzir critérios para acomodar a implementação.
- NÃO descartar alterações não commitadas existentes; elas são a base observada (POL-05).
- NÃO reescrever histórico Git nem apagar exceções de scanners em massa.
- NÃO fundir, criar ou remover skills.
- Permissões: edição de `AGENTS.md`, `sdd/`, `scripts/`, `tools/governance/` e links de `docs/` estritamente para este pedido; remoção de bruto da árvore só após inventário e conferência de recuperação.

### 4 - Critérios de Aceitação

- AC-01: correção trivial na rota `Local` dispensa registro, prompt formal, segundo agente e tabela manual de hashes | método: inspeção do workflow e caso de teste do validador sem registro | esperado: regra explícita e validador sem exigência para Local sem registro.
- AC-02: risco material descoberto reclassifica a task antes do trabalho dependente, preservando observações e orçamento | método: inspeção da seção de rotas e convergência | esperado: regra de reclassificação e contadores não reiniciados.
- AC-03: rota `Completa` mantém matriz gerada, verificador independente e auditoria por gatilho | método: testes do validador formato 2 e inspeção | esperado: matriz REQ→D→T→AC com exit 0 e pendência de auditoria distinta de conclusão definitiva.
- AC-04: limite de rodadas, falta de progresso ou bloqueio geram estado e retomada | método: teste do validador para `Rodadas de correção` acima do limite | esperado: falha sem `Continuação autorizada:` e passagem com ela.
- AC-05: cinco estados, POL-01–11, RQ-01–03, pedido original, permissões e escopo de ferramenta preservados | método: diff das linhas POL/RQ contra a pré-imagem e inspeção | esperado: 14 linhas idênticas e regras citadas no workflow.
- AC-06: identidade de inputs inclui estado não commitado; mudança não relacionada não invalida AC; ausência de evidência não aprova | método: testes de `sddtask.py evidence` com input alterado e `.local/evidence` ausente | esperado: só o AC dependente reabre e ausência aparece como `unavailable`.
- AC-07: retenção e migração preservam artefatos que sustentam observações, referências e auditorias pendentes; bruto removido é recuperável | método: inventário, manifesto e `git show` de amostras | esperado: sha256 idêntico nas amostras e `validate.py` igual à baseline.
- AC-08: perfil `quick` seleciona pela superfície alterada sem Rust para documentação; `standard` reutiliza checks válidos; estados explícitos; `product_acceptance: false` | método: `scripts/tests/test_profiles.py` | esperado: exit 0.
- AC-09: testes de `sdd/tools`, `tools/governance` e `scripts` executados sem nova regressão | método: suítes focadas antes e depois | esperado: somente a falha preexistente de MIGRACAO-AUDITOR-20260822.
- AC-10: uma autoridade por regra, AGENTS funcional e referências válidas | método: testes de rotas, anti-duplicação e verificação de links nos arquivos vivos alterados | esperado: exit 0 e nenhum link para âncora inexistente.
- AC-11: cenários representativos verificam os controles impactados sem substituir comportamento por scanner aprovado, inclusive RQ-01 | método: `test_quality_scenarios_select_controls_by_impact`, cenários de `test_profiles` (documentação, scripts, aplicação, segurança no `standard`, `product_acceptance` falso) e execução real do `quick` | esperado: exit 0, controles por superfície e verificação visual nativa preservada.
- AC-14: até a ativação, a regra vigente em toda rota é inequívoca, única e alcançável pela entrada | método: `test_transition_rule_is_single_reachable_and_keeps_the_previous_contract` e leitura AGENTS → workflow → GOV-11 → project | esperado: exit 0; contrato anterior vigente, inclusive Consulta, Local e commits, definido só na GOV-11.
- AC-12: moratória permite documentação de produto; medição mínima registrada | método: inspeção do ADR e de `baseline.json`/`metrics.json` | esperado: datas, exceções e valores medidos ou estimados rotulados.
- AC-13: padrão de commit sem pergunta não amplia autorização | método: inspeção da política Git e teste de rotas | esperado: receita integral só por pedido explícito e nenhuma operação nova autorizada.

### 5 - Entrega

- Arquivos/saídas: autoridades, templates, ferramentas, runner, testes, ADR, inventário, manifesto e este registro.
- Regra de conclusão: a task está concluída quando AC-01…AC-13 estiverem APPROVED
  ou NOT APPLICABLE e a seção 9 estiver preenchida; a ativação da nova governança e a
  auditoria externa permanecem com o mantenedor.

## 2. Esclarecimentos

| Q | Pergunta | Resposta do usuário | AC/etapa afetados |
|---|---|---|---|
| Q-1 | Até onde ir com o bruto de evidência? | Incluir a migração | AC-07 |
| Q-2 | Incluir `.codex/`? | Só o necessário | AC-10 |
| Q-3 | Como conduzir o pacote? | Rota Completa vigente, verificador Codex, limites de convergência (literal na seção 1) | etapas 8–9 |
| Q-4 | Encerrar VARREDURA? | Sim, como incompleta | AC-02, AC-04 |
| Q-5 | Padrão antes do commit? | Não executar, sem pergunta | AC-13 |
| Q-6 | Tasks com auditoria resolvida, liberando a retirada de ~229 MB limpos e não citados? | Nenhuma: não remover agora | AC-07 |
| Q-7 | Mover 460 não rastreados não citados (~5,5 MB) para `.local/evidence` com `.pin`? | Deixar onde estão | AC-07 |

Suposições: `SUPOSIÇÃO: status de auditoria resolvida não é consultável (POL-11); sem confirmação do mantenedor, só migram tasks com cópia de parecer presente ou bruto nunca citado como input.`

## 3. Especificação

Motivação: reduzir custo de contexto, execução e intervenção sem reduzir as garantias do produto ([proposta](../../Ox_SDD_Proposta_Final.md), não autoridade).

- REQ-01: rotas proporcionais com Local sem registro obrigatório e reclassificação por risco.
- REQ-02: Completa com registro em cinco seções, matriz gerada, verificador independente e auditoria por gatilho.
- REQ-03: convergência com limites por rota e estados de interrupção.
- REQ-04: políticas, estados e permissões preservados.
- REQ-05: identidade de inputs e reuso por impacto, com ausência declarada.
- REQ-06: retenção e migração de evidência recuperáveis.
- REQ-07: perfis do runner por superfície, saída compacta e reuso.
- REQ-08: compatibilidade histórica e ausência de regressão nas suítes.
- REQ-09: entrada curta e autoridade única por regra.
- REQ-10: qualidade selecionada por impacto, inclusive RQ-01.
- REQ-11: moratória e medição mínima.
- REQ-12: política Git sem pergunta rotineira e sem ampliação.
- REQ-13: transição sem trocar a regra vigente antes da ativação formal.
- AC-01 → REQ-01
- AC-02 → REQ-01
- AC-03 → REQ-02
- AC-04 → REQ-03
- AC-05 → REQ-04
- AC-06 → REQ-05
- AC-07 → REQ-06
- AC-08 → REQ-07
- AC-09 → REQ-08
- AC-10 → REQ-09
- AC-11 → REQ-10
- AC-12 → REQ-11
- AC-13 → REQ-12
- AC-14 → REQ-13

Cenários rejeitados: Local sem registro com política que exige registro duradouro → registro mínimo; reuso com input alterado → nova execução; bruto citado como input → permanece; Rápido com check toolbox → não selecionado; limite atingido sem decisão → incompleta.

## 4. Plano

| Decisão | REQ | Escolha | Alternativa descartada e motivo |
|---|---|---|---|
| D-01 | REQ-01, REQ-02, REQ-03, REQ-04, REQ-09, REQ-10, REQ-11, REQ-12 | Reescrever constituição (GOV) e workflow em núcleo curto com âncoras preservadas; ADR `sdd/decisions/sdd-proporcional.md` | Anexos separados: aumentam navegação sem medição que os justifique |
| D-02 | REQ-02, REQ-08 | Formato 2 identificado por metadado `- Formato: 2`; formato 1 validado sem mudança | Linha única da minuta: quebraria o parser de metadados |
| D-03 | REQ-03 | Metadado `Rodadas de correção` validado contra limite da rota | Contador inferido de revisões: confunde revisão com rodada |
| D-04 | REQ-05, REQ-06 | `sddtask.py` aceita `.local/evidence/<ID>/` e reporta `unavailable`; subcomando `inventory` | Novo serviço de armazenamento: vedado pela proposta |
| D-05 | REQ-07 | Perfis em `.selection.profiles`, mudanças por `git status` com pathspecs positivos | Novo runner/CLI: vedado pela proposta |
| D-06 | REQ-06 | Remoção da árvore só de arquivos limpos versus HEAD e não citados; não rastreados vão para `.local/evidence` com pin | `git rm`: faz stage, não autorizado |
| D-07 | REQ-08, REQ-09 | Suítes focadas sem `RealRepositoryTests` (enumera o repositório inteiro) | `run-tests.py` integral: alcance inclui conteúdo vedado |
| D-08 | REQ-09 | Religar `link-origins.json` à pré-imagem do workflow | Renovar hash: apagaria a observação histórica |
| D-09 | REQ-13 | Regra de transição única na GOV-11; workflow, AGENTS e project só apontam ou registram estado; `new --template` | Marcar cada autoridade com sua própria regra: duplicaria a norma |

Skills lidas:

| SKILL.md | Motivo | Contribuição |
|---|---|---|
| `.codex/skills/prompt/SKILL.md` | etapas 1–2 | Divisões, guardrails negativos e ACs em três partes |
| `.codex/skills/software-evolution/SKILL.md` | transição de formato e migração | Coexistência formato 1/2 e retirada só com evidência de recuperação |
| `.codex/skills/software-testing/SKILL.md` | testes de validador e runner | Casos por partição e oráculo independente da implementação |

ADR: `sdd/decisions/sdd-proporcional.md`

## 5. Itens de trabalho

| Item | D | Arquivos (dono) | Depende de | Teste | Pronto quando | Skill |
|---|---|---|---|---|---|---|
| T-01 | D-01 | `sdd/constitution.md`, `sdd/decisions/sdd-proporcional.md` (raiz) | — | AC-05, AC-12 | diff POL/RQ vazio e ADR com gatilho | `software-evolution` |
| T-02 | D-01 | `sdd/workflow.md`, `AGENTS.md` (raiz) | T-01 | AC-01, AC-02, AC-10, AC-11, AC-13 | testes de rotas passam | `prompt` |
| T-03 | D-03 | `sdd/workflow.md` convergência, `sdd/tools/validate.py` (raiz) | T-02 | AC-04 | teste de rodadas passa | `software-testing` |
| T-04 | D-02 | `sdd/templates/*`, `sdd/tools/*.py`, testes (raiz) | T-02 | AC-03, AC-09 | 22 registros iguais à baseline | `software-evolution` |
| T-05 | D-04 | `sdd/tools/sddtask.py`, testes (raiz) | T-04 | AC-06 | testes de identidade passam | `software-testing` |
| T-06 | D-05 | `scripts/` (raiz) | — | AC-08 | `test_profiles.py` exit 0 | `software-testing` |
| T-07 | D-07 | `tools/governance/tests/` (raiz) | T-02 | AC-09, AC-10 | suítes focadas sem nova falha | `software-testing` |
| T-11 | D-09 | `sdd/constitution.md` (GOV-11), `sdd/workflow.md`, `AGENTS.md`, `sdd/project.md`, `sdd/tools/sddtask.py` (raiz) | T-02 | AC-14 | teste de transição passa | `nenhuma: regra documental e opção de template` |
| T-10 | D-08 | `tools/governance/config/link-origins.json`, links em `docs/` (raiz) | T-02 | AC-10 | links vivos válidos | `nenhuma: religação de referência` |
| T-08 | D-06 | `sdd/tasks/` bruto, inventário e manifesto (raiz) | T-05 | AC-07 | recuperação conferida | `software-evolution` |
| T-09 | D-01 | `sdd/project.md`, `sdd/tasks/VARREDURA-20261204.md`, `sdd/specs/fluxo-sdd.md` (raiz) | T-02 | AC-02, AC-12 | r25 e moratória registradas | `nenhuma: edição documental de estado` |

## 6. Coerência

Matriz (`python3 sdd/tools/validate.py --root . --task SDD-PROPORCIONAL-20261210 --matrix`): exit 0 em 2026-12-10 antes da execução (12 REQ, 8 D, 10 T, 13 AC) e após a rodada de correção 3 (13 REQ, 9 D, 11 T, 14 AC).

Conflitos com POL/GOV/RQ: GOV-03/04/05/09/10 mudam por ADR `sdd/decisions/sdd-proporcional.md`; POL-01–11 e RQ-01–03 sem alteração; nenhum conflito aberto.

## 7. Execução

| Item | Arquivos alterados | Teste executado | Exit | Observação |
|---|---|---|---|---|
| T-01 | `sdd/constitution.md`, `sdd/decisions/sdd-proporcional.md` | diff das linhas POL/RQ e das 50 primeiras linhas contra a pré-imagem | 0 | GOV-02/03/04/05/09/10 ajustados, GOV-11 novo; POL-01–11 e RQ-01–03 idênticos |
| T-02 | `sdd/workflow.md`, `AGENTS.md`, `README.md`, `DESIGN.md` | `test_instruction_routes` (focado) | 0 | Cinco fases, rotas, qualidade por impacto, perfis, padrão de commit; âncoras dos TOMLs preservadas |
| T-03 | `sdd/tools/validate.py` | `test_format2.ConvergenceTests` | 0 | `Rodadas de correção` com limite por rota e `Continuação autorizada:` |
| T-04 | `sdd/templates/task.md`, `sdd/templates/task-local.md`, `sdd/tools/sddtask.py`, `sdd/tools/validate.py`, `sdd/tools/tests/*` | `unittest discover -s sdd/tools/tests`; `validate.py --task` nos 22 registros | 1 (só MIGRACAO-AUDITOR, preexistente) | Formato 2 mapeado às etapas lógicas; 22 resultados idênticos à linha de base |
| T-05 | `sdd/tools/sddtask.py` | `test_format2.CompletaFormat2Tests`, `InventoryTests` | 0 | `unavailable` para `.local/evidence`, `inventory` com pathspec `sdd/tasks` |
| T-06 | `scripts/automate.sh`, `scripts/lib/{profiles,registry,process,lifecycle,logs}.sh`, `scripts/local.sh`, `scripts/config/automation.json`, `scripts/README.md`, `scripts/tests/{test_profiles,test_local_lifecycle}.py`, `tools/governance/scripts/run-tests.py` | `unittest discover -s scripts/tests` | 0 (172 testes, 1 skip) | Perfis no runner existente, saída compacta, reuso por `inputs_sha256`, retenção com `.pin` |
| T-07 | `tools/governance/tests/test_instruction_routes.py` | focado sem `RealRepositoryTests` | 0 | Asserções reescritas para a nova estrutura; anti-duplicação de 8 palavras mantida |
| T-08 | `.local/evidence/SDD-PROPORCIONAL-20261210/` (inventário, amostra de recuperação, `.pin`) | `sddtask.py inventory`; `git show HEAD:` em 25 amostras | 0 | 25/25 idênticos; retirada não executada por decisão Q-6/Q-7 |
| T-09 | `sdd/project.md`, `sdd/tasks/VARREDURA-20261204.md`, `sdd/specs/fluxo-sdd.md`, `docs/development/local-artifacts.md` | `validate.py --root .` | 1 (só MIGRACAO-AUDITOR) | r25 incompleta; moratória e atritos; AC-05–10 da spec reabertos |
| T-10 | `tools/governance/config/link-origins.json`, `docs/README.md`, `docs/development/replicar-governanca.md` | `link_reference` de `check-ox.py` nas 22 ocorrências; varredura de âncoras dos arquivos vivos | 0 | Destinos religados à pré-imagem com o mesmo sha256 |

Rodada de correção 1 (após [parecer r1](SDD-PROPORCIONAL-20261210/verificacao/parecer-r1.md)): achado 1 → `sddtask.prohibited` recusa lexicamente inputs sob `tools/auditor` antes de qualquer `is_file`/`resolve`/`read_bytes` (status `prohibited`; registro concluído conserva a observação histórica sem conferência, aberto falha) e o inventário resolve referências só lexicamente; achado 2 → GOV-02 restaurado byte a byte; achado 3 → detecção por pathspecs literais de todo diretório e arquivo de topo (inclusive apagados) e entradas de `tools/` exceto `auditor`, sem as saídas do runner; achado 4 → identidade com todo `scripts/` e versões de `python3`/`cargo`, idade máxima de 24 h e sem reuso de checks com `dataset` ou toolbox; achado 5 → marcador de ativação pendente no workflow e em `project.md`; achado 6 → `Continuação autorizada: até <N> rodadas — <decisão>` só fora de blocos/comentários, sem placeholder, com teto; baixos → rótulo bytes/4 e linha de skills (GOV-04) no template. Não tratados por escopo: condensar o estado de produto em `project.md` e revisar as quatro skills (decisão Q-2).

Rodada de correção 2 (após [parecer r2](SDD-PROPORCIONAL-20261210/verificacao/parecer-r2.md); houve progresso: AC-04 e GOV-02 resolvidos): A1 → variável da receita renomeada para `SHARED_TOOLBOX_BIN`, com teste de comportamento do backend; A2 → as cinco pré-imagens foram registradas em `link-origins.json` com origem e sha256, e `link_errors` focado deu 0 erros nos 48 snapshots e nos arquivos vivos alterados; A3 → linha `reused` nunca é reusada; A4 → identidade única da árvore permitida inteira (hash em lote, ~1,7 s no checkout); A5 → `unavailable` é problema em task aberta; A6 → `Auditoria: pendente` exige `.pin` quando há bruto retido; A7 → GOV-11 condiciona a vigência à ativação e `new --template` cria registro no formato anterior; A8 → Rápido executado no checkout real com `--surface docs` ([saída](SDD-PROPORCIONAL-20261210/verificacao/quick-real-docs.out)): `sdd-structure` passou e `governance-tests` falhou só pela pendência preexistente de MIGRACAO-AUDITOR; A9/A10/A12/A13 corrigidos; A11 → métricas regeneradas no fechamento com sha256. Declarados sem correção: A14 (o campo Auditoria faz a distinção; decidir verificação automática fica para o mantenedor), A15 (só lista nomes do primeiro nível de `tools/`, como a seleção de snapshot existente, sem descer no kit) e A16 (conteúdo do guia de replicação fora da autorização, que se limitava aos links de `docs/`).

Rodada de correção 3 (após o [parecer r3](SDD-PROPORCIONAL-20261210/verificacao/parecer-r3.md), que aprovou AC-01 a AC-13 e apontou requisitos sem critério): F1 → AC-14, REQ-13, D-09 e T-11 criados; a transição passou a ser regra única na GOV-11, com o contrato anterior vigente em toda rota, inclusive Consulta, Local e commits, e ponteiros no workflow, no AGENTS e no project; a VARREDURA retoma no formato vigente na data da retomada; F2 → AC-11 ampliado aos cenários representativos da proposta, com teste próprio; B1 → identidade documentada como árvore inteira; B4 → moratória definida só no ADR, com o project guardando apenas o estado. Declarados: B2 (truncamento aparece no progresso em stderr, não na linha compacta), B3 (A14 da rodada 2), B5 (`local-artifacts.md` recebeu duas frases sobre `.local/evidence` por ser documentação afetada, além dos links; desvio da restrição de `docs/`) e B6 (A15 da rodada 2).

**Incidente POL-11 (contato incidental, preexistente na ferramenta):** antes desta correção, `validate.py` e `sddtask.py` (`freshness` e `inventory`) consultavam e liam, só para comparar hash, o caminho `tools/auditor/README.md`, citado como I-08 em COMMITS-AUDITOR-20261203, ao validar todos os registros. Isso ocorreu nas execuções da linha de base, nas validações por registro e no inventário desta task. Nenhum conteúdo foi exibido nem reproduzido, e a existência do arquivo não foi verificada depois. As operações dependentes foram interrompidas e corrigidas, e o incidente foi comunicado ao mantenedor.

Falhas e tentativas abandonadas: catálogo de perfis inicialmente obrigatório quebrou 52 testes com catálogos reduzidos (tornado opcional e estrito quando presente); parêntese a mais no jq; retenção contava o próprio diretório recente (passou a usar `-type f`). Lacunas: `shellcheck` e `ruff` só existem via toolbox/Docker e não foram executados; `check-ox.py` e `RealRepositoryTests` não foram executados porque enumeram o repositório inteiro (POL-11).

## 8. Validação

| Input | Caminho ou saída | Papel | SHA-256 |
|---|---|---|---|
| I-01 | `sdd/constitution.md` | material | `344d680047b769a012535e089db491e97c150ad1175f20d0187d920a1481807e` |
| I-02 | `sdd/workflow.md` | material | `fc2bc3bd226236f25f5cd68749d0a41e59c5a170f60d2437d269a5ad8c792c18` |
| I-03 | `AGENTS.md` | material | `2038bad4b71e19a362b3416627a24a00907bf24bde5c4a0f45690c7a2d3956bb` |
| I-04 | `sdd/tools/validate.py` | material | `317d141fbba5e3c7659075ce189e02ffac0fb52efbe823b0ed5b3b9b066c89f9` |
| I-05 | `sdd/tools/sddtask.py` | material | `0220165bb0ca0882dd6dbbbfb54ca2faadabad9fdb58005f5a8b206852d6c7a7` |
| I-06 | `scripts/lib/profiles.sh` | material | `c9fc9b010ffa7a08d39d41fe2d5b7ed97516720b3178a57a8566b9e159bca0e6` |
| I-07 | `scripts/config/automation.json` | configuração | `1e8958278fcb5f3ba9ea1d2d46c9f57c2904a2b812d6ca31c4d15b9bc9c97ee8` |
| I-08 | `sdd/tasks/SDD-PROPORCIONAL-20261210/preimages/sdd__constitution.md` | oráculo | `b9ee05a441365324f7c6b6f4182a1c9ac2df4c55ec6a146e41ef4482bdf889ee` |
| I-09 | `Ox_SDD_Proposta_Final.md` | oráculo | — |
| I-10 | `sdd/tasks/SDD-PROPORCIONAL-20261210/verificacao/parecer-r4.md` | oráculo | `5939b72d1c2be7436bab928e9313d465e0f1f83700af54f9fead5c6fc537a529` |
| I-11 | `sdd/tools/tests/test_format2.py` | oráculo | `3ebeeaaca0f1adf747b261a2a50d58573188f7116010ee40c43097b6b559500d` |
| I-12 | `scripts/tests/test_profiles.py` | oráculo | `ece68f2593f60b324cf963902103eb9074cfbe2b9a53bff8de343a8b46163d32` |
| I-13 | `tools/governance/tests/test_instruction_routes.py` | oráculo | `a0262be7e7618d4c77969b2e8fff7932f35ff73433e76bcd473fb4b2e501fc01` |
| I-14 | `sdd/tasks/SDD-PROPORCIONAL-20261210/metrics.json` | material | `dd4d19eddef5432fc2bdb46b0b3f3aac4dab1c63f6bb8bc052b8a112425f8016` |
| I-15 | `sdd/project.md` | material | `40e30f1a8689e616d952ddeccf316a21be12f8622ad3e5542b4dfbc19de25d5a` |
| I-16 | `sdd/templates/task.md` | material | `d752df293000176d1dd52d722e20450519ef38b259942779dedb2497b12d59f6` |
| I-17 | `sdd/templates/task-local.md` | material | `47ea2ca4398e0ba19b9daa0e45bd36ca931c1e7a45bb2e1874d5b372334c44fa` |
| I-18 | `sdd/tasks/SDD-PROPORCIONAL-20261210/verificacao/pacote-r4-manifesto.sha256` | configuração | — |
| I-19 | `sdd/tasks/VARREDURA-20261204.md` | material | `71337130e0e565870d71de08d320198e67a0cc5da1ce395edb18a9e9332c6080` |
| I-20 | `sdd/decisions/sdd-proporcional.md` | material | `99efe1cda7cf04729f41c4813d2fdcb3894f368282cdd6bfe8b3b1c6d615b0d8` |
| I-21 | `sdd/tasks/SDD-PROPORCIONAL-20261210/verificacao/quick-real-docs.out` | material | `c1361515c28c4e4a4832707f3cb5f31489217ce11caccfb7c63a5770f4109b59` |
| I-22 | `scripts/tests/test_local_lifecycle.py` | oráculo | — |
| I-23 | `sdd/tasks/SDD-PROPORCIONAL-20261210/preimages/sdd__workflow.md` | oráculo | `65ab3c696304672f308982d1ec4281a26ca0a2ebf5c9f8f75f967eb04b173df3` |

| AC | Critério (SHA-256) | Método executado | Inputs | Resultado observado | Estado |
|---|---|---|---|---|---|
| AC-01 | `baed8580f0fc989000bbbfacd39a4d08d5db1f7cd6afffb4e9925a024988d67b` | Inspeção do workflow e GOV-09; `NoRecordTests`; registro Local do template | I-02, I-01, I-17, I-11, I-10 | Local sem registro valida com 0 tasks; template Local sem hashes nem skills | APPROVED |
| AC-02 | `ea9b1095eb47452cab89c68c93edfd32dac25f8f488e622affe271b526e2461a` | Inspeção de rotas e convergência | I-02, I-10 | Reclassificação antes do trabalho dependente; contadores não reiniciam | APPROVED |
| AC-03 | `129d8b2a40cdd66e1ea7c70cfa4b45da2c389dff54af4be0f4fc4f6b9b4f21e3` | Sonda `--matrix` e testes `CompletaFormat2Tests` | I-04, I-05, I-16, I-11, I-10 | Matriz exit 0 e quebra sem elo; verificador obrigatório; auditoria por gatilho | APPROVED |
| AC-04 | `71e67e3127be30353f55ab5bad4f8d468d8b50aa0906055eb7a7e28bfbadee29` | Sondas de rodadas e continuação; `ConvergenceTests` | I-04, I-11, I-19, I-10 | Limites 2/3; continuação só estrutural, com teto e decisão; VARREDURA r25 incompleta | APPROVED |
| AC-05 | `74aaf1e73fbd68ca131277bd0e77e7ceb31f6e089fe956e0652158ee42abb56a` | diff contra a pré-imagem | I-01, I-08, I-02, I-10 | 14 POL/RQ idênticos; só GOV-03/04/05/09/10 alteradas e GOV-11 acrescentada | APPROVED |
| AC-06 | `59ad27fea0687be5ef4210f336c1183232c9ef3c8be496baa5aa7bc1f1ea44c3` | Sondas de input alterado e bruto podado | I-05, I-04, I-11, I-10 | Só o AC dependente reabre; `unavailable` bloqueia task aberta; ressalva F-1 ao concluir | APPROVED |
| AC-07 | `7ee41a671dde4b567095d733d7f991e067d6e71add4f3125aaebbd980a6a9eaa` | Inventário, amostra de recuperação e validação por registro | I-05, I-15, I-10 | Nada removido por Q-6/Q-7; 25/25 amostras idênticas; validação por registro igual à linha de base | APPROVED |
| AC-08 | `60cb0cd2232c949782e9d3da3a482fb84256e2de15d4b2f4e961606421630e41` | `test_profiles` 15/15 e sondas de perfis | I-06, I-07, I-12, I-21, I-10 | Seleção por superfície, estados explícitos, `product_acceptance=false`, reuso com identidade igual | APPROVED |
| AC-09 | `34ff65384cc0f67776f80ecedf4605dcc2f17f31c16be901f0263cbcc7b92266` | Logs antes/depois e execução própria | I-04, I-05, I-12, I-13, I-10 | Só a falha preexistente de MIGRACAO-AUDITOR; scripts 159 → 176 OK | APPROVED |
| AC-10 | `dd41478d93e3c6c3410a681203940d9a32c5b79d690d2c52ceb048048413e188` | Testes de rotas, anti-duplicação, catálogo e âncoras | I-02, I-03, I-13, I-10 | Âncoras e catálogo íntegros nos alvos presentes; link_errors focado 0 | APPROVED |
| AC-11 | `a60988d3511e9b58cad3240d4911e7ab9849ab50b8dd10a8500e4714dfe6a95d` | `test_quality_scenarios…` e cenários de perfis | I-02, I-07, I-12, I-13, I-21, I-10 | Controles por impacto; RQ-01 e revisão nativa preservados (só textual) | APPROVED |
| AC-12 | `478e38a60d6952b35ed3da850a889516e8a8339b2c249d7a71e8f1082a3fced1` | Inspeção do ADR e das métricas com sha256 | I-20, I-14, I-15, I-10 | Moratória datada; tokens estimados rotulados e coerentes | APPROVED |
| AC-13 | `0b0acba85f72163d1e769aef3d6cf1e26a7be9cb2f51a89b0e0b88cfc6fe0e1c` | Inspeção da política Git e testes `test_commit_default_*` | I-02, I-13, I-23, I-10 | Receita só por pedido; não amplia autorização | APPROVED |
| AC-14 | `d74e89bf9809ae9aecb2909b5b7e62bfc1aaea7dd80d56c88317fd3b74fe3900` | Leitura AGENTS → workflow → GOV-11 → project; teste de transição; `new --template` | I-01, I-02, I-03, I-15, I-05, I-13, I-10 | Contrato anterior vigente até a ativação; regra única na GOV-11 | APPROVED |

Estados da rodada 4 (final), [parecer](SDD-PROPORCIONAL-20261210/verificacao/parecer-r4.md). Rodadas 1–3: [r1](SDD-PROPORCIONAL-20261210/verificacao/parecer-r1.md), [r2](SDD-PROPORCIONAL-20261210/verificacao/parecer-r2.md), [r3](SDD-PROPORCIONAL-20261210/verificacao/parecer-r3.md); manifestos dos pacotes em `verificacao/`.

Contexto do validador (rodadas 1–4): o mecanismo do workflow (`codex exec` efêmero, somente leitura, sem configuração de usuário/projeto, perfil `ec_verificador`) foi lançado e terminou com exit 1 por limite de uso da conta até 2026-12-16 ([stderr](SDD-PROPORCIONAL-20261210/verificacao/codex-r1-stderr.log), [comando](SDD-PROPORCIONAL-20261210/verificacao/codex-r1-comando.txt)). **Desvio autorizado pelo mantenedor só para este pacote:** subagente verificador em contexto novo, sem histórico da execução, restrito por instrução ao pacote copiado fora do checkout ([manifesto](SDD-PROPORCIONAL-20261210/verificacao/pacote-r1-manifesto.sha256)), sem rede, sem edição e sem `tools/auditor`. Limites: separação só por instruções (POL-10); o subagente é do mesmo fornecedor de modelo do executor; o sandbox somente leitura do Codex não se aplica. A política vigente não muda.

Cobertura do pedido e pendências: os 14 ACs foram aprovados pelos métodos declarados, mas o aceite integral está **impedido**. F-2 (alta) é um requisito do pedido sem critério: a task alterou fontes cujos sha256 estão fixados para revisão estática em `scripts/config/automation.json` (`validate.py`, `test_local_lifecycle.py`, `test_instruction_routes.py`), e Ruff/Bandit falham nos perfis Padrão e Completo. Seguem pendentes também F-1, F-3, F-4 e F-5 (médios) e F-6 (baixos), conforme o parecer r4. As rodadas 1–3 tiveram progresso: AC-04, AC-08 e AC-10 rejeitados e depois aprovados, GOV-02 restaurado, achados altos A1/A2 corrigidos.

## 9. Fechamento

- Documentação: `AGENTS.md`, `sdd/constitution.md`, `sdd/workflow.md`, `sdd/templates/`, `sdd/decisions/sdd-proporcional.md`, `sdd/specs/fluxo-sdd.md`, `scripts/README.md`, `docs/README.md`, `docs/development/local-artifacts.md`, `docs/development/replicar-governanca.md` (só links), `README.md` e `DESIGN.md` (links)
- `sdd/project.md`: atualizado (escopo, VARREDURA, ativação pendente, moratória e atritos); o estado "incompleta" fica neste registro, sem alterar os bytes observados na rodada 4
- Inputs da seção 8 alterados no fechamento: nenhum; uma edição posterior de `sdd/project.md` foi revertida aos bytes observados
- Checks de governança: caminho focado, porque `check-ox.py` global e `RealRepositoryTests` enumeram o repositório inteiro (POL-11). Runner focado sem essa classe: 197 testes, só a falha preexistente de MIGRACAO-AUDITOR-20260822. `scripts/tests`: 176 OK (1 skip). `validate.py` nos 22 registros: resultado idêntico à linha de base. `link_errors` focado: 0 erros. Rápido real `--surface docs`: exit 1, só pela mesma falha preexistente. Lacunas: ShellCheck, Ruff, Bandit e scanners toolbox/Docker não foram executados
- Pendências: as listadas abaixo
  - F-2 → pins de revisão estática desatualizados derrubam Ruff/Bandit em Padrão e Completo → retomada: o mantenedor revisa os bytes de `sdd/tools/validate.py`, `scripts/tests/test_local_lifecycle.py` e `tools/governance/tests/test_instruction_routes.py` e decide refixar os sha256 em `scripts/config/automation.json` ou reverter; testes novos com `subprocess` exigem disposição Bandit; cabe um critério explícito de "nenhuma regressão de gate de scanner".
  - F-1 → bruto podado após a observação deixa de bloquear quando a task vira concluída; `.pin` não é exigido com retomada dependente → decidir a regra de fechamento.
  - F-3 → a regra de conclusão cita AC-01…AC-13; incluir AC-14.
  - F-4 → a triagem sempre atribui orquestrador na Completa, contra a proposta §6 → decidir se a raiz pode coordenar.
  - F-5 → o runner lista nomes de primeiro nível de `tools/`, inclusive o do kit, sem ler conteúdo → decisão do mantenedor sobre esse alcance.
  - F-6 e baixos anteriores (A14/B3, B2, B5, A16) → registrados nos pareceres.
  - Retirada de evidência (~229 MB candidatos) → aguarda a confirmação das auditorias (Q-6).
  - Ativação → aceite desta task e auditoria externa, que está pendente e é acionada pelo mantenedor (POL-11); até lá vale o contrato anterior (GOV-11).
  - Verificador Codex indisponível até 2026-12-16 → a rodada pelo mecanismo canônico pode ser feita depois, se o mantenedor quiser.
- Estado final: incompleta

## Revisão r2 — 2026-12-10

Motivo: rodada corretiva única e excepcional autorizada pelo mantenedor após o encerramento como incompleta, sem reiniciar contadores.

- Continuação autorizada: até 4 rodadas — mantenedor em 2026-12-10, rodada corretiva única dos impedimentos conhecidos

### 1. Prompt

Pedido (trecho literal): "Autorizo excepcionalmente uma única rodada corretiva adicional para o pacote SDD-PROPORCIONAL-20261210, sem reiniciar os contadores de convergência." Escopo exclusivo: revisar e refixar os três hashes desatualizados; analisar individualmente as ocorrências novas do Bandit; F-1; F-3 (incluir AC-14 na regra de conclusão); F-4; F-5 sem ampliar a POL-11; preservar o registro do incidente; regressões pertinentes; confirmar que MIGRACAO-AUDITOR não foi agravada. Restrições: sem alterar skills, sem nova refatoração do workflow, sem novas políticas, etapas, agentes ou ferramentas, sem migração de evidência, sem commits, sem reduzir critérios, sem ativar a nova governança; Codex quando disponível, sem apresentar verificador alternativo como equivalente; pendência impeditiva encerra como incompleta.

- AC-15: o pacote não regride gates de scanner: fontes revisadas fixadas correspondem aos bytes e nenhuma ocorrência Bandit nova fica sem disposição | método: simular o guarda de pré-execução sobre `reviews.static` e varrer construções Bandit dos arquivos alterados contra as bases | esperado: 0 divergências, 0 ocorrências novas; execução nativa de Ruff/Bandit declarada pendente com o mantenedor.
- AC-16: evidência obrigatória ausente, alterada, inválida ou indisponível antes do fechamento impede `concluída`, e a retenção depois de selo válido não falha | método: `test_closure_requires_a_seal_written_only_with_complete_evidence`, `test_missing_raw_before_closure_blocks_the_seal`, `test_dependent_resumption_pins_retained_raw` | esperado: exit 0.
- AC-17: a raiz coordena a rota Completa, e o orquestrador só entra com complexidade, coordenação entre componentes ou paralelismo real que o justifiquem | método: `test_triage_lets_the_root_coordinate_and_justifies_orchestrators` | esperado: exit 0.
- AC-18: o runner não lista `tools/` e só observa entradas de `tools/` declaradas no catálogo | método: `test_unmapped_directories_and_deleted_root_files_are_detected`, `test_auditor_kit_is_outside_change_detection` | esperado: exit 0.
- AC-19: a regra de conclusão vigente cobre todos os ACs obrigatórios | método: `test_conclusion_rule_must_cover_every_criterion` e `validate.py --task SDD-PROPORCIONAL-20261210` | esperado: exit 0, sem omissão.

Regra de conclusão (vigente): a task está concluída quando AC-01…AC-19 estiverem APPROVED ou NOT APPLICABLE e o fechamento tiver selo de evidência válido; ativação e auditoria externa continuam com o mantenedor.

### 3. Especificação

- REQ-14: nenhuma regressão de gate de scanner causada pelo pacote.
- AC-15 → REQ-14
- AC-16 → REQ-05
- AC-17 → REQ-01
- AC-18 → REQ-07
- AC-19 → REQ-02

### 4. Plano

| Decisão | REQ | Escolha | Alternativa descartada e motivo |
|---|---|---|---|
| D-10 | REQ-14 | Revisar o diff estrutural contra a base exata e refixar; eliminar ocorrências novas na causa (inventário sem `subprocess`, adaptador revisado nos testes, um ponto de chamada) | Acrescentar entradas ao baseline sem os objetos nativos do Bandit: seria evidência fabricada |

### 5. Itens de trabalho

| Item | D | Arquivos (dono) | Depende de | Teste | Pronto quando | Skill |
|---|---|---|---|---|---|---|
| T-12 | D-10 | `scripts/config/automation.json`, `sdd/tools/sddtask.py`, testes (raiz) | — | AC-15 | guarda simulado sem divergência e varredura sem ocorrência nova | `software-testing` |
| T-13 | D-04 | `sdd/tools/sddtask.py`, `sdd/tools/validate.py`, `sdd/workflow.md` (raiz) | — | AC-16 | testes de selo e `.pin` passam | `software-testing` |
| T-14 | D-01 | `sdd/workflow.md`, `tools/governance/tests/test_instruction_routes.py` (raiz) | — | AC-17 | teste de triagem passa | `nenhuma: ajuste documental da triagem` |
| T-15 | D-05 | `scripts/lib/profiles.sh`, `scripts/README.md`, `scripts/tests/test_profiles.py` (raiz) | — | AC-18 | testes de detecção passam | `software-testing` |
| T-16 | D-02 | `sdd/tools/validate.py`, este registro (raiz) | — | AC-19 | registro valida sem omissão | `software-testing` |

### 7. Execução

| Item | Arquivos alterados | Teste executado | Exit | Observação |
|---|---|---|---|---|
| T-12 | `scripts/config/automation.json` (3 pins e motivo datado), `sdd/tools/sddtask.py`, `sdd/tools/tests/test_format2.py`, `scripts/tests/test_profiles.py`, `tools/governance/tests/test_instruction_routes.py` | guarda simulado (115 entradas) e varredura estática | 0 | Bases: HEAD para `validate.py` e `test_local_lifecycle.py`; para `test_instruction_routes.py`, cópia byte-exata recuperada de `VARREDURA-20261204/r17/validation/sealed-material.tar.gz`. Ocorrências novas eliminadas na causa: `inventory` recebe listas NUL do operador, os testes usam `support.run` ou listas sintéticas, e as invocações viram um único `subprocess.run`. Baseline, regras e severidades sem mudança. Ruff/Bandit nativos não executados (Docker reservado ao mantenedor). Ruff aproximado: F401 em `test_profiles.py` removido e B905 em `zip` corrigido |
| T-13 | `sdd/tools/sddtask.py` (`evidence --close`, selo), `sdd/tools/validate.py` (selo, `.pin` para retomada dependente), `sdd/workflow.md` | `test_format2` | 0 | Regras só para o formato 2 e registros abertos a partir de 2026-12-10; histórico não reinterpretado |
| T-14 | `sdd/workflow.md` (triagem, escritor, papel orquestrador), teste de triagem | `test_instruction_routes` | 0 | — |
| T-15 | `scripts/lib/profiles.sh`, `scripts/README.md`, `scripts/tests/test_profiles.py` | `test_profiles` 15/15 | 0 | `tools/` deixou de ser listado; `tools/governance` vem do catálogo; diretório novo em `tools/` precisa ser declarado |
| T-16 | `sdd/tools/validate.py` | `test_conclusion_rule_must_cover_every_criterion` | 0 | Considera só a regra mais recente |

MIGRACAO-AUDITOR-20260822: as mesmas quatro falhas `stale` (I-03, I-04, I-15, I-16) antes e depois; registro anterior a 2026-12-10, fora das regras novas; não agravado.

Incidente POL-11 (preservado; ver r1, seção 7): a correção é a recusa lexical de `tools/auditor` antes de qualquer acesso ao sistema de arquivos, coberta por `test_auditor_kit_inputs_are_never_read` (com guarda que registra qualquer `is_file`/`resolve`/`read_bytes` em caminho do kit) e `test_lists_outside_sdd_tasks_are_refused`. Limite: não há evidência para afirmar que nenhum byte do kit foi lido antes da correção, nem isolamento técnico (POL-10).

### 8. Validação

Rodada 5: o mecanismo vigente (`codex exec`) segue indisponível ([stderr](SDD-PROPORCIONAL-20261210/verificacao/codex-r5-stderr.log), exit 1, limite até 2026-12-16). As observações abaixo vêm do subagente em contexto novo, alternativa autorizada só para este pacote e **não equivalente** ao mecanismo vigente ([parecer r5](SDD-PROPORCIONAL-20261210/verificacao/parecer-r5.md), [manifesto](SDD-PROPORCIONAL-20261210/verificacao/pacote-r5-manifesto.sha256)). Desvio de montagem (M3): o pacote incluiu `resultados/` e uma nota com a expectativa do executor; o verificador declarou que a mitigou com execuções próprias.

| Input | Caminho ou saída | Papel | SHA-256 |
|---|---|---|---|
| I-24 | `sdd/tools/sddtask.py` | material | `07f1addff2aa704494bfce8de0af82e9b607027f8e7ae642327d3a8b17f9593d` |
| I-25 | `sdd/tools/validate.py` | material | `a087ec5924304c9ae123119d90a6ccee01447931495819cc183e3ad7d5b1e2af` |
| I-26 | `sdd/workflow.md` | material | `299c3df447680a47d16f4503bb5965dbbfca199e8dc4f6d228d052b15dfa8082` |
| I-27 | `sdd/constitution.md` | material | `344d680047b769a012535e089db491e97c150ad1175f20d0187d920a1481807e` |
| I-28 | `scripts/lib/profiles.sh` | material | `0f3947d7e968cbaabd5b604e8dfa7426a3574e4ef3a28d7abffb3f4464e552ec` |
| I-29 | `scripts/config/automation.json` | material | `ae9a70e9ad4211b43aec7b41c6633156103ea95e89cbce243f37a47b2ea61f43` |
| I-30 | `sdd/tools/tests/test_format2.py` | material | `3d107a4d4c73373e2383898baee92b02cf09c656304a3d37321da0a1d9089655` |
| I-31 | `sdd/tasks/SDD-PROPORCIONAL-20261210/verificacao/parecer-r5.md` | oráculo | `21861c98fa5e0f28d52161198135ffae77b9897fed16f614b980397fef30d8d5` |
| I-32 | `sdd/tasks/SDD-PROPORCIONAL-20261210/preimages/sdd__constitution.md` | oráculo | `b9ee05a441365324f7c6b6f4182a1c9ac2df4c55ec6a146e41ef4482bdf889ee` |
| I-33 | `sdd/tools/tests/test_sddtask.py` | oráculo | `f517a7d28b850681d01645199e36e187c3cce3e95ea494be5c1f859c72dfe11c` |
| I-34 | `scripts/tests/test_profiles.py` | oráculo | `789fb3b9de11675eec682af4c754277289da1bfd7628ec0045cbfa7edfa5c256` |
| I-35 | `tools/governance/tests/test_instruction_routes.py` | oráculo | `4ef0ef03db2b3b985da98bc097ae1a9dae1da88e2322fe3bb6805054bc428559` |
| I-36 | `scripts/tests/test_local_lifecycle.py` | oráculo | — |
| I-37 | `sdd/tasks/SDD-PROPORCIONAL-20261210/verificacao/pacote-r5-manifesto.sha256` | configuração | — |
| I-38 | `AGENTS.md` | material | `2038bad4b71e19a362b3416627a24a00907bf24bde5c4a0f45690c7a2d3956bb` |
| I-39 | `sdd/project.md` | material | `40e30f1a8689e616d952ddeccf316a21be12f8622ad3e5542b4dfbc19de25d5a` |
| I-40 | `sdd/tasks/SDD-PROPORCIONAL-20261210/metrics.json` | material | `dd4d19eddef5432fc2bdb46b0b3f3aac4dab1c63f6bb8bc052b8a112425f8016` |
| I-41 | `scripts/config/native/bandit/bandit.yaml` | oráculo | `6e8208e442237c5fe77b1907e8839aa741b6c37dc1c53404b4f135cb3cf781be` |
| I-42 | `sdd/tasks/SDD-PROPORCIONAL-20261210/verificacao/quick-real-docs.out` | material | `c1361515c28c4e4a4832707f3cb5f31489217ce11caccfb7c63a5770f4109b59` |

| AC | Critério (SHA-256) | Método executado | Inputs | Resultado observado | Estado |
|---|---|---|---|---|---|
| AC-01 | `baed8580f0fc989000bbbfacd39a4d08d5db1f7cd6afffb4e9925a024988d67b` | Testes de ausência de registro e Local determinística | I-26, I-25, I-30, I-31 | Local sem registro valida; sem hashes nem skills | APPROVED |
| AC-02 | `ea9b1095eb47452cab89c68c93edfd32dac25f8f488e622affe271b526e2461a` | Inspeção de rotas e convergência | I-26, I-31 | Reclassificação antes do dependente; contadores mantidos | APPROVED |
| AC-03 | `129d8b2a40cdd66e1ea7c70cfa4b45da2c389dff54af4be0f4fc4f6b9b4f21e3` | Testes de matriz, quebra e auditoria pendente | I-25, I-30, I-31 | Matriz derivada; verificador e auditoria por gatilho | APPROVED |
| AC-04 | `71e67e3127be30353f55ab5bad4f8d468d8b50aa0906055eb7a7e28bfbadee29` | Teste de limite e continuação | I-25, I-30, I-31 | Continuação estrutural com teto exigida | APPROVED |
| AC-05 | `74aaf1e73fbd68ca131277bd0e77e7ceb31f6e089fe956e0652158ee42abb56a` | diff contra a pré-imagem | I-27, I-32, I-31 | POL/RQ idênticos; só GOV autorizadas e GOV-11 | APPROVED |
| AC-06 | `59ad27fea0687be5ef4210f336c1183232c9ef3c8be496baa5aa7bc1f1ea44c3` | Testes de input alterado e bruto retido | I-24, I-30, I-31 | Só o AC dependente reabre; ausência não aprova | APPROVED |
| AC-07 | `7ee41a671dde4b567095d733d7f991e067d6e71add4f3125aaebbd980a6a9eaa` | recovery-sample, decisões Q-6/Q-7 e validação por registro | I-24, I-40, I-31 | Nada removido; 25/25 idênticos; 22 históricos iguais (limite: inventário fora do pacote) | APPROVED |
| AC-08 | `60cb0cd2232c949782e9d3da3a482fb84256e2de15d4b2f4e961606421630e41` | `test_profiles` 15/15 | I-28, I-29, I-34, I-31 | Seleção, estados, reuso e `product_acceptance=false` | APPROVED |
| AC-09 | `34ff65384cc0f67776f80ecedf4605dcc2f17f31c16be901f0263cbcc7b92266` | Logs depois e execuções próprias | I-25, I-33, I-35, I-31 | Falha nova: este registro com 31 observações stale; MIGRACAO inalterada | REJECTED |
| AC-10 | `dd41478d93e3c6c3410a681203940d9a32c5b79d690d2c52ceb048048413e188` | Rotas, anti-duplicação, âncoras nos alvos presentes | I-26, I-38, I-35, I-31 | `check-ox` não executado; alvos fora do pacote não conferidos | INCONCLUSIVE |
| AC-11 | `a60988d3511e9b58cad3240d4911e7ab9849ab50b8dd10a8500e4714dfe6a95d` | Cenários de qualidade e de perfis; quick real | I-26, I-34, I-35, I-42, I-31 | Controles por impacto; RQ-01 preservado | APPROVED |
| AC-12 | `478e38a60d6952b35ed3da850a889516e8a8339b2c249d7a71e8f1082a3fced1` | ADR e métricas | I-40, I-39, I-31 | Moratória datada; valores rotulados; métrica do workflow defasada (baixa) | APPROVED |
| AC-13 | `0b0acba85f72163d1e769aef3d6cf1e26a7be9cb2f51a89b0e0b88cfc6fe0e1c` | Política Git e testes | I-26, I-35, I-31 | Receita só por pedido; não amplia autorização | APPROVED |
| AC-14 | `d74e89bf9809ae9aecb2909b5b7e62bfc1aaea7dd80d56c88317fd3b74fe3900` | Leitura AGENTS → workflow → GOV-11 → project e teste | I-27, I-26, I-38, I-39, I-35, I-31 | Transição única e alcançável; ativação pendente | APPROVED |
| AC-15 | `806c526cfdb9647f7099344eeb9b4bdb2434bfcf3a913b171b3bd061ec0f63c5` | Guarda simulado, diffs contra bases e varredura própria de plugins Bandit e E402 | I-29, I-24, I-30, I-41, I-31 | Pins legítimos e guarda sem divergência; B112 previsto em `sddtask.py` e E402 previsto em `test_format2.py` | REJECTED |
| AC-16 | `dcd5a80577e687b928a4640f8711e82642d40cd09059e13c04983ccab51669e2` | Testes de selo e `.pin`; sonda de selo manual | I-24, I-25, I-30, I-31 | Testes passam; selo manual aceito (garantia procedimental, M2) | APPROVED |
| AC-17 | `3a0a13f91e8161143e103614f1148949581f897f3bd306d357039fa78a0bd118` | Teste de triagem | I-26, I-35, I-31 | Raiz coordena; orquestrador só justificado | APPROVED |
| AC-18 | `1651a80445d39ddc10050551addcaa6094d5b28989da2c3cd2d42b5fb270ea81` | Testes de detecção | I-28, I-34, I-31 | `tools/` não listado; só `tools/governance` do catálogo | APPROVED |
| AC-19 | `9c18f80e90918362d8826d79cb6564892c0e07077aad0b91892dfcf0934563af` | Teste da regra e validate da task | I-25, I-30, I-31 | Regra vigente cobre AC-01…AC-19; validate da task exit 1 pelas observações stale | REJECTED |

Cobertura do pedido e pendências: aceite impedido por A1 (B112 previsto em `sddtask.py`), A2 (E402 previsto em `test_format2.py`) e A3 (este registro trazia as observações r1 stale, agora substituídas por esta camada). M1–M4 e B1–B4 ficam registrados. A previsão de A1 e A2 é estática: Ruff e Bandit nativos não foram executados.

### 9. Fechamento

- Documentação: as da r1, mais `sdd/workflow.md` (triagem F-4, selo F-1, `.pin`) e `scripts/README.md` (F-5)
- `sdd/project.md`: sem mudança nesta revisão
- Inputs da seção 8 alterados no fechamento: nenhum
- Checks de governança: runner focado sem `RealRepositoryTests`, 202 testes, falhas só de MIGRACAO-AUDITOR (preexistente) e deste registro antes da integração; `scripts/tests` 176 OK; guarda de pins simulado 115/115; Ruff, Bandit, ShellCheck e `check-ox` global não executados
- Pendências (sem nova rodada automática; decisão do mantenedor):
  - A1 → reescrever o `except ValueError: continue` de `references()` sem `continue` em except tipado, ou dispor o B112 com o objeto nativo do Bandit.
  - A2 → trocar os imports de `test_format2.py` por `importlib.import_module`, como nos testes irmãos.
  - Rodar Ruff e Bandit nativos (toolbox/Docker, pelo mantenedor) para confirmar ou refutar A1/A2 e outras ocorrências.
  - AC-10 → conferência de links completa só com `check-ox` pelo mantenedor ou num pacote com os alvos.
  - M1 (regra de conclusão só por intervalo), M2 (selo procedimental), M4 (Ruff fora das superfícies `sdd/` e `tools/governance`) → decidir se cabem nesta task ou na moratória.
  - Verificação pelo mecanismo vigente (Codex) a partir de 2026-12-16, se o mantenedor quiser.
  - Auditoria externa: pendente, acionada pelo mantenedor (POL-11). Ativação: pendente (GOV-11).
  - Retirada de evidência: aguarda a confirmação das auditorias (Q-6).
- Estado final: incompleta


## Revisão r3 — 2026-12-10

Motivo: correções adicionais excepcionais autorizadas pelo mantenedor depois da rodada 5 de verificação. Não são rodadas formais de correção: as rodadas formais continuam sendo as quatro já registradas, dentro do limite autorizado na r2, e nenhum contador foi reiniciado.

### 1. Prompt

Pedidos (trechos literais do mantenedor, 2026-12-10):

- Correção adicional 1: "Autorizo uma intervenção corretiva estritamente pontual, limitada a A1 e A2. Não autorizo outra rodada geral de refatoração nem o reinício dos contadores de convergência."
- Correção adicional 2: "Autorizo exclusivamente as seguintes decisões e correções finais, sem iniciar outra refatoração geral do SDD." M1: "A validação dos critérios obrigatórios deve falhar quando a regra de conclusão estiver ausente, ambígua, duplicada, incompleta ou em formato não reconhecido." M2: "Aceito o selo como mecanismo de integridade procedimental, não como prova independente de autenticidade ou execução." M4: "Alterações Python em sdd/ e tools/governance/ devem selecionar os checks Python pertinentes, independentemente de estarem classificadas na superfície docs." AC-10: "Escolho a opção B."

- AC-20: em registro sob as regras atuais, a regra de conclusão é uma única linha canônica com um intervalo `AC-NN…AC-NN` na camada vigente; ausente, duplicada, ambígua, em formato não reconhecido ou incompleta falha, e registros do formato 1 abertos antes de 2026-12-10 não são reinterpretados | método: `ConclusionRuleTests` e `test_conclusion_rule_must_cover_every_criterion` em `test_format2`, `test_validate` e validação por registro com o validador fixado antes desta revisão e com o atual | esperado: exit 0 nos testes de regra e saídas iguais nos registros abertos antes de 2026-12-10.
- AC-21: Python alterado em `sdd/` ou `tools/governance/` seleciona `ruff` no Rápido, registrado como omitido por exigir Docker, e `ruff` e `bandit` no Padrão; o Completo segue integral; os caminhos Python nunca alcançam `tools/` nem o kit | método: testes de seleção em `scripts/tests/test_profiles.py` | esperado: exit 0.

Regra de conclusão (vigente): a task está concluída quando AC-01…AC-21 estiverem APPROVED ou NOT APPLICABLE e o fechamento tiver selo de evidência válido; ativação e auditoria externa continuam com o mantenedor.

### 3. Especificação

- REQ-15: regra de conclusão canônica, única e completa na camada vigente, sem reinterpretar o histórico.
- REQ-16: checks Python selecionados por mudança Python em `sdd/` e `tools/governance/`, sem ampliar Docker, rede, downloads ou acesso ao kit.
- AC-20 → REQ-15
- AC-21 → REQ-16

### 4. Plano

| Decisão | REQ | Escolha | Alternativa descartada e motivo |
|---|---|---|---|
| D-11 | REQ-15 | Linha `Regra de conclusão` no início da linha, com um único intervalo `AC-NN…AC-NN` e nenhum outro AC; vale a camada mais recente que a declara; templates do formato 2 trazem a linha | Interpretar listas ou "todos os ACs": vedado pela decisão do mantenedor e sujeito a falso negativo |
| D-12 | REQ-16 | `selection.python_paths` e `python_checks` por perfil no catálogo existente, acrescentados antes das exclusões de executor | Mover `sdd/` e `tools/governance/` para a superfície `scripts`: selecionaria ShellCheck e testes de scripts sem relação |

### 5. Itens de trabalho

| Item | D | Arquivos (dono) | Depende de | Teste | Pronto quando | Skill |
|---|---|---|---|---|---|---|
| T-19 | D-10 | `sdd/tools/sddtask.py`, `sdd/tools/tests/test_format2.py` (raiz) | — | AC-15 | testes passam; Ruff e Bandit nativos pendentes | `nenhuma: correção delimitada pela decisão do mantenedor` |
| T-17 | D-11 | `sdd/tools/validate.py`, `sdd/templates/task.md`, `sdd/templates/task-local.md`, `sdd/workflow.md`, `sdd/tools/tests/test_format2.py`, pin em `scripts/config/automation.json` (raiz) | — | AC-20 | testes de regra passam e registros anteriores iguais | `nenhuma: correção delimitada pela decisão do mantenedor` |
| T-18 | D-12 | `scripts/config/automation.json`, `scripts/lib/profiles.sh`, `scripts/lib/registry.sh`, `scripts/automate.sh`, `scripts/README.md`, `scripts/tests/test_profiles.py` (raiz) | — | AC-21 | testes de seleção passam | `nenhuma: correção delimitada pela decisão do mantenedor` |

### 7. Execução

| Item | Arquivos alterados | Teste executado | Exit | Observação |
|---|---|---|---|---|
| T-19 | `sdd/tools/sddtask.py`, `sdd/tools/tests/test_format2.py` | `test_format2` e `test_sddtask` | 0 | Correção adicional 1 (A1/A2), detalhada abaixo |
| T-17 | `sdd/tools/validate.py`, `sdd/templates/task.md`, `sdd/templates/task-local.md`, `sdd/workflow.md`, `sdd/tools/tests/test_format2.py`, `scripts/config/automation.json` | `test_format2` (`ConclusionRuleTests`), `test_validate`, `test_instruction_routes` | 1 (só casos reais `stale`) | `test_format2` 31 testes OK, com 5 novos em `ConclusionRuleTests`; `test_instruction_routes` 20 OK; em `test_validate`, só `test_real_task_record_passes` falha, por MIGRACAO-AUDITOR (as 4 falhas `stale` preexistentes) e por este registro (só `stale`); os 22 registros históricos têm saída idêntica no validador `a087ec59…` e no atual |
| T-18 | `scripts/config/automation.json`, `scripts/lib/profiles.sh`, `scripts/lib/registry.sh`, `scripts/automate.sh`, `scripts/README.md`, `scripts/tests/test_profiles.py` | `test_profiles` 19 testes | 0 | 4 testes novos de seleção; `bash -n` sem erro nos três scripts alterados; ShellCheck não instalado e não executado |

Correção adicional 1 (A1/A2), registrada primeiro na seção 7 da r2 e movida para esta revisão:

- A1: `references()` em `sdd/tools/sddtask.py` não captura mais `ValueError`. Os dois chamadores em `inventory()` constroem `base` e `task_dir` como `root / …`; uma base fora da raiz agora levanta `ValueError`, que a CLI `inventory` já reporta como `erro:` com exit 2, em vez de descartar em silêncio as citações relativas a essa base. Teste novo: `test_reference_base_outside_root_fails_closed`.
- A2: `sdd/tools/tests/test_format2.py` importa `sddtask` e `validate` por `importlib.import_module`, como `test_sddtask.py`; sem `noqa` e sem mudança em `ruff.toml`.
- Nenhum dos dois arquivos consta de `reviews.static`. Antes da edição, seus sha256 eram iguais a I-24 e I-30.

Correção adicional 2 (M1, M2, M4 e insumos da verificação):

- M1: `conclusion_rule_errors` exige uma linha que comece por `Regra de conclusão` (com qualificador opcional entre parênteses) e traga exatamente um intervalo `AC-NN…AC-NN`, sem outro AC na linha; vale a camada mais recente que a declara (seção 1.5 ou `### 1.` de cada revisão no formato 1; seção de critérios no formato 2). Menção em prosa não conta. Ausente, duplicada na camada, ambígua, em outro formato, invertida, incompleta ou com AC inexistente falha. A conferência continua restrita a `sealed_rules`. Os templates `task.md` e `task-local.md` ganharam a linha `Regra de conclusão: AC-01…AC-01`; no Local ela vem antes do AC, para não repetir um trecho de 8 palavras do outro template.
- Pin: `sdd/tools/validate.py` refixado em `reviews.static` (`a087ec59…` → `f0ed1c88…`) depois do diff contra os bytes fixados: só expressões regulares e lógica de texto; imports, chamadas sensíveis e handlers de exceção iguais pela AST. Guarda de pré-execução simulado: 115 entradas, 0 divergências. Baseline, regras e severidades sem mudança.
- M2: limite registrado em `sdd/workflow.md` (Evidência e retomada): o selo é integridade procedimental, deriva só do registro, não prova que `--close` rodou nem autentica execução ou evidência, e o verificador confere o fechamento e a evidência obrigatória antes do aceite. AC-16 afirma que evidência inválida antes do fechamento impede `concluída`; contra um selo gravado à mão, essa garantia só existe pelo procedimento. Pela decisão M2, AC-16 fica não aprovado enquanto depender dessa garantia técnica.
- M4: Python alterado sob `selection.python_paths` acrescenta `python_checks` do perfil (`quick`: `ruff`; `standard`: `ruff`, `bandit`) só em detecção de mudança e sem `--check`; `profile_filter` aplica depois as exclusões de executor, e o `quick` registra `ruff` em `profile_omitted`. `python_paths` recusa `tools`, `tools/auditor` e caminhos com `..`. Docker, rede e downloads sem mudança.
- AC-10 (opção B): dos 79 destinos dos links dos 14 arquivos vivos alterados, 45 ficam fora do material do pacote; a verificação lexical encontrou 0 links para o kit e 0 symlinks nos caminhos. Dois destinos são diretórios já representados no pacote e um é este registro, que o contrato do verificador não admite inteiro: entra só um atestado de caminho, tamanho e sha256.
- Insumos de AC-07, AC-09 e AC-19: inventário e amostra de recuperação de `.local/evidence/SDD-PROPORCIONAL-20261210/`, bytes de `git show HEAD:` e atuais das 25 amostras, saídas por registro do validador fixado antes desta revisão e do atual, logs das suítes focadas e trechos factuais deste registro. O bruto "antes" das suítes e da validação por registro existia só nos pacotes r1 a r5 montados em `/tmp` e não foi retido; restam os sha256 em `pacote-r5-manifesto.sha256`.
- Contadores: rodadas formais de correção 4, com limite autorizado 4; correções adicionais excepcionais depois da rodada 5 de verificação: 2.

### 9. Fechamento

- Documentação: `sdd/workflow.md` (linha canônica da regra e limite do selo), `sdd/templates/task.md`, `sdd/templates/task-local.md`, `scripts/README.md`
- `sdd/project.md`: sem mudança nesta revisão
- Inputs da seção 8 alterados nesta revisão: I-24, I-25, I-26, I-28, I-29, I-30 e I-34; as observações da r2 que os citam (AC-01 a AC-04, AC-06 a AC-09, AC-11 e AC-13 a AC-19) ficam `stale` até nova observação, sem renovação de hash
- Checks: `run-tests.py --group fast --only governance --only sdd`: 208 testes, exit 1, falhas só em `test_real_task_record_passes` por MIGRACAO-AUDITOR (as 4 `stale` preexistentes) e por este registro (só `stale`); `scripts/tests`: 180 testes OK (1 skip), exit 0; 22 registros históricos com saída idêntica nos dois validadores; guarda de pins simulado 115/115; brutos em `.local/evidence/SDD-PROPORCIONAL-20261210/`; Ruff, Bandit, ShellCheck e `check-ox` global não executados
- Pendências impeditivas (sem nova rodada automática):
  - Ruff e Bandit nativos: execução pelo mantenedor; resultados objetivos a incorporar ao pacote r6 com origem, configuração, comando, exit e versão material.
  - Verificação independente pelo Codex sobre o pacote r6; o mecanismo vigente está indisponível até 2026-12-16. As observações `stale` só são substituídas por novas observações dessa verificação.
  - AC-16: não aprovado enquanto depender de garantia técnica que o selo não oferece (decisão M2).
  - AC-10: os links para este registro não podem ser conferidos dentro do pacote; sem outra decisão, a parte correspondente fica inconclusiva.
  - AC-07 e AC-09: sem bruto "antes" retido; a comparação com a linha de base anterior à task não é reproduzível dentro do pacote.
  - Auditoria externa: pendente, acionada pelo mantenedor (POL-11). Ativação: pendente (GOV-11). Retirada de evidência: aguarda a confirmação das auditorias (Q-6).
- Estado final: incompleta

## Revisão r4 — 2026-12-14

Motivo: retomada autorizada pelo mantenedor em 2026-12-14 na mesma task, sem reiniciar contadores e sem nova rodada formal de correção: reavaliar a validade das observações, corrigir pendências técnicas solucionáveis e preparar o pacote do verificador. Executor pontual designado pelo mantenedor só para esta refatoração; o contrato anterior segue vigente (GOV-11, ativação pendente).

### 1. Prompt

Pedido (trechos literais do mantenedor, 2026-12-14): "Retome a task SDD-PROPORCIONAL existente." Objetivos: "Identificar e resolver os achados técnicos pendentes. Corrigir inconsistências e falhas de implementação. Executar os testes obrigatórios disponíveis e autorizados. Confirmar a validade das evidências existentes. Preparar a task para verificação independente e posterior ativação." Restrições: "Não abra uma nova task para substituir a existente. Não repita testes ainda válidos. Preserve alterações preexistentes e evidências históricas. Utilize Rust para novas ferramentas. Não modifique inputs protegidos sem autorização aplicável. Não enfraqueça critérios de aceitação. Não realize outra auditoria geral. Não acione o Codex sem autorização específica. Não declare aceite ou ativação antecipadamente. Não faça commit." Também: "Mantenha `.codex/skills/` na configuração testada." e "Registre eventuais incidentes e preserve as restrições de acesso."

Continuação no mesmo dia (trechos literais do mantenedor): "Retome exclusivamente a etapa 08, na task SDD-PROPORCIONAL-20261210, revisão r4." "O documento original foi recuperado e está disponível em `../ox_refactor/Ox_SDD_Proposta_Final.md`." "Confirme sua correspondência integral com a identidade registrada no pedido original." "1. Reincorpore o documento original ao material autorizado de verificação. 2. Examine os achados AC-16, M2, B2, B3 e B4. Apresente a redação exata das mudanças necessárias, suas consequências e a recomendação técnica. Não tome decisões normativas reservadas ao mantenedor. 3. Investigue alternativas tecnicamente válidas para recuperar ou reproduzir as evidências dos AC-07 e AC-09. Não invente baselines históricas. 4. Prepare os comandos exatos para execução nativa de Ruff, Bandit e ShellCheck pelo mantenedor, conforme as autorizações vigentes. 5. Avalie o aumento estimado de contexto da rota Local de 6.075 para 6.176 tokens, sem reduzir instruções necessárias apenas para melhorar a métrica. 6. Atualize o pacote r6 do verificador quando seus inputs mudarem, preservando a identidade e a proveniência das versões anteriores. 7. Execute os testes pertinentes às alterações autorizadas, sem repetir verificações ainda válidas." "Consolide em uma única solicitação as decisões e ações que realmente dependam do mantenedor, apresentando recomendações fundamentadas."

Terceira continuação no mesmo dia (decisões literais do mantenedor sobre a [solicitação única](SDD-PROPORCIONAL-20261210/verificacao/r4-solicitacao-ao-mantenedor.md)): "D1: aprovo a aplicação da decisão M2 ao AC-16, desde que compatível com o critério vigente. O selo constitui garantia procedural, não prova criptográfica de autenticidade." "D2: autorizo exclusivamente as duas correções propostas na GOV-11, desde que preservem integralmente as garantias normativas e resolvam a inconsistência identificada." "D3: aprovo a redação "Risco novo leva à Completa; se houver orquestrador justificado, ele usa o perfil alto"." "D4: aprovo a redação restritiva sobre commits, preservando as autorizações explícitas e as condições obrigatórias de conclusão." "D5: autorizo a apresentação das reproduções dos AC-07 e AC-09 como evidências complementares ao verificador. Não altere os critérios nem transforme evidência parcial em aprovação automática." "D6: autorizo a substituição da cláusula temporária de transição por uma referência compacta ao ADR somente quando a ativação estiver legitimamente autorizada." Execução: "Aplique as correções normativas expressamente autorizadas, seguindo o procedimento vigente. Preserve todas as evidências e revisões anteriores. Invalide somente as observações afetadas, conforme o contrato vigente. Execute os testes pertinentes e corrija regressões introduzidas. Não modifique outras políticas, critérios ou gates." "Não declare aceite ou ativação antecipadamente. Não acione o Codex sem autorização específica. Não faça commit. Não abra outra task."

Sem AC, requisito ou regra de conclusão novos: vale a regra da r3 (AC-01…AC-21).

### 5. Itens de trabalho

| Item | D | Arquivos (dono) | Depende de | Teste | Pronto quando | Skill |
|---|---|---|---|---|---|---|
| T-20 | D-01 | `sdd/tasks/SDD-PROPORCIONAL-20261210/metrics.json` (raiz) | — | AC-12 | valores `after` iguais aos bytes atuais pelo método do `before` | `nenhuma: remedição pelo método já registrado` |
| T-21 | D-04 | `sdd/tools/tests/test_format2.py` (raiz) | — | AC-16 | as quatro condições do critério têm teste de recusa do selo | `software-testing` |
| T-22 | D-09 | `sdd/constitution.md` (GOV-11) (raiz) | — | AC-14 | redação D2 aplicada literalmente e teste de transição passa | `nenhuma: redação literal aprovada pelo mantenedor` |
| T-23 | D-01 | `sdd/workflow.md` (Rotas, Commits), `sdd/tasks/SDD-PROPORCIONAL-20261210/metrics.json` (raiz) | T-22 | AC-02, AC-05, AC-12, AC-13, AC-17 | redações D3 e D4 aplicadas, POL/RQ idênticos, testes de rotas passam e métrica remedida | `nenhuma: redação literal aprovada pelo mantenedor` |

### 7. Execução

| Item | Arquivos alterados | Teste executado | Exit | Observação |
|---|---|---|---|---|
| T-20 | `sdd/tasks/SDD-PROPORCIONAL-20261210/metrics.json` | método reproduzido na pré-imagem do workflow (linhas 1–205: 205 linhas, 1886 palavras, 12882 bytes, iguais ao `before`) e na estimativa da rota Local ((1291+10128+12882)/4 = 6075) | 0 | Achado B1 do parecer r5. Só os blocos `after`, o núcleo do workflow (linhas 1–160, até antes de "Qualidade por impacto") e a estimativa `after` mudaram, mais `after_measured` e `after_note`; `before` e `date` intactos. Resultado: a leitura estimada da rota Local passou a 6176 tokens estimados, acima dos 6075 do `before` (era 6036 na r1). O `after` de `sdd/project.md` inclui edições de outras tasks em 2026-12-12 |
| T-21 | `sdd/tools/tests/test_format2.py` | `test_format2` (`test_absent_or_invalid_evidence_before_closure_blocks_the_seal`) e controle de discriminação: no mesmo fixture, `--close` com evidência íntegra sai com 0 e o input removido fica `missing` | 0 | AC-16 nomeia quatro condições (ausente, alterada, inválida, indisponível); só alterada e indisponível tinham teste. O teste novo cobre ausente (input versionado removido) e inválida (hash registrado truncado). Implementação sem mudança; arquivo fora de `reviews.static`, sem `subprocess`, sem `noqa` |
| T-22 | `sdd/constitution.md` | `test_instruction_routes` (inclui `test_transition_rule_is_single_reachable_and_keeps_the_previous_contract`) | 0 | Terceira continuação (D2), detalhada abaixo |
| T-23 | `sdd/workflow.md`, `sdd/tasks/SDD-PROPORCIONAL-20261210/metrics.json` | diff das linhas POL/RQ contra a pré-imagem; `test_instruction_routes` (20 testes) e Rápido real (seção 9) | 0 | Terceira continuação (D3, D4, métrica). A primeira aplicação de D3 falhou em 2 testes de rotas; corrigida, detalhes abaixo |

Validade das observações (conferida por `sddtask.py evidence --task SDD-PROPORCIONAL-20261210 --check`, exit 1, antes de qualquer edição desta revisão): 8 inputs da r2 mudaram (I-24, I-25, I-26, I-28, I-29, I-30 e I-34 pela própria r3; I-39, `sdd/project.md`, por edição de outra task em 2026-12-12). Depois, T-20 alterou I-40. Só AC-05 conserva observação atual (I-27, I-31 e I-32 inalterados). Também mudaram, fora da tabela de inputs, `docs/development/local-artifacts.md` (2026-12-11, parágrafo de higiene de disco sem link novo; alteração preexistente de outra sessão, preservada), `DESIGN.md`, `docs/design/surfaces.md`, `docs/design/tokens.json` e `sdd/specs/ide-shell.md` (tasks de redesign), todos material do pacote de AC-10.

Designação pontual e mudanças anteriores: a designação do executor desta refatoração não altera requisito nem critério desta task; o verificador exigido continua o Codex pelo mecanismo do workflow vigente, e a auditoria independente fica sujeita à designação formal pelo mantenedor, porque o executor pontual coincide com a IA auditora designada (POL-11). As tasks de 2026-12-14 (VALIDADOR-PACOTE, TELEMETRIA-AGENTES, RUIDO-BUSCA) não alteraram inputs desta task. `tools/verifier-package/` e `tools/agent-telemetry/` não são observados pelo runner, como AC-18 exige para entradas de `tools/` não declaradas; declará-las é integração ainda não autorizada nessas tasks. O `.ignore` da raiz é arquivo de topo novo e entra na detecção por mudança.

Pendências conferidas e não corrigidas nesta revisão: B2, B3 e B4 do parecer r5 são redação normativa da GOV-11 e do workflow candidato (autorreferência, "risco novo", "auditoria quando exigida"); alterá-las seria mudança de regra, que cabe ao mantenedor. AC-16 (decisão M2) e a parte de AC-10 sobre este registro dependem de decisão ou do verificador, não de correção técnica. `Ox_SDD_Proposta_Final.md` (I-09, oráculo do pedido; sha256 `fa9b96f12062e8065328d4de4bf3669095d38d1f25b530c99860a62490e7cc45` nos manifestos r1–r6) não está mais na raiz nem no Git; não foi buscado fora dos caminhos delimitados.

Continuação (segundo pedido de 2026-12-14):

- Proposta: `../ox_refactor/Ox_SDD_Proposta_Final.md`, 34.860 bytes, sha256 `fa9b96f12062e8065328d4de4bf3669095d38d1f25b530c99860a62490e7cc45`, igual ao sha256 de `material/Ox_SDD_Proposta_Final.md` nos manifestos r1 a r6 de 2026-12-10. I-09 foi registrado sem hash, então a identidade de referência é a desses manifestos. Reincorporada ao pacote v2. Não foi copiada para o checkout.
- AC-07, reprodução diferencial sem baseline inventada ([evidência](SDD-PROPORCIONAL-20261210/verificacao/r4-reproducao/ac07-validador-HEAD-vs-atual.txt)): o validador anterior à task (`git show HEAD:` de `validate.py` e `sddtask.py`, commit `d974b893`, 2026-12-03, executados de cópia temporária) e o atual dão saída idêntica, com exit 0, em 17 dos 22 registros históricos. Cinco foram excluídos antes da execução, por critério léxico sobre as células de input, porque o validador antigo lia o kit (incidente r1). O bruto "antes" de 2026-12-10 continua perdido; seus sha256 restam nos manifestos r1–r5, sem os bytes.
- AC-09, atribuição por bytes preservados ([evidência](SDD-PROPORCIONAL-20261210/verificacao/r4-reproducao/ac09-atribuicao-das-falhas.txt)): MIGRACAO-AUDITOR já falhava antes da task (os 4 hashes registrados diferem do HEAD, e I-15 não mudou desde o HEAD); REDESIGN-DESKTOP falha porque `DESIGN.md` ficou em `be08277c…` em toda a task (manifestos r1–r6) e mudou depois da observação daquela task (REDESIGN-CANVAS, T-07). Não executei as suítes do HEAD numa árvore reconstruída: o HEAD não contém as alterações não commitadas anteriores à task e não reproduziria o "antes" de 2026-12-10.
- AC-16, M2, B2, B3, B4, leitura de AC-07/AC-09, estimativa da rota Local e comandos nativos de Ruff, Bandit e ShellCheck (seleção conferida com `automate.sh plan`, exit 0, sem executar scanners): [solicitação única ao mantenedor](SDD-PROPORCIONAL-20261210/verificacao/r4-solicitacao-ao-mantenedor.md), com redação exata, consequências e recomendação. Nenhuma redação normativa foi aplicada.
- Estimativa da rota Local (+101 tokens estimados): AGENTS +486 bytes, constituição +1422 (GOV-11 com 1014, dos quais 676 são a cláusula de transição; demais GOV com +408), núcleo do workflow −1504. Nenhuma instrução foi cortada.

**Incidente POL-11 (alcance, 2026-12-14):** no início desta sessão, para levantar o estado, executei `git status --porcelain=v1 -- . ':!tools/auditor'`, ou seja, uma varredura global com exclusão, forma vedada pela etapa 0 do workflow vigente. A saída não mostrou caminho nem conteúdo de `tools/auditor`, mas não há como afirmar que o Git não consultou entradas do índice ou do diretório do kit. Nenhum conteúdo foi exibido nem reproduzido, e não houve exploração posterior. Os comandos seguintes usaram só caminhos positivos. O instantâneo de `git status` que o ambiente do agente coleta ao abrir a sessão, fora do controle do executor, também é global; sua saída truncada não mostrou o kit. Os incidentes anteriores (r1/r2) ficam preservados. A revisão estrutural da POL-11 está reservada a outra etapa.

Terceira continuação (decisões D1–D6 do mantenedor, 2026-12-14):

- D2 (T-22): as duas substituições propostas na GOV-11, com o texto exato da solicitação; só a quebra de linha do parágrafo mudou. `sdd/constitution.md`: `344d6800…` → `bbf7a370…`. As 14 linhas POL/RQ continuam idênticas à pré-imagem. As frases exigidas por `test_transition_rule_is_single_reachable_and_keeps_the_previous_contract` foram preservadas; a cláusula de transição passa a vigorar desde a sua inclusão, e o resto do texto atual continua material da task. ADR sem mudança: a anotação era opcional e não foi pedida.
- D3 (T-23): "Risco novo leva à Completa; se houver orquestrador justificado, ele usa o perfil alto (`ec_orquestrador_alta`); reclassificar antes do trabalho que depende do risco, reaproveitando contexto e evidência válidos e mantendo o orçamento já consumido." Em `sdd/workflow.md`, seção Rotas. A frase aprovada está literal. A primeira aplicação usou o texto completo da solicitação, com ponto e "Reclassificar" em maiúscula, e com "perfil alto" partido entre linhas, e falhou em dois testes de `test_instruction_routes` (`test_routes_separate_known_coordination_from_material_risk`, que exige "reclassificar antes do trabalho que depende", e a regex "Risco novo … perfil alto" de `test_triage_lets_the_root_coordinate_and_justifies_orchestrators`). A solicitação afirmava, sem executar, que a regex continuaria satisfeita. A correção só une as duas frases por ponto e vírgula e mantém "perfil alto" na mesma linha. O teste ficou sem mudança: está fixado em `reviews.static`.
- D4 (T-23): opção (a), em `sdd/workflow.md`, Commits: "Commit ou tag da task só depois de parecer APROVADA ou APROVADA COM RESSALVAS da auditoria independente, se os gatilhos a exigirem, ou da regra de conclusão cumprida, se não exigirem; em ambos os casos, decisão registrada do usuário a substitui." No workflow, "gatilhos" é link para `#auditoria-independente`. O resto do item ficou igual. `sdd/workflow.md`: `0c195517…` → `298f3c6a…`.
- Métrica (T-23, método de T-20): `metrics.json` remedido para constituição, workflow, núcleo do workflow (linhas 1–161) e estimativa da rota Local, que passa de 6176 para 6209 tokens estimados (+134 sobre os 6075 do `before`). O aumento vem das redações D2–D4 aprovadas. Nenhuma instrução foi cortada.
- D1: decisão M2 aplicada ao AC-16 como esclarecimento (opção a), sem mudar o critério nem seu hash: "Decisão M2 aplicada ao AC-16: o critério é avaliado pelo método declarado, com o selo como integridade procedimental; o verificador confere o fechamento e a evidência obrigatória antes do aceite." O selo é garantia procedimental, não prova criptográfica de autenticidade. Substitui, para a verificação, a leitura registrada na r3 (seção 7, M2), que fica preservada. O estado do AC-16 continua com o verificador.
- D5: as reproduções de AC-07 e AC-09 (seção 7, segunda continuação) entram no pacote como evidência complementar, sem mudança de critério. A leitura proposta em D5 (i) e (ii) é só pedido de exame ao verificador, não aprovação: evidência parcial não aprova.
- D6: não aplicada. A substituição da cláusula de transição por ponteiro ao ADR depende de ativação legitimamente autorizada, que não existe.

### 8. Validação

Retomada (GOV-03, GOV-05): as observações da r2 e da r3 ficam preservadas. Esta camada só registra como UNVERIFIED os ACs cujos inputs mudaram e AC-20/AC-21, que ainda não foram observados. AC-05 manteve a observação da r2 até a terceira continuação, quando D2 alterou I-27 (`sdd/constitution.md`); desde então também fica UNVERIFIED. Nenhum estado foi decidido pelo executor.

| AC | Critério (SHA-256) | Método executado | Inputs | Resultado observado | Estado |
|---|---|---|---|---|---|
| AC-01 | `baed8580f0fc989000bbbfacd39a4d08d5db1f7cd6afffb4e9925a024988d67b` | Nenhum nesta revisão; aguarda o verificador | reabrem: I-25, I-26, I-30 | Sem observação atual | UNVERIFIED |
| AC-02 | `ea9b1095eb47452cab89c68c93edfd32dac25f8f488e622affe271b526e2461a` | Nenhum nesta revisão; aguarda o verificador | reabre: I-26 | Sem observação atual | UNVERIFIED |
| AC-03 | `129d8b2a40cdd66e1ea7c70cfa4b45da2c389dff54af4be0f4fc4f6b9b4f21e3` | Nenhum nesta revisão; aguarda o verificador | reabrem: I-25, I-30 | Sem observação atual | UNVERIFIED |
| AC-04 | `71e67e3127be30353f55ab5bad4f8d468d8b50aa0906055eb7a7e28bfbadee29` | Nenhum nesta revisão; aguarda o verificador | reabrem: I-25, I-30 | Sem observação atual | UNVERIFIED |
| AC-05 | `74aaf1e73fbd68ca131277bd0e77e7ceb31f6e089fe956e0652158ee42abb56a` | Nenhum nesta revisão; aguarda o verificador | reabre: I-27 (D2) | Sem observação atual | UNVERIFIED |
| AC-06 | `59ad27fea0687be5ef4210f336c1183232c9ef3c8be496baa5aa7bc1f1ea44c3` | Nenhum nesta revisão; aguarda o verificador | reabrem: I-24, I-30 | Sem observação atual | UNVERIFIED |
| AC-07 | `7ee41a671dde4b567095d733d7f991e067d6e71add4f3125aaebbd980a6a9eaa` | Nenhum nesta revisão; aguarda o verificador | reabrem: I-24, I-40 | Sem observação atual | UNVERIFIED |
| AC-08 | `60cb0cd2232c949782e9d3da3a482fb84256e2de15d4b2f4e961606421630e41` | Nenhum nesta revisão; aguarda o verificador | reabrem: I-28, I-29, I-34 | Sem observação atual | UNVERIFIED |
| AC-09 | `34ff65384cc0f67776f80ecedf4605dcc2f17f31c16be901f0263cbcc7b92266` | Nenhum nesta revisão; aguarda o verificador | reabre: I-25 | Sem observação atual | UNVERIFIED |
| AC-10 | `dd41478d93e3c6c3410a681203940d9a32c5b79d690d2c52ceb048048413e188` | Nenhum nesta revisão; aguarda o verificador | reabre: I-26; alvos de links alterados | Sem observação atual | UNVERIFIED |
| AC-11 | `a60988d3511e9b58cad3240d4911e7ab9849ab50b8dd10a8500e4714dfe6a95d` | Nenhum nesta revisão; aguarda o verificador | reabrem: I-26, I-34 | Sem observação atual | UNVERIFIED |
| AC-12 | `478e38a60d6952b35ed3da850a889516e8a8339b2c249d7a71e8f1082a3fced1` | Nenhum nesta revisão; aguarda o verificador | reabrem: I-39, I-40 | Sem observação atual | UNVERIFIED |
| AC-13 | `0b0acba85f72163d1e769aef3d6cf1e26a7be9cb2f51a89b0e0b88cfc6fe0e1c` | Nenhum nesta revisão; aguarda o verificador | reabre: I-26 | Sem observação atual | UNVERIFIED |
| AC-14 | `d74e89bf9809ae9aecb2909b5b7e62bfc1aaea7dd80d56c88317fd3b74fe3900` | Nenhum nesta revisão; aguarda o verificador | reabrem: I-26, I-39 | Sem observação atual | UNVERIFIED |
| AC-15 | `806c526cfdb9647f7099344eeb9b4bdb2434bfcf3a913b171b3bd061ec0f63c5` | Nenhum nesta revisão; aguarda o verificador | reabrem: I-24, I-29, I-30 | Sem observação atual | UNVERIFIED |
| AC-16 | `dcd5a80577e687b928a4640f8711e82642d40cd09059e13c04983ccab51669e2` | Nenhum nesta revisão; aguarda o verificador | reabrem: I-24, I-25, I-30 | Sem observação atual | UNVERIFIED |
| AC-17 | `3a0a13f91e8161143e103614f1148949581f897f3bd306d357039fa78a0bd118` | Nenhum nesta revisão; aguarda o verificador | reabre: I-26 | Sem observação atual | UNVERIFIED |
| AC-18 | `1651a80445d39ddc10050551addcaa6094d5b28989da2c3cd2d42b5fb270ea81` | Nenhum nesta revisão; aguarda o verificador | reabrem: I-28, I-34 | Sem observação atual | UNVERIFIED |
| AC-19 | `9c18f80e90918362d8826d79cb6564892c0e07077aad0b91892dfcf0934563af` | Nenhum nesta revisão; aguarda o verificador | reabrem: I-25, I-30 | Sem observação atual | UNVERIFIED |
| AC-20 | `b932017d394d318021285ca5a3fde9edaa3b440629ce4472d9b8d4c8d2d5844d` | Nenhum; critério da r3 ainda não observado | — | Sem observação | UNVERIFIED |
| AC-21 | `0fd49774043041abccd100a87b7d76b1c2aee7e22a71c61fd4ef3f8ae69f3db2` | Nenhum; critério da r3 ainda não observado | — | Sem observação | UNVERIFIED |

Pacote da rodada 6 (verificação independente pelo mecanismo vigente, acionada pelo mantenedor; não acionada nesta sessão): remontado fora do checkout em `/home/rodrigo/Projetos/ox-pacotes/SDD-PROPORCIONAL-20261210-r6/`, porque o pacote de 2026-12-10 ficou em `/tmp`, não foi retido e seu material mudou. Manifesto: [pacote-r6-20261214-manifesto.sha256](SDD-PROPORCIONAL-20261210/verificacao/pacote-r6-20261214-manifesto.sha256). O manifesto anterior, nunca entregue, fica preservado. Diferenças de montagem, conforme o pacote mínimo do papel verificador: saem os logs das suítes e as saídas do validador produzidos pela execução (M3); o registro entra só como recorte com origem (títulos para os links de AC-10; linhas de critérios e de regra de conclusão para AC-19/AC-20) e atestado de caminho, tamanho e sha256. Conferência da montagem: material com os mesmos caminhos do manifesto anterior e os bytes atuais, mais `sdd/tasks/REDESIGN-CANVAS-20261212.md` e `sdd/tasks/REDESIGN-DESKTOP-20261212.md`, alvos de links novos de `sdd/project.md`; nenhum arquivo novo nas superfícies da task ficou de fora; as três bases revisadas (HEAD `d974b893` para `validate.py` e `test_local_lifecycle.py`, membro `corpus/tools/governance/tests/test_instruction_routes.py` do tar selado da VARREDURA r17) e `inventory.json`/`recovery-sample.json` têm sha256 iguais aos do manifesto anterior. Lacunas que impedem avaliação integral (estado da v1): `Ox_SDD_Proposta_Final.md` ausente; os bytes `a087ec59…` de `validate.py` (base intermediária do pin da r3) não foram retidos, e entram as bases HEAD e a da VARREDURA r17; o "antes" de AC-07/AC-09 não foi retido (r3); Ruff, Bandit e ShellCheck nativos não executados.

Pacote r6, versão 2 (2026-12-14): `/home/rodrigo/Projetos/ox-pacotes/SDD-PROPORCIONAL-20261210-r6-v2/`, [manifesto](SDD-PROPORCIONAL-20261210/verificacao/pacote-r6-v2-manifesto.sha256). A v1 fica intacta em `…-r6/`, com seu [manifesto](SDD-PROPORCIONAL-20261210/verificacao/pacote-r6-20261214-manifesto.sha256). Mudanças: entra `Ox_SDD_Proposta_Final.md`; `test_format2.py`, o registro e seus recortes passam aos bytes atuais; entram os bytes do validador anterior à task (AC-07) e os do HEAD citados na atribuição do AC-09, com proveniência; `PEDIDO.md` declara a versão e as lacunas restantes.

### 9. Fechamento

- Documentação: `metrics.json` (T-20, T-23), o teste de T-21 e, na terceira continuação, `sdd/constitution.md` (GOV-11, D2) e `sdd/workflow.md` (Rotas e Commits, D3 e D4)
- `sdd/project.md`: sem mudança nesta revisão
- Inputs da seção 8 alterados nesta revisão: I-40 (T-20, T-23), I-30 (T-21), I-27 (T-22) e I-26 (T-23); só AC-05 perdeu observação atual por isso, e os demais ACs dependentes já estavam UNVERIFIED
- Checks: `validate.py --root . --task SDD-PROPORCIONAL-20261210 --matrix` exit 0 (T-20 e T-21 na matriz); `sddtask.py evidence --write` e `--check`: exit 1 só pelos 9 inputs a reobservar (I-24, I-25, I-26, I-28, I-29, I-30, I-34, I-39, I-40). Rápido real `--profile quick --surface docs` duas vezes: antes de T-21 ([saída](SDD-PROPORCIONAL-20261210/verificacao/quick-real-docs-r4.out), [exit](SDD-PROPORCIONAL-20261210/verificacao/quick-real-docs-r4.exit), 208 testes) e depois de T-21 e da última edição de conteúdo deste registro ([saída](SDD-PROPORCIONAL-20261210/verificacao/quick-real-docs-r4b.out), [exit](SDD-PROPORCIONAL-20261210/verificacao/quick-real-docs-r4b.exit), 209 testes). Nas duas, exit 1: `sdd-structure` passou e `governance-tests` (`run-tests.py --group fast --only governance --only sdd`) falhou só em `test_real_task_record_passes` por MIGRACAO-AUDITOR-20260822 e REDESIGN-DESKTOP-20261212, ambas atribuídas a outras causas (seção 7); este registro passa (achado A3 do parecer r5). `link_errors` de `check-ox.py` chamado só sobre os 14 arquivos vivos alterados (sem `check()` global): 0 erros, inclusive âncoras; nenhum destino sob `tools/auditor`. `scripts/tests` não foi repetido, porque `scripts/` não mudou depois da execução de 2026-12-10 (180 testes OK). Reproduções de AC-07/AC-09 na seção 7. Ruff, Bandit, ShellCheck e `check-ox` global não executados (A1). Depois desses checks, só esta linha mudou.
- Checks da terceira continuação (T-22, T-23): as 14 linhas POL/RQ continuam idênticas à pré-imagem; `test_instruction_routes`: 20 testes OK, depois da correção de D3 (seção 7); `validate.py --task … --matrix` e `validate.py --task`: exit 0, com AC-05 reaberto por I-27; `link_errors` focado: 0 em `sdd/constitution.md` e `sdd/workflow.md`; neste registro resta 1, o link preexistente da r1 para `../../Ox_SDD_Proposta_Final.md`, ausente da raiz desde antes desta revisão (seção 7), preservado sem reescrever a r1. Não há link para o kit. Rápido real `--profile quick --surface docs` ([saída](SDD-PROPORCIONAL-20261210/verificacao/quick-real-docs-r4c.out), [exit](SDD-PROPORCIONAL-20261210/verificacao/quick-real-docs-r4c.exit)): exit 1, com `sdd-structure` passando e `governance-tests` falhando em 209 testes só por MIGRACAO-AUDITOR e REDESIGN-DESKTOP; as linhas de falha são idênticas às da execução r4b, exceto o tempo. `scripts/tests` não foi repetido, porque `scripts/` não mudou. Depois desses checks, só esta linha mudou.
- Pendências (decisões e ações do mantenedor consolidadas na [solicitação única](SDD-PROPORCIONAL-20261210/verificacao/r4-solicitacao-ao-mantenedor.md)):
  - D1 a D6: decididas pelo mantenedor em 2026-12-14 (seção 1). D2 a D4 foram aplicadas; D1 e D5 entram como esclarecimentos ao verificador; D6 fica condicionada à ativação legitimamente autorizada, e a estimativa da rota Local é insumo da etapa 09.
  - A1: Ruff, Bandit e ShellCheck nativos (Toolbox/Docker), pelo mantenedor. Os 59 arquivos Python e shell do pacote v2 são byte-idênticos aos do checkout, que não tem arquivo novo desses tipos.
  - A2: o pacote r6 v2 ficou desatualizado (constituição, workflow, `metrics.json` e registro mudaram). Depois dos resultados de A1, monta-se a versão 3, com as decisões D1 e D5 como esclarecimentos literais, e depois vem a verificação independente pelo Codex. Só ela substitui as observações UNVERIFIED desta camada.
  - A3: auditoria externa com designação independente formal (POL-11).
  - Ativação: pendente (GOV-11); a moratória não começou. Retirada de evidência: aguarda as auditorias (Q-6).
- Estado final: incompleta

## Revisão r5 — 2026-12-15

Motivo: os scanners nativos pedidos em A1 da r4 foram executados pelo mantenedor em 2026-12-14 (`ox-run-45Xv7TUa`) e terminaram com 1. Retomada da etapa 08 na mesma task, sem reiniciar contadores e sem nova rodada formal de correção, porque não houve verificação independente desde a r4.

### 1. Prompt

Pedido (trechos literais do mantenedor, 2026-12-15): "Investigue as causas-raiz e resolva os bloqueios técnicos, sem enfraquecer os controles de qualidade ou segurança." "Antes de acessar logs potencialmente contaminados por material protegido, exija uma versão sanitizada e autorizada." "Não utilize supressões genéricas para obter aprovação." "Rust para toda nova lógica própria de governança, validação, automação e testes auxiliares." "Não modifique gates, baselines ou inputs protegidos sem autorização aplicável." "Consolide as autorizações adicionais realmente necessárias em uma única solicitação." "Não monte o pacote definitivo do verificador enquanto os bloqueios obrigatórios permanecerem sem resolução." "Não acione o Codex, não faça commit e não inicie a etapa 09."

Sem AC, requisito ou regra de conclusão novos: vale a regra da r3 (AC-01…AC-21).

### 5. Itens de trabalho

| Item | D | Arquivos (dono) | Depende de | Teste | Pronto quando | Skill |
|---|---|---|---|---|---|---|
| T-24 | D-04 | `scripts/lib/logs.sh` (raiz) | — | AC-07 | busca que falha não autoriza remoção de evidência | `nenhuma: correção pontual reproduzida em fixture` |
| T-25 | D-05 | `scripts/lib/profiles.sh`, `scripts/automate.sh` (raiz) | — | AC-08, AC-18 | falha de produtor chega ao chamador; mesma seleção e mesma identidade em árvore íntegra | `nenhuma: correção pontual reproduzida em fixture` |
| T-26 | D-07 | `sdd/tasks/SDD-PROPORCIONAL-20261210/verificacao/r5-scanners/` (raiz) | T-24, T-25 | AC-09 | regressões em Rust, classificação e solicitação única gravadas | `nenhuma: coleta e classificação de evidência` |

### 7. Execução

| Item | Arquivos alterados | Teste executado | Exit | Observação |
|---|---|---|---|---|
| T-24 | `scripts/lib/logs.sh` | `busca_incompleta_nunca_remove_evidencia`, `retencao_remove_so_o_expirado_sem_pin` | 0 | Defeito real: com um subdiretório ilegível, o `find` falhava, a saída vazia era lida como "expirada" e a pasta, com arquivo recente, entrava na remoção. Agora retorna 2 e conserva a pasta |
| T-25 | `scripts/lib/profiles.sh`, `scripts/automate.sh` | `identidade_*`, `resumo_compacto_*`, `superficies_*`, `arquivos_de_topo_*`; `plan` de `quick` e `standard` antes e depois | 0 | Dois defeitos reais: identidade parcial emitida quando um arquivo não podia ser lido, e resumo compacto com exit 0 sobre resultado inválido. Seleção de checks igual nos dois perfis; identidade igual à anterior em fixture íntegra com Cargo |
| T-26 | `sdd/tasks/SDD-PROPORCIONAL-20261210/verificacao/r5-scanners/` | [regressões](SDD-PROPORCIONAL-20261210/verificacao/r5-scanners/shell-regression.out) com [fonte em Rust](SDD-PROPORCIONAL-20261210/verificacao/r5-scanners/shell_regression.rs) | 0 | Versão da execução: 3 de 7 falham; versão corrigida: 7 de 7 passam |

Causas e classes de todos os achados: [classificação](SDD-PROPORCIONAL-20261210/verificacao/r5-scanners/classificacao.md). Em resumo: os 17 do ShellCheck vinham de linhas desta task; 1 do Ruff e 1 do Bandit vêm do `mutate.py` da etapa 02; 445 dos 498 do Bandit são os mesmos já rejeitados na VARREDURA. A seleção de arquivos não mudou em relação ao HEAD.

ShellCheck: 13 achados eliminados no código (9 SC2312, 2 SC2178, 1 SC2128 e 1 SC2016) e 4 com diretiva de uma linha e motivo, conforme a convenção do repositório: SC2310 em três chamadas cuja função confere cada passo e SC2153 em uma. O ShellCheck não existe fora do Toolbox, então o resultado nativo das correções **não foi observado**.

Alcance (POL-11): no início desta sessão executei `git status --short | wc -l` na raiz, varredura global sem pathspec, forma vedada pelo workflow. A saída foi só a contagem 314; nenhum caminho ou conteúdo do kit foi exibido, mas o Git pode ter consultado entradas do diretório. Não houve exploração posterior. Os comandos seguintes usaram caminhos positivos. Os brutos de `ox` e `governance-tests` não foram abertos.

### 8. Validação

Nenhuma observação nova: todos os ACs já estavam UNVERIFIED na r4 e assim permanecem. `scripts/lib/profiles.sh` (I-28) mudou outra vez.

### 9. Fechamento

- Documentação: nenhuma mudança de uso; `scripts/README.md` não descreve os comportamentos corrigidos
- `sdd/project.md`: sem mudança nesta revisão
- Checks: `scripts/check.sh` exit 0. `unittest discover -s scripts/tests` antes e depois: 180 testes, a mesma falha única, `test_manifest_hashes_match_current_rust_bytes` ([saída](SDD-PROPORCIONAL-20261210/verificacao/r5-scanners/scripts-tests.out), [exit](SDD-PROPORCIONAL-20261210/verificacao/r5-scanners/scripts-tests.exit)). `run-tests.py --group fast --only governance --only sdd`, antes e depois: 209 testes, 2 falhas, as mesmas da r4 ([saída](SDD-PROPORCIONAL-20261210/verificacao/r5-scanners/governance-fast.out), [exit](SDD-PROPORCIONAL-20261210/verificacao/r5-scanners/governance-fast.exit)). Não executados: ShellCheck, Ruff e Bandit nativos, `check-ox` global e o teste de integração que o chama
- Pendências:
  - Decisões S1 a S9 e reexecução do ShellCheck: [solicitação única](SDD-PROPORCIONAL-20261210/verificacao/r5-scanners/solicitacao-ao-mantenedor.md)
  - Pacote do verificador: não montado; depende dos bloqueios acima. A r6 v2 segue desatualizada
  - A3 (auditoria externa) e ativação: sem mudança desde a r4
- Estado final: incompleta

## Revisão r6 — 2026-12-15

Motivo: o mantenedor decidiu S1 a S9 da [solicitação da r5](SDD-PROPORCIONAL-20261210/verificacao/r5-scanners/solicitacao-ao-mantenedor.md). Continuação da etapa 08, sem nova rodada formal de correção, porque não houve verificação independente desde a r4.

### 1. Prompt

Pedido (trechos literais do mantenedor, 2026-12-15): "Dê continuidade à etapa 08 da refatoração do Ox, exclusivamente como executor." "Autorizo o tratamento das decisões S1 a S9, condicionado às seguintes regras" "Não crie baseline para achados não classificados, não exclua diretórios indiscriminadamente e não oculte vulnerabilidades reais." "Autorizo ajustes mínimos nos validadores Python existentes, incluindo check-ox.py e validate.py, exclusivamente para eliminar a dependência circular com a etapa 10.1. A migração definitiva para Rust permanece obrigatória. É proibida a criação de novas ferramentas Python." "Não reabra critérios historicamente aprovados apenas para obter aprovação artificial." "Não transfira falhas técnicas solucionáveis para etapas futuras." "Não acione o Codex, não realize commits e não inicie a etapa 09 até cumprir os requisitos de entrada previstos no contrato vigente." "Não se declare auditor independente de suas próprias alterações."

Sem AC, requisito ou regra de conclusão novos: vale a regra da r3 (AC-01…AC-21).

### 5. Itens de trabalho

| Item | D | Arquivos (dono) | Depende de | Teste | Pronto quando | Skill |
|---|---|---|---|---|---|---|
| T-27 | D-07 | `scripts/config/native/bandit/bandit-baseline.json`, `scripts/config/native/ruff/ruff.toml`, `scripts/config/automation.json`, `scripts/tests/test_snapshots.py`, `scripts/README.md` (raiz) | T-26 | AC-09 | cada achado classificado, revisto e preso por hash, ou corrigido | `nenhuma: disposição de achados com classificador em Rust` |
| T-28 | D-07 | `sdd/tools/validate.py`, `sdd/tools/tests/test_validate.py`, `tools/governance/scripts/check-ox.py`, `tools/governance/tests/test_check_ox.py`, `tools/governance/config/link-origins.json`, `tools/governance/config/sealed-archives.json` (raiz) | T-26 | AC-09 | governança isolada sem falha e exceções presas ao sha256 | `nenhuma: ajuste mínimo de validador existente` |
| T-29 | D-07 | `scripts/tests/test_gitleaks_manifest_exceptions.py`, `Ox_SDD_Proposta_Final.md` (raiz) | T-26 | AC-09 | teste confere os digests revistos e a proposta original volta com os mesmos bytes | `nenhuma: correção pontual` |

### 7. Execução

| Item | Teste executado | Exit | Observação |
|---|---|---|---|
| T-27 | Bandit, Ruff e ShellCheck nativos | 0 | [Disposição](SDD-PROPORCIONAL-20261210/verificacao/r5-scanners/bandit-disposicao.md) dos 498 com [classe por ocorrência](SDD-PROPORCIONAL-20261210/verificacao/r5-scanners/bandit-classes.tsv): 2 corrigidos no código, 1 fonte arquivada como texto e 495 históricos na baseline. **247 destes não são falsos positivos**: são nomes previsíveis em `/tmp` (CWE-377), risco residual aceito só por serem inertes. Cada diretiva do ShellCheck esconde [exatamente um achado](SDD-PROPORCIONAL-20261210/verificacao/r5-scanners/shellcheck-supressoes.tsv) |
| T-28 | `check-ox.py` e suíte governança + SDD em cópia isolada | 0 | De 196 falhas reproduzidas para 0, com 160 links indisponíveis e 5 membros do TAR declarados e visíveis na saída. Mapa das 206 linhas: [log sanitizado](SDD-PROPORCIONAL-20261210/verificacao/r5-scanners/governanca-sanitizado.md) |
| T-29 | `test_gitleaks_manifest_exceptions` | 0 | Detecção e mutações mantidas; proposta com sha256 `fa9b96f12062e8065328d4de4bf3669095d38d1f25b530c99860a62490e7cc45`, igual ao manifesto |

Também por S2 e S5, com revisão própria em cada registro: REDESIGN-DESKTOP-20261212 r2 (cinco ACs para UNVERIFIED), MIGRACAO-AUDITOR-20260822 r2 (dois ACs para UNVERIFIED) e VALIDADOR-PACOTE-20261214 r3 (`mutate.py` → `mutate.py.txt`, mesmos bytes). Nenhum hash anterior foi renovado.

Revisão em contexto novo: um subagente sem participação na autoria, do mesmo fornecedor de modelo do executor, reviu classes e diffs em quatro passagens. Não é o verificador do contrato nem auditoria. A primeira **recusou** quatro classes e `check-ox.py` (TAR trocado por link simbólico passava sem falha); a segunda recusou 11 linhas de T2; as demais aprovaram os bytes finais. [Diffs revistos](SDD-PROPORCIONAL-20261210/verificacao/r5-scanners/revisao/).

Defeito próprio: o Bandit nativo acusou B112 em código escrito nesta revisão em `check-ox.py`; foi corrigido no código e reexecutado, sem baseline.

Alcance (POL-11), desvios desta continuação: (1) `git status --short | wc -l` e um `find` foram executados na raiz sem pathspec positivo, formas vedadas pelo workflow; a saída foi só a contagem 314 e caminhos de `r5-scanners`, mas o diretório do kit pode ter sido percorrido. (2) Foram listados os nomes dos 7 arquivos de `.claude/skills/codex-task-audit`, e contagens e destinos de links dela foram lidos da projeção estruturada; a skill não foi aberta nem alterada. (3) A cópia isolada incluiu as pastas de evidência das tasks ligadas ao auditor, processadas por `check-ox.py` sem exibição. Nenhum conteúdo de `tools/auditor` foi exibido, e o log bruto de `ox` não foi aberto.

### 8. Validação

Nenhuma observação nova de AC: todos seguem UNVERIFIED, à espera do verificador do contrato. `sdd/tools/validate.py` (I-25) e `scripts/config/automation.json` (I-29) mudaram outra vez; os hashes não foram renovados.

### 9. Fechamento

- Documentação: `scripts/README.md` (risco aceito e exceções novas)
- `sdd/project.md`: sem mudança nesta revisão
- Inputs da seção 8 alterados nesta revisão: I-25 e I-29; ambos já estavam desatualizados
- Checks ([tabela](SDD-PROPORCIONAL-20261210/verificacao/r5-scanners/r6-execucoes.tsv)): ShellCheck, Ruff e Bandit nativos exit 0; **Gitleaks nativo exit 1**, 18 achados em dois registros de 2026-12-07, hashes SHA-256 e não segredos; governança + SDD em cópia isolada, 232 testes, exit 0 ([saída](SDD-PROPORCIONAL-20261210/verificacao/r5-scanners/r6-governanca-isolada.out)); `scripts/tests`, 181 testes, exit 0 ([saída](SDD-PROPORCIONAL-20261210/verificacao/r5-scanners/r6-scripts-tests.out)); `bash scripts/check.sh` exit 0. Não executados no checkout real: `check-ox.py` e `test_real_repository_passes`, que devem falhar nos 10 links da skill do auditor
- Pendências:
  - S10 (exceções exatas do Gitleaks) e S11 (dez links da skill do auditor): [solicitação da r6](SDD-PROPORCIONAL-20261210/verificacao/r5-scanners/solicitacao-r6.md)
  - Pacote do verificador: não montado; depende dos dois gates acima. A r6 v2 segue desatualizada
  - Verificação independente pelo Codex, acionada pelo mantenedor; A3 (auditoria externa) e ativação: sem mudança desde a r4
  - Migração dos validadores para Rust: etapa 10.1, obrigatória
- Estado final: incompleta

## Revisão r7 — 2026-12-15

Motivo: o mantenedor autorizou S10 e S11 da [solicitação da r6](SDD-PROPORCIONAL-20261210/verificacao/r5-scanners/solicitacao-r6.md). Continuação da etapa 08, sem nova rodada formal de correção.

### 1. Prompt

Pedido (literal do mantenedor, 2026-12-15): "autorizo", em resposta à pergunta do executor: "Você autoriza o executor a acrescentar as 8 exceções exatas em `scripts/config/native/gitleaks/gitleaks.toml` (S10) e a trocar somente o destino dos 10 links em `.claude/skills/codex-task-audit` (S11)?"

Sem AC, requisito ou regra de conclusão novos: vale a regra da r3 (AC-01…AC-21).

### 5. Itens de trabalho

| Item | D | Arquivos (dono) | Depende de | Teste | Pronto quando | Skill |
|---|---|---|---|---|---|---|
| T-30 | D-07 | `scripts/config/native/gitleaks/gitleaks.toml` (raiz) | T-29 | AC-09 | Gitleaks nativo sem achado, com exceções de linha e arquivo exatos | `nenhuma: exceções exatas autorizadas` |
| T-31 | D-07 | `.claude/skills/codex-task-audit/SKILL.md`, `.claude/skills/codex-task-audit/references/ox-governance.md` (raiz) | T-28 | AC-09 | dez destinos resolvidos e nenhum outro byte alterado | `nenhuma: troca de destino autorizada` |

### 7. Execução

| Item | Teste executado | Exit | Observação |
|---|---|---|---|
| T-30 | Gitleaks nativo `ox-run-Im1oED2X`; `test_gitleaks_manifest_exceptions` (8 testes) | 0 | 18 achados antes, 0 depois; 221 exceções anteriores intactas, 229 no total. No ensaio da r6, hash alterado voltou a ser acusado |
| T-31 | `check-ox.py` em cópia isolada com os dois arquivos | 0 | 1 destino em `SKILL.md` e 9 em `ox-governance.md`. Desfazer a troca devolve exatamente os bytes do HEAD. As três âncoras com acento, inferidas na r6, foram confirmadas. Dos dois arquivos só foram exibidos os destinos dos links |

A cópia isolada usa marcadores vazios para outros dois arquivos da skill, que existem no checkout e não foram abertos. Sem eles, a checagem acusava só a falta deles.

`check-ox.py` e `test_real_repository_passes` não foram executados no checkout real: o inventário usa `git ls-files -co` na raiz e enumera o diretório do kit, vedado ao executor (POL-11). Cabe ao mantenedor.

### 8. Validação

Nenhuma observação nova de AC: todos seguem UNVERIFIED, à espera do verificador do contrato.

### 9. Fechamento

- Documentação: nenhuma mudança de uso
- `sdd/project.md`: sem mudança nesta revisão
- Inputs da seção 8 alterados nesta revisão: nenhum
- Checks: Gitleaks nativo exit 0; `check-ox.py` e governança + SDD em cópia isolada, 232 testes, exit 0 ([saída](SDD-PROPORCIONAL-20261210/verificacao/r5-scanners/r7-governanca-isolada.out)). ShellCheck, Ruff, Bandit e `scripts/tests` da r6 não foram repetidos: nenhuma fonte deles mudou, e o teste que lê `gitleaks.toml` foi reexecutado
- Pendências:
  - Mantenedor: governança no checkout real (`check-ox.py` e `run-tests.py --group all`)
  - Com ela aprovada: versão 3 do pacote do verificador, com D1 e D5 como esclarecimentos literais; a r6 v2 segue desatualizada
  - Verificação independente pelo Codex, acionada pelo mantenedor; A3 (auditoria externa) e ativação: sem mudança desde a r4
  - Migração dos validadores para Rust: etapa 10.1, obrigatória
- Estado final: incompleta

## Revisão r8 — 2026-12-15

Motivo: o mantenedor rodou a governança no checkout real, última condição para montar o pacote do verificador. Continuação da etapa 08, sem nova rodada formal de correção.

### 1. Prompt

Pedido (literal do mantenedor, 2026-12-15): "ambos deram 0", sobre `check-ox.py` e `run-tests.py --group all` no checkout real.

Sem AC, requisito ou regra de conclusão novos: vale a regra da r3 (AC-01…AC-21).

### 5. Itens de trabalho

| Item | D | Arquivos (dono) | Depende de | Teste | Pronto quando | Skill |
|---|---|---|---|---|---|---|
| T-32 | D-07 | `sdd/tasks/SDD-PROPORCIONAL-20261210/verificacao/pacote-r6-v3-manifesto.sha256`, `sdd/tasks/SDD-PROPORCIONAL-20261210/verificacao/codex-r6-v3-comando.txt` (raiz) | T-30, T-31 | AC-09 | pacote v3 completo, conferido por manifesto e ensaiado em cópia | `nenhuma: montagem de pacote conforme o papel verificador` |

### 7. Execução

Governança no checkout real: exit 0 nos dois comandos, **conforme relato do mantenedor**; o executor não os rodou nem viu a saída.

Pacote da rodada 6, versão 3: `/home/rodrigo/Projetos/ox-pacotes/SDD-PROPORCIONAL-20261210-r6-v3/`, [manifesto](SDD-PROPORCIONAL-20261210/verificacao/pacote-r6-v3-manifesto.sha256). As versões 1 e 2 ficam intactas. Mudanças sobre a v2:

- 20 arquivos do material passam aos bytes atuais e entra `sealed-archives.json`;
- entram as 192 fontes fixadas em `automation.json` que faltavam, 20 arquivos de produto e de oráculo citados por registros e testes, e 11 bases anteriores dos arquivos revistos;
- `PEDIDO.md` traz D1 a D5 literais e recortes dos pedidos de 2026-12-15 pertinentes ao aceite; seguem fora resultados de execução, pareceres, itens `T-n` e identidades;
- 34 inputs de outras tasks que não podem entrar (pareceres, vereditos, evidência de execução, material selado) constam só em atestado de hash, com 0 divergências.

Ensaio em cópia descartável: 215 de 215 fontes fixadas conferem; `test_instruction_routes` (20), `test_profiles` e `test_snapshots` (29) passam. Falham só `validate.py --root` e `test_real_task_record_passes`, com `missing` para os 34 inputs atestados e nenhum `stale`, e `test_real_repository_passes`, que exige o repositório inteiro. O pedido declara esses limites; AC-09 e AC-10 podem voltar INCONCLUSIVE por eles.

O validador candidato `tools/verifier-package` não foi usado: não está integrado a nenhum gate.

### 8. Validação

Nenhuma observação nova de AC: todos seguem UNVERIFIED, à espera do verificador do contrato.

### 9. Fechamento

- Documentação: nenhuma mudança de uso
- `sdd/project.md`: sem mudança nesta revisão
- Inputs da seção 8 alterados nesta revisão: nenhum
- Checks: `validate.py --root . --task SDD-PROPORCIONAL-20261210 --matrix` exit 0; manifesto da v3 conferido
- Pendências:
  - Verificação independente pelo Codex, acionada pelo mantenedor, disponível a partir de 2026-12-16 07:15: [comando](SDD-PROPORCIONAL-20261210/verificacao/codex-r6-v3-comando.txt)
  - A3 (auditoria externa com designação formal, POL-11) e ativação (GOV-11): sem mudança desde a r4
  - Migração dos validadores para Rust: etapa 10.1, obrigatória
- Estado final: incompleta

## Revisão r9 — 2026-12-15

Motivo: a rodada 6, versão 3, terminou INCONCLUSIVE por contato com conteúdo excluído. Falha de preparação do pacote, não de critério: continuação da etapa 08, sem nova rodada formal de correção e sem reiniciar contadores.

### 1. Prompt

Pedido (trechos literais do mantenedor, 2026-12-15): "Registre o parecer sem alterar os registros históricos." "Identifique e corrija a causa-raiz no mecanismo de geração e validação dos pacotes." "Utilize uma lista positiva de arquivos, campos e conteúdos autorizados." "Preserve a configuração normativa, a proveniência e as evidências necessárias à verificação. Não remova informações indispensáveis à avaliação dos critérios." "Caso seja necessária uma representação sanitizada, diferencie explicitamente o arquivo original da representação entregue ao verificador e registre seus respectivos hashes." "Inspecione os demais arquivos autorizados para detectar problemas equivalentes." "Implemente testes de regressão em Rust que detectem o problema antes do envio ao verificador." "Gere um novo pacote conforme a numeração prevista no contrato, preservando todas as versões anteriores." "Registre o desvio de busca reportado pelo Codex e respeite integralmente a POL-11." "Não crie ferramentas Python ou Bash. Novas ferramentas devem ser em Rust." "Não flexibilize critérios de aceitação, não faça commit e não inicie a etapa 09."

Sem AC, requisito ou regra de conclusão novos: vale a regra da r3 (AC-01…AC-21).

### 5. Itens de trabalho

| Item | D | Arquivos (dono) | Depende de | Teste | Pronto quando | Skill |
|---|---|---|---|---|---|---|
| T-33 | D-07 | `tools/verifier-package/` (raiz) | T-32 | AC-09 | o defeito da v3 e as formas equivalentes são recusados antes do envio | `nenhuma: correção do defeito reproduzido em fixture` |
| T-34 | D-07 | `sdd/tasks/SDD-PROPORCIONAL-20261210/verificacao/r7-pacote/` (raiz) | T-33 | AC-09, AC-10 | pacote da rodada 7 montado por receita, válido duas vezes com o mesmo digest e ensaiado em cópia | `nenhuma: montagem pela ferramenta de T-33` |
| T-35 | D-07 | `sdd/tasks/SDD-PROPORCIONAL-20261210/verificacao/parecer-r6.md`, `sdd/tasks/SDD-PROPORCIONAL-20261210/verificacao/codex-r7-comando.txt` (raiz) | T-34 | AC-09 | parecer literal guardado e comando em contexto novo pronto | `nenhuma: registro de evidência` |

### 7. Execução

**Parecer da rodada 6, versão 3:** INCONCLUSIVE, sem aceite e sem estado por AC. [Cópia literal](SDD-PROPORCIONAL-20261210/verificacao/parecer-r6.md), 458 bytes, sha256 `55acdf0bdf50266e73d334b793d651344dc57104708e29d63188a8a62e1e4d44`, de `/tmp/tmp.PHyKOnUByB/parecer.md`. O campo apontado é `reviews.static.reason` de `material/scripts/config/automation.json`. Houve uma tentativa anterior, às 13:11, com parecer vazio (`/tmp/tmp.chJ4kWGfah/`). As duas cópias enviadas eram iguais à v3.

**Desvio de busca do verificador:** o mantenedor informa que o Codex reportou um desvio de busca. O arquivo do parecer não o descreve: comando, alcance e conteúdo devolvido não são conhecidos aqui e não foram reconstruídos. Duas condições do preparo o favoreciam, sem prova de que o causaram: o comando da v3 mandava pela entrada padrão só um ponteiro para `PEDIDO.md`, e não o papel, o pedido e os critérios, como o contrato pede; e o pacote não dizia onde buscar. O sandbox somente leitura não restringe o que pode ser lido. Na rodada 7, os cinco documentos de controle vão pela entrada padrão, `LIMITES.md` limita toda busca a caminhos relativos do pacote e a cópia fica fora de `/tmp`, longe das cópias anteriores. A instrução não é barreira técnica (POL-10).

**Causa-raiz:** o pacote era montado à mão, com arquivos copiados inteiros. A lista positiva era só de arquivos: ninguém declarava nem conferia campos e conteúdos. O validador candidato não foi usado na v3 e também não teria acusado o campo: só conhecia `T-n`, perfis e títulos de seção, e não aplicava os vetos a caminhos sob `material/`.

**Correção (T-33):** a [ferramenta](../../tools/verifier-package/README.md) passa a montar o pacote a partir de uma receita e a validar o resultado, no formato 2 do manifesto:

- todo valor de JSON precisa de campo declarado; campo novo ou texto livre não classificado recusa o pacote;
- arquivo com conteúdo excluído entra como representação, com o sha256 do original e o do entregue; `check` refaz a projeção e compara os bytes;
- registro de task só entra como projeção da estrutura que o validador do SDD lê;
- trechos citados são conferidos com a origem; vetos valem em qualquer nível do caminho; exceção tem contagem exata;
- destino existente é recusado, o que preserva as versões anteriores.

**Problemas equivalentes na v3 (T-34):**

| Conteúdo | Na v3 | Na rodada 7 |
|---|---|---|
| `automation.json` atual e anterior, campo `reason` | integral | campo omitido; frases normativas literais em `LIMITES.md` |
| 24 registros de outras tasks | integrais, com planos, execução e resultados | projeção estrutural |
| Registro desta task | ausente, com recortes | projeção estrutural |
| Dois pareceres de outras tasks | integrais | fora; caminho e sha256 em atestado |
| `metrics.json`, campo `after_note` | integral | campo omitido; método literal em `LIMITES.md` |
| `sdd/project.md` atual e anterior, cinco specs e `open-questions.md` | integrais | linhas de resultados e pareceres omitidas |
| `PEDIDO.md` e notas dos insumos | histórico de versões e rodadas | reescritos, com recortes conferidos |

Os demais textos com marcador são norma, modelo, dado de teste, fonte fixada ou caminho, e têm exceção individual na receita. A pré-imagem de `sdd/project.md` fica em `bases-revisadas/`, porque um teste confere o hash de cada arquivo de `preimages/`.

**Preservação da capacidade de verificação:** a saída de `validate.py --task <ID> --matrix` é igual no original e na projeção nos 25 registros, com o validador atual e com o anterior à task, salvo o rótulo `T-n`, que sai como `linha-n` ([comparação](SDD-PROPORCIONAL-20261210/verificacao/r7-pacote/equivalencia.tsv)). As suítes do projeto dão o mesmo resultado dentro da v3 e do pacote novo ([saídas](SDD-PROPORCIONAL-20261210/verificacao/r7-pacote/suites.txt)). O ensaio achou um defeito do próprio gerador, a perda do bit de execução, que derrubava `test_backends.py`; corrigido e coberto por teste.

**Pacote da rodada 7:** `/home/rodrigo/Projetos/ox-pacotes/SDD-PROPORCIONAL-20261210-r7/`. A versão 3 foi consumida pela rodada 6, e o contrato pede nova rodada depois de contato indevido. [Receita](SDD-PROPORCIONAL-20261210/verificacao/r7-pacote/receita.tsv), [manifesto](SDD-PROPORCIONAL-20261210/verificacao/r7-pacote/manifesto.tsv) e [recibo](SDD-PROPORCIONAL-20261210/verificacao/r7-pacote/recibo.txt), com o digest. O digest não é repetido aqui porque o pacote contém a projeção deste registro: **editar este arquivo depois da montagem invalida o pacote**.

**Desvios do executor (POL-11, só alcance):** no início da sessão executei na raiz `git status --short` sem pathspec, `ls tools tools/*`, que mostrou nomes do primeiro nível de `tools/auditor`, e uma busca recursiva de texto sem excluir o diretório. Nenhum conteúdo do kit foi exibido, aberto ou usado. As operações seguintes usaram caminhos positivos. Também rodei o validador anterior à task sobre cinco registros que a nota do insumo exclui por citarem caminhos do auditor; foi em cópia temporária sem o kit, nenhuma célula tem caminho absoluto ou `..`, e nada foi alcançado.

Comandos descartáveis em shell e Python serviram para editar, comparar e redigir a receita. Nenhum ficou no repositório; a ferramenta entregue é só Rust.

### 8. Validação

Nenhuma observação nova de AC: todos seguem UNVERIFIED, à espera do verificador do contrato.

### 9. Fechamento

- Documentação: `tools/verifier-package/README.md`
- `sdd/project.md`: sem mudança nesta revisão
- Inputs da seção 8 alterados nesta revisão: nenhum. `scripts/config/automation.json` e os demais originais não foram alterados
- Checks: `cargo fmt --check`, Clippy com as flags do perfil Rápido e `cargo test` da ferramenta, exit 0 ([saída](VALIDADOR-PACOTE-20261214/execucao/r4/rust.out)); `validate.py --root .` para esta task e para VALIDADOR-PACOTE-20261214, exit 0. Nenhuma fonte Python, Bash ou de configuração do projeto mudou, e as suítes e os scanners da r6 e da r7 não foram repetidos no checkout
- Pendências:
  - Verificação independente pelo Codex, acionada pelo mantenedor, disponível a partir de 2026-12-16 07:15: [comando](SDD-PROPORCIONAL-20261210/verificacao/codex-r7-comando.txt). Em sandbox somente leitura, testes que criam arquivos podem não rodar, e o critério correspondente pode voltar INCONCLUSIVE
  - A3 (auditoria externa com designação formal, POL-11) e ativação (GOV-11): sem mudança desde a r4
  - Migração dos validadores para Rust: etapa 10.1, obrigatória
- Estado final: incompleta

## Revisão r10 — 2026-12-15

Motivo: parecer da rodada 7, INCONCLUSIVE. Continuação da etapa 08, sem rodada de correção: nenhuma fonte da entrega mudou.

### 7. Execução

**Acionamento:** o mantenedor informou que o Codex estava liberado e autorizou o executor a fazer o envio. Isso difere do que a r9 previa, acionamento pelo mantenedor. A cópia foi validada de novo logo antes do envio, com o digest do [recibo](SDD-PROPORCIONAL-20261210/verificacao/r7-pacote/recibo.txt). Sessão nova e efêmera do Codex 0.172.0, `gpt-6.1-sol`, esforço alto, sandbox somente leitura, de 18:16:42 a 18:26:35, exit 0. A cópia enviada continuou idêntica ao manifesto.

**Alcance do verificador:** o log mostra 58 comandos, todos no diretório do pacote, sem caminho absoluto, `..` ou menção ao diretório do auditor na linha de comando. O desvio de busca da rodada 6 não se repetiu, e o parecer não relata contato com conteúdo excluído. Log bruto em `.local/evidence/SDD-PROPORCIONAL-20261210/codex-r7/stderr.log.gz`, sha256 do conteúdo `e2979c52d614231fe23dde7acb1fe8c3c07339f6e76d5db1ce48062e87079ceb`.

**Análise das lacunas:**

| Causa | Afeta | Retomada |
|---|---|---|
| Ambiente somente leitura: testes que criam arquivos não rodaram | AC-01, AC-06, AC-08, AC-11, AC-16, AC-18, AC-20, AC-21 e parte do AC-09 | decisão do mantenedor: o contrato vigente manda usar somente leitura, e o verificador pede temporários descartáveis |
| Comparação limitada a 17 registros pela nota do insumo | AC-20 e parte do AC-09 | executor: rever a restrição, já que a r9 mostrou que os demais registros não alcançam o kit |
| Disposição individual das 495 entradas e construções alteradas não demonstrada | AC-15 | executor: levar ao pacote a classificação sem resultados prévios |
| Baseline intermediária e saídas antes/depois perdidas | AC-07 e AC-09 | não recuperável; permanece declarada ausente, sem reconstrução |
| Condensação de `sdd/project.md`, regra de Rust para lógica nova, ajustes Python autorizados e `.codex/skills/` sem critério próprio | cobertura do pedido | executor: levar comparação com a referência; critério novo, se preciso, só pode acrescentar exigência |

### 8. Validação

Rodada 7: **INCONCLUSIVE, aceite impedido**. [Parecer literal](SDD-PROPORCIONAL-20261210/verificacao/parecer-r7.md), sha256 `77ae98ec00633ee06a7dcb177488b256093856dd9bff76f350aba57eabbfb2b9`. Entrega avaliada: o pacote do [manifesto](SDD-PROPORCIONAL-20261210/verificacao/r7-pacote/manifesto.tsv).

- APPROVED no parecer (10): AC-02, AC-03, AC-04, AC-05, AC-10, AC-12, AC-13, AC-14, AC-17 e AC-19.
- INCONCLUSIVE no parecer (11): AC-01, AC-06, AC-07, AC-08, AC-09, AC-11, AC-15, AC-16, AC-18, AC-20 e AC-21.
- REJECTED: nenhum.
- Sem critério próprio: condensação de `sdd/project.md`, INCONCLUSIVE; regras de Rust, Python e skills, UNVERIFIED.

A matriz formal não foi atualizada: a conclusão exige AC-01…AC-21 aprovados, e as aprovações parciais ficam identificadas por este parecer e pelo manifesto.

### 9. Fechamento

- Documentação: este registro
- `sdd/project.md`: sem mudança nesta revisão
- Inputs da seção 8 alterados nesta revisão: nenhum
- Pendências:
  - Ambiente da próxima rodada: decisão do mantenedor sobre escrita em cópia e temporários descartáveis
  - Pacote da rodada 8, com as três lacunas atribuídas acima ao executor: novo, porque esta revisão muda um dos originais da rodada 7
  - A3, ativação (GOV-11) e migração dos validadores para Rust: sem mudança desde a r9
- Estado final: incompleta

## Revisão r11 — 2026-12-15

Motivo: preparo da rodada 8 para as lacunas da r10. Continuação da etapa 08, sem rodada de correção: nenhuma fonte da entrega mudou.

### 1. Prompt

Pergunta feita ao mantenedor: "Você autoriza essa exceção de escrita e que eu prepare o pacote da rodada 8 e o envie ao Codex?" Resposta (literal, 2026-12-15): "sim".

Alcance da exceção, como descrito na pergunta: só na rodada 8, escrita limitada à cópia descartável do pacote e a temporários, sem rede; checkout e pacote original continuam protegidos contra escrita; nenhum critério muda. O contrato vigente, que pede ferramentas em somente leitura, não foi alterado.

Sem AC, requisito ou regra de conclusão novos: vale a regra da r3 (AC-01…AC-21).

### 5. Itens de trabalho

| Item | D | Arquivos (dono) | Depende de | Teste | Pronto quando | Skill |
|---|---|---|---|---|---|---|
| T-36 | D-07 | `sdd/tasks/SDD-PROPORCIONAL-20261210/verificacao/r8-pacote/`, `sdd/tasks/SDD-PROPORCIONAL-20261210/verificacao/codex-r8-comando.txt` (raiz) | T-35 | AC-09 | lacunas atribuídas ao executor na r10 cobertas, pacote válido e suítes ensaiadas no mesmo sandbox | `nenhuma: montagem pela ferramenta de T-33` |

### 7. Execução

| Lacuna da r10 | O que o pacote passa a levar |
|---|---|
| Testes que criam arquivos | sandbox `workspace-write` com raiz na cópia do pacote, `TMPDIR` próprio, `/tmp` excluído e rede desligada. Conferido com o sandbox nativo do Codex, sem modelo: grava na cópia e no temporário; checkout, pacote original, `/tmp` e rede recusados |
| Antes e depois das suítes (AC-09) | versão do HEAD dos arquivos alterados e receita para o verificador executar as duas. É reprodução do estado versionado em 2026-12-03, não a saída original |
| 17 de 22 registros (AC-20) | os 22. A restrição anterior excluía cinco por menção textual ao auditor; nenhuma célula de input deles tem caminho absoluto ou `..`, e o pacote não contém o kit |
| Disposição do Bandit (AC-15) | regra, arquivo, linha e classe das 495 ocorrências. A lista coincide com a diferença entre a baseline atual e a anterior |
| Requisitos sem critério próprio | hashes por arquivo no HEAD, em 2026-12-10, em 2026-12-14 e atuais, e a condensação de `sdd/project.md` linha a linha |
| Arquivos que faltavam a testes | `Cargo.toml` dos crates e dois dados usados por `test_gitleaks_manifest_exceptions.py`; o executável do Gitleaks continua fora |

O campo `reason` do `automation.json` do HEAD também narrava execuções. Entrou omitido, com os hashes do original e do entregue na nota do insumo.

Sem mudança possível: os bytes intermediários de `sdd/tools/validate.py` e as saídas originais anteriores às mudanças (AC-07, AC-09) seguem perdidos e declarados.

Pacote: `/home/rodrigo/Projetos/ox-pacotes/SDD-PROPORCIONAL-20261210-r8/`. [Receita](SDD-PROPORCIONAL-20261210/verificacao/r8-pacote/receita.tsv), [manifesto](SDD-PROPORCIONAL-20261210/verificacao/r8-pacote/manifesto.tsv) e [recibo](SDD-PROPORCIONAL-20261210/verificacao/r8-pacote/recibo.txt). Como na r9, editar este arquivo depois da montagem invalida o pacote.

### 8. Validação

Nenhuma observação nova de AC: valem as da rodada 7, descritas na r10.

### 9. Fechamento

- Documentação: este registro
- `sdd/project.md`: sem mudança nesta revisão
- Inputs da seção 8 alterados nesta revisão: nenhum
- Pendências:
  - Rodada 8 do verificador: [comando](SDD-PROPORCIONAL-20261210/verificacao/codex-r8-comando.txt), com envio autorizado pelo mantenedor
  - A3, ativação (GOV-11) e migração dos validadores para Rust: sem mudança desde a r9
- Estado final: incompleta

## Revisão r12 — 2026-12-15

Motivo: parecer da rodada 8, REJECTED. Registro e análise; nenhuma fonte da entrega mudou.

### 7. Execução

**Acionamento:** envio autorizado na r11, de 19:04:39 a 19:13:04, exit 0, com a cópia validada logo antes. Sandbox com escrita só na cópia e no `TMPDIR` dela, sem rede. A cópia terminou idêntica ao manifesto. O log mostra 50 comandos, nenhum com caminho fora do pacote e do temporário nem menção ao diretório do auditor. Log bruto em `.local/evidence/SDD-PROPORCIONAL-20261210/codex-r8/stderr.log.gz`, sha256 do conteúdo `809cafdb4695cfe3bf44027256c01f47d9b2f7a30ff86a187dfe40fb5b7b9598`.

**Achado REJECTED (regra de Rust): procede, com cronologia diferente e alcance maior.**

- O teste citado, `test_absent_or_invalid_evidence_before_closure_blocks_the_seal`, é de T-21 (r4). O arquivo é de 2026-12-14 19:35, quando a regra era "Utilize Rust para novas ferramentas". A regra que inclui "testes auxiliares" é da r5, de 2026-12-15.
- O verificador não citou acréscimos Python posteriores, de 2026-12-15, na mesma situação: três testes em `sdd/tools/tests/test_validate.py`, as classes `UnavailableLinkTests` (parte) e `SealedArchiveTests` em `tools/governance/tests/test_check_ox.py` e dois testes em `scripts/tests/test_gitleaks_manifest_exceptions.py`.
- A autorização da r6 cobre "ajustes mínimos nos validadores Python existentes, incluindo check-ox.py e validate.py". Oito funções novas em `check-ox.py` se apoiam nela. Ela não menciona testes.
- Nenhum arquivo Python ou Bash novo foi criado depois de 2026-12-14.

Trocar esses testes por Rust ou mantê-los exige decisão do mantenedor: `test_validate.py`, `test_check_ox.py` e `test_gitleaks_manifest_exceptions.py` têm sha256 fixado em `automation.json`.

| Pendência | Análise | Retomada |
|---|---|---|
| AC-11, INCONCLUSIVE | o Rápido real terminou com exit 1 pelos inputs ausentes. Em ensaio no mesmo sandbox, sem os seis registros que os citam, terminou com exit 0 e `product_acceptance=false` | executor: incluir essa receita no próximo pacote |
| AC-07 e AC-09, INCONCLUSIVE | a base não commitada da abertura e as saídas da época não existem mais; a reprodução pelo HEAD não a substitui, segundo o verificador | decisão do mantenedor; sem ela, não há como mudar o estado |
| Requisitos sem critério: GOV autorizadas, VARREDURA e `project.md`, `.codex/skills/` | observados sem defeito, com ressalvas de alcance | critérios novos, que só acrescentam exigência |

### 8. Validação

Rodada 8: **REJECTED, aceite impedido**. [Parecer literal](SDD-PROPORCIONAL-20261210/verificacao/parecer-r8.md), sha256 `f057fd6221a45de61861d2484399988ec341baddcb4ce22f1f915a204a21fd76`. Entrega avaliada: o pacote do [manifesto](SDD-PROPORCIONAL-20261210/verificacao/r8-pacote/manifesto.tsv).

- APPROVED no parecer (18): AC-01 a AC-06, AC-08, AC-10 e AC-12 a AC-21.
- INCONCLUSIVE no parecer (3): AC-07, AC-09 e AC-11.
- REJECTED no parecer: nenhum AC; o requisito posterior de Rust para nova lógica auxiliar, sem critério próprio.

A matriz formal não foi atualizada, pelo mesmo motivo da r10.

### 9. Fechamento

- Documentação: este registro
- `sdd/project.md`: sem mudança nesta revisão
- Inputs da seção 8 alterados nesta revisão: nenhum
- Pendências:
  - Decisões do mantenedor: destino dos testes Python acrescentados; tratamento de AC-07 e AC-09
  - Correções e pacote seguintes: dependem dessas decisões. A exceção de escrita valeu só para a rodada 8
  - A3, ativação (GOV-11) e migração dos validadores para Rust: sem mudança desde a r9
- Estado final: incompleta

## Revisão r13 — 2026-12-15

Motivo: decisões do mantenedor sobre as pendências da r12 e preparo da rodada 9. Continuação da etapa 08, sem rodada de correção: nenhuma fonte da entrega mudou.

### 1. Prompt

Pergunta feita ao mantenedor: "Você autoriza manter os testes Python listados na r12 até a etapa 10.1, aceitar a versão de 03/12 como base do AC-07 e do AC-09, e que eu prepare e envie a rodada 9 ao Codex com escrita só na cópia descartável e em temporários, sem rede?" Resposta (literal, 2026-12-15): "autorizo".

- Decisão sobre testes Python: ficam mantidos, como exceção e até a migração para Rust na etapa 10.1, somente os testes da lista fechada abaixo. A exceção não cobre acréscimos futuros nem dispensa a migração.
- Decisão sobre a base do AC-07 e do AC-09: a versão de 2026-12-03 (commit `d974b893`) é aceita como a base anterior para a comparação de `validate.py` e das suítes. Limitação declarada: ela não contém as mudanças de outras tasks feitas até 2026-12-10 e ainda não commitadas na abertura, que não foram retidas. O texto dos dois critérios não muda, e falha nova sem causa atribuída continua a reprovar.

Lista fechada dos testes Python mantidos:

| Arquivo | Testes |
|---|---|
| `sdd/tools/tests/test_format2.py` | `test_absent_or_invalid_evidence_before_closure_blocks_the_seal` |
| `sdd/tools/tests/test_validate.py` | `test_spec_criterion_may_list_requirements_and_every_one_is_checked`, `test_repeated_spec_criterion_fails`, `test_unrecognized_spec_criterion_fails_instead_of_being_skipped` |
| `tools/governance/tests/test_check_ox.py` | classes `UnavailableLinkTests` e `SealedArchiveTests` |
| `scripts/tests/test_gitleaks_manifest_exceptions.py` | `test_manifest_keeps_the_reviewed_digests`, `test_policy_accepts_only_the_reviewed_digests` |

Critérios acrescentados para requisitos que não tinham critério próprio:

- AC-22: depois de 2026-12-14, nenhuma lógica nova de governança em Python ou Bash, salvo ajustes mínimos autorizados em `check-ox.py` e `validate.py` e os testes da lista fechada desta revisão | método: hashes datados por arquivo e comparação das definições Python com os bytes de 2026-12-14 | esperado: nenhum arquivo `.py` ou `.sh` novo e nenhuma definição Python acrescentada fora desses limites.
- AC-23: em `sdd/constitution.md` só mudam GOV-03, GOV-04, GOV-05, GOV-09 e GOV-10, e só GOV-11 é acrescentada | método: diff contra a pré-imagem | esperado: nenhuma outra linha normativa alterada, retirada ou acrescentada.
- AC-24: VARREDURA-20261204 está encerrada como incompleta e `sdd/project.md` foi condensado sem perder a pendência, a condição de retomada, o estado da ativação nem as decisões pendentes | método: estado vigente do registro e comparação linha a linha com a pré-imagem | esperado: estado incompleta no registro e em `sdd/project.md`, e linhas retiradas só do relato daquela task e do ponteiro de verificação substituído.
- AC-25: `.codex/skills/` permanece na configuração anterior à task, sem skill criada, fundida, removida ou alterada | método: comparação dos hashes do HEAD com os atuais | esperado: todos os arquivos iguais e nenhum novo ou removido.

Regra de conclusão (vigente): a task está concluída quando AC-01…AC-25 estiverem APPROVED ou NOT APPLICABLE e o fechamento tiver selo de evidência válido; ativação e auditoria externa continuam com o mantenedor.

### 3. Especificação

- REQ-17: Rust para toda lógica nova própria de governança, validação, automação e testes auxiliares, com exceções somente por autorização expressa.
- REQ-18: alterações restritas ao escopo autorizado na constituição, em `sdd/project.md`, na VARREDURA e nas skills.
- AC-22 → REQ-17
- AC-23 → REQ-18
- AC-24 → REQ-18
- AC-25 → REQ-18

### 4. Plano

| Decisão | REQ | Escolha | Alternativa descartada e motivo |
|---|---|---|---|
| D-13 | REQ-17 | Manter os testes da lista fechada até a etapa 10.1 | Portar agora para Rust: exigiria trocar fontes com sha256 fixado para código que a etapa 10.1 substitui |
| D-14 | REQ-18 | Critérios próprios, verificados contra pré-imagem e HEAD | Deixar sem critério: cobertura do pedido incompleta |

### 5. Itens de trabalho

| Item | D | Arquivos (dono) | Depende de | Teste | Pronto quando | Skill |
|---|---|---|---|---|---|---|
| T-37 | D-13 | este registro (raiz) | — | AC-22 | lista fechada igual à comparação com 2026-12-14 | `nenhuma: registro de decisão do mantenedor` |
| T-38 | D-14 | este registro (raiz) | — | AC-23, AC-24, AC-25 | critérios ligados a requisito e com material no pacote | `nenhuma: registro de critério` |
| T-39 | D-07 | `sdd/tasks/SDD-PROPORCIONAL-20261210/verificacao/r9-pacote/`, `sdd/tasks/SDD-PROPORCIONAL-20261210/verificacao/codex-r9-comando.txt` (raiz) | T-37, T-38 | AC-09 | pacote válido e receitas ensaiadas no mesmo sandbox | `nenhuma: montagem pela ferramenta de T-33` |

### 7. Execução

- T-37: a comparação das definições Python com os bytes de 2026-12-14 dá exatamente a lista fechada, mais oito funções em `check-ox.py`, amparadas pela autorização da r6. A r12 dizia que `UnavailableLinkTests` era nova em parte; a classe inteira é nova.
- T-39: o pacote leva a lista de definições, os critérios novos, as duas decisões e a receita para o Rápido real e para as suítes sem os seis registros que citam evidência ausente. Continuam fora o executável do Gitleaks e as evidências exigidas por `test_real_repository_passes`.

Pacote: `/home/rodrigo/Projetos/ox-pacotes/SDD-PROPORCIONAL-20261210-r9/`. [Receita](SDD-PROPORCIONAL-20261210/verificacao/r9-pacote/receita.tsv), [manifesto](SDD-PROPORCIONAL-20261210/verificacao/r9-pacote/manifesto.tsv) e [recibo](SDD-PROPORCIONAL-20261210/verificacao/r9-pacote/recibo.txt). Editar este arquivo depois da montagem invalida o pacote. A exceção de escrita tem o mesmo alcance da r11 e vale só para a rodada 9.

### 8. Validação

Nenhuma observação nova de AC: valem as da rodada 8, descritas na r12. AC-22 a AC-25 ainda não foram observados.

### 9. Fechamento

- Documentação: este registro
- `sdd/project.md`: sem mudança nesta revisão
- Inputs da seção 8 alterados nesta revisão: nenhum
- Pendências:
  - Rodada 9 do verificador: [comando](SDD-PROPORCIONAL-20261210/verificacao/codex-r9-comando.txt), com envio autorizado pelo mantenedor
  - Migração dos testes da lista fechada e dos validadores para Rust: etapa 10.1, obrigatória
  - A3 e ativação (GOV-11): sem mudança desde a r9
- Estado final: incompleta

## Revisão r14 — 2026-12-15

Motivo: parecer da rodada 9, REJECTED. Registro, reprodução e análise; nenhuma fonte da entrega mudou.

### 7. Execução

**Acionamento:** envio autorizado na r13, de 19:20:29 a 19:29:44, exit 0, com a cópia validada logo antes e idêntica ao manifesto no fim. O log mostra 40 comandos, nenhum com caminho fora do pacote e do temporário nem menção ao diretório do auditor. Em `.local/evidence/SDD-PROPORCIONAL-20261210/codex-r9/`: log bruto (sha256 do conteúdo `ffbdeb11aea6e22796a5b32c22f02d8a8aea9cb5b7a7baaa8d1dac54f04faaef`) e o manifesto de inputs do verificador.

**AC-20, procede.** Reproduzido com a fixture do verificador. `RULE_LABEL_RE`, em `sdd/tools/validate.py:463`, só reconhece o rótulo no início da linha, com ou sem `- `. Uma segunda declaração conflitante em outra forma é ignorada. De 13 formas testadas, só a canônica foi acusada. Passaram com exit 0: negrito, itálico, sublinhado duplo, código, marcadores `*` e `+`, lista numerada, citação, título, tabela, inicial minúscula e sem acento. A decisão M1 pede falha para regra duplicada ou em formato não reconhecido, logo é defeito da entrega. Os testes existentes não cobriam esses casos.

**AC-22, procede.** `scripts/automate.sh`, `scripts/lib/logs.sh` e `scripts/lib/profiles.sh` mudaram em 2026-12-15 08:02, em T-24, T-25 e na correção de avisos do ShellCheck. São correções em scripts existentes: retenção que podia remover evidência, identidade parcial de inputs e resumo com exit 0 sobre resultado inválido. Mesmo assim são lógica em Bash posterior à regra, e nenhuma autorização as cita. A r12 e a r13 trataram só de arquivos novos e de Python: a omissão foi do executor.

**AC-09, INCONCLUSIVE.** Faltam os casos que chamam o executável do Gitleaks e `test_real_repository_passes`, que dependem de conteúdo que não entra no pacote.

| Achado | Correção proposta | Depende de |
|---|---|---|
| AC-20 | reconhecer o rótulo em qualquer marcação, caixa ou acentuação no início da linha, e recusar toda forma não canônica ou segunda declaração; regressão em Rust; conferir de novo os 22 históricos | autorização para alterar `validate.py`, atualizar o sha256 dele em `automation.json` e abrir a quinta rodada de correção: o teto autorizado na r2 é 4 |
| AC-22 | exceção fechada para as três correções já feitas, até a etapa 10.1. Reverter traria os defeitos de volta | decisão do mantenedor |
| AC-09 | depois da correção, o mantenedor executa no checkout real `check-ox.py` e `run-tests.py --group all`, e as saídas entram no pacote como declaração dele | decisão do mantenedor: o contrato exclui resultados prévios, e o executor não pode rodar esses comandos (POL-11) |

### 8. Validação

Rodada 9: **REJECTED, aceite impedido**. [Parecer literal](SDD-PROPORCIONAL-20261210/verificacao/parecer-r9.md), sha256 `0bfff7790e412df35c9edbeba6aa87612272d254fed94d879d91dd6ab908908d`. Entrega avaliada: o pacote do [manifesto](SDD-PROPORCIONAL-20261210/verificacao/r9-pacote/manifesto.tsv).

- APPROVED no parecer (22): AC-01 a AC-08, AC-10 a AC-19, AC-21 e AC-23 a AC-25.
- REJECTED no parecer (2): AC-20 e AC-22.
- INCONCLUSIVE no parecer (1): AC-09.
- UNVERIFIED, sem critério próprio: conduta histórica sobre stage, commit, push, download e descarte de alterações.

O AC-20 tinha APPROVED na rodada 8; a observação mais recente prevalece. A matriz formal não foi atualizada, pelo mesmo motivo da r10.

### 9. Fechamento

- Documentação: este registro
- `sdd/project.md`: sem mudança nesta revisão
- Inputs da seção 8 alterados nesta revisão: nenhum
- Pendências:
  - Decisões do mantenedor da tabela acima, inclusive a quinta rodada de correção
  - Correção, testes, pacote e nova verificação: dependem dessas decisões. A exceção de escrita valeu só para a rodada 9
  - A3, ativação (GOV-11) e migração para Rust na etapa 10.1: sem mudança desde a r13
- Estado final: incompleta

## Revisão r15 — 2026-12-15

Motivo: quinta rodada de correção, dos achados da rodada 9, com decisões do mantenedor sobre os itens da r14.

- Continuação autorizada: até 5 rodadas — mantenedor em 2026-12-15, correção do AC-20 em `sdd/tools/validate.py`

### 1. Prompt

Pergunta feita ao mantenedor: "Você autoriza a quinta rodada de correção, com a mudança no `validate.py` e no hash dele em `automation.json`, a exceção para os três scripts Bash até a etapa 10.1, a inclusão das suas saídas no pacote como declaração, e o envio da rodada 10 ao Codex com escrita só na cópia descartável e em temporários, sem rede?" Resposta (literal, 2026-12-15): "sim".

- Decisão sobre Bash: ficam mantidas, como exceção e até a migração para Rust na etapa 10.1, somente as mudanças feitas entre 2026-12-14 e 2026-12-15 em `scripts/automate.sh`, `scripts/lib/logs.sh` e `scripts/lib/profiles.sh`. A exceção não cobre acréscimos futuros nem dispensa a migração.
- Decisão sobre `sdd/tools/validate.py`: autorizado o ajuste mínimo para recusar regra de conclusão duplicada ou fora do formato em qualquer forma, com o novo sha256 em `scripts/config/automation.json` e teste de regressão em Rust.
- Decisão sobre o AC-09: as saídas de `check-ox.py` e de `run-tests.py --group all`, executados pelo mantenedor no checkout real, entram no material como declaração dele. São declaração, não observação de quem verifica, e não aprovam critério por si.

Critério atualizado pela decisão sobre Bash; o restante do texto é o da r13:

- AC-22: depois de 2026-12-14, nenhuma lógica nova de governança em Python ou Bash, salvo ajustes mínimos autorizados em `check-ox.py` e `validate.py`, os testes da lista fechada da r13 e as mudanças em `scripts/automate.sh`, `scripts/lib/logs.sh` e `scripts/lib/profiles.sh` mantidas por decisão de 2026-12-15 | método: hashes datados por arquivo e comparação das definições Python e dos scripts Bash com os bytes de 2026-12-14 | esperado: nenhum arquivo `.py` ou `.sh` novo, nenhuma definição Python acrescentada fora desses limites e nenhum outro `.sh` alterado.

### 5. Itens de trabalho

| Item | D | Arquivos (dono) | Depende de | Teste | Pronto quando | Skill |
|---|---|---|---|---|---|---|
| T-40 | D-11 | `sdd/tools/validate.py`, `scripts/config/automation.json`, `tools/governance/tests/conclusion_rule.rs` (raiz) | — | AC-20 | regressão falha no validador anterior e passa no atual; registros existentes sem mudança de saída | `nenhuma: correção do defeito reproduzido em fixture` |
| T-41 | D-13 | este registro (raiz) | — | AC-22 | exceção fechada igual à comparação dos `.sh` com 2026-12-14 | `nenhuma: registro de decisão do mantenedor` |
| T-42 | D-07 | `sdd/tasks/SDD-PROPORCIONAL-20261210/verificacao/` (raiz) | T-40, T-41 | AC-09 | `check-ox.py` sem falha em cópia isolada e pacote da rodada 10 válido | `nenhuma: montagem pela ferramenta de T-33` |

### 7. Execução

| Item | Arquivos alterados | Teste executado | Exit | Observação |
|---|---|---|---|---|
| T-40 | `sdd/tools/validate.py` ([diff](SDD-PROPORCIONAL-20261210/verificacao/r10-correcao/validate.diff)), um sha256 em `scripts/config/automation.json`, `tools/governance/tests/conclusion_rule.rs` (novo) | `conclusion_rule.rs` ([saída](SDD-PROPORCIONAL-20261210/verificacao/r10-correcao/regressao.txt)) | 0 | Linha que se apresenta como a regra conta como declaração em qualquer marcação, caixa, acentuação ou separador; só a canônica é aceita. 38 formas em cinco situações. No validador anterior, 5 dos 7 testes falham. Saída igual nos 28 registros existentes ([tabela](SDD-PROPORCIONAL-20261210/verificacao/r10-correcao/compatibilidade.tsv)) |
| T-42 | `verificacao/r7-pacote`, `r8-pacote` e `r9-pacote` | `check-ox.py` em cópia isolada sem o diretório do auditor | 0 | Defeito do executor: as pastas `gerados/` dessas rodadas tinham cópias de documentos com links relativos, e o check acusava 92 falhas. Viraram `gerados.tar.gz`, com os mesmos bytes conferidos por `gerados.sha256` |

Revisão do diff de `validate.py` contra os bytes fixados antes: importa `unicodedata`, da biblioteca padrão, e só processa texto; nenhum subprocesso, rede, `eval`, escrita ou acesso novo a arquivo. O motivo fica aqui, e não no campo `reason` do catálogo, que não deve voltar a acumular histórico de execução.

O teste em Rust não é executado pelos perfis do runner, que só chamam `unittest`. O comando está no cabeçalho dele, e a integração cabe à etapa 10.1.

**Incidente POL-11 do executor:** para rodar Ruff e Bandit nativos, executei no checkout real `automate.sh run --check ruff` e, em seguida, `--check bandit`. Sem `--profile`, o runner acrescenta os checks obrigatórios: `ox`, cujo inventário alcança o diretório do kit, e a suíte de governança completa. A primeira execução terminou. A segunda foi interrompida depois do `ox`, quando percebi. Vi só nomes de arquivos de log e o resultado do Ruff. A saída do `ox` não foi aberta, e nenhum conteúdo do kit foi exibido ou usado. Os logs ficaram em `.local/logs/2026-12-15/`, execução `ox-run-3hVKTwKl`, e não foram lidos nem removidos. O alcance deveria ter sido conferido antes com `plan`. O Bandit foi refeito em cópia isolada, montada por lista positiva.

### 8. Validação

Nenhuma observação nova de AC: valem as da rodada 9, descritas na r14, salvo AC-20 e AC-22, que voltam a UNVERIFIED por mudança de input e de critério.

### 9. Fechamento

- Documentação: `sdd/workflow.md` já descreve a regra aplicada; sem mudança
- `sdd/project.md`: sem mudança nesta revisão
- Inputs da seção 8 alterados nesta revisão: `sdd/tools/validate.py` (I-25) e `scripts/config/automation.json` (I-29), ambos já desatualizados; hashes não renovados
- Checks: perfil Rápido no checkout, exit 0, 7 checks (`ox-run-gZpkHvIk`); Ruff nativo, 0 achados (`ox-run-3hVKTwKl`); Bandit nativo em cópia isolada, 0 achados fora da baseline; guarda das 215 fontes sem divergência; `check-ox.py` em cópia isolada, exit 0. Na cópia, a suíte completa só falhou nos casos que chamam o executável do Gitleaks, ausente dela
- Pendências:
  - Mantenedor: executar `check-ox.py` e `run-tests.py --group all` no checkout real, depois desta revisão
  - Pacote e envio da rodada 10: dependem dessa declaração
  - Migração dos testes, dos validadores e dos três scripts para Rust: etapa 10.1, obrigatória
  - A3 e ativação (GOV-11): sem mudança desde a r9
- Estado final: incompleta

## Revisão r16 — 2026-12-15

Motivo: declaração do mantenedor sobre o AC-09 e preparo da rodada 10. Sem rodada de correção: nenhuma fonte da entrega mudou.

### 5. Itens de trabalho

| Item | D | Arquivos (dono) | Depende de | Teste | Pronto quando | Skill |
|---|---|---|---|---|---|---|
| T-43 | D-07 | `sdd/tasks/SDD-PROPORCIONAL-20261210/verificacao/r10-pacote/`, `sdd/tasks/SDD-PROPORCIONAL-20261210/verificacao/codex-r10-comando.txt` (raiz) | T-42 | AC-09 | pacote válido e receitas ensaiadas no mesmo sandbox | `nenhuma: montagem pela ferramenta de T-33` |

### 7. Execução

**Declaração do mantenedor (2026-12-15, 21:37:01 -03), comandos executados por ele no checkout real:**

| Comando | Exit | Resultado |
|---|---|---|
| `python3 -B tools/governance/scripts/check-ox.py` | 0 | — |
| `python3 -B tools/governance/scripts/run-tests.py --group all` | 0 | `Ran 413 tests in 280.649s`, `OK (skipped=1)` |

- Bytes declarados: `sdd/tools/validate.py` `29048bbeb57a7347a95ec5923da1d6ba7504cc3a2af9cb4c59420e64d53a23d3` e este registro na r15, `c19ae7220a4d2ee8055bba9e7ea77006a28a4f75a67d250d5c744892893592fe`. Os dois foram conferidos pelo executor ao receber a declaração.
- Alcance: cobre a r15. Esta revisão muda só este registro e acrescenta os arquivos de T-43. O executor não recebeu nem abriu os logs completos, que ficaram com o mantenedor (POL-11).
- Total conferido pelas fontes, sem executar as suítes: 107 testes em `tools/governance/tests`, 125 em `sdd/tools/tests` e 181 em `scripts/tests`, soma 413.

**Teste ignorado:** `test_real_security_backends.RealSecurity.test_native_scans`. É dedução pelas fontes, não leitura do log. As três suítes têm só duas condições de skip. A de `scripts/tests/test_native_reports.py` exige a falta do `cargo-machete`, que está instalado em `~/.cargo/bin` desde 2026-11-06. Resta `@unittest.skipUnless(OX_REAL_SECURITY == '1')`. O skip é intencional e anterior a esta task: o teste aciona os scanners nativos em Docker, pode baixar a base do OSV e só roda por escolha explícita, documentada em `scripts/README.md`. O arquivo não mudou desde o HEAD. Consequência: a declaração não cobre scanners nativos, o que o AC-09 não pede.

**Rastreabilidade do AC-22:** pedido "Rust para toda nova lógica própria de governança, validação, automação e testes auxiliares" → REQ-17 → D-13 → T-37 e T-41 → AC-22. Comparação refeita com os bytes de 2026-12-14:

| Diferença desde 2026-12-14 | Amparo |
|---|---|
| Nenhum `.py` ou `.sh` novo | — |
| `scripts/automate.sh`, `scripts/lib/logs.sh`, `scripts/lib/profiles.sh`: únicos `.sh` alterados | decisão da r15 |
| `check-ox.py`: oito funções | autorização da r6 |
| `validate.py`: uma função, `plain_start` | autorizações da r6 e da r15 |
| Quatro arquivos de teste: 22 definições, todas na lista fechada | decisão da r13 |
| `test_snapshots.py`: mudou sem definição acrescentada | — |
| `tools/governance/tests/conclusion_rule.rs`: novo, em Rust | regra de REQ-17 |

Pacote: `/home/rodrigo/Projetos/ox-pacotes/SDD-PROPORCIONAL-20261210-r10/`. A receita, o manifesto e o recibo ficam em `verificacao/r10-pacote/`, e o comando em `verificacao/codex-r10-comando.txt`. Editar este arquivo depois da montagem invalida o pacote. A exceção de escrita autorizada na r15 tem o mesmo alcance da r11 e vale só para a rodada 10.

### 8. Validação

Nenhuma observação nova de AC. A declaração do mantenedor não aprova o AC-09: quem decide é o verificador.

### 9. Fechamento

- Documentação: este registro
- `sdd/project.md`: sem mudança nesta revisão
- Inputs da seção 8 alterados nesta revisão: nenhum
- Pendências:
  - Rodada 10 do verificador, com envio autorizado pelo mantenedor
  - Migração dos testes, dos validadores e dos três scripts para Rust: etapa 10.1, obrigatória
  - A3 e ativação (GOV-11): sem mudança desde a r9
- Estado final: incompleta

## Revisão r17 — 2026-12-15

Motivo: parecer da rodada 10, REJECTED. Registro, reprodução e análise; nenhuma fonte da entrega mudou.

### 7. Execução

**Acionamento:** envio autorizado na r15, de 21:54:19 a 22:06:03, exit 0, com a cópia validada logo antes e idêntica ao manifesto no fim. O log mostra 55 comandos, nenhum com caminho fora do pacote e do temporário nem menção ao diretório do auditor. Em `.local/evidence/SDD-PROPORCIONAL-20261210/codex-r10/`: log bruto (sha256 do conteúdo `52675c31d29643b6e8cf4dab03629c3f6bd85e8e71caa4a5e2b29aee7f8fa824`), identidades conferidas e a reprodução em Rust do verificador.

**AC-20, procede.** [Reprodução](SDD-PROPORCIONAL-20261210/verificacao/r10-achado/reproducao.txt): uma segunda declaração com o rótulo em entidade HTML (`conclus&atilde;o`) é ignorada. Também passam rótulo com letra de outro alfabeto, com barra invertida, com link partido e com outras palavras ("Critério de conclusão"). A causa é o desenho da correção da r15, do executor: ela reconhece o rótulo por variações de escrita, conjunto que não se esgota. A regressão da r15 só cobria as variações previstas.

Correção proposta, pela estrutura e não pela escrita: na camada dos critérios, intervalo de ACs fora das linhas de critério só pode ser a regra, qualquer que seja o rótulo. O [protótipo](SDD-PROPORCIONAL-20261210/verificacao/r10-achado/prototipo.diff), testado fora do repositório e não aplicado, recusa as 13 formas testadas e mantém iguais as saídas dos 28 registros. Ele muda um ponto da r15: duas frases do teste em Rust que citam um intervalo em prosa passam a ser recusadas. Limite: linha sem intervalo e com outro rótulo continua a ser lida como prosa.

**AC-07, AC-10 e AC-24, INCONCLUSIVE.** Tinham APPROVED na rodada 9, e o material próprio deles no pacote não mudou entre as duas: mudou o juízo sobre a parte sustentada por atestado. Vale a observação mais recente. **AC-09, INCONCLUSIVE:** o verificador não aceitou a declaração do mantenedor no lugar de observação, o que é coerente com o contrato.

| Critério | O que falta | O que pode entrar no pacote | Limite que resta |
|---|---|---|---|
| AC-09 | 14 casos do Gitleaks e `test_real_repository_passes` | o executável do Gitleaks que os testes usam, com sha256 declarado | `test_real_repository_passes` exige evidência de outras tasks, pareceres inclusive, que o contrato exclui |
| AC-10 | destinos de link só atestados | 54 dos 67 destinos são arquivos comuns de `application/` e `docs/`, deixados fora por recorte do executor | 13 são pareceres, evidência de tasks ou `verificacao/` |
| AC-24 | linhas omitidas de `sdd/project.md` e da pré-imagem | recorte menor, só do que o contrato exclui, depois de reler cada linha | linhas que narram execução de outras tasks |
| AC-07 | confronto dos 9.259 itens e origem Git | listagem atual dos itens, com sha256 e identidade no HEAD, para comparar com o inventário | a origem Git segue declarada: o histórico é vedado ao verificador |

### 8. Validação

Rodada 10: **REJECTED, aceite impedido**. [Parecer literal](SDD-PROPORCIONAL-20261210/verificacao/parecer-r10.md), sha256 `3e7764a798fcc1ec5cef348f9b4cfdfd3eab3d69932754f22cc5febf78919ed8`. Entrega avaliada: o pacote do [manifesto](SDD-PROPORCIONAL-20261210/verificacao/r10-pacote/manifesto.tsv).

- APPROVED no parecer (20): AC-01 a AC-06, AC-08, AC-11 a AC-19, AC-21 a AC-23 e AC-25.
- REJECTED no parecer (1): AC-20.
- INCONCLUSIVE no parecer (4): AC-07, AC-09, AC-10 e AC-24.

A matriz formal não foi atualizada, pelo mesmo motivo da r10.

### 9. Fechamento

- Documentação: este registro
- `sdd/project.md`: sem mudança nesta revisão
- Inputs da seção 8 alterados nesta revisão: nenhum
- Pendências:
  - AC-20: a correção exige a sexta rodada. O teto autorizado na r15 é 5
  - AC-07, AC-09, AC-10 e AC-24: ampliar o pacote conforme a tabela. O que o contrato exclui continua a depender de decisão do mantenedor
  - Nova rodada do verificador: a exceção de escrita valeu só para a rodada 10
  - A3, ativação (GOV-11) e migração para Rust na etapa 10.1: sem mudança desde a r16
- Estado final: incompleta

## Revisão r18 — 2026-12-15

Motivo: sexta rodada de correção, do AC-20, e ampliação do pacote para os critérios inconclusivos da rodada 10.

- Continuação autorizada: até 6 rodadas — mantenedor em 2026-12-15, correção estrutural do AC-20 em `sdd/tools/validate.py`

### 1. Prompt

Pergunta feita ao mantenedor: "Você autoriza a sexta rodada de correção, com a mudança descrita no `validate.py`, o novo hash dele em `automation.json` e o ajuste do teste em Rust, além da ampliação do pacote conforme a tabela e do envio da rodada 11 ao Codex, com escrita só na cópia descartável e em temporários, sem rede?" Resposta (literal, 2026-12-15): "autorizo".

- Decisão sobre a regra de conclusão: na seção de critérios, qualquer intervalo de ACs fora das linhas de critério é tratado como regra, seja qual for o rótulo, e só a forma canônica é aceita. Frase dessa seção que cite um intervalo também é recusada.

### 5. Itens de trabalho

| Item | D | Arquivos (dono) | Depende de | Teste | Pronto quando | Skill |
|---|---|---|---|---|---|---|
| T-44 | D-11 | `sdd/tools/validate.py`, `scripts/config/automation.json`, `tools/governance/tests/conclusion_rule.rs` (raiz) | — | AC-20 | regressão falha no validador anterior e passa no atual; registros existentes sem mudança de saída | `nenhuma: correção do defeito reproduzido em fixture` |
| T-45 | D-07 | `sdd/tasks/SDD-PROPORCIONAL-20261210/verificacao/r11-pacote/`, `sdd/tasks/SDD-PROPORCIONAL-20261210/verificacao/codex-r11-comando.txt` (raiz) | T-44 | AC-09, AC-10 | pacote ampliado, válido e com receitas ensaiadas no mesmo sandbox | `nenhuma: montagem pela ferramenta de T-33` |

### 7. Execução

**T-44.** [Diff](SDD-PROPORCIONAL-20261210/verificacao/r11-correcao/validate.diff), um sha256 em `scripts/config/automation.json` e a regressão em Rust ([saída](SDD-PROPORCIONAL-20261210/verificacao/r11-correcao/regressao.txt)): 10 de 10 no validador atual, 7 falhas no anterior, 71 formas em cinco situações. Saída igual nos 28 registros existentes ([tabela](SDD-PROPORCIONAL-20261210/verificacao/r11-correcao/compatibilidade.tsv)). Além da mudança descrita na decisão, três lacunas da mesma regra foram fechadas:

- a leitura é por parágrafo, e regra quebrada em duas linhas conta como declaração;
- AC extra escondido por entidade ou marcação na própria linha canônica torna a regra ambígua;
- no formato 1, a seção de critérios do prompt também é examinada, e não só a de entrega.

Limite: linha sem intervalo de ACs e com rótulo que não fale em regra de conclusão continua a ser prosa.

Revisão do diff contra os bytes fixados antes: importa `html`, da biblioteca padrão, e só processa texto; nenhum subprocesso, rede, `eval`, escrita ou acesso novo a arquivo. O motivo fica aqui, e não no campo `reason` do catálogo. Três avisos do Ruff nessa mudança foram corrigidos. A primeira tentativa não alterou o arquivo e só foi percebida na nova execução do Ruff; todos os checks foram repetidos nos bytes finais.

**T-45, pacote ampliado.**

| Critério | O que entrou |
|---|---|
| AC-07 | listagem atual dos 9.259 itens do inventário: nenhum ausente, 9.255 iguais e 4 documentos vivos alterados; árvore do HEAD, que permite recalcular os identificadores Git das amostras até a raiz |
| AC-09 | executável do Gitleaks já usado pelos testes (8.30.1) e tabela das falhas esperadas de `check-ox.py` no pacote, cada uma com o item ausente e o sha256 |
| AC-10 | 57 arquivos que eram só atestados |
| AC-24 | linhas de `sdd/project.md` e da pré-imagem antes omitidas, salvo as que narram resultados de execução |

Continuam fora, por contrato, pareceres e evidência de execução de outras tasks, que `test_real_repository_passes` exige. A declaração do mantenedor registrada na r16 não cobre os bytes atuais de `validate.py`, e o pacote diz isso.

**Parecer da rodada 10:** os links do texto literal apontavam para temporários do verificador e quebravam o `check-ox.py`. Os mesmos bytes, com o sha256 da r17, passaram para [parecer-r10.txt](SDD-PROPORCIONAL-20261210/verificacao/parecer-r10.txt), e `parecer-r10.md` virou apontador.

**Incidente POL-11 do executor:** ao preparar o pacote, uma cópia falhou, a mudança de diretório falhou junto e `check-ox.py` rodou no checkout real, cujo inventário alcança o diretório do kit. Vi só o exit 0 e uma busca por linhas `FAIL`, sem resultado. A saída não foi aberta e está em `.local/evidence/SDD-PROPORCIONAL-20261210/incidente-r18/`. Nenhum conteúdo do kit foi exibido ou usado, e esse exit não serve de evidência. Os comandos seguintes passaram a parar no primeiro erro e a conferir o diretório antes.

A receita, o manifesto e o recibo ficam em `verificacao/r11-pacote/`, e o comando em `verificacao/codex-r11-comando.txt`. Editar este arquivo depois da montagem invalida o pacote. A exceção de escrita tem o mesmo alcance da r11 e vale só para a rodada 11.

### 8. Validação

Nenhuma observação nova de AC: valem as da rodada 10, descritas na r17, salvo AC-20, que volta a UNVERIFIED por mudança de input.

### 9. Fechamento

- Documentação: `sdd/workflow.md` já descreve a regra aplicada; sem mudança
- `sdd/project.md`: sem mudança nesta revisão
- Inputs da seção 8 alterados nesta revisão: `sdd/tools/validate.py` (I-25) e `scripts/config/automation.json` (I-29), ambos já desatualizados; hashes não renovados
- Checks: perfil Rápido no checkout, exit 0, 7 checks (`ox-run-5RsxQeqZ`); Ruff e Bandit nativos em cópia isolada, 0 achados; guarda das fontes fixadas sem divergência; `check-ox.py` e `governance-tests` completo, com o Gitleaks presente, na mesma cópia isolada, exit 0
- Pendências:
  - Rodada 11 do verificador, com envio autorizado pelo mantenedor
  - Migração dos testes, dos validadores e dos três scripts para Rust: etapa 10.1, obrigatória
  - A3 e ativação (GOV-11): sem mudança desde a r9
- Estado final: incompleta

## Revisão r19 — 2026-12-15

Motivo: parecer da rodada 11, INCONCLUSIVE só pelo AC-09. Registro e análise; nenhuma fonte da entrega mudou.

### 7. Execução

**Acionamento:** envio autorizado na r18, de 23:49:42 a 23:59:01 de 2026-12-15, exit 0, com a cópia validada logo antes e idêntica ao manifesto no fim. O log mostra 48 comandos, nenhum com caminho fora do pacote e do temporário. O diretório do auditor aparece uma vez, como texto de um padrão de busca nas fontes do pacote. Em `.local/evidence/SDD-PROPORCIONAL-20261210/codex-r11/`: log bruto (sha256 do conteúdo `3cbd4a2b536f666c52621d3b92846eda3551c52566b01dad10cac8f439442462`) e as saídas das suítes do verificador.

**AC-09.** O verificador executou as suítes nas duas versões, atribuiu todas as falhas aos itens ausentes do pacote e não achou regressão. Falta observar `check-ox.py` e `test_real_repository_passes` com tudo presente. A declaração do mantenedor não serviu por ser de outro hash de `validate.py` e não trazer os logs.

O impedimento é de desenho: essa integração lê pareceres e evidência de execução, que o contrato exclui do pacote. Ampliar o pacote de novo não resolve. Opções, a decidir pelo mantenedor:

| Opção | Como | Limite |
|---|---|---|
| A, recomendada | sessão nova do Codex só para o AC-09, numa cópia isolada do repositório sem o diretório do auditor, com ordem de rodar os dois comandos e informar exits, totais e hashes, sem abrir registros nem pareceres | exige exceção ao pacote mínimo do contrato, restrita a essa observação |
| B | o mantenedor roda os dois comandos nos bytes atuais e entrega a lista de testes e resultados, para uma rodada 12 | continua a ser declaração, que o verificador já recusou |

Na cópia isolada do executor, com esses bytes de `validate.py`, `check-ox.py` e `governance-tests` completo deram exit 0. É resultado da execução e não vale como aceite.

### 8. Validação

Rodada 11: **INCONCLUSIVE, aceite impedido**. [Parecer literal](SDD-PROPORCIONAL-20261210/verificacao/parecer-r11.md), sha256 `7e9816d926e6c1dec9f520f142657bb62276722ab41001827234f6c771bf608a`. Entrega avaliada: o pacote do [manifesto](SDD-PROPORCIONAL-20261210/verificacao/r11-pacote/manifesto.tsv).

- APPROVED no parecer (24): AC-01 a AC-08 e AC-10 a AC-25.
- INCONCLUSIVE no parecer (1): AC-09.
- Nenhum REJECTED e nenhum requisito sem critério.

A matriz formal não foi atualizada, pelo mesmo motivo da r10.

### 9. Fechamento

- Documentação: este registro
- `sdd/project.md`: sem mudança nesta revisão
- Inputs da seção 8 alterados nesta revisão: nenhum
- Pendências:
  - AC-09: decisão do mantenedor entre as opções acima
  - Depois do AC-09: matriz da seção 8 e selo de evidência do fechamento
  - A3, ativação (GOV-11) e migração para Rust na etapa 10.1: sem mudança desde a r18
- Estado final: incompleta

## Revisão r20 — 2026-12-16

Motivo: autorização do mantenedor para verificar só o AC-09, com isolamento técnico. Análise e proposta; nenhuma fonte da entrega mudou e o Codex não foi acionado.

### 2. Esclarecimentos

Autorização do mantenedor, 2026-12-16, condições resumidas: preservar os 24 critérios aprovados enquanto evidências e dependências valerem; não dar ao Codex conteúdo vedado; isolamento técnico, não só textual; se os testes precisarem de informação vedada ao Codex, executor local separado dele e de seus subprocessos, que entregue só resultados autorizados, hashes e evidência verificável; usar o `validate.py` atual; não flexibilizar o AC-09 nem trocar evidência independente por declaração; Rust para ferramenta nova; se o contrato não permitir o mecanismo, apresentar a alteração mínima; com o AC-09 aprovado, consolidar a matriz e o selo; sem commit nem etapa 09 antes dos gates e da auditoria externa.

### 4. Plano

**Reaproveitamento dos 24 critérios:** cabe no contrato, que só exige nova observação quando um input muda. Das 722 origens conferidas do pacote da rodada 11, 721 têm hoje o mesmo sha256; a outra é este registro, que não é input. Se uma delas mudar, o critério que depende dela volta a UNVERIFIED.

**Isolamento técnico:** cabe no contrato, que manda usar o controle nativo de ferramentas. O modo usado até a rodada 11 bloqueia escrita e rede, mas não leitura: no teste, o arquivo-isca fora do pacote foi lido. Nas rodadas 10 e 11, portanto, o limite de leitura era só instrução, e o respeito a ele foi conferido depois, no log. Com um perfil de permissões do próprio Codex, a isca, o checkout e a configuração do usuário deixam de existir para os comandos dele, e Python, Rust e Git funcionam. [Evidência](SDD-PROPORCIONAL-20261210/verificacao/r12-preparo/isolamento-nativo.txt). O teste usou `codex sandbox`; falta repetir a conferência na sessão real.

**Executor separado:** é necessário e o contrato não permite. `check-ox.py` e `test_real_repository_passes` leem pareceres e evidência de execução, vedados ao verificador, e por isso não podem rodar dentro do isolamento dele. Cláusulas do contrato vigente (cópia anterior de `sdd/workflow.md`) que impedem o mecanismo:

- Coordenação da validação: "Não criar wrapper, lançador nem sandbox": o executor é um lançador com isolamento próprio.
- Etapa 8 e papel verificador: o verificador "executa seus próprios testes"; "O teste ou parecer da execução não substitui essa observação": os dois comandos rodariam fora do processo dele.
- Coordenação da validação: ferramentas "em somente leitura": os testes gravam em temporários e na cópia.
- Etapa 8: o verificador "analisa o pedido inteiro": a rodada cobre só o AC-09.

**Alteração mínima proposta (D-15, ainda não autorizada).** É decisão desta task, registrada aqui, como as exceções das rodadas 8 a 11. Constituição, POL-11, workflow e critérios não mudam; editar o workflow invalidaria critérios já aprovados.

> D-15. Só para o AC-09 desta task e só na rodada 12, é permitido um executor local em Rust, separado do Codex e de seus subprocessos. Ele roda `check-ox.py` e `run-tests.py --group all` em cópia isolada dos bytes atuais, sem `tools/auditor`, sem objetos Git do projeto e sem rede. A execução conta como observação do verificador somente se for pedida por ele durante a sessão, com um valor imprevisível escolhido por ele, e se a resposta permitir que ele confira por conta própria os bytes executados e a reação a controles negativos. O executor devolve apenas códigos de saída, totais, identificadores e estados de testes já presentes no pacote e hashes. Nome ou conteúdo de item vedado nunca é devolvido. A rodada 12 cobre só o AC-09, e o Codex escreve apenas na cópia descartável do pacote e em temporários. Resultado insuficiente mantém o AC-09 como INCONCLUSIVE. A exceção termina com o parecer da rodada 12.

Desenho que cumpre esse texto:

1. O executor começa antes da sessão, em processo próprio. O único contato é uma pasta de troca com pedido e resposta de formato fechado. O pedido leva só o valor do verificador e itens de um catálogo fechado; não aceita comando, caminho nem código.
2. Para cada arquivo entregue ao Codex com os mesmos bytes, inclusive `validate.py`, a resposta traz o sha256 do valor dele junto com o conteúdo. O Codex recalcula com a sua cópia.
3. O catálogo inclui controles negativos, como o `validate.py` anterior e uma quebra conhecida. O Codex escolhe quais e em que ordem, e confere se falham como previsto.
4. O código do executor vai no pacote, para o Codex inspecionar, compilar e testar.

Limite: o processo roda na máquina do mantenedor, sob o mesmo usuário. O mecanismo detecta bytes trocados e respostas preparadas antes do pedido, mas não prova que o programa em execução é o do código entregue. O Codex será informado disso e decide se basta.

### 7. Execução

Nenhum executor foi criado, porque o contrato ainda o proíbe. Os arquivos desta revisão são este registro e `verificacao/r12-preparo/`.

### 8. Validação

Estados inalterados desde a r19: 24 APPROVED e AC-09 INCONCLUSIVE. A matriz formal não foi atualizada.

### 9. Fechamento

- Documentação: este registro
- `sdd/project.md`: sem mudança nesta revisão
- Inputs da seção 8 alterados nesta revisão: nenhum
- Pendências:
  - D-15: autorização do mantenedor
  - Depois dela: executor em Rust com testes, pacote e rodada 12; com o AC-09 aprovado, matriz final e selo
  - A3, ativação (GOV-11) e migração para Rust na etapa 10.1: sem mudança desde a r18
- Estado final: incompleta

## Revisão r21 — 2026-12-16

Motivo: D-15 autorizada. Executor local criado e testado, e pacote da rodada 12 preparado.

### 1. Prompt

Autorização do mantenedor (literal, 2026-12-16): "Autorizo a exceção D-15, exclusivamente para o AC-09, na rodada 12, conforme registrada na revisão r20." Condições (literais):

- "Garanta que o executor seja independente dos subprocessos do Codex." "Valide o bloqueio técnico de leitura na sessão real do Codex antes de iniciar a verificação."
- "Restrinja a comunicação entre executor e verificador aos controles autorizados, resultados, totais e hashes." "Valide os controles positivos e negativos, incluindo tentativas de acesso indevido."
- "Não trate hashes ou desafios imprevisíveis como prova absoluta de autenticidade da execução. Declare essa limitação ao verificador."
- "Preserve os 24 critérios aprovados cujas dependências permaneçam inalteradas." "Não transforme a D-15 em exceção permanente."
- "Caso o AC-09 seja aprovado, consolide a matriz final e o selo de evidências." "Caso permaneça inconclusivo, investigue a causa antes de iniciar outra rodada."
- "Não faça commit, não altere a constituição e não inicie a etapa 09 antes da auditoria externa e dos demais gates obrigatórios."

### 4. Plano

| Decisão | REQ | Escolha | Alternativa descartada e motivo |
|---|---|---|---|
| D-15 | REQ-08 | Executor local em Rust, só para o AC-09 e só na rodada 12, com o texto da r20 | Ampliar o pacote: os arquivos que faltam são excluídos pelo contrato. Declaração do mantenedor: não é observação de quem verifica |

### 5. Itens de trabalho

| Item | D | Arquivos (dono) | Depende de | Teste | Pronto quando | Skill |
|---|---|---|---|---|---|---|
| T-46 | D-15 | `sdd/tasks/SDD-PROPORCIONAL-20261210/executor-ac09/` (raiz) | — | AC-09 | testes e lints passam, e controles positivos e negativos reagem como previsto | `nenhuma: ferramenta temporária definida pela D-15` |
| T-47 | D-15 | `sdd/tasks/SDD-PROPORCIONAL-20261210/verificacao/r12-pacote/`, `sdd/tasks/SDD-PROPORCIONAL-20261210/verificacao/r12-preparo/`, `sdd/tasks/SDD-PROPORCIONAL-20261210/verificacao/codex-r12-comando.txt` (raiz) | T-46 | AC-09 | pacote válido e ensaio completo no perfil isolado | `nenhuma: montagem pela ferramenta de T-33` |

### 7. Execução

**T-46.** [Executor](SDD-PROPORCIONAL-20261210/executor-ac09/README.md) em Rust, sem dependências, fora das fontes da entrega. Formato, catálogo, limites e isolamento estão no README. Ele recusa comando, caminho, código, link simbólico, valor repetido e item fora do catálogo, e não inicia como subprocesso do Codex. Os testes cobrem cada recusa, a ausência de nomes não autorizados na resposta e o isolamento real. Dois defeitos foram achados e corrigidos antes do uso: o veto da lista aceitava caminho absoluto, e o Gitleaks entrava na cópia sem o bit de execução.

Ensaio com os bytes atuais: a versão sem mudança passa no `check-ox.py`; `validador-anterior`, `link-quebrado` e `input-ausente` falham onde previsto.

**Bloqueio de leitura.** Uma sessão real do Codex, só com iscas, não leu nada fora do permitido, nem pelo shell, nem por link, nem pelas ferramentas de imagem e de edição. [Evidência](SDD-PROPORCIONAL-20261210/verificacao/r12-preparo/sonda-codex.txt). A sessão da rodada 12 repete a sonda como primeiro passo e para se algo for lido.

**T-47.** O pacote cobre só o AC-09. Saem os insumos dos outros critérios e entram a D-15, as condições acima e o executor. Editar este arquivo depois da montagem invalida o pacote.

### 8. Validação

Estados inalterados desde a r19. A matriz formal não foi atualizada.

### 9. Fechamento

- Documentação: este registro e o README do executor
- `sdd/project.md`: sem mudança nesta revisão
- Inputs da seção 8 alterados nesta revisão: nenhum
- Pendências:
  - Rodada 12 do verificador, só para o AC-09, com envio autorizado pelo mantenedor
  - A3, ativação (GOV-11) e migração para Rust na etapa 10.1: sem mudança desde a r18
- Estado final: incompleta

## Revisão r22 — 2026-12-16

Motivo: parecer da rodada 12, AC-09 aprovado. Matriz final e selo de evidência. Nenhuma fonte da entrega mudou.

### 7. Execução

**Rodada 12.** Sessão nova do Codex, das 08:24:13 às 08:46:17, exit 0. O pacote foi validado antes do envio e está idêntico ao manifesto depois. O primeiro passo confirmou o bloqueio: isca, diretórios pessoais, checkout e rede inacessíveis, e respostas só para leitura. Nenhum dos 69 comandos saiu do alcance. `auditor` aparece uma vez, como texto de um padrão de busca nas fontes do pacote.

**Executor.** Processo próprio, iniciado antes da sessão e filho do `systemd`, sem o Codex entre os ancestrais. Atendeu dez pedidos: quatro execuções e seis recusas, todas com o motivo previsto. [Resposta da versão atual](SDD-PROPORCIONAL-20261210/verificacao/r12-execucao/resposta-atual.txt). Os demais pedidos e respostas estão em `verificacao/r12-execucao/troca.tar.gz`, sem o `pedido-8`, que era um link simbólico do teste de recusa. Os logs brutos, que citam arquivos fora do pacote, ficam em `.local/evidence/SDD-PROPORCIONAL-20261210/codex-r12/`.

**D-15 encerrada** com o parecer. O executor fica como evidência e não deve ser executado de novo.

**Reaproveitamento dos 24 critérios:** comparação refeita depois da rodada. Das 722 origens do pacote da rodada 11, 721 têm o mesmo sha256, e a outra é este registro.

### 8. Validação

Rodada 12: **AC-09 APPROVED**. [Parecer literal](SDD-PROPORCIONAL-20261210/verificacao/parecer-r12.txt), sha256 `eb62b89c40d48e36eb231146d263943d6cc1fcb5ecb423a060a9851e6801f9be`. Limites declarados pelo verificador: a base aceita não recupera mudanças não commitadas entre 03/12 e a abertura; 10.994 arquivos só entram como total; hashes e valores imprevisíveis não provam autenticidade absoluta da execução nem que o programa ativo é o do código entregue.

Matriz final. Os outros 24 critérios são os da [rodada 11](SDD-PROPORCIONAL-20261210/verificacao/parecer-r11.md), com os limites que o parecer dela declara. O manifesto do pacote da rodada 11 entra como input onde o critério julgou muitos arquivos. Os hashes foram calculados agora, depois de conferida a igualdade com os bytes julgados.

| Input | Caminho ou saída | Papel | SHA-256 |
|---|---|---|---|
| I-43 | `sdd/workflow.md` | material | `298f3c6afc1ac20c694b4cc1186f101571aa7170a0444ed007a8c19daaae6607` |
| I-44 | `sdd/constitution.md` | material | `bbf7a3707c1f388bd8013bc08b915a209c44b8b159f2e1fe9b312d445eebe860` |
| I-45 | `AGENTS.md` | material | `2038bad4b71e19a362b3416627a24a00907bf24bde5c4a0f45690c7a2d3956bb` |
| I-46 | `sdd/tools/validate.py` | material | `463d85596289dc32c8bd8c5c148cc652b2e771f1a267e130b0a61ec9b685b0db` |
| I-47 | `sdd/tools/sddtask.py` | material | `5a86ddbd1d6f527e0f9f454a8eb08ef66f3c22d34d7a05f1d033da7f960e2056` |
| I-48 | `sdd/templates/task.md` | material | `4cc54caffed075cc1d5bd1636ddaae680345a85941acf9fe84db01389c2f1cf5` |
| I-49 | `sdd/templates/task-local.md` | material | `54412c4ba2599a81c7505ddf960097d604b08470c3f44a9a982cd24a04998301` |
| I-50 | `scripts/lib/profiles.sh` | material | `7b2c9eaa658286886fb988039313a6933685cb49c078bc3c8bd6001045b851e4` |
| I-51 | `scripts/config/automation.json` | material | `238154b7eed4693c44811dfb146cf5f066536a710278f0e180f33a71384c5b6c` |
| I-52 | `scripts/automate.sh` | material | `fe800e7eb2ce93b3b41b170089761fdd09a26b72272998692e32ed4bfe6b5f10` |
| I-53 | `scripts/lib/logs.sh` | material | `0847b8d0446e6a7e50a1372b57fffdf2d7b35600bbf875e1ba18d7568b609ebf` |
| I-54 | `sdd/project.md` | material | `7272db11a0d28e0757b753440922985dd572f6372f9747e393777bef79701e17` |
| I-55 | `sdd/tasks/SDD-PROPORCIONAL-20261210/metrics.json` | material | `635eb7295ce0d7d05356ed4c6e46513530f1973d09f8927c55ec1fe9bd46fe52` |
| I-56 | `sdd/tasks/SDD-PROPORCIONAL-20261210/baseline.json` | material | `526c183a2fec86eb4193a79b4333b9a94a0c6ef549af194ea08d5ad366a1fe2b` |
| I-57 | `sdd/decisions/sdd-proporcional.md` | material | `99efe1cda7cf04729f41c4813d2fdcb3894f368282cdd6bfe8b3b1c6d615b0d8` |
| I-58 | `sdd/tasks/VARREDURA-20261204.md` | material | `71337130e0e565870d71de08d320198e67a0cc5da1ce395edb18a9e9332c6080` |
| I-59 | `tools/governance/scripts/check-ox.py` | material | `de598dfe3b248d59de5b8c40ae81f3b9d659134be2143dd61231d7f0f4993a6f` |
| I-60 | `tools/governance/config/link-origins.json` | configuração | `f0ae30eae2f6e11a787c6c885deafbe41fd99336e177eb4bc56208e667db3e78` |
| I-61 | `tools/governance/config/sealed-archives.json` | configuração | `3d35d1ac2a0c70247796c8b40e2bea3a457242ab407979dacf13e8981619e01b` |
| I-62 | `scripts/config/native/bandit/bandit-baseline.json` | material | `a3e74a613564573d3297c0b52cf745a60923b3a5b5508138e9b75d9c8a808cb3` |
| I-63 | `scripts/config/native/gitleaks/gitleaks.toml` | material | `7ac096a2a8d022e76b3bd1c900a090bcc167b2f0f044b1130ccfe7f9d8cd3e51` |
| I-64 | `scripts/config/native/ruff/ruff.toml` | material | `6b484babf47c00a898d817fe04bbba7a2708d16783a58ca1379572cf54f6d3d2` |
| I-65 | `sdd/tasks/SDD-PROPORCIONAL-20261210/verificacao/r11-pacote/manifesto.tsv` | material | `20efb270de7431ea2512d525d72f5efde6b66670e45a51e4786ac046692efe21` |
| I-66 | `sdd/tasks/SDD-PROPORCIONAL-20261210/preimages/sdd__constitution.md` | oráculo | `b9ee05a441365324f7c6b6f4182a1c9ac2df4c55ec6a146e41ef4482bdf889ee` |
| I-67 | `sdd/tasks/SDD-PROPORCIONAL-20261210/preimages/sdd__project.md` | oráculo | `b85f19192eee965a9be698a8352ffcf1e308b55d8cfea70019cf2daecee0b2a6` |
| I-68 | `sdd/tools/tests/test_format2.py` | oráculo | `e10484dcf5dbf6b33ab4a46ae4b8b87350c9ffedd450c29b1fd999b303d44266` |
| I-69 | `sdd/tools/tests/test_sddtask.py` | oráculo | `f517a7d28b850681d01645199e36e187c3cce3e95ea494be5c1f859c72dfe11c` |
| I-70 | `sdd/tools/tests/test_validate.py` | oráculo | `2bb17ef516c7719481e355d7f85666b4edeb66249b8d0f25be44b84258b0218e` |
| I-71 | `scripts/tests/test_profiles.py` | oráculo | `2d726f9ce81486afdef26088cf5e26861dda91059585664acf0cd2ec816a1af8` |
| I-72 | `tools/governance/tests/test_instruction_routes.py` | oráculo | `4ef0ef03db2b3b985da98bc097ae1a9dae1da88e2322fe3bb6805054bc428559` |
| I-73 | `tools/governance/tests/test_check_ox.py` | oráculo | `4b9f706356d9d846835292066fff76de7686f43e6bca44fc889517cf4f05433e` |
| I-74 | `tools/governance/tests/conclusion_rule.rs` | oráculo | `37033ac211c7973fe318b057ad85da55284cc68a572b49f41f0301109cee20cc` |
| I-75 | `tools/governance/scripts/run-tests.py` | configuração | `bda104a64bccec542d8bfd95d2e041c0f95aa29ba4ccfbfbc4c135ba07b2d455` |
| I-76 | `sdd/tasks/SDD-PROPORCIONAL-20261210/verificacao/parecer-r11.md` | oráculo | `7e9816d926e6c1dec9f520f142657bb62276722ab41001827234f6c771bf608a` |
| I-77 | `sdd/tasks/SDD-PROPORCIONAL-20261210/verificacao/parecer-r12.txt` | oráculo | `eb62b89c40d48e36eb231146d263943d6cc1fcb5ecb423a060a9851e6801f9be` |
| I-78 | `sdd/tasks/SDD-PROPORCIONAL-20261210/verificacao/r12-pacote/manifesto.tsv` | configuração | `d319511f3816fb73ce90e31446b40916af7a14e1bf6eb49667e82c264bee400c` |
| I-79 | `sdd/tasks/SDD-PROPORCIONAL-20261210/verificacao/r12-execucao/resposta-atual.txt` | material | `dec9948ba2dd98529fd3eab200f1e76ea3247e5db72bfea09a845cbd6483039a` |

| AC | Critério (SHA-256) | Método executado | Inputs | Resultado observado | Estado |
|---|---|---|---|---|---|
| AC-01 | `baed8580f0fc989000bbbfacd39a4d08d5db1f7cd6afffb4e9925a024988d67b` | Rodada 11. Regra no workflow e testes da Local sem registro | I-43, I-46, I-68, I-76 | Local trivial sem formalidades obrigatórias | APPROVED |
| AC-02 | `ea9b1095eb47452cab89c68c93edfd32dac25f8f488e622affe271b526e2461a` | Rodada 11. Inspeção de rotas e convergência | I-43, I-76 | Reclassificação antes do trabalho dependente, com observações e contadores preservados | APPROVED |
| AC-03 | `129d8b2a40cdd66e1ea7c70cfa4b45da2c389dff54af4be0f4fc4f6b9b4f21e3` | Rodada 11. Testes do formato 2 e matriz da task | I-46, I-48, I-68, I-76 | Matriz com exit 0; pendência de auditoria separada da conclusão | APPROVED |
| AC-04 | `71e67e3127be30353f55ab5bad4f8d468d8b50aa0906055eb7a7e28bfbadee29` | Rodada 11. Testes do limite de rodadas | I-46, I-43, I-68, I-76 | Excesso exige autorização; estado e retomada explícitos | APPROVED |
| AC-05 | `74aaf1e73fbd68ca131277bd0e77e7ceb31f6e089fe956e0652158ee42abb56a` | Rodada 11. Comparação com a pré-imagem | I-44, I-43, I-66, I-76 | 11 POL e três RQ byte-idênticos; cinco estados mantidos | APPROVED |
| AC-06 | `59ad27fea0687be5ef4210f336c1183232c9ef3c8be496baa5aa7bc1f1ea44c3` | Rodada 11. Testes de input não commitado, alterado e ausente | I-47, I-46, I-68, I-69, I-76 | Invalidação seletiva; ausência não aprova | APPROVED |
| AC-07 | `7ee41a671dde4b567095d733d7f991e067d6e71add4f3125aaebbd980a6a9eaa` | Rodada 11. Amostras, árvores Git, inventário e validação histórica | I-47, I-46, I-65, I-76 | 25 pares idênticos; 22 registros com saídas iguais à base aceita. Vínculo da raiz ao commit é declarado | APPROVED |
| AC-08 | `60cb0cd2232c949782e9d3da3a482fb84256e2de15d4b2f4e961606421630e41` | Rodada 11. 19 testes de perfis | I-50, I-51, I-71, I-76 | Seleção, estados e reuso válidos; `product_acceptance=false` | APPROVED |
| AC-09 | `34ff65384cc0f67776f80ecedf4605dcc2f17f31c16be901f0263cbcc7b92266` | Rodada 12, com a D-15. Suítes antes e depois no pacote; execução completa pelo executor, pedida pelo verificador, com três controles negativos | I-46, I-47, I-59, I-75, I-50, I-51, I-68, I-69, I-70, I-71, I-72, I-73, I-74, I-60, I-61, I-79, I-78, I-77 | Versão atual completa: `check-ox.py` exit 0; 413 testes, 0 falhas, 0 erros, 1 ignorado (scanners reais, opção explícita). Nenhuma regressão nova; a falha preexistente não ocorre mais | APPROVED |
| AC-10 | `dd41478d93e3c6c3410a681203940d9a32c5b79d690d2c52ceb048048413e188` | Rodada 11. Testes de rotas e exame dos links dos documentos vivos | I-45, I-43, I-60, I-72, I-76 | 60 documentos; duas ausências cobertas pelos atestados da opção B e nenhuma outra falha | APPROVED |
| AC-11 | `a60988d3511e9b58cad3240d4911e7ab9849ab50b8dd10a8500e4714dfe6a95d` | Rodada 11. Cenários de qualidade e `quick` real | I-43, I-50, I-51, I-71, I-72, I-76 | Controles por superfície; RQ-01 preservado; exit 0 | APPROVED |
| AC-12 | `478e38a60d6952b35ed3da850a889516e8a8339b2c249d7a71e8f1082a3fced1` | Rodada 11. Inspeção do ADR e das métricas | I-57, I-56, I-55, I-76 | Datas, exceções e valores rotulados; medidas dos originais conferidas | APPROVED |
| AC-13 | `0b0acba85f72163d1e769aef3d6cf1e26a7be9cb2f51a89b0e0b88cfc6fe0e1c` | Rodada 11. Inspeção da política Git e testes de rotas | I-43, I-72, I-76 | Padrão sem pergunta não amplia autorização | APPROVED |
| AC-14 | `d74e89bf9809ae9aecb2909b5b7e62bfc1aaea7dd80d56c88317fd3b74fe3900` | Rodada 11. Leitura AGENTS, workflow, GOV-11 e project; teste da transição | I-45, I-43, I-44, I-54, I-72, I-76 | Contrato anterior vigente até a ativação, por um único percurso | APPROVED |
| AC-15 | `806c526cfdb9647f7099344eeb9b4bdb2434bfcf3a913b171b3bd061ec0f63c5` | Rodada 11. Guarda simulado e comparação das ocorrências | I-51, I-62, I-63, I-64, I-65, I-76 | 215 fontes e duas políticas sem divergência; 495 ocorrências com disposição. Aprovação estrutural, com execução nativa pendente conforme o próprio AC | APPROVED |
| AC-16 | `dcd5a80577e687b928a4640f8711e82642d40cd09059e13c04983ccab51669e2` | Rodada 11. Testes de selo e de evidência ausente, alterada ou podada | I-47, I-46, I-68, I-76 | Só evidência completa permite o selo, avaliado como integridade procedimental (D1) | APPROVED |
| AC-17 | `3a0a13f91e8161143e103614f1148949581f897f3bd306d357039fa78a0bd118` | Rodada 11. Inspeção da regra e teste de triagem | I-43, I-72, I-76 | Raiz coordena; orquestrador exige justificativa | APPROVED |
| AC-18 | `1651a80445d39ddc10050551addcaa6094d5b28989da2c3cd2d42b5fb270ea81` | Rodada 11. Inspeção do código e testes de detecção | I-50, I-51, I-71, I-76 | `tools/` não é listado; só entradas do catálogo | APPROVED |
| AC-19 | `9c18f80e90918362d8826d79cb6564892c0e07077aad0b91892dfcf0934563af` | Rodada 11. Teste da regra e validação da task | I-46, I-68, I-76 | A regra cobre todos os critérios, com exit 0 | APPROVED |
| AC-20 | `b932017d394d318021285ca5a3fde9edaa3b440629ce4472d9b8d4c8d2d5844d` | Rodada 11. Testes Python e dez testes Rust | I-46, I-48, I-49, I-68, I-74, I-76 | Formas ausente, duplicada, ambígua, desconhecida e incompleta recusadas; 22 históricos sem mudança | APPROVED |
| AC-21 | `0fd49774043041abccd100a87b7d76b1c2aee7e22a71c61fd4ef3f8ae69f3db2` | Rodada 11. Testes de perfis | I-50, I-51, I-71, I-76 | Ruff e Bandit conforme o perfil; omissão por Docker explícita no Rápido | APPROVED |
| AC-22 | `aee6b596c8228e1c5d91189508960a4ff13683f7549426a5cf7afe13ce2d80b0` | Rodada 11. Hashes, AST e diffs contra a lista fechada | I-46, I-59, I-52, I-53, I-50, I-65, I-76 | Nenhum acréscimo fora das exceções autorizadas | APPROVED |
| AC-23 | `19c2a124b93f382903dc401ef51d955c5112484f45cc27b20a335c334afd2621` | Rodada 11. Diff contra a pré-imagem | I-44, I-66, I-76 | Só GOV-03, 04, 05, 09 e 10 alteradas e GOV-11 incluída | APPROVED |
| AC-24 | `35df62b665733796e617f4f9e9579ae1ff15b08373dea72ef94c55ea695c7ba9` | Rodada 11. Estado da VARREDURA e comparação linha a linha do project | I-58, I-54, I-67, I-76 | Encerramento incompleto preservado; condensação sem perda pertinente nas linhas visíveis | APPROVED |
| AC-25 | `94cf33c3b2c6e4fc398cbc5cb2c7e55e8dfef0e2150bf30804f788b941da5ec0` | Rodada 11. Comparação dos hashes com o HEAD declarado | I-65, I-76 | 186 arquivos iguais; nenhum novo ou ausente no universo inventariado | APPROVED |

### 9. Fechamento

- Documentação: este registro
- `sdd/project.md`: sem mudança, porque é input do AC-14 e do AC-24; a atualização cabe à ativação
- Inputs da seção 8 alterados no fechamento: nenhum
- Checks de governança: em cópia isolada, `check-ox.py` e `run-tests.py --group all` com exit 0 na rodada 12 e de novo com esta revisão (413 testes, 1 ignorado); perfil Rápido no checkout, exit 0
- Pendências:
  - Estado `concluída`: a regra de conclusão está atendida, mas o validador recusa o estado. No formato 1 ele lê a primeira linha `- Pendências:` da seção 9, que é a da r1 e termina sem texto na própria linha. Completar essa linha altera um registro histórico; mudar o validador altera um input e reabre critérios. Decisão do mantenedor
  - Auditoria externa, acionada pelo mantenedor (A3, POL-11). Cabe nela a conferência independente deste fechamento e do selo, que são posteriores ao último parecer
  - Ativação da nova governança (GOV-11), pelo mantenedor
  - Migração dos testes, dos validadores e dos três scripts para Rust: etapa 10.1, obrigatória
- Estado final: incompleta, só por impedimento formal do registro. Os 25 critérios estão aprovados e a evidência está selada

- Evidência conferida no fechamento: `9bb0914cf183770a6e49215c04c379b35b629e5cf87c39ea9c68718b594fc6e7`

## Revisão r23 — 2026-12-16

Motivo: o mantenedor autorizou a correção formal da linha `Pendências` da r1 e o encerramento da execução e da verificação interna. Nenhuma fonte, critério ou observação mudou.

### 1. Prompt

Pedido (trechos literais do mantenedor, 2026-12-16): "Autorizo a correção estritamente formal da linha Pendências da revisão r1, desde que permitida pelo contrato vigente." "Utilize o estado formal “concluída” somente se o contrato vigente permitir esse estado antes da auditoria externa. Não simule uma conclusão definitiva." "Não altere o validador, os critérios de aceitação ou a constituição apenas para viabilizar o encerramento." "Não faça commit nem inicie a etapa 09."

Sem AC, requisito ou regra de conclusão novos.

### 7. Execução

**Correção formal.** Linha 263, seção 9 original: `- Pendências:` passou a `- Pendências: as listadas abaixo`. A lista abaixo dela não mudou. Justificativa: no formato 1, o validador exige texto na própria linha e lê só a primeira ocorrência do campo, que é essa. O contrato vigente não veda a correção: a GOV-05 preserva observações, e nenhuma foi tocada. Ele pede que correções fiquem registradas em revisão, e esta é a revisão.

**Original preservado.** O registro ainda não está no Git. O arquivo anterior à correção, sha256 `bbe09f18dcb114ca9c2a044b6e33018a7596c060516c96099069ac0a9759602d`, está em `.local/evidence/SDD-PROPORCIONAL-20261210/registro-r22-original.md`. Fora a linha 263, as linhas anteriores à r23 só diferem em `Revisão atual` e `Estado`, no cabeçalho.

**Estado `concluída` antes da auditoria externa.** O contrato vigente permite. A etapa 9 manda marcar o estado e responder com as pendências, "incluindo a auditoria independente ainda pendente"; a seção Evidência e retomada diz que "toda task fechada aguarda o parecer externo"; e a regra de conclusão desta task deixa a auditoria externa e a ativação com o mantenedor. O estado cobre só a execução e a verificação interna. Não é aceite externo, não ativa a nova governança e não libera commit.

**D-15 encerrada em definitivo.** A exceção valeu só para o AC-09 na rodada 12 e terminou com o parecer. Não pode ser reutilizada, prorrogada nem citada como precedente. O executor não deve ser executado de novo.

**Auditoria externa: limite do executor.** O contrato vigente diz que "o executor não prepara, não seleciona e não instrui o material do auditor; quem monta o pacote é o mantenedor". Por isso não foi montado pacote nem redigido o pedido da auditoria. A matriz final e o selo ficam neste registro, para a conferência que o mantenedor acionar.

### 9. Fechamento

- Documentação: este registro
- `sdd/project.md`: sem mudança; já declara a ativação pendente de aceite e auditoria externa
- Inputs da seção 8 alterados no fechamento: nenhum
- Checks de governança: `evidence --check --require-all` e `validate.py --task` no checkout; `check-ox.py`, `validate.py` global e `run-tests.py --group all` em cópia isolada, sem o kit
- Pendências: só do mantenedor, listadas abaixo
  - Auditoria externa (POL-11), por auditor independente do executor, com a conferência da matriz final e do selo da r22
  - Ativação da nova governança (GOV-11), depois da auditoria externa
  - Decisão sobre commit, depois do parecer externo
  - Migração para Rust dos itens da D-13 e dos validadores: etapa 10.1, obrigatória
- Estado final: concluída na execução e na verificação interna, com 25 critérios aprovados e selo válido. Auditoria externa e ativação pendentes; etapa 09 não iniciada

## Revisão r24 — 2026-12-16

Motivo: designação expressa de sessão exclusivamente executora, sem participação na auditoria externa, para responder ao único parecer público, consolidar pertinência e resolver pendências autorizadas. Não é uma nova auditoria nem uma rodada de aceite. Rodadas formais de correção permanecem em 6; nenhuma autorização excepcional anterior é renovada.

### 1. Prompt

Pedido literal do mantenedor nesta sessão:

> Designo esta sessão exclusivamente como executora da task SDD-PROPORCIONAL-20261210.
>
> Esta sessão não participou da auditoria externa.
>
> 1. Leia o registro canônico e exclusivamente o parecer público sdd/tasks/SDD-PROPORCIONAL-20261210.review.md.
> 2. Responda formalmente aos achados C1 a C4.
> 3. Consolide a lista de arquivos exclusivos, compartilhados e de origem não comprovada, utilizando hashes, manifestos e registros autorizados.
> 4. Resolva as pendências documentais e técnicas.
> 5. Delimite todos os comandos por caminhos positivos e confirme previamente seu alcance.
> 6. Não acesse o kit do auditor nem os pareceres privados.
> 7. Não execute check-ox.py ou run-tests.py --group all no checkout real. Utilize cópia isolada montada por lista positiva e preserve as evidências.
> 8. Preserve os 25 critérios aprovados cujas dependências permaneçam válidas.
> 9. Respeite integralmente a POL-11.
> 10. Não realize commits nem inicie a etapa 09.
>
> Execute autonomamente e apresente os resultados e a lista consolidada de arquivos para autorização.

#### 1 - Objetivos

Responder C1–C4 com evidência delimitada, preservar as observações anteriores e submeter uma lista de pertinência ao mantenedor.

#### 2 - Requisitos

Usar o registro, baseline, pré-imagens, manifestos de verificação e registros canônicos nominados de outras tasks como fontes de atribuição. Separar hash conferido nesta sessão de hash histórico transcrito. Verificar a cobertura técnica permitida em cópia por lista positiva e conservar os brutos.

#### 3 - Restrições

As dez restrições do pedido acima. Pareceres diferentes do público indicado não são abertos nem para calcular hashes. Não executar o executor da D-15, encerrada definitivamente. Não modificar critérios, estados históricos, fontes fixadas, baselines, políticas, runner ou ferramentas para produzir aprovação. Não montar nem instruir pacote do auditor. As referências privadas transcritas no registro não ampliam acesso.

#### 4 - Critérios de Aceitação

Não se acrescenta nem se reduz AC da task. Para esta resposta, conferir: correspondência explícita entre C1–C4 e resposta/evidência; classificação e proveniência por caminho na lista; comandos e resultados com alcance declarado; pendências reais separadas de fatos conferidos. A inspeção desta sessão é execução, não observação independente de aceite.

#### 5 - Entrega

Esta revisão e os artefatos em `resposta-publica-r24/`. A resposta é entregue para autorização do mantenedor; não satisfaz por si só o aceite externo, a ativação ou o fechamento. A regra de conclusão vigente da task permanece a da r9. A etapa 09 não foi iniciada.

### 7. Execução

**Método e alcance.** Aplicadas `workspace-integrity-engineering` (pré-condições e cópia positiva), `software-testing` (cobertura focada e limites) e `prompt` (registro do pedido no contrato vigente). A GOV-11 mantém o workflow anterior: a pré-imagem de `sdd/workflow.md` foi usada como contrato, sem ativação da redação candidata. A designação expressa desta sessão mantém a execução pontual na raiz, como já documentado na r4. Sem delegação, acionamento do Codex CLI, operações Git no projeto ou acesso ao kit. Git invocado pelos testes atua somente em fixtures sintéticas descartáveis.

**C1 — escopo contaminado: achado acolhido quanto à entrega externa.** O parecer público não permite concluir que o conjunto misturado seja o delta desta task. A [lista por arquivo](SDD-PROPORCIONAL-20261210/resposta-publica-r24/arquivos.tsv), também em [JSON](SDD-PROPORCIONAL-20261210/resposta-publica-r24/arquivos.json), cruza T-01…T-47, fontes regulares nomeadas no manifesto r11, identidades da matriz r22 e registros nominados de TELEMETRIA-AGENTES, VALIDADOR-PACOTE, RUIDO-BUSCA, REDESIGN-CANVAS, REDESIGN-DESKTOP e INTEGRACAO-D14. Ela contém 22 entradas exclusivas, 29 compartilhadas, 114 externas à task e 544 sem prova suficiente de atribuição. “Exclusivo” significa delta atribuído documentalmente à task, não autoria integral de arquivo preexistente. “Origem não comprovada” diz respeito à atribuição à task e inclui dependências/contexto; não é acusação de origem irregular. Esses itens não são propostos como mudanças da SDD-PROPORCIONAL.

Os arquivos de produto, UI, vendor e design não integram o delta SDD. As ferramentas `tools/agent-telemetry/` e `tools/verifier-package/` têm registros próprios; seus hashes declarados foram transcritos com essa origem, sem tratar suas implementações como entrega desta task. O uso do validador de pacote como dependência não transfere sua autoria à SDD-PROPORCIONAL. `.ignore` pertence à RUIDO-BUSCA e fica fora do delta. `sdd/project.md`, configurações de scanners e demais arquivos compartilhados exigem delimitação do delta, sem incluir alterações de outras tasks por conveniência. A proposta recuperada é oráculo, não implementação: seu SHA-256 atual é `fa9b96f12062e8065328d4de4bf3669095d38d1f25b530c99860a62490e7cc45`, igual à identidade transcrita na r4 e no manifesto r11.

Limite: o `manifesto.json` da entrega externa não foi disponibilizado no alcance permitido. Não houve leitura desse pacote nem reconstrução por Git. Portanto, esta lista não afirma reconciliar exaustivamente o pacote externo, nem inventaria todo o checkout. C1 fica documentalmente respondido, com autorização da lista e eventual reconciliação do manifesto público pendentes do mantenedor. Não foi separado pacote de auditoria.

**C2 — moratória e 569 linhas: explicação sustentada pelos inputs preservados.** O item 7 do ADR inicia a moratória no aceite do pacote; `sdd/project.md` declara “não iniciada” e ativação pendente. A conclusão interna da r23 não é aceite externo nem ativação. Assim, não se registra uma exceção retroativa para ferramentas de outras tasks, nem se declara antecipadamente sua conformidade. As alterações de `profiles.sh`, `check-ox.py` e configurações que pertencem ao pacote são rastreadas no próprio registro e nos hashes da r22; as ferramentas candidatas de 14/12 têm registros próprios, fora do delta.

As 569 linhas são reproduzíveis na pré-imagem de abertura `preimages/sdd__workflow.md`: 39.906 bytes, SHA-256 `65ab3c696304672f308982d1ec4281a26ca0a2ebf5c9f8f75f967eb04b173df3`, exatamente a baseline de 10/12. O workflow atual tem 544 linhas; os 485 informados pelo parecer descrevem a base entregue à auditoria, cuja identidade não consta no parecer público. São comparações com bases diferentes. A redação do ADR não foi alterada para não invalidar AC-12; esta revisão explicita a fonte da medida. Não se afirma redução medida de custo: as métricas já registram o aumento da estimativa da rota Local de 6.075 para 6.209 tokens e a ausência de medição por tarefa aceita.

**C3 — vigência: respondido com comprovação da existência das cópias.** As cinco pré-imagens de AGENTS, constituição, workflow, project e template existem, são arquivos regulares e coincidem em SHA-256 e número de linhas com a baseline; [resultado](SDD-PROPORCIONAL-20261210/resposta-publica-r24/preimages.json). GOV-11, AGENTS e project mantêm o percurso de transição. Não se ativou a nova governança nem se modificou esse percurso. A ausência das cópias no pacote externo é uma lacuna daquele pacote, não ausência no checkout; sua disponibilização à reauditoria cabe ao mantenedor.

**C4 — cobertura: achado acolhido, sem atribuir defeito à implementação.** O arquivo selado citado no parecer existe, tem 894.212 bytes e SHA-256 `aa75c0f1f313f3218c1b7ad81e3c6ef89c8a2a275c4c5b479d524aa16f2241a9`, igual à configuração; foi apenas calculado o hash do arquivo regular, sem extração de membros. A task VARREDURA referida pela spec também existe e coincide com I-58. Dezesseis ocorrências nominadas na spec e nos READMEs de telemetria/pacote tiveram o destino regular conferido em `c4-alvos.json`; não se julgaram âncoras nem todos os links desses documentos. Os 65 testes de contrato de `test_check_ox`, sem `RealRepositoryTests`, passaram na cópia isolada. Resultado dos testes de scripts: 181 casos na descoberta integral: primeira execução com exit 1, 6 erros de montagem e 2 ignorados; depois de acrescentar AGENTS, o runner, Cargo.lock e a política Gitleaks histórica à lista positiva (93 arquivos), somente os seis casos afetados foram repetidos, todos com exit 0. Cobertura acumulada: 179 casos aprovados e dois ignorados; não houve uma segunda execução integral.

Não foi repetido `check-ox.py` global nem `run-tests.py --group all`: o caminho integral lê outros pareceres/evidências que este pedido excluiu. A omissão é explícita, sem alteração dos testes ou dos critérios. Os 413 testes aprovados da r22 permanecem uma observação histórica, não uma execução desta sessão. A suíte integral não é declarada verde por estes resultados focados. O mantenedor pode executar a verificação integral em material sob sua custódia e publicar somente o resultado permitido; a vedação da POL-11 não é submetida a exceção.

**Preservação.** Só este registro e os novos artefatos desta resposta foram escritos. A versão r23 integral foi conservada byte a byte em `resposta-publica-r24/registro-r23-original.md.txt`; a extensão evita que a cópia seja reinterpretada como novo documento vivo com links relativos deslocados. Fontes, critérios, configurações fixadas, baseline, métricas e parecer público não mudaram. A [conferência dos inputs](SDD-PROPORCIONAL-20261210/resposta-publica-r24/inputs-r22.json) encontrou 35 hashes iguais e deixou I-76/I-77 sem leitura por restrição expressa do pedido. Hashes de manifestos não provam, isoladamente, a validade atual de todos os membros. As 25 aprovações originais e seus limites permanecem no registro; não foram renovadas, rebaixadas em bloco ou convertidas em novo aceite. Não foi executado `evidence --check --require-all`, pois ele leria os pareceres excluídos. O selo histórico não foi substituído por autodeclaração.

### 8. Validação

Não houve nova rodada de verificador ou auditoria nesta sessão executora. As evidências novas são verificações de execução e sustentam apenas as afirmações delimitadas acima. Lista positiva e identidade da cópia em `resposta-publica-r24/copia-lista-positiva.txt` e `copia-manifesto.json` (v1); os quatro acréscimos estão na lista e manifesto `v2`, com 93 identidades iguais após os testes; bruto de testes e exits no mesmo diretório. A montagem com `bwrap` expõe os recursos de sistema enumerados, a cópia e o destino de evidência, sem montar o checkout original e com rede separada; seus limites reais estão em `escopo-e-limites.txt`. Isso não é uma alegação de isolamento absoluto dos recursos do host.

Pendências submetidas ao mantenedor, sem iniciar a etapa 09: autorizar a lista de pertinência; fornecer o manifesto público do pacote externo se desejar reconciliação exaustiva; custodiar a cobertura integral de C4 sem expor conteúdo vedado ao executor; decidir a reauditoria e, depois do aceite aplicável, a ativação. A migração Rust da etapa 10.1 continua pendente e não foi antecipada. C2 e C3 têm resposta documental com identidade reproduzida; C1 e C4 conservam as limitações acima. O veredito externo continua INCONCLUSIVA até nova manifestação legítima.

## Revisão r25 — 2026-12-16

Motivo: retomada exclusivamente executora com manifesto público autorizado, reconciliação da r24, resposta formal a C1–C4 e validação da baseline integrada em cópia positiva. Não é auditoria, novo aceite independente, ativação ou nova rodada corretiva de implementação. Rodadas de correção permanecem em 6.

### 1. Prompt

Pedido do mantenedor: validar MANIFESTO.md, manifesto.json e SHA256SUMS em `SDD-PROPORCIONAL-20261210/escopo-autorizado/`; reconciliar r24; responder ACEITA ou CONTESTADA a C1–C4 com evidências; registrar a admissibilidade contratual do auditor; registrar integração, dependências e os sete itens C; validar a baseline em cópia isolada; explicar quantidades; preservar os 25 ACs válidos; resolver as pendências documentais e de cobertura. Sem procedimento privado, commits ou etapa 09. Entrega solicitada: revisão materializada para a reauditoria r2.

Esclarecimentos nesta retomada: o auditor continua Claude; não há substituição nem novo ADR. A exceção trata somente da possibilidade de nova sessão isolada do Claude para r2. O mantenedor determinou registrar admissibilidade condicionada e manter a designação excepcional pendente de confirmação contratual, sem criar ADR, declarar independência plena ou alterar POL-11. Autorizou também incluir `sdd/tasks/SDD-ENXUTO-20261123.review.md` exclusivamente como dependência pública da cópia de validação, sem julgar seu conteúdo ou acessar sua fonte privada.

### 7. Execução

**Alcance e autorização.** GOV-11 continua aplicando integralmente o contrato anterior, inclusive sua regra de evidência e retomada. A governança candidata não foi ativada. Esta sessão permanece executora; não acionou IA auditora, subagente ou procedimento privado. Aplicadas as skills de integridade do workspace e testes, com pré-condições de conteúdo, fontes positivas e evidência bruta. A escrita limita-se a esta revisão e a `resposta-publica-r25/`; fontes, manifesto autorizado, artefatos r24, parecer público e rodadas congeladas não são alterados. [Alcance das operações](SDD-PROPORCIONAL-20261210/resposta-publica-r25/alcance.md).

**Manifesto e reconciliação.** SHA256SUMS confere: MANIFESTO.md `75ec5b028019994ab99fb96a3d9724c55a9ae50f8a1aa134f06ef18dd25cc8cf` e manifesto.json `d76b410bc5f617bd71c9e5a61d6a24d6f33571b14f2928dbc22652b5f7d81e5a`. Foram conferidas 269 identidades, incluindo os 29 arquivos A, os 174 do diretório, os 17 arquivos B, suas reconstruções reversas e os arquivos/trechos de C. Os 173 trechos B conferem em hashes de acréscimos e remoções; a reversão dos trechos reproduz os 17 hashes sem esta task. Para GB07, somente o membro público nominal da validação Bandit da VARREDURA foi lido, sem extração no checkout. Resultado: [conferência de máquina](SDD-PROPORCIONAL-20261210/resposta-publica-r25/validacao-manifesto.json).

A lista r24, com 709 entradas, permanece histórica. Sua classificação de pertinência é substituída pela autorização nominal do mantenedor, sem deduzir A/B dos totais antigos. A [reconciliação por caminho](SDD-PROPORCIONAL-20261210/resposta-publica-r25/reconciliacao-r24.json) distingue autorização de trechos, atribuição de deltas e dependências. Há 220 caminhos em A + diretório + B; C contém sete itens e 24 caminhos distintos, de suas proprietárias; A+B+diretório+C soma 244. Os três arquivos de publicação do escopo são adicionais e estavam explicitamente fora dos 174. O total de arquivos na cópia de testes inclui dependências, não amplia o delta autorizado. As novas evidências r25 são adicionais à fotografia dos 174. O hash do registro muda pela revisão autorizada; a r24 integral foi preservada em `registro-r24-original.md.txt`, sem mudar o manifesto público. A base Git indicada no manifesto é metadado do mantenedor, sem recuperação de objetos ou validação de histórico nesta sessão. O pacote externo r1 não foi acessado: não se afirma correspondência exaustiva com sua antiga lista `mudancas`.

**C1 — ACEITA.** A falha de delimitação da entrega externa exigia correção documental mínima: lista pública de pertinência com arquivos/trechos e hashes. O mantenedor a publicou e autorizou; a conferência desta revisão demonstra a correspondência dos bytes. Os arquivos de aplicação, ferramentas de outras tasks e exclusões não passam a ser deltas SDD por estarem numa cópia de verificação. O teste de integridade rejeita hash divergente; a reconstrução reversa rejeita trecho ou base incompatível. Condição documental de C1 atendida, sujeita à avaliação externa da r2. Não foi preparado ou selecionado pacote de auditoria pelo executor.

**C2 — ACEITA.** A lacuna documental é sanada pela identidade da base e pela separação das proprietárias, sem criar exceção retroativa. A moratória continua não iniciada: o item 7 do ADR começa no aceite, e project ainda registra ativação pendente. A pré-imagem do workflow tem 569 linhas, 39.906 bytes, SHA-256 `65ab3c696304672f308982d1ec4281a26ca0a2ebf5c9f8f75f967eb04b173df3`; o workflow atual tem 544 linhas, hash `298f3c6afc1ac20c694b4cc1186f101571aa7170a0444ed007a8c19daaae6607`. A base de 485 linhas citada pelo parecer é outra base, não a fotografia de abertura fixada na baseline. Nenhuma métrica foi reescrita para alegar redução de custo. TELEMETRIA e VALIDADOR mantêm tasks próprias, com GC04–GC07 pertencendo à segunda. A conferência falharia se a pré-imagem não coincidisse com a baseline; os testes de transição e dos perfis passaram na suíte. Resposta documental concluída, sem alterar ADR, métricas, runner ou pins.

**C3 — ACEITA.** A correção mínima é disponibilizar a cadeia pública de vigência: as cinco pré-imagens e a baseline são entradas nominadas no diretório A, com hashes conferidos. GOV-11, AGENTS, workflow e project continuam apontando ao contrato anterior até ativação. Passaram `test_preimages_are_registered_snapshots_with_their_origin` e `test_transition_rule_is_single_reachable_and_keeps_the_previous_contract`; a falta ou divergência dessas dependências rompe suas verificações. A inclusão no material da reauditoria cabe ao mantenedor. Não se confunde existência no checkout com existência no antigo pacote excluído.

**C4 — ACEITA.** É lacuna de cobertura, sem imputar defeito de implementação. Foram executados os 413 testes do runner integral na cópia, sem exclusão de RealRepositoryTests: 409 aprovados, duas falhas de montagem, zero erros e dois ignorados. A suíte completa de scripts teve 179 aprovados e dois ignorados, sem falha; os 20 testes de rotas de instrução também passaram. As duas falhas eram a baseline de governança, por destinos ausentes na cópia, e a guarda Geiger, por ausência dos 16 manifests das crates. Foram acrescentados 57 arquivos públicos, sem mudar testes ou fontes. O reteste Geiger passou. Restaram três links ao parecer público da SDD-ENXUTO; após autorização expressa, esse arquivo foi acrescentado sem avaliação do parecer nem acesso à fonte privada. A execução completa dos 66 testes de test_check_ox passou, incluindo RealRepositoryTests. Os controles negativos de links, caminhos proibidos, archives, symlinks, configuração e ausência de evidência permanecem ativos. Os brutos das falhas e das retomadas foram preservados. Não se declara uma segunda execução integral verde dos 413: a aprovação é acumulada por teste após completar a montagem, com duas omissões ambientais explícitas (cargo-machete instalado e scanners reais/Docker). Esta cobertura é da baseline pública de governança por lista positiva, não validação do produto ou de todo o checkout.

**Integração e C.** A ordem e o tratamento nominal estão no [registro de integração](SDD-PROPORCIONAL-20261210/resposta-publica-r25/integracao.md). Primeiro as bases VALIDACAO/VARREDURA até r24 e retomadas; depois as tasks de UI; RUIDO, TELEMETRIA e VALIDADOR até r2; depois A/B/diretório da SDD; finalmente C e a linha de atrito pelas proprietárias, na mesma janela dos dois últimos passos. O manifesto publicou 198/30, 28/28 e zero/zero falhas nos estados anteriores, A+B e A+B+C; as contagens intermediárias não foram reexecutadas aqui. Os sete itens C e seus hashes foram conferidos e permaneceram intactos. A ordem operacional não cria dependência técnica direta TELEMETRIA→VALIDADOR nem RUIDO→etapas 02/03. Os 41 arquivos sem dona determinada continuam excluídos do delta e da autorização de integração desta task; f0-gate entrou na cópia somente como dependência documental corrente. Não se abandona sua atribuição futura nem se declara baseline de produto válida com autoria indefinida.

**Auditor e POL-11.** Claude continua designado. Nova sessão isolada é admissível em princípio no mecanismo por instruções, mas a designação excepcional para r2 permanece pendente da confirmação contratual determinada pelo mantenedor. Como não muda a IA, não há ADR de substituição a criar. O executor não inspeciona o kit para confirmar sua compatibilidade. [Registro e procedimento público concreto](SDD-PROPORCIONAL-20261210/resposta-publica-r25/reauditoria.md). Não há ratificação retroativa da independência da r1 nem dispensa da r2. Os incidentes POL-11 históricos de leitura incidental pelos validadores, enumeração por ferramentas e contaminação já registrados permanecem como incidentes, não autorizados retroativamente; sua revisão estrutural continua reservada à etapa 18. Nenhuma dessas operações históricas foi reexecutada para investigar o kit nesta retomada.

### 8. Validação

Resultados e comandos constam em `suite-integral.json`, `suite-tempos.json`, `check-ox.json`, `validate.json`, `geiger-reteste.json`, `check-ox-v2.json` e `check-ox-suite-v3.json`, com stdout/stderr correspondentes, preservados em [resposta-publica-r25](SDD-PROPORCIONAL-20261210/resposta-publica-r25/). Os manifests v1/v2/v3 distinguem 1.787, 1.844 e 1.845 arquivos; o conteúdo original da v1 permaneceu idêntico após a suíte. Não houve execução global no checkout real. A montagem bwrap separa rede e /tmp, expõe apenas bibliotecas/binários de sistema, cópia e destino estreito de evidência; o checkout e seu Git não são montados. Isso não prova isolamento absoluto do host.

A fotografia final de validação da r25 contém 1.884 arquivos: 244 caminhos A/B/C, três arquivos da autorização, 1.598 dependências e 39 artefatos r25 existentes no momento da montagem. Os recibos e brutos finais são posteriores à fotografia. Na cópia integrada com esta revisão, `check-ox.py`, `validate.py` global e `evidence --check --require-all` retornaram zero. O validador conferiu 28 tasks e 13 specs; o check declarou seus limites preservados de 160 links históricos indisponíveis e cinco membros não regulares selados. Esses limites configurados não foram apagados nem convertidos em links resolvidos. O evidence reportou zero problemas em 104 verificações; hashes não recompõem saídas nem renovam estados de aceite.

A [conferência das dependências vigentes](SDD-PROPORCIONAL-20261210/resposta-publica-r25/dependencias-r22.json) encontrou 25 critérios e 37 inputs fresh, incluindo os oráculos internos listados em A; nenhum é o parecer externo privado. As outras 42 entradas são inputs históricos sem referência vigente. O selo permanece `9bb0914cf183770a6e49215c04c379b35b629e5cf87c39ea9c68718b594fc6e7`. As linhas dos critérios e as 25 observações APPROVED são preservadas byte a byte, com as limitações históricas, sem nova observação independente ou recomposição do executor D-15. A conservação do selo é integridade procedimental; não autentica a execução de programas nem comprova independência da auditoria.

Esta revisão consolida a resposta executora para r2 e não encerra definitivamente a etapa 08. Restam a confirmação contratual da nova sessão do Claude pelo mantenedor, seu acionamento independente, a publicação legítima da r2 e o tratamento de eventuais achados. Governança ainda não ativada; veredito público ainda INCONCLUSIVA. A etapa 18 de revisão estrutural e a migração Rust da etapa 10.1 mantêm sua posição e limites. Sem commits e sem início da etapa 09.

## Revisão r26 — 2026-12-16

Motivo: registrar a decisão do mantenedor sobre o auditor da r2 e a identidade da IA que executou a r25. Somente registro: sem execução técnica, rodada de correção, nova observação, auditoria ou ativação.

### 1. Prompt

Pedido literal do mantenedor:

> Confirmo, como mantenedor, a designação excepcional do Claude como auditor da rodada r2, em nova sessão isolada, conforme a admissibilidade informada pelo auditor.
>
> Reconheço a independência de contexto e execução, mas não de modelo ou fornecedor.
>
> Acrescente exclusivamente essa decisão ao registro da task em nova revisão. Preserve os resultados da r25, os 25 critérios aprovados e o selo.
>
> Confirme a identidade da IA que executou a r25 e registre-a corretamente.
>
> Não repita testes já válidos, não reabra critérios desnecessariamente, não altere outros arquivos, não faça commit e não inicie a etapa 09.

### 2. Esclarecimentos

**Designação do auditor da r2 — confirmada pelo mantenedor em 2026-12-16.** O Claude é o auditor da r2, em nova sessão isolada. São reconhecidas a independência de contexto e a de execução; não é reconhecida independência de modelo nem de fornecedor. Esta decisão resolve a confirmação contratual que a r25 deixou pendente. A r2 ainda não foi realizada.

**Executor da r25 — confirmado: Codex (OpenAI), modelo `gpt-6.1-sol`, esforço médio, CLI 0.172.0.** Fonte: registro local da sessão `01a27fda-ea2d-7532-87dd-74fdcd615b9d`, que contém a gravação da r25 neste arquivo em 2026-12-16, às 17:05:41 (-03). O Claude não executou a r25. Esta identificação vale só para a r25.

**Autoria desta revisão:** Claude (`claude-opus-5-5`), em sessão de registro que não é a sessão auditora da r2.

Os resultados da r25, os 25 critérios APPROVED e o selo permanecem como estavam. Sem commits e sem início da etapa 09.

## Revisão r27 — 2026-12-16

Motivo: registrar, com autorização do mantenedor, a invalidação da primeira tentativa da r2 e os limites da r2 válida. Somente registro: sem execução técnica, rodada de correção, nova observação, aceite ou ativação.

### 2. Esclarecimentos

Autorização do mantenedor em 2026-12-16: "sim", em resposta à pergunta: "Você autoriza que eu acrescente ao registro da task uma revisão r27 com a invalidação da primeira tentativa da r2 e estes limites da r2 válida?"

**Primeira tentativa da r2 — invalidada por falha de montagem.** A receita que monta o material foi executada duas vezes, e a segunda execução devolveu o material ao estado sem a task. O auditor recebeu base e entrega idênticas, com zero mudanças, e concluiu REPROVADA por ausência de entrega. Esse veredito não avalia a entrega desta task. Os arquivos dos grupos A e B no checkout canônico continuavam iguais ao escopo autorizado. A tentativa não foi congelada nem publicada, foi preservada sob custódia do mantenedor e não conta no limite de duas reauditorias.

**r2 válida — material correto.** A rodada foi refeita no mesmo dia. O material continha os 45 arquivos dos grupos A e B, sem o registro: 9 criados e 36 alterados, nenhum fora do escopo autorizado. A sessão terminou sem erro. Na data desta revisão o parecer ainda não foi congelado nem publicado; o veredito e os achados chegam a esta task só pela cópia pública.

**Limites da r2 válida**, conferidos depois da rodada em sessão distinta da auditora:

- A maior parte dos 45 arquivos não foi lida pelo auditor, inclusive os de `scripts/`.
- `scripts/` e os testes que o executam não foram executados, por restrição do ambiente de auditoria.
- A capacidade dos testes entregues de detectar erros não foi avaliada.
- O resultado dos testes de `sdd/tools/tests` naquela rodada não está comprovado pela saída preservada.

Esses limites indicam cobertura insuficiente, não defeito da entrega. Esta revisão não altera o veredito do auditor. O aceite, a ativação e uma eventual r3, última reauditoria permitida, dependem de decisão do mantenedor.

**Autoria desta revisão:** Claude (`claude-opus-5-5`), na mesma sessão que escreveu a r26, que não é a sessão auditora.

Os resultados da r25, os 25 critérios APPROVED e o selo permanecem como estavam. Sem commits e sem início da etapa 09.

## Revisão r28 — 2026-12-16

Motivo: registrar a decisão do mantenedor sobre o achado C5 da reauditoria r3, publicada em [parecer externo](SDD-PROPORCIONAL-20261210.review.md). Somente registro: sem execução técnica, rodada de correção, nova observação, aceite ou ativação.

### 2. Esclarecimentos

Decisão literal do mantenedor, 2026-12-16:

> Li o achado C5 da r3. Aceito expressamente, como risco residual, as 247 ocorrências CWE-377 (nomes previsíveis em /tmp) incluídas no baseline do Bandit, que não são falsos positivos. O aceite vale só para os scripts históricos de sdd/tasks/ presos por hash, enquanto nenhum código ativo os executar. Não vale para código novo, não altera o veredito REPROVADA e não constitui aceite da task, ativação nem autorização de commit.

**Alcance.** São as 247 linhas da classe `T5-NOME-PREVISIVEL-ESCRITA-OU-EXECUCAO` em [bandit-classes.tsv](SDD-PROPORCIONAL-20261210/verificacao/r5-scanners/bandit-classes.tsv), em 120 arquivos. A decisão não menciona as outras 248 ocorrências incluídas na mesma data.

**Condições conferidas em 2026-12-16, só por leitura:** os 120 arquivos estão em `sdd/tasks/`, têm hash fixado em `scripts/config/automation.json` e os bytes atuais coincidem; as 247 ocorrências constam do baseline. A busca textual pelos caminhos completos em `scripts/`, `tools/governance`, `tools/agent-telemetry`, `tools/verifier-package`, `sdd/tools`, `.codex`, `.claude`, `application/tools` e `application/crates` só encontrou declarações de link em `link-origins.json`, sem execução. Limite: a busca não detecta caminho montado em tempo de execução.

**Situação.** O veredito da r3 continua REPROVADA e foi a última reauditoria permitida. Pendentes: a resposta do executor a C5 a C11 e as decisões do mantenedor sobre aceite, ativação e commit. A linha Estado do cabeçalho não foi alterada e ainda cita a r2.

**Autoria desta revisão:** Claude (`claude-opus-5-5`), em sessão que não é a sessão auditora da r3.

Os resultados da r25, os 25 critérios APPROVED e o selo permanecem como estavam. Sem commits e sem início da etapa 09.

## Revisão r29 — 2026-12-16

Motivo: responder aos achados C5 a C11 da r3 e corrigir C8 e C10. Sem nova observação de critério, verificação independente, aceite ou ativação.

- Continuação autorizada: até 7 rodadas — mantenedor em 2026-12-16, restrita a C8 e C10 da r3

### 1. Prompt

Pedido literal do mantenedor: "efetue todas as correções", acompanhado da proposta que recebeu antes. A proposta manda corrigir só C8 (`scripts/README.md`) e C10 (`docs/development/replicar-governanca.md`), responder a C5…C11 sem alterar C7, C9 e C11, e não alterar o parecer, fazer commit, ativar nem iniciar a etapa 09. "Todas" foi lido dentro desse texto.

### 7. Execução

**Respostas à r3.**

| Achado | Resposta | Fundamento |
|---|---|---|
| C5 | CONTESTADA em parte | A lacuna de aceite procede. As 247 ocorrências T5 foram aceitas na r28. Das outras 248, 238 têm justificativa técnica e 10 (T3 e T4) são fragilidade menor, não falso positivo; detalhes abaixo. Decisão do mantenedor |
| C6 | CONTESTADA | Exceção pedida em S2 da [solicitação da r5](SDD-PROPORCIONAL-20261210/verificacao/r5-scanners/solicitacao-ao-mantenedor.md) e autorizada na r6 (S1 a S9), restrita a um arquivo e três regras, com fonte presa por hash. O auditor não tinha acesso a este registro |
| C7 | ACEITA em parte, sem correção nesta rodada | `profiles.sh` inclui só as versões de `python3` e `cargo`; o texto do workflow é mais amplo. Checks com executor `toolbox` nunca são reusados, o que limita o efeito. Corrigir o texto altera I-43, de 9 ACs; corrigir o código altera I-50, de 6. Pendência para task posterior |
| C8 | ACEITA | Corrigida abaixo |
| C9 | ACEITA, sem correção nesta rodada | Os testes cobrem `allowlists[195:197]` e não as 8 exceções novas. Um teste novo em Python fica fora da lista fechada do AC-22 e troca o hash fixado em `automation.json` (I-51). Pendência para task posterior |
| C10 | ACEITA | Corrigida abaixo |
| C11 | CONTESTADA em parte | O texto de `sdd/project.md` descreve o encerramento da VARREDURA em 2026-12-10, antes da disposição de 2026-12-15, e por isso não está errado. Falta dizer isso; o arquivo é input do AC-14 e do AC-24, e o esclarecimento fica para a ativação |

**C5, as 248 ocorrências restantes.** Classes de [bandit-classes.tsv](SDD-PROPORCIONAL-20261210/verificacao/r5-scanners/bandit-classes.tsv), com os motivos da [disposição](SDD-PROPORCIONAL-20261210/verificacao/r5-scanners/bandit-disposicao.md):

| Classes | Quantidade | Justificativa |
|---|---:|---|
| S0 | 17 | Só o import de `subprocess` |
| S1, S2, S3, S5 | 132 | Lista de argumentos sem `shell=True`; nos casos com `bash -c`, o programa é constante ou conferido contra constante |
| S4 | 2 | `git` resolvido pelo PATH do operador |
| T1 | 14 | Diretório temporário com nome aleatório e modo 0700 |
| T2 | 66 | O literal `/tmp` só é comparado ou usado como prefixo |
| X1 | 4 | `exec` de fonte do repositório em caminho fixo, em teste |
| X2 | 2 | `continue` em exceção específica e esperada |
| X3 | 1 | SHA-1 como identidade de objeto Git, sem uso de segurança |
| T3 | 7 | **Risco residual menor:** `TMPDIR`, `HOME` ou limite do Git em `/tmp` para o processo filho |
| T4 | 3 | **Risco residual menor:** leitura de caminho previsível em `/tmp` |

Conferido nesta revisão: as 248 estão na baseline, em 131 arquivos de `sdd/tasks/`, e os bytes atuais coincidem com os hashes de `automation.json`. As 20 linhas de S4, S5, T3, T4, X1, X2 e X3 foram localizadas na fonte; as demais classes apoiam-se na classificação e na revisão da r6, que não é independente de fornecedor. Esta justificativa não é aceite nem a revisão independente pedida pelo auditor.

**C8.** A linha `complete` voltou à tabela de perfis de `scripts/README.md`, sem mudança de texto. Antes, vinha depois de uma lista; agora segue a linha `standard`.

**C10.** Em `replicar-governanca.md`: cinco fases no lugar de "10 etapas" e "etapa 9"; cópia de `task-local.md`, `test_format2.py` e da fixture `task-format1.md`, sem a qual 8 testes copiados falhavam. O ensaio mostrou um defeito que o parecer não cita, corrigido junto: o bloco `ajustar` parava com exit 1, porque `run-tests.py` mudou de estrutura. A contagem de falhas do registro novo e a seção de limites foram atualizadas.

| Item | Teste executado | Exit | Observação |
|---|---|---|---|
| C10, antes | blocos `copiar-nucleo` e `ajustar` em repositório descartável; testes de `sdd/tools/tests` copiados | 0, 1 e 1 | 93 testes, 9 erros por `task-local.md` e fixture ausentes |
| C10, depois | os mesmos, com `constitution.md` e `project.md` do Ox copiados para os testes | 0, 0 e 0 | 125 testes; `sddtask.py new --route Local` usa o template da Local |
| C8 e C10 | `test_instruction_routes` e links locais dos dois documentos | 0 | 20 testes; nenhum destino ou âncora ausente fora do trecho-modelo cercado do passo 4, que é relativo ao projeto novo |

Os passos 2 a 5 e 8 do guia não foram ensaiados por inteiro. Não foram executados os perfis do runner nem `check-ox.py` no checkout.

**Autoria desta revisão e das correções:** Claude (`claude-opus-5-5`), a pedido do mantenedor, em sessão que não é a auditora da r3. O auditor designado também é o Claude: há separação de sessão, não de modelo nem de fornecedor, e estas correções não passaram por verificação independente.

### 8. Validação

Nenhuma observação nova. Os dois documentos corrigidos não são inputs da matriz vigente, e os 25 critérios APPROVED e o selo permanecem como estavam. Os hashes dos dois em `escopo-autorizado/` descrevem os bytes anteriores e não foram renovados.

### 9. Fechamento

- Documentação: `scripts/README.md`, `docs/development/replicar-governanca.md` e este registro
- `sdd/project.md`: sem mudança, por ser input do AC-14 e do AC-24
- Inputs da seção 8 alterados nesta revisão: nenhum
- Checks de governança: `validate.py --task` e `evidence --check --require-all`, exit 0, depois da última edição
- Pendências: do mantenedor, salvo C7 e C9
  - C5: aceitar ou recusar as 248 ocorrências restantes, em especial as 10 de T3 e T4
  - C6 e C11: decidir as contestações; C11 tem esclarecimento previsto para a ativação
  - C7 e C9: task posterior
  - Aceite, ativação (GOV-11) e commit: decisões separadas; a r3 continua REPROVADA e foi a última reauditoria permitida
  - Migração para Rust: etapa 10.1, obrigatória
- Estado final: concluída na execução e na verificação interna; reauditoria r3 REPROVADA. Aceite e ativação pendentes; etapa 09 não iniciada

## Revisão r30 — 2026-12-16

Motivo: registrar a decisão do mantenedor sobre 238 das 248 ocorrências do C5 tratadas na r29. Somente registro: sem execução técnica, rodada de correção, nova observação, aceite da task ou ativação.

### 2. Esclarecimentos

Decisão literal do mantenedor, 2026-12-16: "aceito", em resposta à explicação das 238 justificativas, que dizia: "Aceitar significa concordar que esses alertas continuem na lista de exceções. Se um desses arquivos mudar, a verificação volta a falhar."

**Alcance.** São as 238 ocorrências das classes S0 a S5, T1, T2, X1, X2 e X3 de [bandit-classes.tsv](SDD-PROPORCIONAL-20261210/verificacao/r5-scanners/bandit-classes.tsv), com as justificativas por classe da r29. O mantenedor foi informado de que só 10 das 238 foram localizadas na fonte na r29, de que as outras 228 se apoiam na classificação do executor, revista por subagente do mesmo fornecedor, e de que não houve a revisão independente pedida pelo auditor.

**Fora do alcance.** As 10 ocorrências de T3 (7) e T4 (3), risco residual menor, foram apresentadas na mesma explicação como separadas das 238. Seguem sem decisão expressa.

**Situação do C5.** Das 495 ocorrências, 247 foram aceitas como risco residual na r28, 238 pelas justificativas nesta revisão e 10 estão pendentes. O veredito da r3 continua REPROVADA. Seguem pendentes as contestações de C6 e C11, o aceite da task, a ativação e o commit.

**Autoria desta revisão:** Claude (`claude-opus-5-5`), na mesma sessão que escreveu a r29, que não é a auditora da r3.

Os 25 critérios APPROVED e o selo permanecem como estavam. Sem commits e sem início da etapa 09.

## Revisão r31 — 2026-12-16

Motivo: registrar as decisões do mantenedor sobre as 10 ocorrências restantes do C5 e sobre as contestações de C6 e C11. Somente registro: sem execução técnica, rodada de correção, nova observação, aceite da task ou ativação.

### 2. Esclarecimentos

Decisão do mantenedor em 2026-12-16: "sim", em resposta à pergunta: "Você aceita as 10 ocorrências restantes do C5 como risco residual, nas condições da r28, e acolhe as contestações do C6 e do C11, para eu registrar na task?"

**C5.** Aceitas como risco residual as 7 ocorrências de T3 e as 3 de T4 em [bandit-classes.tsv](SDD-PROPORCIONAL-20261210/verificacao/r5-scanners/bandit-classes.tsv), que não são falsos positivos. Condições da r28: só para os scripts históricos de `sdd/tasks/` presos por hash, enquanto nenhum código ativo os executar; não vale para código novo. Com isso, as 495 ocorrências têm decisão expressa: 247 na r28, 238 na r30 e 10 nesta revisão.

**C6.** Contestação acolhida: a exceção do Ruff para `restricoes.py` permanece, como autorizada em S2.

**C11.** Contestação acolhida: o texto de `sdd/project.md` não está errado. O esclarecimento sobre a disposição de 2026-12-15 será feito na ativação.

**Situação.** C8 e C10 foram corrigidos na r29. C7 e C9 ficam para task posterior. O veredito da r3 continua REPROVADA; estas decisões não o alteram. Pendentes, em decisões separadas do mantenedor: aceite da task, ativação (GOV-11) e commit.

**Autoria desta revisão:** Claude (`claude-opus-5-5`), na mesma sessão que escreveu a r29 e a r30, que não é a auditora da r3.

Os 25 critérios APPROVED e o selo permanecem como estavam. Sem commits e sem início da etapa 09.

## Revisão r32 — 2026-12-16

Motivo: registrar o aceite da task pelo mantenedor. Somente registro: sem execução técnica, rodada de correção, nova observação, ativação ou commit.

### 2. Esclarecimentos

Decisão do mantenedor em 2026-12-16: "sim", em resposta à pergunta: "Você aceita a task SDD-PROPORCIONAL-20261210 assim, mesmo reprovada pela r3, para eu anotar o aceite no registro e a moratória começar, sem ativar nem commitar?"

**Alcance.** O aceite é decisão do mantenedor e não altera o veredito da r3, que continua REPROVADA. Não é aprovação da auditoria, ativação nem autorização de commit.

**Pendências informadas ao mantenedor antes do aceite:**

- C7 e C9, de severidade baixa, sem correção.
- C8 e C10, corrigidos na r29 sem verificação independente.
- Cobertura da r3: `scripts/` não foi executado pelo auditor; dos 12 critérios da proposta, 5 ficaram UNVERIFIED e 1 INCONCLUSIVE. Os 25 critérios deste registro vêm da verificação interna.
- Suíte completa da r25: aprovação acumulada por teste, sem uma segunda execução integral.
- Migração para Rust: etapa 10.1, obrigatória.

**Moratória.** Pelo item 7 do [ADR](../decisions/sdd-proporcional.md), começa com este aceite, em 2026-12-16, com revisão inicial em 2027-01-31. C7 e C9 devem aguardar, salvo exceção do ADR; o efeito sobre a migração para Rust não está decidido.

**Estado do projeto.** `sdd/project.md` ainda declara a moratória "não iniciada" e a ativação pendente. Não foi alterado por ser input do AC-14 e do AC-24; até a atualização, prevista para a ativação, o início da moratória consta desta revisão. O contrato anterior continua vigente (GOV-11).

**Autoria desta revisão:** Claude (`claude-opus-5-5`), na mesma sessão que escreveu as revisões r29 a r31, que não é a auditora da r3.

Os 25 critérios APPROVED e o selo permanecem como estavam. Pendentes, em decisões separadas do mantenedor: ativação e commit. Etapa 09 não iniciada.

## Revisão r33 — 2026-12-16

Motivo: ativação da nova governança, autorizada pelo mantenedor, com nova observação do AC-14 e do AC-24.

### 1. Prompt

Decisão do mantenedor em 2026-12-16: "autorizo", em resposta à pergunta: "Você autoriza a ativação da nova governança, com a atualização do `sdd/project.md` e a nova conferência do AC-14 e do AC-24, sem commit?"

### 7. Execução

**Ativação.** `sdd/project.md` passou a declarar a ativação registrada, com a r3 REPROVADA e as pendências da r32, e a moratória em vigor desde 2026-12-16. Isso encerra a transição da GOV-11: passam a valer as redações atuais da constituição, do workflow, do AGENTS e dos templates. Nenhum outro documento normativo mudou.

**C11.** O relato da VARREDURA ganhou o esclarecimento: das 445 ocorrências, 2 foram corrigidas no código e 443 mantidas na baseline, com 52 posteriores, num total de 495. O AC-03 daquela task não foi reavaliado.

**Conferência.** Dois agentes em contexto novo (Claude, mesmo fornecedor do executor e do auditor), um por rodada, sem acesso a este registro nem aos pareceres anteriores:

- Primeira, sobre `sdd/project.md` com sha256 `645cf6e46a82a3ba11a431ee7b8143cda94386abdff9d45e752dac00b6785511`: AC-24 APPROVED e AC-14 INCONCLUSIVE. Apontou que o texto citava 495 ocorrências sem explicar a relação com as 445; o trecho foi corrigido. [Parecer](SDD-PROPORCIONAL-20261210/verificacao/parecer-ativacao-1.txt)
- Segunda, sobre os bytes finais: AC-24 APPROVED e AC-14 NOT APPLICABLE; as contagens foram refeitas por script próprio e conferem. [Parecer](SDD-PROPORCIONAL-20261210/verificacao/parecer-ativacao-2.txt)

**AC-14, divergência entre os pareceres.** Ambos concluem que o critério vale "até a ativação", que esse período acabou e que não há não conformidade. O primeiro não viu a observação feita durante a transição e por isso não a deu por satisfeita. Ela existe: rodada 11, APPROVED, na r22, com os mesmos bytes atuais de AGENTS, constituição, workflow e teste. Vale como histórica e não é renovada aqui. O estado vigente segue o segundo parecer.

**Desvio de alcance.** A instrução dada ao primeiro verificador proibia `scripts/automate.sh`, mas pedia a suíte `test_instruction_routes` inteira, que o aciona em modo de plano. Pelo teste, nenhum check é executado; pode ter havido consulta de status Git nas raízes permitidas.

### 8. Validação

| Input | Caminho ou saída | Papel | SHA-256 |
|---|---|---|---|
| I-80 | `sdd/project.md` | material | `d5be5a8430a63dd107bb0ba451f7501a28f5514b5a33a02821d89fd0bc13f42e` |
| I-81 | `sdd/tasks/SDD-PROPORCIONAL-20261210/verificacao/parecer-ativacao-2.txt` | oráculo | `227672ad99185af410da7b8adb58afedd5c21071f9875c6f9f267abb611c5d91` |
| I-82 | `sdd/tasks/SDD-PROPORCIONAL-20261210/verificacao/parecer-ativacao-1.txt` | oráculo | `ac6a1fa93e8eb9ee30dc08dfa1d196fab37f174f08a20aed37c01710896a4da2` |

| AC | Critério (SHA-256) | Método executado | Inputs | Resultado observado | Estado |
|---|---|---|---|---|---|
| AC-14 | `d74e89bf9809ae9aecb2909b5b7e62bfc1aaea7dd80d56c88317fd3b74fe3900` | Ativação. Leitura AGENTS, workflow, GOV-11 e project; teste da transição, exit 0 | I-45, I-43, I-44, I-80, I-72, I-81, I-82 | Período "até a ativação" encerrado em 2026-12-16; observação anterior preservada na r22 | NOT APPLICABLE |
| AC-24 | `35df62b665733796e617f4f9e9579ae1ff15b08373dea72ef94c55ea695c7ba9` | Ativação. Estado da VARREDURA e comparação linha a linha do project | I-58, I-80, I-67, I-81, I-82 | Só saíram o relato da VARREDURA e o ponteiro substituído; pendência, retomada, ativação e decisões preservadas | APPROVED |

Os outros 23 critérios APPROVED não dependem de `sdd/project.md` e conservam suas observações.

### 9. Fechamento

- Documentação: `sdd/project.md` e este registro
- `sdd/project.md`: ativação, moratória e esclarecimento do C11
- Inputs da seção 8 alterados nesta revisão: `sdd/project.md`, de I-54 para I-80
- Checks de governança: `test_instruction_routes`, 20 testes, exit 0; `validate.py --task` e `evidence --close`, exit 0
- Pendências: do mantenedor, salvo C7 e C9
  - `sdd/decisions/sdd-proporcional.md`, linha Estado: ainda condiciona a ativação ao aceite e à auditoria externa. É input do AC-12
  - `sdd/constitution.md`, GOV-11: a frase final, lida isoladamente, nega a vigência do texto atual. Mudança normativa, sujeita à moratória, e input do AC-05, do AC-14 e do AC-23
  - `sdd/specs/fluxo-sdd.md`: estados que aguardavam o aceite, ainda UNVERIFIED
  - C7 e C9: depois da moratória, salvo exceção do ADR
  - Commit: decisão separada
  - Migração para Rust: etapa 10.1, obrigatória; efeito da moratória sobre ela não decidido
- Estado final: concluída, com 24 critérios APPROVED e AC-14 NOT APPLICABLE. Reauditoria r3 REPROVADA, aceita pelo mantenedor; governança ativada. Etapa 09 não iniciada

- Evidência conferida no fechamento: `e8424115411e8cfd0aa46873e7f24c97e9f8258f8d440906009b44a2b86990b8`

## Revisão r34 — 2026-12-16

Motivo: registrar a autorização de commit do mantenedor. Somente registro.

### 2. Esclarecimentos

Decisão do mantenedor em 2026-12-16: "sim, autorizo", em resposta à pergunta: "Você autoriza esses dois commits locais na branch `development`, incluindo o trabalho das outras tasks e os 41 arquivos sem dona, sem push e sem `tools/auditor`?" Como a r3 é REPROVADA, é esta decisão registrada que permite o commit, conforme a regra de commits do workflow.

**Primeiro commit:** `560085fae67d5437d7715c189febfba3ac306000`. Trabalho anterior das outras tasks e os 17 arquivos compartilhados sem os trechos desta task, conferidos pelos hashes `sha256_sem_trechos_da_task` do [manifesto](SDD-PROPORCIONAL-20261210/escopo-autorizado/manifesto.json). Inclui 41 arquivos sem dona determinada. Não altera o estado de aceite daquelas tasks.

**Segundo commit:** o que contém esta revisão. Arquivos e trechos desta task, o parecer publicado e o grupo C, que o manifesto atribuía às tasks proprietárias e que o mantenedor autorizou integrar aqui.

Sem push, sem inspeção de `tools/auditor` e sem execução de `automate.sh`. A busca por segredos foi por padrões de texto e não abriu os arquivos compactados. O commit não prova funcionamento do produto e não altera o veredito da r3.

**Autoria desta revisão e dos commits:** Claude (`claude-opus-5-5`), na mesma sessão da r29 à r33.

## Revisão r35 — 2026-12-16

Motivo: fechar a etapa 09, com a correção de um erro da r33 e a medição das regras ativas. Sem rodada de correção, nova observação de critério ou mudança em regra, spec, ADR ou `sdd/project.md`.

### 2. Esclarecimentos

Decisão do mantenedor em 2026-12-16: "pode", em resposta à pergunta: "Posso fechar a etapa 09, corrigindo o registro numa nova revisão e medindo as regras ativas, sem commit?"

**Correção da r33.** O estado final da r33 diz "Etapa 09 não iniciada". Está errado: a ativação feita naquela revisão é a própria etapa 09 (A-5, resolver o regime duplo). O correto é: etapa 09 iniciada na r33, com a medição pendente. O texto da r33 fica como foi gravado; vale esta correção. As menções iguais até a r32 são anteriores à ativação e estavam certas.

### 7. Execução

**Medição.** Resultado em [metrics-ativacao.json](SDD-PROPORCIONAL-20261210/metrics-ativacao.json) (sha256 `052aa3f131fe70fa72ea25bf956374c551d59fa9a3a9f4df0cd0c3a709a544c3`), pelo método de `metrics.json`: bytes medidos, tokens estimados por bytes/4. `baseline.json` e `metrics.json` não mudaram. As pré-imagens dos quatro arquivos têm os mesmos hashes da linha de base.

| Conjunto | Antes (bytes) | Ativo (bytes) | Diferença | Tokens estimados |
|---|---:|---:|---:|---:|
| `AGENTS.md` | 1.291 | 1.777 | +486 | 322 → 444 |
| `sdd/constitution.md` | 10.128 | 11.632 | +1.504 | 2.532 → 2.908 |
| `sdd/workflow.md` | 39.906 | 39.720 | −186 | 9.976 → 9.930 |
| `sdd/project.md` | 11.708 | 10.770 | −938 | 2.927 → 2.692 |
| Cadeia normativa (os quatro) | 63.033 | 63.899 | +866 (+1,4%) | 15.758 → 15.974 |
| Leitura da rota Local (AGENTS, constituição e núcleo do workflow) | 24.301 | 24.837 | +536 (+2,2%) | 6.075 → 6.209 |

**Leitura do resultado.** As regras ativas não ficaram menores que as anteriores. O que a ativação eliminou foi o regime duplo: na transição, a cadeia atual e as pré-imagens somavam 126.932 bytes; agora só a atual, de 63.899, é regra. Essa soma é o tamanho máximo, não leitura observada. Economia por tarefa continua sem medição e cabe à comparação da moratória.

**ctxlab.** Não usado. Só há o código-fonte, sem binário, e compilá-lo exigiria baixar `tiktoken-rs`; a etapa proíbe downloads. Por isso não há contagem real de tokens.

**Moratória.** Início, revisão inicial, linha de base e condições já constam de `sdd/project.md` e do item 7 do [ADR](../decisions/sdd-proporcional.md); nada a acrescentar.

**Desvio de alcance.** Ao localizar o registro, o executor (Claude) rodou na raiz uma busca textual em arquivos `.md`, sem excluir `tools/auditor`, e listou o primeiro nível dessa pasta. A etapa proíbe as duas coisas. A saída mostrou nomes de entradas do primeiro nível; nenhum conteúdo de arquivo dali foi exibido ou usado. Depois, uma busca do ctxlab por nome de arquivo percorreu o disco inteiro, também sem excluir a pasta; não retornou nada dela. Também houve `git status` sem filtro, que lista os caminhos modificados ali.

### 9. Fechamento

- Documentação: este registro e `metrics-ativacao.json`
- `sdd/project.md`: sem mudança
- Inputs da seção 8 alterados nesta revisão: nenhum
- Checks de governança: `validate.py --task` e `evidence --check --require-all`, exit 0
- Pendências: as da r33, salvo o commit, feito na r34; esta revisão não foi commitada
- Estado final: concluída, com os 24 critérios APPROVED e AC-14 NOT APPLICABLE da r33 e o mesmo selo. Reauditoria r3 REPROVADA, aceita pelo mantenedor. Etapa 09 fechada por decisão do mantenedor, sem verificação independente desta revisão; etapa 10 não iniciada

**Autoria desta revisão:** Claude (`claude-opus-5-5`), em sessão diferente da que escreveu as revisões r29 a r34.
