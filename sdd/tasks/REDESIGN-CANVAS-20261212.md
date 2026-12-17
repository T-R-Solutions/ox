# REDESIGN-CANVAS-20261212 — Shell e telas existentes fiéis ao canvas v3

- Data de abertura: 2026-12-12
- Rota: Completa — chrome compartilhado por todas as superfícies, tokens, dados de demonstração separados e ensaio nativo coordenados
- Revisão atual: r1
- Spec(s): `sdd/specs/ide-shell.md`
- Estado: aberta

## 1. Prompt

Pedido original (literal): "as telas devem ser assim - https://claude.ai/artifact/S9mF2Dg89Sqkg9zHGGPckr e atualmente estão assim [Image #28] [Image #29] [Image #30] [Image #31]. Refatore para ficar como deve ser. Apos concluir, faça uma análise criteriosa, e se não estiver igual, refaça, até ficar igual"

Referência visual: canvas "Ox — Redesign v3 (desktop)", artifact `cbadae7d-72cf-43fc-bbb8-ffb54ca6721b`,
versão `1797076554-866b`, lida em 2026-12-12; fontes das telas usadas em
`sdd/tasks/REDESIGN-CANVAS-20261212/referencia/canvas/` (hashes em `referencia/canvas.sha256`).
As imagens 28–31 do pedido mostram S12 sem e com o painel de ferramentas, S01 vazio e S02.

### 1 - Objetivos

Substituir o chrome da bancada pelo do canvas (barra de título com menus, barra de ferramentas,
trilho de ícones, abas de documento e barra de status) e refazer S01, S02, S12 e S13/S14 para que,
com os mesmos dados, a captura nativa corresponda ao canvas; sem dados, a mesma estrutura mostra
estados vazios ou indisponíveis honestos.

### 2 - Requisitos

- Chrome da bancada: barra de título 38 com assinatura, dez menus, seletor de projeto com marca de
  linguagem, branch, pesquisa Ctrl+K, indicador de agentes, configurações e perfil; barra de
  ferramentas 34; trilho 46 com destinos e Configurações ao pé; abas de documento 30; barra de status
  escura. Todos os destinos continuam alcançáveis (explorador recolhível e menus).
- S01 conforme a tela "01 · Tela inicial"; S12 conforme "09 · Plugins"; S13/S14 conforme as seis
  páginas de Configurações; S02 e o painel de ferramentas na mesma linguagem visual.
- Cores do canvas como papéis de `docs/design/tokens.json` nos três temas, gerados em `tokens.rs`.
- Modo de demonstração (`OX_DEMO=1`) com os dados do canvas, separado dos dados do usuário e rotulado.

### 3 - Restrições

- NÃO misturar dados de demonstração com dados do projeto do usuário; sem `OX_DEMO`, nenhum valor
  fictício (RQ-02, POL-04, POL-09).
- NÃO adicionar dependências nem features do Iced; SVG sem texto.
- NÃO introduzir cor fora de `docs/design/tokens.json`/`tokens.rs`. Marcas multicoloridas do
  canvas (linguagens, categorias, plugins) entram como arte embutida gerada dos símbolos do
  canvas, como a assinatura; ícones monocromáticos são tingidos por papel.
- NÃO reverter alterações preexistentes não commitadas (POL-05); base copiada em
  `sdd/tasks/REDESIGN-CANVAS-20261212/base/` antes da primeira edição.
  Exceção autorizada pelo usuário em 2026-12-12 (resposta à pergunta da rodada 9): até
  quatro reversões do redesenho anterior substituído por esta task — remoção de
  `application/crates/ox-ui/src/desktop/glyphs.rs` e `.../desktop/panes.rs`, da declaração
  `mod glyphs;` em `desktop.rs` e do campo `hover` de `desktop/hint.rs`. O conteúdo original
  permanece em `base/base-working-tree.tar.gz`; qualquer outra reversão continua vedada.
  Na rodada 10 o campo `hover` e a variante `Focus` de `desktop/hint.rs` foram restaurados, e a
  exceção ficou em três reversões. Segunda exceção autorizada pelo usuário em 2026-12-12 (resposta
  à pergunta da rodada 10): remoção de partes do redesenho anterior das mesmas telas dentro de
  trechos reescritos, exatamente nos 15 pontos que `verificacao/restricoes.py` lista em
  `partial_authorized` (linhas do instantâneo da base): `ox-app/tests/desktop.rs:1444`;
  `desktop.rs:577`, `:1033`, `:1099`, `:1119`; `desktop/charts.rs:1`; `desktop/chrome.rs:322`,
  `:481`, `:509`; `desktop/plugins.rs:1`; `desktop/settings.rs:1`; `desktop/start.rs:1`;
  `desktop/views.rs:403`, `:443`, `:1211`. Terceira exceção autorizada pelo usuário em 2026-12-12
  (resposta à pergunta da rodada 13, após o classificador reforçado): o cabeçalho reescrito da
  Central de projetos, `desktop/views.rs:527`, que retoma do HEAD apenas linhas estruturais
  genéricas; a lista `partial_authorized` passa a 16 pontos. Quarta exceção autorizada pelo
  usuário em 2026-12-13 (resposta à pergunta da rodada 14): como reescrita e reversão parcial
  não se distinguem pelo texto, todo trecho preexistente alterado pela task exige autorização
  em lista exata (dispensados apenas os intactos e os preservados com acréscimos); os 39
  trechos antes aceitos como reescritos foram autorizados e estão descritos em
  `verificacao/alterados-autorizados-r14.txt` (`desktop.rs`, 23; `desktop/chrome.rs`, 12;
  `desktop/views.rs`, 2; `desktop/project_facts.rs`, 1; `ox-app/tests/desktop.rs`, 1).
- NÃO executar verificação completa, remedição F0/Q08, stage, commit, push ou publicação.
- Permissões: edição de `application/crates/ox-ui`, `application/crates/ox-app/tests/desktop.rs`,
  `docs/design/tokens.json`, docs e SDD pertinentes; emenda registrada na execução (seção 7):
  `application/tools/build_canvas_icons.py` (novo) e `application/tools/check_contrast.py`; builds e testes locais offline; ensaio nativo em
  sessão Mutter/Xwayland privada; verificador `codex exec` e revisor visual em subagente. Executor:
  Claude, por decisão do usuário.

### 4 - Critérios de Aceitação

- AC-01: S01, S12 e S13 (seis páginas) em modo de demonstração correspondem ao canvas | método: capturas nativas a 1600×1000, tema Claro, escala 1, comparadas lado a lado com o render do canvas na mesma largura; revisão visual independente | oráculo: fontes do canvas em `referencia/canvas/` | esperado: mesmas regiões, ordem, textos, ícones, cores e proporções; diferenças só nas adaptações registradas; nenhum achado de severidade média ou superior.
- AC-02: chrome da bancada corresponde ao canvas em todas as superfícies da bancada | método: capturas nativas de S12 com e sem o painel de ferramentas e de uma superfície de página | oráculo: chrome de `referencia/canvas/Plugins.dc.html` | esperado: alturas 38/34/30, trilho 46, barra de status escura, menus e controles na ordem do canvas.
- AC-03: sem `OX_DEMO`, toda informação tem origem real ou aparece vazia/indisponível com motivo | método: testes de renderização sem demonstração e inspeção das views | esperado: nenhum texto do fixture de demonstração aparece; agentes, plugins, sessões e métricas vazios ou indisponíveis; projeto, branch, linguagens, datas e fixação vindos da leitura e do histórico.
- AC-04: o modo de demonstração é separado e rotulado | método: teste de que o fixture só é carregado com `OX_DEMO=1`, não grava histórico e exibe o rótulo | esperado: rótulo "Demonstração" visível; arquivo de recentes do usuário intocado.
- AC-05: S02 e o painel de ferramentas usam a linguagem visual do canvas e os três temas permanecem legíveis, também na largura mínima | método: capturas nativas de S02, S12 com painel, S01/S02/S12/S13 nos temas Escuro e Alto contraste e S01, S02, S12 e S13 (Geral, Teclado, Permissões) a 1024×768; revisão visual | oráculo: DESIGN.md e `referencia/canvas/` | esperado: campos, botões, cabeçalhos e cores do canvas; sem corte, sobreposição ou texto ilegível.
- AC-06: controles novos participam do teclado e todos os destinos continuam alcançáveis | método: testes de `controls()`, ativação e alcance de todos os destinos | esperado: ordem de Tab segue a visual; trilho, menus, abas e barra de ferramentas ativáveis; todo destino alcançável.
- AC-08: cores da interface têm origem nos tokens | método: busca de cor literal (`from_rgb`, `Color::new`, hexadecimal) em `application/crates/ox-ui/src/desktop*` fora de `tokens.rs` e de `canvas_icons.rs` gerado; `build_canvas_icons.py --check` | oráculo: resultado da busca e exit do gerador | esperado: nenhuma ocorrência; ícones monocromáticos tingidos por papel; marcas multicoloridas só como arte gerada dos símbolos do canvas, sem texto.
- AC-09: restrições e entregáveis | método: `python3 sdd/tasks/REDESIGN-CANVAS-20261212/verificacao/restricoes.py` (integridade do instantâneo-base; escopo por conteúdo contra o instantâneo e o HEAD, incluindo remoções, com edições preexistentes fora do escopo intocadas desde a base; manifest do ox-ui idêntico à base e manifests do workspace sem modificação; HEAD igual à base, índice vazio, nenhuma atualização de ref remota e nenhuma execução do perfil `full` após a base; âncoras dos entregáveis em spec, superfícies, DESIGN.md e project.md; remedição F0/Q08 e publicação como limites declarados) | oráculo: saída e exit do script | esperado: todas as linhas PASS, exit 0.
- AC-07: checks do workspace | método: `python3 application/tools/build_design.py --check`, `cargo fmt --check`, `cargo clippy --workspace --all-targets --locked --offline -- -D warnings` e `cargo test --workspace --locked --offline` | oráculo: exit dos comandos | esperado: exit 0, salvo achados de clippy preexistentes registrados na task anterior.

### 5 - Entrega

- Arquivos/saídas: código em `application/crates/ox-ui`, tokens em `docs/design/tokens.json` e
  `tokens.rs`, ensaio em `application/crates/ox-app/tests/desktop.rs`, capturas e comparações em
  `sdd/tasks/REDESIGN-CANVAS-20261212/`, spec `ide-shell`, `docs/design/surfaces.md`, DESIGN.md e
  `sdd/project.md`.
- Regra de conclusão: a task está concluída quando AC-01…AC-09 estiverem APPROVED
  ou NOT APPLICABLE e a seção 9 estiver preenchida.

## 2. Esclarecimentos

| Q | Pergunta | Resposta do usuário | AC/etapa afetados |
|---|---|---|---|
| Q-1 | O canvas tem 15 telas e o app implementa 4; qual o escopo? | "Shell + telas existentes (Recommended)" | AC-01, AC-02, AC-05 |
| Q-2 | O canvas mostra dados fictícios; como tornar o "igual" verificável sob a RQ-02? | "Real + modo demonstração (Recommended)" | AC-01, AC-03, AC-04 |
| Q-3 | Rota Completa no contrato anterior (GOV-11 pendente); como seguir? | "Contrato completo (Recommended)": registro, verificador Codex e revisor visual, canvas como oráculo direto | etapas 7–9 |

Suposições:

- SUPOSIÇÃO: o trilho leva aos destinos do canvas; o ícone de pasta alterna o explorador com todos os destinos (Ctrl+B), oculto por padrão como no canvas.
- SUPOSIÇÃO: a bancada tem um documento por vez; a faixa de abas mostra a aba do documento atual.
- SUPOSIÇÃO: menus sem integração (Editar, Git, Agente…) listam itens indisponíveis com motivo; itens de navegação existentes ficam ativos.
- SUPOSIÇÃO: S02 não tem tela no canvas; segue o cabeçalho de S01 e os campos do canvas.
- SUPOSIÇÃO: comparação no tema Claro, que é o do canvas; Escuro e Alto contraste recebem valores derivados.

## 3. Especificação

Motivação: a task REDESIGN-DESKTOP-20261212 usou DESIGN.md como oráculo e não comparou diretamente
com o canvas; o usuário observou divergência nas quatro telas. Atores: usuário local; mantenedor.

- REQ-01: o chrome da bancada reproduz a composição do canvas mantendo todos os destinos alcançáveis.
- REQ-02: S01, S12 e S13/S14 reproduzem as telas do canvas quando alimentadas com os mesmos dados.
- REQ-03: sem demonstração, somente dados reais ou estados vazios/indisponíveis com motivo.
- REQ-04: os dados do canvas ficam num modo de demonstração separado, explícito e rotulado.
- REQ-05: S02, o painel de ferramentas e os temas Escuro e Alto contraste seguem a mesma linguagem.
- REQ-06: controles novos participam da navegação por teclado.
- REQ-07: o workspace mantém geração de tokens, formatação, lint e testes aprovados.
- REQ-08: cores de interface vêm de papéis dos tokens; marcas multicoloridas do canvas entram só como arte gerada dos seus símbolos.
- REQ-09: a entrega respeita as restrições (sem dependências novas, base preservada, sem commit/stage) e atualiza spec, superfícies, DESIGN.md e project.md.
- AC-01 → REQ-02
- AC-02 → REQ-01
- AC-03 → REQ-03
- AC-04 → REQ-04
- AC-05 → REQ-05
- AC-06 → REQ-06
- AC-07 → REQ-07
- AC-08 → REQ-08
- AC-09 → REQ-09

Cenários rejeitados: "2 agentes ativos" ou plugins exibidos sem `OX_DEMO` → rejeitado; demonstração
gravando no histórico de recentes → rejeitado; destino que só existia no explorador ficar
inalcançável → rejeitado; cor literal fora dos tokens ou de arte gerada do canvas → rejeitado.

## 4. Plano

| Decisão | REQ | Escolha | Alternativa descartada e motivo |
|---|---|---|---|
| D-01 | REQ-02, REQ-05, REQ-07 | Papéis novos em `tokens.json` com os valores do canvas no Claro e derivados no Escuro/Alto contraste, inclusive cores das marcas de linguagem; `tokens.rs` gerado | Cores literais no código: viola a restrição; aproximar por papéis existentes: foi a causa da divergência |
| D-02 | REQ-01, REQ-06 | Chrome em `chrome.rs`: barra de título, barra de ferramentas, trilho e barra de status; explorador existente vira painel recolhível ao lado do trilho; abas em `dock.rs`; histórico de navegação para Voltar/Avançar | Manter a barra lateral rotulada: diverge do canvas |
| D-03 | REQ-02, REQ-03, REQ-09 | Views de S01/S12/S13 reescritas sobre um modelo de exibição único alimentado por dados reais ou pelo fixture | Duas views (real e demo): divergiriam e o real não seria a mesma estrutura |
| D-04 | REQ-04 | Módulo `demo.rs` com o fixture do canvas, carregado só com `OX_DEMO=1`, sem persistência e com rótulo na barra de status | Arquivo de dados externo: dependência de caminho e risco de misturar com o histórico |
| D-05 | REQ-02, REQ-05, REQ-07, REQ-08 | Símbolos do canvas gerados por `build_canvas_icons.py` em `canvas_icons.rs`: monocromáticos tingidos por papel, marcas multicoloridas (linguagens, categorias, plugins) como arte embutida, como a assinatura; gráficos de linha/colunas por quads e SVG gerado sem texto | Pintar cada marca por papéis: perderia as cores próprias das marcas do canvas; desenhos de linha monocromáticos: divergem do canvas |
| D-06 | REQ-01, REQ-02, REQ-05, REQ-07 | Ensaio nativo `canvas_scenes_rendered` e comparação lado a lado com o render do canvas a cada rodada; testes unitários de origem e teclado | Revisão só por DESIGN.md: não detecta divergência do canvas |

Skills lidas:

| SKILL.md | Motivo | Contribuição |
|---|---|---|
| `.codex/skills/prompt/SKILL.md` | etapas 1–2 | Critérios observáveis com oráculo e perguntas antes do trabalho dependente. |
| `.codex/skills/design-system/SKILL.md` | tokens e composição entre telas | Papéis de cor em vez de literais; estados vazio e indisponível explicados. |
| `.codex/skills/iced-engineering/SKILL.md` | chrome e views | Estado por mensagem, IO fora da view, widgets próprios para o trilho e gráficos. |
| `.codex/skills/design-review/SKILL.md` | análise visual por rodada | Comparação por região e severidade dos achados. |

ADR: NOT APPLICABLE — sem escolha de runtime, banco, IPC, parser, versão ou dependência (RQ-03).

## 5. Itens de trabalho

| Item | D | Arquivos (dono) | Depende de | Teste | Pronto quando | Skill |
|---|---|---|---|---|---|---|
| T-01 | D-01 | `docs/design/tokens.json`, `application/crates/ox-ui/src/tokens.rs` (implementador) | — | `build_design.py --check` e testes de contraste do `design.rs` (AC-07) | papéis gerados nos três temas | `design-system` |
| T-02 | D-02 | `application/crates/ox-ui/src/desktop/chrome.rs`, `desktop/dock.rs`, `desktop/views.rs`, `desktop.rs` (implementador) | T-01 | testes de alcance de destinos e de `controls()`; capturas do chrome (AC-02, AC-06) | chrome do canvas em todas as superfícies da bancada | `iced-engineering` |
| T-03 | D-03 | `desktop/start.rs`, `desktop/plugins.rs`, `desktop/settings.rs`, `desktop/views.rs` (implementador) | T-01, T-02 | capturas comparadas ao canvas e testes de estados vazios (AC-01, AC-03) | S01, S12 e S13 conferem com o canvas | `design-system` |
| T-04 | D-04 | `desktop/demo.rs`, `desktop.rs` (implementador) | T-03 | teste de carga condicional, rótulo e não persistência (AC-04) | fixture só com `OX_DEMO=1` | `iced-engineering` |
| T-05 | D-05 | `desktop/canvas_icons.rs` (gerado), `application/tools/build_canvas_icons.py`, `desktop/kit.rs`, `desktop/charts.rs` (implementador) | T-01 | teste de SVG sem texto, busca de cor literal e gerador com `--check` (AC-01, AC-07, AC-08) | marcas e gráficos do canvas renderizados | `design-system` |
| T-06 | D-06 | `application/crates/ox-app/tests/desktop.rs`, `sdd/tasks/REDESIGN-CANVAS-20261212/verificacao/canvas_native.py` (implementador) | T-02, T-03, T-04, T-05 | ensaio nativo e checks do workspace (AC-01, AC-02, AC-05, AC-07) | capturas geradas e comparadas; checks com exit 0 | `design-review` |
| T-07 | D-03 | `sdd/specs/ide-shell.md`, `docs/design/surfaces.md`, `DESIGN.md`, `sdd/project.md`, `verificacao/restricoes.py` (implementador) | T-06 | inspeção da documentação contra a entrega e `restricoes.py` (AC-03, AC-09) | spec, superfícies e estado atualizados | `design-system` |

## 6. Coerência

Matriz (`python3 sdd/tools/validate.py --root . --task REDESIGN-CANVAS-20261212 --matrix`): exit 0. A primeira execução saiu com 1: "completa" sem oráculo em dois textos e D-01, D-05 e D-06 sem declarar todos os REQ dos ACs testados pelos seus itens; corrigidos.

Conflitos com POL/GOV/RQ: nenhum. Dados do canvas só no modo de demonstração (RQ-02); cores do canvas entram como tokens (restrição de cor mantida). O executor ser o auditor designado é decisão do usuário (Q-3); a auditoria independente fica pendente.

## 7. Execução

| Item | Arquivos alterados | Teste executado | Exit | Observação |
|---|---|---|---|---|
| T-01 | `docs/design/tokens.json`, `application/crates/ox-ui/src/tokens.rs`, `application/tools/check_contrast.py` | `build_design.py --check`; `check_contrast.py` (126 pares) | 0; 0 | Papéis do canvas; `chrome_check` e `text_strong` (navy no Claro, texto primário no Escuro/AC) após capturas escuras mostrarem títulos ilegíveis |
| T-02 | `desktop/chrome.rs` (reescrito), `desktop/dock.rs`, `desktop/views.rs`, `desktop.rs`, `desktop/hint.rs`, `desktop/icons.rs`, `desktop/identity.rs` | testes de `controls()`, trilho, histórico Voltar/Avançar, escopo de teclado | 0 | Explorador recolhe a 0 e devolve o foco ao botão do trilho; Ctrl+K vale na tela inicial (escopo Hub) |
| T-03 | `desktop/start.rs`, `desktop/plugins.rs`, `desktop/settings.rs` (reescritos), `desktop/views.rs` (S02) | testes de renderização real/vazio, filtro de linguagem, páginas de configuração | 0 | Paleta → S13 passou a focar a entrada da árvore (antes ficava sem foco) |
| T-04 | `desktop/demo.rs`, `desktop.rs` | `demonstration_never_touches_history_and_labels_its_data` | 0 | Histórico nem lido nem gravado com `OX_DEMO=1` |
| T-05 | `desktop/kit.rs`, `desktop/canvas_icons.rs` (gerado), `application/tools/build_canvas_icons.py`, `desktop/charts.rs` | `build_canvas_icons.py --check`; teste de ícones sem texto | 0; 0 | Substitui `glyphs.rs` e `panes.rs` (pré-existentes não versionados, preservados no tar-base e removidos por ficarem sem uso) |
| T-06 | `application/crates/ox-app/tests/desktop.rs`, `verificacao/canvas_native.py` | ensaio `canvas_scenes_rendered` (36 capturas) e logs em `verificacao/logs/` | 0 | Cenas por paleta (sem acordes), páginas de S13 e `tema:<escuro|contraste>` |
| T-07 | `sdd/specs/ide-shell.md`, `docs/design/surfaces.md`, `DESIGN.md`, `sdd/project.md` | inspeção | — | REQ-13…16 e AC-22…28 na spec |

Decisões de execução: coluna lateral de S12 com 336 (largura renderizada do canvas, não os 310 do
CSS); grupos reais por tempo decorrido sem fuso; placeholders sem atalhos inexistentes (Alt+F,
Ctrl+E); iniciais "RB" só na demonstração; capturas conduzidas pela paleta porque o ensaio não
dispõe da ponte de modificadores; páginas de integração de S13 com linhas informativas no modo
real; caminhos e filtro de S01 adaptados à largura (1024).

Falhas e tentativas abandonadas: acordes Ctrl+K no ensaio esperavam máscara de modificador sem a
ponte e expiraram; captura inicial das páginas de S13 deslocada pelo foco vazio após a paleta
(corrigido no produto); `shell_deep` usado como texto forte sumia nos temas Escuro e Alto
contraste (substituído por `text_strong`). O clippy estrito do perfil Rápido acusou 57 achados nos
arquivos tocados (dois deles, `float_cmp` e lifetimes, preexistentes); corrigidos ou justificados
com `#[expect(..., reason)]`. Quatro achados preexistentes do ensaio nativo em
`ox-app/tests/desktop.rs` também foram corrigidos para o gate passar.

Desvio de permissão (registrado na rodada 2 por achado F-06 do verificador): `application/tools/`
não constava da lista de caminhos autorizados, mas recebeu `build_canvas_icons.py` (novo, gera
`canvas_icons.rs` dos símbolos do canvas) e pares novos em `check_contrast.py`. São ferramentas do
pipeline de tokens e ícones exigidas por D-01/D-05; a restrição 1.3 foi emendada e
`restricoes.py` (AC-09) confere que nenhum outro caminho fora da lista foi alterado após a base.

Rodadas de correção:

- Rodada 2 (achados da rodada 1 de verificador e revisor): rótulo da demonstração em S13, revisão
  sem diff fictício, ordem de Tab de S12, contraste do link, seção Pedidos, S12 a 1024, aba T-128,
  busca e categorias do Teclado, teclas por tecla, tabelas, agentes coloridos, linhas de S13,
  `series_orange`, pânico do inspetor demonstrativo (coberto por teste).
- Rodada 3 (achados da rodada 2): S13 com linhas de 41/51, faixa de 36 e rodapé de 52; tabela no
  modelo do canvas (células com recuo 8, divisórias e seta de ordenação, linha selecionada);
  matriz de Permissões com coluna de 200 e seletores tonais (corte a 1024 corrigido); Agentes com
  formulário do agente selecionado e sem a seção "Papéis de referência"; Geral, Teclado, Modelos
  e Permissões com valores e textos do canvas na demonstração; botões indisponíveis desenhados
  como no canvas só na demonstração (`kit::shown_action`, sem ação e fora do Tab); caixa
  numérica 84×26; S01 com filtro 258×28, grupos de 29 e inspetor com o ritmo do canvas; S12 com
  linhas inteiras de 46 (separadores nítidos), gráficos alinhados, botões com larguras do canvas
  e painel do host rolável; S02 com Plugins no cabeçalho e na ordem de foco; barra de status com
  fronteira no Alto contraste; chrome de Tarefas na demonstração com a aba e o status do canvas;
  paleta modal (anteparo fecha ao clicar no chrome, F-02); caminho manual da demonstração na
  ordem de Tab (F-03); ensaio de temas volta a S01 por Esc (F-04).
- Rodada 4 (achados da rodada 3): Tab em menu sem ações não acessa lista vazia (A1, coberto
  por teste); a demonstração recusa abrir, criar ou executar em pasta real e diz o motivo (A2,
  teste); "Mais ações" só clicável quando está na ordem de foco (A3, teste); `restricoes.py`
  passa a comparar conteúdo contra o instantâneo e o HEAD, contar remoções, conferir refs remotas e
  execuções do perfil `full` e declarar limites (A4/A5); modo real com "Ao abrir o Ox" só com
  "Tela inicial", contagens do Plugin Host indisponíveis em vez de zero e nota de papéis fixos na
  matriz; texto interno removido do painel de Problemas; geometria do canvas em S13 (linhas de 34
  com checagens, árvore com ícones de 18 e busca de 30, cartões de tema 150×84 com anel externo e
  cores de prévia do canvas como tokens, caixa numérica, busca do Teclado 378×28, divisão
  limites/gráfico por base flex, faixa de aviso em fluxo contínuo, botões com recuo 13, rodapé),
  S01 (botão Retomar branco com glifo teal, alfinete na cor de ação, barra de linguagens, filtro e
  combo, tracejados 3/3 de 1 unidade, busca do cabeçalho de S02 na posição de S01), S12
  (sugestões de 60, visão geral com margens do canvas, rótulos de gráfico no topo da faixa) e
  chrome (aba ativa sem folga do fechar, glifo de agente na barra de status, textos da barra de
  título uma unidade abaixo).
- Rodada 5 (achados da rodada 4): tamanho ilegível de arquivo marca a leitura como parcial em vez
  de contar zero (F1); busca de Plugins e ordem de foco derivam da mesma lista filtrada (F2,
  teste); filtro de S01 editável só quando está na ordem de foco (F3); pacote do verificador sem a
  seção de estado da spec; S01 com cartões de 60, gráfico de sessões e grade nas posições do
  canvas e zona de soltar de 153; gráfico de memória com folga de 10 e rótulos equidistantes;
  lista de Instalados e visão geral alinhadas; cartões de perfil de 117 e medianas; nota de seção
  em 12.
- Rodada 6 (achados da rodada 5): Execução real mantém as linhas do canvas, cada uma com o valor
  real ou indisponível com motivo; abas de detalhe de S12 com 32 e gráficos em unidades inteiras;
  campos de busca do título com 28; trilho com anel externo de 38; abas e menus com largura de
  texto medida; borda clara da busca de Plugins; links de importar/exportar na cor de link da
  demonstração; teclas com largura mínima de 14; marcador "Demonstração" unificado; régua entre
  faixa e página no Alto contraste; adaptações 21–23 registradas.
- Rodada 7 (achados da rodada 6): Ctrl+K também em Novo projeto, onde o campo o anuncia, e escopo
  "Bancada e início" na tabela; Execução em unidades inteiras (réguas nas posições do canvas);
  caixas de seleção de 14; interruptor esmaecido nas linhas desativadas; régua do Alto contraste
  também em S02; abas de Plugins centradas em 30; faixa de nota com 34; teclas com texto e borda
  nas posições do canvas; inspetor de S01 com 381; adaptações 24–27 registradas. Achado F-01 do
  verificador: Plugins do cabeçalho de S01 fora da ordem de foco durante abertura (teste);
  "Cancelar" da redefinição e "Reler pasta" com o mesmo predicado da ordem de foco.
- Rodada 8 (achados da rodada 7): ordem de foco de S01 com filtros antes do aviso de histórico
  (A1, teste); leitura parcial distingue limite atingido de entradas ilegíveis e informa a causa
  também sem linguagens (A2, testes); restricoes.py verifica que nenhuma edição preexistente no
  escopo foi revertida ao HEAD (A3); cabeçalhos de tabela de S13 com o preenchimento do canvas;
  faixa de aviso com borda própria (token `warning_strip_border` nos três temas), glifo 16 e 38 de
  altura; legenda dos cartões de tema 3 abaixo; stepper com 85; "Editar" com 12; Marketplace
  esmaecido sem demonstração; cabeçalho do cartão de S02 com cantos arredondados; adaptações
  28–29 registradas.
- Rodada 9 (achados da rodada 8): verificador — inspeção de recentes pelo ponteiro só quando as
  linhas estão na ordem de foco (F1, teste); Tab da paleta na ordem visual Fechar → pesquisa →
  resultados (F2, teste atualizado); preservação reescrita como comparação posicional em três vias
  (HEAD, base, atual), que detecta exclusões e acréscimos preexistentes desfeitos e declara as
  quatro reversões deliberadas do redesenho anterior (`glyphs.rs`, `panes.rs`, `mod glyphs;`,
  campo `hover` do hint) (F3). Revisor visual — comandos da barra de ferramentas sem ação no papel
  fraco, rótulo sem negrito e motivo no hint (achado 1, Média; surfaces.md atualizado); região de
  consumo de Modelos mantida no modo real com a frase de indisponibilidade (achado 2); linha de
  Teclado registrada (adaptação 30); título do gráfico de memória 2 abaixo; placeholders das
  buscas, combos de fonte (marca 14, 9 de recuo), stepper (68 + 14), divisórias dos segmentos
  com arredondamento acumulado, breadcrumb em texto corrido, cabeçalhos de grupo da árvore com
  linha de 14 e cartão Clonar com recuo do canvas, conferidos ao pixel contra o oráculo;
  adaptações 30–32 e extensão horizontal da 27 registradas.
- Rodada 10 (achados da rodada 9): verificador — combos Perfil e alvo sem ação rebaixados, sem
  borda e com motivo no hint (F1); as quatro reversões do redesenho anterior passaram a ser
  exceção autorizada pelo usuário, registrada nas Restrições e aceita por restricoes.py somente
  nessa forma exata (F2); justificativa da reversão do hint corrigida (F3). Revisor visual —
  comando indisponível semitransparente no Alto contraste (achado 1, Média); motivo nas três
  linhas "Indisponível" restantes de Modelos e Permissões (achado 2); combo de linguagem de S01
  rebaixado sem projetos (achado 3); anel de selecionada na amostra de cor (achado 4,
  adaptação 34); letras desenhadas das marcas registradas (achado 5, adaptação 33).
- Rodada 11 (achados da rodada 10): verificador — variante `Focus` e campo `hover` do hint
  restaurados (sem reversão em `hint.rs`); classificador passa a detectar reversão parcial dentro
  de trecho reescrito, e as remoções do redesenho anterior nessas telas viraram segunda exceção
  autorizada pelo usuário, listada ponto a ponto. Revisor visual — marcas de capacidade com o
  token novo `capability_mark` nos três temas e 15 de tamanho na matriz (achado 1); Agentes real
  com as linhas do formulário indisponíveis com motivo (achado 2, adaptação 35); no Alto
  contraste, tinta de indisponível misturada ao fundo, opaca, em ícone e rótulo da barra de
  ferramentas e em Importar/Exportar (achados 3 e 4); consumo de Modelos real com faixa, régua e
  grade vazia (achado 5); "Instalar" indisponível sem negrito (achado 6).
- Rodada 12 (achados da rodada 11, nenhum Médio ou superior): verificador — log da matriz
  enviado recortado (só REQ → AC), com trava no empacotamento contra itens `T-n`/`D-n`. Revisor
  visual — divisórias de 15 centradas no cabeçalho das tabelas de S13 e sem régua após a última
  coluna; placeholder de Teclado e busca de Plugins alinhados ao canvas; painel de ferramentas
  com altura em unidades inteiras (réguas nítidas); texto indisponível misturado à página no Alto
  contraste (adaptação 37); Execução real com os três cartões tracejados e o motivo (adaptação
  36); surfaces.md corrigido sobre a faixa de abas.
- Rodada 13 (achados da rodada 12): verificador — classificador de preservação com janela de
  comparação fechada sobre o trecho preexistente e as mudanças que o tocam, e bordas de inserção
  mapeadas por lado (contraexemplos do verificador e oito casos sintéticos classificados
  corretamente; listas autorizadas inalteradas); pacote com as 19 triplas. Revisor visual —
  réguas em unidades inteiras no cartão "Última sessão", nas linhas de definição (também na
  coluna lateral de S12) e no rodapé da árvore de S13 (achado 1); valores fixos de S13
  rebaixados no modo real (achado 2, adaptação 38); grade vazia visível e texto de exemplo mais
  fraco no Alto contraste (achados 3 e 4, adaptações 39 e 40).
- Rodada 14 (achados da rodada 13): verificador — restauração de linhas do HEAD detectada também
  por contagem na janela (bloco da task que começa antes do trecho), somada à detecção no ponto;
  autoteste embutido com nove casos, incluindo os contraexemplos das rodadas 12 e 13; o trecho
  novo detectado (`views.rs:527`) foi autorizado pelo usuário. Revisor visual — larguras da barra
  de ferramentas em unidades inteiras, com separadores nítidos (achado 1); combos indisponíveis
  sem preenchimento rebaixado no Alto contraste (achado 2, adaptação 32); cartão "Clonar
  repositório" com o texto indisponível também no Alto contraste (achado 3).
- Rodada 15 (achados da rodada 14): verificador — perda agrupada num `replace` escapava como
  reescrita; como reescrita e reversão parcial não se separam pelo texto, o gate passou a exigir
  lista exata para todo trecho preexistente alterado (apenas intactos e preservados com
  acréscimos dispensados) e o usuário autorizou os 39 restantes (Restrições). Revisor visual —
  combos indisponíveis no Alto contraste sobre o fundo da barra (achado 1); S12 estreito com
  lista de 350 e divisões arredondadas (achados 2 e 3); interruptor indisponível com trilho
  rebaixado e botão na tinta indisponível (achado 4, adaptação 42); tracejado de S01 com traços
  de 2,5 distribuídos entre os cantos e arco suave (achado 5); valores fixos de S13 sempre em
  caixa rebaixada com o motivo ao lado (achado 6, adaptação 38).
- Rodada 16 (achados da rodada 15): verificador — "preservado" passou a exigir comparação exata
  (sem normalizar espaços nem ignorar linhas vazias): trecho que acrescentou linhas só admite
  inserções da task na janela, trecho que só excluiu linhas não admite reinserção de nenhuma
  delas; autoteste com 21 casos, incluindo os quatro contraexemplos; listas autorizadas
  inalteradas. Revisor visual — recuo de 7 e 9 nos campos de Agentes (achado 2); frase de
  indisponibilidade de Modelos centrada entre réguas (achado 3); largura dos seletores da
  matriz e papel indisponível por superfície registrados nas adaptações 27 e 32 (achados 1 e 4;
  a largura depende do arredondamento por glifo do Chromium e não fecha com calibração fixa).
- Rodada 17 (achados da rodada 16): verificador — classificação sobre os bytes exatos de cada
  linha, com terminador (CRLF, LF final e bytes não UTF-8 revertidos passam a contar); autoteste
  com 23 casos; listas inalteradas. Revisor visual — botões do rodapé de S13 com 32 e 10 acima e
  abaixo (achado 1); filtro de categorias de Teclado com 24 e a fileira alinhada pelo topo
  (achado 2); cartões de perfil de Execução em unidades inteiras, o padrão dois mais alto e
  centrado como no canvas (achado 3); link Marketplace indisponível na tinta indisponível,
  inclusive no Alto contraste (achado 4).
- Rodada 18 (achados da rodada 17): verificador — motivo de Verificar indisponível durante
  operação passou a "operação em andamento" (F-01); rótulos informativos do classificador também
  exatos (F-02), o que move um trecho de "revertido em parte" para "reescrito" sem mudar o
  conjunto autorizado de 55 trechos alterados. Revisor visual — folga das medianas de Execução
  ajustada em 1 (achado 1); TOML com tom distinto de Rust no Escuro (#B05A33) e no Alto contraste
  (#C0602F) em `tokens.json` (achado 2; contraste verificado).
- Rodada 19 (achados da rodada 18): verificador — as misturas de tinta indisponível e do texto
  de exemplo deixaram de ser calculadas em código e viraram tokens (`unavailable_tool`,
  `unavailable_tool_text`, `unavailable_text`, `unavailable_on_recessed`, `field_placeholder`;
  iguais ao papel de origem no Claro e no Escuro, misturados no Alto contraste), e comentários
  deixaram de citar hexadecimais (F-01, AC-08); linhas INFO do classificador com o rótulo real
  de cada trecho autorizado (F-02). Revisor visual — tinta dos botões indisponíveis sobre o
  preenchimento rebaixado no Alto contraste a 4,65:1 (achado 1, adaptação 37).
- Rodada 20 (achados da rodada 19): verificador — escopo por nome exato para arquivos
  autorizados e por descendência só para diretórios, com autoteste de 8 casos e inventário de
  cada caminho alterado ou removido no log (F-01). Revisor visual — busca, filtro e atualizar do
  Plugin Host indisponíveis no modo real de S12 (campo rebaixado sem borda e fora da ordem de
  foco; achado 1 e observação); largura de rótulos regulares e ritmo do tracejado registrados nas
  adaptações 27 e 43 (achados 2 e 3).

## 8. Validação

| Input | Caminho ou saída | Papel | SHA-256 |
|---|---|---|---|
| I-01 | `application/crates/ox-ui/src/desktop.rs` | material | `6aec118f51b001d0039339753b04ca1a802a8bf00394802bc829198fc7d7683d` |
| I-02 | `application/crates/ox-ui/src/desktop/chrome.rs` | material | `ff6fbca6c9cb2a5ae0cad42b7506102253c7f4faec05e51bd1c0ed237bfa09cd` |
| I-03 | `application/crates/ox-ui/src/desktop/kit.rs` | material | `30e4035ff9fa5d2c5870afcaa09c007f804152b0929488cb390877278e343c22` |
| I-04 | `application/crates/ox-ui/src/desktop/start.rs` | material | `de9f7bb388278b0dd75f907f61965869a8fc5b136a1ffcbad2bd47b1955cf57e` |
| I-05 | `application/crates/ox-ui/src/desktop/settings.rs` | material | `ddbdecf47c033c3ea4d0c4848e1c55fd1fd1e44a5c516365dfe81b3b445c9404` |
| I-06 | `application/crates/ox-ui/src/desktop/plugins.rs` | material | `320f05d91d75193b9a8c2a9f18f5ef53ac5d15f5c3068d436aa0cf2877187bca` |
| I-07 | `application/crates/ox-ui/src/desktop/views.rs` | material | `d4059dc9c3b17a2dee31d79a2b1d5018a0194ae9d59a9d1cf5a7015778587395` |
| I-08 | `application/crates/ox-ui/src/desktop/dock.rs` | material | `13d75549a2583c4e0d5122d7c75778051a52f17a6fb041c898626b975eb1899f` |
| I-09 | `application/crates/ox-ui/src/desktop/charts.rs` | material | `36fe090ac5741a70bd4e372ba813f705e9c63adc96e9efa169dc60c34dda0f3a` |
| I-10 | `application/crates/ox-ui/src/desktop/demo.rs` | material | `533fed6cfae196564a070323752132df74cd387c2536ec84364c94bd64145f7c` |
| I-11 | `application/crates/ox-ui/src/desktop/canvas_icons.rs` | material | `cc4ae8a937eea217c0bb02b3f8dca3b401879f4136b49d38a240e4db0d615184` |
| I-12 | `application/crates/ox-ui/src/desktop/hint.rs` | material | `b3ca4083aa960e6f5906fef0e942212df5f67f85cab817b8bee0b64b75a6782d` |
| I-13 | `application/crates/ox-ui/src/design.rs` | material | `0a90287202139d8701cc1b08e2f8e203367bcbac172cd47b042359ac4b71b80a` |
| I-14 | `application/crates/ox-ui/src/tokens.rs` | material | `1db02103a6697714b39a1f8fa44986f69be246d5f1284f8f4dca3be7abc9e66c` |
| I-15 | `docs/design/tokens.json` | oráculo | `2125aa6b7d9ca85f92e1d99ef00a2d7a6952c1be29d522e1df26ffe4c663b606` |
| I-16 | `docs/design/surfaces.md` | oráculo | `9001c67b04a8d110098c78de7cf6687ce83396be1b2c8074e8bf65850f4a10ba` |
| I-17 | `application/crates/ox-app/tests/desktop.rs` | material | `be4ad8c5cc19e692076e11057421aa86109f9f3ada1050d75a3fcb2b69e771df` |
| I-18 | `sdd/tasks/REDESIGN-CANVAS-20261212/referencia/canvas.sha256` | oráculo | `89e83196a857effd3e14dacba61edd26171ff7406c654a79c0cfdaffd7832a44` |
| I-19 | `sdd/tasks/REDESIGN-CANVAS-20261212/verificacao/capturas-r20.sha256` | material | `9d515d203aa7c07abbc3542f2d4474e3b74b67cec1796c35ca8b2ae13ba81bd9` |
| I-20 | `sdd/tasks/REDESIGN-CANVAS-20261212/verificacao/objetivo-revisao-visual-r20.md` | configuração | `34694b4858b46db233f518ef0e3f2d4bb2ffa3a2c3904ce07e02609eb9733753` |
| I-21 | `sdd/tasks/REDESIGN-CANVAS-20261212/verificacao/restricoes.py` | oráculo | `14989d518cd1e35bb334bc1a76b6795ca8f41a7dcf413703a241e96f388b9068` |
| I-22 | `sdd/tasks/REDESIGN-CANVAS-20261212/verificacao/alterados-autorizados-r14.txt` | configuração | `b4febb6f5aa307ca1dcb9b9be66579211f329527dfe2a770d35ee82fdbc038c5` |
| I-23 | `sdd/tasks/REDESIGN-CANVAS-20261212/verificacao/logs-r20/test.log` | material | `2f08f0f07f6703dd881ae3e8b95831cee0d5fb43c9a6341842c0c2270b7ff179` |
| I-24 | `sdd/tasks/REDESIGN-CANVAS-20261212/verificacao/logs-r20/clippy.log` | material | `0c413f879c2c5fde04d9679b5ecd6e83ebe1f10e1996e4651b5e61bf769ff344` |
| I-25 | `sdd/tasks/REDESIGN-CANVAS-20261212/verificacao/logs-r20/contrast.log` | material | `dc5132c4d6727cabfb80db34f978ede5cc50232778f3e91e9dba919f4a7834c2` |
| I-26 | `sdd/tasks/REDESIGN-CANVAS-20261212/verificacao/logs-r20/restricoes.log` | material | `000d43755331db93af4500626f516ee905cd4d748c89fefeb2d5d2f80db7ef12` |
| I-27 | `sdd/tasks/REDESIGN-CANVAS-20261212/verificacao/parecer-verificador-r20.md` | oráculo | `580e75437ff6daf1f01ab4975289bc01e1429a59d25bd0faa430ad05f8ae2050` |
| I-28 | `sdd/tasks/REDESIGN-CANVAS-20261212/verificacao/parecer-revisao-visual-r20.md` | oráculo | `500250445ece64d18c396bc730af8e344684e41f8cef33e33654a04ae8e5458a` |
| I-29 | `application/Cargo.lock` | configuração | `64977ca2abcc18087303a582e8b5d035e08d86398e865484313ea4ea393c71d9` |

| AC | Critério (SHA-256) | Método executado | Inputs | Resultado observado | Estado |
|---|---|---|---|---|---|
| AC-01 | `70529e525a31c98ace6f2143e8263e904e1b43981a98c0adce907f7323f6d9ad` | Capturas nativas da rodada 20 (demo, 1600×1000, Claro) comparadas com os renders do canvas pelo revisor visual independente; medições por pixel. | I-01, I-02, I-03, I-04, I-05, I-06, I-07, I-08, I-09, I-10, I-11, I-12, I-13, I-14, I-15, I-16, I-18, I-19, I-20, I-28 | Regiões, ordem, textos, ícones, cores e proporções iguais ao canvas, geometria estrutural idêntica ao pixel; diferenças restantes cobertas pelas adaptações 1–43; três achados Baixa (peso do título de S01, ícone Importar de S13, texto de persistência do rodapé de Teclado/Permissões), nenhum Médio ou acima. | APPROVED |
| AC-02 | `c25d4c3130a55db2bdb9597aeb1499907aa17d237904fea5fa6d4925cfddf67d` | Capturas de S12 com e sem painel e de Tarefas, demo e real; medida das faixas e ordem do chrome; inspeção do código pelo verificador. | I-01, I-02, I-07, I-08, I-15, I-18, I-19, I-20, I-27, I-28 | Título 38, ferramentas 34+1, abas 30+1, trilho 46+1 e barra de status escura iguais ao canvas; menus e comandos na ordem do canvas; destinos preservados. | APPROVED |
| AC-03 | `338b6e941a695d66df458351285b693314190caec762ecd92d69eca7e6b46753` | Capturas reais (1600 e 1024) e testes de renderização sem demonstração; inspeção das views pelo verificador. | I-01, I-02, I-03, I-04, I-05, I-06, I-07, I-08, I-09, I-10, I-11, I-12, I-13, I-14, I-17, I-18, I-23, I-27, I-28 | Nenhum dado do fixture fora da demonstração; o ausente aparece vazio ou indisponível com motivo; páginas reais de S13 mantêm as linhas do canvas; motivo de Verificar correto durante operação. | APPROVED |
| AC-04 | `76e195a3adda024ff4dfac24be68d825d2bb2b5d84a1f77d946a22f6d5098805` | Testes de carga do fixture só com `OX_DEMO=1`, histórico intocado e rótulo; capturas demo. | I-01, I-04, I-10, I-18, I-23, I-27 | Fixture carregado apenas com `OX_DEMO=1`, sem gravar histórico, com o rótulo Demonstração visível na barra de status e em S13. | APPROVED |
| AC-05 | `b4bda41e2428d2ae66dd7e3c2f8f52dcc08809e6d759fc66f8b1754d4c97fb19` | Capturas de S02, S12 com painel, três temas e 1024×768; contraste dos tokens. | I-01, I-02, I-03, I-04, I-05, I-06, I-07, I-08, I-09, I-10, I-11, I-12, I-13, I-14, I-15, I-18, I-19, I-25, I-28 | Linguagem do canvas em S02 e no painel; três temas legíveis, sem corte nem sobreposição a 1024; indisponível distinguível do disponível; 144 verificações de contraste aprovadas. | APPROVED |
| AC-06 | `dc2d194acbd7ef8a35098b660b08b0a03f353e892a51f009bf36af2962fa4991` | Testes de `controls()`, ativação e alcance; inspeção do verificador. | I-01, I-02, I-04, I-05, I-06, I-17, I-23, I-27 | Ordem de Tab segue a apresentação; controles novos ativáveis; controles sem ação fora da ordem; todos os destinos alcançáveis. | APPROVED |
| AC-07 | `91e05531a7e4797f64ca7764dcbcb79a527712a579adae2e756e36213cc2760c` | `build_design.py --check`, `cargo fmt --check`, `cargo clippy --workspace --all-targets --locked --offline -- -D warnings`, `cargo test --workspace --locked --offline`. | I-14, I-15, I-23, I-24, I-29 | Todos com exit 0 (test: 106 + 14 e demais suítes aprovadas). | APPROVED |
| AC-08 | `6a95966c4dc12f1cb33cfeeb6b577b067593fecfb7124fd76a7b929f88191d38` | Busca de cor literal em `application/crates/ox-ui/src/desktop*` fora de `tokens.rs` e `canvas_icons.rs`; `build_canvas_icons.py --check`. | I-01, I-02, I-03, I-04, I-05, I-06, I-07, I-08, I-09, I-11, I-15, I-27 | Nenhuma ocorrência; misturas de tinta indisponível e do texto de exemplo como tokens; gerador de ícones com exit 0. | APPROVED |
| AC-09 | `e9d3ff62f682a7ec48472f610b8e01c03e09885c0014b7e5eeac398b981d2ba6` | `python3 sdd/tasks/REDESIGN-CANVAS-20261212/verificacao/restricoes.py`. | I-21, I-22, I-26, I-27 | Todas as linhas PASS, exit 0: escopo por nome exato, 3 reversões e 55 trechos alterados exatamente os autorizados pelo usuário, autotestes de 8 e 23 casos, manifests, HEAD, índice e refs inalterados. | APPROVED |

Contexto do validador: rodada 20 de dois papéis em contextos novos, sem histórico herdado,
conforme sdd/workflow.md#papel-verificador e o papel revisor visual: verificador Codex
(somente leitura, pacote `pacote-verificador-r20.txt`, parecer I-27) e revisor visual
independente restrito à pasta da rodada (objetivo I-20, parecer I-28). Rodadas 1–19 com
pareceres arquivados em `verificacao/`.

Cobertura do pedido e pendências: os nove critérios cobrem o pedido (S01, S12, S13 e chrome
iguais ao canvas, dados reais com modo demonstração, análise criteriosa repetida até a
aprovação). Achados Baixa remanescentes da rodada 20, sem bloqueio: peso médio do título
"Tela inicial" (o produto só tem regular e seminegrito), ícone Importar do rodapé de S13
com haste em meio pixel na demonstração, texto de persistência do rodapé de Teclado e
Permissões diferente do canvas (verdadeiro nesta versão), e a ressalva do verificador sobre
a precisão dos rótulos informativos do classificador. Limites: hints e estados transitórios
observados por código e testes; testes nativos ignorados não executados; remedição F0/Q08 e
publicação não observáveis.

## 9. Fechamento

- Documentação: `docs/design/surfaces.md` (fidelidade ao canvas v3, estados indisponíveis e
  modo real), `docs/design/tokens.json` e `tokens.rs` regenerado, `DESIGN.md`,
  `sdd/specs/ide-shell.md`.
- `sdd/project.md`: atualizado com REDESIGN-CANVAS-20261212.
- Inputs da seção 8 alterados no fechamento: nenhum.
- Checks de governança: `python3 sdd/tools/validate.py --root . --task REDESIGN-CANVAS-20261212
  --matrix`, exit 0; `sddtask.py evidence --write` gravou os hashes e `--check --require-all`
  conferiu 38 verificações, exit 0; `./scripts/automate.sh run --profile quick`, exit 1:
  sdd-structure, scripts-syntax, rust-fmt, rust-test e rust-clippy aprovados; governance-tests
  falha em `test_real_task_record_passes` para três registros de outras tasks
  (REDESIGN-DESKTOP-20261212, SDD-PROPORCIONAL-20261210 e MIGRACAO-AUDITOR-20260822) cujos
  inputs da seção 8 citam arquivos alterados por esta task e ficaram com hash antigo; scripts-tests
  falha em `test_manifest_hashes_match_current_rust_bytes` porque o manifest de exceções do
  gitleaks registra o hash anterior de um fonte Rust alterado. Ambos fora do escopo autorizado
  desta task; decisão do mantenedor. Verificação completa fora do escopo autorizado.
- Pendências: testes nativos ignorados de `ox-app/tests/desktop.rs` precisam de nova contagem
  de Tab após a saída de controles sem ação da ordem de foco → executam só sob autorização
  gráfica → retomada na próxima sessão com ensaio nativo; manifest do gitleaks com hash de
  `tokens.rs` desatualizado → decisão do usuário; três achados Baixa da rodada 20 →
  opcionais → nova rodada se o usuário quiser.
- Estado final: concluída, com aceite técnico e visual da rodada 20.

- Evidência conferida no fechamento: `23eff64ddbb62f2cd5e698a23e8080946cfa7487cb105df2b93cb3ddf4deedd6`
