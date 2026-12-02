# Regras visuais para observação F0

Fonte DESIGN.md, revisão5.0 de2026-11-17. Trechos literais das linhas indicadas, SHA-256 do documento integral `93787b2baa555532a93d17a682df1990a2a082f463ca26977b1c356f7d2f23f5`.

## DESIGN.md linhas 124–177

Keep shell variation low, technical content flexible and motion minimal. Use a
capture → inspect → correct → compare loop, not a marketing-site aesthetic.

| Principle | Observable requirement |
| --- | --- |
| Information before decoration | File, task, status, source and consequence precede ornament |
| Color communicates a role | Brand, category, state, syntax and data remain separate |
| Professional density | Readable trees, tabs, tables and inspectors; no tiny-text workaround |
| Evidence remains inspectable | Unknown, inferred, verified and accepted are distinguishable |
| One system across views | Shared components with purposeful variants, not page-specific copies |
| Multiple signals | Critical states use text plus icon/shape, not color alone |
| Critical defects first | Fix clipping, inaccessible actions and false status before polish |

Avoid stock photography, decorative heroes/cards, glow, parallax, moving hover
targets and gradients across operational surfaces. New visualizations must serve
the artifact or task rather than compete with it.

## 3. Domain language and truth states

| Entity | Required context | Never infer |
| --- | --- | --- |
| Project | Directory, source and availability | An active execution |
| Task / plan / step | Objective, constraints, dependencies, status | Elapsed progress from step counts |
| Execution / attempt | Identity, origin, lifecycle and observed outcome | Successful work from successful process exit |
| Agent definition | Role, configuration and capabilities | A running instance |
| Agent activity | Definition, execution identity and current activity | Unrestricted authority |
| Change / artifact | Path/revision, contents and provenance | Verification or acceptance |
| Verification / evidence | Criterion, method, inputs, result and freshness | A human acceptance decision |
| Decision / permission | Request, scope, consequence and confirmation | Applied operation from a submitted request |
| Provider / model / context | Source, scope, unit and availability | Connectivity, real prices or unlimited context |

Required distinctions: implemented ≠ verified ≠ accepted; unknown ≠ inferred;
running ≠ successful; role ≠ state; requested ≠ confirmed; measured ≠ estimated;
zero ≠ unavailable; demonstration ≠ integrated backend.

| State | pt-BR presentation | Visual responsibility |
| --- | --- | --- |
| Planned / ready | Planejada / Pronta | Neutral; blue only for an available action |
| Running / verifying | Em execução / Verificando | Operational teal plus explicit activity |
| Waiting | Aguardando | Neutral, with reason when known |
| Blocked / permission required | Bloqueada / Autorização necessária | Amber when intervention is required |
| Failed / verification failed | Falhou / Verificação falhou | Red, diagnosis and recovery consequence |
| Cancellation requested | Cancelamento solicitado | Pending; wait for observed termination |
| Cancelled | Cancelada | Neutral; no automatic rollback claim |
| Implemented | Implementada | Neutral; never verification green |
| Verified | Verificada | Green plus criterion/test/evidence |
| Accepted | Aceita | Explicit decision label and recorded decision |
| Inferred | Inferida | Violet, dashed relation and origin/hypothesis |
| Unknown | Desconhecida / Não confirmado | Neutral; never inference violet |
| Estimated | Estimada | Label, method, unit and source |

Expose the applicable chain: source → task → execution/attempt → change →
verification → evidence → decision. Gaps remain gaps: show “Sem evidência
disponível”, “Não integrado” or “Não confirmado”, not invented IDs or links.

## DESIGN.md linhas 246–273

IBM Plex Sans/Mono remains the visual baseline. The native application embeds
licensed native font files when available; fallback must be explicit. Inter and
JetBrains Mono remain an A/B proposal until an adopted decision and comparison
of real content, metrics, DPI and fallback demonstrate suitability.

| Role | Logical size baseline | Behavior |
| --- | --- | --- |
| Task/workspace heading | 22–24 | Semibold, no marketing hero |
| Page/dialog heading | 20–22 | Clear hierarchy |
| Panel / body | 15–16 | Readable explanations and state |
| Button / tree / table | 14–15 | Stable targets and localized labels |
| Metadata | 13 | 12 only after contextual review |
| Code / diff | 15, approximately 26 line height | Monospaced; no silent shrinking |
| Trace | 13–14 | Monospaced where useful |
| Metric | 18–28 | Unit, period, provenance and tabular numbers |
| Graph label | 12–14 | Inspect/expand full identifier |

Compare 0/O, 1/l/I, braces, operators, accented pt-BR, numeric columns, long
paths and missing glyphs. Code ligatures are disabled unless deliberately adopted.
Microcopy states action, consequence and certainty. Prefer “Ver origem” or
“Inspecionar falha” over generic “Sucesso” or “Saiba mais”. Unknown values are
“Indisponível”, not zero; times/costs need unit, period, timezone and source.

Use original role-based line icons with consistent optical weight, typically
16–20 logical px, and text/tooltip on every otherwise ambiguous command. Test
small/large rasterization and fallback. Reuse licensed supplied assets only after
checking compatibility; preserve notices and source identities. Neither a supplied
SVG nor a font filename proves permission, glyph coverage or native rendering.

## DESIGN.md linhas 292–303

| Logical window | Layout strategy |
| --- | --- |
| 640×480 and ≤1024 wide | Collapse secondary panels; keep navigation reachable and critical actions scrollable |
| 1366×768 | Compact tool arrangement; avoid simultaneous competing sidebars |
| 1440×900 | Review baseline; primary work area with contextual tools |
| 1920×1080 | Multipane layout with controlled reading width |
| 2560×1080 / 2560×1440 | Distribute tools without inflating controls or extremely long text |

Test 1×/1.25×/1.5×/2× when applicable. These are desktop windows, not mobile
breakpoints. Mouse and touch target requirements are different. A collapsed panel
must preserve content and have a discoverable keyboard-accessible restoration path.
Restore persisted geometry only when persistence really exists, validating screen bounds.

## DESIGN.md linhas 309–332

theme/density behavior, fixtures and tests. States include default, hover,
pressed, focus, selected and disabled; data states include empty/loading/error/
unknown/stale when meaningful. Do not mechanically add irrelevant states.

| Family | Required behavior |
| --- | --- |
| Context chrome / status bar | Project/task/environment and actual availability; no invented branch or usage |
| Navigation / explorer | Selected marker distinct from keyboard focus; visible labels, overflow and collapse |
| Tabs | Active marker, dirty indicator and diagnostics remain different; keyboard-accessible overflow |
| Primary button | Blue action role, tested text contrast, visible hover/pressed/focus |
| Secondary / toolbar | Neutral or contextual shell; meaningful labels; no layout shift |
| Destructive action | Explicit verb and consequence; confirmation follows actual operation contract |
| Input / selector | Persistent label, value/help/error; visible boundary; placeholder is not the label |
| Dialog / command palette | Purpose, options, consequences, initial focus, traversal, Escape and focus return |
| Settings | Stable categories and property/help/control layout; preview never implies persistence |
| Task / plan | Intent, identity, constraints, steps/dependencies and discrete actual status |
| Agent | Definition and instance separated, with execution identity and availability |
| Trace | Event origin, order, certainty and loss status; raw output remains recoverable when captured |
| Editor / diff | Path/revision/line/hunk; additions/deletions also have symbols; no hidden critical identifier |
| Problems / tests | Source, criterion/case, severity/result and partial/unknown cases |
| Architecture / impact | Node/relation types, provenance, inferred dashed edges and inspectable alternative table |
| Observability | Measured/derived/estimated/unavailable, source/unit/period; unknown is not zero |
| Decision / evidence | Scope, consequence, request/confirmation, criterion, freshness and recorded observation |
| Failure / recovery | Known failure versus uncertainty; safe actions only when supported; no invented rollback |

## DESIGN.md linhas 373–400

Use [WCAG 2.2](https://www.w3.org/TR/2024/REC-WCAG22-20241212/) as a precisely
scoped reference for contrast, color, keyboard, focus, labels and errors, adapted
to the native platform. Normal text target is 4.5:1, qualifying large text 3:1,
essential nontext boundaries 3:1. Decorative separators are not functional borders.
Computed opaque pairs do not establish effective alpha/rendering or conformance.

Keep logical Tab/Shift+Tab order, Enter/Space activation, visible unobscured focus
and discoverable scrolling. Escape closes the active overlay and returns focus;
it never silently cancels a task or approves an operation. Remove hidden controls
from traversal and preserve valid focus after navigation/resize/busy changes.
Critical commands remain reachable without a mouse. Tooltips are supplementary.

Use text plus shape/icon for semantic state. Error messages name the operation
and next supported action. Do not truncate the sole source/decision identifier;
provide wrapping, expansion or horizontal scrolling where appropriate.
No essential animation; future motion honors reduced-motion preferences.
Screen-reader/native-accessibility support requires actual platform observation;
custom focus and screenshots do not establish it. Linux X11/Wayland remain separate
targets; inherited Windows-oriented recommendations do not expand platform scope.

## 11. Visual resilience and performance

Exercise long localized strings, deep paths, Unicode, many retained observations,
font fallback, missing data, held verification, cancellation, late replies and
small windows. Preserve raw diagnostics and data; never solve overflow by dropping
evidence. Nonblocking view construction and viewport-aware composition remain required.
Animation defaults to none; any transition must have a purpose and must not delay action.
No performance advantage is claimed from native Rust, fewer colors or planned

## DESIGN.md linhas 446–449

Do not approve loss of locked identity, homogeneous blue tint, false success,
inference-colored unknown, color-only status, unreadable essential text, clipped
critical action, inaccessible focus, invented backend data, broken token generation,
misattributed screenshots, untested conformance/performance claims or unlicensed assets.
