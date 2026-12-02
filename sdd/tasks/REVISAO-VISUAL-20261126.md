# REVISAO-VISUAL-20261126 — Revisão visual independente de alterações de layout

- Data de abertura: 2026-11-26
- Rota: Completa — muda o gate de aceite visual e a fronteira de acesso de um papel
- Revisão atual: r1
- Spec(s): NOT APPLICABLE — governança de processo, sem mudança de capacidade do produto. GOV-02 centraliza o contrato no workflow, conforme ADR sdd-model e índice de specs.
- Estado: concluída

## 1. Prompt

Pedido original (literal): “Quando houve uma task visual (que cria ou altera algo do layout), há necessidade de um subagente, que não tem acesso ao código, que somente analisa a parte visual. E usando critérios do projeto (skills, sdd, etc) dar o seu verido. Se encontrar algum erro médio ou crítico, ou não conformidade com as regras, ele deve mandar o agente resposnsavel pela implementação, refatorar”

### 1 - Objetivos

Estabelecer no SDD a revisão visual independente antes do aceite de toda task que cria ou
altera layout. Público: raiz, orquestrador, implementador e revisor visual do Ox. Insumos:
workflow, RQ-01, referências visuais, critérios da task e skill `design-review`.

### 2 - Requisitos

- Acionar o papel dedicado em qualquer rota que crie ou altere layout. O revisor recebe o
  resultado renderizado e os critérios aplicáveis, em contexto novo com isolamento efetivo
  de acesso ao código.
- Produzir parecer visual baseado em evidência, com critério, achado, impacto, severidade
  e veredito. Vincular o aceite à evidência atual e prever a retomada por falta de isolamento
  ou evidência suficiente.
- Encaminhar ao implementador responsável toda falha de severidade média ou superior
  e toda não conformidade obrigatória, independentemente da severidade. Refatorar e
  repetir a revisão visual sobre o resultado corrigido antes do aceite.

### 3 - Restrições

- NÃO tratar instrução textual, contexto novo ou acesso somente leitura ao checkout como
  isolamento de código (POL-10).
- NÃO permitir ao revisor visual inspecionar código, diff ou decisões de implementação,
  editar o produto ou proferir veredito técnico.
- NÃO substituir a verificação técnica nem a auditoria independente posterior.
- Permissões: editar a governança local e seu registro com checks focados. Sem commit,
  publicação, downloads, verificação completa ou alteração da interface do produto.

### 4 - Critérios de Aceitação

- AC-01: toda criação ou alteração de layout exige revisão visual dedicada | método: inspeção da triagem e das etapas 8–9 em cenário Local, `Completa` e mudança sem efeito visual | esperado: Local e `Completa` com layout exigem o papel antes do aceite, mudança sem efeito visual segue a rota usual
- AC-02: o acesso do revisor se restringe à evidência renderizada e critérios autorizados | método: inspeção da delegação sob sessão com checkout legível e sob ambiente com insumos isolados | esperado: a sessão com checkout legível é inelegível, a revisão exige isolamento efetivo, referências do Ox e evidência visual atual
- AC-03: o veredito visual controla a refatoração e a reavaliação | método: inspeção da etapa de aceite para falha média, crítica, não conformidade de baixa severidade, ausência de evidência e correção renderizada | esperado: os três achados voltam ao implementador como bloqueios, lacuna impede aceite, resultado corrigido exige nova revisão e veredito registrado

### 5 - Entrega

- Arquivos/saídas: workflow e referências SDD afetadas, ADR e este registro.
- Regra de conclusão: a task está concluída quando AC-01…AC-03 estiverem APPROVED,
  a matriz e os checks de governança e evidência passarem e a seção 9 estiver preenchida.

## 2. Esclarecimentos

| Q | Pergunta | Resposta do usuário | AC/etapa afetados |
|---|---|---|---|

Suposições: `SUPOSIÇÃO: o pedido estabelece uma regra permanente para tasks futuras; nesta
task o objeto de verificação é o contrato do processo, sem mudança visual do produto.`
`SUPOSIÇÃO: “médio ou crítico” define o limiar médio inclusive, quando houver grau alto
entre médio e crítico.`

## 3. Especificação

Motivação: estabelecer a revisão visual pedida pelo mantenedor antes do aceite de layout.
Atores são raiz, orquestrador, implementador e revisor visual. O contrato canônico permanece
no workflow (GOV-02). As specs vivas descrevem capacidades do produto, conforme
[índice](../specs/README.md) e [ADR do SDD](../../docs/decisions/sdd-model.md).

- REQ-01: toda task que cria ou altera layout exige parecer visual independente antes do aceite, inclusive na rota Local.
- REQ-02: contexto, ambiente, ferramentas e canais restringem efetivamente o revisor à evidência renderizada e aos critérios autorizados, com fontes e histórico de implementação inacessíveis.
- REQ-03: parecer registra cobertura, critério, evidência, achado, impacto, severidade e estado. Falha média ou superior e qualquer não conformidade obrigatória voltam ao implementador para refatoração e nova revisão renderizada.
- AC-01 → REQ-01
- AC-02 → REQ-02
- AC-03 → REQ-03

Cenários rejeitados incluem aceite Local sem revisor, contexto novo com checkout legível,
UI cujo terminal alcança fontes, não conformidade obrigatória de baixa severidade ignorada,
e declaração de correção sem nova evidência renderizada.

## 4. Plano

| Decisão | REQ | Escolha | Alternativa descartada e motivo |
|---|---|---|---|
| D-01 | REQ-01 | Papel e acionamento canônicos no workflow, referências em triagem e aceite | Revisão opcional por rota permite aceite Local sem parecer |
| D-02 | REQ-02 | Contexto novo e ambiente com ferramentas/canais restritos, com evidência da restrição | Instrução textual e checkout somente leitura permitem acesso às fontes |
| D-03 | REQ-03 | Parecer vinculado a inputs atuais e retorno ao implementador pelo coordenador, seguido de nova revisão | Declaração de correção conserva veredito do resultado anterior |

Skills lidas:

| SKILL.md | Motivo | Contribuição |
|---|---|---|
| `.codex/skills/prompt/SKILL.md` | raiz, etapas 1–2 | pedido, critérios e conclusão |
| `.codex/skills/design-review/SKILL.md` | raiz, critérios do papel visual | revisão baseada em superfície e evidência |
| `.codex/skills/technical-documentation/SKILL.md` | orquestrador e planejador, documentação | fonte canônica e limites observados |
| `.codex/skills/autonomous-verification-engineering/SKILL.md` | planejador, orquestrador, implementador e verificador, gate de aceite | estados, isolamento e validade do parecer |
| `.codex/skills/software-testing/SKILL.md` | verificador, etapa 8 | cenários de inspeção independente e limites de evidência |

ADR: `docs/decisions/visual-review.md`.

## 5. Itens de trabalho

| Item | D | Arquivos (dono) | Depende de | Teste | Pronto quando | Skill |
|---|---|---|---|---|---|---|
| T-01 | D-01 | `sdd/workflow.md` (implementador) | — | inspeção dos cenários AC-01 | triagem e aceite exigem revisor para layout em toda rota | `technical-documentation` |
| T-02 | D-02 | `sdd/workflow.md` (mesmo implementador) | T-01 | inspeção dos cenários AC-02 | contexto/ambiente/canais e limites documentados | `autonomous-verification-engineering` |
| T-03 | D-03 | `sdd/workflow.md` (mesmo implementador) | T-02 | inspeção dos cenários AC-03 | rejeição, destinatário e nova revisão definidos | `autonomous-verification-engineering` |
| T-04 | D-01 | `docs/decisions/visual-review.md`, `sdd/project.md` (mesmo implementador) | T-03 | inspeção AC-01 e checks de governança da etapa 9 | decisão e referência remetem à fonte canônica | `technical-documentation` |

## 6. Coerência

Matriz (`python3 sdd/tools/validate.py --root . --task REVISAO-VISUAL-20261126 --matrix`) exit 0. A primeira execução saiu com 1 por tratar o nome da rota Completa como termo subjetivo no AC-01. A formatação do nome como código corrigiu o falso positivo, preservando seu sentido.

Conflitos com POL/GOV/RQ: nenhum. O ADR registra a nova regra pedida pelo mantenedor.

## 7. Execução

| Item | Arquivos alterados | Teste executado | Exit | Observação |
|---|---|---|---|---|
| T-01 | `sdd/workflow.md` | inspeção documental AC-01, `python3 tools/governance/scripts/check-ox.py`, `git diff --check` | 0 | acionamento Local e demais rotas, vínculo etapas 1, 8, 9 e papel visual |
| T-02 | `sdd/workflow.md` | inspeção documental AC-02 e mesmos checks | 0 | contexto novo, ambiente, ferramentas e canais restritos, configuração registrada e limites de capturas |
| T-03 | `sdd/workflow.md` | inspeção documental AC-03 e mesmos checks | 0 | parecer com destinatário, limiar médio inclusive, toda não conformidade obrigatória e reavaliação |
| T-04 | `docs/decisions/visual-review.md`, `sdd/project.md` | inspeção documental AC-01 e `python3 tools/governance/scripts/check-ox.py` | 0 | ADR e link para regra canônica |

Delegação pela raiz ao orquestrador `ec_orquestrador_alta`. Planejamento por `ec_planejador`,
implementação por `ec_implementador` e validação documental independente por `ec_verificador`.
O orquestrador é o único escritor deste registro desde o fim da etapa 2.

Falhas e tentativas abandonadas incluem o falso positivo da matriz registrado na etapa 6.
A revisão da raiz identificou a possibilidade de gate vazio sem AC visual explícito. O
implementador acrescentou sua exigência na etapa 1 e a atualização dos critérios antes da
etapa 8 quando o impacto visual for identificado depois. Também explicitou a configuração
de isolamento nos inputs e a regra existente de evidências acima de 1 MiB.
A primeira execução global de `run-tests.py` terminou com 2 falhas em 257 testes, com 1 pulado.
`test_no_rule_text_repeated_across_normative_files` identificou uma sequência de links repetida
entre AGENTS e workflow. `test_stage_8_writes_before_full_check_and_owns_the_sequence` detectou
repetição do comando de escrita de hashes fora da etapa 8. O implementador substituiu a
sequência pelo link à etapa 8 e descreveu o papel de cada referência visual entre os links.
Os 9 testes de `python3 -m unittest discover -s tools/governance/tests -p test_instruction_routes.py`
passaram após a correção, exit 0, assim como `git diff --check`.
Nenhum piloto de isolamento ou revisão visual do aplicativo foi executado nesta task documental.

## 8. Validação

| Input | Caminho ou saída | Papel | SHA-256 |
|---|---|---|---|
| I-01 | `sdd/workflow.md` | material | `decee225cd3747407c14600eb879a4a56fdbe044feb1ba29d1a00a6db4355364` |
| I-02 | `docs/decisions/visual-review.md` | material | `d3b10a63055916adc16cbe865defe42d1f8403861d9ed705b67ac90b4fdf7faa` |
| I-03 | `sdd/project.md` | material | `f53576c2d90bdc16c945dddabf67b2d21737ba958defa57e35bef56dec6cc730` |
| I-04 | `sdd/constitution.md` | oráculo | `ac86e4dc1f9af10da34c5bca1c53dce8a4d7f7a952b432f7f16bfe0bd64947d6` |
| I-05 | `.codex/skills/design-review/SKILL.md` | oráculo | `048fe288565eb434f3f8f866c08c11ceed6aacc4a908a2661bfa205b0fcd37e4` |

### Observações anteriores (obsoletas)

Substituídas após o ajuste de centralização do workflow. A suíte global encontrou dois
problemas de repetição normativa, corrigidos pelo implementador com link à etapa 8 e
descrições intercaladas nas referências visuais. Os inputs I-02 a I-05 mantêm os bytes.
O input I-01 documenta a versão anterior e fica sem uso no parecer vigente.

| AC | Critério (SHA-256) | Método executado | Inputs | Resultado observado | Estado |
|---|---|---|---|---|---|
| AC-01 | `81841b369800458b7456dd5cfb8e34a6b0597d634f4ca68b086fc31e237ef3b0` | inspeção das etapas 1, 8, 9, triagem, delegação e papel visual nos cenários Local com espaçamento alterado, rota Completa com composição alterada e documento sem efeito visual | I-01, I-02, I-03, I-04 | Layout exige AC visual obrigatório e parecer de subagente em ambas as rotas. Impacto visual descoberto depois exige atualizar critérios antes da etapa 8. Etapa 9 confere parecer. Documento sem efeito visual segue rota usual. ADR e project remetem ao contrato canônico | APPROVED |
| AC-02 | `41df2e335ad2babff1c461ab229a2160e234a1019b534a98777930180ea84c45` | inspeção de contexto novo com checkout legível, checkout somente leitura, UI com terminal/editor/ponte alcançando fontes e capturas atuais com critérios em ambiente restrito | I-01, I-02, I-04, I-05 | Os três primeiros contextos são inelegíveis. Exige mecanismo e evidência de restrição por ferramentas, arquivos, rede e canais como input de configuração. Contexto sem histórico herdado. Insumos incluem SDD, DESIGN, surfaces, skill e referências com origem/versão. Capturas identificam estado/tamanho/escala/tema. Navegação exige fixtures e restrição às fontes | APPROVED |
| AC-03 | `55bb061fb50d8917cf9ce1fc365707747f1f7a022b8f69fd9f329eaa0d710a64` | inspeção de falha média, crítica, não conformidade obrigatória de baixa severidade, evidência ausente/insuficiente, declaração de correção sem render novo e resultado corrigido | I-01, I-04, I-05 | Média ou superior e toda não conformidade obrigatória produzem REJECTED e pedido de refatoração ao destinatário opaco. Coordenação encaminha e conserva bloqueio. Ausência produz UNVERIFIED, insuficiência/conflito INCONCLUSIVE. Correção exige nova evidência renderizada e observação dos ACs afetados, preservando a anterior. Inputs alterados invalidam parecer dependente | APPROVED |

Contexto do validador: independente — subagente `ec_verificador` examinou o contrato e os
cenários após o implementador liberar a escrita. Executou `check-ox.py`, `validate.py --task
REVISAO-VISUAL-20261126 --matrix` e `git diff --check`, todos exit 0, sobre o estado final.
Os resultados aprovam a adequação documental. A execução de isolamento e um piloto visual
real permanecem sem observação nesta task. Nenhum input de configuração altera esta inspeção.

### Reobservação após correção

| Input | Caminho ou saída | Papel | SHA-256 |
|---|---|---|---|
| I-06 | `sdd/workflow.md` | material | `22c642d1c562a2c482b114b98a511b5d86cb93fa2975b61700859622f025547f` |

| AC | Critério (SHA-256) | Método executado | Inputs | Resultado observado | Estado |
|---|---|---|---|---|---|
| AC-01 | `81841b369800458b7456dd5cfb8e34a6b0597d634f4ca68b086fc31e237ef3b0` | reinspeção das etapas 1, 8–9, triagem e papel visual nos cenários Local, Completa e documento sem efeito visual | I-06, I-02, I-03, I-04 | Layout continua exigindo AC visual obrigatório e revisão dedicada nas duas rotas, com conferência antes do fechamento. Mudança documental sem efeito visual segue rota usual | APPROVED |
| AC-02 | `41df2e335ad2babff1c461ab229a2160e234a1019b534a98777930180ea84c45` | reinspeção de isolamento, insumos e canais nos cenários com checkout legível, UI com acesso às fontes e ambiente restrito | I-06, I-02, I-04, I-05 | Restrição efetiva e input de configuração continuam exigidos. Descrições nos links preservam SDD, DESIGN, surfaces, skill, origem e versão como critérios autorizados | APPROVED |
| AC-03 | `55bb061fb50d8917cf9ce1fc365707747f1f7a022b8f69fd9f329eaa0d710a64` | reinspeção de severidades, estados e retorno nos cenários de falhas médias/críticas, não conformidade obrigatória baixa, ausência/insuficiência e correção | I-06, I-04, I-05 | Média ou superior e toda não conformidade obrigatória produzem REJECTED, encaminhamento ao implementador e nova revisão renderizada. Estados para lacunas permanecem. Link final aponta à sequência canônica da etapa 8 | APPROVED |

Contexto do validador: independente — mesmo `ec_verificador` reobservou todos os ACs depois
da correção documental. `git diff --check` exit 0. O check-ox executado durante a transição
saiu com 1 porque a observação anterior ainda citava I-01 desatualizado. A integração do
parecer vigente e nova conferência de evidência resolvem essa condição. Os limites de
observação documental, sem isolamento executado nem piloto visual, permanecem.

## 9. Fechamento

- Documentação: `sdd/workflow.md` e `docs/decisions/visual-review.md` atualizados.
- `sdd/project.md`: atualizado com referência ao papel canônico.
- Inputs da seção 8 alterados no fechamento: nenhum.
- Checks de governança: `python3 sdd/tools/validate.py --root .` exit 0, `python3 tools/governance/scripts/run-tests.py` exit 0 (257 testes, 1 pulado), `python3 tools/governance/scripts/check-ox.py` exit 0, `git diff --check` exit 0 e `python3 sdd/tools/sddtask.py evidence --task REVISAO-VISUAL-20261126 --check --require-all` exit 0 (9 verificações).
- Pendências: auditoria independente posterior aguarda parecer pelo mantenedor. A execução do mecanismo isolado e do piloto visual requer task visual futura com ambiente restrito disponível.
- Estado final: concluída
