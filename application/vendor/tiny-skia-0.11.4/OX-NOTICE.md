# Ox local fork notice

Upstream: tiny-skia 0.11.4, revision ce3fe9bab0659fb928d6c22c03b74e009a8a2b77.
Published archive SHA-256: 83d13394d44dae3207b52a326c0c85a8bf87f1541f23b0d143811088497b09ab.
LICENSE preserves the upstream BSD-3-Clause notice verbatim.
Ox changes: D12 src/painter.rs and src/pipeline/blitter.rs add clipped fills and exact future-clear omission, with fallback to the original paths.
Local delta and source hashes are recorded in sdd/tasks/INTEGRACAO-D14-20261202/implementation/source-integration.json. Version denotes upstream identity; this directory is an Ox fork.
Maintenance: Ox maintainer; monthly and pre-release review and the triggers in docs/decisions/integracao-d14-f0-20261202.md.

Packaging maintenance (2026-12-04): the two README benchmark links now point to
the upstream file at the revision above because the published crate omits benches/.
The nested upstream CI file .github/workflows/main.yml was removed from this local
fork. It is not an Ox workflow or a Cargo build input and contained a Wasmtime
download piped to a shell. Its original bytes remain recoverable from the published
archive identified above; file SHA-256:
79c7610ab5e6482fe0a4034013d4ae01cd1bd407b826ddde55dcc2c6aa8d8d0f.
No renderer source, dependency, feature or historical integration evidence changed.

Dependency maintenance (VARREDURA-20261204 r2): PNG support uses png 0.18.1
instead of 0.17.16. Both manifests select 0.18; decode_png in pixmap.rs and
mask.rs wraps input bytes in Cursor and handles the checked output buffer size
with the existing decoding error path. Codec, roundtrip, invalid/truncated-input
and raster regression observations are recorded in the r2 dependency report.
D12/D14 raster code and historical integration inputs are unchanged.

Standalone lock retirement (VARREDURA-20261204 r2 follow-up): this library uses
the application workspace lock. The stale upstream Cargo.lock was removed; it
pinned PNG 0.17.10/miniz_oxide 0.7.1 and did not represent the current manifests.
Its 3,647 bytes are identical to tiny-skia-0.11.4/Cargo.lock in the published
archive identified above; file SHA-256:
7087cb1d4ecea1280e1d8d074c305ea2f7262e2e6b8070d4522f824b108d5f35.
The nominal Git blob 52045d921e350214617156af19c4e502f7678ada retains the same bytes.
No root lock, production source, feature, scanner policy or binary changed.

Compiler diagnostics (2026-12-07): `edge_builder.rs`, `pixmap.rs` and
`shaders/pattern.rs` make the inferred return lifetimes explicit. `wide/mod.rs`
removes an unused internal `f32x2` reexport.
