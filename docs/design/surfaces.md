# Current and planned surface contracts

Product requirements originate in architecture and product feature contracts; prototype IDs are presentation detail, not new backend authorization. Each `Surface::dependency()` names the integration prerequisite.

## Current interaction rules — 2026-11-17 correction

S01 has a fixed 280-unit actions sidebar (210 below 900 logical units), with an
independent `welcome-sidebar` scroll region; recent projects scroll in `main`.
These dimensions supersede the historical stacking compositions below. A failed
folder chooser reveals and focuses the manual path field in the actions sidebar.
Cancel and stale replies preserve the prior project and verification state.
S02 chooser errors retain its existing parent-path input.

S13/S14 reveal focused theme/density controls in their own `main` scroll region;
Voltar/Salvar remain fixed. Navigation shortcuts apply to workbench surfaces and
respect captured text-input events. Pointer motion is subscribed only during an
active divider drag; release, cursor exit, window defocus and resize end the drag.
These are source/unit-test observations, not renewed native or assistive-technology
acceptance. Visual composition remains DESIGN revision 5.0, Visual Studio 2026
Enterprise; no artwork or visual baseline changes are introduced by this repair.

## Workbench command menus — 2026-12-07

The workbench command bar uses the widest rendered label plus shared padding
for all three menu triggers. Each dropdown aligns with its trigger. The menu
surface uses its theme border for separation, with a gap between item targets
to keep pointer feedback local to the hovered row.

## Desktop composition of S01, S12 and S13/S14 — 2026-12-12

Successor of the S01 sidebar and S13/S14 Voltar/Salvar rules above
([REDESIGN-DESKTOP-20261212](../../sdd/tasks/REDESIGN-DESKTOP-20261212.md)).

- S01: context bar with signature, "Tela inicial", Plugins and Settings icons.
  The `main` region holds the resume band and the "Abrir recente" pane: filter,
  grid (Nome, Branch, Aberto) grouped as Fixados, Últimas 24 horas, Últimos 7
  dias and Mais antigos, with pin and remove per row. Long paths are elided in
  the middle. The `welcome-sidebar` region (380 units, 320 below 1100) holds
  Começar (Novo projeto, Abrir pasta…, Clonar "Em breve") and "Projeto
  selecionado": branch, last access, pin, files read and language proportions.
  Hover or focus selects a row; dropping a folder on the window opens it. Recent
  history format 2 stores opening time and pin and reads format 1. The project
  read is bounded (depth 8, 20 000 entries, 400 ms), skips hidden and build
  folders, never follows links and discards stale results.
- S12: full-width page with Extensões (tabs Instalados, Marketplace,
  Atualizações), Detalhes, Plugin Host and Recursos panes; three columns at
  1150 units of workspace, two plus a row below, stacked below 760. Every list
  is an honest empty state; actions are disabled with the Plugin Host reason.
- S13/S14: dedicated window with the session-scope chip and close, a fixed
  category tree with search (`settings-tree`), breadcrumb, page header and
  footer Cancelar | Aplicar | OK. Geral e aparência is functional (theme cards
  with preview, density, reduced motion, Restaurar padrões); Teclado e atalhos
  lists the shortcut table shared with event mapping; other pages show their
  unavailability. Plugins opens S12. Escape and Cancelar restore the origin;
  Aplicar keeps the window; OK keeps and returns.

## Canvas v3 fidelity — 2026-12-12

Successor of the composition above
([REDESIGN-CANVAS-20261212](../../sdd/tasks/REDESIGN-CANVAS-20261212.md)); the canvas
"Ox — Redesign v3 (desktop)" version `1797076554-866b` is the direct oracle, archived with
renders in the task's `referencia/`.

- Workbench chrome: title bar 38 (signature, Arquivo · Editar · Exibir · Git · Projeto ·
  Tarefa · Agente · Ferramentas · Janela · Ajuda, project selector with language mark,
  branch, centered Ir para… field with Ctrl+K, agents indicator, settings, profile
  initials); toolbar 34 (Voltar/Avançar over the navigation history, Salvar, Desfazer,
  Perfil and target combos, Executar tarefa, Verificar, Cancelar, Nova sessão do agente,
  each enabled only when it has a real action; a command without one is drawn in the faint
  role at regular weight (in high contrast mixed half way into the background, icon and label
  alike) and names its reason in the hint; the profile and target combos without an action
  are borderless and recessed (in high contrast on the toolbar fill), each width whole
  units so the separators stay crisp;
  the Perfil and target combos without an action are recessed and borderless with their
  reason in the hint); activity rail 46 (explorer toggle Ctrl+B,
  Tarefas, Revisão, Decisões, Arquitetura, Observabilidade, Contexto, SDD, Plugins and
  Settings at the foot); document tab strip 30 with the current document and close
  (= Voltar), as in the canvas (the tool dock opens from Exibir or Ctrl+J, on whole units);
  dark status bar. The labelled explorer is hidden by default and collapses fully; collapsing it moves focus inside it to the rail toggle.
- S01: header 40 (signature, "Tela inicial", Pesquisar projetos e comandos with Ctrl+K,
  Plugins, Settings, profile); welcome band with Retomar sessão; "Abrir recente" grid
  (Projeto, Branch, Última tarefa, Aberto) with text and language filters, groups
  Fixados / Últimas 24 horas / Últimos 7 dias / Mais antigos, drop zone; inspector with
  Abrir, Nova janela (unavailable), ⋯ (fixar, reler, remover), Linguagens, Última sessão,
  Sessões · 14 dias (unavailable) and Começar; footer with environment facts.
- S12: three panes — list 350 (Instalados / Marketplace / Atualizações, search),
  Detalhes, and an aside 336 with Plugin Host and Sugeridos; narrow windows stack the
  aside below.
- S13/S14: header 36 with "Aplicando em" (Esta sessão / Projeto), tree 260 with category
  tiles in five groups (categories without a page are muted "Em breve"), breadcrumb with
  Restaurar esta página, ruled sections of label | control rows, footer with the pending
  change count and Cancelar | Aplicar | OK. Teclado e atalhos filters the real shortcut
  table by text and category, one cap per key, with a line stating that the recognized
  shortcuts have no conflict where the canvas shows one; Gravar atalho is unavailable. Models,
  Agents, Permissions (including Pedidos) and Execution keep the canvas rows; without a
  demonstration each integration value reads unavailable with its reason; fixed values that
  cannot be configured (fonts, keyboard scheme, zoom, recent count, default timeout) are
  recessed and borderless, with the reason beside them; an unavailable switch has a recessed
  track and a knob in the unavailable ink. The header
  carries a "Demonstração" chip in a demonstration session. Rows follow the canvas box
  model: 8 around the taller of the label block and the control (34 with checks or text,
  43 with a stepper);
  tables pad 8 inside each column, split header cells with rules and mark the selected row;
  the permission matrix keeps a 200-unit capability column (176 below 1280 px, where the
  lock glyph of the fixed chips is dropped so role cells keep their text). In a demonstration, Agentes
  shows the selected agent's form (without one the form rows read unavailable with their reason),
  Modelos the December consumption chart (without one the region keeps its band, rule and empty
  grid with the reason inside) and Execução the profile medians (without profiles the three
  slots stay as unavailable dashed cards, with the reason and the missing medians below); unavailable actions are drawn as the canvas draws them but stay
  without action and outside the focus order.
- Demonstration isolation: a demonstration session never opens, creates or runs in a real
  folder; the attempt states why and points to starting Ox without `OX_DEMO`.
- Command palette: modal over the chrome; a click outside it closes it, so no control
  outside its focus order stays clickable. In high contrast the status bars carry a
  chrome-border rule on top.
- Tool panel: opened from Exibir or Ctrl+J; underlined tabs and, for Problemas and
  Terminal, an empty state with a line glyph and its reason. Unavailable buttons share one
  recessed, borderless look (in high contrast their ink sits a third into the fill, token
  `unavailable_on_recessed`).
- Demonstration: `OX_DEMO=1` fills S01, S12 and S13 with the canvas data, labels the
  status bar "Demonstração" (info icon and regular text on every surface) and never reads
  or writes the recents history.
- High contrast: the welcome band of S01 and S02 is separated from the page by a rule.
- Ctrl+K opens the go-to palette on the workbench and on both entry surfaces (S01, S02), where
  the title field shows its hint.

## Surface inventory

| Capability | Requirement source | Flow | Screen/component | Backend state | Visual delivery |
|---|---|---|---|---|---|
| S01 Boas-vindas | `product-visual-workbench` welcome successor | choose/create/reopen → validate/open project | `Surface::Start` / desktop/start.rs + project_store.rs + project_facts.rs | bounded project metadata and creation; no task execution on S01 | native project entry |
| S02 Novo projeto | `product-visual-workbench` welcome successor | name + parent → confirm → exclusive create → validate/open | `Surface::NewProject` / desktop/views.rs + project_store.rs | bounded local empty-directory creation | native form and explicit consequence |
| S03 Visão do projeto | `sdd/specs/local-task-ui.md` | select → execute → verify → inspect | `Surface::Project` / desktop/views.rs | local Controller integrated | native controls/evidence |
| S04 Tarefas | `sdd/specs/local-task-ui.md` | select → execute → verify → inspect | `Surface::Tasks` / desktop/views.rs | local Controller integrated | native controls/evidence |
| S05 Criar tarefa | `docs/architecture/context.md` | navigate → inspect contract → return | `Surface::NewTask` / desktop/views.rs | planned backend | native composition, unavailable action + dependency |
| S06 Atividade e evidências | `sdd/specs/local-task-ui.md` | select → execute → verify → inspect | `Surface::Activity` / desktop/views.rs | local Controller integrated | native controls/evidence |
| S07 Decisões e permissões | `docs/architecture/context.md` | navigate → inspect contract → return | `Surface::Decisions` / desktop/views.rs | planned backend | native composition, unavailable action + dependency |
| S08 Agentes | `docs/architecture/context.md` | navigate → inspect contract → return | `Surface::Agents` / desktop/views.rs | planned backend | native composition, unavailable action + dependency |
| S09 Configurar agente | `docs/architecture/context.md` | navigate → inspect contract → return | `Surface::AgentSettings` / desktop/views.rs | planned backend | native composition, unavailable action + dependency |
| S10 Modelos e provedores | `docs/architecture/context.md` | navigate → inspect contract → return | `Surface::Providers` / desktop/views.rs | planned backend | native composition, unavailable action + dependency |
| S11 Contexto e conhecimento | `docs/architecture/context.md` | navigate → inspect contract → return | `Surface::Context` / desktop/views.rs | planned backend | native composition, unavailable action + dependency |
| S12 Ferramentas e plugins | `docs/architecture/context.md` | navigate → inspect contract → return | `Surface::Tools` / desktop/plugins.rs | planned backend | native panes, empty states, unavailable actions + dependency |
| S13 Configurações | `docs/architecture/context.md` | navigate → choose page → apply/cancel | `Surface::Settings` / desktop/settings.rs | session presentation | native settings window with category tree |
| S14 Aparência | `docs/architecture/context.md` | navigate → preview → apply/cancel | `Surface::Settings` (Geral e aparência) / desktop/settings.rs | session presentation | native preferences |
| W00 Editor e arquivos | `docs/architecture/context.md` | navigate → inspect contract → return | `Surface::Editor` / desktop/views.rs | planned backend | native composition, unavailable action + dependency |
| A01 Arquitetura | `docs/architecture/context.md` | navigate → inspect contract → return | `Surface::Architecture` / desktop/views.rs | planned backend | native composition, unavailable action + dependency |
| A02 Orquestração | `docs/architecture/context.md` | navigate → inspect contract → return | `Surface::Orchestration` / desktop/views.rs | planned backend | native composition, unavailable action + dependency |
| A03 Observabilidade | `docs/architecture/context.md` | navigate → inspect contract → return | `Surface::Observability` / desktop/views.rs | planned backend | native composition, unavailable action + dependency |
| A04 Revisão de alterações | `docs/architecture/context.md` | navigate → inspect contract → return | `Surface::Review` / desktop/views.rs | planned backend | native composition, unavailable action + dependency |
| A05 Falhas e recuperação | `sdd/specs/local-task-ui.md` | select → execute → verify → inspect | `Surface::Recovery` / desktop/views.rs | local Controller integrated | native controls/evidence |
| A06 Modo de foco | `docs/architecture/context.md` | navigate → inspect contract → return | `Surface::Focus` / desktop/views.rs | planned backend | native composition, unavailable action + dependency |
| TW01 Problemas | `docs/architecture/context.md` | navigate → inspect contract → return | `Surface::Problems` / desktop/views.rs | planned backend | native composition, unavailable action + dependency |
| TW02 Testes | `sdd/specs/local-task-ui.md` | select → execute → verify → inspect | `Surface::Tests` / desktop/views.rs | local Controller integrated | native controls/evidence |
| TW03 Rastro de execução | `sdd/specs/local-task-ui.md` | select → execute → verify → inspect | `Surface::Trace` / desktop/views.rs | local Controller integrated | native controls/evidence |
| TW04 Terminal | `docs/architecture/context.md` | navigate → inspect contract → return | `Surface::Terminal` / desktop/views.rs | planned backend | native composition, unavailable action + dependency |
| SDD Desenvolvimento SDD | `docs/architecture/context.md` | navigate → inspect contract → return | `Surface::Sdd` / desktop/views.rs | planned backend | native composition, unavailable action + dependency |
| SKL Skills do projeto | `docs/architecture/context.md` | navigate → inspect contract → return | `Surface::Skills` / desktop/views.rs | planned backend | native composition, unavailable action + dependency |

Domain integration must supply stable identities, snapshots, operation lifecycle and explicit errors through messages. Navigation never initiates domain effects. Demonstrations (embedded source, diff and documentary graph) are labelled and never read as project data. New general tasks, providers, plugins, SDD parsing and graph queries remain unavailable; no successful execution is simulated.

Composition successor: W00/A06 now share selectable embedded files, tabs, code,
inspector and tool strip. A01 uses a directional dependency map; S08/S09/A02 share
a role table. These are functioning presentation controls, not document/graph/agent
backend integration. Source dispositions are in reference-coverage.md.

Start-screen successor (2026-11-14): S01 has a dedicated existing-directory form
and a session-context inspector. Validation uses the existing Controller and opens
S04 on success. Editing the path invalidates selection; rejected paths display
repairable inline feedback. A validated session offers task resumption; Activity
and Appearance remain reachable. There is no persisted recent-project list. The
inspector stacks below the form at narrow widths; no task is executed by navigation.

S01 folder-picker successor: “Escolher pasta…” shares the path-input row and keyboard
order input → chooser → validate. The optional installed Zenity GTK helper runs under
a supervised worker; confirm reuses Controller validation, cancel preserves state,
and late replies cannot apply after context invalidation. Manual entry remains usable
when the helper is unavailable. Native coverage is recorded in the folder-picker
report; support of other desktops or assistive technologies is not inferred.

Welcome/projects successor (2026-11-14): S01 is a dedicated neutral project entry
with restrained Ox identity, Settings, Open folder/New project and real recent paths.
The extensive workbench navigation/toolbar/status is absent on S01/S02; manual input
is disclosed on request. S02 creates one empty child directory only after explicit
confirmation with name, existing parent and destination. Recent metadata persists
locally with MRU/canonical deduplication/cap 20 and removal without project deletion.
Unknown/corrupt storage and unavailable project paths have recoverable diagnostics;
reset is explicit and preserves bounded corrupted bytes. Opening/creating does not
execute tasks. Settings/theme remain session-only; general persistence is unchanged.
Accepted 2026-11-14 only for Linux local cooperative storage and isolated Mutter Wayland
at scale 1; no AT, X11, fractional DPI, ENOSPC or NFS claim.
The earlier session-only S01/form composition above is historical.

Welcome identity/layout successor (2026-11-16): Historical S01 embedded the supplied definitive
signature (Catalisador/Valência) and tagged cotton mascot; the 17 November
successor retains only the signatures at runtime. A 240-unit navy identity
column accompanies the primary actions and recent list inside a 1080-unit maximum
reading surface. Below 900 logical units the identity stacks as a compact strip.
The body scrolls, long paths wrap and focused controls retain the existing reveal
operation. S01/S02 share the concise “Central de projetos” header and Settings.
The empty-list explanation is shown only after loading succeeds; unavailable
history retains its diagnosis/reset controls. Effects, history format and creation
confirmation are unchanged. Observed 2026-11-16 in private Mutter Wayland at 1440×900 and 640×480.

Enterprise desktop successor (2026-11-16): supersedes the preceding welcome
identity geometry. S01 fills the window with context chrome, docked actions/recents
and neutral primary canvas; compact identity is subordinate. The later fixed sidebar uses 280 units, or 210 below 900 logical units. S02 uses a docked scrollable form.
Shared workbench navigation, sections and preferences adopt flat separators and
consistent chrome. Effects/availability/history and confirmation remain governed
by existing contracts. Current observations (2026-11-17): native Wayland at 640×480,
1440×900 and 2560×1080; no AT or X11 observation.

S13/S14 enterprise refinement: normal preferences contain session scope, theme
and density with preview/Save/Back. There are no Details specimens. No task-evidence
badge or backend-integration notice is shown in this presentation-only flow.

Desktop navigation successor (2026-11-17): S01/S02 use icon-only Settings and no
mascot. Workbench chrome is a compact icon strip with hover/focus labels; 27
destinations use 26 icon geometries (S09/S13 share the cog), grouped once. Sidebar divider permits horizontal
drag with safe bounds; rail 52 preserves navigation when collapsed and expansion
restores preferred width. Keyboard shrink/grow controls and Ctrl+B remain local
presentation interactions with no domain effects.

S01 project-entry correction (2026-11-17): docked actions are Novo projeto, Abrir
pastas… and disabled Clonar repositório (unavailable tooltip). The separate manual
path action is removed; a field is disclosed automatically on chooser failure.
Recents and current-project resumption move to the primary area beside the fixed actions sidebar, including narrow windows. All settings icons share the cog. Effects/history unchanged.
Observed 2026-11-17 in native captures at 1366×768 and 640×480; no full
open/create/resume journey or assistive-technology claim.

## Visual Studio 2026 Enterprise target — 2026-11-17

All listed surfaces follow DESIGN revision 5.0 for future visual changes.
S01/S02 adopt a professional project-entry hierarchy; W00/A06 use the central
artifact workspace with tabs and contextual panes; S03–S14/SDD/SKL use compact
navigation, forms and data-oriented views; A01–A05/TW retain specialized content
inside the same shell. The mandatory base is **VISUAL STUDIO 2026 ENTERPRISE**.
The [source analysis](windows-apps-analysis.md) covers supporting Windows guidance.
This is target direction only: existing implementation rows and backend availability
above are unchanged, and no new native parity observation is claimed.

S01 fixed sidebar successor (2026-11-17): docked full content-height sidebar,
Plugins at the bottom, independently scrolling actions/projects. At widths below
900 the sidebar uses 210 units instead of stacking. S13/S14 omit general navigation
and keep Voltar/Salvar fixed at bottom right. Save confirms session-only preview
and returns to the originating surface; Back/Escape discard it. Plugins opens the
existing Tools destination and retains its explicit integration limits.
