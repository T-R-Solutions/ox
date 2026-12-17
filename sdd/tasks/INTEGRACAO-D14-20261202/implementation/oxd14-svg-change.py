import hashlib as hashlib
import json
import runpy
import tomllib
from pathlib import Path as Path

builder_path = Path(__file__).absolute().with_name("oxd14-build.py")
if not builder_path.is_file() or builder_path.resolve() != builder_path:
    raise ValueError("Expected the regular versioned builder next to this script")
b = runpy.run_path(str(builder_path), run_name="module")
globals().update(b)
APP = b["APP"]
OUT = b["OUT"]
run = b["run"]
save = b["save"]
sha = b["sha"]
renderer = APP / "vendor/iced_tiny_skia-0.14.0"
files = [
    renderer / "Cargo.toml",
    renderer / "src/vector.rs",
    renderer / "src/f0_svg.rs",
    renderer / "OX-NOTICE.md",
    APP / "Cargo.lock",
]
before = {str(p): sha(p) for p in files}
control = OUT / "source-svg-control"
control.mkdir(exist_ok=False)
for p in files:
    (control / str(p.relative_to(APP)).replace("/", "_")).write_bytes(p.read_bytes())
p = renderer / "Cargo.toml"
s = p.read_text()
needle = '[dependencies.resvg]\nversion = "0.45"\noptional = true'
if not (s.count(needle) == 1):
    raise AssertionError
p.write_text(s.replace(needle, needle + '\ndefault-features = false\nfeatures = ["raster-images"]'))
p = renderer / "src/vector.rs"
s = p.read_text()
s = s.replace("use std::sync::Arc;\n", "").replace(
    "    fontdb: Option<Arc<usvg::fontdb::Database>>,\n", ""
)
start = s.index("        // TODO: Reuse `cosmic-text` font database")
end = s.index("\n        if let hash_map::Entry::Vacant", start)
s = s[:start] + "        let options = usvg::Options::default();\n" + s[end:]
p.write_text(s)
p = renderer / "src/f0_svg.rs"
s = p.read_text()
start = s.index("    // Control-only setup:")
end = s.index("    let raster = cache.draw", start)
s = s[:start] + s[end:]
p.write_text(s)
p = renderer / "OX-NOTICE.md"
p.write_text(
    p.read_text()
    + """\nAdditional Ox D09 change: resvg0.45.1 uses default-features=false with raster-images retained. vector.rs no longer initializes a system font database. Text/tspan/textPath elements in generic SVG are outside this fork's F0 contract. Only2 embedded path-only branding assets are current consumers; their pipeline rasters are compared byte-for-byte at100/150/200% with/without filtering. Iced UI text remains on cosmic-text. A future SVG text consumer must reopen the ADR before integration. cfg(test) f0_svg verifies assets and the textual boundary.\n"""
)
run(
    "dependencies-update-svg",
    ["cargo", "update", "-p", "iced_tiny_skia", "--precise", "0.14.0", "--offline"],
)
# Preserve existing package entries for every surviving unchanged package.
base = (control / "Cargo.lock").read_text()
lookup = {
    (
        tomllib.loads("[[package]]" + s)["package"][0]["name"],
        tomllib.loads("[[package]]" + s)["package"][0]["version"],
    ): s
    for s in base.split("[[package]]")[1:]
}
parts = (APP / "Cargo.lock").read_text().split("[[package]]")
for i, s in enumerate(parts[1:], 1):
    d = tomllib.loads("[[package]]" + s)["package"][0]
    key = (d["name"], d["version"])
    if key in lookup and d["name"] != "iced_tiny_skia":
        parts[i] = lookup[key]
(APP / "Cargo.lock").write_text("[[package]]".join(parts))
run(
    "dependencies-metadata-final",
    [
        "cargo",
        "metadata",
        "--format-version",
        "1",
        "--filter-platform",
        "x86_64-unknown-linux-gnu",
        "--locked",
        "--offline",
    ],
)
m = json.loads((OUT / "dependencies-metadata-final.stdout").read_text())
if not (all(p["name"] != "rustybuzz" for p in m["packages"])):
    raise AssertionError
save(
    "source-svg-change.json",
    {
        "before": before,
        "after": {str(p): sha(p) for p in files},
        "control_snapshots": str(control),
        "decision": "D09/T10, ADR adopted locally; shape/raster-only F0 SVG boundary explicit",
    },
)
