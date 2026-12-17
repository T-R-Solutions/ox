# RUIDO-BUSCA-20261214 — O-8: redução da superfície de busca ordinária com .ignore

- Data de abertura: 2026-12-14
- Rota: Completa — o `.ignore` muda o que todo agente encontra por busca, inclusive evidências, e pode alcançar gates e scanners (risco material de evidência/gates com consumidores incertos)
- Revisão atual: r2
- Spec(s): NOT APPLICABLE — configuração local de busca, sem capacidade duradoura do produto ou do processo; não altera contrato, gate nem política
- Estado: incompleta

## 1. Prompt

Pedido original (literal): "Execute exclusivamente a etapa `../ox_refactor/04-CLAUDE-O8-ignore.md`, considerando os resultados das etapas 01, 02 e 03."

Continuação literal do mesmo pedido (mantenedor, 2026-12-14):

> # Autorizações
>
> 1. Autorizo iniciar a etapa 04 antes do aceite independente das etapas 02 e 03, pois não existe dependência técnica direta entre elas.
>
> 2. Autorizo criar o registro da nova task e seu diretório de evidências em `sdd/tasks/`, conforme o contrato efetivamente vigente.
>
> 3. Autorizo criar ou modificar exclusivamente o arquivo `.ignore` na raiz do Ox, além dos arquivos pertencentes ao registro e às evidências desta nova task.
>
> 4. Registre eventuais atualizações necessárias de `sdd/project.md` como diferidas. Não modifique esse arquivo.
>
> # Objetivo
>
> Reduzir a superfície de busca ordinária dos agentes, evitando recuperação desnecessária de arquivos volumosos, históricos e conteúdos irrelevantes para a implementação.
>
> Avalie a exclusão das buscas ordinárias de:
>
> - Evidências históricas.
> - Logs brutos.
> - Transcrições JSONL.
> - Dados de scanners.
> - Capturas históricas.
> - Artefatos gerados.
> - Arquivos temporários.
> - Outros conteúdos comprovadamente irrelevantes para buscas ordinárias.
>
> Utilize padrões específicos, evitando exclusões excessivamente abrangentes.
>
> Preserve a recuperação explícita de arquivos autorizados quando necessária.
>
> O `.ignore` não constitui mecanismo de segurança, autorização ou isolamento.
>
> # Medição e testes
>
> Meça, dentro dos caminhos previamente autorizados:
>
> - Quantidade de arquivos visíveis às buscas antes e depois.
> - Volume de conteúdo textual visível antes e depois.
> - Redução percentual da superfície de busca.
> - Preservação da descoberta de código-fonte, specs, contratos, skills e instruções necessárias.
>
> Utilize ferramentas existentes. Não crie novos binários ou scripts permanentes apenas para esta medição.
>
> Se o ctxlab estiver indisponível, utilize métricas objetivamente observáveis e identifique eventuais estimativas.
>
> Não confunda redução de arquivos visíveis à busca com redução comprovada de tokens consumidos.
>
> Não acesse áreas vedadas para realizar medições. Não desative controles de acesso ou exclusões existentes para inspecionar conteúdo protegido.
>
> # Restrições
>
> - Preserve integralmente as alterações preexistentes.
> - Não acesse memória de agentes, transcrições não autorizadas, kit do auditor ou conteúdo derivado dessas áreas.
> - Considere o incidente de acesso registrado na etapa 03 e delimite previamente o alcance de cada ferramenta.
> - Não modifique `.gitignore`, configurações globais, AGENTS.md, constitution.md, workflow.md, project.md ou gates existentes.
> - Não altere as entregas das etapas 02 e 03.
> - Não realize downloads.
> - Não acione o Codex.
> - Não faça commit.
> - Não declare aceite independente.
> - Não antecipe as etapas 05 e 06.
> - Não amplie o escopo desta task.
>
> # Conclusão
>
> Implemente o `.ignore`, execute as verificações determinísticas autorizadas e registre:
>
> - Padrões de exclusão e justificativas.
> - Arquivos e volume visíveis antes e depois.
> - Redução percentual medida.
> - Evidências de preservação.
> - Limitações.
> - Testes executados.
> - Bloqueios.
> - Condições para prosseguir.
>
> Preserve o estado real da task quando a verificação independente estiver indisponível.
>
> Não produza outra auditoria geral.
>
> Execute agora.

Referência estável do prompt da etapa (fora do checkout): `../ox_refactor/04-CLAUDE-O8-ignore.md`, sha256 `fd57c583402ccfcebed0195f2d0f64a5c4177712333ebd2f3ab62f911a63bd31`.

Revisão r2 — complementação do mesmo escopo pedida pelo mantenedor (2026-12-14), literal:

> Execute uma complementação delimitada da etapa 04 (O-8), registrada em `sdd/tasks/RUIDO-BUSCA-20261214.md`.
>
> Não abra outra task nem refaça a implementação já realizada.
>
> Autorizo:
>
> - Ajustar o `.ignore` da raiz, se necessário.
> - Criar `sdd/tasks/.ignore`, desde que não seja input protegido nem conflite com o contrato vigente.
> - Atualizar o registro e acrescentar novas evidências da própria task, preservando as anteriores.
>
> Objetivos:
>
> 1. Reproduzir e corrigir a limitação reportada nas buscas iniciadas em subdiretórios.
> 2. Garantir comportamento consistente das exclusões em buscas ordinárias iniciadas na raiz, em `sdd/` e em `sdd/tasks/`.
> 3. Preservar a visibilidade das autoridades normativas, registros canônicos, pré-imagens vigentes, specs, skills e demais arquivos necessários.
> 4. Evitar duplicação desnecessária de padrões de exclusão.
> 5. Avaliar se a alteração pode interferir na cobertura dos scanners de segurança existentes.
>
> Utilize fixtures isoladas e caminhos explicitamente autorizados para testar o comportamento.
>
> Execute novamente as medições afetadas e os testes pertinentes. Não repita verificações cuja validade permaneça comprovada.
>
> Caso os testes dos scanners dependam de Docker ou de autorização adicional, registre os comandos e procedimentos necessários para execução posterior. Não modifique configurações dos scanners nem reduza sua cobertura.
>
> O `.ignore` permanece exclusivamente um mecanismo de redução de ruído, nunca de controle de acesso.
>
> Preserve a POL-11, os inputs protegidos, as alterações preexistentes e as entregas das etapas anteriores.
>
> Não acesse áreas vedadas, não altere os gates, não acione o Codex, não faça commit e não declare aceite independente.
>
> Registre os resultados, limitações e pendências no SDD.
>
> Não antecipe as etapas 05 e 06.
>
> Execute agora.

Classificação: correção do usuário sobre o mesmo escopo → revisão `r2` no mesmo arquivo (pré-imagem do workflow, "Identificação e revisões"); a task não está fechada, então as etapas são atualizadas no lugar e a observação da r1 substituída vai para subseção `(obsoletas)` (GOV-05).

### 1 - Objetivos

Criar `.ignore` na raiz do Ox que retire das buscas ordinárias de agentes (ripgrep e
ferramentas da crate `ignore`) evidências de tasks, logs, JSONL, dados de scanners, capturas
e artefatos gerados, preservando fontes, normas, registros, skills e instruções, e medir a
redução da superfície de busca com método reprodutível, sem tratá-lo como controle de acesso.
Na r2: exclusões com o mesmo efeito em buscas iniciadas na raiz, em `sdd/` e em `sdd/tasks/`,
sem duplicar padrões, e avaliação do efeito nos scanners de segurança.

### 2 - Requisitos

- Padrões específicos por caminho, com reinclusão do que é norma vigente; nada que já esteja no `.gitignore` é duplicado.
- Medição no mesmo snapshot, com e sem o `.ignore`, de arquivos, bytes, arquivos de texto, bytes de texto e linhas visíveis, em dois modos (padrão e `--hidden`), com redução percentual; tokens não estimados.
- Preservação por classe (produto, normas, registros, pré-imagens, skills, instruções, docs, tools, scripts) e recuperação explícita demonstrada.
- Neutralidade dos gates demonstrada ou pendente com retomada.
- (r2) Para cada caminho sob `sdd/` ou `sdd/tasks/`, a busca iniciada nesse diretório decide como a busca pela raiz; cada padrão existe num único `.ignore`.

### 3 - Restrições

- NÃO acessar `tools/auditor`, `.aws`, `.claude`, memória de agentes, transcrições, sessões ou derivados de áreas vedadas, direta ou indiretamente (POL-11 e pedido); NÃO fazer busca global sem poda verificada dessas áreas.
- NÃO alterar `.gitignore`, configurações globais, `AGENTS.md`, `sdd/constitution.md`, `sdd/workflow.md`, `sdd/project.md`, gates (`scripts/`, `sdd/tools/`, `tools/governance/`), as entregas e registros das etapas 02 e 03 nem os inputs protegidos da SDD-PROPORCIONAL-20261210.
- NÃO acionar o Codex, NÃO executar Docker/toolbox (reservado ao mantenedor), NÃO fazer stage/commit/push, NÃO baixar nada, NÃO alterar o produto (`application/`), NÃO antecipar as etapas 05 e 06.
- NÃO declarar aceite independente; NÃO apresentar redução de superfície como economia de tokens; NÃO criar binário ou script permanente para a medição.
- Permissões: escrita somente em `.ignore`, `sdd/tasks/.ignore` (r2), `sdd/tasks/RUIDO-BUSCA-20261214.md` e `sdd/tasks/RUIDO-BUSCA-20261214/`; leitura nos caminhos já delimitados na etapa 03; fixtures e listagens intermediárias no diretório temporário da sessão, fora do checkout.
- (r2) NÃO modificar configurações dos scanners nem reduzir sua cobertura; o que depender de Docker fica registrado como procedimento para o mantenedor.

### 4 - Critérios de Aceitação

- AC-01: na busca pela raiz (`rg --files [--hidden] <podas> .`, ripgrep 14.1.1), os arquivos que deixam de aparecer com os `.ignore` (raiz e `sdd/tasks/`) em relação a `--no-ignore-dot` são exatamente os de `sdd/tasks/<ID>/`, exceto `sdd/tasks/SDD-PROPORCIONAL-20261210/preimages/` e `sdd/tasks/SDD-PROPORCIONAL-20261210/baseline.json`, mais `scripts/config/native/gitleaks/gitleaks-history.ignore` e `scripts/config/native/bandit/bandit-baseline.json`; nenhum arquivo passa a aparecer | método: `comm` das listas com e sem `.ignore` e `diff` com a lista esperada derivada por `awk` da lista sem `.ignore` (`r2/medicao/medicao-r2.sh.txt`) | esperado: diff vazio e 0 adições nos modos padrão e `--hidden`.
- AC-02: arquivos, bytes, arquivos de texto, bytes de texto e linhas visíveis antes e depois e a redução percentual estão registrados por modo com ferramenta e método; uma segunda execução no mesmo estado reproduz listas e contagens por arquivo; tokens ficam indisponíveis, sem estimativa | método: `r2/medicao/medicao.tsv`, `reducao.tsv` e `repeticao.txt` | esperado: redução maior que zero nas cinco métricas dos dois modos e as quatro comparações da repetição idênticas.
- AC-03: nenhuma perda de descoberta nas classes `application/`, normas de `sdd/` (raiz, `specs/`, `decisions/`, `templates/`, `tools/`), registros `sdd/tasks/<ID>.md`, pré-imagens e baseline da moratória, `.codex/` e `.agents/`, arquivos da raiz, `docs/` e `tools/`; em `scripts/` saem apenas os dois arquivos de dados de scanners | método: `r2/medicao/preservacao.txt` (contagem por classe nas listas `--hidden` e no conjunto excluído) | esperado: 0 perdidos em todas as classes, exceto `scripts` com 2.
- AC-04: numa fixture sintética fora do checkout com cópias dos dois `.ignore`, 9 caminhos de evidência e de scanners somem da listagem e da busca de conteúdo pela raiz (relativa e absoluta) e continuam recuperáveis por `--no-ignore-dot` (também a partir de `sdd` e `sdd/tasks`) e por arquivo explícito, e o Git os lista como não rastreados; 17 caminhos de fontes, normas, pré-imagens, registros, fixtures JSONL e `application/sdd/tasks/` (ancoragem) continuam visíveis; nas 10 formas de busca iniciada em `sdd` e `sdd/tasks` e nas iniciadas em `sdd/tasks/SDD-PROPORCIONAL-20261210/` e em seu `preimages/`, cada caminho sob o prefixo tem a mesma decisão da raiz | método: `r2/fixture/fixture-test-r2.sh.txt` com o binário do ripgrep | esperado: exit 0, 385 PASS e 0 FAIL.
- AC-05: o oráculo da fixture r2 falha diante de dez mutantes (vazio; layout r1 com padrões só na raiz, isto é, o defeito reportado; layout r1 somado a `sdd/tasks/.ignore` (duplicação); sem `sdd/tasks/.ignore`; `/*` amplo; sem reinclusão; reinclusão anulada; `*.json` global; lista nominal incompleta; `/*` com reinclusões na moratória) e passa com o original | método: execução do teste da fixture com cada mutante (`r2/mutantes/`) | esperado: exit 1 em cada mutante e exit 0 no original.
- AC-06: nenhum gate local usa ripgrep, fd ou a crate `ignore`; a seleção dos gates usa `find` e `git ls-files --exclude-standard` (o Git não lê `.ignore`), o ruff usa `respect-gitignore = false` com alvos explícitos, o cargo-machete `--no-ignore` e o opengrep `--no-git-ignore`; os checks focados antes e depois não têm falha nova | método: `execucao/gates/neutralidade-estatica.txt`, `r2/gates/neutralidade-r2.txt` e comparação de `baseline/` com `final/` e `r2/final/` | esperado: `grep` sem ocorrência, `git check-ignore` com exit 1 e falhas finais ⊆ falhas da baseline.
- AC-07: os scanners de contêiner que recebem `/project` (gitleaks `dir`, trivy `fs`, grype, syft, yara-x) examinam o mesmo conjunto de arquivos com e sem `sdd/tasks/.ignore` (o `.ignore` da raiz não entra em `/project`) | método: execução pelo mantenedor conforme `r2/gates/ac07-procedimento.md` | esperado: nenhuma diferença além da própria entrada `sdd/tasks/.ignore`.
- AC-08: escopo preservado: os sha256 dos 142 arquivos de `baseline/protected.list` (79 da etapa 03, `.gitignore`, entrega, registro e evidências da etapa 03) são idênticos antes e depois (r1 e r2); as mudanças no status Git com pathspecs positivos ficam restritas a `.ignore`, `sdd/tasks/.ignore` e `sdd/tasks/RUIDO-BUSCA-20261214*` | método: `sha256sum -c` e `diff` dos status (`final/` e `r2/final/`) | esperado: 142 `OK` e diff sem linha removida e sem adição fora desses caminhos.
- AC-09: os dois `.ignore` declaram que não são mecanismo de segurança, autorização ou isolamento, indicam a recuperação explícita e não contêm padrão para `tools/auditor`, `.aws`, `.claude` ou outra área vedada | método: inspeção e `grep -n -E 'auditor|\.aws|\.claude' .ignore sdd/tasks/.ignore` | esperado: declaração presente nos dois e `grep` sem ocorrência.
- AC-10: na árvore real, para as 10 formas de busca iniciada em `sdd` e `sdd/tasks` (argumento relativo, com barra final, com `./` e absoluto; cwd sem caminho, com `.` e com subcaminho), nos modos padrão e `--hidden`, a lista normalizada para caminho da raiz é idêntica às linhas da busca pela raiz sob o mesmo prefixo | método: `r2/reproducao/consistencia.sh.txt` antes e depois do ajuste | esperado: antes, divergência (reprodução); depois, 20 `OK` com 0 extras, 0 faltantes e stderr vazio.

### 5 - Entrega

- Arquivos/saídas: `.ignore`; `sdd/tasks/.ignore` (r2); este registro; `sdd/tasks/RUIDO-BUSCA-20261214/` (baseline, execução, medição, fixture, mutantes, gates, final; `r2/` com as mesmas classes da revisão r2).
- Regra de conclusão: a task está concluída quando AC-01…AC-10 estiverem APPROVED
  ou NOT APPLICABLE e a seção 9 estiver preenchida.

## 2. Esclarecimentos

| Q | Pergunta | Resposta do usuário | AC/etapa afetados |
|---|---|---|---|
| Q-1 | A etapa 04 pode começar com as etapas 02 e 03 incompletas e UNVERIFIED? | "Autorizo iniciar a etapa 04 antes do aceite independente das etapas 02 e 03, pois não existe dependência técnica direta entre elas." | etapa 0 |
| Q-2 | Que arquivos podem ser escritos? | "Autorizo criar ou modificar exclusivamente o arquivo `.ignore` na raiz do Ox, além dos arquivos pertencentes ao registro e às evidências desta nova task." | D-01, AC-08 |
| Q-3 | Como tratar a atualização de `sdd/project.md`? | "Registre eventuais atualizações necessárias de `sdd/project.md` como diferidas. Não modifique esse arquivo." | etapas 7 e 9 |
| Q-4 | (r2) A correção da busca em subdiretórios pode usar um `.ignore` aninhado? | "Criar `sdd/tasks/.ignore`, desde que não seja input protegido nem conflite com o contrato vigente." | D-07, AC-04, AC-05, AC-08, AC-10 |
| Q-5 | (r2) Como tratar testes de scanners que exigem Docker? | "Caso os testes dos scanners dependam de Docker ou de autorização adicional, registre os comandos e procedimentos necessários para execução posterior." | D-08, AC-07 |

Designação excepcional: como nas etapas 02 e 03, o Claude Code (CLI 2.1.345, modelo
`claude-opus-5-5`) exerce, por designação do mantenedor restrita a esta refatoração, os papéis
de raiz, orquestrador, planejador e implementador que o contrato vigente atribui a perfis Codex.
Os testes da execução não são observação independente; o verificador Codex não foi acionado.
Pelo relatório da etapa 01 (item 4.2, adotado na VALIDADOR-PACOTE-20261214), a falta de
contexto independente bloqueia validação, aceite e fechamento, não a implementação.

Contrato vigente: `sdd/project.md` registra **Ativação: pendente**; pela GOV-11 vigoram as
pré-imagens de `sdd/tasks/SDD-PROPORCIONAL-20261210/preimages/`, inclusive o template usado
neste registro (`sddtask.py new … --template` da pré-imagem). Estado das dependências: etapas
02 e 03 incompletas, todos os ACs UNVERIFIED, sem bloqueio técnico para esta etapa.

Suposições:

- SUPOSIÇÃO: busca ordinária é a busca enraizada na raiz do Ox (sem caminho, `.` ou caminho absoluto da raiz) por ripgrep ou ferramenta da crate `ignore`. Observado só o ripgrep 14.1.1 embutido no Claude Code 2.1.345, o mesmo motor da ferramenta Grep do Claude Code; não há `rg` de sistema e a ferramenta de busca do Codex CLI não foi observada.
- SUPOSIÇÃO: os modos padrão (sem ocultos) e `--hidden` delimitam o comportamento das ferramentas; ambos foram medidos.
- (r2) FACT: `sdd/tasks/.ignore` não existia, não está em `baseline/protected.list` (142 inputs protegidos), não é ignorado pelo Git (`git check-ignore` exit 1) e não é enumerado pelas ferramentas de governança, que listam `sdd/tasks/*.md` (`sddtask.py find_tasks`, `test_validate.py`) ou percorrem `sdd/tasks/<ID>/` pelo ID; o contrato vigente (pré-imagem do workflow) não restringe outros arquivos em `sdd/tasks/`. Sem conflito com input protegido ou contrato.

## 3. Especificação

Motivação: a superfície pesquisável pela raiz soma 11.274 arquivos e 390,6 MB de texto, dos
quais mais de 97% são evidências de rodadas (rasters `.rgba` tratados como texto, logs,
saídas de scanners, manifestos, JSONL). Buscas por termos de governança retornam sobretudo
cópias históricas, o que custa leitura e induz a usar evidência obsoleta como norma.

Atores: agentes executores e verificadores (buscam), mantenedor (decide exceções e roda os
scanners), auditor (busca no seu próprio ambiente).

- REQ-01: exclusão específica de evidências de tasks e dados de scanners, com reinclusão das normas vigentes.
- REQ-02: medição reprodutível da superfície, sem confundir com tokens.
- REQ-03: descoberta de fontes, normas, registros, skills e instruções preservada; recuperação explícita possível.
- REQ-04: oráculo capaz de detectar padrões amplos, ausentes ou com reinclusão quebrada.
- REQ-05: gates e scanners sem mudança de alvos.
- REQ-06: escopo preservado e `.ignore` sem papel de controle de acesso.
- REQ-07: (r2) exclusões consistentes em buscas iniciadas na raiz, em `sdd/` e em `sdd/tasks/`, sem duplicação de padrões.
- AC-01 → REQ-01
- AC-02 → REQ-02
- AC-03 → REQ-03
- AC-04 → REQ-03
- AC-05 → REQ-04
- AC-06 → REQ-05
- AC-07 → REQ-05
- AC-08 → REQ-06
- AC-09 → REQ-06
- AC-10 → REQ-07

Cenários rejeitados: `*.json` ou `*.md` globais → ocultariam contratos (`scripts/config/automation.json`, `docs/design/tokens.json`); `/sdd/tasks/` inteiro → ocultaria os registros; ocultar as pré-imagens → esconderia a norma vigente pela GOV-11; padrão para `tools/auditor` → seria lido como controle de acesso e tocaria o mecanismo de separação da POL-11; medir por subcaminhos → resultado enviesado pela limitação do ripgrep (seção 7).

Cenários rejeitados na r2: manter o bloco de `sdd/tasks` também na raiz → além de duplicar, os padrões do pai continuam ativos e ocultam as pré-imagens em buscas iniciadas em `sdd/tasks` (mutante c); `/SDD-PROPORCIONAL-20261210/*` com reinclusões no `.ignore` aninhado → oculta as pré-imagens em busca iniciada no próprio diretório da moratória (mutante j); padrões por nome-base para os dados de scanners (valeriam em qualquer raiz) → menos específicos que o caminho, alcançariam homônimos fora de `scripts/` e o ganho fica fora das três raízes do pedido; `.ignore` em `scripts/config/native/` → diretório de configuração dos gates, fora da autorização.

## 4. Plano

| Decisão | REQ | Escolha | Alternativa descartada e motivo |
|---|---|---|---|
| D-01 | REQ-01 | `/sdd/tasks/*/` (diretórios de evidência; registros `<ID>.md` ficam visíveis), reinclusão de `preimages/` e `baseline.json` da SDD-PROPORCIONAL-20261210 pela técnica reincluir diretório → excluir filhos → reincluir alvos; `gitleaks-history.ignore` (impressões digitais com caminhos) e `bandit-baseline.json` (trechos de código copiados) por caminho exato; temporários, `target/`, `dist/`, `.local/`, `.cache/` e `.inputs/` deixados ao `.gitignore` | Padrões por extensão: o JSON de evidência é heterogêneo (`inputs`, `manifest`, `summary`, `samples`, relatórios) e `*.json` global ocultaria contratos; lista de tasks históricas por nome: exigiria manutenção a cada task e mudaria com o estado; `scripts/config/native/` inteiro: contém políticas editadas pelos gates; `tools/governance/config/external-fingerprints.json`, `docs/licensing/` e `docs/design/*.json`: dados correntes, irrelevância não comprovada |
| D-02 | REQ-02 | Medir pela raiz com `.` explícito, stdin em `/dev/null` e podas `-g` de `tools/auditor`, `.aws`, `.claude`, `.git`, diretórios do `.gitignore` e do diretório desta task; comparar com e sem `.ignore` no mesmo snapshot via `--no-ignore-dot` (não há outro `.ignore`/`.rgignore`); texto = arquivos que o ripgrep pesquisa (`rg -c ''`); bytes por `stat`; tokens indisponíveis | Subcaminhos explícitos: o ripgrep não aplica padrões com barra de ignore de diretório pai (tentativa arquivada); antes/depois em instantes diferentes: a própria evidência contaminaria a medição; bytes/4: estimativa rejeitada pela metodologia; ctxlab: indisponível |
| D-03 | REQ-03 | Contagem por classe nas listas reais e fixture sintética no temporário com recuperação por `--no-ignore-dot`, arquivo explícito e Git | Só inspeção do `.ignore`: não demonstra a semântica do ripgrep |
| D-04 | REQ-04 | Cinco mutantes do `.ignore` aplicados ao mesmo teste da fixture | Sem mutação: um teste permissivo passaria com qualquer `.ignore` |
| D-05 | REQ-05 | Inspeção dos comandos de gate e dos seletores de arquivo; checks focados antes/depois; scanners de contêiner pendentes ao mantenedor | Executar o toolbox: Docker reservado ao mantenedor no histórico do projeto |
| D-06 | REQ-06 | Baseline de hashes de 142 arquivos protegidos e status com pathspecs positivos antes de qualquer escrita; cabeçalho do `.ignore` com a natureza e a recuperação | Perfil rápido inteiro: seleciona produto e scripts sem relação com a task |
| D-07 | REQ-07, REQ-01 | (r2) Mover as exclusões de `sdd/tasks/` para `sdd/tasks/.ignore` (lido como arquivo da própria árvore nas buscas iniciadas na raiz, em `sdd/` e em `sdd/tasks/`) e retirá-las da raiz; exceção da moratória por exclusão nominal dos filhos não normativos (`metrics.json`, `verificacao/`) | `.ignore` também em `sdd/`: duplicaria padrões sem ganho, porque `sdd/tasks/.ignore` já é lido a partir de `sdd`; manter a raiz e acrescentar o aninhado: quebra `sdd/tasks` (mutante c); `*` + reinclusão: oculta as pré-imagens a partir do diretório da moratória (mutante j) |
| D-08 | REQ-05 | (r2) Inspecionar como `/project` é montado (`source_selection`) para saber qual `.ignore` chega aos scanners; procedimento A/B para o mantenedor | Executar o toolbox: Docker reservado ao mantenedor; mudar `inputs.exclude_names`: alteração de gate vedada |

Skills lidas:

| SKILL.md | Motivo | Contribuição |
|---|---|---|
| `.codex/skills/prompt/SKILL.md` | etapas 1–2 | ACs com condição, método e esperado; suposições rotuladas; regra de conclusão |
| `.codex/skills/code-context-engineering/SKILL.md` | etapas 4 e 7 (regras de ignore e recuperação) | identificar snapshot e regras de ignore antes de varrer; limites de privacidade antes da varredura; comparar com busca textual simples; não alegar ganho sem medição |
| `.codex/skills/software-testing/SKILL.md` | etapas 5 e 7 | oráculo independente (lista esperada derivada por `awk`), fixture isolada com limpeza, falha deliberada por mutantes |

ADR: NOT APPLICABLE — configuração reversível de busca local, sem escolha da RQ-03 e sem mudança de política ou do mecanismo de separação da POL-11

## 5. Itens de trabalho

| Item | D | Arquivos (dono) | Depende de | Teste | Pronto quando | Skill |
|---|---|---|---|---|---|---|
| T-01 | D-01 | `.ignore` (raiz) | — | AC-01 | conjunto excluído igual ao esperado | `code-context-engineering` |
| T-02 | D-02 | `sdd/tasks/RUIDO-BUSCA-20261214/execucao/medicao/` (raiz) | T-01 | AC-02 | medição e repetição gravadas | `code-context-engineering` |
| T-03 | D-03 | `sdd/tasks/RUIDO-BUSCA-20261214/execucao/fixture/` (raiz) | T-01 | AC-03, AC-04 | classes sem perda e fixture com exit 0 | `software-testing` |
| T-04 | D-04 | `sdd/tasks/RUIDO-BUSCA-20261214/execucao/mutantes/` (raiz) | T-03 | AC-05 | cada mutante com exit 1 | `software-testing` |
| T-05 | D-05 | `sdd/tasks/RUIDO-BUSCA-20261214/execucao/gates/` (raiz) | T-01 | AC-06, AC-07 | inspeção gravada e checks comparados | `nenhuma: inspeção de comandos de gate, sem método técnico novo` |
| T-06 | D-06 | `sdd/tasks/RUIDO-BUSCA-20261214/baseline/`, `sdd/tasks/RUIDO-BUSCA-20261214/final/` (raiz) | T-01…T-05 | AC-08, AC-09 | evidências antes/depois gravadas e comparadas | `nenhuma: coleta de evidência por comandos, sem método técnico novo` |
| T-07 | D-07 | `sdd/tasks/RUIDO-BUSCA-20261214/r2/baseline/`, `sdd/tasks/RUIDO-BUSCA-20261214/r2/reproducao/` (raiz) | — | AC-10 | defeito reproduzido na árvore real antes de qualquer ajuste | `code-context-engineering` |
| T-08 | D-07 | `sdd/tasks/.ignore`, `.ignore` (raiz) | T-07 | AC-01, AC-10 | consistência entre raízes sem divergência e conjunto excluído igual ao esperado | `code-context-engineering` |
| T-09 | D-03 | `sdd/tasks/RUIDO-BUSCA-20261214/r2/fixture/`, `sdd/tasks/RUIDO-BUSCA-20261214/r2/medicao/preservacao.txt` (raiz) | T-08 | AC-03, AC-04 | fixture r2 com exit 0 e classes sem perda | `software-testing` |
| T-10 | D-04 | `sdd/tasks/RUIDO-BUSCA-20261214/r2/mutantes/` (raiz) | T-09 | AC-05 | cada mutante com exit 1 | `software-testing` |
| T-11 | D-02 | `sdd/tasks/RUIDO-BUSCA-20261214/r2/medicao/` (raiz) | T-08 | AC-02 | medição e repetição gravadas e comparadas com a r1 | `code-context-engineering` |
| T-12 | D-08 | `sdd/tasks/RUIDO-BUSCA-20261214/r2/gates/` (raiz) | T-08 | AC-06, AC-07 | inspeção, checks e procedimento AC-07 gravados | `nenhuma: inspeção de comandos de gate, sem método técnico novo` |
| T-13 | D-06 | `sdd/tasks/RUIDO-BUSCA-20261214/r2/final/`, `sdd/tasks/RUIDO-BUSCA-20261214/r2/gates/ignore-natureza-r2.txt` (raiz) | T-08…T-12 | AC-08, AC-09 | escopo e natureza conferidos | `nenhuma: coleta de evidência por comandos, sem método técnico novo` |

## 6. Coerência

Matriz (`validate.py --matrix`): exit 0

Conflitos com POL/GOV/RQ:

- Agentes (contrato vigente): papéis Codex exercidos pelo Claude por designação excepcional (seção 2), sem perfis Codex; desvio registrado, sem mudança de política.
- `sdd/project.md` (etapas 7 e 9): vedado pelo pedido → atualização diferida (seção 9).
- POL-10/POL-11: o `.ignore` não veda nem libera acesso e não menciona o kit; incluir `tools/auditor` foi rejeitado (seção 3). A medição pela raiz leu só nomes de entradas da raiz e de `tools/` (como `ls`), com poda de `tools/auditor`, `.aws` e `.claude` antes de qualquer leitura, verificada numa fixture com esses diretórios em modo 000 (sem erro de permissão com poda; 3 erros no controle sem poda). stderr vazio em todas as execuções reais. Nenhum contato com área vedada; o incidente da etapa 03 não se repetiu (nenhum caminho de memória ou sessão foi nomeado em comando).
- Docker/toolbox: não executado; AC-07 depende do mantenedor.
- Auditoria independente: o auditor designado (Claude) coincide com o executor → conflito de independência, a resolver por designação formal do mantenedor (POL-11).
- Moratória ([ADR](../decisions/sdd-proporcional.md), item 7): não iniciada; o `.ignore` não altera gates, runner nem catálogo.
- (r2) POL-11: as medições em `sdd/` não têm área vedada sob a raiz da busca; a referência pela raiz manteve as podas da r1. Incidente da r2 (seção 7): um `find . -name run-tests.py` com `-not -path` sem `-prune` percorreu a árvore inteira, inclusive `tools/auditor`, `.aws` e `.claude`. Só nomes de entradas foram avaliados pelo processo; a saída filtrada não trouxe nome dessas áreas e nenhum conteúdo foi lido. Comando sem delimitação prévia, em desacordo com a POL-11 e o pedido; não repetido.
- (r2) Scanners: `sdd/tasks/.ignore` entra no snapshot `/project` e o `.ignore` da raiz não; AC-07 depende do mantenedor (D-08).

## 7. Execução

Ambiente: Claude Code 2.1.345 (`claude-opus-5-5`); ripgrep 14.1.1 embutido no binário do Claude Code (invocado com argv0 `rg`; sem `rg` de sistema; `fd` e `ctxlab` indisponíveis); Git 2.56.1. Baseline gravada antes de qualquer escrita ([quando](RUIDO-BUSCA-20261214/baseline/when.txt)).

| Item | Arquivos alterados | Teste executado | Exit | Observação |
|---|---|---|---|---|
| T-01 | `.ignore` | `comm`/`diff` entre exclusão observada e esperada ([excluídos](RUIDO-BUSCA-20261214/execucao/medicao/excl-hidden.txt), [esperado](RUIDO-BUSCA-20261214/execucao/medicao/exp-hidden.txt)) | 0 | 10.572 = 10.572 nos dois modos, diff vazio, 0 adições; listas do modo padrão com o mesmo sha256 ([conferência](RUIDO-BUSCA-20261214/execucao/medicao/modo-default-identico.sha256)) |
| T-02 | `sdd/tasks/RUIDO-BUSCA-20261214/execucao/medicao/` | [medição](RUIDO-BUSCA-20261214/execucao/medicao/medicao.tsv), [redução](RUIDO-BUSCA-20261214/execucao/medicao/reducao.tsv), [repetição](RUIDO-BUSCA-20261214/execucao/medicao/repeticao.txt), [sondas](RUIDO-BUSCA-20261214/execucao/medicao/sondas.tsv) | 0 | repetição às 12:02Z com listas e contagens idênticas; stderr vazio ([saída](RUIDO-BUSCA-20261214/execucao/medicao/stderr-todas-as-execucoes.txt)) |
| T-03 | `sdd/tasks/RUIDO-BUSCA-20261214/execucao/fixture/`, `sdd/tasks/RUIDO-BUSCA-20261214/execucao/medicao/preservacao.txt` | [teste da fixture](RUIDO-BUSCA-20261214/execucao/fixture/fixture-test.sh.txt) ([saída](RUIDO-BUSCA-20261214/execucao/fixture/fixture-test.out)); [preservação](RUIDO-BUSCA-20261214/execucao/medicao/preservacao.txt) | 0 | 86 PASS, 0 FAIL; limitação de subcaminho reproduzida (5 arquivos de evidência visíveis em `rg --files sdd`) |
| T-04 | `sdd/tasks/RUIDO-BUSCA-20261214/execucao/mutantes/` | teste da fixture com os cinco mutantes ([resultado](RUIDO-BUSCA-20261214/execucao/mutantes/resultado.txt)) | 0 | vazio 27 falhas; amplo 8; sem reinclusão 4; `*.json` 6; reinclusão anulada 4; original 0 |
| T-05 | `sdd/tasks/RUIDO-BUSCA-20261214/execucao/gates/` | [inspeção](RUIDO-BUSCA-20261214/execucao/gates/neutralidade-estatica.txt); checks focados antes/depois (tabela abaixo) | 0 | `grep` sem ocorrência; `git check-ignore` exit 1 para evidências; scanners de contêiner não executados |
| T-06 | `sdd/tasks/RUIDO-BUSCA-20261214/baseline/`, `sdd/tasks/RUIDO-BUSCA-20261214/final/` | `LC_ALL=C sha256sum -c` dos 142 protegidos; `diff` dos status | 0 | 142/142 OK ([conferência](RUIDO-BUSCA-20261214/final/protected-after.check)); [diff](RUIDO-BUSCA-20261214/final/status.diff) sem linha removida ou alterada e 67 adições, todas em `.ignore` ou `sdd/tasks/RUIDO-BUSCA-20261214*` |

Padrões e justificativas (conteúdo integral em `.ignore`):

| Padrão | Categoria do pedido | Justificativa |
|---|---|---|
| `/sdd/tasks/*/` | evidências históricas, logs brutos, JSONL, dados de scanners, capturas, artefatos gerados | diretórios de evidência de rodadas; os registros `<ID>.md` continuam visíveis e citam a evidência por caminho |
| `!/sdd/tasks/SDD-PROPORCIONAL-20261210/` + `/sdd/tasks/SDD-PROPORCIONAL-20261210/*` + `!…/preimages/` + `!…/baseline.json` | exceção | pré-imagens são o contrato vigente pela GOV-11; `baseline.json` é a linha de base da moratória citada em `sdd/project.md` |
| `/scripts/config/native/gitleaks/gitleaks-history.ignore` | dados de scanners | 313 KB de impressões digitais com caminhos históricos, ruído em buscas por caminho |
| `/scripts/config/native/bandit/bandit-baseline.json` | dados de scanners | 219 KB com trechos de código copiados, que duplicam fontes nas buscas |
| (nenhum) | arquivos temporários e artefatos de build | já ocultos pelo `.gitignore` (`*.tmp`, `*.log` fora de `sdd/tasks`, `target/`, `dist/`, `.local/`, `.cache/`, `.inputs/`) |

Superfície visível: medida de novo na r2 sobre o estado atual (tabela vigente na subseção da r2; a tabela da r1 está em *Medição da r1 (obsoletas)*).

Composição do excluído (modo `--hidden`, classificação por caminho e extensão, [tabela](RUIDO-BUSCA-20261214/execucao/medicao/categorias-h.tsv)): capturas e rasters 1.724 arquivos (190,4 MB de texto, os `.rgba` são pesquisados como texto); outras evidências de rodada (md, txt, py, json) 3.596 (47,6 MB); logs brutos 3.190 (53,3 MB); dados de scanners 628 (36,5 MB); artefatos gerados 935 (32,9 MB); JSONL 77 (18,2 MB); cópias de licenças de terceiros 422 (2,5 MB).

Sondas (arquivos com ocorrência antes → depois, modo `--hidden`): `POL-11` 145 → 51; `GOV-11` 35 → 11; `fn main` 49 → 31; `sddtask.py` 292 → 42; `test_real_task_record_passes` 28 → 6.

Tokens: UNAVAILABLE — sem ctxlab nem tokenizador local; nenhuma estimativa por bytes. A redução é da superfície pesquisável; o efeito em tokens consumidos depende das consultas e só pode ser afirmado por A/B com telemetria. O número de 50,1% da auditoria estática anterior usou outro subconjunto e não é comparável.

Limitações observadas (r1; a primeira foi substituída na r2, ver as subseções obsoletas ao fim desta seção):

- `rg` sem argumento de caminho e com stdin que não é terminal lê stdin; agentes que rodam `rg padrão` em processos sem terminal podem ter comportamento diferente da busca pela raiz.
- Ferramentas fora da crate `ignore` (IDE, `grep -r`, `find`, `git grep`) ignoram o `.ignore`; o `.ignore` não altera leitura por caminho.
- O perfil rápido classifica `.ignore` (arquivo da raiz sem `.md`) como superfície não mapeada, selecionando `docs`, `scripts` e `application`; é custo de seleção, não falha.

Falhas e tentativas abandonadas:

- Medição por subcaminhos explícitos (sem passar pela raiz): o `.ignore` pareceu sem efeito pela limitação acima, e a baseline pré-escrita, tomada do mesmo modo, omitiu 1.531 `.log` que a raiz vê → resultados arquivados em `execucao/tentativa-subcaminho/` e a baseline preservada sem uso como "antes"; a comparação no mesmo snapshot pela raiz substituiu as duas.
- Primeira medição pela raiz sem argumento de caminho: `rg -c` ficou lendo stdin → processo da própria sessão encerrado; refeita com `.` e stdin em `/dev/null`, com a poda reverificada na fixture.
- Primeira execução do teste da fixture: `rg` é função de shell do Claude Code, ausente no PATH do script → o script recebe o binário explicitamente.
- Primeiro relatório dos mutantes imprimiu o exit do `basename` → refeito com o código capturado.

Baseline e falhas (checks pertinentes, mesmos comandos antes e depois):

| Check | Baseline ([antes](RUIDO-BUSCA-20261214/baseline/)) | Final ([depois](RUIDO-BUSCA-20261214/final/)) | Introduzida por esta task |
|---|---|---|---|
| `validate.py --root . --structure-only` | exit 0 | exit 0 | nenhuma |
| `run-tests.py --group fast --only governance --only sdd` | exit 1: `test_real_task_record_passes` em MIGRACAO-AUDITOR-20260822, REDESIGN-DESKTOP-20261212 e SDD-PROPORCIONAL-20261210 (preexistentes, as mesmas das etapas 02 e 03), 208 testes | exit 1: as mesmas 3 falhas, 208 testes | nenhuma; o novo registro passa em `test_real_task_record_passes` |
| `unittest discover -s scripts/tests` | exit 1: `test_manifest_hashes_match_current_rust_bytes` (preexistente), 180 testes | exit 1: a mesma falha, 180 testes | nenhuma |

### Revisão r2 — buscas iniciadas em subdiretórios

Ambiente: o da r1 (ripgrep 14.1.1 embutido no Claude Code 2.1.345, argv0 `rg`; Git 2.56.1). Baseline r2 gravada antes de qualquer escrita ([quando](RUIDO-BUSCA-20261214/r2/baseline/when.txt)): `.ignore` com o sha256 do I-01 da r1 ([cópia](RUIDO-BUSCA-20261214/r2/baseline/ignore-r1.txt), [sha](RUIDO-BUSCA-20261214/r2/baseline/ignore-r1.sha256)), 142/142 protegidos OK ([conferência](RUIDO-BUSCA-20261214/r2/baseline/protected-before.check)) e status com os [pathspecs](RUIDO-BUSCA-20261214/r2/baseline/pathspecs.txt) idêntico ao [status final da r1](RUIDO-BUSCA-20261214/final/status-final.txt).

Reprodução (antes do ajuste): o [script de consistência](RUIDO-BUSCA-20261214/r2/reproducao/consistencia.sh.txt) compara, por modo, a lista de cada forma de busca iniciada em `sdd` ou `sdd/tasks` (10 formas) com as linhas da busca pela raiz sob o mesmo prefixo. [Resultado](RUIDO-BUSCA-20261214/r2/reproducao/consistencia-antes.tsv): divergência nas 20 combinações; stderr vazio.

- A partir de `sdd` (qualquer forma): 9.039 arquivos de evidência visíveis, o mesmo conjunto excluído pela raiz na r1 restrito a `sdd/` ([sha](RUIDO-BUSCA-20261214/r2/reproducao/antes-extra-hidden-arg-sdd.sha256)), menos 1.531 `.log` que o próprio `.gitignore` oculta nessa forma, porque a reinclusão `!/sdd/tasks/**/*.log` sofre do mesmo defeito.
- A partir de `sdd/tasks`: 1 evidência visível ([extra](RUIDO-BUSCA-20261214/r2/reproducao/antes-extra-hidden-cwd-sdd-tasks.txt): `SDD-PROPORCIONAL-20261210/metrics.json`) e as 5 pré-imagens vigentes **ocultas** ([faltantes](RUIDO-BUSCA-20261214/r2/reproducao/antes-falta-hidden-cwd-sdd-tasks.txt)). A r1 tinha registrado que essa forma aplicava o `.ignore`; isso estava errado (subseção obsoleta abaixo).
- Fixture r2 com o layout r1: [110 falhas em 385 verificações](RUIDO-BUSCA-20261214/r2/reproducao/fixture-layout-r1.out).

Mecanismo (observado com `rg --debug` numa fixture, sem verificação no código-fonte do ripgrep): um padrão com barra de um `.ignore` situado acima da raiz da busca só é aplicado corretamente aos filhos diretos dessa raiz. Para entradas mais fundas, o ripgrep compara `<prefixo da raiz da busca>/<nome-base>` e descarta os diretórios intermediários. Exemplo: em busca iniciada em `SDD-PROPORCIONAL-20261210/`, `preimages/w.md` foi casado como `SDD-PROPORCIONAL-20261210/w.md` por `/SDD-PROPORCIONAL-20261210/*`. Padrões sem barra não são afetados. Um `.ignore` na raiz da busca ou abaixo dela é lido como arquivo da própria árvore e casa em qualquer profundidade.

Correção (D-07; conteúdo integral nos dois arquivos):

| Arquivo | Padrão | Justificativa |
|---|---|---|
| `sdd/tasks/.ignore` | `/*/` | diretórios de evidência das tasks; os registros `<ID>.md` continuam visíveis |
| `sdd/tasks/.ignore` | `!/SDD-PROPORCIONAL-20261210/` + `/SDD-PROPORCIONAL-20261210/metrics.json` + `/SDD-PROPORCIONAL-20261210/verificacao/` | mantém `preimages/` (contrato vigente pela GOV-11) e `baseline.json` (linha de base da moratória); exclusão nominal porque `*` + reinclusão oculta as pré-imagens a partir do próprio diretório (mutante j). Custo: filho novo nesse diretório aparece nas buscas até ser listado (ruído, sem perda de norma) |
| `.ignore` (raiz) | bloco `/sdd/tasks/…` removido | sem duplicação; mantê-lo ocultaria as pré-imagens a partir de `sdd/tasks` (mutante c) |
| `.ignore` (raiz) | os dois dados de scanners, inalterados | comentário passa a dizer o alcance observado: raiz e diretório do próprio arquivo |

| Item | Arquivos alterados | Teste executado | Exit | Observação |
|---|---|---|---|---|
| T-07 | `sdd/tasks/RUIDO-BUSCA-20261214/r2/baseline/`, `sdd/tasks/RUIDO-BUSCA-20261214/r2/reproducao/` | consistência antes do ajuste; fixture r2 com o layout r1 | 1 (esperado) | defeito reproduzido: 20/20 formas divergentes; 110 falhas na fixture |
| T-08 | `sdd/tasks/.ignore`, `.ignore` | [consistência depois](RUIDO-BUSCA-20261214/r2/reproducao/consistencia-depois.tsv) | 0 | 20/20 `OK`, 0 extras, 0 faltantes, [stderr](RUIDO-BUSCA-20261214/r2/reproducao/depois-stderr.txt) vazio; `sdd` 64 arquivos (65 com `--hidden`, o próprio `sdd/tasks/.ignore`), `sdd/tasks` 34 (35) |
| T-09 | `sdd/tasks/RUIDO-BUSCA-20261214/r2/fixture/`, `sdd/tasks/RUIDO-BUSCA-20261214/r2/medicao/preservacao.txt` | [fixture r2](RUIDO-BUSCA-20261214/r2/fixture/fixture-test-r2.sh.txt) ([saída](RUIDO-BUSCA-20261214/r2/fixture/fixture-test-r2.out)); [preservação](RUIDO-BUSCA-20261214/r2/medicao/preservacao.txt) | 0 | 385 PASS, 0 FAIL; classes idênticas à r1 (0 perdidos, exceto `scripts` com 2), mais `sdd/tasks/.ignore` visível |
| T-10 | `sdd/tasks/RUIDO-BUSCA-20261214/r2/mutantes/` | [mutantes](RUIDO-BUSCA-20261214/r2/mutantes/resultado.txt) | 0 | vazio 169 falhas, layout r1 110, duplicado 18, sem `sdd/tasks/.ignore` 163, amplo 44, sem reinclusão 66, reinclusão anulada 66, `*.json` 27, lista incompleta 24, `*` com reinclusão 2; original 0 (prefixo `t-` = `sdd/tasks/.ignore`, `r-` = raiz) |
| T-11 | `sdd/tasks/RUIDO-BUSCA-20261214/r2/medicao/` | [medição](RUIDO-BUSCA-20261214/r2/medicao/medicao.tsv), [redução](RUIDO-BUSCA-20261214/r2/medicao/reducao.tsv), [repetição](RUIDO-BUSCA-20261214/r2/medicao/repeticao.txt), [diferenças r1→r2](RUIDO-BUSCA-20261214/r2/medicao/diff-r1-r2.txt), [sha das listas](RUIDO-BUSCA-20261214/r2/medicao/listas.sha256) | 0 | conjunto excluído idêntico ao da r1 (10.572 nos dois modos, diff vazio com o oráculo, 0 adições); listas iguais às da r1 exceto `sdd/tasks/.ignore` (modo `--hidden`); contagens diferem só no registro desta task e nos dois `.ignore`; repetição às 12:24:54Z idêntica |
| T-12 | `sdd/tasks/RUIDO-BUSCA-20261214/r2/gates/` | [neutralidade](RUIDO-BUSCA-20261214/r2/gates/neutralidade-r2.txt), [procedimento AC-07](RUIDO-BUSCA-20261214/r2/gates/ac07-procedimento.md); checks focados (tabela abaixo) | 0 | nenhum gate usa ripgrep, fd ou a crate `ignore` (4 ocorrências, todas substrings hexadecimais em `external-fingerprints.json`); I-13 e I-14 inalterados; scanners de contêiner não executados |
| T-13 | `sdd/tasks/RUIDO-BUSCA-20261214/r2/final/`, `sdd/tasks/RUIDO-BUSCA-20261214/r2/gates/ignore-natureza-r2.txt` | `LC_ALL=C sha256sum -c` dos 142 protegidos; `diff` dos status; [natureza](RUIDO-BUSCA-20261214/r2/gates/ignore-natureza-r2.txt) | 0 | 142/142 OK ([conferência](RUIDO-BUSCA-20261214/r2/final/protected-after.check)); [diff](RUIDO-BUSCA-20261214/r2/final/status.diff) sem linha removida e 55 adições, todas em `sdd/tasks/.ignore` ou `sdd/tasks/RUIDO-BUSCA-20261214/r2/`; declaração e recuperação presentes nos dois `.ignore`, `grep` de áreas vedadas exit 1 |

Superfície visível (estado atual, mesmo snapshot, busca pela raiz; sem = `--no-ignore-dot`; texto = arquivos que o ripgrep pesquisa; FACT, medido na r2 com o método da r1):

| Modo | Métrica | Antes | Depois | Redução |
|---|---|---:|---:|---:|
| padrão | arquivos | 11.274 | 702 | 93,77% |
| padrão | bytes de todos os arquivos | 641.928.068 | 16.973.845 | 97,36% |
| padrão | arquivos de texto | 8.857 | 576 | 93,50% |
| padrão | bytes de texto | 390.610.737 | 9.288.622 | 97,62% |
| padrão | linhas de texto | 3.551.448 | 183.555 | 94,83% |
| `--hidden` | arquivos | 11.483 | 911 | 92,07% |
| `--hidden` | bytes de todos os arquivos | 642.629.263 | 17.675.040 | 97,25% |
| `--hidden` | arquivos de texto | 9.066 | 785 | 91,34% |
| `--hidden` | bytes de texto | 391.311.932 | 9.989.817 | 97,45% |
| `--hidden` | linhas de texto | 3.558.890 | 190.997 | 94,63% |

Não repetido por validade comprovada: as sondas e a composição do excluído (conjunto excluído idêntico byte a byte ao da r1); a inspeção de seletores da r1 (I-13 e I-14 com os mesmos sha256). Tokens: continuam UNAVAILABLE, sem estimativa.

Scanners (objetivo 5, D-08): `source_selection` (`scripts/lib/files.sh`) monta `/project` com os diretórios de `inputs.roots` e, na raiz, só os nomes de `inputs.root_patterns`; o `.ignore` da raiz não casa com nenhum deles e nunca chegou aos scanners (fato não registrado na r1). `sdd/tasks/.ignore` está sob `sdd` e entra em `/project`. Opengrep e Bandit falham fechados se omitirem entrada selecionada; gitleaks `dir`, trivy `fs`, grype, syft e yara-x não têm essa verificação. Se algum deles respeitar `.ignore`, deixaria de examinar `/project/sdd/tasks/<ID>/`. Nenhuma configuração de scanner foi alterada; o A/B com e sem o arquivo fica com o mantenedor ([procedimento](RUIDO-BUSCA-20261214/r2/gates/ac07-procedimento.md)).

Baseline e falhas r2 (mesmos comandos da r1, depois do ajuste):

| Check | Baseline ([r1](RUIDO-BUSCA-20261214/final/)) | Final r2 ([r2](RUIDO-BUSCA-20261214/r2/final/)) | Introduzida por esta revisão |
|---|---|---|---|
| `validate.py --root . --structure-only` | exit 0 | exit 0 | nenhuma |
| `run-tests.py --group fast --only governance --only sdd` | exit 1: as 3 falhas preexistentes de `test_real_task_record_passes`, 208 testes | exit 1: as mesmas 3, 208 testes | nenhuma |
| `unittest discover -s scripts/tests` | exit 1: `test_manifest_hashes_match_current_rust_bytes`, 180 testes | exit 1: a mesma, 180 testes | nenhuma |

Limitações vigentes (r2):

- Busca iniciada dentro de um diretório de evidência (`sdd/tasks/<ID>/…`) mostra o conteúdo dele. É escolha explícita, equivalente à recuperação por caminho.
- Busca iniciada em `scripts/`, `scripts/config/` ou `scripts/config/native/` mostra os dois dados de scanners (mesmo mecanismo; na fixture, visíveis nessas três e ocultos em `scripts/config/native/gitleaks/`). Fora das três raízes do pedido. Corrigir exigiria `.ignore` em diretório de configuração dos gates ou padrões por nome-base (cenários rejeitados, seção 3).
- Um filho novo em `sdd/tasks/SDD-PROPORCIONAL-20261210/` aparece nas buscas até ser acrescentado ao `sdd/tasks/.ignore`.
- Seguem válidas as demais limitações da r1 (stdin sem terminal, ferramentas fora da crate `ignore`, classificação do perfil rápido). O comportamento foi observado só no ripgrep 14.1.1; uma versão que corrija o casamento de `.ignore` pai não muda o resultado do layout r2, porque ele não depende de padrões do pai para `sdd/` e `sdd/tasks/`.

Incidente r2 (POL-11): para localizar `run-tests.py`, o executor rodou `find . -name run-tests.py -not -path './tools/auditor/*' -not -path './.claude/*' -not -path './.aws/*' …` a partir da raiz. `-not -path` filtra a saída, mas não poda a travessia: o `find` avaliou nomes de entradas de `tools/auditor`, `.aws` e `.claude`. A saída mostrou só caminhos de `tools/governance/` e `.local/`; nenhum nome das áreas vedadas chegou à sessão e nenhum conteúdo foi lido. O caminho já estava documentado na r1 (`tools/governance/scripts/run-tests.py`). Nenhuma busca global foi repetida.

Falhas e tentativas abandonadas (r2):

- Primeira versão de `sdd/tasks/.ignore` com `/SDD-PROPORCIONAL-20261210/*` e reinclusões: a fixture r2 falhou em "busca iniciada no diretório da moratória oculta a pré-imagem" → `rg --debug` revelou o mecanismo → exclusão nominal (mutante j preserva a versão descartada).
- Comentário inicial do `.ignore` da raiz dizia que os padrões dos scanners valiam "em `scripts/config/native/` ou abaixo"; a sonda contradisse → corrigido antes de qualquer medição.
- Primeira rodada dos mutantes com caminhos relativos: o script muda de diretório, então todos, inclusive o original, deram 169 falhas → refeita com caminhos absolutos ([resultado](RUIDO-BUSCA-20261214/r2/mutantes/resultado.txt)).

### Limitações observadas na r1 (obsoletas)

Motivo: a r2 observou que a busca iniciada em `sdd/tasks` também não aplicava corretamente o `.ignore` da raiz (pré-imagens ocultas, `metrics.json` visível), e a autorização r2 permitiu o `.ignore` aninhado.

- O ripgrep 14.1.1 não aplica padrões com barra de `.ignore` de diretório pai quando a busca é enraizada em subcaminho intermediário: `rg … sdd` continua vendo evidências; `rg … sdd/tasks` e a raiz (sem caminho, `.`, absoluto) aplicam. O mesmo efeito vale para a reinclusão `!/sdd/tasks/**/*.log` do `.gitignore`. Corrigir exigiria `.ignore` aninhado em `sdd/tasks/`, fora da autorização.

### Medição da r1 (obsoletas)

Motivo: substituída pela medição r2 do estado atual. O conjunto excluído é idêntico; as diferenças estão só no registro desta task e nos dois `.ignore` ([diferenças](RUIDO-BUSCA-20261214/r2/medicao/diff-r1-r2.txt)).

Superfície visível (mesmo snapshot, busca pela raiz; sem = `--no-ignore-dot`; texto = arquivos que o ripgrep pesquisa; FACT, medido):

| Modo | Métrica | Antes | Depois | Redução |
|---|---|---:|---:|---:|
| padrão | arquivos | 11.274 | 702 | 93,77% |
| padrão | bytes de todos os arquivos | 641.892.057 | 16.937.834 | 97,36% |
| padrão | arquivos de texto | 8.857 | 576 | 93,50% |
| padrão | bytes de texto | 390.574.726 | 9.252.611 | 97,63% |
| padrão | linhas de texto | 3.551.194 | 183.301 | 94,84% |
| `--hidden` | arquivos | 11.482 | 910 | 92,07% |
| `--hidden` | bytes de todos os arquivos | 642.592.018 | 17.637.795 | 97,26% |
| `--hidden` | arquivos de texto | 9.065 | 784 | 91,35% |
| `--hidden` | bytes de texto | 391.274.687 | 9.952.572 | 97,46% |
| `--hidden` | linhas de texto | 3.558.623 | 190.730 | 94,64% |

## 8. Validação

| Input | Caminho ou saída | Papel | SHA-256 |
|---|---|---|---|
| I-01 | `.ignore` | material | `e5d56382bcbb27056d54f72538fe227c9df99c828185bcd4031eed8e81ceef8f` |
| I-02 | `sdd/tasks/RUIDO-BUSCA-20261214/execucao/medicao/files-hidden-sem.txt` | material | `462e8574aa017ff2bfdb7da9c156a17385306ee30bcd1f343e7726b8bb246314` |
| I-03 | `sdd/tasks/RUIDO-BUSCA-20261214/execucao/medicao/files-hidden-com.txt` | material | `c212953e400e6eef08a8a70dc8ac9c13b814abf753363b684a2c4a5f24a8b88d` |
| I-04 | `sdd/tasks/RUIDO-BUSCA-20261214/execucao/medicao/excl-hidden.txt` | material | `4ae7856b489aaa561fdc8a5120f329c78f1b1edd75e2ca3b7db4863ae50c1f00` |
| I-05 | `sdd/tasks/RUIDO-BUSCA-20261214/execucao/medicao/exp-hidden.txt` | oráculo | `4ae7856b489aaa561fdc8a5120f329c78f1b1edd75e2ca3b7db4863ae50c1f00` |
| I-06 | `sdd/tasks/RUIDO-BUSCA-20261214/execucao/medicao/medicao.tsv` | material | `8ffe2639ebdcaa34ae4bc6f2d82fc78f00d47731cd49b8ac4f94b3bcb9b219e6` |
| I-07 | `sdd/tasks/RUIDO-BUSCA-20261214/execucao/medicao/repeticao.txt` | material | `5793c85d01ae0d95234e12c7810427a6dd5f02f8a5e6b1faaad892df6f1030da` |
| I-08 | `sdd/tasks/RUIDO-BUSCA-20261214/execucao/medicao/preservacao.txt` | material | `a397c48b764f8aa975f87bc0866ff0c20fbec677f28752007f52ae38ff966d52` |
| I-09 | `sdd/tasks/RUIDO-BUSCA-20261214/execucao/fixture/fixture-test.sh.txt` | oráculo | `26461e260619811009ed6efcfbee7e3c89f40b1e0133335b3263f1b9c1533083` |
| I-10 | `sdd/tasks/RUIDO-BUSCA-20261214/execucao/fixture/fixture-test.out` | material | `a2c4d1de2c2d5dd21db509e179b0b3e7c1410456918c03b971abc00c49c09c1b` |
| I-11 | `sdd/tasks/RUIDO-BUSCA-20261214/execucao/mutantes/resultado.txt` | material | `2de4b68c40ba1018c5d992023330391b9f4acd5dbfab154461ed53983bc64e3a` |
| I-12 | `sdd/tasks/RUIDO-BUSCA-20261214/execucao/gates/neutralidade-estatica.txt` | material | `3b0309e8f7c583295b786f7568cb5b918842d3c49647cd062f24378fd98adb01` |
| I-13 | `scripts/config/native/ruff/ruff.toml` | configuração | `32b7ede1863a5fdbe155f0e9bdb8b01650b0fdafe7e8daae2cf0cfa5157a75eb` |
| I-14 | `scripts/lib/registry.sh` | configuração | `fab85b70a907df36edd022896c96543cc99d6f83a53f2dd69cfccc7510c8fd8e` |
| I-15 | `sdd/tasks/RUIDO-BUSCA-20261214/baseline/governance-tests.out` | oráculo | `68ccffd824913ded8c0219441a51a38a4898b14fbe8c4b3625bc8eb6d63bf40d` |
| I-16 | `sdd/tasks/RUIDO-BUSCA-20261214/baseline/scripts-tests.out` | oráculo | `00906ee82960d800279a2149fccd3b62e34d046f42af6a4f78c33ced450a061d` |
| I-17 | `sdd/tasks/RUIDO-BUSCA-20261214/final/governance-tests.out` | material | `b72cf2bd694f439c7f2943f8e4a63a51482746ce437ce3a47ebc5cc1000877f1` |
| I-18 | `sdd/tasks/RUIDO-BUSCA-20261214/final/scripts-tests.out` | material | `8dee485fc9c66ea1b3cb901b8a25a9bb3f17df557eebccb420386a0a44508c00` |
| I-19 | `sdd/tasks/RUIDO-BUSCA-20261214/baseline/protected-before.sha256` | oráculo | `fdc24a14da95a99b0ee3d820d3d2b47f6b4922415cd6ff584dc34e9ca7a0afd7` |
| I-20 | `sdd/tasks/RUIDO-BUSCA-20261214/final/protected-after.check` | material | `1528bd23f845f05111da5e9a637dd8586cefdbdb6bbcd10181ce52bc07928dbf` |
| I-21 | `sdd/tasks/RUIDO-BUSCA-20261214/final/status.diff` | material | `4c43d37ac3c6c9a88fc0366290d00c2776228cb69baf8afacd505faa78de135c` |
| I-22 | `sdd/tasks/.ignore` | material | `0af6e3717f138d4094e079c6643f7fd19efe7efb7a6f1c0d8d3785a3cbc29c1a` |
| I-23 | `sdd/tasks/RUIDO-BUSCA-20261214/r2/reproducao/consistencia.sh.txt` | oráculo | `ab6db92cbb93aaca357c232a26a283d93d34458650344ad9e0cfab17612e4598` |
| I-24 | `sdd/tasks/RUIDO-BUSCA-20261214/r2/reproducao/consistencia-antes.tsv` | material | `d93660e2a3560a87a2b07b298477779067ab8202b00d5f7a6d510e63fca6bbe2` |
| I-25 | `sdd/tasks/RUIDO-BUSCA-20261214/r2/reproducao/consistencia-depois.tsv` | material | `b54ed62421503f94857ed222802c3b14bfd6aaf2ab34223aed043b136d7fcba0` |
| I-26 | `sdd/tasks/RUIDO-BUSCA-20261214/r2/medicao/medicao-r2.sh.txt` | oráculo | `3c45d382a81d129b040fa4abd13f2b89bfb4e45fe08eda3f2f05d6f19309b3f6` |
| I-27 | `sdd/tasks/RUIDO-BUSCA-20261214/r2/medicao/medicao.tsv` | material | `c0e6a9b68f4f55ecf4f7371dff052e3ab47d28dd935c5b04e3a33bdbd1859e74` |
| I-28 | `sdd/tasks/RUIDO-BUSCA-20261214/r2/medicao/repeticao.txt` | material | `ee50312f4c1ff7b3dd4a9e7030ea62df80fd927b01fad97faff3f85e8d2fc458` |
| I-29 | `sdd/tasks/RUIDO-BUSCA-20261214/r2/medicao/preservacao.txt` | material | `bf77041902cc63f185a5102f82703a4872361607c2040d3517a6d135edda86b9` |
| I-30 | `sdd/tasks/RUIDO-BUSCA-20261214/r2/medicao/diff-r1-r2.txt` | material | `17a166c35b2d02ec7e38ad7d784e9dce80975c33fe1116249b7aee82577303da` |
| I-31 | `sdd/tasks/RUIDO-BUSCA-20261214/r2/medicao/listas.sha256` | material | `322cfa3bef4c7b146383e4a5575a6657f166acfcbcb561cd0c323bf3f2b9ba96` |
| I-32 | `sdd/tasks/RUIDO-BUSCA-20261214/r2/fixture/fixture-test-r2.sh.txt` | oráculo | `d31c35fdd5acc10a020e7b403920c6d7eb9d65dec70f370b9dd547af03466849` |
| I-33 | `sdd/tasks/RUIDO-BUSCA-20261214/r2/fixture/fixture-test-r2.out` | material | `54bcc380537c0ada67b03ec92987757c5efe6a273db3f01d5f3ceb1e1ccd8884` |
| I-34 | `sdd/tasks/RUIDO-BUSCA-20261214/r2/mutantes/resultado.txt` | material | `3b2dffbe91e294389144d567d0fa2fb66e71ecc2c3e2f698d9f5cfeaf15052cb` |
| I-35 | `sdd/tasks/RUIDO-BUSCA-20261214/r2/gates/neutralidade-r2.txt` | material | `2d914c1c8d738c13d50f50e7a12e8f12f45009319560cec736e9ccb81119b064` |
| I-36 | `sdd/tasks/RUIDO-BUSCA-20261214/r2/gates/ac07-procedimento.md` | oráculo | `a9d71709fb7079cb3d43c458a8d47970a2e9fe8daa40778ae71a3d9c601e0abe` |
| I-37 | `scripts/lib/files.sh` | configuração | `02667e1b18d67e2a36559aeda83ffdd8665f7a036b3dc9a191faa4d53ace7f3d` |
| I-38 | `scripts/config/automation.json` | configuração | `88cc7a5258346b2d2ade238a99a1543bcb4edeb80d297bafb66eb7a6155cbae8` |
| I-39 | `sdd/tasks/RUIDO-BUSCA-20261214/r2/final/governance-tests.out` | material | `81b28b8c9057aaf73d17c90d51c3b689e9faed616ee7352eb7f87826ea46047a` |
| I-40 | `sdd/tasks/RUIDO-BUSCA-20261214/r2/final/scripts-tests.out` | material | `97b8817168b1f740818b0607cd9339fd0532cc5ea6b13b155c7d316eecfbc057` |
| I-41 | `sdd/tasks/RUIDO-BUSCA-20261214/r2/final/protected-after.check` | material | `21f3b579c20e9d5b702277a251f3313489ab63bbd35dcdb963ff09b1761a2836` |
| I-42 | `sdd/tasks/RUIDO-BUSCA-20261214/r2/final/status.diff` | material | `15aed3e77887948f335c61b3d5eaa3612258284dbafcefac25587c571b88941f` |
| I-43 | `sdd/tasks/RUIDO-BUSCA-20261214/r2/gates/ignore-natureza-r2.txt` | material | `6c55db65674cfc83a682af6fae4c4de95e6015051bf0e6bad0b5bfd69f8dd70b` |
| I-44 | `sdd/tasks/RUIDO-BUSCA-20261214/r2/baseline/ignore-r1.txt` | oráculo | `6856ae24db9832c1ff98a64872de8693070a89629654d1bd253956f4cfcc4a32` |

| AC | Critério (SHA-256) | Método executado | Inputs | Resultado observado | Estado |
|---|---|---|---|---|---|
| AC-01 | `507a39612174179150abaceff502ae8c8869af7992a83821119457e4c0e1cf9f` | nenhum — observação independente ausente | I-01, I-04, I-22, I-26, I-30, I-31 | não observado nesta onda | UNVERIFIED |
| AC-02 | `eddc91f4917c40102a1b5ddf369c21839878acf2bde2ad3c0cbb58fd2d66320f` | nenhum — observação independente ausente | I-01, I-22, I-26, I-27, I-28 | não observado nesta onda | UNVERIFIED |
| AC-03 | `177a0075b2d0beaaa870bdce537748612a74a2c2887d7103df80dc92d72af77e` | nenhum — observação independente ausente | I-01, I-22, I-29 | não observado nesta onda | UNVERIFIED |
| AC-04 | `f8bc7ea057d7648feda41da0dbddf77c0a60db0598b7d13b79956548d70089ef` | nenhum — observação independente ausente | I-01, I-22, I-32, I-33 | não observado nesta onda | UNVERIFIED |
| AC-05 | `820dc85f14422c3b06aac6598a6a41f0297429902d4d48b42842ecc64dabc776` | nenhum — observação independente ausente | I-01, I-22, I-32, I-34, I-44 | não observado nesta onda | UNVERIFIED |
| AC-06 | `debeaa1b477683132c10a358c97ab9a74b8ebc770f0a52d005ffbee8bf7599d6` | nenhum — observação independente ausente | I-01, I-22, I-12, I-13, I-14, I-15, I-16, I-17, I-18, I-35, I-39, I-40 | não observado nesta onda | UNVERIFIED |
| AC-07 | `ff0914d45d0c82cc965faff5fccf09cd9aafd2d59639eb838b0808135904b036` | nenhum — scanners de contêiner reservados ao mantenedor | I-22, I-14, I-36, I-37, I-38 | não observado nesta onda | UNVERIFIED |
| AC-08 | `56aff5331cc7871c687636f5b6454ed2014b1e90be5e9dfb05709d843ec2f9b9` | nenhum — observação independente ausente | I-19, I-20, I-21, I-41, I-42 | não observado nesta onda | UNVERIFIED |
| AC-09 | `662aa2a2e745a863153ec9763f2ca27d792657b3f959e6dd9d7d3e3e70040bc8` | nenhum — observação independente ausente | I-01, I-22, I-43 | não observado nesta onda | UNVERIFIED |
| AC-10 | `ade264ad806588160e153dfe08db9ae3b1e11bf0f6c032b0201983938e09c91e` | nenhum — observação independente ausente | I-01, I-22, I-23, I-24, I-25 | não observado nesta onda | UNVERIFIED |

Contexto do validador: nenhuma rodada. O verificador do contrato vigente (Codex, contexto novo, papel verificador da pré-imagem do workflow) não foi acionado nesta onda por decisão do mantenedor. Os testes da seção 7 são da execução e não substituem a observação independente; nenhum AC é aprovado por eles.

Cobertura do pedido e pendências: observação ausente. Mapa preliminar da execução, não parecer: padrões e justificativas → AC-01, AC-09 e tabela da seção 7; arquivos e volume antes/depois e redução → AC-02; preservação de fontes, specs, contratos, skills e instruções → AC-03; recuperação explícita → AC-04; ferramentas existentes sem script permanente → fixture e medição arquivadas como texto de evidência; tokens não confundidos com superfície → AC-02 (indisponível); áreas vedadas não acessadas → seção 6 e AC-08; gates → AC-06, AC-07; preservação de etapas 02/03 e `.gitignore` → AC-08. Revisão r2: reprodução e correção da busca em subdiretórios → AC-10 (antes/depois), AC-04 e AC-05 (mutante b = defeito reportado); consistência na raiz, em `sdd/` e em `sdd/tasks/` → AC-10, AC-04; visibilidade de normas, registros, pré-imagens, specs e skills → AC-03, AC-04, AC-10; sem duplicação → D-07 e mutante c; cobertura dos scanners → AC-06, AC-07 (procedimento); `.ignore` sem papel de controle de acesso → AC-09; medições e testes refeitos → AC-01, AC-02, AC-03, AC-06; POL-11 → seção 6 (incidente registrado) e AC-08.

## 9. Fechamento

- Documentação: os próprios `.ignore` (raiz e `sdd/tasks/`, r2) documentam natureza, escopo, alcance e recuperação explícita; `docs/development/local-artifacts.md` não foi alterado (fora da autorização) — atualização diferida abaixo.
- `sdd/project.md`: sem mudança — vedado pelo pedido. Atualizações diferidas, a aplicar somente com autorização: (1) na tabela de escopo, a linha 2026-12-14 RUIDO-BUSCA-20261214, "`.ignore` na raiz para reduzir a superfície de busca ordinária (O-8)", exclusões "conteúdo vedado pela POL-11, `.gitignore`, gates, AGENTS/constituição/workflow/project, Codex, Docker, stage/commit, downloads"; (2) em Stack e organização, registrar que `sdd/tasks/.ignore` oculta evidências de `sdd/tasks/<ID>/` (exceto pré-imagens e baseline da moratória) e o `.ignore` da raiz, dois dados de scanners, das buscas ordinárias; não são controle de acesso e são contornados por `rg --no-ignore-dot` (texto revisado na r2). Também diferida: menção em `docs/development/local-artifacts.md`.
- Inputs da seção 8 alterados no fechamento: nenhum. Na r2, I-01 (`.ignore`) mudou por decisão D-07 e teve o hash recalculado; os demais inputs da r1 estão inalterados.
- Checks de governança: `validate.py --root . --task RUIDO-BUSCA-20261214 --matrix` exit 0; `sddtask.py evidence --task RUIDO-BUSCA-20261214 --write` e `--check`, resultado no fim desta linha; `run-tests.py --group fast --only governance --only sdd` repetido após a última edição do registro ([saída](RUIDO-BUSCA-20261214/final/governance-tests-pos-registro.out)); status Git recapturado ao final ([status](RUIDO-BUSCA-20261214/final/status-final.txt)); `--require-all` não aplicável enquanto os ACs estiverem UNVERIFIED. Alcance dos comandos de governança conferido na VALIDADOR-PACOTE-20261214 e reutilizado; comandos globais `validate.py --root .` e `run-tests.py` sem `--group fast` não executados; o perfil `quick` não foi executado (seleciona `application` pela base suja preexistente e pelo `.ignore` não mapeado). `evidence --write` e `--check`: exit 0, 0 problema em 30 verificações.
- Checks de governança (r2): `validate.py --root . --task RUIDO-BUSCA-20261214 --matrix`, `sddtask.py evidence --write` e `--check` e `run-tests.py --group fast --only governance --only sdd` repetidos após a última edição do registro, com o resultado na linha seguinte; status Git recapturado ao final ([status](RUIDO-BUSCA-20261214/r2/final/status-final.txt)); `--require-all` não aplicável (ACs UNVERIFIED); perfil `quick` não executado (mesmo motivo da r1).
  Resultado r2: `--matrix` exit 0 (após reorganizar T-07…T-13, porque a primeira versão citava duas decisões por item); `evidence --write` e `--check` exit 0, 0 problema em 54 verificações; `--structure-only` exit 0; `run-tests.py` exit 1 só com as 3 falhas preexistentes, e este registro passa em `test_real_task_record_passes` ([saída](RUIDO-BUSCA-20261214/r2/final/governance-tests-pos-registro.out)); status final sem linha fora de `sdd/tasks/.ignore` e `sdd/tasks/RUIDO-BUSCA-20261214/r2/`; 142/142 protegidos OK. Depois desses checks, só esta linha de resultado foi acrescentada.
- Pendências:
  - Verificação independente (AC-01…AC-09) → verificador Codex não acionado nesta onda → retomada: o mantenedor aciona o verificador com pacote do papel verificador sobre `.ignore` e as evidências desta task.
  - AC-07 (scanners de contêiner) → Docker/toolbox reservado ao mantenedor. Na r2 o risco ficou concreto: `sdd/tasks/.ignore` entra em `/project` (o da raiz não) e, se gitleaks `dir`, trivy, grype, syft ou yara-x respeitarem `.ignore`, deixariam de examinar as evidências → retomada: o mantenedor executa o [procedimento A/B](RUIDO-BUSCA-20261214/r2/gates/ac07-procedimento.md) antes de aceite ou commit; havendo diferença, decide entre remover `sdd/tasks/.ignore` (volta ao layout r1) ou abrir task de gate para excluir `.ignore` do snapshot.
  - Comportamento nas ferramentas reais dos agentes → observado só o ripgrep embutido no Claude Code; a busca do Codex CLI não foi observada (Codex vedado nesta onda) → retomada: protocolo de descoberta da etapa 07 ou sessão Codex autorizada, registrando versão do ripgrep usado.
  - Buscas iniciadas em `scripts/`, `scripts/config/` ou `scripts/config/native/` mostram os dois dados de scanners (limitação residual da r2; a busca em `sdd` e `sdd/tasks` foi corrigida) → exigiria `.ignore` em diretório de gates ou padrões por nome-base → retomada: decisão do mantenedor, se o ruído for relevante.
  - Filho novo em `sdd/tasks/SDD-PROPORCIONAL-20261210/` → aparece nas buscas até ser listado em `sdd/tasks/.ignore` → retomada: quem criar o arquivo acrescenta o padrão nominal.
  - Incidente POL-11 da r2 (`find` sem `-prune`, seção 7) → registrado para o mantenedor → retomada: decisão do mantenedor sobre reporte ao auditor.
  - Economia de tokens → não medida → retomada: A/B da etapa 17 com a telemetria da etapa 03, após aceite.
  - Auditoria independente → conflito de independência (Claude executor e auditor designado) → retomada: designação formal pelo mantenedor (POL-11).
  - `sdd/project.md` e `docs/development/local-artifacts.md` → fora das autorizações → retomada: autorização de escrita específica.
- Estado final: incompleta
