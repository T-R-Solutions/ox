# SDD-PROPORCIONAL-20261210 — Parecer externo

Cópia publicada pelo mantenedor a partir das rodadas congeladas da auditoria independente. A fonte é o diretório congelado e o SHA-256 de cada rodada; este arquivo é regenerado a cada publicação e não deve ser editado.

## Revisão r1 — 2026-12-16

Parecer congelado: `pareceres/SDD-PROPORCIONAL-20261210/r1/parecer.md` · SHA-256 `c4aa3963c7f74a7a08ff7c1bdee38dd8ae51fd2289d1b265e68aeec09da5b72c`

### Parecer de auditoria — SDD-PROPORCIONAL-20261210

#### 1. Veredito: INCONCLUSIVA

Não consegui delimitar o escopo da task nem confirmar a conformidade. Há três motivos:

- O registro da task, as `preimages` da GOV-11 e a baseline estão em `sdd/tasks/**`. Esse caminho foi excluído do pacote.
- O pacote mistura mudanças de várias outras tasks (C1).
- O único teste do passo 4 que falhou falhou por causa dos caminhos excluídos.

Nenhum defeito crítico ou alto foi confirmado com evidência reproduzível. O que se vê no material é coerente com a decisão `sdd/decisions/sdd-proporcional.md`.

#### 2. Rastreabilidade

O pedido (`pedido.md`) não traz requisitos funcionais numerados. Não há proposta aceita ("não se aplica") nem esclarecimentos ("nenhum"). A rastreabilidade ao pedido original da task SDD-PROPORCIONAL é, portanto, limitada. O registro dela está excluído, e o pedido original não foi visto.

| Rn | Requisito (palavras do mantenedor) | Estado | Evidência | Limites |
|---|---|---|---|---|
| R1 | Verificar "conformidade, correção, segurança, integridade e proporcionalidade das alterações de governança" | INCONCLUSIVE | Ver R3 a R6 | Parte da evidência está excluída. |
| R2 | Escopo: "exclusivamente as alterações atribuíveis a esta task"; "delimite os arquivos pertinentes" | REJECTED (entrega) / INCONCLUSIVE (delimitação) | C1 | Sem o registro da task, não dá para atribuir cada arquivo. |
| R3 | Cumprimento do pedido original e das políticas vigentes | UNVERIFIED | Pedido original ausente. `constitution.md` GOV-03/04/05/09/10 foram ajustadas e GOV-11 foi acrescentada. POL-01–11 e RQ-01–03 estão fora dos hunks do diff da constituição. | Preimages e registro excluídos. |
| R4 | Contratos e mecanismos de validação | APPROVED parcial | `sdd/tools/tests`: exit 0. `cargo test` de `agent-telemetry` (26+27 testes) e `verifier-package` (41+41+17+3): todos passaram. | `scripts/` não foi executado (proibido). `scripts/tests/test_profiles.py`, `test_snapshots.py` e o runner de perfis estão como **não verificado**. |
| R5 | Não implementar correções nem fazer commits | APPROVED | Não há sinal contrário no material. Não há `.git` com histórico. | Não verificável por commits. |
| R6 | Parecer com severidade e condições de aceite | APPROVED | Este documento. | — |

#### 3. Correções

##### C1 — média, `✔ lido`
**Escopo contaminado.** A entrega mistura mudanças de outras tasks com as da SDD-PROPORCIONAL.

- **Onde:** `manifesto.json`, seção `mudancas`.
- **Observado:**
  - O código da aplicação mudou: `application/crates/ox-ui/src/desktop/*`, `design.rs`, `tokens.rs` e `docs/design/*`.
  - Há vendor novo ou alterado: `usvg-0.45.1`, `tiny-skia`, `iced_tiny_skia`.
  - Há ferramentas novas: `tools/agent-telemetry` e `tools/verifier-package`.
  - O `.ignore` na raiz e `Ox_SDD_Proposta_Final.md` também são novos.
  - O `project.md` registra REDESIGN-CANVAS, REDESIGN-DESKTOP, ANIMACAO-LATERAL, VALIDACAO-CODEX e VARREDURA. As lacunas citam TELEMETRIA-AGENTES, VALIDADOR-PACOTE, RUIDO-BUSCA e outras.
  - O escopo declarado da task em `project.md` é "AGENTS.md, `sdd/` e `scripts/`".
- **Esperado:** apenas alterações atribuíveis à task, ou uma lista de pertinência.
- **Como conferir:** `diff -ru /material/base /material/entrega`, cruzado com o escopo declarado em `project.md`.
- **Correção mínima:** o mantenedor deve informar a lista de arquivos da task, ou separar os pacotes.

##### C2 — média, `✔ lido`
**Moratória e proporcionalidade.** O ADR (item 7) suspende, desde o aceite, as mudanças em runner e infraestrutura de governança.

- **Onde:** `tools/agent-telemetry/**`, `tools/verifier-package/**`, `tools/governance/config/*` e `scripts/lib/profiles.sh`.
- **Observado:**
  - Existem novas ferramentas de governança datadas de 12-14.
  - Não consegui afirmar se foram aceitas como exceção ou se são de outra task. O registro está excluído.
  - O `workflow.md` passou de 485 para 544 linhas, enquanto o ADR justifica a mudança pelo tamanho do fluxo. O ADR cita 569 linhas, mas a base tem 485. O número do ADR não é reproduzível.
- **Correção mínima:** o executor deve justificar a exceção e corrigir ou explicar o número do ADR.

##### C3 — baixa, `✔ lido`
**Regime de vigência ambíguo.** `AGENTS.md` e `workflow.md` já estão na redação nova. A GOV-11 diz que só valem após a ativação e que, até lá, vale o contrato anterior, referenciado em `tasks/.../preimages/`.

- Esse caminho está excluído do pacote, então não pude conferir que as cópias existem.
- O `AGENTS.md` da entrega remete à transição da GOV-11.

##### C4 — baixa, `✔ run`
`test_check_ox.RealRepositoryTests.test_real_repository_passes` falha. A falha vem de links e arquivos selados em `sdd/tasks/**`, excluídos do pacote. Exemplos:
- `sdd/specs/verificacao-repositorio.md` aponta para `../tasks/VARREDURA-20261204.md`.
- `tools/*/README.md` apontam para tasks excluídas.
- Falta o arquivo selado `sdd/tasks/VARREDURA-20261204/r17/...tar.gz`.

Pela regra do auditor, isso não é defeito da entrega. Registrei como Cobertura. O teste só deve ser considerado verde no repositório completo.

#### 4. Suspeitas

- A `f0-gate` foi revertida para UNVERIFIED nos 22 critérios (`project.md`). Não confirmei se isso decorre da task ou da correção das verificações em outra task.
- `project.md` declara AC-17–21 como APPROVED para a task REDESIGN-DESKTOP. Esse estado é declarado pelo executor e não é evidência.
- O `.ignore` na raiz muda a busca de agentes. O próprio texto diz que não é mecanismo de segurança. Não avaliei se oculta conteúdo relevante para auditores.

#### 5. Cobertura

**Executado na sala de testes:**
- `python3 -m unittest discover -s sdd/tools/tests -t sdd/tools/tests`: exit 0 (a saída mostra os cenários de hash fresh/stale).
- `python3 -m unittest discover -s tools/governance/tests -p test_check_ox.py`: exit 1. Foram 66 testes e 1 falha, causada só por caminhos excluídos (C4).
- `cargo test --locked --offline` em `tools/agent-telemetry` e em `tools/verifier-package`: todos passaram, exit 0.
- `diff` de `constitution.md`, `AGENTS.md` e `project.md`.
- Em `/saida/verificacoes/comandos.sh` está o script com os comandos.

**Não verificado:**
- `cargo test --workspace` de `application/` (UI, vendor). Está fora do escopo declarado e não foi executado.
- Tudo de `scripts/`, incluindo `scripts/tests` e os perfis Rápido, Padrão e Completo: proibido executar. Li apenas o diff da lista de mudanças.
- `tools/governance/tests/test_instruction_routes.py`: proibido. Foi alterado pela entrega e, portanto, não está verificado.
- Poder de detecção dos testes entregues (mutação): não feito, por falta de tempo e do registro.
- `sdd/validate.py`, `sddtask.py` e `test_format2.py`: só passaram na suíte, sem revisão linha a linha.

**Lacunas:**
- Os arquivos `sdd/tasks/**` e `tools/auditor/**` foram excluídos (10 908 arquivos).
- `ignorados` está vazio.

**Limites do manifesto:** `sdd/project.md`, `sdd/specs/*` e outros arquivos declarados são material do executor, não evidência.

#### Condições de aceite

1. O mantenedor fornece a lista de arquivos da task ou separa os pacotes (C1).
2. Disponibilizar o registro, as preimages e a baseline para reauditoria.
3. Justificar a exceção da moratória e o número de 569 linhas (C2).
4. Rodar a suíte completa de `scripts/` e `test_check_ox` no repositório integral, o que só o mantenedor autoriza.

## Revisão r2 — 2026-12-16

Parecer congelado: `pareceres/SDD-PROPORCIONAL-20261210/r2/parecer.md` · SHA-256 `91e5106d7f906c9874cb206218d27f2c75b7a5633eb707789a8f505913b04024`

### Parecer de reauditoria (r2) — SDD-PROPORCIONAL-20261210

#### 1. Veredito: APROVADA COM RESSALVAS

Não confirmei defeito crítico ou alto. Nenhum requisito ficou REJECTED.

A entrega não mudou desde a r1. O `diff -rq entrega-anterior entrega` só mostra dois `Cargo.toml.orig` em `application/vendor`, que não são desta task. Os achados da r1 mudam de estado por causa dos esclarecimentos aprovados e de uma conferência que a r1 não tinha feito (o número do ADR), não por correção de código.

Limite declarado (esclarecimento 6): há independência de sessão e de execução entre auditor e executor, mas não de modelo nem de fornecedor.

#### 2. Rastreabilidade

Fontes: pedido, esclarecimentos 1–6 e proposta aceita (`Ox_SDD_Proposta_Final.md`, ver nota abaixo). O pedido não numera requisitos. Os R abaixo são os que o mantenedor escreveu.

| Rn | Requisito | Estado | Evidência | Limites |
|---|---|---|---|---|
| R1 | "Refatore o AGENTS.md, o sdd/ e scripts/ com base em Ox_SDD_Proposta_Final.md" | APPROVED parcial | Os arquivos criados e alterados estão no manifesto, em `AGENTS.md`, `sdd/`, `scripts/` e `tools/governance`. Foram criados `sdd/decisions/sdd-proporcional.md`, `sdd/templates/task-local.md` e `scripts/lib/profiles.sh`. Ver R5 para as suites rodadas. | Não fiz leitura linha a linha de `validate.py`, `sddtask.py` nem do runner. Não conferi cada AC-01…12 da proposta. |
| R2 | Reauditar e classificar cada achado da r1 | APPROVED | Seção 6. | — |
| R3 | "Não implementar correções" | APPROVED | `entrega` é idêntica a `entrega-anterior`. | Só vale para o que está no pacote. |
| R4 | "Não flexibilizar requisitos" | APPROVED parcial | POL e RQ não aparecem nos hunks da `constitution.md` (r1). | Sem conferência completa contra a proposta. |
| R5 | "Não realizar commits" | APPROVED | O repositório da sala de testes é novo e não tem histórico. | Não dá para provar por commits. |

**Nota sobre a proposta aceita.** A proposta aceita é o texto de `Ox_SDD_Proposta_Final.md`. A rastreabilidade aos ACs da proposta é parcial, porque a maior parte de `scripts/` não pôde ser executada.

#### 3. Correções

Nenhuma nova. O estado dos achados da r1 está na seção 6.

Ressalvas, todas baixas e `✔ lido`:

- **Meta de tamanho.** `workflow.md` foi de 569 linhas (base) para 544. A proposta indica um núcleo diário de ~150–200 linhas, mas diz que não é gate. Não é defeito.
- **Estado do ADR.** O ADR diz "implementada na task; ativação condicionada ao aceite e à auditoria externa". Isso é coerente com o esclarecimento 2, que fala em ativação pendente.

#### 4. Suspeitas

Todas herdadas da r1 e não resolvidas, por falta de acesso ao registro da task:

- Os 22 critérios da `f0-gate` voltaram a UNVERIFIED em `project.md`. Não sei se isso vem desta task.
- `project.md` declara AC-17–21 da REDESIGN-DESKTOP como APPROVED. É declaração do executor, não evidência.
- O `.ignore` na raiz não consta mais das mudanças desta reauditoria. Não reavaliei esse ponto.
- A moratória começa no aceite, que ainda não ocorreu (esclarecimento 3). Por isso as ferramentas e os arquivos de `scripts/` alterados não violam a moratória agora. Isso vale só enquanto o aceite não ocorrer.

#### 5. Cobertura

**Executado na sala de testes**

| Pedido | Comando | Exit | Resultado |
|---|---|---|---|
| 000001 | `diff -rq` entre `entrega-anterior`, `entrega` e `base` | 0 | Diferença apenas em dois `Cargo.toml.orig` de vendor. |
| 000002 | `python3 -m unittest discover -s sdd/tools/tests -t sdd/tools/tests` | 0 | 0 problemas na verificação de hashes. |
| 000002 | `python3 -m unittest discover -s tools/governance/tests -p test_check_ox.py` | — | 66 testes, 1 falha (`test_real_repository_passes`). Ver abaixo. |
| 000002 | `wc -l` de `workflow.md` e `AGENTS.md` | — | `workflow.md`: base 569, entrega 544. `AGENTS.md`: base 27, entrega 38. |
| 000003 | Filtro das falhas de `test_check_ox` que não citam `sdd/tasks/` | 0 | Os links quebrados de `sdd/specs/verificacao-repositorio.md` e `sdd/workflow.md` apontam para `tasks/…`, caminho excluído. |
| 000003 | `cargo test --workspace --locked --offline` em `application/` | 0 | Todas as linhas `test result` que vi são `ok`. O filtro da saída era grosseiro e não mostra a lista completa de crates. |

Sobre a falha de `test_real_repository_passes`: o broker deu exit 0 ao pedido 000003, mas o exit do pedido 000002 não aparece no cabeçalho do bloco, só no fim. Eu li as falhas pela saída, que vem do código sob auditoria e é só observação. As falhas vêm de links e de arquivos selados em `sdd/tasks/**`, excluídos do pacote. Pelo esclarecimento 4, não são defeito da entrega. A única falha que não cita `sdd/tasks/` diretamente é a do próprio teste agregador, que consolida as demais.

**Não verificado**

- Tudo de `scripts/` (proibido executar): `scripts/tests`, `test_profiles.py`, `test_snapshots.py`, o runner, os perfis Rápido, Padrão e Completo. Li apenas o manifesto de mudanças.
- `tools/governance/tests/test_instruction_routes.py`, `test_task_closure.py` e `test_security_quality.py` (proibidos).
- Poder de detecção dos testes entregues (mutação): não feito.
- Os ACs da proposta (§13), um a um.
- Revisão linha a linha de `validate.py`, `sddtask.py` e do runner.
- `tools/agent-telemetry` e `tools/verifier-package`: esta reauditoria não os rodou. Pelo esclarecimento 1, o escopo é o diff entre `base` e `entrega`, e eles não aparecem mais nas mudanças.

**Lacunas e limites do manifesto**

- 10 960 arquivos excluídos (`sdd/tasks/**`, `tools/auditor/**` e outros). Há lacunas de `sdd/tasks/SDD-PROPORCIONAL-20261210/**` (registro, baseline, escopo autorizado, executor-ac09 etc.).
- `ignorados` está vazio.
- Limites declarados no manifesto, tratados como material do executor e não como evidência: `sdd/project.md` e `sdd/specs/*`.
- Não vi os arquivos `scripts/` com Read além do que o `diff` mostrou; também não rodei `diff -ru` completo de `scripts/`.

#### 6. Seguimento da r1

| Achado | Estado | Motivo |
|---|---|---|
| C1 — escopo contaminado | CORRIGIDO | O esclarecimento 1 define o escopo como "os arquivos que diferem entre base/ e entrega/". A lista de mudanças do manifesto agora tem 9 criados e 35 alterados, e não traz mais aplicação, vendor nem as ferramentas de telemetria e de pacote do verificador. A r1 viu essas mudanças porque a `entrega-anterior` foi montada do checkout misturado (esclarecimentos 1 e 5). Corrigido pela delimitação do escopo, não por mudança de arquivos. |
| C2 — moratória e proporcionalidade | CORRIGIDO | A moratória começa no aceite, que não ocorreu (esclarecimento 3). O número de 569 linhas agora é reproduzível: `wc -l /material/base/sdd/workflow.md` dá 569. A r1 comparou com uma base errada (485). |
| C3 — regime de vigência ambíguo | CORRIGIDO | O esclarecimento 2 fixa os arquivos de `base/` como contrato vigente e os de `entrega/` como proposta com ativação pendente. As preimages em `sdd/tasks/` continuam fora do pacote, o que não permite conferir as cópias. |
| C4 — `test_real_repository_passes` | PENDENTE (sem defeito) | Continua falhando, só por caminhos excluídos (esclarecimento 4). Fica registrado em Cobertura. O teste só pode ser dado como verde no repositório completo. |

Nenhum achado REGREDIU.

#### Condições para o aceite

1. Rodar, no repositório completo e com autorização do mantenedor, `scripts/tests`, o perfil Completo e `test_check_ox`.
2. Fazer a auditoria de `scripts/` que a proposta exige (§12, ordem 6), já que ela não pôde ser executada aqui.

## Revisão r3 — 2026-12-16

Parecer congelado: `pareceres/SDD-PROPORCIONAL-20261210/r3/parecer.md` · SHA-256 `e75e8eedeabe8d004a4ddaf705b99026fd935fbf2cc42d4089aa79af90b97659`

### Parecer — SDD-PROPORCIONAL-20261210 (reauditoria r3, última permitida)

#### 1. Veredito: **REPROVADA**

Motivo: há um defeito de severidade alta confirmado (C5). O baseline do Bandit passou de 187 para 680 entradas (+495). A própria entrega admite que 247 dessas ocorrências não são falsos positivos (CWE-377). Elas foram aceitas por autodeclaração, e a revisão foi feita pelo mesmo fornecedor de modelo do executor. Isso contraria a proposta aceita, §9 ("falso positivo presumido não é achado resolvido") e §11 ("não ocultar falhas preexistentes"). Os 45 arquivos foram lidos por inteiro (exceção do pedido: o baseline do Bandit, lido por amostra e comparação), portanto a reprovação não vem de lacuna de leitura.

Limite de independência (esclarecimento 6): há independência de sessão e de execução entre auditor e executor, mas **não de modelo nem de fornecedor**. Pontos cegos comuns são possíveis.

Esclarecimentos aplicados: escopo é o que difere entre base e entrega (1); `workflow.md`, `constitution.md`, `AGENTS.md` e `templates/task.md` da base são o contrato vigente, e os da entrega são proposta com ativação pendente (2); a moratória começa no aceite, ainda não ocorrido (3); falhas por `sdd/tasks/` excluído não são defeito (4); a entrega anterior é idêntica à atual (5).

#### 2. Rastreabilidade

Requisito único (`pedido.md`): R1 — "Refatore o AGENTS.md, o sdd/ e scripts/ com base em Ox_SDD_Proposta_Final.md". A proposta aceita fornece os critérios AC-01…AC-12 (§13). R2 = não implementar correções nem fazer commits (o pedido proíbe). R3 = ler os 45 arquivos.

| Rn | Estado | Evidência | Limites |
|---|---|---|---|
| R1 (geral) | REJECTED | C5 | Ver ACs abaixo |
| R2 (sem commits/flexibilização) | APPROVED | Entrega de arquivos; sem histórico Git no material | Não verificável além do manifesto |
| R3 (leitura dos 45) | APPROVED | `/saida/verificacoes/leitura.md` | Bandit: amostra (permitido) |
| AC-01 Local trivial sem registro/prompt/segundo agente | APPROVED | `sdd/workflow.md` (Rotas, Fases), `task-local.md`, `validate.py`, `test_format2.py`; `sdd/tools/tests` exit 0 | Estático; sem cenário real executado |
| AC-02 Reclassificação | APPROVED | `workflow.md` "Rotas" (reclassificar antes do trabalho dependente); contadores por registro em `validate.py` | `test_instruction_routes` não executável |
| AC-03 Completa mantém matriz, verificador e auditoria | APPROVED | `validate.py --matrix`, `conclusion_rule_errors`; `conclusion_rule.rs` lido | Rust avulso não executado |
| AC-04 Limites e retomada | APPROVED | `rounds_errors`, `budget_errors`; testes lidos e `sdd/tools` exit 0 | Só um contador é validado; "continuação autorizada" é autodeclarada |
| AC-05 Estados, POL/RQ, escopo | APPROVED | `diff` das 14 linhas POL/RQ idênticas (pedido 000011) | POL-11 preservada por leitura |
| AC-06 Identidade de inputs | UNVERIFIED | `profiles.sh:148-151`, `evidence` do `sddtask.py` (testado) | Parte do runner exige executar `scripts/` |
| AC-07 Retenção e migração | UNVERIFIED | `lifecycle.sh` `retain_evidence`, `.pin`, `test_local_lifecycle` (lido) | Não executável; nenhuma migração feita (coerente com a proposta) |
| AC-08 Perfis do runner | UNVERIFIED | `automate.sh`, `profiles.sh`, `automation.json`, `test_profiles.py` lidos | Depende de executar `scripts/` |
| AC-09 Testes e validação histórica | UNVERIFIED | `sdd/tools` exit 0; cargo 149/0; `test_check_ox` 65/66 | `scripts/tests` proibido; validação histórica depende de `sdd/tasks` excluído |
| AC-10 Uma autoridade por regra, referências válidas | APPROVED (ressalvas) | `check-ox.py`: 162 `FAIL`, nenhum fora de `sdd/tasks` | `test_instruction_routes` não executado; C10 |
| AC-11 Cenários de controles enterprise | UNVERIFIED | Tabela "Qualidade por impacto" no workflow | Sem cenário executável |
| AC-12 Moratória e medição | INCONCLUSIVE | ADR e `project.md`: "Moratória: não iniciada" | Medição mínima não localizada no material |

#### 3. Correções

##### C5 — alta — `✔ run` + `✔ lido`
- **Onde:** `scripts/config/native/bandit/bandit-baseline.json`; `scripts/config/automation.json` (`reviews.static`, `reason`); `scripts/README.md` (os 495 itens); `sdd/project.md` (VARREDURA).
- **Esperado:** a proposta (§9, §11, §12 ordem 1) pede revisar baselines depois da migração, sem tratar falso positivo presumido como resolvido, sem ocultar falhas preexistentes e com a VARREDURA interrompida como incompleta, preservando as pendências. O AC-03 da VARREDURA estava rejeitado pelas 445 ocorrências sem disposição.
- **Observado:** o baseline passou de 187 para 680. Foram acrescentadas B108 MEDIUM ×337, B603 LOW ×132, B404 ×17, B102 MEDIUM ×4, B607 ×2, B112 ×2 e B324 HIGH ×1. São 182 arquivos, todos em `sdd/tasks/**`. Foram retiradas 2 B404, legítimas (`support.run` em testes). O texto de `automation.json` diz que 247 "are NOT false positives" (nomes previsíveis em `/tmp`, CWE-377) e que foram "accepted only as inert residual risk". Diz também que a revisão foi do "executor's own model vendor, neither the contract verifier nor an independent audit". As "decisões S1, S2, S4 e S6 do mantenedor" não constam do pedido, dos esclarecimentos nem da proposta. O gate do Bandit passa a ficar verde por exceção. Esses scripts ainda foram fixados por hash em `reviews.static` (27 hashes conferidos, 0 divergentes, 190 ausentes por exclusão).
- **Como conferir:** `python3 -I /saida/verificacoes/bandit_comparacao.py /material/base /material/entrega` (pedido 000013: 187→680, +495/−2, B324 HIGH em `REDESIGN-CANVAS-20261212/verificacao/restricoes.py:117`, nenhuma entrada fora de `sdd/tasks`).
- **Atenuantes:** nenhum código ativo executa esses scripts (busca por referências sem execução); o B324 é `hashlib.sha1` com `noqa S324`, plausivelmente falso positivo.
- **Correção mínima:** manter as 495 entradas fora do baseline e dar a elas disposição individual com revisão independente, ou obter aprovação expressa do mantenedor registrada no pedido. Enquanto isso, o gate deve continuar reprovando.

##### C6 — média — `✔ lido`
`ruff.toml:28` isenta `REDESIGN-CANVAS-20261212/verificacao/restricoes.py` de I001, RUF100 e B023, material de outra task, sem rastreio por Rn. B023 é presumido falso positivo. Correção: remover a isenção ou justificá-la na task dona.

##### C7 — baixa — `✔ lido`
`workflow.md:265` diz que a identidade inclui "versões de ferramenta", mas `profiles.sh:148-151` só inclui `python3` e `cargo`. Corrigir o texto ou o código.

##### C8 — baixa — `✔ lido`
`scripts/README.md`: a linha `| complete |` ficou fora da tabela de perfis.

##### C9 — baixa — `✔ lido`
`test_gitleaks_manifest_exceptions.py` usa índices fixos (`allowlists[195:197]`) e não cobre as 8 allowlists novas de `gitleaks.toml:1778-1840`.

##### C10 — baixa — `✔ lido`
`docs/development/replicar-governanca.md:29,266` ainda fala em "10 etapas" e "etapa 9", que não existem mais. `:97` não copia `task-local.md` nem `test_format2.py`. Sem `task-local.md`, `sddtask.py:701` cai silenciosamente no template da Completa para tasks Local.

##### C11 — baixa — `✔ lido`
`sdd/project.md` descreve a VARREDURA como incompleta por "445 ocorrências Bandit sem disposição", enquanto o baseline entregue as dispõe. As causas detalhadas (run perdido, 53 raízes, 4 itens protegidos) foram retiradas, e o registro de origem está excluído e não pode ser conferido.

#### 4. Suspeitas
- Desempenho do perfil Rápido: `input_identity` faz hash da árvore inteira, incluindo `application/vendor`, em todo run. Não medido, porque exige executar `scripts/`.
- `project.md` e `sdd/specs` declaram estados (por exemplo AC-17–21 da REDESIGN-DESKTOP APPROVED) como material do executor, não como evidência.
- `link-origins.json`: 30 declarações `unavailable` aceitam links não resolvíveis; a justificativa é textual e não pode ser conferida contra os pareceres excluídos.
- A skill `.claude/.../SKILL.md` e `ox-governance.md` referenciam pré-imagens em `sdd/tasks/` (excluído): os links não são conferíveis aqui.
- O selo de fechamento (`evidence --close`) é procedimental; pode ser reproduzido por quem edita o registro.

#### 5. Cobertura

Tabela dos 45 arquivos (todos "lido por inteiro: sim", salvo indicação). Detalhes por arquivo em `/saida/verificacoes/leitura.md`.

| Arquivo | Inteiro |
|---|---|
| Ox_SDD_Proposta_Final.md, scripts/lib/profiles.sh, scripts/tests/test_profiles.py, sdd/decisions/sdd-proporcional.md, sdd/templates/task-local.md, sdd/tools/tests/fixtures/task-format1.md, sdd/tools/tests/test_format2.py, tools/governance/config/sealed-archives.json, tools/governance/tests/conclusion_rule.rs | sim (9 criados) |
| .claude/skills/codex-task-audit/SKILL.md, .../references/ox-governance.md, AGENTS.md, DESIGN.md, README.md, docs/README.md, docs/development/local-artifacts.md, docs/development/replicar-governanca.md, scripts/README.md, scripts/automate.sh, scripts/config/automation.json | sim |
| scripts/config/native/bandit/bandit-baseline.json | **não** (exceção do pedido: amostra + comparação completa por script) |
| scripts/config/native/gitleaks/gitleaks.toml, scripts/config/native/ruff/ruff.toml, scripts/lib/{lifecycle,logs,process,registry}.sh, scripts/local.sh | sim |
| scripts/tests/{test_gitleaks_manifest_exceptions,test_local_lifecycle,test_snapshots}.py | sim |
| sdd/{constitution,project,workflow}.md, sdd/specs/fluxo-sdd.md, sdd/templates/task.md, sdd/tools/{sddtask,validate}.py, sdd/tools/tests/{test_sddtask,test_validate}.py | sim |
| tools/governance/config/link-origins.json, scripts/{check-ox,run-tests}.py, tests/{test_check_ox,test_instruction_routes}.py | sim |

Itens não ligados a falha: a cópia `Ox_SDD_Proposta_Final.md` tem as mesmas 329 linhas e os mesmos trechos conferidos que `proposta-aceita.md`. A igualdade byte a byte não foi conferida.

**Comandos e exit codes (sala de testes):** `unittest sdd/tools/tests` → 0. `unittest test_check_ox.py` → 1 (66 testes, 1 falha: `test_real_repository_passes`, 162 `FAIL`, todos por `sdd/tasks/` excluído; não é defeito). `cargo test --workspace --locked --offline` → 0 (149 passed, 0 failed). `diff` das linhas POL/RQ → 0. Lista completa em `/saida/verificacoes/comandos.md`.

**Não verificado:** tudo que executa `scripts/` (`automate.sh`, perfis, `test_profiles.py`, `scripts/tests/*`, `run-tests.py`, `test_instruction_routes.py`, `test_task_closure.py`, `test_security_quality.py`); comportamento real do perfil Rápido/Padrão, reutilização e retenção; Bandit e Ruff nativos; `conclusion_rule.rs` (rustc avulso).

**Lacunas/ignorados/limites do manifesto:** `ignorados` vazio. `sdd/tasks/**` fora do pacote (links, pré-imagens, registros e archive selado). Limites: `sdd/project.md` e `sdd/specs/*` são declarações do executor, tratadas como material.

#### 6. Seguimento (r1, r2)
- C1 (escopo contaminado pela base com trabalho de outras tasks): **CORRIGIDO** (esclarecimento 1).
- C2 (moratória/workflow de 569 linhas): **CORRIGIDO** (a base tem 569 linhas; a moratória começa no aceite).
- C3 (vigência do contrato): **CORRIGIDO** (esclarecimento 2; pré-imagens excluídas, não conferíveis).
- C4 (`test_real_repository_passes` falha): **PENDENTE, sem defeito** (apenas caminhos de `sdd/tasks` excluídos).
- Suspeitas herdadas: f0-gate UNVERIFIED — mantida; `.ignore` na raiz — fora das mudanças desta rodada; moratória só após o aceite — confirmada (`project.md`: "não iniciada").
- Novo nesta rodada: C5 (alta), C6 (média), C7–C11 (baixas).
