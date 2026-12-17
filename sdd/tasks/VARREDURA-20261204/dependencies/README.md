# Dependency and vendor correction observations

Scope: application manifests and source, the four existing local Cargo forks,
application UI font/SVG assets, approved Cargo registry cache and isolated /tmp
workspaces. No repository-wide Git operation, historical script, download,
external scanner, protected tool or acceptance-policy modification was used.
The HTTP check used HEAD only and returned 200 for the pinned upstream README.

Canonical changes: the two tiny-skia benchmark links use the exact upstream
revision; the nested upstream CI workflow was removed and its original archive
and file hash are documented in OX-NOTICE.md. Renderer code, dependency manifests
and historical evidence were not edited. Cargo.lock already held bytes 1.12.1
before this observation; this item did not update it.

Current cargo check: exit 0 with --workspace --all-targets --all-features
--locked --offline and Rust 1.99.1. Raw stdout/stderr and command/environment are
in canonical-check/. Existing tiny-skia compiler warnings remain.

Strict Clippy: observed exit 101; cargo-deny: observed exit 2. Both identify
kurbo 0.10.4/0.11.3 and miniz_oxide 0.8.9/0.9.1 duplicates. Those two initial
commands were not captured to files; this paragraph is a summary, not raw output.
No exception or source alteration was made to hide them. The old kurbo is required
by the local iced_tiny_skia manifest; old miniz_oxide is required by png 0.17.16
through tiny-skia, while current flate2 uses miniz_oxide 0.9.1.

microprobe/ preserves a derived, safe Rust harness and its actual run. It copies
only rounded_rectangle, maybe_line_to and arc_to from the current engine.rs,
changes entry visibility and aliases the cached kurbo versions in two modules.
The same local tiny-skia renders both paths. The finite corpus passed: 448 equal
paths and 2,688 equal RGBA rasters at scales 1/1.5/2 and alpha 157/255, with zero
different bytes. Re-run from this subdirectory with CARGO_HOME set to the approved
cache and an isolated CARGO_TARGET_DIR using cargo run --locked --offline.
Cargo.toml intentionally contains both kurbo versions for this experiment.

The baseline standalone renderer test attempt (renderer-baseline/) failed before
compilation, exit 101: lyon_path is unavailable offline. Making the renderer a
workspace root exposes its inactive geometry feature to dependency resolution.
The initial manifests matched the current feature declarations; test command and
raw outputs are retained. A temporary removal of that inactive declaration was
prepared symmetrically in both /tmp clones after the failure but was not executed;
no result is claimed for that configuration or for the candidate renderer.

Retomada: use the current product graph with the candidate kurbo change in an
isolated copy, obtain any missing dependency only through approved acquisition,
run the existing F0 module tests with their explicit font/assets/output inputs,
then compare native X11/Wayland raster and required performance cells before
promoting a renderer graph change. The microprobe does not replace that gate.
Resolving miniz_oxide also requires a compatible png/flate2 graph decision and
native codec/raster requalification; neither changed here. Trivy, Grype, OSV and
malware native scanners were not rerun by this item. No whole-product acceptance
or risk acceptance is asserted.
