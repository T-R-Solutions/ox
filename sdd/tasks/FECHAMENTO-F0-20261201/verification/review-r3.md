# Parecer técnico independente — F0, r3

Observação sucessora limitada em 2026-12-01. Preserva os pareceres
[r1](review-r1.md) e [r2](review-r2.md). Não houve nova execução Cargo, GUI,
benchmark, scanner ou aquisição nesta rodada. Foram reobservados os insumos
afetados de jornadas/proveniência e o complemento textual de Q10.

**AC-03 passa a APPROVED no envelope controlado observado. Q05/Q06 passam a
APPROVED com os limites Claro/superfícies/matriz do parecer visual. AC-04 e
AC-05 permanecem REJECTED; Q10 permanece UNVERIFIED. F0 continua aberto.**

## Insumos novos e método

Caminhos sem outro prefixo são relativos a
`sdd/tasks/FECHAMENTO-F0-20261201/`.

| Input | Papel | Uso observado |
|---|---|---|
| `gui/native-bound-f812516a.json` | configuração/resultado | Comparação pré/pós dos onze inputs e conferência atual dos 22 outputs nomeados, sem executar o lançador |
| `gui/ox-f0-mutter-probe-bound.py` | material/oráculo instrumental | Leitura do lançamento e do journal: só registra término normal depois das jornadas; testes X11 exigem exit 0; Wayland exige fechamento 0 e asserts próprios |
| `gui/ox-f0-wayland-journey-final.py`, `ox-f0-private-bus-probe.py`, `ox-f0-x11-modifier-bridge.py` | material/configuração | Scripts exatos referidos pelo journal; método nativo, fixture e controle de teclado/processos |
| `application/crates/ox-app/tests/desktop.rs`, `application/Cargo.lock` e cinco executáveis exatos enumerados no journal | material/oráculo/configuração | Inputs estáveis pré/pós; fonte/teste já revistos nas rodadas anteriores; executable paths conferidos antes de ler |
| `gui/x11-local_task_rendered_flow-d117d54d.log` | resultado | Sucesso, verificação, invalidação, rejeição, falha do produtor, responsividade e fechamento; um teste/exit 0 |
| `gui/x11-cancel_verification_observes_oracle_exit_in_ui-f90569bd.log` | resultado | Oráculo real vivo durante ação de UI, cancelamento e recolhimento, segunda verificação e fechamento; um teste/exit 0 |
| `gui/x11-native-bound-details/manifest.json` e seus cinco PNGs | resultado | Reposição dos vínculos ao journal/PPMs e igualdade pixel a pixel; leitura direta dos estados e identidades |
| `gui/wayland-8efe2d4a/wayland-app.log` e seus PNGs nomeados no journal | resultado | Protocolo de entrada/títulos e observação direta dos painéis aprovado, stale, reprovado, cancelado e falha 17 |
| `visual/review-r2.md`, `visual/contraste.json`, `visual/manifest-supplement-3.json` | resultado/oráculo/configuração | Parecer visual independente e amostragem já recomposta em r2; não são prova autônoma de processos ou entrada |
| `license-files.json`, `dependencies.json`, `license-source-recheck/{report.md,observations.json,svg_fmt-LICENSE,svg_fmt-Cargo.toml,hexf-parse-Cargo.toml,hexf-tree.json,profiling-LICENSE-MIT,profiling-LICENSE-APACHE,iced_tiny_skia-public-commit-search.json}` | material/resultado | Contagem inicial e complemento; conferir bytes preservados, declarações e alcance da coleta |
| Os sete arquivos expressamente autorizados em `sdd/tasks/PREFLIGHT-PERSISTENCIA-20261201`: `notice-review.md`; `notice-sources/{observations.json,manifest-inheritance.json,tiny-skia-source-recheck.json}` e os três arquivos `<revisão>-LICENSE` enumerados em observations | material/resultado | Expansão exata recebida durante r3: revisão do mapa de herança e dos três textos raiz, sem seguir outros links/arquivos da task irmã |
| `verification/source-bindings.py`, `current-source-bindings.json`, `source-bindings.log` | material/resultado | Receita e resultado próprios de conteúdo atual da união exata das listas de fontes |
| `verification/recompose-r3.py`, `r3-recomposition.json`, `r3-recomposition.log`, `r3-native/` | material/resultado | Receita e resultados próprios: journal/painéis/notices e PNGs de representação com pixels iguais aos PPMs |

O escopo da task irmã foi ampliado explicitamente pela coordenação apenas para
esses sete arquivos regulares. Foram conferidos caminho/resolução e ausência de
symlink antes da leitura. Não se leu o registro, arquivos adicionais, archives,
cache ou histórico dessa task; nenhum link do material concedeu novo acesso.

## Jornadas vinculadas

Os onze registros `before` e `after` do journal são idênticos: teste desktop,
aplicativo, três fixtures, quatro scripts, lockfile e fonte desktop. Os cinco
executáveis e os demais inputs de aplicação atuais continuam correspondentes
aos registros. Os 22 outputs nomeados também conferem em tamanho e bytes.

O `/tmp/ox-f0-mutter-probe.py` atual já evoluiu depois do lote. A cópia retida
`gui/ox-f0-mutter-probe-bound.py` corresponde à revisão registrada pré/pós, e
foi ela que este verificador leu para julgar o método. A mudança posterior do
arquivo temporário não é atribuída retroativamente à execução. Os demais
scripts conferem. A repetição resolve a lacuna específica de proveniência das
jornadas, preservando os lotes anteriores e seus limites históricos.

O lançador nativo chama os dois testes X11 em sequência e exige seu status 0.
O método Wayland executa a jornada antes de marcar `journeys_finished=true`;
inclui comparação de resultado com request + `result=42`, busca dos produtores
entre filhos do app, existência antes de cancelar, desaparecimento após o clique,
preservação dos bytes alterados/sentinela e `app.wait(...) == 0` ao fechar.
São controles reais de fixtures e processos, distintos das comparações visuais.

As duas saídas X11 repetidas mostram um teste aprovado/zero falhas/exit 0 cada.
Os asserts revistos em r2 continuam iguais. Nos cinco painéis deste novo lote,
lidos diretamente a partir dos PPMs representados sem perda:

- A mesma identidade da tentativa 1 aparece aprovada com run:1 e resultado 42,
  fica não verificada após a mudança e é rejeitada por run:2/código 17 do oráculo.
  O histórico aprovado anterior permanece visível sem aprovar o estado atual.
- A tentativa 2 do produtor exibe saída 17, encerramento observado, ausência de
  resultado e estado não verificado; o log/assert também confere sua identidade.
- A verificação cancelada exibe Inconclusivo e observação cancelada. O teste
  observa o PID antes de cancelar e sua ausência depois, e repete com fechamento
  durante verificação ativa antes de confirmar a ausência do segundo PID.

As cinco capturas Wayland novas mostram o mesmo encadeamento para a fixture do
lote: tentativa 1/run:1 aprovada, stale sem aceite atual, run:2 rejeitada,
tentativa 2 cancelada sem resultado e tentativa 3 falhada com código 17 sem
resultado. As identidades e caminhos visíveis pertencem ao workspace próprio
da execução. O protocolo identifica a janela pelo título e registra a sequência
de Shift/Tab, a máscara modificadora e Space antes de Preferências; a fonte da
jornada exige mudança de foco visível e recuperação do caminho inválido.

O teclado X11 permanece sustentado pelo lote focal já observado em r1 e suas
capturas de File→View→File→View, com máscara Shift real e ativação por Enter.
A produção e os trechos desse comportamento no teste ficaram iguais: as
alterações posteriores acrescentaram captura/rolagem e cenário de produtor,
sem mudar o contrato ou os asserts desse teste focal. Não foi necessário repetir
aquele cenário inalterado para resolver a lacuna específica dos três lotes novos.

A rotina PageUp continua tendo o limite registrado em r2: estabilização de uma
ROI após entradas, não prova autônoma de offset zero/restauração exata. Os logs
conservam todas as comparações com o frame inicial como `false`. Isso não foi
usado para aprovar domínio, teclado geral ou orçamento. O sentido do estado
visível vem da leitura dos painéis e sua correlação com as outras observações.

## Q05/Q06 e revisão visual

O parecer visual r2 continua APPROVED no recorte Claro das 82 capturas e duas
referências históricas, superfícies/estados enumerados e doze células de
backend×escala×tamanho. A composição compartilhada foi examinada em código e
consumidores em r1; a matemática e os pixels das dezesseis amostras de contraste
foram recompostos em r2. As jornadas vinculadas acima completam a parte técnica
que não podia ser inferida de fotografias.

Assim, Q05 e Q06 ficam **APPROVED no recorte adotado e observado**. Não há
aprovação de outros temas, outras plataformas/GPU, sessão primária, ordem de
foco completa de todos os comandos, tecnologia assistiva ou WCAG integral.
Os limites do revisor sobre contornos secundários amostrados e chrome menor
permanecem explícitos; nenhuma imagem foi convertida em medição de latência.

## Disposição delimitada de Q10

A resolução continua com 213 pacotes, 16 próprios; o levantamento inicial tem
199 pacotes com arquivos listados e 14 sem texto localizado naquela coleta.
O complemento trata os mesmos 14, sem alterar produção/lockfile:

- Nove registros de herança Iced correspondem a nome/versão/licença MIT da
  resolução. O mapa associa sete à primeira revisão, widget à segunda e winit
  à terceira, com `license.workspace = true`. Os três notices raiz foram lidos
  e seus bytes/tamanhos conferem com observations. Não reextraí os archives
  dos manifests originais nem reexecutei a consulta remota de workspace.
- O décimo componente, iced_wgpu 0.14.0, é associado pelo complemento ao mesmo
  primeiro commit e à declaração MIT do pacote. Essa associação VCS específica
  foi inspecionada no relato da coleta; não é uma extração VCS refeita por este
  verificador nesta rodada.
- profiling 1.0.18 tem os dois textos locais MIT e Apache-2.0 indicados; svg_fmt
  0.4.5 tem manifesto com `MIT/Apache-2.0` e texto MIT na raiz indicada; hexf-parse
  0.2.1 tem declaração CC0-1.0 na revisão/manifests indicados. A árvore hexf
  preservada não lista caminho contendo license/copying. Isso não constitui
  demonstração de ausência de direitos; o texto CC0 oficial foi referenciado
  pela coleta, sem nova obtenção deste verificador.

A contagem **13/14 com material localizado ou declaração exata associada** é
consistente com o conjunto inicial: dez componentes Iced, profiling, svg_fmt e
hexf-parse, restando iced_tiny_skia 0.14.1. Ela não equivale a treze clearances
ou à localização de treze textos dentro dos pacotes. Declaração, herança,
localização de notice e qualificação de distribuição continuam distintas.

Para iced_tiny_skia, os registros preservam a identidade da revisão publicada,
404 no notice, 422 na consulta de commit e zero itens na busca pública. Conferi
os bytes da busca preservada; não refiz rede, nem li a captura HTML apenas citada
pelo recheck porque ela não foi incluída na expansão de sete arquivos. Esses
resultados não provam inexistência do commit ou de direitos: o material aplicável
necessário continua faltando.

A revisão transitiva de advisories continua não executada; base atual e
autorização de aquisição permanecem ausentes. O aviso específico ttf-parser e a
exceção já adotada conservam os limites de r1; não foi inventada nova aprovação
mensal. Fronteiras nativas/unsafe e distribuição têm as mesmas limitações
anteriores. **Q10 permanece UNVERIFIED**: complemento textual não resolve a
revisão transitiva/disposições exigidas nem o notice restante.

## Atualidade e o que foi recomposto

`python3 .../verification/source-bindings.py` terminou 0 e produziu
`current-source-bindings.json`/`source-bindings.log`. A receita lê somente a
união exata das três listas preservadas, sem descoberta: 129/129/178 entradas,
178 caminhos distintos. Recalcula conteúdo atual, compara as listas e exige
diferenças conhecidas: somente f0_measure e desktop desde a abertura, somente
desktop desde o corpus backend/client. Não usa o artifact que aponta para um
app mutável como material atual.

**Limite de freshness:** a lista identifica os bytes atuais enumerados; não
reexecuta sua geração, Cargo, testes, cobertura ou medição. Seu vínculo a essas
observações depende das fontes estáveis e dos registros próprios de cada lote.

`python3 .../verification/recompose-r3.py` terminou 0, com receita e saída
preservadas. Recompus as comparações do journal, os vínculos dos 22 outputs, os
exits dos dois testes X11, os cinco painéis do manifesto bound e sua paridade
RGB com PPMs, os sete arquivos de sucesso da coleta textual local e os três
notices Iced, além da contagem/mapeamento do complemento contra a resolução.
Também criei cinco cópias PNG de representação dos PPMs em `r3-native/`, com
pixels verificados iguais. Elas facilitam leitura e não substituem os originais.

A primeira tentativa da receita r3 interrompeu ao exigir que o lançador mutável
atual ainda fosse igual ao lote. A receita corrigida distingue essa alteração
posterior da cópia histórica bound que de fato confere. Não houve teste de
produto falho ou alteração de evidência para contornar o resultado.

Foram **somente inspecionados**, sem reproduzir sua geração: a captura temporal
pré/pós originalmente executada pela raiz, os eventos de processo registrados
pelos testes, os mapas de herança/consultas remotas de notices e o relato de
candidato `client/union-report.md`. Foram mantidas as recomposições de métricas
e cobertura r1/r2; não se reexecutou nada pesado ou GUI nesta revisão.

## Vereditos por AC e inputs específicos

| AC | Método/inputs que sustentam a observação atual | Estado |
|---|---|---|
| AC-01 | `clause-map.md`, três contratos recuperados, ADR F0 e spec f0-gate; comparação de rastreabilidade e `verification/matrix.log` observados em r1. Atualização futura do mapa precisa da inspeção documental sucessora. | **APPROVED preservado** para o mapa observado |
| AC-02 | `verification/current-source-bindings.json`/receita, fontes dos quatro componentes e consumidores, `exec/{toolchain,cargo-version,fmt,check,clippy,test}.*`, `verification/focused-controls.log` e testes/fixtures nomeados em r1. Baseline de produção estável e nova execução focada 0 já observada. | **APPROVED preservado**, fixtures controladas/filhos diretos, sem sandbox |
| AC-03 | `gui/native-bound-f812516a.json`; lançador bound; fonte desktop e scripts exatos; dois logs X11 novos; `gui/x11-native-bound-details/manifest.json`/cinco PNGs/PPMs; `gui/wayland-8efe2d4a/wayland-app.log`/painéis; teclado X11 focal r1; `visual/review-r2.md`; recomposições r2/r3. Estados, snapshot/identidade, cancelamento sem aprovação e teclado nas superfícies exercitadas correspondem ao esperado. | **APPROVED**, no envelope nativo nested/controlado explicitado |
| AC-04 | `exec/backend-measure.log`, três históricos e logs time, corpus/harnesses; `gui/matrix-3650a321/{samples/client logs por célula,summary-revised.json}` e `gui/x11-run-9c3f9f74/x11-matrix` por célula; `verification/recomposition.json` e `wayland-summary-recomputed.json`. Duas células X11 da baseline permanecem acima do contrato. | **REJECTED preservado** |
| AC-05 | Pareceres técnicos r1–r3, parecer visual r2 e seus inputs, mapa/contratos/ADR, complemento Q10 e resultados focados de matriz/freshness r1. Falha obrigatória Q08 e lacuna Q10 impedem todas as cláusulas aceitas; integração spec/projeto/registro e seus gates ainda serão examinados separadamente. | **REJECTED preservado** |

P01/Q08 ficam REJECTED. Q05/Q06 ficam APPROVED nos limites acima. Q10 fica
UNVERIFIED. P02/P05/P06/Q13 continuam INCONCLUSIVE até suas condições e integração
documental, sem transferência automática da aprovação funcional. Os demais
vereditos de r1 permanecem, com as ressalvas r2 preservadas.

Uma ou duas células de candidato em clone, mesmo dentro do limite, não aprovam
as doze células nem a produção. Origem/notice, eventual promoção, equivalência
funcional/pixels e nova matriz têm suas condições próprias; este parecer não
integra ou aceita o candidato de união de damage. O próximo passo deste
verificador é somente a inspeção documental/gates focados após o handoff da
coordenação, sem reabrir observações de produto inalteradas.
