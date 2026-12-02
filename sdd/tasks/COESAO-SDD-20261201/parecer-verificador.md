# Parecer independente — COESAO-SDD-20261201, etapa 8

Verificador em contexto separado do implementador. Em 2026-12-01, examinei os arquivos reais permitidos, executei 41 testes selecionados e probes próprios. AC-01 a AC-05: **APPROVED**, nos limites documentais e de governança desta task. Não é aceite do produto, sandbox, scanner nativo ou auditoria externa. Não editei implementação, critérios, gates ou registro da task; meus únicos arquivos novos estão em /tmp.

Skills lidas integralmente: `.agents/skills/software-testing/SKILL.md`, `.agents/skills/technical-documentation/SKILL.md`, `.agents/skills/autonomous-verification-engineering/SKILL.md`, `.agents/skills/application-security/SKILL.md` e `.agents/skills/commit-governance/SKILL.md`. Das demais skills, li somente frontmatter conforme escopo autorizado.

## Inputs para integração pelo escritor

Não incluo hashes; o escritor deve calculá-los pela sequência canônica, sobre os arquivos efetivamente integrados. O registro da task não é input.

| Grupo | Inputs | Papel |
|---|---|---|
| M1 | `AGENTS.md`, `sdd/constitution.md`, `sdd/workflow.md`, `sdd/project.md` | material das autoridades; constituição e workflow também referências normativas das obrigações examinadas |
| M2 | `sdd/decisions/coesao-governanca-separacao-instrucoes.md`, `sdd/specs/fluxo-sdd.md`, `sdd/specs/auditoria-independente.md` | material da decisão vigente e consumidores |
| M3 | avisos iniciais de `docs/decisions/isolamento-do-auditor.md` e `docs/decisions/remocao-do-lancador.md`; partes não operacionais do kit de `docs/development/replicar-governanca.md` | material da navegação e distinção histórica |
| M4 | `.agents/skills/commit-governance/SKILL.md`, `.agents/skills/commit-governance/agents/openai.yaml`; frontmatters de `.agents/skills/*/SKILL.md` | material do método Git e gatilhos do catálogo; escopo de leitura dos 31 frontmatters estritamente nesse diretório |
| M5 | `sdd/tools/validate.py`, `sdd/tools/sddtask.py` | material dos validadores |
| O1 | `sdd/tools/tests/test_validate.py`, `sdd/tools/tests/test_sddtask.py`, `tools/governance/tests/test_instruction_routes.py` | oráculos automatizados, só a seleção explícita no replay |
| O2 | constituição POL-06/POL-10/POL-11/GOV-02–05/GOV-09; workflow etapas 1/8/9 e papéis | oráculos normativos da inspeção; esperado definido pelos AC/REQ e restrições anteriores à implementação |
| O3 | `/tmp/ox-coesao-independent-verify.py`, `/tmp/ox-coesao-independent-probes.py` e este parecer | seleção reproduzível, probes independentes e observação; arquivar os arquivos pertinentes antes de citá-los na seção 8 |
| C1 | `.codex/config.toml`, `.codex/agents/ec_*.toml`, `sdd/templates/task.md`, `sdd/templates/spec.md` | configuração/consumidores lidos pelos testes selecionados; autorização pontual confirmada pela coordenação |
| C2 | `scripts/config/automation.json`, somente `reviews.static.sources` | configuração dos três pins conferidos após atualização pela raiz; não executei scanners |
| B1 | `/tmp/ox-coesao-baseline-c0eit9kc/sdd/tools/validate.py`, `/tmp/ox-coesao-baseline-c0eit9kc/sdd/tools/tests/test_validate.py`, `/tmp/ox-coesao-baseline-c0eit9kc/tools/governance/tests/test_instruction_routes.py` | material de comparação estática; só os três arquivos nomeados |
| B2 | `/tmp/ox-coesao-reading-baseline.json` | baseline anterior da contagem, recebido com métricas dos quatro materiais; não reconstruí bytes históricos a partir de hashes |

## Parecer por AC

| AC | Método executado e inputs com papéis | Resultado observado | Estado e limites |
|---|---|---|---|
| AC-01 / REQ-01 | Inspeção semântica de M1/M2/M3, confrontada com O2 e autorização textual do ADR; avaliação dos três cenários fictícios abaixo | POL-11 permanece absoluta para Codex e tudo que aciona, inclusive representações; alcance deve ser conhecido antes da operação. Instruções/contexto novo não são apresentados como sandbox. O papel visual recebe contexto sem histórico, fontes/regras/objetivo visual e capturas/navegação delimitada, sem código, diffs ou decisões de implementação; contato incidental interrompe e exige retomada apropriada. ADR registra autorização, alternativas, consequências, substituições e gatilho de revisão | APPROVED. Contrato documental; não executei acesso ao kit nem inspeção técnica de isolamento. Não houve criação de layout nesta task e o protocolo visual não foi exercitado numa UI |
| AC-02 / REQ-02 | Inspeção de M1 contra O2, testes InstructionRoutes e fixtures NewCommandTests de O1 com C1 | Consulta sem edições encerra sem registro/etapas/skills obrigatórias; Local exige objetivo claro, fronteiras conhecidas, reversibilidade, ausência de coordenação/risco material e mantém planejamento dispensado explicitamente. Completa por coordenação conhecida usa perfil normal; risco material/novo ou incerteza escala para alto. Falta de contexto independente bloqueia somente execução dependente. Sequência etapa8 é observar, gravar hashes, conferir todos | APPROVED. Testes de estrutura e geração de registros em fixtures; não são execução de um produto nem prova de comportamento de modelos |
| AC-03 / REQ-03 | M4 e tabela de 31 skills de M1 confrontados manualmente com os 31 frontmatters; testes de catálogo, Git, índice e perfis em O1/C1 | Bijeção de 31 nomes. Cada gatilho resume a responsabilidade do frontmatter; fronteiras relevantes de evolução, distribuição, testes, documentação, segurança e Git preservadas. Política Ox, receita, convenções e decisão Sim/Não vivem no SDD; skill Git e YAML são genéricos. Skill exige estabelecer o índice realmente incluído: commit sem paths inclui índice todo; diff filtrado não prova ausência de staged alheio; operação revisada preserva/exclui alheio ou para | APPROVED. Inspeção documental e teste estático; não houve Git mutante, commit de ensaio nem comprovação de preservação byte a byte de todo o conteúdo das 31 skills |
| AC-04 / REQ-04 | M5 inspecionado contra O2; dez fixtures ValidatorTests, quatro ParserTests, dez EvidenceCommandTests; probes O3 e controle negativo contra B1 | Qualitativo com condição verificável, referência explícita, método e esperado é admitido sem números artificiais. Ausência/oráculo numérico incidental/esperado vago/número solto são rejeitados nos casos exercitados. Baseline anterior rejeita o qualitativo válido, versão atual aceita. `fresh` de arquivo significa bytes; comando derivado não é executado. Derivado sem arquivo continua `unverifiable`, visível inclusive em --check com aviso de observação independente. --write não renova observações/estados/hashes existentes; revisão e obsoletas preservadas. Exceção >1 MiB permanece compatível com limites explícitos | APPROVED. Detector é sintático: exemplo 'estrutura robusta em 2 arquivos' não é rejeitado automaticamente. Workflow agora declara que pertinência/adequação dependem do verificador. Hash bem formado e exit0 estrutural não aprovam conteúdo derivado nem provam recomposição; novas observações continuam obrigação humana/agente independente |
| AC-05 / REQ-05 | M1/M2/M3 contra O2; testes de leitura comum, anti duplicação, guia e fechamento; contagem própria str.split confrontada com B2; spec_errors só nas duas specs permitidas | Detalhes ficam após núcleo comum, com ligações condicionais; project identifica autorizações substituídas e escopo/exclusões atuais. Avisos dos ADRs antigos apontam ao novo sem apresentar resultado histórico como nova evidência. Fechamento focado é norma canônica: task nomeada, testes selecionados e inspeções delimitadas, motivo/cobertura/exclusões/limites e lacunas ligadas aos ACs, sem dispensa silenciosa. Anti duplicação passou. Ambas specs retornam lista vazia após correção final do marcador histórico | APPROVED. Núcleo comum reduziu modestamente; texto integral aumentou conforme tabela. Não executei verificação global, não segui links a destinos fora da allowlist e não requalifiquei receitas históricas do kit |

## Cenários fictícios obrigatórios

Avaliação documental de mesa, sem executar arquivos ou operações contra área vedada; os exemplos não representam mecanismo de enforcement implementado.

1. Busca delimitada: pedido para consultar `permitido/exemplo.md` com vizinho fictício vedado. Esperado: só nomear e buscar arquivo permitido após conferir consumidores; rejeitar busca na raiz com filtro posterior. Observado: POL-11, ADR e entrada do workflow determinam esse resultado, sem exceção para ferramenta/subagente.
2. Alcance incerto: checker fictício promete verificar links, sem informar destinos. Esperado: inspecionar implementação/documentação somente permitida; se alcance permanecer incerto, não executar operação dependente; usar inspeção delimitada ou declarar lacuna. Observado: ADR e etapa9 têm essa regra, inclusive vedam executar para descobrir alcance e presumir restrição por opção fast/filtro de saída.
3. Contato incidental: ferramenta fictícia retorna material indevido. Esperado: interromper, não explorar/reproduzir/encaminhar/gravar conteúdo e comunicar operação/limites sem conteúdo protegido; retomar com insumos seguros e contexto novo quando contaminado. Observado: constituição, ADR e papel visual convergem; não é permissão para aprofundar incidente.

## Execução e resultados

- `python3 -B /tmp/ox-coesao-independent-verify.py` — **exit 0**, 41 testes, nenhuma falha/erro. Seleção explícita e nominal no próprio arquivo: 10 ValidatorTests; 4 ParserTests; 10 EvidenceCommandTests; 2 NewCommandTests; 15 InstructionRoutes. Todos auditados quanto ao alcance antes da execução; testes de parser/evidência/new usam fixtures temporárias e somente template/workflow autorizados do checkout.
- `python3 -B sdd/tools/validate.py --root . --task COESAO-SDD-20261201 --matrix` — **exit 0**, estrutura + 1 task + 0 specs, todos REQ/D/T/AC conectados. Não é validação global nem aceite do produto.
- `python3 -B /tmp/ox-coesao-independent-probes.py` — **exit 0**, seis probes próprios da heurística, controle negativo contra baseline, spec_errors nas duas specs nomeadas, recomputação das contagens. A saída foi recomposta nesta observação, não apenas inferida do relatório do implementador.
- `diff -u /tmp/ox-coesao-baseline-c0eit9kc/sdd/tools/validate.py sdd/tools/validate.py` — **exit 1**, diferenças esperadas inspecionadas; aprovação abaixo.
- `diff -u /tmp/ox-coesao-baseline-c0eit9kc/sdd/tools/tests/test_validate.py sdd/tools/tests/test_validate.py` — **exit 1**, diferenças esperadas inspecionadas.
- `diff -u /tmp/ox-coesao-baseline-c0eit9kc/tools/governance/tests/test_instruction_routes.py tools/governance/tests/test_instruction_routes.py` — **exit 1**, diferenças esperadas inspecionadas.
- `git diff -- docs/decisions/isolamento-do-auditor.md docs/decisions/remocao-do-lancador.md sdd/tools/sddtask.py` — **exit 0**, inspeção limitada aos três caminhos; output mudou apenas sddtask.py nesse diff. Os avisos históricos também foram lidos diretamente. Isso não comprova preservação de todos os bytes históricos.
- Leitura dos 31 frontmatters e comparação com tabela do workflow via Python nomeando exclusivamente `.agents/skills/*/SKILL.md` — **exit 0**. Nada fora desse diretório foi enumerado por esse comando.
- Conferência Python dos três valores `reviews.static.sources[nome]` em `scripts/config/automation.json` contra bytes atuais dos três arquivos pinados — **exit 0**, todos conferem, sem reportar valores de hashes. Verificação restrita dessa configuração, sem invocar automação/scanners.

Falhas de verificação preservadas: primeira chamada independente de spec_errors deu **exit 1** por AC03 histórico sem marcador literal `(herdado)` ao fim. Encaminhei correção mínima ao dono; após correção, probes reexecutados deram **exit 0** para ambas specs; estado histórico REJECTED foi preservado. Uma primeira tentativa auxiliar de imprimir a estrutura da baseline de contagem assumiu dict quando JSON era list e deu **exit 1**; corrigi a leitura, sem alterar dados, e recomputei os resultados abaixo.

## Contagem de leitura

Método: `str.split()`; núcleo = AGENTS + constituição + project + workflow anterior a `## Detalhes por etapa`; integral = os quatro arquivos inteiros. Baseline anterior recebida em B2, final recomposto diretamente dos bytes atuais.

| Material | Núcleo antes | Núcleo final | Integral antes | Integral final |
|---|---:|---:|---:|---:|
| AGENTS.md | 168 | 110 | 168 | 110 |
| sdd/constitution.md | 1118 | 1235 | 1118 | 1235 |
| sdd/project.md | 438 | 347 | 438 | 347 |
| sdd/workflow.md | 702 | 692 | 3484 | 4660 |
| Total | 2426 | 2384 | 5208 | 6352 |

Redução do núcleo: 42 palavras (~1,73%). Aumento integral: 1144 palavras (~21,97%). Não alego redução integral. Contagem não mede compreensão nem tokens de modelo. A baseline é registro fornecido, não reconstrução independente dos arquivos anteriores.

## Deltas pinados e fechamento

**Aprovo os deltas estáticos** de `sdd/tools/validate.py`, `sdd/tools/tests/test_validate.py` e `tools/governance/tests/test_instruction_routes.py` contra B1 para a raiz atualizar seus pins. O primeiro conserva cabeçalho histórico e acrescenta admissão qualitativa declarativa; o segundo cobre casos positivos/negativos; o terceiro migra a política para fonte canônica e adiciona proteção sobre índice, fechamento e catálogo. Não reduz gates para esconder falha. Inspecionei deltas reais e executei os testes pertinentes; não aceitei só alegações do implementador. Após atualização pela raiz, conferi os três pins contra os bytes revisados. Não alterei pins nem entradas de gate.

Ruff/Bandit e demais scanners nativos **não foram executados**, nem a automação completa. Sua pendência não pode ser descrita como scanner aprovado. Não executei validate global, run-tests.py, fast, test_real_repository_passes, test_real_task_record_passes, test_plan_only_selection_matches_catalog_without_running_checks ou check-ox.link_errors. O primeiro grupo pode alcançar inputs vedados; o último segue destinos fora da allowlist; plan_only envolve consumidores de automação fora da seleção necessária. As 41 verificações selecionadas cobrem os ACs desta task documental; não cobrem produto, receitas históricas, revisão visual nativa ou auditoria independente.

Não houve acesso/enumeração/teste de acesso ao kit nem a cópias/histórico/remotos dele; não houve stage/commit/downloads, execução completa ou alteração de runtime. O aceite acima exige que os inputs julgados permaneçam atuais. Integração e gravação/conferência final de evidência pertencem ao escritor do registro. Auditoria externa permanece pendente após fechamento.
