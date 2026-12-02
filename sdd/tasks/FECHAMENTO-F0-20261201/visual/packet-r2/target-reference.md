Fonte DESIGN.md revisão 5.0 de 2026-11-17, linhas 12–49.

## Current visual authority — 2026-11-17

**Ox must have VISUAL STUDIO 2026 ENTERPRISE as its visual base.** This explicit
maintainer decision governs future visual work: desktop IDE composition, compact
context chrome, artifact-first central workspace, docked contextual tools, document
tabs, explorer/inspector hierarchy, restrained separators and coherent command/status
placement. Enterprise identifies the requested reference product; it does not imply
an Enterprise-only palette or capabilities. Use the verified sources and limits in
[Windows design analysis](docs/design/windows-apps-analysis.md).

Windows/Fluent guidance supplies supporting principles and interaction guidance.
Visual Studio 2026 Enterprise supplies the primary visual direction. Earlier R2–R13,
IntelliJ-inspired compositions and source kits retain provenance and applicable
functional details, but cannot override this baseline. The reference is the full
Visual Studio IDE, not Visual Studio Code or a generic Windows settings page.

Translate the baseline into Ox's agent-first workflow and Rust/Iced renderer.
Preserve OX signature artwork, IBM Plex, semantic status roles and documented legacy
color values unless a later authorized token change names its replacement and
validation. Do not copy Microsoft marks, proprietary assets or undocumented pixel
values. No WinUI/XAML migration, Windows platform expansion or new backend feature
is selected by this documentary decision.

| Area | Required Ox interpretation | Evidence for a future native change |
| --- | --- | --- |
| Shell and workspace | compact commands, stable context, dominant working canvas; contextual docked panes | paired captures with same state, logical size, scale and theme |
| Color and themes | semantic surfaces and interaction states; accent restrained; status redundant in text/icon | rendered contrast and state comparisons in Light/Dark/high contrast |
| Elevation/materials | hierarchy through surface roles and separators; opaque readable fallback | active/inactive, fallback and reduced effects observation |
| Geometry and density | aligned controls, deliberate grouping, resizable panes; preserve reading/target size | resize, long paths, localization, scale and keyboard resize |
| Typography/icons | Plex hierarchy and consistent semantic line icons; accessible names | glyph fallback, truncation recovery, labels and focus |
| Navigation/commands | distinguish destination, selection and focus; expose actual available actions | keyboard traversal, focus restoration, disabled/empty/error cases |
| Motion | purposeful optional feedback; no essential animated information | reduced motion and interruption behavior |
| Accessibility | contrast, keyboard, visible focus, target reachability and native semantics | separate actual assistive-technology/platform observations |

This revision defines the target contract. It does not assert that current native
screens already match Visual Studio 2026 Enterprise or renew earlier acceptance.
Surface adoption and implementation boundaries are in [surfaces](docs/design/surfaces.md);
source disposition is in [reference coverage](docs/design/reference-coverage.md).

Referências próprias fornecidas: reference-manifest.json identifica duas capturas históricas de estados aprovado e reprovado. Comparar hierarquia, leitura dos estados e evidência com as atuais, considerando geometria de chrome/navegação regida por DESIGN revisão 5.0. Não exigir igualdade de pixels entre composições distintas. As imagens históricas não renovam aprovação. Não há imagem canônica pareada do Visual Studio para equivalência visual integral.
