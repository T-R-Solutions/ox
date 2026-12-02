# COESAO-SDD-20261201 — Coesão entre AGENTS, SDD e skills

- Data de abertura: 2026-12-01
- Rota: Completa — muda autoridade, escopo de verificação e condições de aceite
- Revisão atual: r1
- Spec(s): `sdd/specs/fluxo-sdd.md`, `sdd/specs/auditoria-independente.md`
- Estado: concluída

## 1. Prompt

Pedido original (literal): "Crie o planejamento e implementação das correções"

### 1 - Objetivos

Aplicar as correções da análise da cadeia AGENTS → SDD → skills e adotar separação por instruções para o auditor e o revisor visual.

### 2 - Requisitos

- Definir autoridade, rotas, seleção de skills e responsabilidades de verificação.
- Centralizar a política de commits no SDD e manter o método Git na skill.
- Ajustar as verificações de critérios e evidência e reduzir repetições nos pontos de entrada.

### 3 - Restrições

- NÃO acessar ou enumerar `tools/auditor` nem suas cópias, inclusive por processos delegados. Usar escopo explícito nas ferramentas.
- NÃO instalar lançador, wrapper, sandbox adicional ou modificar o runtime do Codex.
- Preservar mudanças existentes, registros históricos e as 31 skills.
- Permissões: edições e verificações focadas da governança. Stage, commit, downloads e verificação integral do produto excluídos.

### 4 - Critérios de Aceitação

- AC-01: fronteira do auditor e protocolo visual por instruções | método: confrontar AGENTS, constituição, workflow, estado e decisão | esperado: vedação mantida, limite técnico declarado e parecer visual baseado somente nos insumos autorizados.
- AC-02: autoridade e aplicação dos gates por rota | método: inspecionar fontes e verificar cenários de `Consulta`, `Local` e `Completa` | esperado: cada rota indica registro, papéis e gates aplicáveis.
- AC-03: política de commits e seleção de skills | método: confrontar SDD, skill Git e inventário | esperado: política local no SDD, método reutilizável na skill e 31 entradas com gatilhos alinhados às responsabilidades.
- AC-04: critérios verificáveis e frescor da evidência | método: regressões focadas com regra qualitativa e saída derivada | esperado: inspeção qualitativa admissível e saída não recomposta distinguida de bytes conferidos.
- AC-05: leitura sob demanda e estado vigente | método: comparar entradas e decisões | esperado: detalhes condicionais fora do núcleo comum e autorizações substituídas identificadas.

### 5 - Entrega

- Arquivos/saídas: instruções, decisão do SDD, registro, specs afetadas, verificações focadas e resultados.
- Regra de conclusão: AC-01 a AC-05 em APPROVED ou NOT APPLICABLE, com evidência vigente e seção 9 preenchida.

## 2. Esclarecimentos

Suposição: a solicitação retoma as oito correções da resposta anterior e a orientação expressa de substituir a imposição técnica antiga pela separação por instruções. A vedação ao kit continua obrigatória para todos os envolvidos.

## 3. Especificação

Motivação: conciliar autoridade, implantação e método, preservando a vedação ao auditor e a independência das observações. Atores: mantenedor, coordenação, implementador, verificador, revisor visual e auditor externo.

- REQ-01: adotar separação por instruções para auditor e revisão visual, declarar limite técnico e manter vedação ao kit e acesso indireto.
- REQ-02: distinguir entrada operacional de autoridade normativa; Consulta isenta, Local proporcional e Completa com gates aplicáveis e escalada por risco.
- REQ-03: centralizar política de commits no SDD, método genérico na skill e alinhar os gatilhos das 31 skills.
- REQ-04: admitir inspeção qualitativa com oráculo explícito e distinguir bytes conferidos de saída derivada não recomposta.
- REQ-05: reduzir duplicação, identificar decisões substituídas sem reescrever histórico e definir fechamento focado sem varredura vedada.
- AC-01 → REQ-01
- AC-02 → REQ-02
- AC-03 → REQ-03
- AC-04 → REQ-04
- AC-05 → REQ-05

Cenários rejeitados: busca ampla seguida de exclusão; ferramenta com alcance incerto; exploração ou reprodução após contato incidental; instrução descrita como sandbox; hash não recomposto descrito como observação atual; dispensa silenciosa de gate. Os cenários de acesso usam somente materiais fictícios, sem ensaiar acesso ao kit.

## 4. Plano

| Decisão | REQ | Escolha | Alternativa descartada e motivo |
|---|---|---|---|
| D-01 | REQ-01, REQ-02, REQ-03, REQ-05 | Autoridades e consumidores alinhados por ADR textual; política Git no SDD; fechamento delimitado | Reinstalar isolamento excede pedido; duplicar política conserva deriva |
| D-02 | REQ-02, REQ-03, REQ-04, REQ-05 | Skill Git genérica e ajustes nos validadores existentes com regressões em fixtures | Números artificiais e hashes não recompostos reduzem rigor; novo wrapper amplia escopo |

Skills lidas:

| SKILL.md | Motivo | Contribuição |
|---|---|---|
| `.agents/skills/prompt/SKILL.md` | raiz nas etapas 1–2 e planejador | objetivos, restrições e AC observáveis |
| `.agents/skills/software-architecture/SKILL.md` | planejador | fronteiras de autoridade e decisão |
| `.agents/skills/application-security/SKILL.md` | planejador | acesso indireto e limite das instruções |
| `.agents/skills/technical-documentation/SKILL.md` | planejador | fontes canônicas e consumidores |
| `.agents/skills/design-review/SKILL.md` | planejador | independência do julgamento visual |
| `.agents/skills/software-testing/SKILL.md` | planejador, implementador e verificador | regressões focadas e seleção segura |
| `.agents/skills/autonomous-verification-engineering/SKILL.md` | planejador | evidência vigente e oráculo |
| `.agents/skills/commit-governance/SKILL.md` | planejador | separar método reutilizável de política |

ADR: `sdd/decisions/coesao-governanca-separacao-instrucoes.md`.

## 5. Itens de trabalho

| Item | D | Arquivos (dono) | Depende de | Teste | Pronto quando | Skill |
|---|---|---|---|---|---|---|
| T-01 | D-01 | autoridades: AGENTS.md, sdd/constitution.md, workflow.md, project.md, specs/fluxo-sdd.md, specs/auditoria-independente.md, ADR novo, avisos nos ADRs antigos e docs/development/replicar-governanca.md | — | inspeção AC-01, AC-02, AC-03, AC-05 e cenários fictícios | autoridade, limite e gates sem conflito; histórico preservado | `technical-documentation`, `application-security`, `software-architecture`, `design-review` |
| T-02 | D-02 | validadores: patch da commit-governance, sdd/tools/validate.py, sddtask.py, testes focados sdd/tools/tests e tools/governance/tests; scripts existentes somente se indispensável | contrato T-01 definido; integração após T-01 | regressões AC-02, AC-03, AC-04, AC-05; deltas pinados revistos | 31 skills, critérios observáveis e frescor distinguido; testes aprovados | `software-testing`, `autonomous-verification-engineering`, `technical-documentation` |

Raiz é dona de eventual atualização de `scripts/config/automation.json`, somente após parecer independente sobre os deltas contra `/tmp/ox-coesao-baseline-c0eit9kc`. Orquestrador é único escritor deste registro. Mudanças preexistentes são preservadas.

## 6. Coerência

Matriz (`python3 sdd/tools/validate.py --root . --task COESAO-SDD-20261201 --matrix`): exit 0. A primeira execução deu exit 1 por tratar o nome da rota Completa como adjetivo; nomes de rotas foram formatados como identificadores antes da execução aprovada.

Conflitos com POL/GOV/RQ: exigência histórica de isolamento técnico na POL-11 e no papel visual substituída exclusivamente pelo ADR autorizado, preservando vedação. Nenhuma revisão de produto.

Condição de fechamento fixada antes da execução: AC-01–05 APPROVED/NOT APPLICABLE, matriz e evidência focadas com exit 0, testes explicitamente selecionados com exit 0 e parecer dos deltas pinados antes de repin. Não executar checks globais nem os testes `test_real_repository_passes` e `test_real_task_record_passes`; não seguir links fora dos materiais autorizados. A nova regra normativa deve expressar o fechamento delimitado e seus limites. Auditoria externa permanece pendente.

## 7. Execução

| Item | Arquivos alterados | Teste executado | Exit | Observação |
|---|---|---|---|---|
| T-02 (skill Git) | `.agents/skills/commit-governance/SKILL.md`, `agents/openai.yaml` | dry run do patch e comparação SHA-256 de precondições e destinos, pela raiz | 0 | Aplicação autorizada exit 0; método Git genérico, política transferida ao SDD |
| T-01 | AGENTS, constituição, workflow, project, duas specs, ADR novo, avisos históricos e guia de replicação | `python3 /tmp/ox-coesao-t01-check.py` e asserts delimitados após ajuste | 0 | 20 inspeções diretas; correções de links e limite do detector sintático; revisão independente pendente |
| T-02 (validadores) | `sdd/tools/validate.py`, `sddtask.py`, `tests/test_validate.py`, `tests/test_sddtask.py`, `tools/governance/tests/test_instruction_routes.py` | seleção explícita: 51 fixtures Validator, 37 Parser/Evidence/New e 13 fixtures check_ox | 0 | Sem testes que percorrem registros/repositório reais; três subcasos qualitativos novos rejeitados pela baseline, conforme esperado |
| T-02 (integração) | testes de rotas e fonte canônica | 15 testes estáticos selecionados | 1 | Falhas por texto da rota movido e link duplicado; ajuste de localização retestado exit 0; fonte do link corrigida para reobservação independente |
| T-02 (pins) | contrato estático existente | `PYTHONPATH=scripts/tests python3 -B -m unittest test_backends.Backends.test_static_review_rejects_changed_source_and_policy test_backends.Backends.test_static_review_missing_registry_is_rejected` | 0 | Raiz executou 2 fixtures em raiz sintética; não prova Ruff/Bandit reais; repins aguardam parecer |

Falhas e tentativas abandonadas: aplicação do patch Git no sandbox retornou exit 128 por somente leitura; aplicação posterior autorizada retornou exit 0 e os dois destinos conferiram com os hashes esperados. Complemento do índice Git foi aplicado após dry run e aprovação, exit 0 e bytes conferidos. Primeira gravação do ADR retornou exit 1 pelo diretório ausente; criação apenas de `sdd/decisions` e reaplicação retornaram exit 0. Falhas dos estáticos estão discriminadas acima. Comandos globais foram descartados por alcance proibido antes de execução.

## 8. Validação

| Input | Caminho ou saída | Papel | SHA-256 |
|---|---|---|---|
| I-01 | `AGENTS.md` | material | `cf3585a6fde037cd72e417a3fd262e7dc8ead09b8ea53f96a7a4a2665d857298` |
| I-02 | `sdd/constitution.md` | material | `510ce2575f0096a16afaf9c2b80763cfea837477163ecb0338f3f4affe72a6ea` |
| I-03 | `sdd/workflow.md` | oráculo | `1bcb3c9129a7a63313bf8bce674510dec733a0921630c6ea7bc2cc1bee200b41` |
| I-04 | `sdd/project.md` | material | `d96813c7b8a1e41d3d82615241365521ee7da2827ff4606929beddc306d3e9f4` |
| I-05 | `sdd/decisions/coesao-governanca-separacao-instrucoes.md` | material | `c6d47d7b08a8782afc32c499d807e3878c8c08bce0060609a5540b9c71913211` |
| I-06 | `sdd/specs/fluxo-sdd.md` | material | `fadbf97d164d9f45906d0b1212fc7770900f7ea05c7c69bd61483bb59e5d5218` |
| I-07 | `sdd/specs/auditoria-independente.md` | material | `b046c443b5fd9890dc395aa51f4e5edd89958be96e1770ff4cddf20c56729ad2` |
| I-08 | `docs/decisions/isolamento-do-auditor.md` | material | `2b26ffaf1e31579e41fec3205dd538b620de4b66a2f0955c02dd8354c9e93f4c` |
| I-09 | `docs/decisions/remocao-do-lancador.md` | material | `0e7889291724f13a18c0a679951417f0185cc65444b4fc81438fb5a0b144e52d` |
| I-10 | `docs/development/replicar-governanca.md` | material | `828a0b59407bd2720d337fa59b1207f2a65115c4b6729ff16f5775c0f0296c26` |
| I-11 | `.agents/skills/commit-governance/agents/openai.yaml` | material | `e00c4478b7607c980fdff074a0fe73e9efaa35c355f4b53c8a19199a842a35b3` |
| I-12 | `sdd/tools/validate.py` | material | `a13fdf22acdd990ac21e839059adfc7499b1d6a027c0aab591fbcfda781809ff` |
| I-13 | `sdd/tools/sddtask.py` | material | `f520759afc04624e3e0a144966663e19ff250cb28a90e2eebc55747cf4394565` |
| I-14 | `sdd/tools/tests/test_validate.py` | oráculo | `c8ebb71e08bce67eed5aee7ae2c99923cb7eafeb27527adf267da901ffeca97c` |
| I-15 | `sdd/tools/tests/test_sddtask.py` | oráculo | `918919d1e9fb19dee74b514d9a8c3ad837314031964bbf856aa32f5b9ef50eb8` |
| I-16 | `tools/governance/tests/test_instruction_routes.py` | oráculo | `742e1f09d6580bd1d77da79da5cd7ab69656c4545dce08768470d916c14c2758` |
| I-17 | `sdd/templates/task.md` | configuração | `c44f3062152e9b06c5f5d492013b22bae4a93ebf0e5835e77ff507bffe40367e` |
| I-18 | `sdd/templates/spec.md` | configuração | `98d50dc1a287ca55637d6190e3ff1687f6a1ff9eefe5dc92413a6f4a1497343a` |
| I-19 | `.codex/config.toml` | configuração | `b76702a7f9bb90c45d98bf406b9e4461d51341f3cf79e1364eaebf4d16493bbc` |
| I-20 | `scripts/config/automation.json` | configuração | `8987ec23dac55354fa3340c8319811d03e45241a1278995dcca851544b2003e2` |
| I-21 | `sdd/tasks/COESAO-SDD-20261201/parecer-verificador.md` | material | `e02d66e208276753e6bfecd36fa9f1fdc2c93c9de37e6f2050759cfbbf830f01` |
| I-22 | `sdd/tasks/COESAO-SDD-20261201/leitura-baseline.json` | configuração | `0919d29cda220fda51d6590bd66a8d131fbfe60aa3f909cb78afa00d51a92ef5` |
| I-23 | `sdd/tasks/COESAO-SDD-20261201/selecao-testes-observada.txt` | oráculo | `ac18adb76f0d10301d01deea8e26a08b6cd7f5fd488bb6db7425ddfa3609a8e5` |
| I-24 | `sdd/tasks/COESAO-SDD-20261201/probes-observados.txt` | oráculo | `559cfafa93db6091ba4c2ac9bab6ae6a857c8a2b68391847928c1cfd6549497a` |
| I-25 | `.agents/skills/agent-runtime-engineering/SKILL.md` | material | `5a3509bd323b246e55e197c9b5e12b1c52a0604047b7d9c66deec273d445fa0f` |
| I-26 | `.agents/skills/agent-usage-accounting/SKILL.md` | material | `0ae44003e7679a7c21ea0a865808c8c8121f15fb36bec8d956ec6d05b45f9fd3` |
| I-27 | `.agents/skills/ai-engineering/SKILL.md` | material | `af749b1b5b65d5116c69b637f8d5c6407cec37b3f200a0157566895a11ebf079` |
| I-28 | `.agents/skills/api-testing/SKILL.md` | material | `10007c2c78eb4249ae7c646107b32a21b63b0d7eb1a98860ff420e6d0a33cf5e` |
| I-29 | `.agents/skills/application-security/SKILL.md` | material | `0d992c0538df30bd5e0c6be689990184ec51671225809eac0f01759cc08257c4` |
| I-30 | `.agents/skills/autonomous-verification-engineering/SKILL.md` | material | `5ddf5e56747ec5aa418e1a97ad8f08d61cdb7e26c3a5be4c68cb4bfe1bf38958` |
| I-31 | `.agents/skills/code-context-engineering/SKILL.md` | material | `7c0575374cd0f098bea28943fbbc44e0e4d45fee986b3fbd86241b1a0e4f8885` |
| I-32 | `.agents/skills/code-knowledge-graph-engineering/SKILL.md` | material | `e63d51b399f6ca80c3e9cd39e009512090319bf720c66125e8f857564420aaf2` |
| I-33 | `.agents/skills/commit-governance/SKILL.md` | material | `48372a0738f970bb8028bd4edd59a379aa0dfa3222626832cb701dacaa4bcffb` |
| I-34 | `.agents/skills/database-engineering/SKILL.md` | material | `ccb89f7108fc0167a602d2cf6c4e81d904869155624493ad967f66e8b1c11b26` |
| I-35 | `.agents/skills/design-review/SKILL.md` | material | `048fe288565eb434f3f8f866c08c11ceed6aacc4a908a2661bfa205b0fcd37e4` |
| I-36 | `.agents/skills/design-system/SKILL.md` | material | `a421a2463fb4836c330c6a57aa71bee18d0c9268b9436ae2e65a82c82d234c32` |
| I-37 | `.agents/skills/distributed-systems/SKILL.md` | material | `8b23f56dfa9e47ad13153e4118cc9c0a2433faf0bf27470200a1bf65c5849f16` |
| I-38 | `.agents/skills/domain-modeling/SKILL.md` | material | `abf26d78093f28ec3491415c9eb5cfd8ed1ae878a00513caf0c9a7a461faa87f` |
| I-39 | `.agents/skills/engineering-productivity/SKILL.md` | material | `35dc54ead1b8bd7bcc0fa2dc348aa154cf3d11137bcdf38f972d74441416feac` |
| I-40 | `.agents/skills/iced-engineering/SKILL.md` | material | `3818039d9490dcfc58cedd43bde642a47e352242ef3608971c47fd7544e8d7aa` |
| I-41 | `.agents/skills/observability-and-diagnostics/SKILL.md` | material | `1d8e057e9dbfa7050a8315f35fbca65aa7e86de2678621f8e97fe424956ffc4f` |
| I-42 | `.agents/skills/performance-engineering/SKILL.md` | material | `0ce5d92b46e83f48337d5e8a5ea25dc8769767bafa69611dd508ed22ef76a2c8` |
| I-43 | `.agents/skills/plugin-protocol-engineering/SKILL.md` | material | `c8191a6367a199a7ee0a0dc1f54500d8ac032372ca82017bad7d867723d0b067` |
| I-44 | `.agents/skills/prompt/SKILL.md` | material | `98bb62af25b1e62dda471c3ba032c73f45283af96400404db71224afdb3c05d5` |
| I-45 | `.agents/skills/readme-lifecycle-engineering/SKILL.md` | material | `4a68d48bfa52160ab3cacbe7f04da1d7faadd6c76cde126617cbd945969473c9` |
| I-46 | `.agents/skills/reliability-engineering/SKILL.md` | material | `28651751ea7505bae0bcc67b0fff54b87c062bbe772e500d45d8cca627a67a9d` |
| I-47 | `.agents/skills/rust/SKILL.md` | material | `fd0b2b69930384b7ca9022231756d29b8217ffd5c433da7bdec4beee00dac7f9` |
| I-48 | `.agents/skills/software-architecture/SKILL.md` | material | `739571c2d2d28a4bd8ad389cc30ed59e599f4c8d65068f6d7e86ee0094dcefba` |
| I-49 | `.agents/skills/software-delivery/SKILL.md` | material | `e17bd76d5ac2d37263c965ffcc24435326d9c1108c5710559837acfa753459b0` |
| I-50 | `.agents/skills/software-design/SKILL.md` | material | `4e214fd5dbf141ee437814a5c817b6924a05e8ad75cf6bc208281155204f6143` |
| I-51 | `.agents/skills/software-evolution/SKILL.md` | material | `1052d7fc6465426cecbd080463ea4359c6d9edfb50a84bf8224edc7a38e5b214` |
| I-52 | `.agents/skills/software-testing/SKILL.md` | material | `8394b2af7037522bf2417e1b9f5b714413a1a9cf07408c0dd3af90b128f97577` |
| I-53 | `.agents/skills/technical-documentation/SKILL.md` | material | `f128a9f1c328151c05f6f4364b2de4553dd1eefd24f7028a1057daa17c408483` |
| I-54 | `.agents/skills/tool-output-engineering/SKILL.md` | material | `00c392fac19634a938d9afbca52362dbeb533672c4aa194a038cb68fd9469472` |
| I-55 | `.agents/skills/workspace-integrity-engineering/SKILL.md` | material | `42c9ece69f065461c34c4ddeecd6f69a4da758fbd43c4157504c1d423ab88196` |
| I-56 | `.codex/agents/ec_implementador.toml` | configuração | `8b8030066a71eec824ae7464d7f1d6c50f8d28d56b5de18edfe657a5113f3bc6` |
| I-57 | `.codex/agents/ec_implementador_extra_alto.toml` | configuração | `edb8f267ac433d977d6485358dea5d29f75c97c9cc077ed21ad13bedddba7802` |
| I-58 | `.codex/agents/ec_orquestrador_alta.toml` | configuração | `a9d7d66fc62d1305a9a3618a92272e8c35a8e71066f032589bf8d3ab1da5cf67` |
| I-59 | `.codex/agents/ec_orquestrador_normal.toml` | configuração | `c34fa726f403f162698676d98a7ef97231312a68aa3f065f751c2266e67b0c1c` |
| I-60 | `.codex/agents/ec_planejador.toml` | configuração | `805ab84c82ac4129e9a5ea1bd30265638825acbbdeecbbb379871325e439035f` |
| I-61 | `.codex/agents/ec_verificador.toml` | configuração | `17e05bbce421e0ff089d50cea19065682db8e43e58807d5a9c1216d4bbf32039` |
| I-62 | `sdd/specs/fluxo-sdd.md` | material | `9f4b9ebcfe4cb74abc92c289f38fcfaecaf884f2f8a32a8fc4793f1bfb964876` |
| I-63 | `sdd/specs/auditoria-independente.md` | material | `616ceace96ebd90566dcb6ad1f45f98fc3352be7e6caffb0b1e422a9ff905762` |
| I-64 | `sdd/tasks/COESAO-SDD-20261201/adendo-verificador.md` | material | `2a2284457cb7cceff97670f2eef94a95bc90db1fab8bb5ee75e5fc880ac26edf` |

| AC | Critério (SHA-256) | Método executado | Inputs | Resultado observado | Estado |
|---|---|---|---|---|---|
| AC-01 | `a2ca9ada07bc618af9c0e23aa049f7517f71ef6ec6011473d71a070cb7ae434e` |Inspeção semântica e três cenários fictícios de alcance/contato, pelo verificador independente; reobservação das specs/spec_errors após estados, exit 0 |I-02, I-03, I-05, I-63, I-08, I-09, I-21, I-64 | Vedação integral; instruções sem alegação de sandbox; contexto visual/insumos/parecer delimitados. Somente contrato documental, sem testar acesso ao kit ou revisão de UI. | APPROVED |
| AC-02 | `1cbbde67f3dab6c15278a856f154257257d5a0f2190c1964fc8547bc524cb7de` | Inspeção das rotas, 15 InstructionRoutes e fixtures de geração de registros, exit 0 | I-01, I-02, I-03, I-16, I-15, I-17, I-18, I-19, I-23, I-56, I-57, I-58, I-59, I-60, I-61 | Consulta isenta; Local proporcional; Completa e risco alto explícitos; gates preservados. Testes de estrutura/fixtures, sem afirmar comportamento dos modelos. | APPROVED |
| AC-03 | `96960b9b9fc932dbfd9fc88a91b21a8291af79d06ed3990fe14ee92917430624` | Confronto dos 31 frontmatters e testes estáticos de catálogo/Git/índice, exit 0 | I-03, I-11, I-16, I-23, I-25, I-26, I-27, I-28, I-29, I-30, I-31, I-32, I-33, I-34, I-35, I-36, I-37, I-38, I-39, I-40, I-41, I-42, I-43, I-44, I-45, I-46, I-47, I-48, I-49, I-50, I-51, I-52, I-53, I-54, I-55 | Bijeção 31; gatilhos alinhados; política no SDD, método Git genérico e índice incluído explícito. Sem commit de ensaio. | APPROVED |
| AC-04 | `cd0bafa979a5f45dcc555a677664ceecae7f2a06e1d6a77d85f945c464992a44` | 41 testes selecionados no conjunto, probes independentes e revisão dos deltas; exit 0 | I-03, I-12, I-13, I-14, I-15, I-20, I-23, I-24, I-21 | Qualitativo com oráculo admitido; bytes e derivada não recomposta distinguidos; histórico preservado. Detector sintático não julga pertinência de números; hash/exit estrutural não aprovam conteúdo. Pins conferidos; scanners nativos não executados. | APPROVED |
| AC-05 | `e0d7cb63bafe663b3806854a3d93393bb5ad76a7ae10655135e257587a6bd852` |Inspeção documental, antirrepetição, spec_errors em duas specs e contagem str.split recomposta, exit 0; reobservação das specs/spec_errors após estados, exit 0 |I-01, I-02, I-03, I-04, I-62, I-63, I-08, I-09, I-10, I-16, I-22, I-24, I-21, I-64 | Detalhes condicionais, autorizações substituídas e fechamento delimitado explícitos; specs sem falha. Núcleo 2426→2384 palavras; quatro arquivos integrais 5208→6352. Baseline recebida, sem reconstrução histórica; aumento integral declarado. | APPROVED |

Contexto do validador: `ec_verificador` em contexto novo, sem histórico herdado da implementação. Parecer preservado em `sdd/tasks/COESAO-SDD-20261201/parecer-verificador.md`. Leu integralmente software-testing, technical-documentation, autonomous-verification-engineering, application-security e commit-governance; demais skills somente frontmatter. As tabelas de inputs vinculam bytes integrais; o alcance efetivo observado foi o declarado no parecer (inclusive somente avisos dos ADRs históricos e reviews.static.sources na configuração).

A seleção e os probes foram arquivados sem edição como transcrições textuais dos scripts observados, inclusive caminhos locais da execução; não são novos comandos públicos nem wrappers. Os resultados foram executados pelo verificador, não inferidos de hashes. Contagem prévia é registro fornecido, não reconstrução dos arquivos históricos. Revisão visual de UI: NOT APPLICABLE — nenhum layout foi criado ou alterado. Não foi acessado o kit nem destino dos seus links.

Falhas independentes preservadas: spec_errors inicialmente rejeitou marcador herdado da AC-03; após correção literal, ambas specs passaram. Leitura auxiliar da baseline presumiu dict em vez de list; foi corrigida sem alterar dados.


Reobservação de fechamento: sincronização dos estados nas duas specs invalidou I-06/I-07; `evidence --check --require-all` retornou exit 1 com dois inputs stale. O mesmo verificador reobservou exclusivamente essas specs, executou spec_errors com exit 0 e manteve AC-01/AC-05 APPROVED; novos inputs I-62/I-63 preservam os hashes anteriores.

### Observações anteriores (obsoletas)

Motivo: estados das specs atualizados após o parecer, exigindo reobservação de AC-01/AC-05.

| AC | Critério (SHA-256) | Método executado | Inputs | Resultado observado | Estado |
|---|---|---|---|---|---|
| AC-01 | `a2ca9ada07bc618af9c0e23aa049f7517f71ef6ec6011473d71a070cb7ae434e` | Inspeção semântica e três cenários fictícios de alcance/contato, pelo verificador independente | I-02, I-03, I-05, I-07, I-08, I-09, I-21 | Vedação integral; instruções sem alegação de sandbox; contexto visual/insumos/parecer delimitados. Somente contrato documental, sem testar acesso ao kit ou revisão de UI. | APPROVED |
| AC-05 | `e0d7cb63bafe663b3806854a3d93393bb5ad76a7ae10655135e257587a6bd852` | Inspeção documental, antirrepetição, spec_errors em duas specs e contagem str.split recomposta, exit 0 | I-01, I-02, I-03, I-04, I-06, I-07, I-08, I-09, I-10, I-16, I-22, I-24, I-21 | Detalhes condicionais, autorizações substituídas e fechamento delimitado explícitos; specs sem falha. Núcleo 2426→2384 palavras; quatro arquivos integrais 5208→6352. Baseline recebida, sem reconstrução histórica; aumento integral declarado. | APPROVED |

## 9. Fechamento

- Documentação: AGENTS, constituição, workflow, ADR, duas specs, avisos históricos, guia de replicação e método Git atualizados; parecer e adendo independentes preservados nos artefatos desta task.
- `sdd/project.md`: atualizado com escopo vigente e autorizações substituídas.
- Inputs da seção 8 alterados no fechamento: duas specs; AC-01/AC-05 reobservados conforme adendo. Demais inputs sem alteração.
- Checks de governança: matriz focada e `evidence --write`/`--check --require-all` com exit 0; 41 testes independentes selecionados e probes com exit 0, ambas specs válidas. Seletores e comandos estão no parecer e nas transcrições textuais. Três deltas pinados aprovados independentemente e pins conferidos após atualização; duas fixtures do contrato estático passaram antes e depois do repin.
- Alcance e exclusões: caminho focado da etapa 9 do workflow, pois comandos globais podem resolver inputs históricos ou destinos vedados. Cobertura restrita aos materiais enumerados na seção 8, 31 frontmatters, consumidores explícitos e fixtures; nunca executados checks globais, os testes de repositório real, automação plan-only ou link checker indiscriminado. Nenhum acesso ao kit, teste de isolamento, produto ou layout. Hashes vinculam bytes; não substituem observação independente nem provam recomposição de saídas.
- Pendências: auditoria externa pelo mantenedor; Ruff/Bandit e scanners nativos não executados. Essas atividades não foram apresentadas como aprovadas; não bloqueiam os ACs documentais/focados desta task. Commit, publicação e verificação completa fora do pedido.
- Estado final: concluída.
