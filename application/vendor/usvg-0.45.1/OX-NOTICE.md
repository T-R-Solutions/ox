# Ox local fork notice

Upstream: usvg 0.45.1, linebender/resvg revision
1b6c2fddbcbeffa8135df4323b02aaae84890907, subdirectory crates/usvg.
Published archive SHA-256:
80be9b06fbae3b8b303400ab20778c80bbaf338f563afe567cf3c9eea17b47ef.
The archive was recovered from the approved Cargo cache and matched to its
crates.io registry checksum. LICENSE-MIT and LICENSE-APACHE are unchanged.

Ox delta (VARREDURA-20261204 r2): text shaping uses harfrust 0.3.2 instead of
rustybuzz 0.20.1. The adapter constructs FontRef/ShaperData and calls Shaper::shape;
metrics, outlines and color glyph handling retain ttf-parser 0.25.1 as an explicit
optional dependency instead of rustybuzz's re-export. The text feature and its
functional implementation are retained. Both packages already occur in Ox's
qualified font stack; no new font parser generation is introduced. The fork's
minimum Rust version is 1.82, required by harfrust; the product remains on 1.99.1.
README's version badge and both manifests reflect that minimum.

The product keeps resvg default-features=false with raster-images and no SVG text;
UI text through cosmic-text is unchanged. This backport removes the unmaintained
shaper from the complete dependency graph without suppressing a scan or deleting
an optional implementation. It does not authorize a new generic SVG consumer.

The upstream standalone Cargo.lock is omitted: this library uses the application's
Cargo.lock. Source, licenses and package metadata are preserved; no upstream CI
workflow was imported. Original bytes remain in the published archive above.
Version 0.45.1 denotes API/source lineage; this is an Ox fork.

Maintenance: Ox maintainer, monthly and pre-release, and on source/toolchain,
feature, platform, workload or advisory changes. See
../../../../docs/decisions/integracao-d14-f0-20261202.md and
../../../../sdd/tasks/VARREDURA-20261204/r2/dependencies/integration.json.
