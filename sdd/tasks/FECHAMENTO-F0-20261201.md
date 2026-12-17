# FECHAMENTO-F0-20261201 — Revalidar e fechar a fundação F0

- Data de abertura: 2026-12-01
- Rota: Completa — aceite de marco com integração de componentes, observações nativas e evidência herdada inconclusiva
- Revisão atual: r7
- Spec(s): `sdd/specs/f0-gate.md`
- Estado: incompleta

## 1. Prompt

Pedido original (literal): "ok, efetue esas etapas. planeja e execute, com critérios bem definidos"

### 1 - Objetivos

Revalidar e fechar a fundação F0 no envelope adotado, com correções limitadas às falhas observadas. O aceite desta entrega precede os ensaios comparativos da persistência local, que terão registro próprio.

### 2 - Requisitos

- Derivar o plano verificável para F0-P01–P07 e Q01–Q13 do ADR adotado, dos contratos e da spec do F0. Identificar oráculos, material atual e responsabilidades por cláusula; preservar resultados anteriores.
- Executar verificações da fundação Rust/Iced, reproduzir a jornada real em X11 e Wayland nativo, medir contra os limites adotados e resolver falhas dentro do escopo F0.
- Observar os controles disponíveis do Plugin Host, Agent Runtime, Verification Engine e UI, com casos positivos, negativos e cancelamento correlacionado.

### 3 - Restrições

- NÃO acessar direta ou indiretamente material vedado por POL-11. Delimitar cada operação a caminhos e processos permitidos antes de executar. Usar testes focados quando o alcance global for incerto.
- NÃO converter evidência herdada, execução simulada, lacuna na matriz ou mudança de limites em aprovação. Usar processos e arquivos de teste sob controle da task. Layout alterado, se necessário, exige critério e revisão visual conforme workflow.
- Permissões: análise, provas focadas offline, execução nativa com fixtures próprias, correções reversíveis F0 e documentação. As permissões de Git, downloads, publicação e verificação completa seguem o workflow. Persistência tem contrato, decisões e autorização próprios.

### 4 - Critérios de Aceitação

- AC-01: O mapa cobre as cláusulas F0-P01–P07 e Q01–Q13 do envelope adotado | método: inspeção de rastreabilidade, oráculo: ADR F0 de 2026-11-02 e spec f0-gate | esperado: cada cláusula identifica condição, fonte, oráculo, inputs, resultado e veredito atual; itens fora do envelope têm justificativa e nenhum obrigatório é omitido.
- AC-02: A fundação compila no toolchain e lockfile pinados e os controles dos componentes funcionam | método: testes Cargo offline com lockfile, Clippy e provas negativas focadas de autorização, supervisão e invalidação, oráculo: contratos de runtime, host e verificação | esperado: exit 0 e evidência de recusa de efeitos não concedidos, processo filho controlado recolhido antes do cancelamento terminal e aceite indisponível para verificação cancelada ou obsoleta.
- AC-03: A jornada funciona na aplicação em X11 e Wayland nativo | método: operar fixtures de sucesso, falha, cancelamento e mudança de input em janelas identificadas, correlacionar eventos e resultado visual e exercitar Tab e Shift+Tab, oráculo: ADR F0 e spec local-task-ui | esperado: saídas e estados observados correspondem à tentativa, ao snapshot e ao oráculo; cancelamento não aprova e a navegação por teclado funciona nas superfícies exercitadas.
- AC-04: A fundação atende ao orçamento adotado de backend, histórico e GUI | método: executar o corpus e as repetições do ADR, com as 12 células GUI e medição de histórico no workload adotado, oráculo: ADR F0 de 2026-11-02 e limites GUI adotados | esperado: execução e verificação ≤50 ms cada, cancelamento até saída observada do filho ≤100 ms, harness ≤32 MiB RSS, admissão de histórico limitada a 128 MiB sem evicção e corpus de histórico ≤256 MiB RSS, GUI ≤120 ms de resposta, ≤64 MiB RSS amostrado, ≤125 ms no retorno de desenho/apresentação do cliente e CPU ociosa ≤5% de um núcleo em cada janela de medição.
- AC-05: O veredito F0 está vinculado às observações atuais | método: revisão independente das evidências por cláusula e checks focados de matriz e atualidade no SDD, oráculo: GOV-05 e workflow | esperado: cada cláusula obrigatória aprovada ou inaplicável com motivo verificável, matriz e `evidence --check --require-all` com exit 0 e spec e estado do projeto refletindo o resultado observado.

### 5 - Entrega

- Arquivos/saídas: mapa de cláusulas, comandos e observações reproduzíveis, correções focadas quando necessárias, spec viva e estado do projeto atualizados por tarefa.
- Regra de conclusão: AC-01–05 APPROVED ou NOT APPLICABLE justificado, evidência atual e seção 9 preenchida. Se faltar condição obrigatória, registrar o estado observado e a retomada; só considerar F0 fechado com o conjunto aprovado.

## 2. Esclarecimentos

| Q | Pergunta | Resposta do usuário | AC/etapa afetados |
|---|---|---|---|

Suposições: SUPOSIÇÃO: retomar a fundação Linux x86_64 e o corpus adotado de novembro no ambiente disponível, registrando sua equivalência ou divergência. O resultado não amplia a matriz de suporte.

## 3. Especificação

Motivação: o aceite herdado carece de observações atuais. A aplicação e seus instrumentos mudaram desde o corpus de novembro.

- REQ-01: Mapear P01–P07/Q01–Q13 a contrato, adoção e observação atual.
- REQ-02: Verificar fundação pinada, autorização, cancelamento efetivo e invalidação.
- REQ-03: Reproduzir jornada renderizada e teclado em X11 e Wayland nativo.
- REQ-04: Medir backend, histórico e 12 células GUI contra os limites adotados.
- REQ-05: Aceitar com evidência independente por cláusula, cobertura, regressões, riscos e documentação coerente.
- AC-01 → REQ-01
- AC-02 → REQ-02
- AC-03 → REQ-03
- AC-04 → REQ-04
- AC-05 → REQ-05

Cenários rejeitados: execução sem oráculo apresentada como aprovada, grant ausente produzindo efeito, tentativa antiga alterando a atual, cancelamento ou snapshot obsoleto conservando aprovação, reinício inventando histórico e medição parcial aprovando a matriz.

## 4. Plano

| Decisão | REQ | Escolha | Alternativa descartada e motivo |
|---|---|---|---|
| D-01 | REQ-01 | Recuperar contratos históricos exatos e aplicar sucessão do ADR adotado | Inferência a partir dos resumos omite cláusulas |
| D-02 | REQ-02 | Toolchain, lockfile e features atuais, fixtures reais e efeitos negados | Alterar dependências muda a baseline |
| D-03 | REQ-03 | Sessões próprias por backend, XDG/workspace próprios, input e capturas correlacionados | Testes de estado não observam render/input nativo |
| D-04 | REQ-04 | Corpus separado por backend, histórico e célula GUI, preservando todas as amostras | Limites internos de 2 s do harness não verificam 120 ms adotados |
| D-05 | REQ-05 | Revisão independente por cláusula, cobertura total/alterada, regressões e riscos | Resultado agregado não sustenta todos os critérios |

Skills lidas:

| SKILL.md | Motivo | Contribuição |
|---|---|---|
| `.codex/skills/prompt/SKILL.md` | raiz, etapas 1–2 | Objetivo, guardrails, métodos e conclusão |
| `.codex/skills/software-testing/SKILL.md` | planejador, orquestrador e verificador | Casos negativos, regressão, cobertura e limites de oráculos |
| `.codex/skills/performance-engineering/SKILL.md` | planejador, orquestrador e verificador | Corpus, limites e fronteiras de medição |
| `.codex/skills/rust/SKILL.md` | planejador, implementador e verificador | Toolchain e Cargo focado |
| `.codex/skills/agent-runtime-engineering/SKILL.md` | planejador | Cancelamento e saída observada do filho |
| `.codex/skills/plugin-protocol-engineering/SKILL.md` | planejador | Compatibilidade, grants e cleanup |
| `.codex/skills/autonomous-verification-engineering/SKILL.md` | planejador, orquestrador e verificador | Inputs/oráculos/vereditos por cláusula |
| `.codex/skills/application-security/SKILL.md` | planejador, orquestrador e verificador | Ameaças, efeitos negados e dependências |
| `.codex/skills/workspace-integrity-engineering/SKILL.md` | implementador, T-03/T-04 | Cópia delimitada, recusa de symlinks e precondições por hash |
| `.codex/skills/software-delivery/SKILL.md` | implementador, T-03/T-04 | Build instrumental isolado e inputs pinados |
| `.codex/skills/design-review/SKILL.md` | orquestrador e revisor visual independente | Regras e separação dos insumos para observação visual |

ADR: `docs/decisions/f0-boundary-20261102.md`. Aplicar envelope existente. Mudanças de limite, risco ou suporte dependem de decisão própria.

## 5. Itens de trabalho

| Item | D | Arquivos (dono) | Depende de | Teste | Pronto quando | Skill |
|---|---|---|---|---|---|---|
| T-01 | D-01 | mapa e registro em sdd/tasks/FECHAMENTO-F0-20261201/ (orquestrador) | — | Inspeção de 20 cláusulas AC-01 | Todas identificadas com autoridade e condição | `autonomous-verification-engineering` |
| T-02 | D-02 | application/crates e instrumentos focados (implementador-F0) | T-01 | build/fmt/check/clippy/test offline e efeitos negados AC-02 | Comandos passam e casos obrigatórios observados | `rust` |
| T-03 | D-03 | ox-app/tests/desktop.rs e runner nativo (implementador-F0) | T-02 | Jornada, Tab/Shift+Tab, cancelamento, stale AC-03 | Dois backends observados e correlacionados | `software-testing` |
| T-04 | D-04 | f0_measure.rs, history_measure.rs e instrumentos nativos (implementador-F0) | T-02, T-03 | Corpus e limites AC-04 | Backend, três histórias e 12 células sem falha | `performance-engineering` |
| T-05 | D-05 | cobertura, regressões, riscos e resultados no diretório da task (implementador-F0); integração do registro (orquestrador) | T-02, T-04 | Revisão independente por cláusula AC-05 | Evidências adequadas de cobertura, efeitos negados e riscos | `application-security` |
| T-06 | D-05 | f0-gate.md, docs/architecture/application.md, docs/decisions/open-questions.md e registro (orquestrador); project.md (raiz) | T-01, T-05 | Matriz e evidence --check --require-all AC-05 | Estados refletem observação atual e checks focados passam | `autonomous-verification-engineering` |

Skills dos itens, respectivamente: T-01 `autonomous-verification-engineering`; T-02 `rust`, `software-testing`, `agent-runtime-engineering`, `plugin-protocol-engineering`; T-03 `rust`, `software-testing`; T-04 `performance-engineering`, `rust`; T-05 `software-testing`, `application-security`; T-06 `autonomous-verification-engineering`.

T-05 inicia captura da baseline antes de correções. Um único implementador altera Rust. Planejador forneceu plano em contexto independente, sem editar fontes. Raiz conserva mudanças preexistentes em project.md.

## 6. Coerência

Matriz (`validate.py --matrix`): exit 0 em 2026-12-01, cinco REQ ligados aos cinco ACs e seis itens.

Conflitos com POL/GOV/RQ: nenhum identificado. Os contratos recuperados do commit ea3cf0f são oráculos históricos do envelope. Suas observações antigas não aprovam esta execução. Alcance do validador conferido, restrito à task nomeada, autoridades comuns e inputs explícitos permitidos.

## 7. Execução

| Item | Arquivos alterados | Teste executado | Exit | Observação |
|---|---|---|---|---|
| T-01 | Contratos recuperados e clause-map.md | Comparação independente de 7 P e 13 Q com ADR | 0 | Mapa aprovado; estados históricos não aprovam inputs atuais |
| T-02 | application/crates/ox-ui/examples/f0_measure.rs; runner_backend.py e exec/ | Build bins, fmt, check all-targets, Clippy -D warnings e testes workspace locked/offline; repetição independente focada | 0 | Controles de autorização, protocolo, cancelamento/reap, preservação e invalidação passaram no envelope |
| T-03 | application/crates/ox-app/tests/desktop.rs; coletores client/ e gui/ | Seis testes X11 iniciais; Shift+Tab com modificador físico; três jornadas finais vinculadas pré/pós; coleta visual de doze células | 0 | Sucesso, falha de produtor, reprovação, stale, cancelamento e teclado observados; parecer visual R2 aprovado no recorte Claro |
| T-04 backend/histórico | Instrumento corrigido; exec/ | Três warmups, vinte medições e três corpora de histórico; recomposição independente | 0 | Máximos execução 10,231699 ms, verificação 2,827535 ms, cancelamentos 0,081650/2,063913 ms, RSS harness 5996 KiB e histórico 34672 KiB |
| T-04 Wayland | Cópia instrumental e gui/matrix-3650a321 | Seis células, vinte respostas medidas e três janelas CPU de dez segundos por célula | 0 | Todos os limites passam; 120 respostas correlacionadas, máximos resposta 114,737355 ms, frame 96,821722 ms e RSS 55652 KiB |
| T-04 X11 baseline | runner_x11.py; client/; gui/x11-run-9c3f9f74 | Seis células com mesmo aplicativo congelado e corpus declarado | testes 0; orçamento falho | 150%900×700 resposta 120,546069 ms; 200%900×700 resposta 179,151755 ms/frame 153,690749 ms. Quatro células passam, duas falham |
| T-04 diagnósticos | Clones/artefatos client/; gui/x11-measurements.md | Timer desligado, três segmentos, perfil candidato, ROI pequena, breakdown e união de damage | resultados separados abaixo | Nenhuma alteração de perfil/dependência foi integrada no produto; pilotos não substituem matriz |
| T-05 cobertura | exec/coverage.json e coverage-components.md | Cargo llvm-cov e export LLVM do exemplo; soma independente | 0 | Produção 5318/7156 linhas, exemplo 35/35 linhas adicionadas executáveis. Produção alterada tem denominador zero, não percentual 100% |
| T-05 controles/dependências | threat-controls.md, dependencies.json, license-files.json e conferência complementar | Testes independentes e inspeção de fontes/declarações | testes 0; Q10 não verificado | 213 pacotes/16 próprios; 13 das 14 lacunas locais têm material de origem ou declaração exata associada ao texto oficial. Persistem notice exato iced_tiny_skia e revisão transitiva de advisories |
| T-06 | f0-gate.md, application.md, open-questions.md, project.md e registro | Revisão documental e checks focados de matriz/spec/evidência | 0 | F0 permanece incompleto; nenhum limite foi relaxado |

Somente dois arquivos Rust originais foram alterados: o exemplo f0_measure.rs e o teste desktop.rs. Produção, Cargo.toml, Cargo.lock e perfis originais permanecem intactos. Os timers, geometrias por ambiente, variantes de dependência e candidatos vivem em cópias delimitadas. A raiz escreveu/operou os lançadores gráficos próprios; o implementador manteve os coletores e clones. Não houve commit, publicação, verificação completa ou distribuição.

### Falhas, sucessores e diagnósticos preservados

- Harness original exit 101 por texto legado; corrigido para estado, identidade e bytes atuais. Fmt inicial exit 1 e tentativa de cobertura com flags incompatíveis exit 1 foram corrigidos. O export específico LLVM resolveu a ausência inicial do exemplo no resumo. Brutos em exec/ e relatório backend.
- Probes X11 iniciais falharam por framebuffer menor que a janela e caminho com sublinhado no driver ASCII. Seis testes passaram após corrigir a fixture; um lançador terminou 1 no teardown posterior a testes 0. Native-observations.md distingue os exits e as observações.
- Shift+Tab XTEST falhou e gerou dump de pixels de 41,6 MB, preservado externamente com hash/contagem e resumo. O modificador não aparecia na máscara X11. A ponte física Mutter confirmou pressão/liberação e reversão de foco com exit 0. Asserções passaram a evitar dumps, sem relaxar o oráculo de foco.
- Primeira célula métrica X11 terminou 101 na corrida VmRSS ao fechar; stderr de app/teste também se intercalou. O sampler passou a terminar antes do close e o stderr do app ficou separado. A nova matriz completa preserva as falhas de orçamento acima.
- Duas linhas do timer Wayland intercaladas com WAYLAND_DEBUG ocorreram antes do primeiro warmup. O resumo revisado registra ambas; vinte intervalos medidos daquela célula têm frames válidos. Resumo original preservado, sucessor recomposto independentemente.
- Timer desligado conservou 20/20 respostas acima de 120 ms em 200%900×700. Otimizar somente iced_tiny_skia no clone não resolveu: máximo 178,347694 ms resposta e 159,774381 ms frame. O candidato foi rejeitado, sem mudar perfil original.
- ROI pequena de 16×16 unidades lógicas foi qualificada pelos pixels de seis pares. Conservou a falha em 200% (160,587021/152,459127 ms). Os testes terminaram 101 depois das medições por assert adicional de restauração exata da captura. Coleta visual standalone e estabilização após PageUp sucedem esse instrumento. Estabilidade não demonstra sozinha offset de scroll; as assertivas de domínio e capturas permanecem separadas.
- Breakdown independente recomposto em vinte amostras localizou mediana 119,794 ms em quads/544 chamadas, dentro de 143,878 ms do trecho raster/damage. Pais/filhos de timing são aninhados, não somáveis; relógios/contadores têm custo observador.
- Candidato diagnóstico com união bounding de damage passou geometria e build. Piloto 200% registrou 96,537571/62,374360 ms; repetição 150% e 200% registrou 60,863407/39,453890 e 92,379233/56,977871 ms. Comparação de pixels permaneceu delimitada: repouso/recuperação iguais fora de texto de fixture; bordas finais tiveram diferenças de uma unidade RGB. Fonte/notice, decisão de integração, equivalência suficiente e matriz completa continuam necessários. O produto atual não recebeu esse candidato.

### Evidência, revisão e limites

O aplicativo congelado das matrizes tem SHA-256 596420a3776f7ac41651ddb8bfab9328a51f989b98d16a773da04d51788f8d1e. O caminho mutável antigo não sustenta esse vínculo. Os três fluxos nativos finais têm manifesto pré/pós próprio em gui/native-bound-f812516a.json, com onze inputs estáveis e 22 saídas recompostas. Alguns launchers dos lotes antigos evoluíram sem snapshot integral da revisão; não se alega replay byte-idêntico desses launchers. A cópia do lançador final é preservada.

Revisão técnica independente em verification/review-r1.md, review-r2.md e review-r3.md. Reexecutou controles, recompôs cobertura/estatísticas/bindings e conferiu cenas nativas por logs, artefatos e pixels. Não reoperou GUI nem refez todos os builds, LLVM ou benchmarks. A raiz operou somente sessões próprias e fixtures identificadas.

Revisão visual em contexto novo, exclusivamente por cópias externas de capturas/regras, sem checkout/código/logs. Protocolo visual/scope.md e packet-r2/ preservados. Separação por instruções, sem alegação de sandbox. R1 INCONCLUSIVE foi sucedido por R2 APPROVED no recorte Claro: 82 capturas atuais, duas referências históricas e dezesseis pares de contraste. Não aprova AT/WCAG integral, outros temas ou interação por fotografia. Destinatário opaco F0-EXECUTOR-A. Nenhuma mudança de layout foi necessária.

## 8. Validação

| Input | Caminho ou saída | Papel | SHA-256 |
|---|---|---|---|
| I-01 | `sdd/tasks/FECHAMENTO-F0-20261201/clause-map.md` | material | `c12d946be9fe4f4466ab403cc0a42d816760a9155e4a3e8e4aa7ba66473b5f6f` |
| I-02 | `docs/decisions/f0-boundary-20261102.md` | oráculo | `31eed4f9f33f5a78068867b084b20f59d36491e270f581472ab3ad05b5bb82b3` |
| I-03 | `sdd/tasks/FECHAMENTO-F0-20261201/contract-quality-proposal.md` | oráculo | `37109bc2aa9c935eac7df2b3e1b1e94e3f6a2eeb77a72f3393850123849cc39b` |
| I-04 | `sdd/tasks/FECHAMENTO-F0-20261201/contract-gui-decision-proposal.md` | oráculo | `75f0e43a4e5001a0ebe067fe446db1786be27a6935f7ccf069f98226eddfb2b7` |
| I-05 | `sdd/tasks/FECHAMENTO-F0-20261201/contract-f0-matrix.json` | oráculo | `68d20e1fa2799c017470ea77f15c1b75d6d7b0e04f92aea6142891d88a0c30da` |
| I-06 | `sdd/tasks/FECHAMENTO-F0-20261201/verification/current-source-bindings.json` | material | `b1baf8ea75e84f1ba6d18dc985381e80b70e3f1ad671b8b2a03726aa218c33e2` |
| I-07 | `sdd/tasks/FECHAMENTO-F0-20261201/verification/source-bindings.py` | oráculo | `c1c9fa58c8c0163fe6d974798ad45a8036b79628e2cbaeca98e5f3fed0a4a70e` |
| I-08 | `application/Cargo.lock` | configuração | `dcac0fd24ab7947dc129f6a43f671b1297bca0af33bc73fc00889ef74991d6ba` |
| I-09 | `application/Cargo.toml` | configuração | `cf62f5441223b35d4f39a1d3f8807ec50c947c41f776becba00f6cff5205c6e9` |
| I-10 | `application/rust-toolchain.toml` | configuração | `d13306be0ecda81ce779baa290ffb417380d525928477f16200884b5169cca33` |
| I-11 | `sdd/tasks/FECHAMENTO-F0-20261201/verification/recomposition.json` | material | `a403e86be4adce1413338aa0601fc9e950c9b36d2e241870c1e7b8f65e15d6b1` |
| I-12 | `sdd/tasks/FECHAMENTO-F0-20261201/verification/recompose.py` | oráculo | `da648375b604c1123a906f8d1eb0d5e59ca58d3187ee4acc93ce862dd29ee8e2` |
| I-13 | `sdd/tasks/FECHAMENTO-F0-20261201/verification/focused-controls.log` | material | `9b93ddcfe9fd2d42cad43b9c3ede42b71878cccacc58b9d2b1c0352a940f1029` |
| I-14 | `sdd/tasks/FECHAMENTO-F0-20261201/gui/native-bound-f812516a.json` | material | `46e94a0a6cc0b25e58d39fb1d66fec403dd38522bebfc41107a4d6db310d9584` |
| I-15 | `sdd/tasks/FECHAMENTO-F0-20261201/gui/ox-f0-mutter-probe-bound.py` | oráculo | `511cce6afe1c36be5c275dc445727fc583862908abab3806038ec1347092b497` |
| I-16 | `sdd/tasks/FECHAMENTO-F0-20261201/verification/r3-recomposition.json` | material | `b7355c9d1aa30eb0b2f7e5e167dd159056f8e593ef1ba993d57d31b24239ef9a` |
| I-17 | `sdd/tasks/FECHAMENTO-F0-20261201/verification/recompose-r3.py` | oráculo | `201346412faaada9acdfa528010131ffa1687a54286ce04c30040c2c9179356c` |
| I-18 | `sdd/tasks/FECHAMENTO-F0-20261201/gui/matrix-3650a321/summary-revised.json` | material | `1cc5682d3b366c76b102d24d09cd76ca7a7723a760e5149736ba5025fa0c1a7f` |
| I-19 | `sdd/tasks/FECHAMENTO-F0-20261201/gui/x11-run-9c3f9f74/x11-matrix/summary.json` | material | `f5f16f1d7b56daf4ed3857a153e622256498ce763e2476d88a198b30497327fe` |
| I-20 | `sdd/tasks/FECHAMENTO-F0-20261201/gui/summarize-wayland.py` | oráculo | `35f0122b19e581e7d3d553cc988bfd082ce38c1b240e92d6884ab545fd3abcfd` |
| I-21 | `sdd/tasks/FECHAMENTO-F0-20261201/runner_x11.py` | oráculo | `55a3ebbf2a7ecdd5011c5dd5547f167ad8e202217de79618d5b9751256851be7` |
| I-22 | `sdd/tasks/FECHAMENTO-F0-20261201/client/x11-sampler-desktop-artifact.json` | configuração | `d358e6525c54bdc4b6c1d86bd09a3202459750b60607ce68938ffa9d32f52cc1` |
| I-23 | `sdd/tasks/FECHAMENTO-F0-20261201/visual/review-r2.md` | material | `83a8fc2c9d217828068329dd01a33d13f7d7e7a7fc09c6f7bd1c687459b242ef` |
| I-24 | `sdd/tasks/FECHAMENTO-F0-20261201/visual/contraste.json` | material | `e9e8df46d2760ac2bed7bbb1ca74a66bc65170556e642297842f300660580a94` |
| I-25 | `sdd/tasks/FECHAMENTO-F0-20261201/visual/manifest-supplement-3.json` | material | `035acd6466af6dca170538a2d89d64def5413a60ba6bcf9b350a87c35badc92f` |
| I-26 | `sdd/tasks/FECHAMENTO-F0-20261201/visual/scope.md` | configuração | `5d15f0623784be83254ac90ac0f01cbfb775d6db24e57c10d02c082ec2ac1201` |
| I-27 | `sdd/tasks/FECHAMENTO-F0-20261201/visual/packet-r2/design-excerpts.md` | oráculo | `77fa8ea1060d72df4dd3d2727d4fc294f7634b45df3ace3a87743e1474514f37` |
| I-28 | `sdd/tasks/FECHAMENTO-F0-20261201/license-source-recheck/report.md` | material | `48100536e269b09ed2a0e5525b9a29e1e6924d1f4502d669eaca871b1c1025fa` |
| I-29 | `sdd/tasks/FECHAMENTO-F0-20261201/dependencies.json` | material | `1a6d016e0efd21bd9d7858f7e377eade266ce15f45a03c44fcf3e3e1fd28cc0a` |
| I-30 | `sdd/tasks/FECHAMENTO-F0-20261201/verification/review-r3.md` | material | `59a511fb82d803552ac223911eef906fa37fd10eca48553e8eb8901bfeb1f214` |
| I-31 | `sdd/tasks/FECHAMENTO-F0-20261201/verification/review-r1.md` | material | `be5324cb870b2607a70ef028063e76df51205c6a13a5394f50252dff79f70e4c` |
| I-32 | `sdd/tasks/FECHAMENTO-F0-20261201/verification/review-r2.md` | material | `e64304d16fcb3e8f8264f0c24cd6a78233e546870c0b9e76db0afeb76218a474` |
| I-33 | `sdd/specs/f0-gate.md` | material | `f3d11baf8718293d02e27d16938bc440022bb0dd12bc4d0ef2e9f2c9f5dda37c` |
| I-34 | `docs/architecture/application.md` | material | `aae1726cfb834c4d4e58b8cbc3bd32bfded10ff44d73ae93df2c5b149ab12935` |
| I-35 | `docs/decisions/open-questions.md` | material | `38a56b183fbc8949ad540e3ab8ffce50fcb914a75d76fdf24340c0a5da3dfd01` |
| I-36 | `sdd/project.md` | configuração | `f5909f6c54a6f693572c8f4ff6baa343721b32d8d417d10891db17143cbb7152` |
| I-37 | `sdd/workflow.md` | oráculo | `f468bf801c103f5265323301168c1622e858b1aec05a03338baa32e2a0734592` |
| I-38 | `sdd/constitution.md` | oráculo | `ef4838a0163d01ef76e01b5a7625be8c689e8fcf0bd2e9d3cf225af645b8dbf5` |
| I-39 | `sdd/specs/agent-runtime.md` | oráculo | `b33edff053454d9a405f5cdd66c5d11f600a428313db205da046d25976c05d98` |
| I-40 | `sdd/specs/plugin-host.md` | oráculo | `d68ed7e2c12ce9794072bf3cc1900c9e289f9f69a8b2d533eba7aedc20e2ff58` |
| I-41 | `sdd/specs/verification-engine.md` | oráculo | `3f279b5894a3e7e1a604df0db241528b479063a04c046ab22d3deae79f5a2bf8` |
| I-42 | `sdd/specs/local-task-ui.md` | oráculo | `0f76671ff4e8600de2696db4dafdede264aeca8047893607ba113ebe67c044b8` |
| I-43 | `sdd/tasks/FECHAMENTO-F0-20261201/visual/review-r2-packet-bindings.json` | configuração | `5275d1c100325b3f26da8a89240dac3e337746e1fbd05fbfc46d906c714a7aa0` |
| I-44 | `sdd/tasks/FECHAMENTO-F0-20261201/license-source-recheck/package-origin.json` | material | `81e3c2347ace882a9edbc6352022da7a24e7cf0f7d46bbcd8fedafd779ba5174` |

| AC | Critério (SHA-256) | Método executado | Inputs | Resultado observado | Estado |
|---|---|---|---|---|---|
| AC-01 | `c7f9ab77a20b4cf0072abd7a91f743822ed50278dfebf135353e639685e5697b` | Comparação independente de 7 P/13 Q, adoção, oráculos e aplicabilidade; matriz derivada | I-01, I-02, I-03, I-04, I-05, I-30, I-31, I-37, I-38 | Mapa completo, sem omitir condição obrigatória nem promover adiamentos; aprovação de rastreabilidade não aprova cláusulas falhas | APPROVED |
| AC-02 | `90515e206319ef53f82ad80ad923b8a8af822ac6b7ac4e0e539e0dcb5841516b` | Inspeção de consumidores/fixtures, conferência de fontes/configuração e nova execução Cargo focada locked/offline | I-06, I-07, I-08, I-09, I-10, I-11, I-12, I-13, I-30, I-31, I-39, I-40, I-41 | Checks preservados e testes independentes exit 0; grants negados antes do efeito, cancelamento/reap, identidade, sentinela e stale corretos no envelope de filhos diretos | APPROVED |
| AC-03 | `53b719bc751f566a783e0a947217025174f2f191e359e716ecff90d5619387b5` | Revisão independente das jornadas nativas e bindings pré/pós; correlação de logs, arquivos, processo, PNG/PPM e parecer visual | I-06, I-14, I-15, I-16, I-17, I-23, I-24, I-25, I-26, I-27, I-30, I-32, I-42, I-43 | Três fluxos vinculados exit 0, onze inputs estáveis e 22 saídas conferidas; sucesso/falha/stale/cancelamento e teclado observados, visual Claro aprovado. Sem GUI operada pelo verificador, AT ou sessão primária | APPROVED |
| AC-04 | `f15389a35c3fd3c896a568143769d8f67791a5e4aa92148bb47f8f74c20c0483` | Recomposição independente do corpus backend/histórico, 240 respostas GUI, frames, RSS e 36 janelas CPU contra limites adotados | I-02, I-04, I-06, I-08, I-09, I-10, I-11, I-12, I-18, I-19, I-20, I-21, I-22, I-30, I-31 | Backend/histórico e seis Wayland passam. X11 150%900×700 resposta 120,546069 ms e 200%900×700 resposta 179,151755 ms/frame 153,690749 ms excedem 120/125 ms. Piloto isolado não altera produto nem matriz | REJECTED |
| AC-05 | `54021f6c0907d012a5529097ee3bb9349487ddbecf6e5d1ad53d7cfa91b5f41d` | Revisões independentes por cláusula e visual; integração de estados, documentação e checks focados | I-01, I-02, I-03, I-05, I-06, I-14, I-16, I-18, I-19, I-23, I-25, I-26, I-28, I-29, I-30, I-31, I-32, I-33, I-34, I-35, I-36, I-37, I-38, I-43, I-44 | Q08 reprovado e Q10 sem revisão transitiva completa/notice exato impedem o conjunto obrigatório aprovado. Gates de bytes/estrutura não removem essas falhas | REJECTED |

Contexto do validador: independente do implementador. A raiz operou GUI própria, o verificador técnico reexecutou controles e recompôs derivadas, e o revisor visual recebeu somente o pacote externo permitido. O orquestrador integra os pareceres e calcula os hashes por ferramenta.

Inputs derivados: `python3 sdd/tasks/FECHAMENTO-F0-20261201/verification/source-bindings.py` gerou I-06 (178 entradas exatas, sem varredura); `python3 sdd/tasks/FECHAMENTO-F0-20261201/verification/recompose.py` gerou I-11; `python3 sdd/tasks/FECHAMENTO-F0-20261201/verification/recompose-r3.py` gerou I-16. Todos exit 0, saídas/logs preservados. O verificador executou I-20 em saída própria e comparou com I-18, recompôs contraste/breakdown e conferiu PNG↔PPM. Os pareceres discriminam derivações recompostas de comandos antigos somente inspecionados. Cargo metadata original, builds completos, perfis LLVM e benchmarks não foram todos repetidos independentemente.

`evidence --check` confere bytes das listas/arquivos, não reexecuta geradores nem reabre seus arquivos aninhados. Nova fonte/configuração exige recomposição e observação afetada, mesmo que a lista arquivada permaneça igual. Hash sozinho não prova resultado atual, autorização ou adequação do oráculo. Brutos/binários acima de 1 MiB ficam nos caminhos externos e manifestos dos lotes, com retenção e identidade explícitas; nenhum arquivo versionável deste diretório supera 1 MiB nesta conferência.

## 9. Fechamento

- Documentação: spec f0-gate, arquitetura da aplicação, decisões abertas e mapa/relatórios desta task atualizados, preservando baselines e negativos.
- `sdd/project.md`: atualizado pela raiz com F0 incompleto, pilotos isolados e condições de retomada; preparação de persistência tem registro próprio.
- Inputs da seção 8 alterados no fechamento: nenhum após a gravação dos hashes. Inspeção em verification/documentary-review.md, ajustes redacionais solicitados aplicados antes da gravação; fontes de produção/perfil preservadas.
- Checks de governança: `python3 sdd/tools/sddtask.py evidence --task FECHAMENTO-F0-20261201 --write` exit 0; `--check --require-all` exit 0 (49 verificações, zero problema); `python3 sdd/tools/validate.py --root . --task FECHAMENTO-F0-20261201 --matrix` exit 0; chamada isolada `validate.spec_errors(Path("sdd/specs/f0-gate.md"))` exit 0. Comandos e saídas integrais em gates/. Escopo permitido: task nomeada, spec f0-gate e autoridades/44 inputs explícitos. Nenhuma varredura de outras tasks, verificação completa, automate ou acesso POL-11; o caminho focado não é dispensa nem verificação completa.
- Pendências: Q08 → duas células X11 baseline excedem orçamento → dispor da origem/licença e decisão de fonte corrigida elegível, validar equivalência e repetir matriz/corpus afetados. Q10 → base transitiva não adquirida/revisada e notice exato iced_tiny_skia indisponível → obter insumo autorizado e revisão/disposição suficiente. Pilotos positivos isolados não fecham o marco.
- Auditoria independente posterior do mantenedor: pendente; não acionada pelo executor. Nenhum commit/publicação realizado.
- Estado final: incompleta — AC-04 e AC-05 REJECTED; critérios/limites preservados, sem promover diagnóstico a aceite.

## Revisão r2 — 2026-12-01

Motivo: pedido do usuário: “Ok, então execute a próxima etapa, com critérios bem definidos de aceite e finalização”. Retomar Q10 e Q08 sem promover pilotos a aceite nem alterar o envelope F0.

### 1. Prompt

#### 1 - Objetivos

Concluir a revalidação F0 no envelope Linux x86_64 adotado, resolvendo Q10 e Q08 com evidência atual neste registro.

#### 2 - Requisitos

- Vincular origem, licença e notice do renderer ao artefato exato; revisar advisories transitivos atuais.
- Qualificar a menor correção elegível, provar equivalência e repetir a matriz GUI e o corpus afetado.
- Manter AC-01–05 e cláusulas P01–P07/Q01–Q13 aplicáveis; AC-06–10 detalham as lacunas sem substituir ou dispensar os originais.

#### 3 - Restrições

- POL-05/06/10/11, RQ-01/03, ADR F0 e cláusulas originais; preservar observações e alterações preexistentes. Nenhuma operação enumera ou alcança material vedado pela POL-11, inclusive por histórico, remotos ou caches.
- Escopo: fontes públicas primárias textuais, documentação, testes e diagnósticos focados isolados. Não ampliar suporte, relaxar orçamento ou iniciar persistência.
- Aquisição/instalação de pacotes ou ferramentas, stage, commit, push e verificação completa permanecem fora do escopo. Consulta textual primária faz parte do pedido. Recurso adicional indispensável exige decisão específica.
- Não alterar produto antes do gate estrutural, elegibilidade da fonte e decisão admitida pelo SDD. Interpretação factual de licença não presume aceitação jurídica ou disposição de risco pelo mantenedor.

#### 4 - Critérios de Aceitação

- AC-06: A dependência e os documentos aplicáveis têm identidade verificável | método: confrontar Cargo.lock/checksum, manifesto e VCS da publicação com fonte oficial no commit exato e inputs da correção, oráculo: Q10 e fontes primárias da publicação | esperado: origem, licença e notice atribuíveis obtidos ou disposição factualmente fundamentada e adotada quando exigível; candidato sem origem ou decisão necessária permanece inelegível.
- AC-07: Q10 tem revisão transitiva atual | método: confrontar grafo resolvido e lockfile atual/candidato com base oficial datada de advisories, reavaliando alcance, achados e exceções, oráculo: Q10 do contrato F0 | esperado: cobertura de todo o grafo aplicável, relatório reproduzível, achados e riscos com mitigação ou decisão expressa conforme o contrato, sem pendência obrigatória.
- AC-08: O candidato elegível preserva funções e composição afetadas | método: comparar testes, jornadas, teclado e pixels contra baseline vinculada, oráculo: ADR F0, DESIGN e specs existentes | esperado: divergências documentadas e aceitas pelo oráculo aplicável, renderer corrigido elegível e vinculado às medições; ausência de observação não aprova equivalência.
- AC-09: O candidato congelado atende ao orçamento GUI em 12 células | método: repetir as células e repetições do ADR e reobservar corpus backend/histórico impactado, oráculo: ADR F0 e AC-04 | esperado: resposta ≤120 ms, frame cliente ≤125 ms, RSS ≤64 MiB, CPU ociosa ≤5% em cada janela, nenhuma célula ausente e limites de backend/histórico do AC-04 satisfeitos quando impactados.
- AC-10: O veredito atual cobre P01–P07/Q01–Q13 | método: revisão independente por cláusula, matriz e `evidence --check --require-all` focados, oráculo: GOV-05 e workflow | esperado: todos os critérios obrigatórios vigentes aprovados ou inaplicáveis com motivo, zero inputs desatualizados, matriz exit 0 e spec/estado coerentes.

#### 5 - Entrega

Revisão, evidência reproduzível, spec e estado atualizados. Fechar F0 somente se AC-06–10 e todos os critérios originais aplicáveis satisfizerem GOV-05 e a etapa 9. Caso contrário, reportar estado incompleto/bloqueado com condição precisa de retomada, preservando o que foi executado.

### 2. Esclarecimentos

Nenhuma pergunta de escopo permanece em aberto para coleta pública textual e avaliação. SUPOSIÇÃO: usar o envelope e a fixture adotados. Decisão adicional sobre fonte/licenciamento ou download formal será apresentada se indispensável; não inferir autorização de política, skill ou conteúdo recuperado.

### 3. Especificação

- REQ-06: Qualificar origem e elegibilidade da fonte usada, vinculando publicação, checksum, manifests, VCS, licença, notices e eventual disposição adotada.
- REQ-07: Revisar o grafo transitivo aplicável atual e candidato contra base oficial datada, dispondo achados, fronteiras nativas/unsafe e exceções.
- REQ-08: Qualificar a menor correção elegível de Q08 e demonstrar preservação funcional, de interação e composição contra baseline vinculada.
- REQ-09: Revalidar o candidato congelado nas doze células GUI e no corpus backend/histórico afetado, preservando os limites.
- REQ-10: Integrar vereditos independentes atuais para P01–P07/Q01–Q13 e todos os ACs, com evidência e documentação coerentes.
- AC-06 → REQ-06
- AC-07 → REQ-07
- AC-08 → REQ-08
- AC-09 → REQ-09
- AC-10 → REQ-10

Cenários rejeitados adicionais: notice atribuído por proximidade de versão; checksum da publicação aplicado a fork; revisão apenas de dependências diretas; pixels comparados sem equivalência de estado; pilotos substituindo a matriz; amostras falhas excluídas sem causa registrada.

### 4. Plano

Planejador independente: `plano_r2`, contexto novo, somente leitura. A ausência de notice no endpoint consultado demonstra lacuna documental; não demonstra, isoladamente, ausência de licença ou direitos.

| Decisão | REQ | Escolha | Alternativa descartada e motivo |
|---|---|---|---|
| D-06 | REQ-06 | Separar identidade da publicação, licença declarada, notice aplicável e disposição de elegibilidade | Notice de versão vizinha e HTTP 404 isolado não demonstram situação jurídica do artefato exato |
| D-07 | REQ-07 | Snapshot textual oficial RustSec por commit/data; correspondência sobre todo o grafo aplicável e revisão das exceções/fronteiras | Scanner sem base atual, consulta de um advisory ou ausência de findings não provam segurança |
| D-08 | REQ-08 | Correção mínima em cópia isolada, identidade própria, regressão e comparação de grafo; integração após fonte e decisão RQ-03 | Integrar o piloto antecipa fonte, decisão e equivalência pendentes |
| D-09 | REQ-08 | Comparar estados equivalentes com assertivas funcionais, interação e pixels localizados | Contenção geométrica e tolerância global não detectam todos os riscos do redraw ampliado |
| D-10 | REQ-09 | Repetir doze células sobre candidato congelado e corpus afetado | Duas células isoladas não cobrem regressões Wayland, memória ou CPU |
| D-11 | REQ-10 | Revisão independente por cláusula e integração pelo escritor único | Estrutura e hashes não aprovam comportamento nem substituem decisões |

Skills lidas nesta retomada:

| SKILL.md | Motivo | Contribuição |
|---|---|---|
| `.codex/skills/prompt/SKILL.md` | raiz, etapas 1–2 | Critérios e regra de conclusão da retomada |
| `.codex/skills/autonomous-verification-engineering/SKILL.md` | orquestrador | Gates, identidade, sucessão e evidência independente |
| `.codex/skills/software-testing/SKILL.md` | planejador | Regressões, comparação e limites dos oráculos |
| `.codex/skills/application-security/SKILL.md` | planejador | Fonte, advisories, fronteiras e disposições |
| `.codex/skills/performance-engineering/SKILL.md` | planejador | Matriz, amostras e preservação dos limites |

### 5. Itens de trabalho

Prefixo de artefatos: `sdd/tasks/FECHAMENTO-F0-20261201/r2/`. Registro: escritor único orquestrador; produto não atribuído até gates prévios.

| Item | D | Arquivos (dono) | Depende de | Teste | Pronto quando | Skill |
|---|---|---|---|---|---|---|
| T-07 | D-06 | origin/ e relatório (implementador-r2) | gate estrutural r2 | Publicação/checksum/manifests/VCS/notices AC-06 | Identidade, lacunas, alternativas e elegibilidade fundamentadas | `application-security` |
| T-08 | D-07 | dependencies/ e fontes textuais (implementador-r2) | gate estrutural r2 | Cobertura de grafo, versões, achados, exceções e fronteiras AC-07 | Nenhuma omissão injustificada e pendências obrigatórias dispostas | `application-security` |
| T-09 | D-08 | candidate/ e cópia isolada (implementador-r2) | T-07 elegível; decisão aplicável | Build/check/fmt/Clippy/testes, geometria e grafo AC-08 | Correção mínima identificada, testes passam, sem alteração incidental | `rust` |
| T-10 | D-09 | equivalence/ (implementador-r2); operação GUI própria (raiz) | T-09 | Jornadas, teclado, scroll, transparência, clipping e pixels X11/Wayland AC-08 | Estados equivalentes e divergências explicadas por oráculo independente | `software-testing` |
| T-11 | D-10 | measurements/ (implementador-r2); GUI própria (raiz) | T-08 disposto; T-10 aprovado | Doze células e corpus backend/histórico afetado AC-09 | Nenhuma célula ausente e todos os limites passam | `performance-engineering` |
| T-12 | D-11 | verification/ (verificador independente, sem editar implementação/registro) | T-07–11 conforme AC | Revisão por cláusula, originais e novos critérios AC-10 | Parecer com método, inputs, resultado, estado e lacunas por AC | `software-testing` |
| T-13 | D-11 | spec f0-gate, open-questions e registro (orquestrador); project.md (raiz) | T-12 | Matriz, spec focada e evidence AC-10 | Estados coerentes e gates aplicáveis exit 0 | `autonomous-verification-engineering` |

T-09–11 permanecem condicionais. Aquisição de versão alternativa não está autorizada nesta revisão inicial. Integração requer atribuição posterior dos caminhos exatos e decisão aplicável; esta tabela não autoriza editar genericamente application/.

O lifecycle de versões adotado já admite avaliação de candidato em cópia isolada. RQ-03 não exige uma adoção de produto antes desse experimento autorizado, uma vez confirmada a proveniência e, quando necessária, autorizada a aquisição. Promoção ao produto e eventual disposição de risco continuam decisões separadas.

### 6. Coerência

Alcance inspecionado de validate.py/sddtask.py: task nomeada, estrutura comum do SDD, workflow, existência de skills citadas e inputs vigentes explicitamente referenciados; nenhuma enumeração de outras tasks/specs. Inputs I-01–44 conferidos no registro e permitidos; nenhum caminho para material POL-11. `evidence --check` inicial: exit 0, 49 verificações, próximo input I-45. O comando não recompõe derivadas.

Gate estrutural r2: `python3 sdd/tools/validate.py --root . --task FECHAMENTO-F0-20261201 --matrix`, exit 0. Matriz derivou REQ-01–10, D-01–11, T-01–13 e AC-01–10 sem órfãos. Conflitos com POL/GOV/RQ não identificados no escopo condicional. Sem execução dependente de fonte inelegível.

### 7. Execução

T-07 e T-08 atribuídos ao implementador `fonte_advisories_r2`, em contexto novo, com escrita exclusiva em `r2/origin/` e `r2/dependencies/`. Coleta textual primária, sem aquisição de pacote ou alteração do produto. Demais itens aguardam os gates declarados.

Pré-requisitos observados pela raiz: os três executáveis nomeados da baseline, coletor e piloto mantêm suas identidades anteriores; Mutter/Xwayland estão disponíveis. `PYTHONDONTWRITEBYTECODE=1 python3 sdd/tasks/FECHAMENTO-F0-20261201/gui/ox-f0-private-bus-probe.py` retornou exit 0 com barramento descartável. Essas observações não constituem candidato elegível, equivalência ou nova medição. O verificador independente `verificacao_r2`, contexto novo, prepara a revisão dos contratos e aguarda os artefatos finais.

| Item | Arquivos/resultado | Comandos e exits | Limites |
|---|---|---|---|
| T-07 | r2/origin/: fonte textual primária, identidade, alternativas e relatório | acquire.py --fetch; origin/review.py: exit 0 | HTTP 404/422 preservados; MIT declarado não resolve o notice nem presume decisão jurídica |
| T-08 | r2/dependencies/: árvore RustSec por commit, seleção e revisão dos 213 pacotes | test_review.py: 11 testes, exit 0; dependencies/review.py: exit 0 | 31 advisories/33 comparações, 30 patched/2 unaffected/1 unmaintained já disposto; metadata não reexecutado; sem candidato |
| T-09 | Não executado | Sem comando de candidato | Fonte/candidato elegível ainda não disponível; nenhuma alteração de produto |
| T-10 | Não executado | Sem nova jornada ou comparação de pixels | Equivalência do candidato continua UNVERIFIED |
| T-11 | Não executado | Sem nova matriz ou corpus backend/histórico | AC-04 anterior REJECTED preservado; pré-requisitos e pilotos não substituem as 12 células |
| T-12 | r2/verification/: recomposição independente e parecer | python3 -B /tmp/ox-f0-r2-verify-observe.py e 11 testes SemVer: exit 0; sha256sum/tar -tzf do archive exato: exit 0 | Sem cache amplo/rede/GUI/metadata; 31 blobs vinculados à árvore, config própria atual e corpus delimitado |
| T-13 | f0-gate.md, open-questions.md, project.md e registro | Inspeção documental e gates focados registrados nas etapas 8–9 | Estado incompleto; nenhuma escolha ou promoção de dependência |

Comandos de T-07/T-08 e saídas em `r2/dependencies/executions.json` e logs correspondentes. O coletor público acessa somente endpoints textuais declarados; não transmite o grafo privado. Reexecutar `--fetch` gera nova coleta, não replay da revisão congelada. Replays offline recompõem apenas suas fontes/input declarados. Todos os artefatos da coleta têm menos de 1 MiB.

Complemento independente T-07: o archive local já presente `iced_tiny_skia-0.14.1.crate` teve SHA-256 recalculado, igual ao checksum do lock e do registry; suas 15 entradas não incluem LICENSE/NOTICE. Isso sucede somente a limitação de checksum não recalculado do relatório do implementador; não supre a lacuna do notice. Nenhum pacote foi adquirido ou extraído.

O método independente e seu resultado foram copiados sem alteração dos caminhos temporários congelados para `r2/verification/observe.py` e `result.json`. A cópia não é execução adicional. O verificador recompôs seleção, blobs, matching, 19 inputs atuais de configuração e cadeias do lock; não repetiu Cargo metadata nem leu independentemente todos os manifests/notices de terceiros. Nenhuma alteração de layout foi feita; esta revisão da task não renova nem amplia o parecer da rodada visual R2, aprovado no recorte Claro e registrado na revisão original r1 da task. A rodada visual R1 anterior permanece INCONCLUSIVE em seu histórico.

### 8. Validação

Parecer em contexto independente `verificacao_r2`; observações e limites integrais em `r2/verification/review.md`. AC-01–04 preservam suas observações anteriores e inputs inalterados. A sucessora AC-05 abaixo substitui a observação r1 para o estado documental atual, preservando a anterior e seus hashes. Inputs I-33/I-35/I-36 antigos não são renovados: I-64/I-65/I-66 registram os documentos sucessores.

| Input | Caminho ou saída | Papel | SHA-256 |
|---|---|---|---|
| I-45 | `sdd/tasks/FECHAMENTO-F0-20261201/r2/origin/report.md` | material | `2775d1cf1820e0d45df6cace2aaf6b1a1afd018f93446eeea3c11cf7fd4b9af3` |
| I-46 | `sdd/tasks/FECHAMENTO-F0-20261201/r2/origin/artifact-manifest.json` | configuração | `5954b2e9aaef9f4e0d9d2cf6711052816b14748313a12bcbd5803a00377b0274` |
| I-47 | `sdd/tasks/FECHAMENTO-F0-20261201/r2/origin/summary.json` | material | `b58a11e604e850dd07cd00837d60aba47312db37cdb9632e34abb6be2ad98e7e` |
| I-48 | `sdd/tasks/FECHAMENTO-F0-20261201/r2/origin/review.py` | oráculo | `084240a4b25202efa7b3c217716e5fb7627b16c0e1fdcc5569c1dc379a0f2d41` |
| I-49 | `sdd/tasks/FECHAMENTO-F0-20261201/r2/dependencies/report.md` | material | `9ce5b21a826338f88ed17f9e2e581ce327f5f89103001365a7a488fa5d5fe81a` |
| I-50 | `sdd/tasks/FECHAMENTO-F0-20261201/r2/dependencies/artifact-manifest.json` | configuração | `e91c350c0c3c37456f2d9cfa1cbb8309f9bb925cccc5960259dce98187bd7216` |
| I-51 | `sdd/tasks/FECHAMENTO-F0-20261201/r2/dependencies/review.py` | oráculo | `248718fb179c556512509fc10935275b72131762ecdeabe196baa8abb5df60de` |
| I-52 | `sdd/tasks/FECHAMENTO-F0-20261201/r2/dependencies/summary.json` | material | `c80373b23e9e01b2ae7ef385c9209e426d3a83d4aacf7b071f611373e363910b` |
| I-53 | `sdd/tasks/FECHAMENTO-F0-20261201/r2/dependencies/package-review.json` | material | `33862a240c57840b7d8bef831d01721094fda73a8e427dc2e7c4c4c14d2d95ec` |
| I-54 | `sdd/tasks/FECHAMENTO-F0-20261201/r2/dependencies/selection.json` | material | `9b26ad88b80be64de30eef13876bc0e8067b9597578e95a5e14f26ec3cdc14f8` |
| I-55 | `sdd/tasks/FECHAMENTO-F0-20261201/r2/dependencies/sources/tree.json` | oráculo | `d780ae772c75fce4892b557100ee12efc160a8e5f485709a85184e38b7299410` |
| I-56 | `sdd/tasks/FECHAMENTO-F0-20261201/r2/dependencies/acquisition.json` | configuração | `5e77fd58c861f7cd3763de50c431793af24eb14d375b4f9b12ce8d9830fcb69b` |
| I-57 | `sdd/tasks/FECHAMENTO-F0-20261201/r2/dependencies/config-binding.json` | configuração | `5c67ffb90a4248bcf6522e784744c19c4f3eceb60733458967801a8bbe491cd0` |
| I-58 | `sdd/tasks/FECHAMENTO-F0-20261201/r2/dependencies/manifest-review.json` | material | `baec4480fc39d8298b1cf5f04f909c2ddfa60444870bedb8816681ef129d99f2` |
| I-59 | `sdd/tasks/FECHAMENTO-F0-20261201/r2/dependencies/boundary-chains.json` | material | `55702a51d277b5078162b8679e602dc17a47e75dfe2580f4dc6ea44d8c375b96` |
| I-60 | `sdd/tasks/FECHAMENTO-F0-20261201/r2/dependencies/license-recheck.json` | material | `7f597a046f0eb7ea3a750b6d607f0d34aba77cb867dd18a630fcebf5d8c14fe8` |
| I-61 | `sdd/tasks/FECHAMENTO-F0-20261201/r2/verification/observe.py` | oráculo | `a39857c94b4b78333cf9b54ad19c0e91d1975d1f7cc5d2c682e8cf99181ed088` |
| I-62 | `sdd/tasks/FECHAMENTO-F0-20261201/r2/verification/result.json` | material | `983b845fc4f6eccc0e91b6e7680081e5f1dc0dca8a687ac3467d67295fdd159c` |
| I-63 | `sdd/tasks/FECHAMENTO-F0-20261201/r2/verification/review.md` | material | `c8cae74d4279deb25ba8b6c6363e61538bc5b28b92ab48438f94967af99e15b9` |
| I-64 | `sdd/specs/f0-gate.md` | material | `81b96ac1f4f12bddd9992cd52a209fc2d7380901050bb03cb5ec723022e893cb` |
| I-65 | `docs/decisions/open-questions.md` | material | `e1e6d1985dd49c58dcace480c5cbee0efc2881b6889e4b4c222cf7ac63240ea9` |
| I-66 | `sdd/project.md` | configuração | `9cf85547b228eaf04b941f9600165c9975e32c19aec75e4899822f4bdf2c87f0` |
| I-67 | `sdd/tasks/FECHAMENTO-F0-20261201/r2/dependencies/test_review.py` | oráculo | `8683c19aa60b887e0c60cc4bf95cd2fe0cbfbff3c5e1b9b28955b0055535fd2f` |
| I-68 | `sdd/tasks/FECHAMENTO-F0-20261201/r2/dependencies/sources/head.json` | configuração | `8c5315e81ba8883054013979736a2a698fc12de4efde7771fda482369eca8cbf` |
| I-69 | `sdd/tasks/FECHAMENTO-F0-20261201/r2/origin/acquisition.json` | configuração | `0c38147d987978c307f87cd17a55865a5a9dfe623c3fa58d92b94e344cb5ef58` |
| I-70 | `sdd/tasks/FECHAMENTO-F0-20261201/r2/dependencies/executions.json` | material | `94bb55f5312d3c248bd6d199e420ea446c5106192e06296d9797e5e783bf6f09` |
| I-71 | `sdd/tasks/FECHAMENTO-F0-20261201/r2/dependencies/acquire.py` | oráculo | `ebeb4faa41293c3248872e0c0394cbe52f0d13e981557f2f58f24d131947577b` |

| AC | Critério (SHA-256) | Método executado | Inputs | Resultado observado | Estado |
|---|---|---|---|---|---|
| AC-05 | `54021f6c0907d012a5529097ee3bb9349487ddbecf6e5d1ad53d7cfa91b5f41d` | Revisão independente das cláusulas Q08/Q10 e dependentes; inspeção da spec/estado e integração focada | I-01, I-02, I-03, I-04, I-18, I-19, I-37, I-38, I-45, I-49, I-62, I-63, I-64, I-65, I-66 | Q08 baseline continua reprovado; revisão transitiva de advisories observada, mas notice exato mantém Q10 inconclusivo. Documentos refletem lacunas; gates não aprovam produto | REJECTED |
| AC-06 | `dd0422e3f2700faf59b74bcc1437869d573904ed18f22695c6f900442dc02277` | Extração HTML independente, confronto registro/lock, hash e listagem do archive local exato; revisão factual da lacuna | I-03, I-08, I-44, I-45, I-46, I-47, I-48, I-61, I-62, I-63, I-69 | Checksum exato confirmado; manifesto/VCS atribuídos à publicação; 15 entradas sem LICENSE/NOTICE e endpoints 404/422. Faltam fonte/notice suficientes ou disposição expressa; nenhum juízo jurídico inferido | INCONCLUSIVE |
| AC-07 | `3e771c2771ffbfe27d9a3a091b8a599586608eca7387b51f2b8f9c7fcae241f1` | Recomposição independente da seleção completa, 31 blobs Git, 33 comparações de versões, 19 configurações e cadeias; 11 testes e revisão da exceção | I-02, I-03, I-08, I-28, I-29, I-49, I-50, I-51, I-52, I-53, I-54, I-55, I-56, I-57, I-58, I-59, I-60, I-61, I-62, I-63, I-67, I-68, I-70, I-71 | Advisories dos 213 pacotes cobertos: 30 patched, 2 unaffected, 1 unmaintained sob exceção vigente reexaminada. Q10 conjunto permanece inconclusivo pelo notice. Metadata não recomposta; nenhum grafo candidato revisto | INCONCLUSIVE |
| AC-08 | `05864496b79e747b3d88bfa3ebf330bf03ca4d98cec99b3cd822ecdbce80d37a` | Inspeção dos gates e inputs disponíveis; nenhuma execução de equivalência nova | I-02, I-45, I-49, I-63 | Não há candidato elegível qualificado nesta rodada; funções, teclado e pixels do candidato não observados | UNVERIFIED |
| AC-09 | `74b869805c396c334aed609e1daada80b87631aff3968f9674aa066f3d972915` | Inspeção da ausência de candidato congelado e de matriz nova | I-02, I-04, I-19, I-63 | Doze células do candidato e corpus afetado não executados; a reprovação baseline de AC-04 permanece | UNVERIFIED |
| AC-10 | `18bfd32bd2eb3bfb911daa52fcbfa642d280e089bb332a3755082a94f963846e` | Revisão independente das cláusulas afetadas e documentos sucessores; integração dos gates focados | I-01, I-02, I-03, I-04, I-19, I-37, I-38, I-45, I-49, I-61, I-62, I-63, I-64, I-65, I-66 | Conjunto obrigatório não satisfeito: Q08 reprovado e Q10 inconclusivo. Estados preservam falhas e distinguem revisão textual, autorização, execução e aceite | REJECTED |

I-62 é saída derivada de `python3 -B /tmp/ox-f0-r2-verify-observe.py`, exit 0, depois copiada sem alteração; método arquivado I-61. O verificador recompôs textos, seleção e matching por método distinto, conferiu os corpos contra a árvore e o archive exato contra o lock. Não reexecutou coleta pública nem Cargo metadata, não reabriu todos os manifests/notices de terceiros e não repetiu GUI/benchmarks. I-46/I-50 e listas derivadas registram os bytes arquivados; `evidence --check` não recompõe geradores nem percorre automaticamente seus membros. Seus limites não são convertidos em aprovação.

### 9. Fechamento

- Documentação: spec f0-gate e decisões abertas atualizadas com revisão transitiva executada, lacuna exata preservada, Q08 baseline reprovado e gates de retomada; relatórios r2 reproduzíveis e parecer independente arquivados.
- `sdd/project.md`: atualizado pela raiz antes dos hashes; distingue fontes textuais autorizadas, aquisição de pacote ainda não autorizada, diagnóstico e produto não integrado.
- Inputs da seção 8 alterados no fechamento: documentos sucessores I-64/I-65/I-66; parecer I-63 congelado após revisão documental. Os hashes anteriores foram preservados. Nenhuma alteração posterior à gravação final será promovida sem reobservação.
- Checks de governança: `python3 sdd/tools/sddtask.py evidence --task FECHAMENTO-F0-20261201 --write` exit 0 (33 células preenchidas); `--check --require-all` exit 0 (81 verificações, zero problema); `python3 sdd/tools/validate.py --root . --task FECHAMENTO-F0-20261201 --matrix` exit 0; chamada direta de `validate.spec_errors(Path("sdd/specs/f0-gate.md"))` exit 0; `git --no-optional-locks diff --check --` com os cinco caminhos alterados desta rodada exit 0. Alcance focado na task, spec f0-gate, autoridades, skills nomeadas e inputs explícitos. Sem enumeração global, verificação completa, automate ou material POL-11. Esses checks conferem estrutura/bytes, não removem as falhas de produto.
- Pendências: obter notice/fonte suficiente da publicação exata ou disposição expressa aplicável; alternativamente autorizar aquisição e qualificar outra fonte. Depois qualificar candidato isolado, reavaliar grafo, equivalência e doze células; promoção ao produto exige decisão aplicável. A consulta de autorização de aquisição feita pela raiz permanecia sem resposta ao encerrar esta rodada; ausência de resposta não autoriza download.
- Auditoria independente posterior do mantenedor: pendente, não acionada pelo executor; o parecer técnico de contexto novo não a substitui. Nenhum stage, commit ou publicação.
- Estado final: incompleta — AC-01–03 APPROVED preservados; AC-04/05/10 REJECTED, AC-06/07 INCONCLUSIVE, AC-08/09 UNVERIFIED. A etapa documental autorizada foi executada; a regra de conclusão F0 não foi cumprida.

## Revisão r3 — 2026-12-01

Motivo: o usuário respondeu “execute” à proposta de adquirir exclusivamente `iced_tiny_skia 0.14.0` do crates.io, qualificar a procedência e ensaiar a união de damage em cópia descartável, seguida de equivalência e doze células GUI. A autorização sucede a pendência de aquisição da r2; não promove a dependência ao produto.

### 1. Prompt

#### 1 - Objetivos

Testar em cópia descartável se `iced_tiny_skia 0.14.0` com a correção focal de união de damage é um candidato apto a resolver as lacunas F0, distinguindo versão, correção, instrumentação e produto adotado.

#### 2 - Requisitos

- Adquirir somente o archive exato autorizado e consultar dados textuais públicos oficiais; vincular checksum, VCS, fontes, notice e grafo resolvido.
- Comparar a baseline 0.14.1, o 0.14.0 sem correção e o 0.14.0 corrigido, em cópias delimitadas, com funções, teclado, composição e orçamento observados.
- Preservar AC-01–10 e observações base/r1/r2. Os critérios experimentais abaixo alimentam AC-06–10 sem converter o experimento em adoção ou fechamento do produto.

#### 3 - Restrições

- POL-05/06/10/11, RQ-01/03, ADR F0 e envelope adotado. Caminhos permitidos explícitos em cada ferramenta; nenhum acesso direto ou indireto ao conteúdo vedado.
- Fontes, manifests e Cargo.lock canônicos intactos. Sem outros pacotes, instalação de ferramentas, stage/commit/push, publicação, verificação completa ou persistência.
- A fonte qualificada para ensaio isolado não implica promoção. Limitação de adoção não impede testes reversíveis autorizados; impedimento técnico é registrado com seu alcance.

#### 4 - Critérios de Aceitação

- AC-11: O candidato experimental tem origem, notice e grafo atribuíveis | método: conferir SHA-256 do archive com índice oficial, VCS/manifests, LICENSE no commit exato e inventário/risco do grafo, oráculo: fontes primárias identificadas e Q10 do ADR F0 | esperado: publicação e notice vinculados à fonte, patch e candidato por digest; grafo e riscos aplicáveis dispostos, com limites de adoção explícitos.
- AC-12: A versão e a correção preservam as funções e composição exercitadas | método: compilar offline com toolchain pinado e lock de cada variante, comparar testes, jornadas, teclado e pixels/recorte/composição nas três variantes, oráculo: ADR F0, DESIGN e contratos existentes | esperado: regressões afetadas passam, divergências sustentadas pelo oráculo e nenhuma violação de preservação; limitações de observação permanecem explícitas.
- AC-13: O candidato congelado atende aos limites nas doze células GUI | método: executar três warmups, vinte amostras e três janelas ociosas por célula Wayland/X11, com recomposição independente e corpus backend/histórico quando impactado, oráculo: ADR F0 e AC-04 | esperado: resposta ≤120 ms, frame cliente ≤125 ms, RSS ≤64 MiB e CPU ≤5% em cada janela, sem célula ausente e com os limites afetados de backend/histórico preservados.
- AC-14: O resultado experimental é reproduzível e fundamenta a recomendação sobre o candidato | método: parecer independente, rastreabilidade e gates SDD focados, oráculo: GOV-05 e workflow | esperado: vereditos atuais, fontes/logs/digests/grafo reproduzíveis, recomendação fundamentada de aptidão ou inaptidão e zero falhas estruturais; o estado F0 distingue experimento de produto.

#### 5 - Entrega

Revisão r3, artefatos reproduzíveis e estado atualizados com falhas e bloqueadores. Regra de conclusão: o experimento só recebe recomendação de aptidão com AC-11–13 aprovados e revisão independente suficiente; a entrega documental de resultado negativo pode satisfazer AC-14, mas não fecha F0. O fechamento F0 continua exigindo todas as cláusulas obrigatórias e decisões aplicáveis ao produto.

### 2. Esclarecimentos

Não há pergunta essencial pendente para o experimento. “Execute” autoriza a aquisição específica e a cópia descartável. SUPOSIÇÃO: conservar fixture, envelope, perfis e instrumentos adotados, explicitando qualquer diferença controlada.

### 3. Especificação

Motivação: separar o efeito da versão do renderizador do efeito da união de regiões. Atores: raiz adquire fontes e opera GUI; implementador produz cópias e artefatos; verificador independente observa; orquestrador integra o registro.

- REQ-11: Identificar publicação, índice oficial, VCS, notice da revisão exata e diferenças/riscos do grafo efetivo, separando ensaio de adoção.
- REQ-12: Comparar A=0.14.1, B=0.14.0 puro e C=0.14.0 com união focal, mantendo aplicativo, toolchain, perfil, fixtures e instrumentação comuns; verificar build, comportamento, teclado e composição.
- REQ-13: Medir C nas doze células adotadas e controles contemporâneos A/B/C nas duas células X11 antes falhas, preservando observações e limites.
- REQ-14: Fundamentar a recomendação experimental por revisão independente e refletir o efeito real sobre F0, sem substituir promoção ou aprovação do produto.
- AC-11 → REQ-11
- AC-12 → REQ-12
- AC-13 → REQ-13
- AC-14 → REQ-14

Cenários rejeitados: checksum upstream atribuído ao patch, alteração silenciosa de perfil, clone legado mutável como candidato, tolerância global ocultando clipping/foco, piloto como matriz e impedimento de adoção usado para omitir ensaio autorizado. Spec viva: `sdd/specs/f0-gate.md`; nenhuma modificação das cláusulas obrigatórias.

### 4. Plano

Planejador independente `plan_r3`, contexto novo, somente leitura. Etapas 3–6 propostas por esse papel; matriz canônica executada pelo escritor após integração.

| Decisão | REQ | Escolha | Alternativa descartada e motivo |
|---|---|---|---|
| D-12 | REQ-11 | Identificar archive, VCS, direitos e grafo separadamente | MIT declarado ou notice vizinho não atribui o texto à revisão exata |
| D-13 | REQ-12 | Cópias A/B/C delimitadas, instrumentação comum e bindings pré/pós | Comparar só baseline e patch confunde versão e correção |
| D-14 | REQ-12 | União após damage::group, casos zero/um preservados, ordem de clear/desenho/present conservada | Full redraw ou perfil diferente adiciona mecanismo sem necessidade demonstrada |
| D-15 | REQ-12 | Domínio/interação e pixels locais em estados equivalentes, incluindo gaps, clip e alfa | Contenção geométrica e screenshot global não provam composição |
| D-16 | REQ-13 | Controles A/B/C nas células críticas, matriz integral C e corpus backend/histórico afetado | Piloto não cobre regressões; 36 células integrais não são necessárias para medir C |
| D-17 | REQ-14 | Parecer independente; recomendação experimental separada da adoção/F0 | Resultado positivo em cópia não modifica o produto canônico |

Skills lidas:

| SKILL.md | Motivo | Contribuição |
|---|---|---|
| `.codex/skills/software-testing/SKILL.md` | planejador e orquestrador | Casos, oráculos e limites da regressão visual |
| `.codex/skills/performance-engineering/SKILL.md` | planejador e orquestrador | Comparação controlada, corpus e fronteiras de medição |
| `.codex/skills/software-delivery/SKILL.md` | planejador | Procedência e confiança dos inputs de build |
| `.codex/skills/rust/SKILL.md` | planejador | Cópias, toolchain e checks offline |
| `.codex/skills/autonomous-verification-engineering/SKILL.md` | orquestrador | Autorização, execução e aceite separados; evidência independente |

### 5. Itens de trabalho

Prefixo `sdd/tasks/FECHAMENTO-F0-20261201/r3/`; cópia de trabalho nova `/tmp/ox-f0-r3-candidate-*`, nominalmente registrada antes de executar. Um dono por caminho. A raiz tem escrita exclusiva de `r3/origin/` e `r3/gui/`.

| Item | D | Arquivos (dono) | Depende de | Teste | Pronto quando | Skill |
|---|---|---|---|---|---|---|
| T-14 | D-12 | r3/origin/ (raiz); r3/dependencies/ (implementador-r3) | gate r3 e insumos adquiridos | Archive/índice/VCS/notice e grafo/advisories AC-11 | Identidades/diffs/limites reproduzíveis | `software-delivery` |
| T-15 | D-13 | r3/candidate/ e cópias A/B/C (implementador-r3) | gate r3 e archive identificado | metadata/build/check/fmt/Clippy/test offline AC-12 | Binários e locks congelados, variantes atribuíveis | `rust` |
| T-16 | D-14 | patch e testes de geometria em r3/candidate/ (implementador-r3) | T-15 preparo das cópias | Vazio/uma/sobrepostas/disjuntas/clip/fracionárias/viewport AC-12 | Patch mínimo identificado e casos passam | `rust` |
| T-17 | D-15 | r3/equivalence/ (implementador-r3); r3/gui/ operação (raiz) | T-15, T-16 | Jornadas, teclado, scroll, clipping, alfa e pixels A/B/C AC-12 | Diferenças locais examinadas e estados correlacionados | `software-testing` |
| T-18 | D-16 | r3/gui/ e operação (raiz); r3/measurements/ (implementador-r3) | T-15 e estados mensuráveis T-17 | Controles críticos A/B/C e doze células C AC-13 | Todas observadas, contagens e falhas preservadas | `performance-engineering` |
| T-19 | D-16 | r3/backend-history/ (implementador-r3) | T-15 | Corpus backend/histórico adotado ou análise fundamentada de não impacto AC-13 | Regressões afetadas vinculadas ao candidato | `performance-engineering` |
| T-20 | D-17 | r3/verification/ (verificador independente) | T-14–19 conforme AC | Recomposição e revisão dos ACs/cláusulas AC-14 | Parecer por critério com inputs e limites | `software-testing` |
| T-21 | D-17 | task/spec/open-questions (orquestrador); project.md (raiz) | T-20 | Matriz, spec focada e evidence AC-14 | Estados coerentes e gates focados exit 0 | `autonomous-verification-engineering` |

T-15–19 não dependem de promoção ou disposição completa para adoção. Dependem de insumos identificados, cópia permitida, build e precondições técnicas. Falha funcional pode limitar representatividade da medição; deve ser registrada. GUI exclusiva da raiz em sessões próprias Mutter/bus/PipeWire, Xwayland com Xauthority exclusivo e TCP desligado, monitor 2400×1800. Não há acesso à sessão gráfica do usuário. Launchers/copias r3 substituem hardcodes antigos; nenhum prepare legado modifica clones anteriores.

### 6. Coerência

Alcance conferido de validate.py/sddtask.py: task nomeada, autoridades estruturais, existência das skills nomeadas e inputs explicitamente referenciados. Sem enumeração de outras tasks/specs ou conteúdo vedado. `python3 sdd/tools/validate.py --root . --task FECHAMENTO-F0-20261201 --matrix` exit 0: quatorze REQ/AC ligados a dezessete decisões e vinte e um itens. Nenhum conflito com POL/GOV/RQ identificado no escopo experimental.

### 7. Execução

Aquisição exata pela raiz em `/tmp/ox-f0-r3-origin-iN6qcGOQ/`, separada do produto e dos caches de pacotes. Após o gate estrutural exit 0, implementador `candidate_r3` recebeu as cópias/patch/instrumentos e relatórios de T-14–19, exceto origem e GUI de autoria exclusiva da raiz. O implementador não opera sessões gráficas nem modifica a task. Binários congelados são entregues à raiz antes das medições; autoria e resultados finais serão registrados por item.

T-14 origem: archive 0.14.0 adquirido da URL oficial e checksum confrontado com índice crates.io. Metadados VCS apontam para `3997291f318a8bc06fa522f5579836fb3feb94df/tiny_skia`. A raiz obteve o LICENSE e o manifesto raiz desse commit e vinculou-os à árvore Git `a62bb0d2cffc7a0f747090fd074cc54f46aa4846`. O archive tem quinze membros e não inclui LICENSE; a atribuição usa os blobs da revisão exata, a licença herdada do workspace e o manifesto normalizado. API suplementar crates.io retornou HTTP 403; os endpoints necessários do archive, índice e GitHub retornaram HTTP 200. A tentativa inicial pelo alias de árvore falhou uma asserção; a coleta final usa o ID real da árvore e preserva essa distinção.

Verificador `verify_r3`, contexto independente, recompôs 211 objetos de árvore a partir das 786 entradas completas, conferiu commit→tree, onze fontes Rust, Cargo.toml.orig, manifesto raiz e LICENSE como blobs Git, checksum do archive e dez dependências/features. Método próprio `r3/verification/reobserve_origin.py`, exit 0; não executou o script produtor como oráculo. A primeira versão do método exigia um título ausente no texto MIT; essa asserção foi corrigida para o copyright e as permissões efetivamente presentes, sem alterar o texto oficial. Resultado em `r3/verification/origin-independent.json`; o grafo e os bindings finais são avaliados nas observações abaixo.

| Item | Resultado/arquivos | Comandos e exits | Limites |
|---|---|---|---|
| T-14 | r3/origin/ e r3/dependencies/ | Replay de origem, comparação de grafos e revisão RustSec offline: exit 0 | Grafo Linux 213 nós; normalizadas só identidades de renderer/path. Mudanças windows-sys iguais A/B/C atribuídas a cfg(windows), fora das arestas Linux. Não resolve notice canônico 0.14.1 |
| T-15 | r3/candidate/, cópias A/B/C em /tmp/ox-f0-r3-candidate-0v4c_8ho | resolve/metadata/build/check/Clippy/test offline: exit 0 por variante; 106 testes passam/7 ignorados no agregado | fmt workspace exit 1 no mesmo trecho instrumental herdado A/B/C; fmt dos arquivos alterados exit 0. Testes gráficos ignorados não contam como executados |
| T-16 | Patch mínimo e testes do compositor em r3/candidate/ | Geometria final e Clippy do vendor com testes: exit 0 | Primeiro teste esperava separação que damage::group já unia pelo limiar de área; expectativa cfg(test) corrigida, helper runtime preservado |
| T-17 offscreen | r3/equivalence/ e oráculo afim explícito | Corpus/final e recomposição de pixels: executados; equivalência C falsa | União real C coincide com full de C nas quatro escalas, mas B/C falham contra cena em coordenadas explícitas; A passa. Oráculo não relaxado |
| T-17 nativo | r3/gui/journeys/, focus/ e journey-comparisons.json | A/B: três X11 e jornada Wayland exit 0; C: dois X11 exit 0, teclado exit 101; Wayland exit 0 | Shift físico confirmado; A/B restauram pixels exatos, C tem 490 pixels divergentes/max 1 canal. Não prova isoladamente perda semântica de foco |
| T-18 | r3/gui/measurement-report.md, measurements/ e r3/measurements/ | Coletas C X11/Wayland e controles A/B: exit 0; sumarização de orçamento Wayland: exit 1 | C passa 11/12; Wayland 200%/900×700 resposta 120,925719 ms. Janela sem Cargo concorrente; nenhuma amostra válida removida |
| T-19 | r3/backend-history/impact.json | Comparação de fontes/arestas e seis fixtures binárias: exit 0 | Sem caminho backend/histórico alterado; corpus anterior preservado, nenhuma medição nova alegada |
| T-20 | r3/verification/ | Métodos independentes, metadata A/B/C e recomposição de dezesseis células: exit 0; replay renderer A/B/C: 0/101/0 | Metadata reexecutada idêntica aos bytes arquivados; sessenta RGBA novos idênticos. Recompôs 31 advisories/33 comparações, com exceção ttf-parser existente |
| T-21 | r3/clause-successor.md, spec f0-gate, open-questions, task e project.md | Documentos atualizados; gates finais registrados na seção 9 | Produto permanece incompleto; candidato rejeitado na equivalência e no orçamento |

O corpus afim detectou diferenças B/C de 2.542/5.096/7.207/13.130 pixels em 100/125/150/200%, contra zero em A. A ordem de transformação e o clipping de grupos da versão 0.14.0 são distintos da 0.14.1; o código de 0.14.0 não aplica a transformação ao clip do grupo. O ensaio registra a divergência por cena/escala e bounding box, com comparação exata, sem máscaras ou tolerância global. B agrupado também difere de seu full em 108 pixels a 125%; C união corrige esse efeito incremental, conservando a regressão da versão. Testes e observações iniciais falhos foram preservados.

Matriz C: seis X11 e cinco Wayland passam; todas as doze células têm três aquecimentos, vinte respostas/frames correlacionados e três janelas de CPU de pelo menos dez segundos. Máximos X11: resposta 94,834116 ms, frame cliente 61,087881 ms, RSS 40.672 KiB. Máximos Wayland: resposta 120,925719 ms, frame 99,174054 ms, RSS 55.620 KiB; a resposta de 200%/900×700 ultrapassa 120 ms. CPU ociosa amostrada foi 0% em todas as janelas. O retorno draw/present do cliente não mede scanout físico.

Controles X11 contemporâneos de 900×700 separam versão e patch: a 150%, respostas máximas A/B/C de 122,087471/133,768501/63,664884 ms; a 200%, 212,148060/208,393763/94,834116 ms. A/B conservam falhas de orçamento, e a união reduz o custo nesse corpus, sem satisfazer a equivalência nem toda a matriz Wayland. Coleta sequencial na ordem C X11, C Wayland, A crítico e B crítico; não houve alternância completa de ordem, portanto a comparação não elimina toda influência temporal do host. A raiz congelou e conferiu 64 arquivos de medições em `r3/gui/measurements/manifest.json`; os brutos externos maiores permanecem identificados no manifesto. Não foi feito rerun para substituir a amostra Wayland reprovada.

Native harness no clone passou a escolher o executável frozen por `OX_F0_BINARY`, evitando o `debug/ox` mutável do target compartilhado. Duas substituições instrumentais, incluindo a localização de fixtures de cancelamento, estão no diff registrado. Binários/fixtures foram congelados antes das jornadas. Adições posteriores `cfg(test)`, formatação e notices têm bindings separados; o postcheck confirma todos os frozen A/B/C e o piloto anterior intactos. Não se declara que fontes pós-build tenham os mesmos bytes das fontes do build.

O import do comparador RustSec gerou inadvertidamente um bytecode em `r2/dependencies/__pycache__/review.cpython-313.pyc`. O implementador informou o efeito e recebeu atribuição nominal para remover somente esse arquivo recém-gerado após conferir tipo/mtime, preservando diretório e demais membros. O fonte r2 conservou seu hash. A correção e a prevenção por `sys.dont_write_bytecode` estão em `r3/candidate/bytecode-correction.json`; nenhum fonte ou relatório anterior foi sobrescrito.

### 8. Validação

Contexto independente `verify_r3`. Observações base/r1/r2 permanecem preservadas. AC-01–04 e AC-06/07 conservam observações e inputs canônicos anteriores; as linhas abaixo sucedem somente os critérios afetados. Inputs documentais I-64–66 não são renovados: os sucessores são I-98–100. O arquivo da task não é input de si mesmo.

| Input | Caminho ou saída | Papel | SHA-256 |
|---|---|---|---|
| I-72 | `sdd/tasks/FECHAMENTO-F0-20261201/r3/origin/report.md` | material | `e259f5c03c6194a65b706010b7926097cf5b43455f2e690bb788fef6582b7920` |
| I-73 | `sdd/tasks/FECHAMENTO-F0-20261201/r3/origin/upstream-bindings.json` | material | `733399c29b0d84c5c86d7c5d75e6c944166085f1aef6edb9041ce2ff389e217b` |
| I-74 | `sdd/tasks/FECHAMENTO-F0-20261201/r3/origin/registry-index.jsonl` | oráculo | `30035d2f35919952b8ad39d14e098312b3d92933bf9d10251c49bff94c1a58b8` |
| I-75 | `sdd/tasks/FECHAMENTO-F0-20261201/r3/origin/upstream-LICENSE` | oráculo | `fc9086ba4eba4b77e4c603906362742bc3715ffa2c7810c6074fe7780d3a0398` |
| I-76 | `sdd/tasks/FECHAMENTO-F0-20261201/r3/origin/upstream-commit.json` | oráculo | `97c4bbd859403fd3938788e5b6901b30e4d89180e5cce45475729a4d874b993d` |
| I-77 | `sdd/tasks/FECHAMENTO-F0-20261201/r3/origin/upstream-tree-object.json` | oráculo | `bced492cdb53b5bea69521e77d3fa23d29707562157b5139778ff3389d1b442d` |
| I-78 | `sdd/tasks/FECHAMENTO-F0-20261201/r3/verification/reobserve_origin.py` | oráculo | `3032acce06a853a174a86b80bcaee8557d81bf843d82f26dd525f866f2d2ed6c` |
| I-79 | `sdd/tasks/FECHAMENTO-F0-20261201/r3/verification/origin-independent.json` | material | `1734157b30beaf7b4e5155a3b58e546acc3eb183571f0fd0f1e7b126db47477e` |
| I-80 | `sdd/tasks/FECHAMENTO-F0-20261201/r3/candidate/report.md` | material | `3f9b46de798f75ac81aaf88a6c09a020bc95d0270de29d8f7be2abf6e543b749` |
| I-81 | `sdd/tasks/FECHAMENTO-F0-20261201/r3/candidate/artifact-inventory.json` | configuração | `1532c5439b073fa0b039d46291dd5fec9c933b3e95f2c1d8a3efdb4cff5f48dc` |
| I-82 | `sdd/tasks/FECHAMENTO-F0-20261201/r3/candidate/C-artifact.json` | configuração | `13a3dda6c6bcf26e033b20c751f4203c7273286bd25d0329a91959c4c0d575c4` |
| I-83 | `sdd/tasks/FECHAMENTO-F0-20261201/r3/dependencies/graph-summary.json` | material | `b788917accd99acfdcb12ee806dcd701fa27a330bd6f31932138d564c41ad4b2` |
| I-84 | `sdd/tasks/FECHAMENTO-F0-20261201/r3/dependencies/rustsec-review.json` | material | `ea06d49342e055547a759abd4f28bf2312703275014268c875acccb3233b8224` |
| I-85 | `sdd/tasks/FECHAMENTO-F0-20261201/r3/verification/advisories-independent.json` | material | `655b4192c484f3f3ebe6f27af42fd07ea61612478eb2707e7ffa79b2e1afb722` |
| I-86 | `sdd/tasks/FECHAMENTO-F0-20261201/r3/equivalence/offscreen.rs` | oráculo | `fd81dc5ffdd3683e2d94887938c912fa09f9d90c473e0e24183f4e483d8d1a12` |
| I-87 | `sdd/tasks/FECHAMENTO-F0-20261201/r3/equivalence/result.json` | material | `bd3f7424cf541f2b4060258210683b86ab9bac9f57ffae3a55dcfad895e3702d` |
| I-88 | `sdd/tasks/FECHAMENTO-F0-20261201/r3/verification/raster-independent.json` | material | `256852881dcefea087bd12695eaa9920253d0cb0f18adb0db6cfa517e81bf475` |
| I-89 | `sdd/tasks/FECHAMENTO-F0-20261201/r3/gui/journey-report.md` | material | `eb1e19f870e47f011612c8b28a90595db3c14ba86264eb633e31140e632c8e0f` |
| I-90 | `sdd/tasks/FECHAMENTO-F0-20261201/r3/gui/journeys/manifest.json` | configuração | `05332b1bdfae95ce28652ef95364c77ae349c05308b74d32b9c424ed354540a1` |
| I-91 | `sdd/tasks/FECHAMENTO-F0-20261201/r3/verification/focus-independent.json` | material | `ea1db39a84681d69cf9dc22e9ad99d6eec756c125c883b2aaaadab4274aa66c7` |
| I-92 | `sdd/tasks/FECHAMENTO-F0-20261201/r3/measurements/report.md` | material | `fb92229d7a10925cd8e72328981e8a95ec0e22c120e168155fcf61c239645e30` |
| I-93 | `sdd/tasks/FECHAMENTO-F0-20261201/r3/verification/C-x11-independent.json` | material | `ae5e06374fef73d0eb13b06d93add3f78d89eca4f3800ef75c1aef64c063beae` |
| I-94 | `sdd/tasks/FECHAMENTO-F0-20261201/r3/verification/C-wayland-independent.json` | material | `6ef14c1a6fb1e8c75a31e9fae7c37120e74a74edc78ad6a5d3f4d0a71cfd76eb` |
| I-95 | `sdd/tasks/FECHAMENTO-F0-20261201/r3/backend-history/impact.json` | material | `59c4e01a98dcd2575988e5e761fb89b4dee92633988c8fc82ccd7b91e2e3ca7e` |
| I-96 | `sdd/tasks/FECHAMENTO-F0-20261201/r3/verification/review.md` | material | `290871c91903b064049dcff42bf2a442136479cd2aff45577b44891a0a4f3cb4` |
| I-97 | `sdd/tasks/FECHAMENTO-F0-20261201/r3/clause-successor.md` | material | `3a310535197c3ba142ffc49eaedb5a77e63918e836b74f5c4b63abf88657613d` |
| I-98 | `sdd/specs/f0-gate.md` | material | `a5e806adb4face15ee024e9dc0051dba67eb51d2b4e13984e6422a5224a5530e` |
| I-99 | `docs/decisions/open-questions.md` | material | `83fe37efff66b3a928517f20255910ba4e70c69165c89148ead2f9f7ee98ff66` |
| I-100 | `sdd/project.md` | configuração | `764d00edb284607824aee0c69912ffeca396629fd34c8c98be0768ab013f3d4e` |
| I-101 | `sdd/tasks/FECHAMENTO-F0-20261201/r3/candidate/runtime-compositor.diff` | material | `c9d2ac9cdaf63f470bf634f63e1fa0390c8e18f159fe01f6675eaa20ac0e153e` |
| I-102 | `sdd/tasks/FECHAMENTO-F0-20261201/r3/verification/reobserve_measurements.py` | oráculo | `2406216301a249ea3c07e6b2e04904cbefe11a699d221a607208499aa88d96e3` |
| I-103 | `sdd/tasks/FECHAMENTO-F0-20261201/r3/gui/run_native.py` | oráculo | `621e6def85b4cefa1422ffcf823205a43682dd2087a9c5530ac55a28bb8b5055` |
| I-104 | `sdd/tasks/FECHAMENTO-F0-20261201/r3/candidate/checks-summary.json` | material | `e0b907a9d717912f7d3c5f407c9a53dc29c437af51ff21b1a4c46cb9594cd3df` |
| I-105 | `sdd/workflow.md` | oráculo | `f468bf801c103f5265323301168c1622e858b1aec05a03338baa32e2a0734592` |
| I-106 | `sdd/tasks/FECHAMENTO-F0-20261201/r3/gui/measurements/manifest.json` | configuração | `268d772420458e226a375f86d41c4afff4ea777feec3346b93a1d7e5bab13a7e` |
| I-107 | `sdd/tasks/FECHAMENTO-F0-20261201/r3/gui/measurement-report.md` | material | `9c421217b5d2c7eafdd839d9f1302ec4cac522b26ddbddedb372353f1aaae5f4` |
| I-108 | `sdd/tasks/FECHAMENTO-F0-20261201/r3/verification/candidate-independent.json` | material | `1c6de1640069aacb90cc8a5471b0947182c8cb063274ef341ae1f1153abde6da` |
| I-109 | `sdd/tasks/FECHAMENTO-F0-20261201/r3/verification/renderer-replay-independent.json` | material | `9b5bff66b3f80a1c04a16a7556ab2991e28bc9e2f8a30b628cc501b670e92c41` |
| I-110 | `sdd/tasks/FECHAMENTO-F0-20261201/r3/verification/metadata-replay-independent.json` | material | `b193b35c3268b09bbf6ac695fdb448a373b48d32581db79e9630ee21301abd92` |
| I-111 | `sdd/tasks/FECHAMENTO-F0-20261201/r3/verification/measurements-independent.json` | material | `550f44b2a6297efb757aa620d792f958ec45b9e664e76eaae4465294c836416e` |
| I-112 | `sdd/tasks/FECHAMENTO-F0-20261201/r3/measurements/final-summary.json` | material | `b794bc4878899542f8dc8cab5a8b6d6678b5327f6ca7c091bba71b0c6a6bd7d8` |
| I-113 | `sdd/tasks/FECHAMENTO-F0-20261201/r3/verification/impact-independent.json` | material | `696925f69f7526889e4bd2763d5b8332f6db17d917777d2ed97c200380b9b6ca` |
| I-114 | `sdd/tasks/FECHAMENTO-F0-20261201/r3/verification/reobserve_raster.py` | oráculo | `c21543cb209b0b993094e0cab5b839127ddbfc66112199df6b0426a69f56aa6a` |
| I-115 | `sdd/tasks/FECHAMENTO-F0-20261201/r3/verification/reobserve_focus.py` | oráculo | `c9034e5b4611ed26f59b263342ae173c0630eb2b20ff1518573f775febb21db2` |
| I-116 | `sdd/tasks/FECHAMENTO-F0-20261201/r3/verification/reobserve_advisories.py` | oráculo | `26de48dae4afed83d51fcbaef9f07dbeed49d66e36564b445f7649dabbfa2118` |
| I-117 | `sdd/tasks/FECHAMENTO-F0-20261201/r3/verification/replay_renderer.py` | oráculo | `8e597c8a66541b98f31b8a56113ddc205e33ebf33fb9c714369c9bf3adb64438` |

| AC | Critério (SHA-256) | Método executado | Inputs | Resultado observado | Estado |
|---|---|---|---|---|---|
| AC-05 | `54021f6c0907d012a5529097ee3bb9349487ddbecf6e5d1ad53d7cfa91b5f41d` | Revisão independente das vinte cláusulas e documentos sucessores, com distinção produto/candidato | I-01, I-02, I-03, I-96, I-97, I-98, I-99, I-100, I-105 | Q08 do produto permanece reprovado e Q10 inconclusivo; experimento C tem falhas próprias de equivalência e orçamento. Gates documentais não removem essas falhas | REJECTED |
| AC-08 | `05864496b79e747b3d88bfa3ebf330bf03ca4d98cec99b3cd822ecdbce80d37a` | Inspeção do patch real, fontes/consumidores, corpus afim A/B/C, replay e recomposição de pixels e jornadas nativas | I-02, I-80, I-81, I-82, I-86, I-87, I-88, I-89, I-90, I-91, I-96, I-101, I-103, I-104, I-108, I-109, I-114, I-115, I-117 | C união coincide com full C, mas B/C falham contra oráculo afim nas quatro escalas; A coincide. Foco X11 C também reprova igualdade exata. C não preserva a composição exigida | REJECTED |
| AC-09 | `74b869805c396c334aed609e1daada80b87631aff3968f9674aa066f3d972915` | Recomposição independente dos brutos de doze células, respostas/frames por PID/geometria, RSS e CPU; análise de não impacto backend/histórico | I-02, I-04, I-82, I-92, I-93, I-94, I-95, I-96, I-102, I-106, I-107 | C passa onze células; Wayland 200%/900×700 atinge 120,925719 ms de resposta contra máximo 120 ms. Contagens completas e amostra válida preservada. Não é medição do produto canônico | REJECTED |
| AC-10 | `18bfd32bd2eb3bfb911daa52fcbfa642d280e089bb332a3755082a94f963846e` | Revisão por cláusula, integração de evidência e estados documentais com gates focados | I-01, I-02, I-03, I-96, I-97, I-98, I-99, I-100, I-105 | Conjunto obrigatório do produto não satisfeito; recomendação negativa sobre C não fecha F0 nem resolve fonte canônica | REJECTED |
| AC-11 | `c3ee2622b6dae5cdaa1a40cab309e547518017c5bcb3328690c84a30fefd1455` | Recomposição independente de archive/índice, objetos Git, licença herdada e advisories; metadata A/B/C reexecutada offline e bindings reconferidos | I-02, I-54, I-55, I-68, I-72, I-73, I-74, I-75, I-76, I-77, I-78, I-79, I-80, I-81, I-83, I-84, I-85, I-96, I-101, I-108, I-110, I-116 | Publicação e notice exatos atribuídos; grafo Linux e riscos dispostos no envelope experimental. Notice copiado B/C e identidades próprios conferidos. Não resolve 0.14.1 canônico nem autoriza promoção/distribuição | APPROVED |
| AC-12 | `cba83796c487db4c855651411b6ddbf24cba9194aec94f37625ac6c7c25542cb` | Checks offline inspecionados, inspeção real de código e oráculos, replay de executáveis renderer, jornadas e recomposição independente de RGBA/PNG | I-02, I-80, I-81, I-82, I-86, I-87, I-88, I-89, I-90, I-91, I-96, I-101, I-103, I-104, I-108, I-109, I-114, I-115, I-117 | B/C divergem 2.542/5.096/7.207/13.130 pixels do oráculo afim nas escalas 100/125/150/200%; A coincide. União não corrige a regressão da versão; foco C falha no oráculo exato. Replay gerou sessenta RGBA idênticos | REJECTED |
| AC-13 | `b7f1023ac7a320f65982527d35f4c0b38f79e31d14409616a332f7858d5549d7` | Recomposição própria de doze células GUI, controles A/B e análise de fontes/arestas backend/histórico | I-02, I-04, I-82, I-92, I-93, I-94, I-95, I-96, I-102, I-106, I-107, I-108, I-111, I-112, I-113 | Onze de doze células passam; resposta Wayland máxima 120,925719 ms excede 120 ms. Nenhuma amostra válida removida; sem novo timing backend/histórico não impactado | REJECTED |
| AC-14 | `342e3df5f2d386b82a999c9318fdf8c2539d4efc55b499e219d3be6649901047` | Parecer independente, replays e recomposições, revisão documental e gates focados registrados na seção 9 pelo escritor | I-02, I-72, I-80, I-81, I-92, I-96, I-97, I-98, I-99, I-100, I-105, I-106, I-107, I-108, I-109, I-110, I-111, I-112, I-113 | Experimento entregue com recomendação de inaptidão por equivalência e orçamento, preservando produto e falhas. Evidência atual distingue reexecução, recomposição e limites de replay externo; não fecha F0 | APPROVED |

Outputs derivados registram métodos e hashes nos manifestos/relatórios respectivos. `evidence` confere os bytes arquivados; não recompõe listas nem executa benchmarks. O verificador recompôs objetos Git, advisories, raster, foco e métricas por métodos próprios. A seção final do parecer distingue reexecução de testes, resolução Cargo, recomposição e mera inspeção de logs. Fontes de teste pós-build e executáveis frozen têm vínculos separados. Archive e executáveis externos permanecem em caminhos descartáveis identificados; um replay futuro requer preservação desses arquivos ou reaquisição/rebuild autorizados, sem alegar reprodução offline somente do repositório.

### 9. Fechamento

- Documentação: spec f0-gate, decisões abertas e sucessor das vinte cláusulas atualizados. Relatórios de origem, candidato, equivalência, matriz, controles e parecer independente preservam falhas e limites. Nenhum layout foi criado ou alterado no produto; o parecer visual anterior não foi renovado pelo experimento técnico.
- `sdd/project.md`: atualizado pela raiz antes dos hashes finais, com autorização exata de aquisição, candidato inapto, onze de doze células e F0 aberto. Persistência continua dependente do F0.
- Inputs da seção 8 alterados no fechamento: documentos I-98–100 e novos artefatos r3 têm identidades próprias; hashes e observações anteriores preservados. Fontes/testes pós-build e executáveis frozen são distinguidos, e replays independentes registram seus limites.
- Checks de governança: `python3 sdd/tools/sddtask.py evidence --task FECHAMENTO-F0-20261201 --write` exit 0, 54 células preenchidas; `--check --require-all` exit 0, zero problemas em 131 verificações. `python3 sdd/tools/validate.py --root . --task FECHAMENTO-F0-20261201 --matrix` exit 0. Chamada direta de `validate.spec_errors(Path("sdd/specs/f0-gate.md"))` exit 0; `git --no-optional-locks diff --check --` nos caminhos documentais atribuídos exit 0. Alcance previamente inspecionado e restrito à task nomeada, spec F0, autoridades comuns, skills nomeadas e inputs explícitos. Nenhum check global, automate ou verificação completa. Os gates conferem estrutura/atualidade declaradas e não aprovam os critérios reprovados do produto.
- Pendências: candidato C inapto por regressão afim/clipping e falha no orçamento Wayland; igualdade de retorno de foco X11 também reprovada no oráculo vigente. Produto conserva Q08 reprovado e Q10 inconclusivo pelo notice de 0.14.1. Retomada requer candidato com fonte atribuível e equivalência atendida, nova observação dos critérios afetados e decisões de promoção aplicáveis. Não reduzir limite nem inferir novo download/integração desta entrega.
- Auditoria independente posterior do mantenedor: pendente, não acionada pelo executor. Parecer técnico em contexto novo não a substitui. Nenhum stage, commit, push, publicação, instalação ou implementação de persistência.
- Estado final: incompleta quanto ao F0. Avaliação experimental executada, recomendação **INAPTO**: AC-11 e AC-14 APPROVED no escopo experimental; AC-08/09/12/13 REJECTED; AC-01–03 APPROVED preservados; AC-04/05/10 REJECTED e AC-06/07 INCONCLUSIVE. Aprovação da entrega de resultado negativo não satisfaz a regra de conclusão do produto.


## Revisão r4 — 2026-12-01

Motivo: o usuário pediu “efetue a correção” após as falhas de recorte afim, retorno de foco X11 e orçamento Wayland da r3. Autorização para corrigir e revalidar em nova cópia descartável da fonte 0.14.0 já qualificada, sem promoção ao produto.

### 1. Prompt

#### 1 - Objetivos

Corrigir as regressões observadas e obter um candidato que preserve composição e funções no envelope F0 e atenda aos limites adotados, distinguindo o resultado experimental da adoção do produto.

#### 2 - Requisitos

- Recuperar o recorte coerente com transformações de primitivos, cache e texto exercitados, mantendo o raster da recomposição incremental, inclusive no retorno de foco.
- Eliminar trabalho redundante de renderização com semântica demonstrada; medir o candidato congelado nas doze células, conservando os controles negativos da r3.
- Vincular fonte, notice, grafo, configuração, binários e oráculos à observação independente; atualizar somente os estados afetados.

#### 3 - Restrições

- POL-05/06/10/11 e RQ-01/03 permanecem obrigatórias. Caminhos permitidos explícitos antes das ferramentas; vedação absoluta ao kit e representações, sem varreduras ou checks globais.
- Não alterar fontes, manifests ou lockfile canônicos; não adquirir pacotes, publicar, executar Git mutável, implementar persistência nem promover versão.
- Não reduzir limites, relaxar comparação exata de pixels, ocultar amostras válidas ou escolher algoritmo por backend/resolução para mascarar falhas. Conservar perfil dev e tiny-skia opt-level=3, Cargo locked/offline, controles e fontes anteriores.
- Não assumir que fontes pós-build de clones anteriores correspondem a seus executáveis frozen; conferir origem pristine e registrar deltas e bindings próprios.

#### 4 - Critérios de Aceitação

- AC-15: O recorte composto respeita a transformação em 100/125/150/200% | método: repetir cenas afim contra geometria pré-transformada e incluir cache e texto pertinentes, oráculo: geometria explícita e contrato de composição F0 | esperado: RGBA idêntico ao oráculo, referências negativas r3 preservadas e zero divergências nos casos exercitados.
- AC-16: A correção preserva a semântica do dano e as jornadas | método: comparar frame completo/incremental e bytes de máscaras, controles e jornadas X11/Wayland incluindo Shift+Tab, oráculo: igualdade exata de raster e contratos nativos vigentes | esperado: recorte, transparência, pixels estáveis e estados exercitados preservados, sem mudança de layout e com zero diferenças no retorno de foco.
- AC-17: O candidato congelado atende ao orçamento nas doze células GUI | método: três warmups, vinte amostras e três janelas ociosas por célula, com recomposição independente e análise backend/histórico afetada, oráculo: ADR F0 e AC-04 | esperado: resposta ≤120 ms, frame cliente ≤125 ms, RSS ≤64 MiB e CPU ≤5%, sem célula ausente nem amostra válida removida.
- AC-18: A entrega da correção é reproduzível e sustenta a recomendação | método: conferir grafo e licença, regressões offline, comparação antes/depois, parecer independente e gates focados de matriz/evidence, oráculo: GOV-05 e workflow | esperado: patch e bindings reproduzíveis, evidência atual e recomendação fundamentada; F0 permanece aberto nas lacunas do produto ou falha obrigatória.

#### 5 - Entrega

Revisão r4 com patch do candidato, binário frozen, corpus, resultados e verificação independente. Regra de conclusão: recomendar aptidão apenas com AC-15–17 APPROVED e entrega AC-18 demonstrada; resultado negativo documentado não fecha F0. O fechamento do produto continua exigindo os critérios originais e decisões aplicáveis à promoção.

### 2. Esclarecimentos

Sem questão essencial pendente. SUPOSIÇÃO: continuar sobre candidato descartável de origem já qualificada; decisão de versão é distinta do teste autorizado. A raiz opera a GUI descartável e escreve project.md; o orquestrador é writer único de task/spec/open-questions. Planejador, implementador e verificador recebem contextos novos; instruções de escopo não são sandbox.

### 3. Especificação

Planejador independente `plan_r4`, contexto novo, somente leitura; a proposta foi integrada pelo escritor. Atores: raiz opera GUI; implementador corrige fonte descartável; verificador independente observa; orquestrador integra. Spec viva: `sdd/specs/f0-gate.md`.

- REQ-15: Corrigir transformação, clipping e bounds de cache de 0.14.0, preservando texto/primitivas e composição nas quatro escalas.
- REQ-16: Preservar regiões originais, máscaras e ordem de composição; demonstrar raster exato e jornadas/Shift+Tab.
- REQ-17: Eliminar trabalho redundante sem alterar perfil ou instrumentos; atender às doze células e limites vigentes.
- REQ-18: Atribuir fontes, patch, notice, grafo e binários; obter verificação independente e atualizar o resultado experimental.
- AC-15 → REQ-15
- AC-16 → REQ-16
- AC-17 → REQ-17
- AC-18 → REQ-18

Cenários rejeitados: união de damage sem equivalência, cache com transformação duplicada, limpeza parcial deixando bytes residuais, mudança de rasterizador/tolerância/perfil para produzir aprovação, uso de fonte pós-build como se fosse o runtime congelado e recomendação experimental como promoção automática.

### 4. Plano

| Decisão | REQ | Escolha | Alternativa descartada e motivo |
|---|---|---|---|
| D-18 | REQ-15 | Correção local do contrato geométrico com oráculo explícito | Transplante de A não estabelece origem licenciada do patch |
| D-19 | REQ-16, REQ-17 | Conservar damage::group, regiões, rasterizador e ordem; eliminar preparação/limpeza redundante com comparação exata | União e ampliação do redraw já falharam; otimização SDF só após prova de equivalência |
| D-20 | REQ-17 | Candidato congelado, diagnóstico dirigido preservado e matriz integral com método r3 | Piloto não substitui matriz e repetição não remove amostra válida |
| D-21 | REQ-18 | Cópia nova desde archive 0.14.0 identificado e entradas instrumentais conferidas de B | C pós-build não é base runtime; A/B/C anteriores permanecem controles |
| D-22 | REQ-18 | Parecer independente, bindings pré/pós e gates focados | Aptidão experimental não altera produto nem dispensa decisão de promoção |

Skills lidas:

| SKILL.md | Motivo | Contribuição |
|---|---|---|
| `.codex/skills/prompt/SKILL.md` | raiz/orquestrador | Prompt e autorização sem inferir promoção |
| `.codex/skills/software-design/SKILL.md` | planejador/orquestrador | Responsabilidade da máscara e invariantes de composição |
| `.codex/skills/rust/SKILL.md` | planejador | Patch local e Cargo pinado offline |
| `.codex/skills/performance-engineering/SKILL.md` | planejador/orquestrador | Hipóteses falsificáveis e medição equivalente |
| `.codex/skills/software-testing/SKILL.md` | planejador | Oráculos positivos/negativos e regressão exata |

### 5. Itens de trabalho

Prefixo `sdd/tasks/FECHAMENTO-F0-20261201/r4/`; nova cópia `/tmp/ox-f0-r4-*` nominalmente registrada antes da execução. Um dono por caminho. Raiz escreve exclusivamente `r4/gui/` e `sdd/project.md`; implementador não opera GUI. Sem layout novo, a revisão técnica não renova o parecer visual anterior.

| Item | D | Arquivos (dono) | Depende de | Teste | Pronto quando | Skill |
|---|---|---|---|---|---|---|
| T-22 | D-21 | r4/candidate/, r4/dependencies/ e nova cópia (implementador-r4) | gate r4 | Archive/notice, manifesto, hashes pré/cópia/pós, grafo e ausência de novos pacotes AC-18 | Fontes/deltas/bindings identificados sem modificar controles | `rust` |
| T-23 | D-18 | src/lib.rs, src/layer.rs do renderer novo e r4/equivalence/ (implementador-r4) | T-22 | Afim, texto/grupos/cache e controles em quatro escalas AC-15 | Oráculo explícito coincide e negativo anterior demonstrado | `rust` |
| T-24 | D-19 | Fontes D/D2 (implementador-r4); nova D3 e r4/optimization/ (implementador extra alto após handoff) | T-23 | Máscaras repetidas/grande-pequena/disjuntas/negativas/fracionárias/vazias/bordas/resize/reset, RGBA e custo AC-16, AC-17 | Buffer inteiro coincide; hipótese de redução observada sem alterar regiões | `software-design` |
| T-25 | D-19 | Checks e frozen em r4/candidate/ (implementador-r4); r4/gui/ (raiz) | T-23, T-24 | Cargo offline, incremental/full, jornadas sucesso/falha/cancelamento/stale e Tab/Shift+Tab X11/Wayland AC-16 | Frozen app/fixtures/coletor/teste nativo vinculados, corpus e foco exatos | `software-testing` |
| T-26 | D-20 | r4/gui/ (raiz); r4/measurements/, r4/backend-history/ (implementador-r4) | frozen T-25 | Doze células e controles críticos; backend/histórico por impacto AC-17 | Contagens e limites conferidos, falhas e amostras válidas preservadas | `performance-engineering` |
| T-27 | D-22 | r4/verification/ (verificador independente) | T-22–26 conforme AC | Código real, recomposição e parecer AC-18 | Cada AC-15–18 tem resultado, inputs e limites independentes | `software-testing` |
| T-28 | D-22 | task/spec/open-questions (orquestrador); project.md (raiz) | T-27 | Matriz, spec focada e evidence AC-18 | Estados atuais coerentes, gates exit 0, falhas anteriores preservadas | `nenhuma: integração conforme workflow` |

T-24 conserva fill_path e seu arredondamento; otimização alternativa deve demonstrar equivalência incluindo alfa/blur/raio/clip. A divergência B grouped/full a 125% é reobservada após a correção afim. Diagnósticos dirigidos X11/Wayland podem orientar iteração, mas não aprovar AC-17. Janelas cronometradas sem Cargo concorrente; raiz controla esse agendamento.

### 6. Coerência

Plano integrado sem conflito identificado com POL/GOV/RQ. `python3 sdd/tools/validate.py --root . --task FECHAMENTO-F0-20261201 --matrix`: exit 0 antes da delegação de implementação. Alcance inspecionado: task nomeada, autoridades/skills nomeadas e inputs atuais explícitos; sem enumeração global. O gate confirma coerência declarada, não aprovação do candidato.


### 7. Execução

T-22–25 iniciados em `/tmp/ox-f0-r4-candidate-D`, desde archive pristine verificado e entradas B por allowlist. O frozen D é um candidato diagnóstico próprio; seus resultados não se confundem com produto ou candidatos posteriores.

Dificuldade específica T-24: o implementador normal registrou que a máscara teve equivalência de bytes e redução micro de custo, mas os diagnósticos X11 D conservaram resposta/frame de 124,386879/109,761521 ms a 150% e 196,188147/160,485349 ms a 200%, ambos 900×700. O ganho isolado não sustenta o orçamento. Inspeção identifica reexecução de fill/stroke de quads por região; batching pode mudar raster, ordem, overlaps e sombras sem máscara. Escalonado somente T-24 ao perfil `ec_implementador_extra_alto`, em contexto novo, para perfil por estágio e correção equivalente; T-23 de metadados de dano de texto continua separado. Nenhum limite ou oráculo foi relaxado.

O verificador encontrou que a comparação de Text ignora metadados transform/clip de Item; a correção T-23 deve demonstrar fail-before/pass-after em transform-only e clip-only de Group/Cached. D inicial fica preservado como controle negativo. Código final, testes, comandos e resultados são integrados após a execução.


O handoff de T-24 recebeu contexto novo `optimize_r4`, dono exclusivo de `r4/optimization/` e nova cópia D3; o implementador normal cessou escrita runtime D2. D2 confirmou a falha de invalidação de texto (exit 101) e a correção (exit 0, Group/Cached transform-only/clip-only em quatro escalas), com metadata/check/Clippy/test offline exit 0. Fmt geral conservou a falha instrumental herdada em ox-ui/desktop.rs; eventual formatação focal em D3 deve ter binding próprio.

D diagnóstico Wayland 200%/900×700: resposta 120,020911 ms, frame 100,178163 ms, RSS 55.508 KiB, com correlação válida e nenhuma linha rejeitada. A resposta falha sem arredondamento. Jornadas D X11 passaram 3/3, retorno de foco com zero pixels e zero delta; jornada Wayland também passou. Artefatos da raiz em `r4/gui/D-observations/` conservam esses sucessos limitados e as três células diagnósticas reprovadas. Nova otimização é necessária para o orçamento.


D3 optou por restringir o path de preenchimento somente em quads Color sem raio e com máscara, conservando rasterizador/AA/paint/ordem/bordas/sombras. Perfil nativo separou fill como custo dominante (83–133 ms nos frames pesados). Corpus de 3.840 casos com três desenhos cada, fallback gradiente e seis oráculos herdados passou; fmt/check/Clippy/test/build/native-compile offline passaram. A revisão independente confrontou por bytes o corpo da referência draw_quad com D2. O microteste demonstrou redução do custo local, mas a sonda X11 200%/900×700 permaneceu reprovada: resposta 178,052802 ms e frame 153,006884 ms. Wayland nessa geometria passou com resposta 68,089491 ms, frame 46,364329 ms e RSS 55.744 KiB. Resultados em `r4/gui/D3-observations/`; não substituem a matriz integral.

O verificador identificou diferença numérica fora do envelope: um path com bounds além de ±f32::MAX/4, rejeitado pelo rasterizador original, pode se tornar desenhável após recorte. O sucessor deve manter o fallback original nesse domínio e preservar o negativo D3. Nova otimização de preenchimento é necessária para X11, sem escolher algoritmos por backend/escala nem alterar limite; pode usar path local ou scanclip opt-in no pacote tiny-skia 0.11.4 já local, com origem/notice e grafo novamente vinculados se esse escopo adicional for usado. Nenhuma aquisição ou versão nova foi autorizada pela alternativa técnica.


D4 tentou limitar ScreenIntRect no scan e foi rejeitado pelo corpus: recorte de curva muda quantização AA. D5 conservou o scan e restringiu somente os três destinos RasterPipeline::run após cobertura, com alinhamento relativo e fallback; testes de raster, API, SIMD e jornadas/foco passaram, mas X11 crítico ainda mediu 173,947055/144,298206 ms de resposta/frame. Wayland crítico D5 passou com 69,865609/47,409224 ms. D6 voltou à fonte D2 e eliminou apenas fill Color(alpha==0) após validar Paint; o microteste foi positivo e os testes passaram, mas X11 188,289904/155,417148 ms reprovou; Wayland 115,304119/94,502918 ms passou. Nenhum desses diagnósticos satisfaz a matriz.

D7 tentou uma travessia pelo bounding seguida de restauração fora do suporte original. O caso quad/dano fracionário (5,75; 5,75; 20; 20) demonstrou 41 pixels divergentes: AA original alcança pixels fora da máscara binária de clear. A tentativa foi rejeitada sem freeze GUI. D8 retoma D2 e elimina travessias repetidas mediante máscara formada pela união exata das interseções do dano original com cada clip, preservando mask None somente quando o objeto cabe em uma região original e no clip efetivo. Clear é feito em cada região original; sombras ou sobreposição dos suportes físicos com guarda retornam ao caminho original. Nenhuma escolha por backend/escala nem dependência adicional. Os negativos e fontes de D3–D7 permanecem preservados; resultados de D8 precisam de observação independente e matriz antes de qualquer recomendação.


D9 identificou em sessão nativa seis regiões físicas sobrepostas, sem sombra ou primitive incompatível como causa do fallback D8. D10 manteve regiões/ordem e podou apenas fills integralmente apagados por clear Source posterior; buffers passaram, mas ambos os diagnósticos de resposta falharam. D11 levou a poda para os spans do blitter após cobertura: melhorou X11, porém o processamento por linha/bloco regrediu Wayland. D12 compôs a restrição conservadora de escrita fora da máscara, a omissão futura e o fill transparente, substituindo o custo por linha por bandas Y e intervalos X, com capacidade e fallback demonstrados. Nenhuma operação escolhe caminho por backend ou escala.

Candidato final **D12**, `/tmp/ox-f0-r4-candidate-D12`, artefato `r4/optimization/D12-artifact.json`. O material de entrega `D12-delivery.json` vincula 35 arquivos, cinco diffs consolidados contra pristine, configurações, quatro módulos de teste e 389 inputs pré/pós-build. A origem MIT de iced_tiny_skia 0.14.0 e BSD-3-Clause de tiny-skia 0.11.4 é atribuída separadamente; nenhum pacote/versão foi acrescentado. O único deslocamento de identidade frente a D2 é tiny-skia registry→path, mantendo 213 pacotes, features e arestas normalizadas.

| Item | Arquivos/saídas | Execução e resultado | Limites e negativos preservados |
|---|---|---|---|
| T-22 | r4/candidate/, dependencies/, optimization/D12-* | Archive/notice, cópia nominal, manifests e grafo atual identificados; metadata locked/offline exit 0 | Mesma versão não transfere aprovação ao código patchado nem resolve notice canônico |
| T-23 | Patches consolidados lib/layer/engine e oráculos congelados | Correção de transformação/clip/cache; negativo de metadados texto exit 101, corrigido exit 0; quatro escalas | Fontes e negativos D/D2 preservados; expected geométrico explícito inclui clip Cached que A r3 ignorava |
| T-24 | r4/optimization/D12-report.md e cinco diffs pristine | Treze testes renderer exit 0, incluindo 7.680 casos pipeline conjugados e buffers inteiros, limites 32/33 e AA anterior | D3–D11 e D4/D7 reprovados preservados; ganho micro não aprovado como orçamento |
| T-25 | D12-artifact/pre/post/rebuild e r4/gui/D12-journeys/ | fmt/check/Clippy/workspace-test/build/native/renderer compile exit 0; jornadas X11 e Wayland exit 0, foco X11 zero pixels/zero delta | Testes ignored no agregado não contam como jornada; fontes/runtime frozen não foram alterados depois |
| T-26 diagnóstico | r4/gui/D12-observations/ e diagnostic-comparison.md | X11 200%/900×700: resposta 131,866483 ms, frame 101,236672 ms; Wayland 75,805542/49,156658 ms | Resposta X11 REJECTED, amostra válida preservada, sem arredondamento nem substituição por rerun |
| T-26 matriz | r4/gui/D12-matrix/ e D12-matrix-report.md | Onze de doze células passam: X11 5/6, Wayland 6/6; X11 crítico resposta 135,395624 ms, frame 101,195720 ms | Todas atendem frame/RSS/CPU; diagnóstico anterior 131,866483 ms permanece negativo válido |
| T-26 impacto | optimization/D12-backend-impact.json | Comparação de 129 fontes e seis fixtures: 126 fontes e seis fixtures idênticas; três deltas config/rustfmt documentados | Exemplos de medição e caminhos backend/histórico preservados; nenhum benchmark novo desses componentes alegado |
| T-27 | r4/verification/D12-renderer-replay.*, source-independent e metadata-independent | Replay independente efetivo de 13 testes exit 0; vinte RGBA iguais ao arquivo e doze controles D2 iguais; metadata reexecutado exit 0 | Replay usa executável frozen; não equivale a rebuild independente. Parecer final inclui GUI e matriz |
| T-28 | task/spec/open-questions e clause-successor; project.md pela raiz | Documentação atualizada, sem promoção ou implementação de persistência | Gates focados finais registrados na seção 9 após integração da matriz |

O replay independente mede as combinações declaradas, sem extrapolar cobertura universal. O teste que modela cada região original compartilha Engine corrente para isolar omissão futura; a comparação direta com fill_path padrão, os bytes D2 preservados e a referência draw_quad D2 impedem usar esse compartilhamento como único oráculo. Defaults, scanner, coverage, None/Some, shaders, bordas e sombras permanecem originais; diferenças intermediárias da poda são autorizadas somente onde clear Source posterior sobrescreve, e o buffer final inteiro é o oráculo.

Matriz final congelada pela raiz: 40 arquivos brutos retidos. Doze células com três warmups, vinte amostras/correlações e três janelas ociosas por célula. Máximos Wayland: resposta 74,704720 ms, frame 52,551099 ms, RSS 55.852 KiB; X11: 135,395624 ms, 101,195720 ms, 40.708 KiB. Não houve Cargo/benchmark concorrente nas janelas cronometradas. Ordem sequencial das variantes e sessões não constitui ensaio alternado que elimine toda variabilidade do host. A falha de resposta X11 do diagnóstico e a da matriz são ambas preservadas.


### 8. Validação

Contexto independente `verify_r4`, sem histórico de implementação. Observações base/r1/r2/r3 permanecem preservadas; AC-01–04 e AC-06/07 mantêm seus inputs e estados canônicos. A r4 sucede os critérios experimentais afetados. AC-14/18 foram observados inicialmente como UNVERIFIED apenas por gates ainda pendentes. Após evidence/matriz/spec exit 0 pelo escritor e reexecução independente, o parecer final aprovou a entrega experimental negativa; essa sucessão preserva a observação preliminar e não altera a reprovação do orçamento. O produto continua distinto do candidato D12.

| Input | Caminho ou saída | Papel | SHA-256 |
|---|---|---|---|
| I-118 | `sdd/tasks/FECHAMENTO-F0-20261201/r4/candidate/report.md` | material | `205ee4c70095fff58ba5aadeb716926c7dc1d44b93512d8be5483648914cf411` |
| I-119 | `sdd/tasks/FECHAMENTO-F0-20261201/r4/optimization/D12-report.md` | material | `0380c5d864a39f6b6c778ad92a3fdfb0caaff9b575b75ba1e0fd1eac86df3ec0` |
| I-120 | `sdd/tasks/FECHAMENTO-F0-20261201/r4/optimization/D12-artifact.json` | configuração | `4217aed7fb492d04a729876d407599af448ab6125bd407942433b6b15c4ab96d` |
| I-121 | `sdd/tasks/FECHAMENTO-F0-20261201/r4/optimization/D12-pre-build-inputs.json` | configuração | `da81a6282f840775fa42d8a6d03b98bfc0a35973ac3fb6173f9cfde1c38b9689` |
| I-122 | `sdd/tasks/FECHAMENTO-F0-20261201/r4/optimization/D12-post-build-bindings.json` | configuração | `33538ffc886ceb39571895a5771a2fe889659d15ead3c2d94302d9323f9c3569` |
| I-123 | `sdd/tasks/FECHAMENTO-F0-20261201/r4/optimization/D12-delivery.json` | material | `7ae64c9b922a8874b4a17bbb61bc151e144cdd9b8c3404ea73c1dafae7bad4f1` |
| I-124 | `sdd/tasks/FECHAMENTO-F0-20261201/r4/optimization/D12-rebuild.json` | configuração | `5b4ef96af713a59cd3106b38197db25525e6358927784dfc82b4734b1e5c9ba5` |
| I-125 | `sdd/tasks/FECHAMENTO-F0-20261201/r4/optimization/D12-f0_repaint.rs` | oráculo | `478f4943ebb9cf107baf63a6958e6cada421550f5f613f58a5ef194707562c6c` |
| I-126 | `sdd/tasks/FECHAMENTO-F0-20261201/r4/verification/D12-source-independent.json` | material | `9c0ea10147029ad8fb0162ae23925619ccc42aa475b7a682c86dae30cb6426e6` |
| I-127 | `sdd/tasks/FECHAMENTO-F0-20261201/r4/verification/d12_source.py` | oráculo | `f8edd0de5ac870d02ec010b1497a10787c5703f2ff806054efee37e2030de8c6` |
| I-128 | `sdd/tasks/FECHAMENTO-F0-20261201/r4/verification/D12-renderer-replay.json` | material | `3ef4bed331fa0e409d77a7df62c8331f444312b47ea1f76b6f3166586d57ed46` |
| I-129 | `sdd/tasks/FECHAMENTO-F0-20261201/r4/verification/replay_d12.py` | oráculo | `637d8f6d6fd79d4b413acb25277545d699a27fbc89c0cfbd12b1894feb30d72e` |
| I-130 | `sdd/tasks/FECHAMENTO-F0-20261201/r4/verification/D12-metadata-independent.json` | material | `e30bde8b8723e6062978b61517896cfc8a924426099034199209b6dbe77cb693` |
| I-131 | `sdd/tasks/FECHAMENTO-F0-20261201/r4/verification/metadata_d12.py` | oráculo | `85452448dfa03d455e47726534a1a3f69d2c74e68e6a241ca329c597db90e197` |
| I-132 | `sdd/tasks/FECHAMENTO-F0-20261201/r4/optimization/D12-graph-summary.json` | material | `b6ac0211112c007935fb7e7731c189fb81b585504be1fef026b0c392079fbbb1` |
| I-133 | `sdd/tasks/FECHAMENTO-F0-20261201/r4/optimization/D12-backend-impact.json` | material | `58ee103cbe02c210d48bff9a4c91862986e18a26e045f43b3209f050b46dfbc0` |
| I-134 | `sdd/tasks/FECHAMENTO-F0-20261201/r4/verification/D12-bindings-impact-independent.json` | material | `604f115d2160044e1bfb2a0bdec788f9096f31daa205ed695eb4ff1fd6a5e928` |
| I-135 | `sdd/tasks/FECHAMENTO-F0-20261201/r4/verification/final_bindings.py` | oráculo | `8ba9da5fc07ad0c8840f059bb91a3e52e3592a041b71c2a640c97bcf684d5ca1` |
| I-136 | `sdd/tasks/FECHAMENTO-F0-20261201/r4/verification/D12-patches-independent.json` | material | `3b7177f25d7a64a8061e2ad2fdfebc934d5f2f6765a7905a5ce91ee7644719e3` |
| I-137 | `sdd/tasks/FECHAMENTO-F0-20261201/r4/verification/patches.py` | oráculo | `177cf1bebe710bf5e8eb1b382e8da65da4ca0856b000b0cecbba01f3d35b6231` |
| I-138 | `sdd/tasks/FECHAMENTO-F0-20261201/r4/gui/D12-observations/summary.json` | material | `ee9643e785531d8a26384e68da2163d9332d9cf01294d2fd4e8a2676a7286513` |
| I-139 | `sdd/tasks/FECHAMENTO-F0-20261201/r4/gui/D12-observations/manifest.json` | configuração | `b0f5127ced0e57e6194ad569ba8adc3d91e38707e679b0e237fc2ea220b4263d` |
| I-140 | `sdd/tasks/FECHAMENTO-F0-20261201/r4/verification/D12-diagnostics-independent.json` | material | `15bf4e8435c3bdeeb517b93c92ba4ec2d097c4afd86d183acfb04c843dcea30d` |
| I-141 | `sdd/tasks/FECHAMENTO-F0-20261201/r4/verification/diagnostics.py` | oráculo | `8cd78f59132959475340efdb67ea7e65cecd39b43f13338ab7b70a492c3a320b` |
| I-142 | `sdd/tasks/FECHAMENTO-F0-20261201/r4/gui/D12-journeys/summary.json` | material | `494292b04341c7b997ef5a062b12f850bdbb987ccc961eae98051e552f11b5eb` |
| I-143 | `sdd/tasks/FECHAMENTO-F0-20261201/r4/gui/D12-journeys/manifest.json` | configuração | `eca73d44e411798324026df80c0e63c4752c1a4a6fbaff034f1880d21d772e04` |
| I-144 | `sdd/tasks/FECHAMENTO-F0-20261201/r4/verification/D12-journeys-independent.json` | material | `2ce7c94de63c91184eb7e9a4465ae7f593df398fd0cce8634e3884773858ef4c` |
| I-145 | `sdd/tasks/FECHAMENTO-F0-20261201/r4/verification/journeys.py` | oráculo | `6c084edcea4f47ad56d3ccb8a1c8e4ebbcd62b1af03204bb8539ed5ecc71888c` |
| I-146 | `sdd/tasks/FECHAMENTO-F0-20261201/r4/gui/D12-matrix/summary.json` | material | `5f7c883b961078806a9826f732f03d39ee613aebf7a0ca726bc801ea18fce578` |
| I-147 | `sdd/tasks/FECHAMENTO-F0-20261201/r4/gui/D12-matrix/manifest.json` | configuração | `d3ce11e935fbf8adf210d28ae5a887467cc9770924af6af1f555a9f3e2277860` |
| I-148 | `sdd/tasks/FECHAMENTO-F0-20261201/r4/gui/D12-matrix-report.md` | material | `3b0fd6a31ff7ec219d73b28a71b744aa61b8b6b6f35eccaeb0d25ca51d11e310` |
| I-149 | `sdd/tasks/FECHAMENTO-F0-20261201/r4/verification/D12-matrix-independent.json` | material | `a303eb5ed3f792b0f5ac4e512f3140d3bfe64411d692c45132c022ff52461d6b` |
| I-150 | `sdd/tasks/FECHAMENTO-F0-20261201/r4/verification/matrix.py` | oráculo | `e3e07edae37887fdd38431768b7527876e975fe009c2152a71647076b24b844c` |
| I-151 | `sdd/tasks/FECHAMENTO-F0-20261201/r4/clause-successor.md` | material | `4391a863affc4a8e6aafcd860c350b91a8b27aa5dfc9a304545658df0ae78fc9` |
| I-152 | `sdd/specs/f0-gate.md` | material | `68ea1dc56d92d41325ca758451a7eac4fd3b23d9a592a7b4724d0edb4863e73c` |
| I-153 | `docs/decisions/open-questions.md` | material | `d9006e29af9c63ea459162fe1d89045dc6cbbc01d03ca299cb08456ed56e0ca1` |
| I-154 | `sdd/project.md` | configuração | `e9bc898405df94d834f0d02cf1de2734c8b5080e9f52fb457a3dc6b094510668` |
| I-155 | `sdd/tasks/FECHAMENTO-F0-20261201/r4/gui/diagnostic-comparison.md` | material | `05d950074475156641a01eae426ce8228b7ba0d9062a322a7b3d379385718a86` |
| I-156 | `sdd/tasks/FECHAMENTO-F0-20261201/r4/verification/origin-independent.json` | material | `28cb1a563ae648feb0b4a900cad99cd3155b5b6e4c27f1b68608e8c52ae2b347` |
| I-157 | `sdd/tasks/FECHAMENTO-F0-20261201/r4/verification/origin.py` | oráculo | `9e2db1199bc116f6e94f9ac5dd09a3187799295eb236fc98b7131d9a40dfd8e2` |
| I-158 | `sdd/tasks/FECHAMENTO-F0-20261201/r4/optimization/D12-tiny-skia-origin.json` | material | `8078c57e8c26492b0916f8d2f280feca5d942531fc369a3a5de3530087f21880` |
| I-159 | `sdd/tasks/FECHAMENTO-F0-20261201/r4/equivalence/D2-f0_offscreen.rs` | oráculo | `0f74c84e5b0a5a753ada1e0841dd18a844eafabd4e29ff39964211e2a7c19b7c` |
| I-160 | `sdd/tasks/FECHAMENTO-F0-20261201/r4/equivalence/D2-f0_mask.rs` | oráculo | `3260031a5eb41a7058d0cfeef5818b2623b7d00f0ee1379f8ca95231099d52fb` |
| I-161 | `sdd/tasks/FECHAMENTO-F0-20261201/r4/equivalence/D2-f0_text_damage.rs` | oráculo | `8baf6ce49c4c7b260aa79e924827edb254a55c21830a510ddca9f6255edb183a` |
| I-162 | `sdd/tasks/FECHAMENTO-F0-20261201/r4/verification/review.md` | material | `7369607ee4f44b68ea368ea52eb7bcccfa2a12da224d5993b3c7640ca4d5feca` |
| I-163 | `sdd/tasks/FECHAMENTO-F0-20261201/r4/verification/D12-matrix-archive-independent.json` | material | `41eed9cc6e810cfde4ba39d3fad0f9aef250501c88998da510c97329ec3b8cd0` |
| I-164 | `sdd/tools/validate.py` | oráculo | `1b84cb367e705f711dd485f9f36e29f6d97369f0f4303d7388095e107a7757e2` |
| I-165 | `sdd/tools/sddtask.py` | oráculo | `f520759afc04624e3e0a144966663e19ff250cb28a90e2eebc55747cf4394565` |
| I-166 | `sdd/tasks/FECHAMENTO-F0-20261201/r4/verification/gates-independent.json` | material | `8acfdb02dd71eb843520f4513124c1f487563e35529f13730faec589d3e7a46d` |

| AC | Critério (SHA-256) | Método executado | Inputs | Resultado observado | Estado |
|---|---|---|---|---|---|
| AC-05 | `54021f6c0907d012a5529097ee3bb9349487ddbecf6e5d1ad53d7cfa91b5f41d` | Revisão independente das vinte cláusulas e sucessores documentais, distinguindo produto e candidato | I-01, I-02, I-105, I-151, I-152, I-153, I-154, I-162 | Produto conserva Q08 reprovado e Q10 inconclusivo; a correção experimental não satisfaz o fechamento F0 | REJECTED |
| AC-08 | `05864496b79e747b3d88bfa3ebf330bf03ca4d98cec99b3cd822ecdbce80d37a` | Código real, replay frozen de treze testes, vinte RGBA recompostos e doze controles D2, jornadas nativas/foco e aplicação dos cinco patches pristine em memória | I-02, I-119, I-120, I-121, I-122, I-125, I-128, I-129, I-134, I-136, I-137, I-142, I-143, I-144, I-145, I-159, I-160, I-161, I-162 | Afim/clip/cache/texto e metadados preservados nos oráculos exercitados; jornadas X11/Wayland passam e foco X11 zero pixels/zero delta. Aprovação experimental, sem promoção | APPROVED |
| AC-09 | `74b869805c396c334aed609e1daada80b87631aff3968f9674aa066f3d972915` | Recomposição independente de doze células e diagnóstico anterior, por PID/geometria/amostra, com análise de impacto backend/histórico | I-02, I-04, I-120, I-133, I-134, I-135, I-138, I-139, I-140, I-141, I-146, I-147, I-148, I-149, I-150, I-162, I-163 | Onze de doze células passam; X11 200%/900×700 resposta 135,395624 ms contra 120 ms. Diagnóstico 131,866483 ms também preservado. Frame/RSS/CPU passam em todas | REJECTED |
| AC-10 | `18bfd32bd2eb3bfb911daa52fcbfa642d280e089bb332a3755082a94f963846e` | Revisão independente por cláusula e coerência dos documentos atuais | I-01, I-02, I-105, I-151, I-152, I-153, I-154, I-162 | Cláusulas obrigatórias do produto não satisfeitas, sem promoção/licença canônica resolvida; F0 permanece incompleto | REJECTED |
| AC-11 | `c3ee2622b6dae5cdaa1a40cab309e547518017c5bcb3328690c84a30fefd1455` | Recomposição de archive/índice/blobs/notice e fonte tiny-skia local, metadata locked/offline efetivamente reexecutado, análise real do patch e grafo | I-02, I-72, I-75, I-84, I-85, I-119, I-120, I-123, I-124, I-126, I-127, I-130, I-131, I-132, I-136, I-137, I-156, I-157, I-158, I-162 | Origem MIT de 0.14.0 e BSD-3-Clause de tiny-skia 0.11.4 atribuídas. Grafo 213 nós/arestas/features/licenças normalizados iguais D2; fontes patchadas identificadas. Sem nova atualização de advisories ou resolução do notice canônico | APPROVED |
| AC-12 | `cba83796c487db4c855651411b6ddbf24cba9194aec94f37625ac6c7c25542cb` | Revisão dos checks offline, código real e replay independente renderer, comparação integral de RGBA e jornadas/teclado/foco | I-02, I-118, I-119, I-120, I-123, I-125, I-128, I-129, I-134, I-136, I-137, I-142, I-143, I-144, I-145, I-159, I-160, I-161, I-162 | D12 corrige as regressões afim/metadados/foco exercitadas; treze testes e jornadas passam, negativos anteriores preservados; sem equivalência universal alegada | APPROVED |
| AC-13 | `b7f1023ac7a320f65982527d35f4c0b38f79e31d14409616a332f7858d5549d7` | Recomposição própria da matriz integral e diagnósticos válidos, com confronto do material de backend/histórico afetado | I-02, I-04, I-120, I-133, I-134, I-135, I-138, I-139, I-140, I-141, I-146, I-147, I-148, I-149, I-150, I-155, I-162, I-163 | X11 5/6 e Wayland 6/6; uma célula viola resposta. Amostras válidas e limites originais preservados, sem benchmark backend/histórico novo | REJECTED |
| AC-14 | `342e3df5f2d386b82a999c9318fdf8c2539d4efc55b499e219d3be6649901047` | Revisão independente da entrega, replays/recomposições, aplicação dos cinco patches pristine e reexecução dos gates focados evidence/matriz/spec | I-02, I-105, I-119, I-123, I-124, I-128, I-130, I-134, I-136, I-146, I-147, I-148, I-149, I-151, I-152, I-153, I-154, I-162, I-163, I-164, I-165, I-166 | Gates focados exit 0; fontes, patches, binários, grafo, raster, jornadas e matriz atribuídos. Entrega experimental negativa fundamentada: correção funcional aprovada no corpus, orçamento X11 reprovado, F0 aberto e sem promoção | APPROVED |
| AC-15 | `bb0fb64126c522e1404cd83da7aec299c84a2bcd48e8f787a92fa20c8e629cc0` | Replay independente do frozen renderer, geometria explícita nas quatro escalas, cache/texto e transições de metadados, recomposição RGBA contra arquivos e D2 | I-120, I-124, I-125, I-128, I-129, I-159, I-160, I-161, I-162 | Treze testes exit 0; vinte RGBA exportados iguais ao arquivo e doze controles D2 iguais; dezesseis casos de metadados corrigidos, negativos r3/D preservados | APPROVED |
| AC-16 | `fc9c64f194660015515cc8efc686f0a7a7772eaa7a9efec7cfb7b418c5e0e2c2` | Inspeção dos consumidores e defaults, replay integral de máscaras/AA/ordem/pipeline e recomposição independente das jornadas e pixels de foco | I-120, I-125, I-126, I-127, I-128, I-129, I-134, I-136, I-137, I-142, I-143, I-144, I-145, I-159, I-160, I-161, I-162 | 7.680 casos compostos, 48 casos alpha, capacidade 32/33 e topologias passam; buffers finais preservados. X11 três testes e foco zero pixels/zero delta, Wayland jornada passa. Sem alteração de layout | APPROVED |
| AC-17 | `4dda276db6f4ffa7669969f9481cec06764f4939bc749a064555743150a023f1` | Recomposição própria dos brutos de doze células, 240 respostas, 36 warmups, 240 correlações e 36 janelas ociosas, incluindo diagnóstico separado | I-02, I-04, I-120, I-133, I-134, I-138, I-139, I-140, I-141, I-146, I-147, I-148, I-149, I-150, I-162, I-163 | Onze de doze células passam; resposta X11 máxima 135,395624 ms. Wayland máxima 74,704720 ms; frame/RSS/CPU dentro em todas. Reprovação diagnóstica X11 131,866483 ms permanece válida | REJECTED |
| AC-18 | `0a95c7a05a8d7b7f377f483bcb81f1af93ef142ae881d7f45493f4ba7ac7711e` | Revisão independente da entrega, replays/recomposições, aplicação dos cinco patches pristine e reexecução dos gates focados evidence/matriz/spec | I-02, I-105, I-119, I-120, I-121, I-122, I-123, I-124, I-126, I-127, I-128, I-129, I-130, I-131, I-132, I-133, I-134, I-135, I-136, I-137, I-146, I-147, I-148, I-149, I-151, I-152, I-153, I-154, I-156, I-157, I-158, I-162, I-163, I-164, I-165, I-166 | Gates focados exit 0; fontes, patches, binários, grafo, raster, jornadas e matriz atribuídos. Entrega experimental negativa fundamentada: correção funcional aprovada no corpus, orçamento X11 reprovado, F0 aberto e sem promoção | APPROVED |

Os três oráculos D2 versionados I-159–161 foram comparados por bytes com os módulos efetivamente usados no D12 e coincidem. O quarto é I-125. Manifestos identificam entradas externas; conferir seus bytes não recompõe comandos. O verificador reexecutou renderer e metadata, recompôs matrizes, imagens, origem, grafo e cinco patches, mas não realizou rebuild independente nem novo benchmark backend/histórico. Fontes/archives/binários externos exigem retenção dos caminhos identificados ou reconstrução autorizada; hashes não prometem replay apenas do checkout.


### 9. Fechamento

- Documentação: spec f0-gate, decisões abertas, sucessor das vinte cláusulas, relatórios de implementação/patches e parecer independente atualizados. Nenhum layout criado ou alterado; a revisão técnica de raster e jornadas não renova o parecer visual de layout anterior.
- `sdd/project.md`: atualizado pela raiz com a correção experimental, onze de doze células, falha X11 e F0 aberto; bytes finais vinculados em I-154. Persistência continua dependente do F0 e de suas decisões próprias.
- Inputs da seção 8 alterados no fechamento: I-152–154 sucedem os documentos anteriores sem renovar I-98–100. I-162 é o parecer final imutável; I-163–166 vinculam retenção da matriz e gates independentes. Fontes/runtime/binaries frozen D12 permanecem estáveis; a task não é input de si mesma.
- Checks de governança: alcance inspecionado e focado na task nomeada, spec f0-gate, autoridades/skills nomeadas e inputs explícitos. evidence --write e --check --require-all, validate --task --matrix, spec_errors da única spec e diff --check nos quatro documentos tiveram exit 0 pelo escritor; o verificador reexecutou evidence/matriz/spec com exit 0. Conferência final após inclusão do parecer: evidence --write exit 0 (cinco novos inputs), --check --require-all exit 0 (zero problemas em 184 verificações), matriz e spec focadas exit 0. Logs e argv em r4/gates/ preservam as rodadas inicial/final; o último check de evidência é repetido após este fechamento. Nenhum check global, automate ou verificação completa.
- Pendências: resposta X11 a 200%/900×700 excede 120 ms, tanto no diagnóstico (131,866483 ms) quanto na matriz (135,395624 ms). Retomada exige reduzir a latência preservando composição, controles e amostras negativas, depois reobservar os critérios afetados. Notice 0.14.1 canônico e decisões de promoção continuam separados; não houve alteração canônica, stage/commit, publicação, download novo ou ensaio de persistência.
- Auditoria independente posterior do mantenedor: pendente, não acionada pelo executor. O parecer técnico em contexto novo não a substitui; o executor não prepara material do auditor.
- Estado final: incompleta quanto ao F0 e ao objetivo de orçamento. Correções de recorte/cache/texto/metadados e retorno de foco entregues no candidato D12; AC-08/11/12/14/15/16/18 APPROVED no recorte experimental, AC-04/05/09/10/13/17 REJECTED, AC-06/07 INCONCLUSIVE e AC-01–03 APPROVED preservados. Aptidão total **INAPTO para satisfazer o orçamento F0**; aprovar a entrega documental negativa não satisfaz a regra de conclusão do produto.

## Revisão r5 — 2026-12-01

### 1. Prompt

Pedido vigente (literal): "corrija essa única falha". Refere-se à resposta X11 a 200% e 900×700 do D12, 135,395624 ms contra 120 ms. Rota Completa, risco material de composição e validade de evidência. A autorização cobre uma nova cópia experimental e os documentos afetados; promoção permanece uma decisão distinta.

#### 1 - Objetivos

Eliminar o excedente da célula X11 por otimização sustentada por medição do caminho executado, preservando recorte, raster, foco e as outras onze células.

#### 2 - Requisitos

- Vincular o controle D12 aos 389 inputs congelados e atribuir o residual a estágio por decomposição ou controle contrastante equivalente, com efeito observado em frame e ação→pixel.
- Preservar o corpus de equivalência e as jornadas, oráculo: testes e contratos nativos vigentes da r4.
- Revalidar as doze células sem modificar fixture, instrumento, ROI, limite ou tratamento de amostras válidas, oráculo: ADR F0 e AC-04.
- Entregar patch, perfil e binários reproduzíveis, revisão independente e estado documental que distingue experimento e produto.

#### 3 - Restrições

- POL-05/06/10/11 e RQ-01/03 permanecem vigentes. Ferramentas recebem caminhos explícitos; nenhum acesso ou enumeração do conteúdo vedado, direto ou indireto, nem comando global de alcance incerto.
- Trabalhar em nova cópia nominal de D12, sem modificar fontes canônicas, lockfiles canônicos ou controles congelados. Cargo locked/offline, sem download, Git mutável, promoção ou persistência.
- Não retirar amostra válida, repetir até ocultar negativo, reduzir ROI, mudar coleta ou relaxar raster. Diagnóstico instrumentado é separado do binário de aceite.
- Ajuste real de build pode ser candidato somente com decisão explícita sobre sua relação com o perfil dev e ADR; conservar controle D12 e registrar a mudança, sem apresentar perfis diferentes como configuração idêntica.
- Raiz controla GUI e reserva CPU das janelas cronometradas; compilação e testes intensivos aguardam coordenação. Sem layout novo previsto.

#### 4 - Critérios de Aceitação

- AC-19: O mecanismo corrigido responde ao residual observado do D12 | método: verificar bindings, decompor tempo por estágio com instrumentação diagnóstica ou controle contrastante equivalente e confrontar efeito em frame e ação→pixel, oráculo: D12 congelado e mesmos instrumentos F0 | esperado: causa e limites atribuídos a entradas identificadas, otimização reproduzível no candidato congelado e diferença de perfil explicitada quando aplicável.
- AC-20: O candidato conserva composição e jornadas da r4 | método: replay dos treze testes renderer, RGBA/metadados, jornadas X11/Wayland e checks Cargo focados offline, oráculo: igualdade exata do raster e contratos exercitados na r4 | esperado: exit 0 aplicáveis, zero divergência não autorizada e zero pixels diferentes no retorno de foco X11.
- AC-21: O candidato congelado satisfaz o orçamento GUI original | método: sondas críticas e matriz de doze células com três aquecimentos, vinte amostras e três janelas ociosas por célula e recomposição independente, oráculo: ADR F0 e AC-04 | esperado: todas as respostas ≤120 ms, frames ≤125 ms, RSS ≤64 MiB e CPU ≤5%, sem descartes de amostras válidas ou células ausentes.
- AC-22: A entrega experimental e seus limites são reproduzíveis | método: revisão independente de patches, bindings, grafo/impacto e gates focados de matriz/evidence, oráculo: GOV-05 e workflow | esperado: evidência atual, recomendação fundamentada, estados coerentes e observações r1–r4 preservadas, sem inferir promoção ou fechamento do produto.

#### 5 - Entrega

Revisão r5 com candidato congelado, patch, controles, medidas, parecer e documentos atuais. Regra de conclusão: AC-19–22 APPROVED ou NOT APPLICABLE justificado, observações anteriores preservadas e gates focados exit 0. Falha obrigatória mantém a correção incompleta; aptidão experimental não fecha F0 nem autoriza promoção.

### 2. Esclarecimentos

SUPOSIÇÃO: permanecem envelope, host, fixtures e coleta adotados. Não há pergunta necessária para executar a correção experimental autorizada. O efeito do perfil é hipótese a testar, não aprovação antecipada. O piloto de perfil da baseline histórica falhou; a hipótese desta revisão é seu efeito específico sobre D12.

### 3. Especificação

- REQ-19: Identificar a parcela causal e demonstrar redução no caminho ação→pixel com fontes, configuração e binários vinculados.
- REQ-20: Preservar raster, transformação/clip, máscaras, invalidação textual e jornadas nativas.
- REQ-21: Satisfazer as doze células e os limites adotados no candidato congelado.
- REQ-22: Entregar configuração e patch reproduzíveis, parecer independente e documentação coerente.
- AC-19 → REQ-19
- AC-20 → REQ-20
- AC-21 → REQ-21
- AC-22 → REQ-22

Spec viva: `sdd/specs/f0-gate.md`. Cenários rejeitados: perfil apresentado como inalterado, regressão raster aceita por tolerância nova, último frame leve atribuído a todo o trabalho, piloto substituindo matriz e candidato confundido com produto. Observações r1–r4 são históricas preservadas, inclusive a reprovação AC-17 no perfil anterior.

### 4. Plano

Disposição experimental r5, confirmada pela raiz: sucede a restrição de perfil da r4 somente para a nova cópia dev, acrescentando `[profile.dev.package.iced_tiny_skia] opt-level=3`. O pacote tiny-skia conserva opt-level=3, assim como toolchain, lockfile, features e instrumentos. O ADR F0 adota dev e não fixa opt-level por pacote; a configuração anterior continua controle e a nova configuração pertence à identidade do candidato. Não altera perfil canônico, orçamento, ADR ou decisão de promoção.

| Decisão | REQ | Escolha | Alternativa descartada e motivo |
|---|---|---|---|
| D-23 | REQ-19, REQ-22 | Nova cópia desde os 389 inputs D12 com precondições e bindings pré/pós | D12 mutável ou target sem atribuição perde a base de comparação |
| D-24 | REQ-19 | Controle contrastante D12/D12-P com mudança única de perfil e medidas nativas; decomposição exclusiva se não discriminar | Microtentativas sem hipótese não atribuem o residual |
| D-25 | REQ-19, REQ-20, REQ-21 | Override dev somente de iced_tiny_skia, mantendo D12 como controle e raster exato | Release ou otimização global altera mais variáveis; aprovação retroativa viola observações |
| D-26 | REQ-20 | Replay dos oráculos congelados e jornadas X11/Wayland | Tolerância nova ou algoritmo por backend/escala mascara regressão |
| D-27 | REQ-21 | Diagnóstico crítico antes da matriz integral no frozen final | Piloto e rerun seletivo não satisfazem doze células |
| D-28 | REQ-19, REQ-20, REQ-21, REQ-22 | Parecer independente, recomposição e integração documental | Hash ou orçamento experimental isolado não fecha F0 |
| D-29 | REQ-19, REQ-20, REQ-21 | Após diagnóstico, D13 desliga AA somente no fill sólido retangular com máscara e quatro bordas físicas inteiras, conservando path, paint, máscara e omissões | fill_rect, remoção de máscara, união e mudança de scanner adicionam mecanismos; não são necessários para testar a hipótese mínima |
| D-30 | REQ-19, REQ-20, REQ-21 | Após D13 negativo, D14 testa fill opaco inteiro sem máscara sobre interseção exata do shape e suporte binário validado por bytes | Inferir retângulo por sondas de bordas ou cache de validação sem controle de mutação não prova equivalência; AA geral, blending translúcido e agrupamento permanecem fora |

Skills lidas:

| SKILL.md | Motivo | Contribuição |
|---|---|---|
| `.codex/skills/prompt/SKILL.md` | raiz/orquestrador/planejador | Prompt e autorização experimental |
| `.codex/skills/performance-engineering/SKILL.md` | planejador/orquestrador | Hipótese e comparação de custo no caminho crítico |
| `.codex/skills/software-delivery/SKILL.md` | planejador/orquestrador | Identidade de configuração, fontes e frozen |
| `.codex/skills/observability-and-diagnostics/SKILL.md` | implementador/verificador r5 | Timers diagnósticos agregados, hipótese, fronteiras e custo de observação |
| `.codex/skills/rust/SKILL.md` | planejador | Build pinado offline e invariantes |
| `.codex/skills/iced-engineering/SKILL.md` | planejador | Composição e jornadas nativas |
| `.codex/skills/software-testing/SKILL.md` | planejador | Oráculos e regressões exatas |
| `.codex/skills/software-design/SKILL.md` | planejador | Alternativas locais e semântica preservada |

### 5. Itens de trabalho

Prefixo de evidência `sdd/tasks/FECHAMENTO-F0-20261201/r5/`. Raiz é dona exclusiva de `gui/` e `sdd/project.md`; orquestrador de task/spec/open-questions; implementador de `implementation/` e nova cópia nominal; verificador de `verification/`. Não há layout novo; equivalência técnica não renova o parecer visual de layout.

| Item | D | Arquivos (dono) | Depende de | Teste | Pronto quando | Skill |
|---|---|---|---|---|---|---|
| T-29 | D-23 | Nova cópia nominal e implementation/ (implementador-r5) | gate r5 | 389 inputs conferidos, deltas intencionais e bindings AC-19, AC-22 | Base D12 preservada e cópia atribuída | `software-delivery` |
| T-30 | D-24 | Configuração/diagnóstico (implementador); gui/ (raiz) | T-29 | Contraste mesmo coletor/ROI/poll, quadro pesado e ação→pixel AC-19 | Hipótese/predição registradas e medida discriminante preservada | `performance-engineering` |
| T-31 | D-25 | Perfil dev da nova cópia (implementador) | T-29 | Delta único, Cargo offline e efeito medido AC-19, AC-20, AC-21 | Candidato identificado, equivalência e orçamento avaliados | `software-delivery` |
| T-32 | D-26 | Testes/frozen (implementador); jornadas (raiz) | T-31 | Treze testes, RGBA/metadados, foco e jornadas AC-20 | Exit 0 e zero divergências não autorizadas | `software-testing` |
| T-33 | D-27 | gui/ (raiz) | frozen T-32 | Doze células, 36 warmups, 240 respostas/correlações, 36 janelas AC-21 | Todas as células observadas e limites conferidos sem descartes | `performance-engineering` |
| T-34 | D-28 | verification/ (verificador independente) | T-29–33 por AC | Fontes/configuração reais, replays e recomposição AC-19, AC-20, AC-21, AC-22 | Parecer atual por critério, inputs e limites | `software-testing` |
| T-35 | D-28 | task/spec/open-questions (orquestrador); project.md (raiz) | T-34 | Matriz, evidence e spec focadas AC-22 | Estados atuais e históricos coerentes, gates exit 0 | `nenhuma: integração conforme workflow` |
| T-36 | D-29 | engine.rs e testes na nova D13; implementation/ (implementador-r5) | diagnóstico T-30 | AA ligado/desligado em buffers inteiros, guard/fallback, controle D2 e corpus original AC-19, AC-20, AC-21 | Zero divergências e ganho avaliado no frozen sem diagnóstico | `rust` |
| T-37 | D-30 | engine.rs e testes na nova D14; implementation/ (implementador-r5) | T-36 e diagnóstico C | Opaco com máscara vs None em buffer inteiro, RGB fracionário/limiares, máscaras alheias/mutadas/parciais e regressões AC-19, AC-20, AC-21 | Equivalência exata e custo do caminho conservador avaliados no frozen | `rust` |

T-36 sucede a hipótese de suficiência do perfil isolado. Guard proposto: Background::Color após validação de Paint, quatro raios normalizados zero, máscara Some, transformação finita de escala positiva/translação sem skew e os quatro extremos do path efetivamente transformado finitos e inteiros. Fallback mantém AA para gradiente, raio, fração, reflexão/transformação inválida e máscara None. Bordas e sombras mantêm caminho original. Os testes comparam máscara binária e cobertura parcial, alfa zero/negativo zero/baixo/translúcido/opaco, RGB fracionário, fases e larguras junto aos limites SIMD, quatro escalas e omissões futuras com zero/uma/múltiplas/33 exclusões; incluem referência D2 e prova de execução do guard. T-32–34 reobservam o frozen D13 se T-36 passar.

T-37 mantém guard D13 e exige alfa exatamente 1, bounds do clip coincidentes e identidade/dimensões da máscara registrada na geração pelo engine. Além das sondas de suporte, valida no uso todos os bytes: dentro do retângulo 255 e fora 0. Assim, máscara externa, trocada, parcial, com buraco/pixel extra ou mutada no mesmo buffer não é admitida pelo fast path; fallback conserva D13. Shape físico inteiro intersectado com suporte vira path físico/transformação identidade/None, com paint e omissões futuras preservados; borda/sombra não mudam. A comparação cobre pipeline HQ/LP, fases/tails, tiling e cores junto a limiares de arredondamento. O custo de varrer a máscara é parte da medição; nenhuma cache de validade sem prova de mutação é autorizada por esta decisão.

Refinamento antes do primeiro teste D14: o fast path exige também `!paint.force_hq_pipeline`, o default LP do engine; HQ mantém o caminho original. Uniform color e memset LP compartilham a conversão dos canais, enquanto HQ é contrafactual separado que pode divergir nos meios tons e não será generalizado. Sem omissões futuras, exigir igualdade integral antes de clear. Com omissões, comparar todos os bytes e admitir diferença intermediária somente no suporte exato dos clears futuros já permitido por D12; fora dele deve ser idêntico e o buffer final inteiro após clears deve coincidir. Alterar origem do path pode mudar os blocos omitidos, mas nunca ampliar a área dessa permissão. Preservar negativos e provar o fallback HQ contra referência.

Disposição após primeiro corpus D14 negativo, confirmada pela raiz: máscaras geradas válidas continuam comparadas à referência D2. Para máscara adversarial alterada fora do suporte gerado, provar primeiro a divergência herdada D13 versus D2 e preservá-la como negativo; exigir então D14 fallback byte-idêntico ao corpo integral D13. Alfa 0,37 não entra no fast path opaco e a otimização D13 já usa output_clip que pode ignorar pixel exterior arbitrário. O novo caminho só pode executar com integridade do suporte demonstrada. A disposição não aceita divergência nova nem remove a falha inicial; acrescenta um controle diferencial para distinguir preservação de comportamento e correção de uma limitação herdada fora da geração válida.

Janelas cronometradas não concorrem com Cargo. A decomposição r4 recebida da raiz tem dois frames em cada uma das vinte amostras: o pesado chega a 101,195720 ms e o intervalo após o segundo retorno a 29,629 ms no pior caso. Buscar 85–88 ms no pesado é estimativa diagnóstica, nunca novo limiar. Não suprimir present/redraw sem distinguir exposição do SO e alteração interna.

### 6. Coerência

Plano do contexto independente `plan_r5` integrado; disposição experimental de perfil confirmada pela raiz. Alcance do gate inspecionado pelo escritor em `sdd/tools/validate.py` e `sdd/tools/sddtask.py`: task nomeada, autoridades/template existentes, skills nomeadas e inputs explícitos. Sem enumeração global ou ferramenta do auditor. `python3 sdd/tools/validate.py --root . --task FECHAMENTO-F0-20261201 --matrix`: exit 0 antes da implementação; REQ-19–22 cobertos sem órfãos. Gate declara coerência, não aceite.

### 7. Execução

T-29–32 delegados ao contexto novo `impl_r5` após gate de coerência. Primeira variante nominal `/tmp/ox-f0-r5-candidate-D12P`; configuração experimental é a única mudança planejada. Controles e negativos r1–r4 permanecem preservados.

T-29 conferiu 389 inputs, sendo 388 byte-idênticos e único delta em Cargo.toml. T-31 congelou D12P com override dev opt3. Testes renderer (13), vinte RGBA, dezesseis metadados, fmt/check/Clippy/test workspace e metadata offline passaram. O grafo de 213 pacotes foi recomposto pelo verificador, sem diferença normalizada; perfil normal do renderer passou de 0 a 3, tiny-skia manteve 3 e app 0. O frozen vem do mesmo procedimento native-compile com xtest unificado usado por D12, explicitado em native-profile-effective.json; target/debug mutável posterior não é o frozen.

O contraste contemporâneo informado pela raiz reprovou a hipótese de suficiência do perfil isolado: D12 chegou a 154,536881 ms de resposta e 116,887420 ms de frame; D12P já registrou resposta válida de 136,057665 ms. As medidas completas serão vinculadas após congelar os brutos. A continuação T-30 usa nova cópia diagnóstica e segmentos agregados por frame de buffer/damage, clear, quads, texto/imagem e present, sem alterar o instrumento de aceite ou o frozen D12P. Nenhuma repetição substitui os negativos válidos.

O contraste final congelado mediu D12P 136,255965 ms de resposta e 109,674446 ms de frame, ambos confirmados pelo verificador; a resposta reprovou. A cópia `/tmp/ox-f0-r5-diagnostic-B` preservou algoritmo e recebeu 24 contadores de estágio e dezesseis classes. Seus 390 inputs e limites de timers foram inspecionados independentemente. A sonda instrumentada produziu 126 marcadores, resposta de 143,172870 ms e frame de 115,287389 ms; esses números não aprovam orçamento. No quadro pesado observado, draw consumiu cerca de 114 ms, quads 89 ms e fills 81 ms; fills sólidos sem raio com bordas físicas inteiras e máscara Some consumiram cerca de 46 ms. São tempos wall-clock aninhados, não CPU somável. O diagnóstico motivou D-29/T-36; não há evidência para otimizar present.

D-29/T-36 passaram no gate de matriz focado antes da edição. D13 foi criado dos 389 inputs D12P, conservando o perfil experimental; runtime delta somente em engine.rs e acréscimos de teste em f0_repaint.rs. O implementador observou quinze testes passando (treze originais e dois novos), vinte RGBA idênticos aos controles e dezesseis casos de metadados. O corpus novo comparou 19.200 buffers inteiros antes/depois de clears, dois casos de tiling 8192/8208 e 144 quads contra a referência D2 (24 elegíveis e 120 fallback), sem divergência. fmt/check/Clippy/test workspace/metadata offline passaram. A variante foi congelada sem instrumentação diagnóstica, com bind nominal em D13-artifact.json; performance e jornadas ainda requerem observação nativa própria.

O probe C de D13 reprovou resposta: máximo 134,471985 ms, frame 107,415975 ms. O verificador recompôs as vinte amostras e confirmou dois excedentes válidos (128,428494 e 134,471985 ms). Medianas de resposta/frame foram 112,7161745/87,540929 ms, com 23,9209385 ms após o último retorno; séries sequenciais não isolam toda variabilidade do host. A redução mediana não satisfaz o limite de máximo. D-30/T-37 passou na matriz focada com exit 0 e foi delegado como nova D14 desde D13, preservando os negativos.

D14 preservou a falha inicial de comparação com máscara adversarial; o controle pareado provou a diferença herdada D13/D2 de um pixel exterior e D14 idêntico a D13 nessa entrada, com zero execução do ramo opaco. A prova foi reexecutada independentemente. O corpus final de dezenove testes (treze originais e seis novos) passou: vinte RGBA completos iguais a D12, doze controles D2 iguais e dezesseis metadados com zero diferença. A parte opaca incluiu 2.560 cenas LP e 2.295 limiares de cores; 167.484 diferenças intermediárias ficaram somente nas máscaras exatas dos clears futuros, com buffers finais idênticos. Os 390 contrafactuais HQ negativos e o fallback HQ são explícitos; não há generalização para HQ. O caminho conservador valida a máscara inteira por uso, sem cache de confiança.

A sonda crítica D14 teve vinte respostas, três aquecimentos e três janelas ociosas, confirmados por recomposição independente: máximo de resposta 99,350330 ms, frame 66,389477 ms, RSS 40.704 KiB e CPU 0/0/0%; medianas de resposta/frame 73,851519/53,2003755 ms. O piloto não substitui as doze células.

Limitação de ambiente durante verificações seguintes: `/tmp` retornou EDQUOT (quota) apesar de espaço global livre. Workspace test interrompeu antes de executar testes e o primeiro replay independente falhou ao exportar RGBA, sem divergência raster. Logs e saída parcial foram preservados. O replay independente foi repetido no filesystem do projeto, com os mesmos fontes/frozen/oráculos, e passou em dezenove testes. A raiz autorizou temporários de verificação em `application/target/ox-f0-r5-verification`, incluindo TMPDIR, preservando frozen e todas as falhas. Cargo e jornadas afetadas recebem sucessores próprios; não se presume aprovação por erro ambiental.

A raiz moveu integralmente o cache mutável de 2,9 GiB para `application/target/ox-f0-r5-relocated-build`, com aprovação e symlink no endereço original, liberando quota sem apagar seu conteúdo. O teste workspace seguinte encontrou cinco falhas de sockets Unix por TMPDIR longo; todas foram preservadas e os mesmos testes passaram usando TMPDIR=/tmp e CARGO_INCREMENTAL=0 (exit 0, 11,89 s). Fonte e frozen não mudaram. O verificador inspecionou comando, condições e o sucesso de cada caso antes falho. Fmt, check, Clippy e metadata já tinham exit 0.

As jornadas finais X11 e Wayland passaram após retomar os lançamentos afetados pela quota. O verificador recompôs quatorze arquivos e os dois PPMs 1280×820, observando zero diferenças RGB e delta zero no retorno de foco. A matriz serial final, sem Cargo concorrente, passou nas doze células: 240 respostas, 36 aquecimentos e 36 janelas ociosas, sem descarte. Quarenta arquivos foram vinculados e recompostos independentemente. Máximos X11 102,326516 ms de resposta, 69,312662 ms de frame e 40.528 KiB; Wayland 67,986930 ms, 48,765254 ms e 55.548 KiB. CPU registrou zero na resolução dos contadores em todas as janelas. A janela crítica X11 passa com os mesmos limites; negativos de controles anteriores não são apagados.

A entrega D14 contém 69 arquivos vinculados. O verificador recompôs os cinco diffs encadeados e os três consolidados D12→D14, conferiu os 389 inputs, o grafo de 213 pacotes, notices preservados, 129 fontes backend e seis fixtures. Diffs intermediários inicialmente desatualizados foram reparados a partir das fontes reais, com a falha de replay preservada; runtime/frozen não mudaram. Não houve rebuild independente ou benchmark backend/histórico novo. `impl_r5` encerrou o trabalho delegado, sem Cargo ativo.

### 8. Validação

Contexto independente `verify_r5`, sem histórico de implementação. Reexecutou o renderer frozen e recompôs brutos, patches, identidades e grafos; checks Cargo/jornadas nativas foram inspecionados e recompostos, não reexecutados por esse contexto. Observações preliminares e falhas ambientais permanecem nos artefatos. A aprovação experimental não renova AC-17 no perfil antigo. AC-05/10/14/18 sucedem somente os inputs documentais alterados.

| Input | Caminho ou saída | Papel | SHA-256 |
|---|---|---|---|
| I-167 | `sdd/tasks/FECHAMENTO-F0-20261201/r5/implementation/D14-report.md` | material | `ddd59dfd58c70d54f3fcaff7c740f8ee353511f94bb81b7fcd11538eb8307781` |
| I-168 | `sdd/tasks/FECHAMENTO-F0-20261201/r5/implementation/D14-artifact.json` | configuração | `31085434b3a66fe3340c44b3d9f658f88d11786ec0df592c4673462d9e91fa65` |
| I-169 | `sdd/tasks/FECHAMENTO-F0-20261201/r5/implementation/D14-pre-build-inputs.json` | configuração | `4d49323d2e55b5de9f8abf22d9ca7f938ea5e6cdf6e6d9c4edcd11d9b562e353` |
| I-170 | `sdd/tasks/FECHAMENTO-F0-20261201/r5/implementation/D14-final-bindings.json` | configuração | `69730d6d10601fc783680675a6086f77587e9efd8976fa5d36523021badef57a` |
| I-171 | `sdd/tasks/FECHAMENTO-F0-20261201/r5/implementation/D14-delivery.json` | material | `f70f85631d3d923329609c8e60fc6be2c9ad5ff4aa65699d8b4cbed535c7644f` |
| I-172 | `sdd/tasks/FECHAMENTO-F0-20261201/r5/implementation/D14-rebuild.json` | configuração | `31294bdb8213b1b89c76382f0a90ecd95ee5ab59896bf5e220c3e1b550c6764a` |
| I-173 | `sdd/tasks/FECHAMENTO-F0-20261201/r5/implementation/D14-final-engine.rs` | material | `63bd9cecee35d1f4042a3fb4180377e23f0df3731e21f32edf21c90784f45c14` |
| I-174 | `sdd/tasks/FECHAMENTO-F0-20261201/r5/implementation/D14-final-f0_repaint.rs` | oráculo | `60b84c0922a1d66d6bfd8a496b8c3ea06eeab51523d154bd05a4caa5a164be08` |
| I-175 | `sdd/tasks/FECHAMENTO-F0-20261201/r5/verification/D14-bindings-independent.json` | material | `a40d32dc1e491c9b6f22cc0183a964f089c8dd077c39ecd18bbd07dfa7527ebd` |
| I-176 | `sdd/tasks/FECHAMENTO-F0-20261201/r5/verification/candidate_sources.py` | oráculo | `5f5c623d86574f85bfb0e16a67728926edf81d279d95ed2b0693514917469356` |
| I-177 | `sdd/tasks/FECHAMENTO-F0-20261201/r5/verification/D14-renderer-independent.json` | material | `ec5691b1e883073dc2c116bf046e205a695e24ab586831153e2d1e8755273adb` |
| I-178 | `sdd/tasks/FECHAMENTO-F0-20261201/r5/verification/replay_renderer.py` | oráculo | `0d64f36d9fe5db5b24c915e9b2e31ac200c0d5dc0293b10da58d30be4158450c` |
| I-179 | `sdd/tasks/FECHAMENTO-F0-20261201/r5/verification/D14-graph-profiles-independent.json` | material | `92a0a0ffd87cd6ca55868c9600ade4eb0c52ad6824fa21375d1c13774ddeed8f` |
| I-180 | `sdd/tasks/FECHAMENTO-F0-20261201/r5/verification/graph_profiles.py` | oráculo | `6e375afaca298e800c02c8d06d18f343cb13903e62cec72e2e2da50c0a617540` |
| I-181 | `sdd/tasks/FECHAMENTO-F0-20261201/r5/verification/D14-impact-independent.json` | material | `6e7c3d6941bcec254ffd16cb595408da9ef46e6a543f2734ea30f3301ea7214b` |
| I-182 | `sdd/tasks/FECHAMENTO-F0-20261201/r5/verification/impact.py` | oráculo | `bf89bbd309adf9b0e2b99c5ef2590d4857a7aa690f2dd50539a599b6be8d82ef` |
| I-183 | `sdd/tasks/FECHAMENTO-F0-20261201/r5/verification/D14-patches-independent.json` | material | `02246314961755621fb057305ace5a3b1fd2b0ffb2698944678f8c16ef5a3565` |
| I-184 | `sdd/tasks/FECHAMENTO-F0-20261201/r5/verification/patch_replay.py` | oráculo | `3237775cc387bda2997453e15c29a55c76fb9abf9c8e04bd6ba791aed6567bb7` |
| I-185 | `sdd/tasks/FECHAMENTO-F0-20261201/r5/verification/profile-contrast-independent.json` | material | `5a732355dc87aa15c2bae58d30aaf20791ffd55dd15f1bc9c167f74b6f0a5401` |
| I-186 | `sdd/tasks/FECHAMENTO-F0-20261201/r5/verification/contrast.py` | oráculo | `c463110031d934475776069acd4d9d76beb80ea11d30cb415906164a4e36b10b` |
| I-187 | `sdd/tasks/FECHAMENTO-F0-20261201/r5/verification/diagnostic-stages-independent.json` | material | `0b4c282d4d1c8b451cb4c146a42d168c37f427db1ba0a4af7bb8bc0a50fed781` |
| I-188 | `sdd/tasks/FECHAMENTO-F0-20261201/r5/verification/diagnostic_reduce.py` | oráculo | `1bb44b7e9c6384576cc046dfb6907a656c6cc9dd4465fcd8dfe753523bf61463` |
| I-189 | `sdd/tasks/FECHAMENTO-F0-20261201/r5/verification/diagnostic-source-independent.json` | material | `8e6603a59c8d309b85d6466dac567ed6931ba8e9503a6231e7f6ea70a63685ca` |
| I-190 | `sdd/tasks/FECHAMENTO-F0-20261201/r5/implementation/diagnostic-plan.json` | configuração | `15d7d1b74bf9bc4baef79ad1683f95a4f5eb4a3bce19e6e0e49a9531098d34e5` |
| I-191 | `sdd/tasks/FECHAMENTO-F0-20261201/r5/verification/D14-critical-independent.json` | material | `614bfc30f67153fe4a41fe0e38f9d728be08e1b03a215a0c27a1008dcaab76d5` |
| I-192 | `sdd/tasks/FECHAMENTO-F0-20261201/r5/verification/reduce_gui.py` | oráculo | `1d07728e613effd71d14689161be6c1289116f1bdec0bd2f1c23b6eb7a0edecf` |
| I-193 | `sdd/tasks/FECHAMENTO-F0-20261201/r5/gui/final-journeys/summary.json` | material | `84fd708bd20ec42609bc8b2f4978c09598a174b6f5cae95f8b561be4dd1b4951` |
| I-194 | `sdd/tasks/FECHAMENTO-F0-20261201/r5/gui/final-journeys/manifest.json` | configuração | `c4306267f2a784400956546d5cefe9830ab5562d48702c4a007b6e940cb10b5f` |
| I-195 | `sdd/tasks/FECHAMENTO-F0-20261201/r5/verification/D14-journeys-independent.json` | material | `9740cbf6e3dbc9e593ed8a599c22cfe3557331fdb6c62025c0aecafad3effc51` |
| I-196 | `sdd/tasks/FECHAMENTO-F0-20261201/r5/verification/journeys.py` | oráculo | `3573dc4948596d7a770da51f4a31f109749eb343eb91bb992d49f5664196a925` |
| I-197 | `sdd/tasks/FECHAMENTO-F0-20261201/r5/gui/final-matrix/summary.json` | material | `68e95c40380995dbc2e0da28b3a40bb38fbfc9f7d26f75947bb5ca2616733337` |
| I-198 | `sdd/tasks/FECHAMENTO-F0-20261201/r5/gui/final-matrix/manifest.json` | configuração | `c2e7c789c505d5db1760cfa7d94872ce6e4e262dc4fe5bc6eff87255692b315e` |
| I-199 | `sdd/tasks/FECHAMENTO-F0-20261201/r5/verification/D14-matrix-independent.json` | material | `90b3352d7fdb7396a9d7caf94e693f1ec700995bd27ba45494df409203babb27` |
| I-200 | `sdd/tasks/FECHAMENTO-F0-20261201/r5/verification/matrix_reduce.py` | oráculo | `ea7fdd34e41d14cfb2edb7a2402a4b6550ca9e1d9638ddf6944ddf5fb01211b0` |
| I-201 | `sdd/tasks/FECHAMENTO-F0-20261201/r5/clause-successor.md` | material | `ab8e6d8f95a1ec11706b4c6e7e6cea2daf52ceaac80f77cea39416b52903d4bf` |
| I-202 | `sdd/specs/f0-gate.md` | material | `c8ab0b11613caefc3e4e10352ad6497f58bd84695e4ced6802900369b97661b5` |
| I-203 | `docs/decisions/open-questions.md` | material | `ba5a27ab7572f94836a4557074576593459a9a080ce9b002fff72d53c0702072` |
| I-204 | `sdd/project.md` | configuração | `3ee6806a9c24714a60831a06002b2f12e1fbe0c167fa0e8125770c995436deb9` |
| I-205 | `sdd/tasks/FECHAMENTO-F0-20261201/r5/verification/D14-cargo-independent.json` | material | `4435ce6be3294436dd029816e7ad2bcf906e83e85b9b1c9e1cda23394bc3fd9a` |
| I-206 | `sdd/tasks/FECHAMENTO-F0-20261201/r5/verification/cargo_review.py` | oráculo | `29fb14b06203ae5448cf4017fc8de8a8bdf9994884667539edf6989a434d5e07` |
| I-207 | `sdd/tasks/FECHAMENTO-F0-20261201/r5/verification/D14-delivery-independent.json` | material | `7f14a465120d6b41018c401d47a0174e585c73fef148ed30623cc90ae47cc37e` |
| I-208 | `sdd/tasks/FECHAMENTO-F0-20261201/r5/verification/delivery.py` | oráculo | `de56aaa187659a9f653cfecc2d48e68539ffb69c729645583f80296dd72103be` |
| I-209 | `sdd/tasks/FECHAMENTO-F0-20261201/r5/gui/D14-matrix-report.md` | material | `ec03661b9af10ec7281e0bd4cd1aa871c060af4f39b33ab6b4ad7e99cc64aa12` |
| I-210 | `sdd/tasks/FECHAMENTO-F0-20261201/r5/verification/D14-inherited-proof-independent.json` | material | `9c899cdb1235c1b94b2233723bb52502532256e97f9c93dd007ab348fc540502` |
| I-211 | `sdd/tasks/FECHAMENTO-F0-20261201/r5/verification/D14-oracle-review.md` | material | `e4341f290d84a46cf5f1301407535c67b089993d98e2733168d4eafe54df55ca` |
| I-212 | `sdd/tasks/FECHAMENTO-F0-20261201/r5/implementation/D14-attempts.json` | material | `de56b79b632486cc449d56443c8f920e28313ac5d84568dac279b03cec51bda5` |
| I-213 | `sdd/tasks/FECHAMENTO-F0-20261201/r5/implementation/artifact.json` | configuração | `c074daf95908745502ef5049fd0fbcbf3c8f8f7a8ad382e77dc9bf63648ad074` |
| I-214 | `sdd/tasks/FECHAMENTO-F0-20261201/r5/implementation/diagnostic-artifact.json` | configuração | `4901d4f9594bdfc3c8f603c4beab25194ab569df07caac386ad506172e40869d` |
| I-215 | `sdd/tasks/FECHAMENTO-F0-20261201/r5/gui/stage-profile/manifest.json` | configuração | `a6b60d55ad18bcd8c39f7aa5fe26eb657eec74ee40c4b3a368310e9d84838b1f` |
| I-216 | `sdd/tasks/FECHAMENTO-F0-20261201/r5/verification/critical.py` | oráculo | `742545542316586bf723aff207818a9d5136a034a6b02a26d2c30ef287b97d2c` |
| I-217 | `sdd/tasks/FECHAMENTO-F0-20261201/r5/gui/profile-contrast/manifest.json` | configuração | `8338b9791c65ac1605cdc8064f0732526889a485a7b213ca4ad3e04963f8d57f` |
| I-218 | `sdd/tasks/FECHAMENTO-F0-20261201/r5/gui/integer-rect-probe/manifest.json` | configuração | `79b33dfdf62e60555659cb70e768bc5adfb49b3aede34201699563045cc635e0` |
| I-219 | `sdd/tasks/FECHAMENTO-F0-20261201/r5/gui/opaque-rect-probe/manifest.json` | configuração | `0e8cd0490e24f9a0814b9e4cff731b80858393ca4404094f5de5df98c033fe3e` |
| I-220 | `sdd/tasks/FECHAMENTO-F0-20261201/r5/verification/D14-renderer-quota-failure.json` | material | `0a7c29a30b70c8256e06d80065b6cd21c6264b268ba6175311f0cf35d2d02176` |
| I-221 | `sdd/tasks/FECHAMENTO-F0-20261201/r5/verification/observations.md` | material | `80c0a1504a44171b6457d4f314296404ffedfb1e5de37290f20bf461ab1fd23a` |
| I-222 | `sdd/tasks/FECHAMENTO-F0-20261201/r5/verification/review.md` | material | `b57ff93ae8a855662fb2a025792e942e5f233b1d9fe7529955ef0d8dba214eba` |
| I-223 | `sdd/tasks/FECHAMENTO-F0-20261201/r5/verification/gates-pre-independent.json` | material | `930f20aa690dac0146cbac021f91450eb0f8c8d07f5d3d2eff21c1134d5c3c71` |

| AC | Critério (SHA-256) | Método executado | Inputs | Resultado observado | Estado |
|---|---|---|---|---|---|
| AC-05 | `54021f6c0907d012a5529097ee3bb9349487ddbecf6e5d1ad53d7cfa91b5f41d` | Reobservação documental das vinte cláusulas e sucessores de r5, preservando os resultados de produto | I-01, I-02, I-151, I-162, I-201, I-202, I-203, I-204, I-221, I-222 | O produto continua com Q08 reprovado e Q10 inconclusivo; D14 experimental passou no orçamento, sem promoção | REJECTED |
| AC-10 | `18bfd32bd2eb3bfb911daa52fcbfa642d280e089bb332a3755082a94f963846e` | Reobservação por cláusula e coerência dos documentos atuais, sem renovar o produto por resultado experimental | I-01, I-02, I-151, I-162, I-201, I-202, I-203, I-204, I-221, I-222 | Pendências obrigatórias do produto continuam abertas; correção r5 não fecha F0 | REJECTED |
| AC-14 | `342e3df5f2d386b82a999c9318fdf8c2539d4efc55b499e219d3be6649901047` | Reobservação documental da entrega histórica r4 e de seus sucessores atuais | I-02, I-119, I-123, I-146, I-149, I-162, I-201, I-202, I-203, I-204, I-221, I-222 | Entrega experimental negativa r4 continua fundamentada e preservada; r5 não renova o orçamento histórico nem promove produto | APPROVED |
| AC-18 | `0a95c7a05a8d7b7f377f483bcb81f1af93ef142ae881d7f45493f4ba7ac7711e` | Reobservação documental dos resultados históricos D12, preservando a falha e a entrega qualificada da r4 | I-02, I-119, I-123, I-146, I-149, I-162, I-201, I-202, I-203, I-204, I-221, I-222 | Correção funcional e entrega negativa D12 permanecem sustentadas; mudança de perfil r5 é explicitamente experimental | APPROVED |
| AC-19 | `2df93e89953f49df8012c1bd77dbb8cac813088a75015bffc4bb63f288bab77e` | Contraste de perfil, decomposição independente de 126 marcadores e vinte quadros pesados, inspeção das fontes reais e recomposição crítica/final | I-02, I-120, I-167, I-168, I-169, I-170, I-173, I-175, I-176, I-185, I-186, I-187, I-188, I-189, I-190, I-191, I-192, I-199, I-200, I-213, I-214, I-215, I-221, I-216, I-217, I-218, I-219, I-222 | Custo localizado em fills; perfil isolado e AA isolado insuficientes, negativos preservados. D14 opaco com suporte integralmente validado reduz frame/resposta nas condições medidas; wall-clock e séries sequenciais, sem atribuição universal de CPU | APPROVED |
| AC-20 | `290d067cd7bfc81949767316f77b0ee7c9c6347b4e0ecc4ca815d752b356fa46` | Replay independente do frozen de dezenove testes, vinte RGBA, controles D2, prova adversarial e HQ, inspeção dos checks Cargo e recomposição das jornadas/foco | I-02, I-168, I-173, I-174, I-175, I-176, I-177, I-178, I-193, I-194, I-195, I-196, I-205, I-206, I-210, I-211, I-212, I-221, I-220, I-222 | Treze testes originais e seis novos passam; vinte RGBA iguais D12, doze controles D2 e dezesseis metadados exatos. Jornadas X11/Wayland passam e foco X11 zero pixels/zero delta. Checks finais exit 0, falhas quota/TMPDIR preservadas | APPROVED |
| AC-21 | `24ad86663b974f557954120fa824652c3815b83e8a3588765b04bbe9819d1243` | Recomposição independente dos brutos das doze células e do piloto crítico, por PID/geometria/amostra, com análise de impacto backend/histórico | I-02, I-04, I-168, I-181, I-182, I-191, I-192, I-197, I-198, I-199, I-200, I-209, I-221, I-216, I-219, I-222 | Doze de doze passam: 240 respostas, 36 aquecimentos, 36 janelas ociosas e zero descarte. X11 102,326516/69,312662 ms e 40.528 KiB; Wayland 67,986930/48,765254 ms e 55.548 KiB; CPU 0% na resolução observada. Piloto passa; backend/histórico preservado por impacto, sem novo benchmark | APPROVED |
| AC-22 | `a3f6e305f9d8f34e418fa0eb26aeeb1701260cf95e9b5480e46c808e7bd1ac54` | Revisão independente de entrega/patches, bindings, grafo/impacto, documentação e execução própria dos gates focados de matriz/evidence/spec | I-02, I-164, I-165, I-167, I-168, I-169, I-170, I-171, I-172, I-173, I-174, I-175, I-176, I-179, I-180, I-181, I-182, I-183, I-184, I-201, I-202, I-203, I-204, I-207, I-208, I-212, I-221, I-222, I-223 | Gates focados do escritor e do verificador exit 0; entrega experimental atribuída, patches encadeados e consolidados byte-exatos, grafo 213 e notices preservados. D14 apto no envelope, sem promoção ou fechamento do produto | APPROVED |

Comparações exatas de raster preservam seu domínio: máscaras geradas válidas contra D2; fallback arbitrário contra D13 literal com negativo D2 preservado. Diferenças intermediárias só são autorizadas sob clears futuros exatos, nunca no buffer final. Nenhum rebuild independente, scanout físico ou garantia universal é alegado. Material externo acima de 1 MiB exige retenção dos caminhos e digests dos manifestos; inspeção de bytes não equivale a recompor comandos.


### 9. Fechamento

- Documentação: spec f0-gate, decisões abertas, sucessor das vinte cláusulas, relatório D14, relatório GUI e parecer independente atualizados. Não houve criação/alteração de layout; a equivalência técnica não renova o parecer visual anterior.
- `sdd/project.md`: raiz atualizou o estado final com as doze células aprovadas no candidato, métricas e distinção entre experimento e produto; bytes finais vinculados em I-204.
- Inputs da seção 8 alterados no fechamento: I-201–204 sucedem os documentos anteriores apenas para AC-05/10/14/18, preservando seus resultados históricos. I-167–223 vinculam fonte/configuração, controles, métodos, dados, entrega e parecer r5. I-221 conserva a observação preliminar AC-22 UNVERIFIED por gates; I-222 sucede com APPROVED após gates, sem apagar a observação. Nenhum hash anterior foi renovado.
- Checks de governança: alcance nominal inspecionado; evidence --write e --check --require-all, validate --task --matrix, spec_errors da única spec e diff --check dos quatro documentos tiveram exit 0 pelo escritor. O verificador repetiu matriz/evidence/spec com exit 0 após preflight de 168 inputs. A integração do parecer recebe repetição final registrada em r5/gates/; nenhum check global, automate ou verificação completa foi executado.
- Pendências: produto canônico continua com Q08 reprovado e Q10 inconclusivo pelo notice 0.14.1. Promoção do candidato/configuração exige decisão separada e não ocorreu. Persistência continua fora desta correção. Não houve stage/commit, publicação, download novo ou mudança canônica. Auditoria independente posterior do mantenedor permanece pendente e não foi acionada pelo executor.
- Estado final: incompleta quanto ao F0; correção experimental r5 concluída. AC-19–22 APPROVED, com dezenove testes renderer, jornadas/foco e doze células no orçamento; as reprovações históricas, inclusive AC-17 no perfil anterior, permanecem preservadas. D14 está APTO no envelope experimental observado, sem inferir aceitação ou promoção do produto.

## Revisão r6 — 2026-12-04

Motivo: retomada documental identificada pela varredura `ox-run-WUmzx48z`, tratada em `VARREDURA-20261204` r3. Entradas das observações vigentes mudaram depois da observação registrada; esta revisão preserva a evidência anterior e torna explícita a ausência de nova observação atual.

### 7. Execução

A conferência do diagnóstico nominal identificou 10 critérios dependentes de entradas alteradas. Os critérios e as tabelas históricas de inputs permanecem integrais, com seus hashes originais. A revisão sucede somente as observações dependentes com UNVERIFIED; não repete testes do produto, não recompõe saídas derivadas e não atualiza hashes históricos.

### 8. Validação

#### Observações vigentes da retomada

| AC | Critério (SHA-256) | Método executado | Inputs | Resultado observado | Estado |
|---|---|---|---|---|---|
| AC-01 | `c7f9ab77a20b4cf0072abd7a91f743822ed50278dfebf135353e639685e5697b` | Retomada documental após diagnóstico nominal de entradas alteradas; nenhuma nova observação funcional | — | Entradas históricas I-37, I-38 alteradas; observação anterior preservada abaixo. Reobservar o critério sobre material atual permitido antes de decidir novamente | UNVERIFIED |
| AC-02 | `90515e206319ef53f82ad80ad923b8a8af822ac6b7ac4e0e539e0dcb5841516b` | Retomada documental após diagnóstico nominal de entradas alteradas; nenhuma nova observação funcional | — | Entradas históricas I-08, I-09 alteradas; observação anterior preservada abaixo. Reobservar o critério sobre material atual permitido antes de decidir novamente | UNVERIFIED |
| AC-04 | `f15389a35c3fd3c896a568143769d8f67791a5e4aa92148bb47f8f74c20c0483` | Retomada documental após diagnóstico nominal de entradas alteradas; nenhuma nova observação funcional | — | Entradas históricas I-08, I-09 alteradas; observação anterior preservada abaixo. Reobservar o critério sobre material atual permitido antes de decidir novamente | UNVERIFIED |
| AC-05 | `54021f6c0907d012a5529097ee3bb9349487ddbecf6e5d1ad53d7cfa91b5f41d` | Retomada documental após diagnóstico nominal de entradas alteradas; nenhuma nova observação funcional | — | Entradas históricas I-202, I-203, I-204 alteradas; observação anterior preservada abaixo. Reobservar o critério sobre material atual permitido antes de decidir novamente | UNVERIFIED |
| AC-06 | `dd0422e3f2700faf59b74bcc1437869d573904ed18f22695c6f900442dc02277` | Retomada documental após diagnóstico nominal de entradas alteradas; nenhuma nova observação funcional | — | Entradas históricas I-08 alteradas; observação anterior preservada abaixo. Reobservar o critério sobre material atual permitido antes de decidir novamente | UNVERIFIED |
| AC-07 | `3e771c2771ffbfe27d9a3a091b8a599586608eca7387b51f2b8f9c7fcae241f1` | Retomada documental após diagnóstico nominal de entradas alteradas; nenhuma nova observação funcional | — | Entradas históricas I-08 alteradas; observação anterior preservada abaixo. Reobservar o critério sobre material atual permitido antes de decidir novamente | UNVERIFIED |
| AC-10 | `18bfd32bd2eb3bfb911daa52fcbfa642d280e089bb332a3755082a94f963846e` | Retomada documental após diagnóstico nominal de entradas alteradas; nenhuma nova observação funcional | — | Entradas históricas I-202, I-203, I-204 alteradas; observação anterior preservada abaixo. Reobservar o critério sobre material atual permitido antes de decidir novamente | UNVERIFIED |
| AC-14 | `342e3df5f2d386b82a999c9318fdf8c2539d4efc55b499e219d3be6649901047` | Retomada documental após diagnóstico nominal de entradas alteradas; nenhuma nova observação funcional | — | Entradas históricas I-202, I-203, I-204 alteradas; observação anterior preservada abaixo. Reobservar o critério sobre material atual permitido antes de decidir novamente | UNVERIFIED |
| AC-18 | `0a95c7a05a8d7b7f377f483bcb81f1af93ef142ae881d7f45493f4ba7ac7711e` | Retomada documental após diagnóstico nominal de entradas alteradas; nenhuma nova observação funcional | — | Entradas históricas I-202, I-203, I-204 alteradas; observação anterior preservada abaixo. Reobservar o critério sobre material atual permitido antes de decidir novamente | UNVERIFIED |
| AC-22 | `a3f6e305f9d8f34e418fa0eb26aeeb1701260cf95e9b5480e46c808e7bd1ac54` | Retomada documental após diagnóstico nominal de entradas alteradas; nenhuma nova observação funcional | — | Entradas históricas I-202, I-203, I-204 alteradas; observação anterior preservada abaixo. Reobservar o critério sobre material atual permitido antes de decidir novamente | UNVERIFIED |

As linhas acima registram ausência de reobservação e não sustentam aceitação. Não citam inputs como evidência atual; os IDs históricos indicados no resultado servem somente para localizar a dependência da observação substituída. Critérios sem dependência identificada conservam suas observações e limites anteriores.

#### Observações substituídas nesta retomada (obsoletas)

Cópias literais das linhas anteriormente vigentes, também conservadas nas respectivas revisões de origem. Os resultados, os inputs e os hashes originais permanecem para rastreabilidade; não descrevem nova observação sobre os arquivos atuais.

| AC | Critério (SHA-256) | Método executado | Inputs | Resultado observado | Estado |
|---|---|---|---|---|---|
| AC-01 | `c7f9ab77a20b4cf0072abd7a91f743822ed50278dfebf135353e639685e5697b` | Comparação independente de 7 P/13 Q, adoção, oráculos e aplicabilidade; matriz derivada | I-01, I-02, I-03, I-04, I-05, I-30, I-31, I-37, I-38 | Mapa completo, sem omitir condição obrigatória nem promover adiamentos; aprovação de rastreabilidade não aprova cláusulas falhas | APPROVED |
| AC-02 | `90515e206319ef53f82ad80ad923b8a8af822ac6b7ac4e0e539e0dcb5841516b` | Inspeção de consumidores/fixtures, conferência de fontes/configuração e nova execução Cargo focada locked/offline | I-06, I-07, I-08, I-09, I-10, I-11, I-12, I-13, I-30, I-31, I-39, I-40, I-41 | Checks preservados e testes independentes exit 0; grants negados antes do efeito, cancelamento/reap, identidade, sentinela e stale corretos no envelope de filhos diretos | APPROVED |
| AC-04 | `f15389a35c3fd3c896a568143769d8f67791a5e4aa92148bb47f8f74c20c0483` | Recomposição independente do corpus backend/histórico, 240 respostas GUI, frames, RSS e 36 janelas CPU contra limites adotados | I-02, I-04, I-06, I-08, I-09, I-10, I-11, I-12, I-18, I-19, I-20, I-21, I-22, I-30, I-31 | Backend/histórico e seis Wayland passam. X11 150%900×700 resposta 120,546069 ms e 200%900×700 resposta 179,151755 ms/frame 153,690749 ms excedem 120/125 ms. Piloto isolado não altera produto nem matriz | REJECTED |
| AC-05 | `54021f6c0907d012a5529097ee3bb9349487ddbecf6e5d1ad53d7cfa91b5f41d` | Reobservação documental das vinte cláusulas e sucessores de r5, preservando os resultados de produto | I-01, I-02, I-151, I-162, I-201, I-202, I-203, I-204, I-221, I-222 | O produto continua com Q08 reprovado e Q10 inconclusivo; D14 experimental passou no orçamento, sem promoção | REJECTED |
| AC-06 | `dd0422e3f2700faf59b74bcc1437869d573904ed18f22695c6f900442dc02277` | Extração HTML independente, confronto registro/lock, hash e listagem do archive local exato; revisão factual da lacuna | I-03, I-08, I-44, I-45, I-46, I-47, I-48, I-61, I-62, I-63, I-69 | Checksum exato confirmado; manifesto/VCS atribuídos à publicação; 15 entradas sem LICENSE/NOTICE e endpoints 404/422. Faltam fonte/notice suficientes ou disposição expressa; nenhum juízo jurídico inferido | INCONCLUSIVE |
| AC-07 | `3e771c2771ffbfe27d9a3a091b8a599586608eca7387b51f2b8f9c7fcae241f1` | Recomposição independente da seleção completa, 31 blobs Git, 33 comparações de versões, 19 configurações e cadeias; 11 testes e revisão da exceção | I-02, I-03, I-08, I-28, I-29, I-49, I-50, I-51, I-52, I-53, I-54, I-55, I-56, I-57, I-58, I-59, I-60, I-61, I-62, I-63, I-67, I-68, I-70, I-71 | Advisories dos 213 pacotes cobertos: 30 patched, 2 unaffected, 1 unmaintained sob exceção vigente reexaminada. Q10 conjunto permanece inconclusivo pelo notice. Metadata não recomposta; nenhum grafo candidato revisto | INCONCLUSIVE |
| AC-10 | `18bfd32bd2eb3bfb911daa52fcbfa642d280e089bb332a3755082a94f963846e` | Reobservação por cláusula e coerência dos documentos atuais, sem renovar o produto por resultado experimental | I-01, I-02, I-151, I-162, I-201, I-202, I-203, I-204, I-221, I-222 | Pendências obrigatórias do produto continuam abertas; correção r5 não fecha F0 | REJECTED |
| AC-14 | `342e3df5f2d386b82a999c9318fdf8c2539d4efc55b499e219d3be6649901047` | Reobservação documental da entrega histórica r4 e de seus sucessores atuais | I-02, I-119, I-123, I-146, I-149, I-162, I-201, I-202, I-203, I-204, I-221, I-222 | Entrega experimental negativa r4 continua fundamentada e preservada; r5 não renova o orçamento histórico nem promove produto | APPROVED |
| AC-18 | `0a95c7a05a8d7b7f377f483bcb81f1af93ef142ae881d7f45493f4ba7ac7711e` | Reobservação documental dos resultados históricos D12, preservando a falha e a entrega qualificada da r4 | I-02, I-119, I-123, I-146, I-149, I-162, I-201, I-202, I-203, I-204, I-221, I-222 | Correção funcional e entrega negativa D12 permanecem sustentadas; mudança de perfil r5 é explicitamente experimental | APPROVED |
| AC-22 | `a3f6e305f9d8f34e418fa0eb26aeeb1701260cf95e9b5480e46c808e7bd1ac54` | Revisão independente de entrega/patches, bindings, grafo/impacto, documentação e execução própria dos gates focados de matriz/evidence/spec | I-02, I-164, I-165, I-167, I-168, I-169, I-170, I-171, I-172, I-173, I-174, I-175, I-176, I-179, I-180, I-181, I-182, I-183, I-184, I-201, I-202, I-203, I-204, I-207, I-208, I-212, I-221, I-222, I-223 | Gates focados do escritor e do verificador exit 0; entrega experimental atribuída, patches encadeados e consolidados byte-exatos, grafo 213 e notices preservados. D14 apto no envelope, sem promoção ou fechamento do produto | APPROVED |

### 9. Fechamento

- Documentação: retomada registrada neste arquivo; critérios e evidências anteriores preservados.
- `sdd/project.md`: estado desta correção será integrado pelo escritor de VARREDURA; este item não altera o aceite anterior do produto.
- Inputs da seção 8 alterados no fechamento: nenhum hash histórico renovado; as observações dependentes foram sucedidas por UNVERIFIED sem novos inputs de aceitação.
- Checks de governança: cinco testes nominais de parser, preservação e retomada passaram com exit 0; conferência real deste registro depende do preflight dos inputs efetivos permitidos. Checks globais excluídos por alcance vedado ou incerto.
- Pendências: reobservar os critérios UNVERIFIED com material atual, oráculos e configuração permitidos, em contexto independente qualificado; obter o aceite correspondente antes de encerrar a task. Auditoria independente posterior permanece pendente.
- Estado final: incompleta — retomada documental registrada, sem nova aceitação funcional.

## Revisão r7 — 2026-12-04

Motivo: scripts referenciados pelas observações efetivas receberam correções de qualidade na revisão r3 de `VARREDURA-20261204`. A dependência foi mapeada por caminho e os originais foram preservados antes das edições; esta revisão registra a retomada sem renovar a observação histórica.

### 7. Execução

O mapa dos inputs efetivos identifica 12 critérios dependentes dos scripts alterados. Para cada dependência, o SHA-256 dos bytes da transcrição original preservada foi comparado com o hash histórico registrado, com igualdade, e a fonte atual foi constatada diferente. Nenhum caminho ou hash histórico deste registro foi reescrito.

A proveniência está em `sdd/tasks/VARREDURA-20261204/r3/scripts/originals-receipt.json`; cada campo `path` identifica a fonte e `original` identifica a transcrição byte-idêntica em `r3/scripts/originals/`. A correspondência deste registro está em `sdd/tasks/VARREDURA-20261204/r3/governance/script-dependent-retomada.json`. Essas referências documentam preservação; não constituem novo aceite dos critérios.

### 8. Validação

#### Observações vigentes da retomada

| AC | Critério (SHA-256) | Método executado | Inputs | Resultado observado | Estado |
|---|---|---|---|---|---|
| AC-03 | `53b719bc751f566a783e0a947217025174f2f191e359e716ecff90d5619387b5` | Retomada documental pelo mapa nominal de scripts alterados e conferência dos originais preservados; nenhuma reobservação funcional | — | Scripts históricos I-15, I-17 mudaram; seus bytes originais conferem com os hashes registrados e permanecem em VARREDURA r3. Reobservar o critério sobre as fontes atuais antes de decidir novamente | UNVERIFIED |
| AC-08 | `05864496b79e747b3d88bfa3ebf330bf03ca4d98cec99b3cd822ecdbce80d37a` | Retomada documental pelo mapa nominal de scripts alterados e conferência dos originais preservados; nenhuma reobservação funcional | — | Scripts históricos I-129, I-137, I-145 mudaram; seus bytes originais conferem com os hashes registrados e permanecem em VARREDURA r3. Reobservar o critério sobre as fontes atuais antes de decidir novamente | UNVERIFIED |
| AC-09 | `74b869805c396c334aed609e1daada80b87631aff3968f9674aa066f3d972915` | Retomada documental pelo mapa nominal de scripts alterados e conferência dos originais preservados; nenhuma reobservação funcional | — | Scripts históricos I-135, I-141, I-150 mudaram; seus bytes originais conferem com os hashes registrados e permanecem em VARREDURA r3. Reobservar o critério sobre as fontes atuais antes de decidir novamente | UNVERIFIED |
| AC-11 | `c3ee2622b6dae5cdaa1a40cab309e547518017c5bcb3328690c84a30fefd1455` | Retomada documental pelo mapa nominal de scripts alterados e conferência dos originais preservados; nenhuma reobservação funcional | — | Scripts históricos I-127, I-131, I-137, I-157 mudaram; seus bytes originais conferem com os hashes registrados e permanecem em VARREDURA r3. Reobservar o critério sobre as fontes atuais antes de decidir novamente | UNVERIFIED |
| AC-12 | `cba83796c487db4c855651411b6ddbf24cba9194aec94f37625ac6c7c25542cb` | Retomada documental pelo mapa nominal de scripts alterados e conferência dos originais preservados; nenhuma reobservação funcional | — | Scripts históricos I-129, I-137, I-145 mudaram; seus bytes originais conferem com os hashes registrados e permanecem em VARREDURA r3. Reobservar o critério sobre as fontes atuais antes de decidir novamente | UNVERIFIED |
| AC-13 | `b7f1023ac7a320f65982527d35f4c0b38f79e31d14409616a332f7858d5549d7` | Retomada documental pelo mapa nominal de scripts alterados e conferência dos originais preservados; nenhuma reobservação funcional | — | Scripts históricos I-135, I-141, I-150 mudaram; seus bytes originais conferem com os hashes registrados e permanecem em VARREDURA r3. Reobservar o critério sobre as fontes atuais antes de decidir novamente | UNVERIFIED |
| AC-15 | `bb0fb64126c522e1404cd83da7aec299c84a2bcd48e8f787a92fa20c8e629cc0` | Retomada documental pelo mapa nominal de scripts alterados e conferência dos originais preservados; nenhuma reobservação funcional | — | Scripts históricos I-129 mudaram; seus bytes originais conferem com os hashes registrados e permanecem em VARREDURA r3. Reobservar o critério sobre as fontes atuais antes de decidir novamente | UNVERIFIED |
| AC-16 | `fc9c64f194660015515cc8efc686f0a7a7772eaa7a9efec7cfb7b418c5e0e2c2` | Retomada documental pelo mapa nominal de scripts alterados e conferência dos originais preservados; nenhuma reobservação funcional | — | Scripts históricos I-127, I-129, I-137, I-145 mudaram; seus bytes originais conferem com os hashes registrados e permanecem em VARREDURA r3. Reobservar o critério sobre as fontes atuais antes de decidir novamente | UNVERIFIED |
| AC-17 | `4dda276db6f4ffa7669969f9481cec06764f4939bc749a064555743150a023f1` | Retomada documental pelo mapa nominal de scripts alterados e conferência dos originais preservados; nenhuma reobservação funcional | — | Scripts históricos I-141, I-150 mudaram; seus bytes originais conferem com os hashes registrados e permanecem em VARREDURA r3. Reobservar o critério sobre as fontes atuais antes de decidir novamente | UNVERIFIED |
| AC-19 | `2df93e89953f49df8012c1bd77dbb8cac813088a75015bffc4bb63f288bab77e` | Retomada documental pelo mapa nominal de scripts alterados e conferência dos originais preservados; nenhuma reobservação funcional | — | Scripts históricos I-186, I-188, I-192, I-200, I-216 mudaram; seus bytes originais conferem com os hashes registrados e permanecem em VARREDURA r3. Reobservar o critério sobre as fontes atuais antes de decidir novamente | UNVERIFIED |
| AC-20 | `290d067cd7bfc81949767316f77b0ee7c9c6347b4e0ecc4ca815d752b356fa46` | Retomada documental pelo mapa nominal de scripts alterados e conferência dos originais preservados; nenhuma reobservação funcional | — | Scripts históricos I-178, I-196, I-206 mudaram; seus bytes originais conferem com os hashes registrados e permanecem em VARREDURA r3. Reobservar o critério sobre as fontes atuais antes de decidir novamente | UNVERIFIED |
| AC-21 | `24ad86663b974f557954120fa824652c3815b83e8a3588765b04bbe9819d1243` | Retomada documental pelo mapa nominal de scripts alterados e conferência dos originais preservados; nenhuma reobservação funcional | — | Scripts históricos I-192, I-200, I-216 mudaram; seus bytes originais conferem com os hashes registrados e permanecem em VARREDURA r3. Reobservar o critério sobre as fontes atuais antes de decidir novamente | UNVERIFIED |

As linhas UNVERIFIED registram ausência de reobservação sobre as fontes atuais. As reprovações e aprovações anteriores continuam preservadas com seu domínio e seus inputs originais. Critérios sem dependência identificada conservam suas observações e limites anteriores.

#### Observações substituídas por alteração de scripts (obsoletas)

Cópias literais das linhas anteriormente efetivas, conservadas também nas camadas de origem. A preservação dos bytes anteriores não recompõe os comandos nem renova suas conclusões.

| AC | Critério (SHA-256) | Método executado | Inputs | Resultado observado | Estado |
|---|---|---|---|---|---|
| AC-03 | `53b719bc751f566a783e0a947217025174f2f191e359e716ecff90d5619387b5` | Revisão independente das jornadas nativas e bindings pré/pós; correlação de logs, arquivos, processo, PNG/PPM e parecer visual | I-06, I-14, I-15, I-16, I-17, I-23, I-24, I-25, I-26, I-27, I-30, I-32, I-42, I-43 | Três fluxos vinculados exit 0, onze inputs estáveis e 22 saídas conferidas; sucesso/falha/stale/cancelamento e teclado observados, visual Claro aprovado. Sem GUI operada pelo verificador, AT ou sessão primária | APPROVED |
| AC-08 | `05864496b79e747b3d88bfa3ebf330bf03ca4d98cec99b3cd822ecdbce80d37a` | Código real, replay frozen de treze testes, vinte RGBA recompostos e doze controles D2, jornadas nativas/foco e aplicação dos cinco patches pristine em memória | I-02, I-119, I-120, I-121, I-122, I-125, I-128, I-129, I-134, I-136, I-137, I-142, I-143, I-144, I-145, I-159, I-160, I-161, I-162 | Afim/clip/cache/texto e metadados preservados nos oráculos exercitados; jornadas X11/Wayland passam e foco X11 zero pixels/zero delta. Aprovação experimental, sem promoção | APPROVED |
| AC-09 | `74b869805c396c334aed609e1daada80b87631aff3968f9674aa066f3d972915` | Recomposição independente de doze células e diagnóstico anterior, por PID/geometria/amostra, com análise de impacto backend/histórico | I-02, I-04, I-120, I-133, I-134, I-135, I-138, I-139, I-140, I-141, I-146, I-147, I-148, I-149, I-150, I-162, I-163 | Onze de doze células passam; X11 200%/900×700 resposta 135,395624 ms contra 120 ms. Diagnóstico 131,866483 ms também preservado. Frame/RSS/CPU passam em todas | REJECTED |
| AC-11 | `c3ee2622b6dae5cdaa1a40cab309e547518017c5bcb3328690c84a30fefd1455` | Recomposição de archive/índice/blobs/notice e fonte tiny-skia local, metadata locked/offline efetivamente reexecutado, análise real do patch e grafo | I-02, I-72, I-75, I-84, I-85, I-119, I-120, I-123, I-124, I-126, I-127, I-130, I-131, I-132, I-136, I-137, I-156, I-157, I-158, I-162 | Origem MIT de 0.14.0 e BSD-3-Clause de tiny-skia 0.11.4 atribuídas. Grafo 213 nós/arestas/features/licenças normalizados iguais D2; fontes patchadas identificadas. Sem nova atualização de advisories ou resolução do notice canônico | APPROVED |
| AC-12 | `cba83796c487db4c855651411b6ddbf24cba9194aec94f37625ac6c7c25542cb` | Revisão dos checks offline, código real e replay independente renderer, comparação integral de RGBA e jornadas/teclado/foco | I-02, I-118, I-119, I-120, I-123, I-125, I-128, I-129, I-134, I-136, I-137, I-142, I-143, I-144, I-145, I-159, I-160, I-161, I-162 | D12 corrige as regressões afim/metadados/foco exercitadas; treze testes e jornadas passam, negativos anteriores preservados; sem equivalência universal alegada | APPROVED |
| AC-13 | `b7f1023ac7a320f65982527d35f4c0b38f79e31d14409616a332f7858d5549d7` | Recomposição própria da matriz integral e diagnósticos válidos, com confronto do material de backend/histórico afetado | I-02, I-04, I-120, I-133, I-134, I-135, I-138, I-139, I-140, I-141, I-146, I-147, I-148, I-149, I-150, I-155, I-162, I-163 | X11 5/6 e Wayland 6/6; uma célula viola resposta. Amostras válidas e limites originais preservados, sem benchmark backend/histórico novo | REJECTED |
| AC-15 | `bb0fb64126c522e1404cd83da7aec299c84a2bcd48e8f787a92fa20c8e629cc0` | Replay independente do frozen renderer, geometria explícita nas quatro escalas, cache/texto e transições de metadados, recomposição RGBA contra arquivos e D2 | I-120, I-124, I-125, I-128, I-129, I-159, I-160, I-161, I-162 | Treze testes exit 0; vinte RGBA exportados iguais ao arquivo e doze controles D2 iguais; dezesseis casos de metadados corrigidos, negativos r3/D preservados | APPROVED |
| AC-16 | `fc9c64f194660015515cc8efc686f0a7a7772eaa7a9efec7cfb7b418c5e0e2c2` | Inspeção dos consumidores e defaults, replay integral de máscaras/AA/ordem/pipeline e recomposição independente das jornadas e pixels de foco | I-120, I-125, I-126, I-127, I-128, I-129, I-134, I-136, I-137, I-142, I-143, I-144, I-145, I-159, I-160, I-161, I-162 | 7.680 casos compostos, 48 casos alpha, capacidade 32/33 e topologias passam; buffers finais preservados. X11 três testes e foco zero pixels/zero delta, Wayland jornada passa. Sem alteração de layout | APPROVED |
| AC-17 | `4dda276db6f4ffa7669969f9481cec06764f4939bc749a064555743150a023f1` | Recomposição própria dos brutos de doze células, 240 respostas, 36 warmups, 240 correlações e 36 janelas ociosas, incluindo diagnóstico separado | I-02, I-04, I-120, I-133, I-134, I-138, I-139, I-140, I-141, I-146, I-147, I-148, I-149, I-150, I-162, I-163 | Onze de doze células passam; resposta X11 máxima 135,395624 ms. Wayland máxima 74,704720 ms; frame/RSS/CPU dentro em todas. Reprovação diagnóstica X11 131,866483 ms permanece válida | REJECTED |
| AC-19 | `2df93e89953f49df8012c1bd77dbb8cac813088a75015bffc4bb63f288bab77e` | Contraste de perfil, decomposição independente de 126 marcadores e vinte quadros pesados, inspeção das fontes reais e recomposição crítica/final | I-02, I-120, I-167, I-168, I-169, I-170, I-173, I-175, I-176, I-185, I-186, I-187, I-188, I-189, I-190, I-191, I-192, I-199, I-200, I-213, I-214, I-215, I-221, I-216, I-217, I-218, I-219, I-222 | Custo localizado em fills; perfil isolado e AA isolado insuficientes, negativos preservados. D14 opaco com suporte integralmente validado reduz frame/resposta nas condições medidas; wall-clock e séries sequenciais, sem atribuição universal de CPU | APPROVED |
| AC-20 | `290d067cd7bfc81949767316f77b0ee7c9c6347b4e0ecc4ca815d752b356fa46` | Replay independente do frozen de dezenove testes, vinte RGBA, controles D2, prova adversarial e HQ, inspeção dos checks Cargo e recomposição das jornadas/foco | I-02, I-168, I-173, I-174, I-175, I-176, I-177, I-178, I-193, I-194, I-195, I-196, I-205, I-206, I-210, I-211, I-212, I-221, I-220, I-222 | Treze testes originais e seis novos passam; vinte RGBA iguais D12, doze controles D2 e dezesseis metadados exatos. Jornadas X11/Wayland passam e foco X11 zero pixels/zero delta. Checks finais exit 0, falhas quota/TMPDIR preservadas | APPROVED |
| AC-21 | `24ad86663b974f557954120fa824652c3815b83e8a3588765b04bbe9819d1243` | Recomposição independente dos brutos das doze células e do piloto crítico, por PID/geometria/amostra, com análise de impacto backend/histórico | I-02, I-04, I-168, I-181, I-182, I-191, I-192, I-197, I-198, I-199, I-200, I-209, I-221, I-216, I-219, I-222 | Doze de doze passam: 240 respostas, 36 aquecimentos, 36 janelas ociosas e zero descarte. X11 102,326516/69,312662 ms e 40.528 KiB; Wayland 67,986930/48,765254 ms e 55.548 KiB; CPU 0% na resolução observada. Piloto passa; backend/histórico preservado por impacto, sem novo benchmark | APPROVED |

### 9. Fechamento

- Documentação: retomada dos critérios dependentes registrada; evidências, caminhos, hashes e critérios anteriores preservados.
- `sdd/project.md`: integração do estado atual a cargo do escritor de VARREDURA; esta revisão não executa novo aceite funcional.
- Inputs da seção 8 alterados no fechamento: nenhum hash ou caminho histórico renovado; observações dependentes sucedidas por UNVERIFIED sem novos inputs de aceitação.
- Checks de governança: conferência de originais, mapeamento de dependências e integridade do prefixo histórico passaram; `validate.py --root . --task FECHAMENTO-F0-20261201 --matrix` e `sddtask.py evidence --root . --task FECHAMENTO-F0-20261201 --check --require-all` passaram com exit 0. A conferência nominal registra formato, critérios e hashes vigentes; não recompõe comandos nem aprova critérios UNVERIFIED. Nenhum check global ou nova sessão independente foi iniciado nesta revisão.
- Pendências: executar reobservação independente qualificada dos critérios UNVERIFIED com fontes atuais, oráculos e configuração identificados; conservar as limitações funcionais e a auditoria externa pendentes.
- Estado final: incompleta — retomada documental aplicada; não há nova conclusão funcional.
