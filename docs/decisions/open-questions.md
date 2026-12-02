# Decisões abertas

As decisões listadas continuam abertas durante a implementação da fundação do
Ox. Antes de adotar uma tecnologia ou ação cujo risco dependa dessas escolhas,
registrar a ADR correspondente, suas alternativas, limitações e critérios.
A abertura da fase de implementação não aprova automaticamente itens PENDENTE,
PROPOSTA ou HIPÓTESE.

| ID | Estado | Decisão / impacto | Retomada |
|---|---|---|---|
| OPEN-01 | PARCIALMENTE DECIDIDO | Linux x86_64 inicialmente, confirmado pelo mantenedor; [ADR bootstrap](product-bootstrap.md) | X11 exercitado em Xwayland temporário e Wayland nativo observado pelo mantenedor nas fatias aceitas; outros SO/FS/GPU e isolamento aguardam decisão/validação |
| OPEN-02 | DECIDIDO PARA BOOTSTRAP | 1.99.1 fixado, edição 2024, piso declarado 1.99; Iced 0.14.0 com tiny-skia e thread-pool; [ADR](product-bootstrap.md) | Rever runtime quando houver I/O externo; lockfile em application |
| OPEN-03 | PROPOSTA | Processo externo/IPC versionado, JSON-RPC, ACP | Escolher protocolo/transportes e agentes após verificar versões/capabilities reais; sem ABI ou sandbox presumidos |
| OPEN-04 | PENDENTE | Primeiros agentes, rede, segredos e graus de autonomia | Definir adaptadores e grants; distinguir mediação do host de ferramentas diretas |
| OPEN-05 | PROPOSTA | Persistência local: snapshots, journal ou banco embarcado; SQLite é candidato; FTS5/grafo separados | Decidir a [ADR proposta](local-persistence-proposal.md), o escopo e a autorização de product-local-persistence; nenhuma tecnologia escolhida |
| OPEN-06 | PENDENTE | Sandbox por plataforma e plugins confiáveis | Modelo de ameaças e testes de efeitos negados em SO alvo |
| OPEN-07 | PARCIALMENTE DECIDIDO | GPL-3.0-only para material próprio conforme [ADR](licensing.md); titular próprio Rodrigo Batista; termos de terceiros, distribuição, assinatura, atualização e SDK ainda pendentes | Confirmar direitos por origem antes de publicar; software-delivery cobre o método |
| OPEN-08 | PENDENTE | Metas de CPU/RAM/latência, corpus e acessibilidade | Spike/benchmark autorizado com hardware fixado; nenhum número adotado agora |
| OPEN-09 | PENDENTE | Parsers, linguagens prioritárias, C/FFI transitivo | Auditar dependências; first-party Rust é definido, ausência absoluta de C não foi imposta |
| OPEN-10 | HIPÓTESE | Embeddings, nuvem opt-in, marketplace e economia de tokens | Avaliação comparativa futura; fora do escopo inicial de `product-foundation`, salvo decisão SDD posterior explícita |
| OPEN-11 | PENDENTE | UX de aprovação, idiomas, multijanela, layout final | Validar com usuários/targets e manter arquivos SDD como autoridade |

Uma proposta ainda não aprovada não concede permissões. A implementação local
do produto exige feature e escopo autorizados; dependências, agentes externos,
transmissão de código, gastos, operações destrutivas e publicação continuam
sujeitos às permissões efetivas e às decisões aplicáveis.

## Bounded local decisions — 2026-10-29

The authorized product-plugin-host plan selects Unix stream sockets and a strict
ASCII 1.0 test protocol for its local fixture only; JSON-RPC/ACP and third-party
agent/plugin protocols remain open. product-agent-runtime selects std direct-child
supervision for a no-output controlled adapter. product-verification-engine uses
in-memory exact-byte snapshots and an explicit exit-code oracle. These decisions
do not adopt a production sandbox, remote provider, persistence engine or public SDK.
Native Wayland has now been observed manually; X11 automated coverage uses a
temporary rootful Xwayland, with the main-session input limitation retained.

## Decisões para o gate F0

A matriz F0 de 01/11/2026 (recuperável só pelo histórico do Git) identificou a decisão necessária por OPEN-01..11. O mantenedor deve adotar o envelope de risco/plataforma e incluir ou adiar explicitamente persistência. Nenhum adiamento é registrado como adotado nesta reconciliação.

## F0 decision successor — 2026-11-02

[F0-D1..D5 adopted](f0-boundary-20261102.md) resolves the F0 boundary for
OPEN-01..07/10/11: existing Linux x86_64 slices, separate X11/Wayland observations,
controlled trusted fixtures without sandbox, version lifecycle, post-F0/pre-MVP
persistence and later roadmap capabilities. The rows above retain broader product
questions; they do not negate this bounded adoption. OPEN-08 measured numerical
budgets/support matrix and OPEN-09 dependency risk review remain open for F0.
Storage technology/experiment/integration and publication rights remain undecided.

F0 execution update 2026-11-03: OPEN-09 has a bounded local disposition in the
F0 decision record and dependency/security review, including the explicit temporary
ttf-parser exception. OPEN-08 backend and history budgets are adopted; GUI response,
frame, sustained CPU and exact support matrix remain proposals. Native Wayland full
flow remains INCONCLUSIVE despite identified-window exit 0.

F0 graphical resumption successor: OPEN-08 GUI/client-frame/idle-CPU budgets and
the exact 12-cell support matrix were explicitly adopted by the maintainer. Current
measurements satisfy them; correlated native journeys and keyboard/cancellation
observations belong to the 2026-11-03 F0 corpus ([f0-gate spec](../../sdd/specs/f0-gate.md)). Broader platform/GPU,
physical presentation, accessibility and storage decisions remain outside this
bounded foundation acceptance.

Final OPEN-08 observation: the full-history counterevidence temporarily reopened
performance acceptance after adoption. A bounded tiny-skia dev-profile correction
and a fresh 12-cell corpus now satisfy the unchanged contract. Proposal content
remains preserved; actual adoption is in f0-boundary-20261102.md. No remaining F0
GUI limit/matrix decision is pending; broader platform and storage questions retain
their distinct scope.

## F0 revalidation successor — 2026-12-01

The observations above belong to the November corpus. Current revalidation is
tracked in [FECHAMENTO-F0-20261201](../../sdd/tasks/FECHAMENTO-F0-20261201.md)
and the [live F0 spec](../../sdd/specs/f0-gate.md). Backend/history measurements and
six native Wayland cells meet the adopted budgets. Two X11 cells exceed the
response budget; the 200%/900×700 cell also exceeds the client-frame budget.
Independent review preserves these failures. An isolated damage-region union
pilot met the two previously failing cases, without product integration or a
new complete matrix. F0 is open until the current mandatory criteria pass. The budgets and support matrix remain adopted;
this execution gap does not create a pending decision to relax them. OPEN-09
retains the bounded ttf-parser disposition, while current transitive review and
unresolved notices require explicit completion or disposition.

The r2 textual review now covers the preserved 213-package Linux inventory against
the official RustSec snapshot of 2026-12-01. All 33 package/advisory comparisons
are patched or explicitly unaffected except the existing ttf-parser unmaintained
notice. Its adopted F0 exception was reexamined within the same controlled scope;
monthly review is not automatic monthly expiry. No new exception or dependency
choice was adopted. Q10 remains inconclusive because the exact iced_tiny_skia
0.14.1 notice lacks sufficient disposition. Publication identity and declared MIT
are confirmed; unavailable upstream endpoints do not establish a legal conclusion.
An alternative source needs its own provenance and qualification. The adopted
version lifecycle permits authorized isolated evaluation; product promotion and
any new risk disposition remain separate. Q08 baseline failures and the need for
candidate equivalence plus all twelve cells remain unchanged. Evidence and limits:
[r2 dependency review](../../sdd/tasks/FECHAMENTO-F0-20261201/r2/dependencies/report.md)
and [origin review](../../sdd/tasks/FECHAMENTO-F0-20261201/r2/origin/report.md).

The r3 experiment acquired only `iced_tiny_skia 0.14.0` as authorized and linked
the publication to its exact upstream source and LICENSE. Three isolated variants
separate the version change from the damage-union patch. The Linux dependency graph
has the same active edges/features after renderer identity normalization, with the
existing ttf-parser disposition retained. This does not resolve the canonical
0.14.1 notice or adopt another dependency version.

The candidate fails composition equivalence: 0.14.0 retains transformed-clipping
differences against an explicit affine oracle that 0.14.1 satisfies. The union
rebuilds the candidate's own full scene in the focused corpus, while retaining that
version regression. Its X11 Shift+Tab pixel-restoration check also fails; the A/B
controls pass. The candidate meets the budgets in eleven of twelve cells:
native Wayland at 200% and 900×700 reaches 120.925719 ms of response against the
adopted 120 ms maximum. That valid sample is retained. Detailed evidence is in
[r3](../../sdd/tasks/FECHAMENTO-F0-20261201.md#revisão-r3--2026-12-01), and cannot
override these failures. Product sources and lockfile remain unchanged. F0 remains
open; no source adoption, risk exception, persistence trial or product promotion is
inferred from the authorized experiment.

The r4 correction keeps a separately frozen candidate, D12, with fixes to transformed
clipping and text invalidation plus removal of rendering work whose pixels are
later overwritten. It uses the already qualified 0.14.0 source and a local opt-in
patch to the same tiny-skia 0.11.4 source, without changing package versions or the
canonical application. Rejected variants and exact pixel regressions are retained.
The final critical diagnostic measures 131.866483 ms response in X11 at 200% and
900×700, exceeding 120 ms; Wayland measures 75.805542 ms. The final matrix passes eleven
of twelve cells: all six Wayland cells and five X11 cells. X11 at 200%/900×700
measures 135.395624 ms response; every cell meets frame, RSS and idle-CPU limits.
Native journeys pass on both backends with zero differing X11 focus pixels. Neither
the later matrix nor functional corrections erase the valid diagnostic failure.
The [r4 record](../../sdd/tasks/FECHAMENTO-F0-20261201.md#revisão-r4--2026-12-01)
binds the functional corrections, native journeys, matrix and independent review.
F0 remains open; the canonical notice and product promotion still require their
applicable decisions and evidence. No budget relaxation or persistence trial follows
from this correction.

The r5 continuation keeps D12 as a control and explicitly tests a dev package
override for `iced_tiny_skia` plus measured rendering changes. The profile-only
and integer-AA-only candidates still exceed the response limit. D14 validates
the exact binary mask support and uses an opaque integer fill over its intersection
with the shape. Its independent renderer replay passes nineteen tests with exact
whole-frame comparisons; the critical X11 probe reaches 99.350330 ms response and
66.389477 ms frame. Native journeys pass with zero differing X11 focus pixels.
The final matrix passes all twelve cells: X11 maxima are 102.326516 ms response
and 69.312662 ms frame; Wayland maxima are 67.986930 ms and 48.765254 ms.
RSS and idle CPU also meet the adopted limits in every cell. Evidence and
independent observations are in the [r5 record](../../sdd/tasks/FECHAMENTO-F0-20261201.md#revisão-r5--2026-12-01).
This is an experimental build configuration, not a change to the canonical profile,
the adopted budgets, the unresolved canonical notice or the separate promotion decision.

## Integração local de Q08 e Q10 — 2026-12-02

O pedido de correção integral autoriza a integração local qualificada descrita na
[task INTEGRACAO-D14-20261202](../../sdd/tasks/INTEGRACAO-D14-20261202.md).
O [ADR de integração](integracao-d14-f0-20261202.md) adota os dois forks D14,
o perfil dev e a manutenção do delta, preservando os limites e a exceção de
ttf-parser já adotados. Os fontes exatos foram recompostos offline, e o archive
original ausente conserva esse limite histórico.

A revisão dos consumidores SVG atuais permite retirar as features de texto SVG
de resvg: as duas marcas embutidas usam contornos. Doze rasters antes/depois
passaram por igualdade integral; suporte futuro a SVG textual exige reabrir a
decisão. rustybuzz permanece no superset de metadata/lock por uma aresta opcional
inativa, com ausência demonstrada nas units efetivamente compiladas. Essa
disposição não aceita uma nova dependência afetada no executável.

O parecer independente desta integração aprovou a origem/configuração e Q10
para o build atual e o snapshot RustSec de 2026-12-01, com 239 pacotes revisados
e 414 registros de notices retidos. Os checks, replays, seis jornadas X11 e o fluxo Wayland do build normal passaram.
A matriz gráfica passa 12/12 células com os limites inalterados; retorno de foco
zero e ponte dev normal/instrumental foram recompostos independentemente.
O sucessor das vinte cláusulas e os gates da task fundamentam o fechamento F0
no envelope adotado. A auditoria externa permanece sob o mantenedor. Os resultados experimentais anteriores e suas falhas permanecem válidos
para seus respectivos inputs.

## Local persistence preparation successor — 2026-11-05

Maintainer adopted D2 common contract and D4 parameters and conditionally authorized
D3 paired disposable comparison and D4-deps isolated resolution/review. Authority:
`docs/decisions/local-persistence-experiment-20261105.md`. Current authorized work is T009 review preparation only; no candidate
encoders/trials now. D1 remains post-F0/pre-F3/MVP; F0 guarantees are unchanged.
D5 technology and D6 product integration remain open; product AC-01..07 UNVERIFIED.
No product Cargo changes, commit or publication. Network acquisition was separately
authorized only for the isolated dependency package.
