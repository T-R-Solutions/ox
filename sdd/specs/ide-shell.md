# Spec — ide-shell

Spec viva da capacidade `ide-shell`. Migrada em 2026-11-23 da feature `product-ide-shell` do modelo
anterior (título original: "Product IDE shell"). Os ACs ainda marcados
`(herdado)` mantêm o estado registrado até 2026-11-23, mas a evidência bruta foi removida e
não sustenta nova aprovação. A task que tocar a capacidade reescreve o AC na forma
`| método: … | esperado: …` e o reavalia. As limitações técnicas foram mantidas; as notas de
controle de evidência do modelo anterior, não.

## O quê e por quê

Authorized 2026-11-18 by the maintainer: implement the visual analysis proposals
(task log entry 2026-11-18T06:59:21-03:00) using VISUAL STUDIO 2026 ENTERPRISE
as a reference model only, keeping an Ox identity. Decisions taken by the
maintainer: own command menus (Arquivo, Exibir, Ferramentas); keep the 128×40
signature in a 48-unit bar; rename "Abrir pastas…" to "Abrir pasta…"; run the
complete Toolbox verification; record the contract in a new
`docs/design/ide-shell.md` and this feature without editing hash-pinned documents
or governance code.

Actors: desktop user (pointer and keyboard); maintainer (visual acceptance).
Invariants: navigation, menus and the dock never start, cancel or approve
domain work; demonstrations stay labelled; unknown is not success; IBM Plex,
OX signature artwork and semantic roles are preserved; Light and High Contrast
token values are unchanged.

Out of scope: editing DESIGN.md, docs/design/surfaces.md, docs/design/components.md,
(registro do modelo anterior, removido em 2026-11-23) and product-visual-workbench records (exact-byte pins);
pinned tabs, resizable dock, collapsible groups, AccessKit, persistence of shell
state, and the stale `#[ignore]` X11 tests/native review scripts of earlier tasks.

## Requisitos

- REQ-01: Dark theme uses a neutral graphite work area under the OX navy chrome with coherent depth, generated native roles and passing contrast pairs.
- REQ-02: Workbench chrome is a 48-unit command bar with own menus, a go-to field, project selector, tool-dock toggle and settings; theme/density/details/Sair leave the icon strip; window title and status bar carry only place, project and operation state.
- REQ-03: Document destinations replace the current screen and update its single heading. Tool windows (Problemas, Testes, Rastro, Terminal) open in a bottom dock. Every destination remains reachable.
- REQ-04: Pages present one availability banner, flat sections, a breadcrumb, scoped evidence badge and bounded reading width.
- REQ-05: Project entry (S01) keeps the maintainer's fixed sidebar with descriptive action tiles, visible clone unavailability, a flat Plugins entry, a recents filter with stable ids and an explicit empty state.
- REQ-06: Existing automated checks remain green and the complete verification result is recorded with any failures.
- REQ-07: The maintainer judges whether the result follows the reference while keeping Ox identity.
- REQ-08: The two native bars display the original OX signature SVGs with stable geometry and the theme-appropriate variant.
- REQ-09: S01 usa composição desktop: grade de recentes agrupada por fixação e tempo decorrido, com marca de linguagem, branch, data relativa, fixar e remover, e um painel do projeto selecionado com branch e proporção de linguagens lidas de forma limitada; supera o detalhe de colunas do REQ-05.
- REQ-10: O histórico de recentes grava, no formato 2, a data de abertura e a fixação, lê o formato 1 sem perda e preserva e recusa versões desconhecidas.
- REQ-11: S12 mostra Extensões, Detalhes, Plugin Host e Recursos em painéis; sem Plugin Host conectado, listas são estados vazios e ações ficam indisponíveis com motivo.
- REQ-12: S13/S14 são uma janela de configurações com árvore fixa de categorias e busca, página funcional de aparência, tabela de atalhos derivada da mesma fonte do mapeamento de teclas, páginas indisponíveis declaradas e rodapé Cancelar, Aplicar e OK.
- REQ-13: O chrome da bancada reproduz o canvas v3: barra de título 38 com assinatura, dez menus, seletor de projeto, Ir para… (Ctrl+K), agentes, configurações e perfil; barra de ferramentas 34; trilho 46 com o explorador (Ctrl+B), destinos e Configurações; faixa de abas 30; barra de status escura. Supera a barra única de 48 do REQ-02 e o trilho rotulado; todos os destinos continuam alcançáveis.
- REQ-14: S01, S12 e S13/S14 reproduzem as telas do canvas v3 quando alimentadas com os mesmos dados; sem demonstração, a mesma estrutura mostra só dados reais ou estados vazios/indisponíveis com motivo. Supera o detalhe visual de REQ-09, REQ-11 e REQ-12.
- REQ-15: Os dados do canvas ficam num modo de demonstração (`OX_DEMO=1`) separado do histórico do usuário e rotulado "Demonstração".
- REQ-16: S02, o painel de ferramentas e os temas Escuro e Alto contraste seguem a linguagem visual do canvas com papéis de cor dos tokens.

## Critérios de aceitação

- AC-01 → REQ-01: tokens.json and tokens.rs agree (build_design --check exit 0); check_contrast reports 0 failures; design.rs focus/contrast tests pass for Menu and Tab roles in every theme. (herdado)
- AC-02 → REQ-02: menu traversal is modal; Escape and outside click close and return focus to the trigger without executing an item; items dispatch existing messages; title omits theme/density; captures show the bar at 1024, 1600 and 2560 widths. (herdado)
- AC-03 → REQ-03: navigation replaces the current screen | método: destination and dock tests plus native observation of the heading | esperado: the heading presents only the current destination, tool-window navigation preserves the document and execution state, and every destination remains reachable.
- AC-04 → REQ-04: the dependency notice appears once; the badge shows only on task surfaces; the measured page content is ≤ 1200 units at 2560 while the editor uses the full width. (herdado)
- AC-05 → REQ-05: filtered recents keep MRU order and ids; filter is in traversal only with recents; captures show tiles, "Em breve" tag and empty state. (herdado)
- AC-06 → REQ-06: cargo fmt, default clippy and workspace tests pass; the complete Toolbox run is executed and its result recorded; pre-existing failures are distinguished from new ones. (herdado)
- AC-07 → REQ-07: maintainer visual acceptance of the captures or the running app. (herdado)
- AC-08 → REQ-08: the signature renders in the workbench and project-entry bars | método: compare the embedded SVGs with the supplied originals and review native captures at two scales | esperado: original drawing, colors and proportions with smoothed edges at both scales.
- AC-09 → REQ-02: the three menu triggers fit the widest rendered label at the same width and the dropdowns align with them | método: native geometry measurement and captured states | esperado: equal widths, complete labels and aligned left edges.
- AC-10 → REQ-02: each dropdown responds locally to pointer movement | método: native pixel comparisons while hovering, holding and leaving items | esperado: unchanged pixels outside the hovered item and restoration on exit, with keyboard focus visible.
- AC-11 → REQ-02: o tooltip do acionador da navegação é transitório | método: jornada nativa com ponteiro, clique, Ctrl+B, Escape e perda de foco | esperado: tooltip aparece no hover, fecha nos eventos de saída e volta em novo hover.
- AC-12 → REQ-03: destinos da barra lateral indicam seu nome no modo apropriado | método: percorrer hover e Tab nos dois modos e revisar quadros nativos | esperado: rótulo inline e foco visível no modo expandido, tooltip contextual no modo retraído e indicador de seleção distinto de foco.
- AC-13 → REQ-03: alternar a barra conserva a posição de destinos e a rolagem | método: comparar quadros nativos dos dois modos, no topo e com rolagem | esperado: centros dos ícones e alturas de linha correspondentes, com o destino selecionado preservado.
- AC-14 → REQ-03: o rail abre e fecha com mudança progressiva de largura | método: teste temporal dos quartis e extremos, medição e revisão de quadros por clique e Ctrl+B | esperado: borda monotônica, bancada alinhada e rótulos que esmaecem, com duração configurada em 115 ms e curva senoidal.
- AC-15 → REQ-03: o rail pode inverter o movimento durante a transição | método: teste de tempo determinístico e observação nativa da geometria e da rolagem | esperado: inversão a partir da largura visível, ícones estáveis e retorno do tooltip ao concluir a retração.
- AC-16 → REQ-02: o comando Movimento reduzido de Exibir controla a animação da sessão | método: selecionar a opção pelo teclado e alternar a barra, com teste determinístico de término | esperado: aplicação imediata das larguras finais com a opção ativa e assinatura encerrada ao concluir uma transição normal.
- AC-17 → REQ-09, REQ-11, REQ-12: S01, S12 e S13/S14 seguem a composição desktop | método: capturas nativas a 1600×1000 e 1024×768 nos temas Claro, Escuro e Alto contraste a 100% e revisão visual independente | esperado: painéis, grades, árvore e ícones por tipo sem corte, sobreposição ou texto ilegível e nenhum achado de severidade média ou superior.
- AC-18 → REQ-09, REQ-11, REQ-12: valores exibidos têm origem real | método: testes de renderização dos estados vazio e indisponível e inspeção das views | esperado: plugins, provedores, agentes, consumo e permissões vazios ou indisponíveis com motivo; linguagens, branch, datas e fixação vindos da leitura e do histórico.
- AC-19 → REQ-10: o histórico persiste data e fixação com compatibilidade | método: testes unitários de `project_store` | esperado: ordem mais recente primeiro, formato 1 lido sem perda e regravado no 2, fixação persistida e limitada, evicção que preserva fixados e versão desconhecida preservada e recusada.
- AC-20 → REQ-09: a leitura do projeto é limitada e descartável | método: testes com diretórios de fixture | esperado: limites de profundidade, entradas e tempo com resultado parcial, links não seguidos, pastas ocultas e de build ignoradas, `.git/HEAD` limitado e resultado antigo descartado.
- AC-21 → REQ-09, REQ-11, REQ-12: os novos controles participam do teclado | método: testes de ordem e ativação e jornada nativa por Tab, Enter e Escape | esperado: ordem de Tab segue a visual, foco visível, Aplicar mantém a janela, OK mantém e volta, Cancelar e Escape restauram a origem.
- AC-22 → REQ-14: S01, S12 e S13 (seis páginas) em demonstração correspondem ao canvas | método: capturas nativas 1600×1000, Claro, escala 1, lado a lado com o render do canvas; revisão visual independente | esperado: mesmas regiões, ordem, textos, ícones, cores e proporções; diferenças só nas adaptações registradas; nenhum achado de severidade média ou superior.
- AC-23 → REQ-13: o chrome da bancada corresponde ao canvas | método: capturas nativas de S12 com e sem o painel de ferramentas | esperado: alturas 38/34/30, trilho 46, barra de status escura, menus e controles na ordem do canvas.
- AC-24 → REQ-14: sem demonstração, toda informação tem origem real ou aparece vazia/indisponível com motivo | método: testes de renderização sem demonstração e inspeção das views | esperado: nenhum texto do fixture; agentes, plugins, sessões e métricas vazios ou indisponíveis.
- AC-25 → REQ-15: a demonstração é separada e rotulada | método: teste de carga condicional, rótulo e não persistência | esperado: rótulo visível e histórico do usuário intocado.
- AC-26 → REQ-16: S02, painel de ferramentas e temas legíveis na linguagem do canvas | método: capturas de S02, S12 com painel e S01/S12/S13 nos temas Escuro e Alto contraste; revisão visual | esperado: sem corte, sobreposição ou texto ilegível.
- AC-27 → REQ-13, REQ-14: controles novos participam do teclado e todos os destinos continuam alcançáveis | método: testes de `controls()`, ativação e alcance | esperado: ordem de Tab segue a visual; trilho, menus, abas e barra de ferramentas ativáveis.
- AC-28 → REQ-06: checks do workspace | método: geração de tokens e ícones com `--check`, `cargo fmt --check`, clippy estrito do projeto e testes do workspace | esperado: exit 0.

## Estado atual

| AC | Estado | Decidido por (task) | Data |
|---|---|---|---|
| AC-01 | INCONCLUSIVE | modelo anterior (herdado) | ≤ 2026-11-23 |
| AC-02 | APPROVED | modelo anterior (herdado) | ≤ 2026-11-23 |
| AC-03 | APPROVED | [NAVEGACAO-MARCA-20261201](../tasks/NAVEGACAO-MARCA-20261201.md) | 2026-12-01 |
| AC-04 | INCONCLUSIVE | modelo anterior (herdado) | ≤ 2026-11-23 |
| AC-05 | INCONCLUSIVE | modelo anterior (herdado) | ≤ 2026-11-23 |
| AC-06 | INCONCLUSIVE | modelo anterior (herdado) | ≤ 2026-11-23 |
| AC-07 | APPROVED | modelo anterior (herdado) | ≤ 2026-11-23 |
| AC-08 | APPROVED | [NAVEGACAO-MARCA-20261201](../tasks/NAVEGACAO-MARCA-20261201.md) | 2026-12-01 |
| AC-09 | APPROVED | [MENU-SUPERIOR-20261207](../tasks/MENU-SUPERIOR-20261207.md) | 2026-12-07 |
| AC-10 | APPROVED | [MENU-SUPERIOR-20261207](../tasks/MENU-SUPERIOR-20261207.md) | 2026-12-07 |
| AC-11 | APPROVED | [ANIMACAO-LATERAL-20261208](../tasks/ANIMACAO-LATERAL-20261208.md), reobservação após [NAVEGACAO-LATERAL-20261208](../tasks/NAVEGACAO-LATERAL-20261208.md) | 2026-12-08 |
| AC-12 | APPROVED | [ANIMACAO-LATERAL-20261208](../tasks/ANIMACAO-LATERAL-20261208.md), reobservação após [NAVEGACAO-LATERAL-20261208](../tasks/NAVEGACAO-LATERAL-20261208.md) | 2026-12-08 |
| AC-13 | APPROVED | [ANIMACAO-LATERAL-20261208](../tasks/ANIMACAO-LATERAL-20261208.md), reobservação após [NAVEGACAO-LATERAL-20261208](../tasks/NAVEGACAO-LATERAL-20261208.md) | 2026-12-08 |
| AC-14 | APPROVED | [ANIMACAO-LATERAL-20261208 r2](../tasks/ANIMACAO-LATERAL-20261208.md#revisão-r2--2026-12-08) | 2026-12-08 |
| AC-15 | APPROVED | [ANIMACAO-LATERAL-20261208 r2](../tasks/ANIMACAO-LATERAL-20261208.md#revisão-r2--2026-12-08) | 2026-12-08 |
| AC-16 | APPROVED | [ANIMACAO-LATERAL-20261208 r2](../tasks/ANIMACAO-LATERAL-20261208.md#revisão-r2--2026-12-08) | 2026-12-08 |
| AC-17 | APPROVED | [REDESIGN-DESKTOP-20261212](../tasks/REDESIGN-DESKTOP-20261212.md#8-validação) | 2026-12-12 |
| AC-18 | APPROVED | [REDESIGN-DESKTOP-20261212](../tasks/REDESIGN-DESKTOP-20261212.md#8-validação) | 2026-12-12 |
| AC-19 | APPROVED | [REDESIGN-DESKTOP-20261212](../tasks/REDESIGN-DESKTOP-20261212.md#8-validação) | 2026-12-12 |
| AC-20 | APPROVED | [REDESIGN-DESKTOP-20261212](../tasks/REDESIGN-DESKTOP-20261212.md#8-validação) | 2026-12-12 |
| AC-21 | APPROVED | [REDESIGN-DESKTOP-20261212](../tasks/REDESIGN-DESKTOP-20261212.md#8-validação) | 2026-12-12 |

## Limites e questões abertas

- No AccessKit bridge; screen-reader behavior unverified.
- Direct navigation and signature captures cover X11 via Xwayland in headless
  Mutter, Light, at scales 100% and 200%.
- Command-menu geometry and pointer feedback were observed in X11 via
  Xwayland, Light, at 100%, with two hovered rows per menu.
- Posição, rolagem, animação e tooltips da navegação lateral foram observados em X11 via
  Xwayland, tema Claro, escala 100%, janela 1280 × 820.
- Pedantic clippy failures pre-exist in unchanged code.
- AC-17…AC-21 (REDESIGN-DESKTOP-20261212): observação nativa em X11 via Xwayland em Mutter
  headless, escala 100%, nos três temas e duas larguras; Wayland nativo, escalas fracionárias,
  leitor de tela e arrastar e soltar real de pasta não foram observados. Preferências seguem
  só da sessão; o Plugin Host não está conectado ao desktop.
- 2026-11-19 UI02: four stale source-bound observations moved intact to history. Maintainer V2 and E-TOKENS remain unchanged and fresh. Only AC02/AC07 retain supported current decisions; other criteria remain unapproved. Hashbrown and task blockers are not waived.
