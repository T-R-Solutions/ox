import difflib
import hashlib
import json
import tarfile
from pathlib import Path

R = Path("/home/rodrigo/Projetos/ox")
OUTPUT_DIR = R / "sdd/tasks/INTEGRACAO-D14-20261202/implementation"


def sha(b):
    return hashlib.sha256(b).hexdigest()


renderer = R / "application/vendor/iced_tiny_skia-0.14.0"
tiny = R / "application/vendor/tiny-skia-0.11.4"
rows = []
for name in ["src/lib.rs", "src/layer.rs", "src/engine.rs", "src/vector.rs"]:
    rows.append((renderer / name, (Path("/tmp/oxd14-pristine") / name).read_bytes()))
archive = (
    R
    / ".cache/ox/cargo-home/registry/cache/index.crates.io-1949cf8c6b5b557f/tiny-skia-0.11.4.crate"
)
with tarfile.open(archive) as t:
    for name in ["src/painter.rs", "src/pipeline/blitter.rs"]:
        rows.append((tiny / name, t.extractfile("tiny-skia-0.11.4/" + name).read()))
out = []
for path, before in rows:
    after = path.read_bytes()
    a = before.decode().splitlines(True)
    b = after.decode().splitlines(True)
    matcher = difflib.SequenceMatcher(None, a, b, autojunk=False)
    added = []
    removed = []
    for tag, i, j, k, end_line in matcher.get_opcodes():
        if tag in ["replace", "insert"]:
            added.extend(range(k + 1, end_line + 1))
        if tag in ["replace", "delete"]:
            removed.extend(range(i + 1, j + 1))
    name = str(path.relative_to(R))
    out.append(
        {
            "path": str(path),
            "relative_path": name,
            "pristine_sha256": sha(before),
            "current_sha256": sha(after),
            "raw_added_or_modified_lines": added,
            "raw_removed_or_modified_pristine_lines": removed,
            "line_scope": "Conservative byte-line diff against exact upstream pristine; nonexecutable lines determined by LLVM LCOV DA intersection; all local runtime lines including formatting changes retained. cfg(test) modules/fixtures separate and excluded from production denominator.",
        }
    )
    (OUTPUT_DIR / ("impact-" + name.replace("/", "_") + ".diff")).write_text(
        "".join(difflib.unified_diff(a, b, fromfile="pristine/" + name, tofile="local/" + name))
    )
(OUTPUT_DIR / "impact-own-vendor-lines.json").write_text(json.dumps(out, indent=2) + "\n")
print(
    "Mapped6 production files against upstream; raw candidate lines",
    sum(len(v["raw_added_or_modified_lines"]) for v in out),
)
