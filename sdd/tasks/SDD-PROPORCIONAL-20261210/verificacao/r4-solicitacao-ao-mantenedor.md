# SDD-PROPORCIONAL-20261210 r4 — solicitação única ao mantenedor (2026-12-14)

Reúne só o que depende de decisão ou ação reservada ao mantenedor. Nada aqui foi aplicado.
As redações propostas são material da task, não regra vigente (GOV-11, ativação pendente).

## Decisões normativas

### D1 — AC-16 e a decisão M2

Fato técnico: o selo (`sddtask.evidence_seal`) deriva só do registro, e `validate.py`
tolera inputs alterados ou ausentes em task `concluída` com selo igual ao recomputado
(`drifted_after_close`). `--close` recusa o selo com evidência ausente, alterada, inválida ou
indisponível; as quatro condições agora têm teste
(`test_closure_requires_a_seal_written_only_with_complete_evidence`,
`test_missing_raw_before_closure_blocks_the_seal` e o novo
`test_absent_or_invalid_evidence_before_closure_blocks_the_seal`). Um selo escrito à mão,
sem `--close`, é indistinguível; nenhum validador local impede um escritor deliberado (POL-10).

Opções:

- (a) Esclarecimento, sem mudar o critério: "Decisão M2 aplicada ao AC-16: o critério é
  avaliado pelo método declarado, com o selo como integridade procedimental; o verificador
  confere o fechamento e a evidência obrigatória antes do aceite." Consequência: o hash do
  critério não muda; o verificador decide o estado com esse esclarecimento.
- (b) Reescrever o critério (o hash muda e AC-16 exige nova observação):
  "AC-16: `sddtask.py evidence --close` recusa o selo com evidência obrigatória ausente,
  alterada, inválida ou indisponível; `validate.py` reprova `concluída` sem selo igual ao
  recomputado do registro; a retenção depois de selo válido não falha; o selo é integridade
  procedimental e o verificador confere o fechamento antes do aceite | método:
  `test_closure_requires_a_seal_written_only_with_complete_evidence`,
  `test_missing_raw_before_closure_blocks_the_seal`,
  `test_absent_or_invalid_evidence_before_closure_blocks_the_seal`,
  `test_dependent_resumption_pins_retained_raw` e inspeção de Evidência e retomada no
  workflow | esperado: exit 0 e limite declarado."
- (c) Manter AC-16 não aprovável. A task não conclui até haver âncora de confiança fora do
  alcance dos agentes, como selo assinado com chave do mantenedor ou registrado em canal
  separado. Isso é decisão de arquitetura nova, fora deste escopo.

Recomendação: (a). O critério literal vale para todo fechamento feito pela ferramenta. A
única via de contorno é escrita manual deliberada, que o workflow já manda o verificador
conferir e que a M2 aceitou como limite. (b) só se o mantenedor preferir o limite escrito no
próprio critério.

### D2 — B2, autorreferência da GOV-11 (`sdd/constitution.md`)

Problema: "esta regra … só vigoram quando … registrar a ativação" inclui a própria cláusula
de transição, e "O texto atual é material da task, não regra vigente" também se aplica a ela.
É justamente a cláusula que impõe o contrato anterior até a ativação.

Redação exata (duas substituições na GOV-11):

- "Transição: esta regra, as redações atuais de GOV-03, GOV-04, GOV-05, GOV-09 e GOV-10, o
  workflow, o AGENTS e os templates atuais só vigoram quando o estado do projeto registrar a
  ativação." → "Transição (esta cláusula vigora desde a sua inclusão): o restante desta regra,
  as redações atuais de GOV-03, GOV-04, GOV-05, GOV-09 e GOV-10, o workflow, o AGENTS e os
  templates atuais só vigoram quando o estado do projeto registrar a ativação."
- "O texto atual é material da task, não regra vigente." → "Fora desta cláusula, o texto atual
  é material da task, não regra vigente."

Consequências: só a GOV-11 muda; POL e RQ continuam byte-idênticos (AC-05 continua
satisfazível, mas sua observação, a única ainda válida, fica desatualizada); AC-14 exige nova
observação. O teste de transição continua passando, porque as frases exigidas são preservadas.
Fica a critério do mantenedor anotar a mudança no ADR `sdd-proporcional.md`.
Recomendação: aprovar antes da verificação r6, porque a cláusula governa todo o período até a
ativação.

### D3 — B3, "risco novo" (`sdd/workflow.md`, Rotas)

Texto atual: "Risco novo leva à Completa, havendo orquestrador com perfil alto: reclassificar
antes do trabalho que depende dele, reaproveitando contexto e evidência válidos e mantendo o
orçamento já consumido."

Redação exata: "Risco novo leva à Completa; se houver orquestrador justificado, ele usa o perfil
alto (`ec_orquestrador_alta`). Reclassificar antes do trabalho que depende do risco,
reaproveitando contexto e evidência válidos e mantendo o orçamento já consumido."

Consequências: alinha a frase à tabela de triagem do AC-17, em que a raiz pode coordenar a
Completa. Não cria regra nova. A regex de `test_instruction_routes` ("Risco novo … Completa …
perfil alto") continua satisfeita. AC-02 e AC-17 já estão UNVERIFIED.
Recomendação: aprovar.

### D4 — B4, "auditoria quando exigida" (`sdd/workflow.md`, Commits)

Texto atual: "Commit ou tag da task só depois de parecer APROVADA ou APROVADA COM RESSALVAS da
auditoria independente, quando exigida, ou decisão registrada do usuário."
Ambiguidade: sem gatilho de auditoria, a frase pode ser lida como "sem condição" para o commit.
No contrato anterior, toda task fechada esperava a auditoria.

- (a) Redação estrita, recomendada: "Commit ou tag da task só depois de parecer APROVADA ou
  APROVADA COM RESSALVAS da auditoria independente, se os [gatilhos](#auditoria-independente) a
  exigirem, ou da regra de conclusão cumprida, se não exigirem; em ambos os casos, decisão
  registrada do usuário a substitui."
- (b) Redação permissiva: "… quando exigida; sem auditoria exigida, o commit depende só do
  pedido explícito." Afrouxa em relação ao contrato anterior e não é recomendada.

Consequências: muda a política Git do candidato (AC-13 exige nova observação, já UNVERIFIED);
nenhum teste fixa a frase. A opção (a) não amplia autorização e só explicita a condição que
substitui a auditoria por gatilho (proposta, §5: "autorização de commit/publicação continua
separada").

### D5 — Leitura dos AC-07 e AC-09 com reprodução no lugar do "antes" perdido

O bruto "antes" de 2026-12-10 não foi retido; seus sha256 restam só nos manifestos r1–r5. Não foi
reconstruído. Reproduções feitas em 2026-12-14 (evidência em `r4-reproducao/`):

- AC-07: o validador anterior à task (`git show HEAD:` de `validate.py` e `sddtask.py`, commit
  `d974b893`, 2026-12-03) e o atual dão saída idêntica em 17 dos 22 registros históricos, todos
  com exit 0. Os 5 restantes (AUDITORIA-CLAUDE, AUDITORIA-KIT, COESAO-SDD, COMMITS-AUDITOR,
  MIGRACAO-AUDITOR) foram excluídos antes da execução, porque têm células de input que podem
  alcançar o kit e o validador antigo lia o kit (incidente da r1). Para eles não há comparação
  possível sem violar a POL-11.
- AC-09: as falhas atuais de `test_real_task_record_passes` foram atribuídas por bytes
  preservados. MIGRACAO-AUDITOR já falhava antes da task: os 4 hashes registrados diferem do
  HEAD, e I-15 não mudou desde o HEAD. REDESIGN-DESKTOP falha porque `DESIGN.md` ficou constante
  (`be08277c…`) em toda a task e foi alterado depois por REDESIGN-CANVAS (T-07).

Decisão pedida: (i) se a "linha de base" do AC-07 pode ser a saída do validador anterior à task
sobre os mesmos registros, com os 5 excluídos declarados como lacuna; (ii) se o "esperado" do AC-09
("somente a falha preexistente de MIGRACAO-AUDITOR") se lê pelo requisito do próprio critério
("sem nova regressão" causada pelo pacote), com a falha da REDESIGN-DESKTOP atribuída a outra task.
Recomendação: sim nos dois, como esclarecimento para o verificador, sem mudar o texto dos
critérios. Sem isso, o mais provável é AC-07 INCONCLUSIVE e AC-09 REJECTED pela leitura literal,
por uma falha que esta task não causou.

### D6 — Estimativa de leitura da rota Local (para a etapa 09)

Fato (bytes/4, estimado, POL-09): 6075 → 6176 (+101). Composição: AGENTS +486 bytes;
constituição +1422 (GOV-11 com 1014, dos quais 676 são a cláusula de transição; GOV-03/04/05/09/10
com +408); núcleo do workflow −1504. Leitura: o aumento vem da GOV-11 e da cláusula de
transição, que só opera até a ativação, e das redações de identidade e evidência, que são
necessárias. A proxy mede leitura, não consumo por tarefa; o ganho esperado da rota Local está
em dispensar registro, verificador e tabela manual de hashes, o que não foi medido (telemetria
O-5 e A/B da etapa 17). Nada deve ser cortado agora só pela métrica.
Opção para a ativação: substituir a cláusula de transição por um ponteiro histórico ao ADR, de
uma linha (cerca de −150 tokens estimados, levando a ~6030). É mudança normativa da etapa 09.

## Ações reservadas

### A1 — Ruff, Bandit e ShellCheck nativos

Toolbox/Docker, pelo mantenedor, no checkout canônico. O snapshot do runner poda
`tools/auditor` (`inputs.exclude_paths`).

Comando recomendado (fiel ao gate: guarda de pins, baseline Bandit e políticas do catálogo):

```bash
cd /home/rodrigo/Projetos/ox
TOOLBOX_BIN=/home/rodrigo/Projetos/dev_audit/shared-toolbox/bin/toolbox \
TOOLBOX_SELINUX_LABEL=shared \
CARGO_HOME="$PWD/.cache/ox/cargo-home" \
  ./scripts/automate.sh run --surface docs --surface scripts --surface security \
    --check ruff --check bandit --check shellcheck
```

A seleção foi conferida com `plan`, com o mesmo argumento e exit 0. A superfície `docs` é
obrigatória e acrescenta `sdd-structure`, `ox` (`check-ox.py` global) e `governance-tests
--group all`, que enumeram o repositório (próprio do mantenedor). Esses três falham pelas causas
já conhecidas, então leia as linhas `ruff`, `bandit` e `shellcheck`. Os brutos ficam em
`.local/logs/<data>/`.

Complemento opcional, restrito ao material do pacote do verificador (sem kit no mount):

```bash
cd /home/rodrigo/Projetos/ox
P=/home/rodrigo/Projetos/ox-pacotes/SDD-PROPORCIONAL-20261210-r6-v2/material
(cd "$P/.." && sha256sum -c --quiet /home/rodrigo/Projetos/ox/sdd/tasks/SDD-PROPORCIONAL-20261210/verificacao/pacote-r6-v2-manifesto.sha256)
mapfile -t PY < <(cd "$P" && find sdd/tools scripts tools/governance -type f -name '*.py' | LC_ALL=C sort | sed 's|^|/project/|')
mapfile -t SH < <(cd "$P" && find scripts -type f -name '*.sh' | LC_ALL=C sort | sed 's|^|/project/|')
export TOOLBOX_BIN=/home/rodrigo/Projetos/dev_audit/shared-toolbox/bin/toolbox TOOLBOX_SELINUX_LABEL=shared
bash scripts/toolbox.sh exec --tool ruff --project-root "$P" --timeout 600 -- check --config /project/scripts/config/native/ruff/ruff.toml --ignore-noqa --no-fix --no-cache --output-format json "${PY[@]}"; echo "ruff exit=$?"
bash scripts/toolbox.sh exec --tool bandit --project-root "$P" --timeout 600 -- --quiet --configfile /project/scripts/config/native/bandit/bandit.yaml --ini /project/scripts/config/native/bandit/bandit.ini --ignore-nosec --baseline /project/scripts/config/native/bandit/bandit-baseline.json -f json "${PY[@]}"; echo "bandit exit=$?"
bash scripts/toolbox.sh exec --tool shellcheck --project-root "$P" --timeout 600 -- --rcfile /project/scripts/config/native/shellcheck/shellcheckrc --format=json "${SH[@]}"; echo "shellcheck exit=$?"
```

O complemento usa o mesmo argv nativo do runner, mas não aplica a guarda de pins de
pré-execução. Não substitui o comando recomendado. Incorporar ao pacote: origem, versão do
scanner, configuração, comando, exit e relatório.

### A2 — Verificação independente (rodada 6)

Mecanismo vigente, depois de 2026-12-16 ou quando o limite da conta permitir, sobre
`/home/rodrigo/Projetos/ox-pacotes/SDD-PROPORCIONAL-20261210-r6-v2/`. Conferir antes o
manifesto `pacote-r6-v2-manifesto.sha256`. Usar as mesmas opções de `codex-r1-comando.txt`,
com `-C` apontando para o pacote v2 e as decisões D1–D5 tomadas acrescentadas como
esclarecimentos literais. Se algum input mudar antes da verificação, o pacote precisa ser
remontado.

### A3 — Auditoria externa

Designação formal de auditor independente (POL-11). O executor desta onda coincide com a IA
auditora designada.
