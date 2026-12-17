# Spec — f0-gate

Spec viva da capacidade `f0-gate`. Migrada em 2026-11-23 da feature `product-f0-gate` do modelo
anterior (título original: "Documentary reconciliation and F0 gate preparation"). Texto original preservado; ACs marcados
`(herdado)` mantêm o estado registrado até 2026-11-23, mas a evidência bruta foi removida e
não sustenta nova aprovação. A task que tocar a capacidade reescreve o AC na forma
`| método: … | esperado: …` e o reavalia. As limitações técnicas foram mantidas; as notas de
controle de evidência do modelo anterior, não.

## O quê e por quê

Authorized by the maintainer request of 2026-11-01. Full route for unresolved operational milestone and persistence decisions; reversible clerical edits use bounded local review within the affected features. This feature accepts the preparation of decision artifacts only. It does not adopt the proposed F0 boundary, implement persistence, clear rights, publish, commit or reaccept the product.

Actors: executor prepares evidence and proposal; maintainer decides milestone/risk/storage scope. Inherited starting record: (evidência removida em 2026-11-23) (21 INCONCLUSIVE, four UNVERIFIED). No independent audit of its tests/matrices is claimed. The five states remain separate from authorization and task completion.

### Current decision-preparation scope

The follow-up request authorizes documentary work only: diagnose decision versus
operational gaps, propose persistence after F0/before MVP and prepare equal SQLite
versus snapshot experiments. AC-02 includes a criterion-level matrix and smallest
remaining-work plan; AC-03 includes a common fault corpus and results-first selection
rule. No adopted F0 boundary, experiment grant or technology selection is inferred.

### Authorized quality refinement

The maintainer's “ok, efetue os ajustes recomendados” authorizes recommended
documentary refinements, not a dependency upgrade or operational implementation.
Continue the full route here. REQ-02 / AC-02 additionally require Q01–Q13 to define
coverage denominator/baseline/exceptions, fail-before/pass-after regressions,
minimal existing-UI design/accessibility, measured performance followed by adopted
budgets, actual cancellation/stale-result tests, threat-to-denied-effect mapping,
bounded extension contracts, honest volatile-history claims and a version-update
ADR with explicit proposed succession. F0-D1–D5 remain decisions for adoption.
REQ-04 / AC-04 require preserved immediate predecessors and reexamination of
affected documentary criteria without rerunning unrelated product observations.

### Operational closure work authorized 2026-11-02

The maintainer now authorizes local inventory, measurement, instrumentation, tests,
bounded foundation fixes and affected SDD updates. This supersedes documentary-only
execution restrictions above for this follow-up, not the historical observations.
No commits, publication, global installation, remote agents, storage implementation
or roadmap expansion. F0-D1..D5 adoption remains a separate explicit decision.

Cancellation investigation: controlled direct children must be reaped before terminal
cancellation is reported; cancelled verification cannot approve. Check actual work,
not only a cancellation flag. Subprocess deadlines do not guarantee bounded filesystem
I/O or total-operation duration. Preserve existing API callers where possible.

### Graphical closure resumption

The current maintainer request authorizes finishing the three remaining graphical/
measurement blockers within REQ-05. Explicit GUI budget/support adoption is recorded
in docs/decisions/f0-boundary-20261102.md. Native journey correlation, real Shift+Tab,
repeated instrumented scenarios and all twelve adopted measurement cells are required.
Historical failures remain evidence; neither decision adoption nor task completion
substitutes for the observations required by AC-05.

## Retomada de 2026-12-01

O pedido vigente autoriza planejar e executar a revalidação da fundação F0 na task
[FECHAMENTO-F0-20261201](../tasks/FECHAMENTO-F0-20261201.md). O ADR de
[fronteira F0](../../docs/decisions/f0-boundary-20261102.md) fornece o envelope adotado.
O contrato P01–P07/Q01–Q13 foi recuperado de caminhos exatos do corpus histórico de
produto e está preservado nos artefatos dessa task. As seções anteriores conservam
a sequência de autorizações e observações históricas. A tabela abaixo identifica
os critérios reabertos para nova observação.

## Integração de Q08 e Q10 — 2026-12-02

O pedido de executar o fluxo de correção de Q08 e Q10 é registrado em
[INTEGRACAO-D14-20261202](../tasks/INTEGRACAO-D14-20261202.md). A task executa a
adoção local do D14 e sua configuração no produto atual, conforme o
[ADR RQ-03](../../docs/decisions/integracao-d14-f0-20261202.md), com
procedência dos dois forks e revalidação nativa. Os critérios exigem vínculo entre
o build dev oficial, a variante instrumental do protocolo F0, as jornadas e as
doze células. O estado do marco depende da revisão das vinte cláusulas com os
inputs efetivamente integrados.

## Requisitos

- REQ-01: Reconcile documentary state without transferring skill acceptance to product.
- REQ-02: Prepare an operationally verifiable F0 closure proposal.
- REQ-03: Prepare an actionable persistence decision without implementation.
- REQ-04: Preserve observations and reexamine only changed dependencies.
- REQ-05: Execute the applicable F0-P01..P07 and Q01..Q13 contract using current observations; distinguish adoption, implementation and acceptance.

## Critérios de aceitação

- AC-01 → REQ-01: Nine T004 records agree with their four unchanged scenario definitions and bounded consumer evidence; current summaries link successors and preserve historical limitations. (herdado)
- AC-02 → REQ-02: As sete cláusulas P e treze cláusulas Q identificam autoridade, aplicabilidade, condição, oráculo, inputs, observação, estado e ação restante | método: inspeção independente do mapa da task contra os contratos recuperados e o ADR F0 vigente | esperado: cobertura integral das cláusulas, com decisões e lacunas explícitas e cada veredito sustentado pelo método declarado.
- AC-03 → REQ-03: ADR compares snapshots, journal and embedded storage against the same integrity/recovery/migration/backup/concurrency/maintenance obligations; proposed feature defines exclusions/dependencies and independently verifiable criteria, with technology/adoption/implementation authorization pending. (herdado)
- AC-04 → REQ-04: Pre-edit bytes and input-to-observation map exist; changed document inputs receive explicit successor inspections, historical digests are retained, unrelated implementation/oracle bytes and inherited 25-criterion matrix remain unchanged; focused structural/freshness/negative checks record their limits. (herdado)
- AC-05 → REQ-05: Toda cláusula F0 aplicável tem evidência atual adequada e veredito APPROVED ou NOT APPLICABLE justificado, incluindo os limites de medição adotados | método: executar os oráculos por cláusula, jornadas nativas X11/Wayland, corpus de medição e revisão independente da evidência | esperado: todas as condições obrigatórias satisfeitas, sem pendência de decisão, evidência ausente, falha ou skip promovido a aprovação.

## Estado atual

| AC | Estado | Decidido por (task) | Data |
|---|---|---|---|
| AC-01 | INCONCLUSIVE | modelo anterior (herdado) | ≤ 2026-11-23 |
| AC-02 | UNVERIFIED | [INTEGRACAO-D14-20261202, r2](../tasks/INTEGRACAO-D14-20261202.md) | 2026-12-04 |
| AC-03 | INCONCLUSIVE | modelo anterior (herdado) | ≤ 2026-11-23 |
| AC-04 | INCONCLUSIVE | modelo anterior (herdado) | ≤ 2026-11-23 |
| AC-05 | UNVERIFIED | [INTEGRACAO-D14-20261202, r2](../tasks/INTEGRACAO-D14-20261202.md) | 2026-12-04 |

## Retomada dos oráculos — 2026-12-04

A correção dos scripts operacionais na [varredura r3](../tasks/VARREDURA-20261204.md)
preservou os originais byte a byte e retomou os critérios dependentes: todos os
22 ACs da task FECHAMENTO-F0 r7 e os cinco da INTEGRACAO-D14 r2 estão UNVERIFIED.
Nesta spec, isso afeta AC-02 e AC-05. Os critérios herdados e as observações
históricas permanecem intactos. A mudança de oráculo exige nova observação dos
inputs atuais; não é uma constatação de regressão do aplicativo nem um novo aceite.

## Resultado operacional histórico da integração — 2026-12-02

Q08 e Q10 foram corrigidos no build dev integrado. O sucessor das vinte cláusulas,
os pareceres independentes e os gates finais estão na
[task de integração](../tasks/INTEGRACAO-D14-20261202.md) e em seu
[mapa atual](../tasks/INTEGRACAO-D14-20261202/clause-successor.md).
O fechamento operacional de F0 permanece limitado ao envelope adotado.
AC-01, AC-03 e AC-04 desta spec conservam as observações herdadas da reconciliação
documental/preparação de persistência; não recebem aprovação retroativa neste lote.

A matriz final passa 12/12 células: X11 registra máximos de 98,351768 ms de resposta,
68,863963 ms de frame e 40764 KiB de RSS; Wayland registra 68,526899 ms, 48,122479 ms
e 55516 KiB. As 36 janelas ociosas ficam dentro de 5% de um núcleo, com 0% à resolução
do contador. Seis jornadas X11 e o fluxo Wayland do dev normal passam; o retorno
de foco tem zero pixels RGB diferentes em 1280×820. O predecessor do teste de
cancelamento conserva a lacuna de binding; o harness corrigido e sua repetição
completa sustentam o aceite atual, sem mudar produto ou matriz.

Q10 cobre 239 pacotes no superset Linux, 181 identidades compiladas, 414 registros
de notices e 35 comparações com 33 advisories do snapshot oficial de 2026-12-01.
A exceção de ttf-parser conserva seu escopo; rustybuzz fica apenas na alternativa
opcional inativa. Os dois SVGs da marca permanecem byte-idênticos em 12 controles.
O fork desabilita texto SVG genérico; um consumidor futuro de texto exige reabrir
o ADR. O texto da interface conserva seu contrato.

A cobertura alterada dos forks é 646/767 linhas (84,224%); a produção própria
mede 3536/5232, sem meta total inventada. Denominadores amplos e lacunas por
componente estão explicitados. Não há autorização de persistência, distribuição,
Git ou verificação completa decorrente deste fechamento. A auditoria externa
permanece sob custódia do mantenedor.

## Observações anteriores

Antes desta integração, AC-02 estava APPROVED e AC-05 REJECTED pela retomada de 2026-12-01; o snapshot `preflight/sdd__specs__f0-gate.md` da task atual preserva esses bytes. Os critérios AC-02 e AC-05 tinham estado INCONCLUSIVE no modelo herdado até
2026-11-23. Texto e tabela anteriores estão preservados em
[baseline da retomada](../tasks/FECHAMENTO-F0-20261201/f0-spec-before.md).

## Limites e questões abertas

- Revalidação de 2026-12-01 incompleta. O mapa P01–P07/Q01–Q13 foi aprovado por revisão independente. Controles e corpus backend/histórico passaram; seis células Wayland passaram. A matriz X11 baseline excede resposta em 150%/200%, 900×700 e frame em 200%, 900×700. A revisão visual Claro foi aprovada no recorte observado. A r2 executou a revisão transitiva textual de advisories da baseline; Q10 permanece inconclusivo pela lacuna de notice da revisão exata de iced_tiny_skia 0.14.1.
- O piloto isolado que une regiões de damage passou nas duas células X11 antes falhas, mas não foi integrado, não substitui a matriz completa e não altera os limites adotados. Retomada requer disposição da origem/licença e dependências, decisão sobre uma fonte corrigida elegível, equivalência renderizada e revalidação completa do corpus afetado. Os itens seguintes registram somente limitações e sucessões históricas.

A [revisão transitiva r2](../tasks/FECHAMENTO-F0-20261201/r2/dependencies/report.md)
confrontou os 213 pacotes do inventário Linux preservado com a árvore oficial RustSec
do commit `8b46c1ad6c00f8bf237b4b12a64652364eb3b2e8`, de 2026-12-01.
As 33 comparações dos 31 advisories selecionados resultaram em 30 versões corrigidas,
duas não afetadas e um aviso de manutenção de ttf-parser sob a exceção F0 já adotada.
O reexame mensal não ampliou a exceção. A resolução Cargo não foi repetida e nenhum
grafo candidato foi qualificado; o relatório delimita o inventário, os inputs
preservados e a revisão conservadora das fronteiras nativas/unsafe.
A [revisão de origem](../tasks/FECHAMENTO-F0-20261201/r2/origin/report.md)
vincula metadados e fonte local à publicação, mas não presume que MIT declarado ou
HTTP 404 resolvam a disposição do notice. Não houve alteração de produto nem nova
matriz GUI nessa retomada documental; os resultados seguintes pertencem à revisão r3.

### Experimento r3 — fonte 0.14.0 e união de damage

O pedido “execute” autorizou a aquisição de `iced_tiny_skia 0.14.0` e o ensaio
isolado de três variantes: A=0.14.1, B=0.14.0 puro e C=0.14.0 com união de damage.
A [procedência exata](../tasks/FECHAMENTO-F0-20261201/r3/origin/report.md) vincula
archive, índice oficial, fontes e LICENSE do commit upstream. O grafo Linux
preserva os 213 pacotes e as mesmas arestas/features após normalizar a versão e o
caminho do renderizador; a exceção ttf-parser não foi ampliada.

O candidato C foi reprovado na equivalência de composição. A comparação afim com
coordenadas explícitas revelou clipping incorreto herdado de 0.14.0: B/C diferem
do oráculo em 2.542, 5.096, 7.207 e 13.130 pixels nas escalas 100/125/150/200%; A
coincide exatamente. A união C recompõe a própria cena completa nesse corpus,
mas conserva a falha da versão. Na jornada X11, A/B restauram exatamente os pixels
de foco após Shift+Tab; C deixa 490 pixels diferentes, com desvio máximo de uma
unidade por canal, e o teste de igualdade é reprovado. A jornada Wayland de C e os
demais fluxos nativos exercitados passaram. Não houve tolerância nova nem mudança
do oráculo para converter essas falhas em aprovação.

Esses resultados qualificam a fonte para o experimento e rejeitam a aptidão do
candidato observado; não resolvem o notice da versão 0.14.1 canônica nem promovem
um downgrade. Na matriz do candidato, seis células X11 e cinco Wayland atenderam
aos limites; Wayland 200%/900×700 atingiu 120,925719 ms de resposta, acima dos
120 ms adotados. A amostra válida permanece no resultado: onze de doze células
passam, e o critério de orçamento é reprovado. A avaliação detalhada está na
[task r3](../tasks/FECHAMENTO-F0-20261201.md#revisão-r3--2026-12-01).
Fontes, Cargo.lock e comportamento do produto canônico permanecem inalterados.
F0 continua aberto; a retomada exige um candidato com fonte atribuível e
equivalência satisfeita, seguido das decisões e observações aplicáveis ao produto.

### Correção r4 — composição preservada e orçamento ainda aberto

O pedido “efetue a correção” autorizou novas cópias descartáveis sobre a fonte
0.14.0 qualificada. A correção trata transformação e recorte de primitivos/cache/texto,
invalidação quando apenas transformação ou clip do texto muda e reutilização da
máscara sem mudar sua cobertura. A versão final da rodada, D12, conserva as regiões
de dano e sua ordem; elimina preenchimentos transparentes e escritas que seriam
integralmente apagadas por limpezas posteriores. Um caminho opt-in na cópia local de
`tiny-skia 0.11.4` conserva a varredura e a cobertura originais, recortando apenas
escritas comprovadamente sem efeito no frame final. Não há novo pacote ou versão.

Tentativas descartadas permanecem documentadas: recortar a varredura alterou AA de
curvas; restaurar pixels fora da máscara de clear apagou 41 pixels de uma borda
fracionária; microganhos não satisfizeram o orçamento nativo. A topologia real revelou
seis regiões sobrepostas. Os oráculos incluem comparação de buffers inteiros, ordem
inversa, máscaras, texto dinâmico, alinhamento vetorial, limites de capacidade e
fallbacks. As fontes e executáveis de cada variante são distintos.

O diagnóstico final D12 na célula 200%/900×700 mediu em X11 resposta máxima de
131,866483 ms e frame de 101,236672 ms: a resposta ultrapassa os 120 ms adotados.
Wayland mediu 75,805542 ms de resposta e 49,156658 ms de frame. A matriz final teve onze de doze células dentro dos limites: seis Wayland e cinco
X11. X11 200%/900×700 registrou 135,395624 ms de resposta; todas as células atenderam
a frame, RSS e CPU. O máximo de resposta Wayland foi 74,704720 ms. As jornadas
passaram nos dois backends; o retorno de foco X11 teve zero pixels diferentes. A falha
diagnóstica permanece preservada, além da falha da matriz. A caracterização da
rodada e o parecer independente estão na
[task r4](../tasks/FECHAMENTO-F0-20261201.md#revisão-r4--2026-12-01).

O produto canônico permanece inalterado. Q08 continua reprovado e Q10 inconclusivo
pelo notice da versão 0.14.1 canônica; a fonte licenciada do candidato não o substitui.
F0 segue aberto, sem promoção, novo limite ou ensaio de persistência.

### Correção r5 — resposta X11 em candidato experimental

A retomada “corrija essa única falha” preserva D12 e testa uma nova configuração
dev com `iced_tiny_skia` em opt-level 3. O ajuste é explícito e experimental;
não altera o perfil canônico nem renova a observação da r4 sob configuração diferente.
O perfil isolado e a remoção de antialiasing apenas em retângulos inteiros não
resolveram o máximo: os controles D12P e D13 atingiram 136,255965 e 134,471985 ms.

O diagnóstico vinculou o custo dominante ao preenchimento de quads. D14 conserva
o recorte e aplica um caminho opaco somente a cores sólidas, sem raio, com bordas
físicas inteiras e máscara cujo suporte binário é integralmente validado por bytes.
Pinta a interseção exata com esse suporte, preservando as omissões que serão apagadas
por clears futuros. Outros casos, inclusive o pipeline HQ, conservam os fallbacks.
Não modifica a implementação dos scanners, layout, limites ou região de medição;
a escolha não-AA é restrita pelo guard e pelos oráculos de igualdade exata.

O replay independente de dezenove testes passou, com vinte RGBA iguais ao controle
D12 e os controles D2 preservados. O piloto X11 crítico mediu resposta máxima de
99,350330 ms e frame de 66,389477 ms. A matriz final passou nas doze células:
máximos X11 de 102,326516 ms de resposta e 69,312662 ms de frame; Wayland de
67,986930 ms e 48,765254 ms. RSS e CPU ociosa atenderam aos limites em todas.
Jornadas X11 e Wayland passaram; o retorno de foco X11 teve zero pixels diferentes.
Falhas ambientais de quota em `/tmp` e de TMPDIR longo foram preservadas e os
checks afetados passaram com saídas e temporários qualificados.
Os negativos de perfil, AA e máscaras arbitrárias continuam identificados na
[task r5](../tasks/FECHAMENTO-F0-20261201.md#revisão-r5--2026-12-01).

O produto canônico continua inalterado: Q08 permanece reprovado e Q10 inconclusivo
até as decisões e observações próprias do produto. Aptidão de candidato, promoção
e fechamento F0 são controles distintos.

- Current memory successor: T903 complete within the adopted controlled boundary; earlier open/inconclusive entries below are historical. Isolated sessions, no physical scanout, direct children only, cooperative I/O cancellation; see successor report.
- Current memory successor: Final documentary gates pending. Isolated sessions, no physical scanout, direct children only, cooperative I/O cancellation; see successor report.
- T903 successor: current F0/full-count GUI RSS acceptance INCONCLUSIVE, T903 open; small GUI/functional/worker observations and documentary preparation are independently bounded. See report. Historical limitations below retain original scope.
- Current successor: F0 OPEN. Historical limitations below describe their original observations. Full native journey, GUI/frame/CPU adopted limits and instrumented GUI intermittency remain unresolved; see current report. No persistence/distribution/remote-agent implementation or commits.
- Documentary preparation only; no adopted F0 boundary or operational acceptance.
- Q01–Q13 operationally UNVERIFIED; F0 has four INCONCLUSIVE and three UNVERIFIED rows.
- No dependency changes, coverage/performance measurement, Cargo/GUI replay, new product tests, persistence experiments or installation.
- Completeness/authenticity are not proven by hashes.
- 2026-11-05: historical graphical/performance closure is preserved on old inputs; current UI response/close/display and F0 operational acceptance await T903. Storage is not implemented. See (evidência removida em 2026-11-23; histórico Git)
