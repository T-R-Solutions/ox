# COMMITS-AUDITOR-20261203 — Exceção de commits na POL-11

- Data de abertura: 2026-12-03
- Rota: Completa — altera autorização de acesso na constituição
- Revisão atual: r1
- Spec(s): `sdd/specs/auditoria-independente.md`
- Estado: concluída

## 1. Prompt

Pedido original (literal): "altere o A POL-11 diz: […texto anterior da POL-11…] com a exceção de commits. Quando o usuário pedir ao codex para criar commits, ele acessa todos os diretórios do projeto, incluindo o tools/auditor. MAs somente para criar os commits (incluindo arquivos não versionados)"

### 1 - Objetivos

Permitir que o Codex acesse `tools/auditor` para criar commits pedidos pelo usuário, e somente para isso.

### 2 - Requisitos

- Escrever a exceção na POL-11 vigente e alinhar as autoridades que repetem a vedação.
- Registrar a mudança em ADR, como a constituição exige.

### 3 - Restrições

- NÃO ampliar o acesso do Codex além da criação de commits.
- NÃO alterar registros históricos, código do kit, stage ou commits.
- Permissões: edição de governança e verificação focada. Stage, commit e verificação completa excluídos.

### 4 - Critérios de Aceitação

- AC-01: exceção escrita na POL-11 | método: inspeção da constituição contra o pedido literal | esperado: gatilho (pedido explícito do usuário), alcance (todos os diretórios, `tools/auditor` e não versionados), finalidade única e término definidos; nenhuma outra exceção criada.
- AC-02: autoridades vigentes alinhadas | método: inspeção de AGENTS, workflow, project, spec, ADRs do SDD e README do kit | esperado: nenhuma contradiz a POL-11 nem afirma vedação sem a exceção, exceto texto histórico com aviso.
- AC-03: estrutura da governança preservada | método: `python3 -B -m unittest tools/governance/tests/test_instruction_routes.py` e comparação de `check-ox.py` antes e depois | esperado: testes com exit 0 e nenhuma falha nova fora de hashes de tasks anteriores.

### 5 - Entrega

- Arquivos/saídas: constituição, workflow, AGENTS, project, spec, ADR novo, aviso no ADR de coesão, guia de replicação e README do kit.
- Regra de conclusão: a task está concluída quando AC-01 a AC-03 estiverem APPROVED
  ou NOT APPLICABLE e a seção 9 estiver preenchida.

## 2. Esclarecimentos

| Q | Pergunta | Resposta do usuário | AC/etapa afetados |
|---|---|---|---|

Suposições:

- SUPOSIÇÃO: o texto colado é uma versão anterior da POL-11; a exceção entra na redação vigente, sem restaurar a anterior.
- SUPOSIÇÃO: "arquivos não versionados" são os untracked; os de `tools/auditor` ignorados pelo Git (credencial `.env`, pareceres, caches) continuam vedados. Aguarda confirmação do mantenedor.
- SUPOSIÇÃO: pedido de commit sem task nem área delimitada cobre todo o repositório. Aguarda confirmação do mantenedor.
- SUPOSIÇÃO: push de commits com o kit fica fora da exceção, vedado até decisão do mantenedor.

## 3. Especificação

Motivação: as fontes do kit são versionadas pelo Git do Ox e o Codex não podia incluí-las nos commits pedidos.

- REQ-01: a POL-11 contém uma exceção única, restrita à criação de commits pedidos pelo usuário.
- REQ-02: as demais autoridades concordam com a POL-11 e a estrutura da governança se mantém.
- AC-01 → REQ-01
- AC-02 → REQ-02
- AC-03 → REQ-02

Cenários rejeitados: acesso sem pedido de commits; edição ou execução do kit; uso do conteúdo em outra atividade; `git add -f` de ignorados.

## 4. Plano

| Decisão | REQ | Escolha | Alternativa descartada e motivo |
|---|---|---|---|
| D-01 | REQ-01, REQ-02 | Exceção no texto da POL-11, ADR próprio e apontadores nas demais autoridades | Exceção só no workflow: a constituição prevalece e a anularia |

Skills lidas:

| SKILL.md | Motivo | Contribuição |
|---|---|---|
| `.codex/skills/prompt/SKILL.md` | etapas 1–2 | restrições e AC com método e esperado |
| `.codex/skills/technical-documentation/SKILL.md` | etapa 7 | fonte canônica única e aviso no texto substituído |
| `.codex/skills/commit-governance/SKILL.md` | consumidora da política | método já delega as exclusões de acesso à política; sem mudança |

ADR: `sdd/decisions/excecao-commits-auditor.md`

## 5. Itens de trabalho

| Item | D | Arquivos (dono) | Depende de | Teste | Pronto quando | Skill |
|---|---|---|---|---|---|---|
| T-01 | D-01 | autoridades, ADR, spec, guia de replicação e README do kit (raiz) | — | inspeção AC-01, AC-02; testes AC-03 | exceção única e autoridades sem contradição | `technical-documentation` |

## 6. Coerência

Matriz (`validate.py --matrix`): exit 0

Conflitos com POL/GOV/RQ: a POL-11 vedava qualquer exceção, inclusive por autorização. O mantenedor, que a instituiu, pediu a alteração do próprio texto; registrado no ADR.

## 7. Execução

| Item | Arquivos alterados | Teste executado | Exit | Observação |
|---|---|---|---|---|
| T-01 | `AGENTS.md`, `sdd/constitution.md`, `sdd/workflow.md`, `sdd/project.md`, `sdd/specs/auditoria-independente.md`, `sdd/decisions/excecao-commits-auditor.md`, `sdd/decisions/coesao-governanca-separacao-instrucoes.md`, `docs/development/replicar-governanca.md`, `tools/auditor/README.md` | `python3 -B -m unittest tools/governance/tests/test_instruction_routes.py` | 0 | 16 testes; execução direta pela raiz, porque os perfis `ec_*` do Codex não existem nesta sessão do Claude |

Falhas e tentativas abandonadas: o verificador rejeitou o AC-02 duas vezes. Na primeira, a spec e o guia de replicação não ressalvavam a exceção. Na segunda, a spec excluía todos os ignorados e o ADR sugeria push autorizável. As redações foram corrigidas.

## 8. Validação

| Input | Caminho ou saída | Papel | SHA-256 |
|---|---|---|---|
| I-01 | `sdd/constitution.md` | material | `b9ee05a441365324f7c6b6f4182a1c9ac2df4c55ec6a146e41ef4482bdf889ee` |
| I-02 | `sdd/workflow.md` | material | `8a794edb28738bb928b1173b8d0ad6e4164b7f9bc8dda897db9dcfcb2652d837` |
| I-03 | `AGENTS.md` | material | `246c0f4a76e742d19eb49efaa75add4264edff3b94eec12d6cdafd450851ba98` |
| I-04 | `sdd/project.md` | material | `699742642732ec13754f3b7914dd96086955070a2486a9b54826f32f1cd86825` |
| I-05 | `sdd/specs/auditoria-independente.md` | material | `e99bcd3b4532d94dedc49cfa14dfa13322fd909ffdfe549cd488486544849b8d` |
| I-06 | `sdd/decisions/excecao-commits-auditor.md` | material | `6ab4849a3bc67bbf161ecd8ebbfcb187823e92a7a47d0b244acec3a070320779` |
| I-07 | `sdd/decisions/coesao-governanca-separacao-instrucoes.md` | material | `ca6bc1f36e28538c173bedb328fafa62ec6314818ce1e1862d2bbcbfcbb58905` |
| I-08 | `tools/auditor/README.md` | material | `1383a31f2d54af631e84755b67523191bf72a79197b779b37eeae8df092fb133` |
| I-09 | `docs/development/replicar-governanca.md` | material | `89943eb693001169db6eef0161692ceadea7d30f8dd047f84fede97a5b44b248` |
| I-10 | `tools/governance/tests/test_instruction_routes.py` | oráculo | `9e42a9c07cd69cdd2f40962c3ce65b8b39026b5f61e7999c79bdc3a2347ff24c` |
| I-11 | `tools/governance/scripts/check-ox.py` | oráculo | `4a3b3b7caef517c5e362d333c8893d911cd9e43d8cdd7e308f0e30f1ea0d7905` |
| I-12 | `sdd/tasks/COMMITS-AUDITOR-20261203/check-ox-diff.txt` | material | `2555e4c8b44b04895cc9023b896383b964111221b843971b9d3c97329db82cee` |

| AC | Critério (SHA-256) | Método executado | Inputs | Resultado observado | Estado |
|---|---|---|---|---|---|
| AC-01 | `7a73a54b01a38e77686b9829e3c2190ed50bf40923cc5d0d688dae5cec08a49d` | inspeção da POL-11 contra o pedido literal da seção 1 | I-01; sem oráculo separado: o pedido literal está na seção 1 deste registro | gatilho, alcance, finalidade e término definidos; nenhuma outra exceção | APPROVED |
| AC-02 | `958b58c956bf4d91e01716ab051178bf9d9ec0c750a5bf49d818773290562399` | inspeção e grep das autoridades contra a POL-11 | I-01, I-02, I-03, I-04, I-05, I-06, I-07, I-08, I-09; sem oráculo separado: a POL-11 (I-01) é a referência | nenhuma contradição na terceira observação; as duas primeiras rejeitaram | APPROVED |
| AC-03 | `d8b948a407a2d91c9b68a43bb33923b9d91351facf86e27a7114f4593c06d0ea` | testes de rotas e `check-ox.py` antes e depois | I-10, I-11, I-12 | 16 testes com exit 0; `check-ox.py` exit 1 antes e depois, com 7 falhas novas, todas de hash em FECHAMENTO-F0-20261201 e FLUXO-SDD-20261130 | APPROVED |

Contexto do validador: independente — subagente do Claude, somente leitura. Limites: as aprovações dependem das suposições da seção 2; a raiz gravou a saída do diff em I-12 e rodou a matriz.

## 9. Fechamento

- Documentação: arquivos da seção 7
- `sdd/project.md`: atualizado (apontador da regra)
- Inputs da seção 8 alterados no fechamento: só a linha AC-06 de `sdd/specs/auditoria-independente.md`, de UNVERIFIED para APPROVED, conforme o verificador; hash calculado depois
- Checks de governança: matriz exit 0; `test_instruction_routes.py` exit 0; `check-ox.py` exit 1; `run-tests.py` exit 1 (280 testes, 4 falhas, em links e tasks que já falhavam na linha de base), executado antes das duas últimas correções de redação
- Pendências: confirmação do mantenedor sobre ignorados, pedido genérico de commit e push → seção 2 → nova revisão se mudar; `.claude/skills/codex-task-audit/SKILL.md` resume a vedação sem a exceção → arquivo com alterações alheias não commitadas → ajustar quando liberado; hashes de FECHAMENTO-F0-20261201 e FLUXO-SDD-20261130 → retomada própria; auditoria independente → parecer do mantenedor
- Estado final: concluída
