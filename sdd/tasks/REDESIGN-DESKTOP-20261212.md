# REDESIGN-DESKTOP-20261212 — Redesign desktop de Início, Plugins e Configurações

- Data de abertura: 2026-12-12
- Rota: Completa — UI, persistência dos recentes (migração de formato) e ensaio nativo coordenados
- Revisão atual: r2
- Spec(s): `sdd/specs/ide-shell.md`
- Estado: incompleta

## 1. Prompt

Pedido original (literal): "Perfeito, agora implemente todas essas mudanças visuais, no home, puglins, e configurações (que são as telas que ja existem), e termine quando estiver 100% concluido"

Referência visual do pedido: canvas "Ox — Redesign v3 (desktop)" aprovado pelo usuário na mesma sessão
(telas 01 · Tela inicial, 09 · Plugins e as seis páginas de Configurações), produzido a partir de
DESIGN.md revisão 5.0. O canvas é referência de composição; os dados de exemplo nele não são requisito.

### 1 - Objetivos

Levar para o aplicativo nativo a composição desktop do canvas v3 nas superfícies existentes S01
(Boas-vindas), S12 (Ferramentas e plugins) e S13/S14 (Configurações/Aparência), com ícones por tipo,
gráficos e árvore de configurações, exibindo somente dados reais do aplicativo.

### 2 - Requisitos

- S01: barra de contexto, faixa de boas-vindas, recentes em grade com ícone da linguagem predominante,
  branch e data relativa de abertura, grupos por fixação e por tempo, fixar/desafixar, filtro e remoção
  preservados, painel do projeto em foco com distribuição de linguagens em gráfico e ações de início.
- S12: listas Instalados/Marketplace/Atualizações, detalhe do plugin e estado do Plugin Host, com estados
  vazios e ações indisponíveis explicadas, ocupando a largura da área de documento.
- S13/S14: janela própria com árvore fixa de categorias e busca, migalhas, escopo da sessão, rodapé
  Cancelar/Aplicar/OK e páginas Geral e aparência, Teclado e atalhos, Modelos e provedores, Agentes,
  Permissões e Execução e verificação; categorias sem página aparecem indisponíveis.
- Ícones SVG embutidos próprios para tipos de arquivo, pastas e glifos; nenhum ativo de terceiros.
- Recentes persistem data de abertura e fixação, lendo o formato anterior sem perda.
- Varredura de linguagens e branch limitada, fora da view, sem seguir links simbólicos.

### 3 - Restrições

- NÃO exibir dados fictícios: plugins, provedores, agentes, consumo, sessões e permissões aplicadas só
  aparecem quando existirem; ausência é estado vazio ou indisponibilidade com motivo (DESIGN.md, RQ-02).
- NÃO adicionar dependências nem features do Iced; reutilizar o perfil SVG atual sem texto em SVG.
- NÃO introduzir cor fora de `docs/design/tokens.json`/`tokens.rs`.
- NÃO reverter alterações preexistentes não commitadas em `application/crates/ox-ui` (POL-05).
- NÃO executar verificação completa, remedição F0/Q08, stage, commit, push ou publicação.
- Permissões: edição de `application/crates/ox-ui`, `application/crates/ox-app/tests/desktop.rs`, docs e
  SDD pertinentes; builds e testes locais offline; ensaio nativo com fixtures descartáveis; verificador
  `codex exec` e revisor visual em subagente conforme o workflow. Executor: Claude, por decisão do usuário.

### 4 - Critérios de Aceitação

- AC-01: S01, S12 e S13/S14 seguem a composição do canvas v3 traduzida para o shell atual | método: capturas nativas a 1600×1000 e 1024×768 nos temas Claro, Escuro e Alto contraste a 100%, revisão visual independente, oráculo: DESIGN.md revisão 5.0 e `docs/design/surfaces.md` | esperado: painéis, grades, árvore e ícones por tipo presentes, sem corte, sobreposição ou texto ilegível nas larguras medidas e nenhum achado de severidade média ou superior.
- AC-02: valores exibidos têm origem real | método: inspeção do código de view e testes dos estados vazio e indisponível | esperado: plugins, provedores, agentes, consumo e permissões aparecem como vazios ou indisponíveis com motivo; linguagens, branch, datas e fixação vêm da varredura e do histórico.
- AC-03: o histórico de recentes persiste data e fixação com compatibilidade | método: testes unitários de `project_store` | esperado: ordem mais recente primeiro, leitura do formato 1 sem perda, gravação no formato 2, fixação persistida, evicção preserva fixados e versão futura preservada e recusada.
- AC-04: a varredura de projeto é limitada e descartável | método: testes com fixtures de diretório | esperado: limites de profundidade, entradas e tempo respeitados com resultado marcado como parcial, links simbólicos não seguidos, diretórios de build ignorados, branch lida de `.git/HEAD` limitado e resultado de pedido antigo descartado.
- AC-05: os novos controles participam da navegação por teclado | método: testes de `controls()` e ativação e jornada nativa por Tab | esperado: ordem de Tab segue a ordem visual, foco visível em cada controle, Aplicar salva sem sair, OK salva e volta, Cancelar e Escape restauram a origem.
- AC-06: checks do workspace | método: `cargo fmt --check`, `cargo clippy --workspace --all-targets --locked --offline -- -D warnings` e `cargo test --workspace --locked --offline` | esperado: exit 0 nos três.

### 5 - Entrega

- Arquivos/saídas: código em `application/crates/ox-ui`, ativos em `application/crates/ox-ui/assets/icons/`,
  ensaio em `application/crates/ox-app/tests/desktop.rs`, capturas em `sdd/tasks/REDESIGN-DESKTOP-20261212/`,
  spec `ide-shell`, `docs/design/surfaces.md`, DESIGN.md e `sdd/project.md`.
- Regra de conclusão: a task está concluída quando AC-01…AC-06 estiverem APPROVED
  ou NOT APPLICABLE e a seção 9 estiver preenchida.

## 2. Esclarecimentos

| Q | Pergunta | Resposta do usuário | AC/etapa afetados |
|---|---|---|---|
| Q-1 | O app não tem plugins, provedores, agentes nem histórico persistente de tarefas; como exibir? | "Visual + dados reais (Recomendado)": composição completa com dados reais e estados vazios ou indisponíveis honestos | AC-01, AC-02 |
| Q-2 | O contrato põe a task na rota Completa e designa o Claude como auditor; como seguir? | "Eu implemento no contrato": registro, verificador Codex via `codex exec`, revisor visual em subagente; auditoria independente pendente para outro auditor | etapas 7–9 |

Suposições:

- SUPOSIÇÃO: grupos de recentes por tempo decorrido (Fixados, Últimas 24 horas, Últimos 7 dias, Mais antigos), porque a biblioteca padrão não fornece fuso local; datas relativas evitam horário incorreto.
- SUPOSIÇÃO: o clique na linha continua abrindo o projeto (contrato AC-05 da spec); o painel lateral mostra o projeto sob o ponteiro ou o foco, com o mais recente como padrão.
- SUPOSIÇÃO: cores de séries de linguagem usam papéis existentes da paleta por ordem; a identidade da linguagem vem do ícone e do rótulo.
- SUPOSIÇÃO: as preferências seguem valendo somente na sessão; a janela de configurações declara esse escopo.

## 3. Especificação

Motivação: o canvas v3 aprovado define a composição desktop das superfícies de entrada, plugins e
configurações. Atores: usuário local do aplicativo. A spec viva `ide-shell` recebe os requisitos.

- REQ-01: S01, S12 e S13/S14 apresentam a composição desktop do canvas v3 nos três temas, com ícones SVG próprios e gráficos nativos.
- REQ-02: toda informação exibida nessas superfícies tem origem real ou aparece como vazia ou indisponível com motivo.
- REQ-03: o histórico de recentes registra data de abertura e fixação, com leitura compatível do formato 1 e preservação de formatos futuros.
- REQ-04: a leitura de linguagens e branch é limitada, assíncrona, não segue links simbólicos e descarta resultados obsoletos.
- REQ-05: os controles novos seguem a navegação por teclado existente e a semântica Cancelar/Aplicar/OK.
- REQ-06: o workspace mantém formatação, lint e testes aprovados.
- AC-01 → REQ-01
- AC-02 → REQ-02
- AC-03 → REQ-03
- AC-04 → REQ-04
- AC-05 → REQ-05
- AC-06 → REQ-06

Cenários rejeitados: provedor exibido como conectado sem integração → rejeitado; histórico formato 1 lido
como corrompido → rejeitado; varredura que segue link para fora do projeto → rejeitado; resultado de
varredura de projeto anterior aplicado ao atual → rejeitado; OK que descarta a prévia → rejeitado.

## 4. Plano

| Decisão | REQ | Escolha | Alternativa descartada e motivo |
|---|---|---|---|
| D-01 | REQ-01 | Ícones como SVG embutidos (`include_bytes!`, `OnceLock`) gerados por script próprio, sem `<text>`; glifos monocromáticos tingidos pela paleta | Desenhar todos os ícones por quads: custo alto e traço pobre; fontes de ícones: dependência nova |
| D-02 | REQ-01 | Gráficos como widgets nativos (barras por `fill_quad`) e rosca em SVG gerado e cacheado por resultado | Feature `canvas` do Iced: mudança de dependência fora do escopo |
| D-03 | REQ-01, REQ-05 | Componentes de painel, grade, linha de configuração e controle segmentado em `views.rs`/`design.rs` reutilizando `button_style`, foco por ids e `RevealControl` | Widgets novos com foco nativo: Iced 0.14 não oferece foco de botão; quebraria o modelo de traversal |
| D-04 | REQ-02 | Fontes de dado explícitas: histórico, varredura e estado da sessão; demais painéis com estado vazio ou indisponível | Dados de demonstração: o usuário escolheu somente dados reais |
| D-05 | REQ-03 | Formato 2 do arquivo de recentes com data (segundos Unix) e flag de fixação; leitura do formato 1 com data desconhecida; evicção do mais antigo não fixado | Arquivo novo: perderia o histórico existente; manter formato 1: sem data nem fixação |
| D-06 | REQ-04 | Worker em thread com canal `Task::run`, serial por pedido, cancelamento por flag, limites de profundidade, entradas e tempo, `symlink_metadata` | Varredura na view: bloqueia o quadro; varredura ilimitada: custo imprevisível |
| D-07 | REQ-05 | Ids novos (285–289, 460–479, 700–799) incluídos em `entry_controls`/`controls` na ordem visual; `ApplySettings` salva sem sair | Reaproveitar Salvar como OK sem Aplicar: não atende ao rodapé pedido |
| D-08 | REQ-01, REQ-05, REQ-06 | Testes unitários em `ox-ui`, ensaio nativo `#[ignore]` em `ox-app` e checks do workspace | Somente capturas: não cobrem persistência nem limites |

Skills lidas:

| SKILL.md | Motivo | Contribuição |
|---|---|---|
| `.codex/skills/prompt/SKILL.md` | etapas 1–2 | Critérios observáveis, perguntas e suposições rotuladas. |
| `.codex/skills/iced-engineering/SKILL.md` | estado, tasks e widgets | Resultados por mensagem com identidade, IO fora da view, widgets customizados. |
| `.codex/skills/design-system/SKILL.md` | composição entre telas | Reuso de papéis de cor, estados vazio/desabilitado/foco. |
| `.codex/skills/rust/SKILL.md` | implementação | Invariantes do formato, propriedade de recursos e checks. |
| `.codex/skills/database-engineering/SKILL.md` | evolução do formato persistido | Pares de versão, leitura compatível e recusa de versão futura. |
| `.codex/skills/software-testing/SKILL.md` | testes | Casos de fronteira, fixtures isoladas e oráculos independentes. |

ADR: NOT APPLICABLE — sem escolha de runtime, banco, IPC, parser, versão ou dependência (RQ-03); a evolução do arquivo de recentes fica registrada na spec.

## 5. Itens de trabalho

| Item | D | Arquivos (dono) | Depende de | Teste | Pronto quando | Skill |
|---|---|---|---|---|---|---|
| T-01 | D-01 | `application/crates/ox-ui/assets/icons/*`, `application/crates/ox-ui/src/desktop/glyphs.rs` (implementador) | — | teste unitário de carga de todos os ativos (AC-01) | todos os SVG carregam sem texto e com proveniência registrada | `design-system` |
| T-02 | D-05 | `application/crates/ox-ui/src/desktop/project_store.rs` (implementador) | — | testes de formato 1→2, fixação, evicção e versão futura (AC-03) | testes passam e os existentes continuam verdes | `database-engineering` |
| T-03 | D-06 | `application/crates/ox-ui/src/desktop/project_facts.rs` (implementador) | — | testes de limites, links, ignorados e branch (AC-04) | resultado parcial marcado e testes passam | `rust` |
| T-04 | D-02 | `application/crates/ox-ui/src/desktop/charts.rs` (implementador) | T-01 | teste do SVG gerado e das proporções (AC-01) | gráficos renderizam com dados reais e sem texto SVG | `iced-engineering` |
| T-05 | D-03 | `application/crates/ox-ui/src/desktop/views.rs`, `desktop/settings.rs`, `desktop/plugins.rs`, `design.rs` (implementador) | T-01, T-04 | renderização das três superfícies em teste de view e capturas (AC-01) | telas compõem o canvas v3 nos três temas | `design-system` |
| T-06 | D-04 | `application/crates/ox-ui/src/desktop.rs`, `desktop/views.rs` (implementador) | T-02, T-03, T-05 | testes de estados vazio e indisponível e de origem dos dados (AC-02) | nenhum painel mostra valor sem fonte real | `iced-engineering` |
| T-07 | D-07 | `application/crates/ox-ui/src/desktop.rs` (implementador) | T-05 | testes de `controls()`, Aplicar/OK/Cancelar e Escape (AC-05) | traversal e semântica do rodapé passam | `iced-engineering` |
| T-08 | D-08 | `application/crates/ox-app/tests/desktop.rs` (implementador) | T-06, T-07 | ensaio nativo `#[ignore]` com capturas (AC-01, AC-05) e checks do workspace (AC-06) | capturas geradas e checks com exit 0 | `software-testing` |
| T-09 | D-04 | `sdd/specs/ide-shell.md`, `docs/design/surfaces.md`, `DESIGN.md`, `sdd/project.md` (implementador) | T-08 | inspeção da documentação contra a entrega (AC-02) | spec, superfícies e estado atualizados | `design-system` |

## 6. Coerência

Matriz (`python3 sdd/tools/validate.py --root . --task REDESIGN-DESKTOP-20261212 --matrix`): exit 0. A primeira execução saiu com 1 porque itens citavam várias decisões e D-08 não declarava REQ-01 e REQ-05; os itens foram separados por decisão.

Conflitos com POL/GOV/RQ: nenhum. O executor ser o auditor designado é registrado como decisão do usuário (Q-2); a auditoria independente fica pendente para outro auditor.

## 7. Execução

| Item | Arquivos alterados | Teste executado | Exit | Observação |
|---|---|---|---|---|
| T-01 | `application/crates/ox-ui/src/desktop/glyphs.rs` (novo) | `cargo test -p ox-ui` (`every_drawing_is_well_formed_and_has_no_text`) | 0 | Desvio de D-01/T-01: os desenhos ficaram como constantes SVG no próprio módulo, montadas em memória e cacheadas em `OnceLock`, sem pasta `assets/icons/` nem README; proveniência: desenhos próprios portados do gerador do canvas v3, sem texto SVG. 45 glifos de linha e 13 marcas de linguagem em desenho de linha com forma própria, todos tingidos por papéis existentes da paleta (as marcas coloridas do canvas foram adaptadas para não introduzir cor fora dos tokens). |
| T-02 | `application/crates/ox-ui/src/desktop/project_store.rs` | `cargo test -p ox-ui project_store` | 0 | Formato 2 (caminho, abertura u64, flag de fixação), leitura do 1, máximo de 10 fixados, evicção do último não fixado; versões 0, 3 e máxima recusadas e preservadas. |
| T-03 | `application/crates/ox-ui/src/desktop/project_facts.rs` (novo) | `cargo test -p ox-ui project_facts` | 0 | Profundidade 8, 20 000 entradas, 400 ms, links não seguidos, ocultos e pastas de build ignorados, `.git/HEAD` ≤ 256 B com `gitdir:` de worktree. |
| T-04 | `application/crates/ox-ui/src/desktop/charts.rs` (novo) | `cargo test -p ox-ui charts` | 0 | Desvio de D-02: barra empilhada por contêineres com `FillPortion` (sem widget com `fill_quad`); rosca em SVG gerado com arcos por `stroke-dasharray`. Animação de crescimento adiada: gráficos estáticos. |
| T-05 | `desktop/panes.rs`, `desktop/start.rs`, `desktop/plugins.rs`, `desktop/settings.rs` (novos), `desktop/views.rs` | `cargo test -p ox-ui` (testes de renderização com layout real) | 0 | Views antigas de S01, S12 e S13/S14 removidas de `views.rs`; helpers usados pelos módulos novos passaram a `pub(super)`. |
| T-06 | `application/crates/ox-ui/src/desktop.rs` | `redesigned_surfaces_show_only_real_or_unavailable_values_without_overflow`, `plugins_and_settings_pages_render_empty_or_unavailable_states`, `project_scans_follow_selection_and_discard_stale_results` | 0 | Varredura em thread `ox-project-facts`, uma por vez, prioridade para o selecionado, serial contra resultado antigo e cancelamento ao fechar. |
| T-07 | `application/crates/ox-ui/src/desktop.rs`, `desktop/settings.rs` | `settings_cancel_apply_ok_restore_and_plugins_link`, `pinned_rows_lead_the_tab_order_and_pin_requests_go_to_the_store`, `shortcuts_table_matches_event_mapping`, `dropped_folder_opens_only_from_an_available_start_window` | 0 | Ids efetivos: 275 e 284–286 (S01), 400–439 linhas, 460–479 fixar, 700–704 e 710–718 (S13), 750–752 abas e 900 (S12); diferem do intervalo planejado em D-07. Soltar pasta na janela abre o projeto em S01 disponível. |
| T-08 | `application/crates/ox-app/tests/desktop.rs` | `redesigned_surfaces_rendered_by_keyboard` (`#[ignore]`) em Mutter headless + Xwayland privados; `cargo fmt --check`, clippy padrão e `cargo test --workspace` | 0 | 56 capturas por rodada, só por teclado; histórico semeado no formato 2 com quatro projetos, um deles inexistente. |
| T-09 | `sdd/specs/ide-shell.md`, `docs/design/surfaces.md`, `DESIGN.md`, `sdd/project.md` | inspeção | — | REQ-09…REQ-12 e AC-17…AC-21 na spec; notas sucessoras em DESIGN.md e surfaces.md. |

Falhas e tentativas abandonadas:

- Compilação: `Svg<'static>` invariável impedia devolver glifos com empréstimo (corrigido com tempo de vida genérico); `Padding` a partir de `[_; 4]` inexistente no Iced 0.14 (struct explícita); tipos divergentes do cabeçalho de S01 (anotação de `Element`).
- Clippy estrito: achados no código novo corrigidos; os 8 restantes são preexistentes em código não tocado por esta task (`chrome.rs:76,105,148`, `hint.rs:45,47`, `views.rs:986,992`, `desktop.rs:677`).
- Testes antigos que codificavam a composição anterior (ordem de controles da entrada, largura limitada de Tools) foram atualizados para a nova ordem visual.
- Ensaio nativo, rodada 1: o lançador recebeu caminho relativo do binário (corrigido). As capturas mostraram caminho quebrado em quatro linhas a 1024, fixar e desafixar com ícones distintos e sem estado, abas de Plugins quebrando linha e cabeçalho da grade desalinhado; corrigidos com elisão no meio do caminho, botão de fixar com estado selecionado, abas compactas e cabeçalho espelhando a linha. A rodada 2 foi a primeira submetida à revisão.
- Ciclos de correção por achados independentes (registros em `revisao-visual-r1.md` … `r4.md` e
  `verificacao/parecer-codex-r1.md`):
  - r1 → foco ao abrir Configurações no item da página aberta; botões, cartão Clonar, Aplicar e
    busca de plugins indisponíveis sem contorno (estado também por forma, não só por cor);
    marcas por linguagem distintas no Alto contraste; chip neutro para integração ausente;
    cadeado removido de "Não aplicada"; migalhas com altura fixa; linhas de grade de 30;
    cabeçalho em "Papéis de referência"; texto do painel vazio sem recentes; DESIGN.md registra
    Plugins na barra de contexto e a coluna 380/320.
  - r2 → alternador de movimento contornado; "Abrir projeto" indisponível quando a leitura da
    pasta falhou; coluna Aberto de 130.
  - r3 → segmento de Densidade com marca de seleção e preenchimento; coluna Estado alinhada.
  - r4 → abas de S12 com sublinhado sólido na ativa e inativas sem preenchimento.
  - Codex r1 → marcas de linguagem sem cores literais: desenhos de linha tingidos por papéis
    da paleta (adaptação das marcas coloridas do canvas); `Branch` distingue ausência de Git,
    nome e indisponibilidade com motivo; `.git` e todo componente acrescentado por `gitdir:`
    recusam links (teste `linked_work_tree_pointer_never_crosses_a_link`); seleção padrão é o
    projeto aberto mais recentemente, mesmo com fixado no topo.
  - r5 → anel de foco externo (intervalo e perímetro na cor de foco do tema) nas ações
    primárias das superfícies novas (OK do rodapé, Abrir projeto).
  - Codex r2 → abas de S12 reveladas na rolagem ao receber foco; varredura consulta
    cancelamento e prazo também a cada diretório pendente e antes da branch (teste
    `empty_pending_directories_still_honor_time_and_cancellation`); `SHORTCUTS` passou a ser a
    única fonte: cada atalho tem um `Binding` que gera o rótulo listado em Configurações e o
    reconhecimento em `map_event` (inclusive soltar pasta).
  - r6 → botões de glifo e rodapé reservam a mesma margem do anel de foco, alinhando a ação
    primária às vizinhas (N7).
  - Codex r3 → jornada nativa ampliada: Cancelar descarta uma prévia de tema modificada
    (`s13-cancelar-previa`, `s13-foco-cancelar` e o s01 claro seguinte), foco em Aplicar,
    "Abrir projeto" e na aba "Atualizações" (`s13-foco-aplicar`, `s01-foco-abrir`,
    `s12-foco-aba`); 82 quadros. Shift+Tab sintético via XTEST não chegou ao Iced como Shift
    nesta sessão (foco avançou); a aba é alcançada por 29 Tabs, valor fixado no teste unitário
    (`PLUGIN_TAB_STOPS`).
- Falhas registradas no ensaio final: nenhuma; rodadas nativas 8 e 9 terminaram com exit 0.
- Ensaio nativo: o painel seguia o ponteiro sintético parado sobre uma linha e alterava a ordem
  de Tab (rodada 4 abriu um projeto por engano); o ponteiro passou a ser estacionado na barra de
  contexto antes de abrir a janela, a sessão principal semeia só projetos legíveis e a pasta
  inexistente é observada por teclado numa sessão própria (`s01-row-focus`, `s01-indisponivel`).
  Shift+Tab a partir do filtro de recentes não avança (campo de texto captura a tecla); o
  roteiro deixou de depender disso. A jornada Aplicar → OK foi acrescentada (`s13-aplicado`).

## 8. Validação

| Input | Caminho ou saída | Papel | SHA-256 |
|---|---|---|---|
| I-01 | `DESIGN.md` | oráculo | `cdaf55a51bc99aae8d1a61c8b9ba8296dec12135dfe9dc4eb0f01f29c7ba676a` |
| I-02 | `docs/design/surfaces.md` | oráculo | `d3ee078971b186dd3ffef9819608cbb04a307dc6773fc525131d1ac4e035cf25` |
| I-03 | `sdd/specs/ide-shell.md` | material | `26fe695cb8346229becce20a918c0f9d50d5692b84656874ac91bf26d5f4b8e2` |
| I-04 | `application/crates/ox-ui/src/desktop.rs` | material | `832d46e3d5b4609413e78f9c21608ef307139b64bca7295ee7c7824b81d24242` |
| I-05 | `application/crates/ox-ui/src/desktop/start.rs` | material | `c9364590b86f30748993f079f0fbabfffe20d41fd2160470f0e5b589a191225a` |
| I-06 | `application/crates/ox-ui/src/desktop/plugins.rs` | material | `de9a9b11cfa7cefc78216df43d06d6032219cbfa068c99b0729bbb369b6a2ce0` |
| I-07 | `application/crates/ox-ui/src/desktop/settings.rs` | material | `679cc69f02101a1e91f8183e45d20802fc917c4404c31162edfe3a8d8360020f` |
| I-08 | `application/crates/ox-ui/src/desktop/panes.rs` | material | `7c52043bb8c5fbe18189acd396964d48c88a11ed449b828b15fa6c715f2214ca` |
| I-09 | `application/crates/ox-ui/src/desktop/glyphs.rs` | material | `7d7a918429547f179002db03089b8747d3100bb1c71801f3dbed8174012ed199` |
| I-10 | `application/crates/ox-ui/src/desktop/charts.rs` | material | `dee543e28cc8c9a2482c9f3dc92814e42cebe7e83053069c101103c6710394e6` |
| I-11 | `application/crates/ox-ui/src/desktop/project_facts.rs` | material | `6161a17b238fb528fea90c67090de1a746d5fc0c4ff638ddc2128b97be8d08c0` |
| I-12 | `application/crates/ox-ui/src/desktop/project_store.rs` | material | `0c0520f5a5cb628f4a8b16c55cea3006bc63d07f62ca65809f6bfd6e0358cdb7` |
| I-13 | `application/crates/ox-ui/src/desktop/views.rs` | material | `a926022f8dce1c06149e58a403b76f8a1011b55187db9e5a33a1d63513dca9b0` |
| I-14 | `application/crates/ox-app/tests/desktop.rs` | oráculo | `b95d80574bfade3d1e18ae3c0fe25d60635f2f12f5fc102e0b503a4f36895f55` |
| I-15 | `sdd/tasks/REDESIGN-DESKTOP-20261212/verificacao/logs/fmt.log` | material | `53350386749d84bdb200491a5ea3217c6eb98d4d42fa1236ad5a4b543b76ca12` |
| I-16 | `sdd/tasks/REDESIGN-DESKTOP-20261212/verificacao/logs/clippy.log` | material | `e14b8387d5f666988548c01b05f041e039f536eb8e739fa7cd22abfa8f483086` |
| I-17 | `sdd/tasks/REDESIGN-DESKTOP-20261212/verificacao/logs/test.log` | material | `0efef0378ed1379e91a2aac789a5afae7ee3cd9bd7f94a03a66ffa3d542a1b61` |
| I-18 | `sdd/tasks/REDESIGN-DESKTOP-20261212/verificacao/logs/ensaio-nativo.log` | material | `a96b7cbddd9725419e79b14e63718e3ad23501d81f2e37a2736ee021dbd0db99` |
| I-19 | `sdd/tasks/REDESIGN-DESKTOP-20261212/verificacao/redesign_native.py` | configuração | `a9a60ddd5c9c7c8bb5e659688b0ed03f3d84583f30efda3645fc11418bc41c72` |
| I-20 | `sdd/tasks/REDESIGN-DESKTOP-20261212/capturas-r9.sha256` | material | `d3ea52f85a343777a573566a87561167df2da14e2ec9f28c3caedf9545f5d9d0` |
| I-21 | `sdd/tasks/REDESIGN-DESKTOP-20261212/revisao-visual-r7.md` | oráculo | `ac4c5802ce560a33a183328ee9f1522114be7f0c532a0080b670eec879350ed8` |
| I-22 | `sdd/tasks/REDESIGN-DESKTOP-20261212/verificacao/parecer-codex-r4.md` | oráculo | `c20318274497daa242e3a2f32008609ae4c97769c591bd48dc0a92ffb3ecfc9c` |
| I-23 | `sdd/tasks/REDESIGN-DESKTOP-20261212/verificacao/pacote-codex-r4-manifesto.sha256` | configuração | `7b10ca5502816f6a64f355db9ef6ca01e35b2dc85b0f8be566493185d3f9fc9e` |

| AC | Critério (SHA-256) | Método executado | Inputs | Resultado observado | Estado |
|---|---|---|---|---|---|
| AC-01 | `8698bb043abef71cc57bf28c3da6c5b8d675ea15bba386f6dce70ee8253973a6` | 82 capturas nativas (Mutter headless + Xwayland privados, escala 1) em 1600×1000 e 1024×768 × Claro, Escuro e Alto contraste; revisor visual em contexto novo, rodada 7 | I-01, I-02, I-05, I-06, I-07, I-08, I-09, I-10, I-13, I-14, I-18, I-19, I-20, I-21 | Composição completa nos três temas e dois tamanhos; sem corte, sobreposição ou texto ilegível; nenhum achado Média ou superior; abertos só Baixa (R2, R3, R4, 6, 9, N4, N8) | APPROVED |
| AC-02 | `794cca7822599a22e897fdf96320bfa861b31e3bb6ae9b1b10fdf6e664bc63b5` | Inspeção das views e testes `plugins_and_settings_pages_render_empty_or_unavailable_states`, estados vazios de S01; verificador Codex r4 | I-03, I-04, I-05, I-06, I-07, I-08, I-09, I-11, I-17, I-22, I-23 | Plugins, Marketplace, provedores, agentes, consumo e permissões vazios ou indisponíveis com motivo; linguagens, branch, datas e fixação vêm da varredura e do histórico | APPROVED |
| AC-03 | `848f192d50ea550c1654ced522ff303cf59ff605c1d08c090769ad05f693e0e1` | Testes de `project_store` (formato 1 → 2, MRU, fixação, evicção, versão futura); verificador Codex r4 | I-12, I-17, I-22 | Leitura do formato 1 sem regravação, gravação no 2, fixação persistida, fixados preservados na evicção, versão futura preservada e recusada | APPROVED |
| AC-04 | `3bcd7a2603b13154e5e90783bccee6fbc14c50fd8e9ee5fbfe968835b9419291` | Testes com fixtures de `project_facts` (limites, links, `.git`, `gitdir:`, prazo em diretórios vazios, cancelamento) e descarte por serial; verificador Codex r4 | I-11, I-04, I-17, I-22 | Limites de 8 níveis, 20 000 entradas e 400 ms com parcial; links e arquivos especiais recusados; HEAD ≤ 256 B; pedido antigo descartado | APPROVED |
| AC-05 | `cd287c09707d307ae407c4ea3ceab4ba19eb67fec2ca4c72be07830aa4329863` | Testes de `controls()` e Aplicar/OK/Cancelar/Escape; jornada nativa só por teclado (Aplicar → OK, prévia descartada por Cancelar, foco em cada tipo de controle); revisor visual r7; verificador Codex r4 | I-04, I-07, I-14, I-17, I-18, I-20, I-21, I-22 | Ordem de Tab segue a visual; perímetro de foco visível em linhas, ações primárias, abas, árvore, cartões e rodapé; Aplicar mantém a janela, OK volta, Cancelar restaura o tema | APPROVED |
| AC-06 | `5d72fe1495bca666975a5460676a1e786f6b9dfa2b3bb9ece90b259e32be6f22` | `cargo fmt --check`; `cargo clippy --workspace --all-targets --locked --offline -- -D warnings`; `cargo test --workspace --locked --offline` | I-14, I-15, I-16, I-17 | exit 0 nos três (ox-ui: 90 aprovados, 1 auxiliar ignorado) | APPROVED |

Estados da rodada final: [revisão visual r7](REDESIGN-DESKTOP-20261212/revisao-visual-r7.md) e
[parecer Codex r4](REDESIGN-DESKTOP-20261212/verificacao/parecer-codex-r4.md). Capturas da rodada final em `capturas-r9/`, com hashes em `capturas-r9.sha256`. Rodadas
anteriores: revisão visual [r1](REDESIGN-DESKTOP-20261212/revisao-visual-r1.md) …
[r6](REDESIGN-DESKTOP-20261212/revisao-visual-r6.md); Codex
[r1](REDESIGN-DESKTOP-20261212/verificacao/parecer-codex-r1.md) …
[r3](REDESIGN-DESKTOP-20261212/verificacao/parecer-codex-r3.md), com manifestos dos pacotes em
`verificacao/`.

Contexto do validador: verificador via `codex exec` efêmero, somente leitura, sem configuração
de usuário ou projeto, sem rede, sem hooks, plugins ou memórias, em pacote copiado fora do
checkout (pedido, contratos, fontes, diff, logs e capturas; sem conclusões do executor, itens
T-n, pareceres anteriores nem autoria), quatro rodadas. Revisor visual: subagente novo a cada
rodada, restrito por instrução ao pacote visual (acs.md, DESIGN.md, surfaces.md, skill
design-review, capturas e revisões anteriores), sete rodadas. Limites (POL-10): a separação do
revisor visual é só por instrução e ele é do mesmo fornecedor do executor; o verificador não
reexecutou builds no sandbox somente leitura; a comparação direta com o canvas v3 não foi feita
por nenhum dos dois (o oráculo foi DESIGN.md e surfaces.md, que registram a tradução).

Cobertura do pedido e pendências: os seis ACs estão APPROVED. O verificador declara o aceite
integral **impedido** por uma lacuna de evidência sobre POL-05: o conteúdo não commitado
anterior às edições não foi copiado em base separada ao abrir a task, e o diff contra HEAD
mistura as alterações preexistentes com as desta task. O parecer registra que isso não prova
reversão. As edições foram pontuais, por substituição de trechos únicos, sem `checkout`,
`restore`, `stash` ou reescrita de arquivo inteiro; os arquivos preexistentes não tocados
mantêm data anterior ao início da sessão (`estado-git-inicio.txt` do pacote r4). Rodadas além
do limite de convergência: Codex r2 e r3 e revisão visual r5 e r6 trouxeram achados novos e
corrigidos (progresso a cada rodada); r4 restou só com a lacuna de POL-05.

## 9. Fechamento

- Documentação: `DESIGN.md` (sucessor "Desktop composition successor — 2026-12-12"),
  `docs/design/surfaces.md` (seção de S01, S12 e S13/S14 e inventário), `sdd/specs/ide-shell.md`
  (REQ-09–12, AC-17–21, limites e estado)
- `sdd/project.md`: atualizado (escopo, estado de `ide-shell` e atrito do processo)
- Inputs da seção 8 alterados no fechamento: I-03 (`ide-shell.md`) recebeu só as linhas de
  estado AC-17–21 depois da observação; os critérios não mudaram e o hash foi renovado
- Checks de governança: `validate.py --task REDESIGN-DESKTOP-20261212 --matrix` exit 0;
  `sddtask.py evidence --check --require-all` exit 0. Perfil Rápido (`automate.sh run
  --profile quick`) exit 2: `sdd-structure`, `scripts-syntax`, `scripts-tests`, `rust-fmt` e
  `rust-test` passaram; `governance-tests` falhou só pelas tasks MIGRACAO-AUDITOR-20260822 e
  SDD-PROPORCIONAL-20261210, com inputs que esta task não alterou (a falha deste registro,
  AC-06 sem oráculo, foi corrigida e revalidada); `rust-clippy` estrito falhou só pelos 8
  achados preexistentes (`chrome.rs` 76/105/148, `hint.rs` 45/47, `desktop.rs` float_cmp da
  transição lateral, `views.rs` 986/992), nenhum em código desta task. Verificação completa,
  Toolbox e remedição F0/Q08 não executadas (exigem pedido explícito)
- Pendências:
  - POL-05 → a base não commitada anterior às edições não foi copiada; o verificador não pôde
    atestar a preservação em `desktop.rs`, `views.rs`, `project_store.rs`,
    `ox-app/tests/desktop.rs`, `DESIGN.md` e `surfaces.md` → retomada: o mantenedor confere
    as próprias alterações preexistentes nesses arquivos (`git diff HEAD`) e registra a
    confirmação, ou aponta perda para correção.
  - Auditoria independente → pendente; o Claude, auditor designado, foi o executor por decisão
    do usuário → retomada: auditor independente fora desta sessão.
  - Achados Baixa abertos da revisão visual r7: R2, R3 (estados indisponíveis no Alto contraste
    distinguidos só por contorno e chip), R4 (faixa informativa amarela no Alto contraste,
    preexistente), 6 (a 1024 o gráfico fica abaixo da dobra; caminho quebra dentro do número),
    9 (metadados de 11–12 px), N4 (foco do botão de navegação no Alto contraste, papel Chrome
    preexistente), N8 (alturas de Extensões e Detalhes a 1024) → retomada: task visual futura.
- Estado final: incompleta — os seis ACs estão APPROVED; falta a evidência de POL-05 e a
  auditoria independente

## Revisão r2 — 2026-12-15

Motivo: retomada documental (GOV-03, GOV-05): 13 inputs das observações de AC-01, AC-02, AC-04, AC-05 e AC-06 mudaram depois da validação. Nenhum código, critério ou hash registrado mudou nesta revisão.

### 7. Execução

Autorização: decisão S5 da [solicitação](SDD-PROPORCIONAL-20261210/verificacao/r5-scanners/solicitacao-ao-mantenedor.md), aprovada pelo mantenedor em 2026-12-15. Rastreabilidade: os 13 arquivos têm, em `REDESIGN-CANVAS-20261212/base/base-working-tree.tar.gz` (conferido por `SHA256SUMS`), exatamente os bytes observados na r1. A mudança é, portanto, posterior à validação e veio daquela task, que trocou o desenho destas telas e removeu `panes.rs` e `glyphs.rs`. AC-03 depende só de I-12, que não mudou, e mantém a observação da r1.

| Input | Caminho | Registrado na r1 | Base da REDESIGN-CANVAS | Atual |
|---|---|---|---|---|
| I-01 | `DESIGN.md` | `cdaf55a51bc9…` | igual ao registrado | `c1ce46875743…` |
| I-02 | `docs/design/surfaces.md` | `d3ee078971b1…` | igual ao registrado | `9001c67b04a8…` |
| I-03 | `sdd/specs/ide-shell.md` | `26fe695cb834…` | igual ao registrado | `19bb167ff33b…` |
| I-04 | `application/crates/ox-ui/src/desktop.rs` | `832d46e3d5b4…` | igual ao registrado | `6aec118f51b0…` |
| I-05 | `application/crates/ox-ui/src/desktop/start.rs` | `c9364590b86f…` | igual ao registrado | `de9f7bb38827…` |
| I-06 | `application/crates/ox-ui/src/desktop/plugins.rs` | `de9a9b11cfa7…` | igual ao registrado | `320f05d91d75…` |
| I-07 | `application/crates/ox-ui/src/desktop/settings.rs` | `679cc69f0210…` | igual ao registrado | `ddbdecf47c03…` |
| I-08 | `application/crates/ox-ui/src/desktop/panes.rs` | `7c52043bb8c5…` | igual ao registrado | removido |
| I-09 | `application/crates/ox-ui/src/desktop/glyphs.rs` | `7d7a91842954…` | igual ao registrado | removido |
| I-10 | `application/crates/ox-ui/src/desktop/charts.rs` | `dee543e28cc8…` | igual ao registrado | `36fe090ac574…` |
| I-11 | `application/crates/ox-ui/src/desktop/project_facts.rs` | `6161a17b238f…` | igual ao registrado | `ef1969610e1d…` |
| I-13 | `application/crates/ox-ui/src/desktop/views.rs` | `a926022f8dce…` | igual ao registrado | `d4059dc9c3b1…` |
| I-14 | `application/crates/ox-app/tests/desktop.rs` | `b95d80574bfa…` | igual ao registrado | `be4ad8c5cc19…` |

### 8. Validação

A reabertura não busca aprovação: troca cinco estados APPROVED por UNVERIFIED, porque a observação não descreve mais os bytes atuais. Não houve nova execução dos métodos.

| AC | Critério (SHA-256) | Método executado | Inputs | Resultado observado | Estado |
|---|---|---|---|---|---|
| AC-01 | `8698bb043abef71cc57bf28c3da6c5b8d675ea15bba386f6dce70ee8253973a6` | Nenhum nesta revisão; aguarda nova observação independente | reabrem: I-01, I-02, I-05, I-06, I-07, I-08, I-09, I-10, I-13, I-14 | Sem observação atual; a da r1 (APPROVED) fica preservada na seção 8 | UNVERIFIED |
| AC-02 | `794cca7822599a22e897fdf96320bfa861b31e3bb6ae9b1b10fdf6e664bc63b5` | Nenhum nesta revisão; aguarda nova observação independente | reabrem: I-03, I-04, I-05, I-06, I-07, I-08, I-09, I-11 | Sem observação atual; a da r1 (APPROVED) fica preservada na seção 8 | UNVERIFIED |
| AC-04 | `3bcd7a2603b13154e5e90783bccee6fbc14c50fd8e9ee5fbfe968835b9419291` | Nenhum nesta revisão; aguarda nova observação independente | reabrem: I-04, I-11 | Sem observação atual; a da r1 (APPROVED) fica preservada na seção 8 | UNVERIFIED |
| AC-05 | `cd287c09707d307ae407c4ea3ceab4ba19eb67fec2ca4c72be07830aa4329863` | Nenhum nesta revisão; aguarda nova observação independente | reabrem: I-04, I-07, I-14 | Sem observação atual; a da r1 (APPROVED) fica preservada na seção 8 | UNVERIFIED |
| AC-06 | `5d72fe1495bca666975a5460676a1e786f6b9dfa2b3bb9ece90b259e32be6f22` | Nenhum nesta revisão; aguarda nova observação independente | reabrem: I-14 | Sem observação atual; a da r1 (APPROVED) fica preservada na seção 8 | UNVERIFIED |

### 9. Fechamento

- Documentação: nenhuma; `sdd/specs/ide-shell.md` ainda cita a decisão de 2026-12-12 em AC-17 a AC-21 e é input de outra task, por isso não foi alterada aqui
- `sdd/project.md`: sem mudança nesta revisão
- Inputs da seção 8 alterados no fechamento: nenhum nesta revisão
- Checks de governança: `validate.py --root . --task REDESIGN-DESKTOP-20261212` exit 0
- Pendências: as da r1, mais nova observação de AC-01, AC-02, AC-04, AC-05 e AC-06 sobre os bytes atuais, ou decisão do mantenedor de que a REDESIGN-CANVAS os substitui; alinhar depois a tabela de estado da spec
- Estado final: incompleta
