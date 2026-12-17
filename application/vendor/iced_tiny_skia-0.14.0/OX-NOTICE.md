# Ox local fork notice

Upstream: iced_tiny_skia 0.14.0, Iced commit 3997291f318a8bc06fa522f5579836fb3feb94df, subdirectory tiny_skia.
Published archive historical SHA-256: fe0acf8b75a3bc914aff5f2329fdffc1b36eeaea29dda0e4bd232f1c62e9cc3d.
The archive container is absent; all 15 published files were recovered offline and matched to retained official bindings. LICENSE is the exact MIT notice of that revision.
Ox changes: D12 affine clipping, text metadata damage, grouped damage composition and future-clear support; D14 validated opaque LP rectangle fill. Four cfg(test) F0 oracle modules are added.
Local delta and source hashes are recorded in sdd/tasks/INTEGRACAO-D14-20261202/implementation/source-integration.json. Version denotes upstream identity; this directory is an Ox fork, not an unchanged upstream publication.
Maintenance: Ox maintainer; monthly and pre-release review, and review after source/toolchain/features/workload/platform/advisory/regression changes, per docs/decisions/integracao-d14-f0-20261202.md.

Additional Ox D09 change: resvg0.45.1 uses default-features=false with raster-images retained. vector.rs no longer initializes a system font database. Text/tspan/textPath elements in generic SVG are outside this fork's F0 contract. Only2 embedded path-only branding assets are current consumers; their pipeline rasters are compared byte-for-byte at100/150/200% with/without filtering. Iced UI text remains on cosmic-text. A future SVG text consumer must reopen the ADR before integration. cfg(test) f0_svg verifies assets and the textual boundary.

Dependency maintenance (VARREDURA-20261204 r2): the normalized manifest selects
kurbo 0.11 instead of 0.10; engine.rs and D14 guards are unchanged. The optional
usvg text implementation now comes from the documented local usvg 0.45.1
HarfRust backport. The current no-text SVG feature profile is unchanged. New
source/graph bindings and observations live in the r2 dependency report; the
original D14 integration hashes retain their original observations.

Standalone lock retirement (VARREDURA-20261204 r2 follow-up): this library is
an excluded path dependency of the application workspace and uses its root lock.
The stale local Cargo.lock was removed; it included bytes 1.11.0 and did not
represent the current product or the modified manifests. Original file: 45,627
bytes, SHA-256 7a704444ec46f25945b7b5e1d66598c7b4b0d71edecb72cf0f2c775956b125a9.
Its exact bytes remain in the nominal Git blob
e2557db7a87312dd5e55b3beeb38b5ff10fdc9c7 at this known path before removal.
The original published archive remains absent; no new archive identity is claimed.
No root lock, production source, feature, scanner policy or binary changed.
