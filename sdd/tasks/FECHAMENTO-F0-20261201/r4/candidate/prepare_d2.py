#!/usr/bin/env python3
import hashlib
import json
import tarfile
from pathlib import Path

OUT = Path(__file__).resolve().parent
D = Path("/tmp/ox-f0-r4-candidate-D")
D2 = Path("/tmp/ox-f0-r4-candidate-D2")


def sha(b):
    return hashlib.sha256(b).hexdigest()


D2.mkdir(exist_ok=False)
manifest = json.loads((OUT / "pre-build-inputs.json").read_text())
copied = {}
for name, h in manifest.items():
    p = Path(name)
    if not (p.is_relative_to(D) and (not p.is_symlink())):
        raise AssertionError
    b = p.read_bytes()
    if not (sha(b) == h):
        raise AssertionError
    dest = D2 / p.relative_to(D)
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(b)
    if not (sha(dest.read_bytes()) == h == sha(p.read_bytes())):
        raise AssertionError
    copied[str(p)] = {"destination": str(dest), "sha256": h}
# Preserve untouched pristine module bytes; D rustfmt recursed into children.
with tarfile.open("/tmp/ox-f0-r3-origin-iN6qcGOQ/iced_tiny_skia-0.14.0.crate", "r:gz") as a:
    for n in [
        "src/geometry.rs",
        "src/raster.rs",
        "src/text.rs",
        "src/vector.rs",
        "src/window/compositor.rs",
    ]:
        (D2 / "iced_tiny_skia-0.14.0" / n).write_bytes(
            a.extractfile("iced_tiny_skia-0.14.0/" + n).read()
        )
(OUT / "D2-location.json").write_text(
    json.dumps(
        {
            "root": str(D2),
            "application": str(D2 / "application"),
            "renderer": str(D2 / "iced_tiny_skia-0.14.0"),
            "source": str(D),
            "copied_inputs": copied,
            "method": "exact pre-build D manifest; pre/copy/post hashes; restore five formatting-only modules to pristine archive bytes",
        },
        indent=2,
    )
    + "\n"
)
s = (
    (OUT / "run.py")
    .read_text()
    .replace("ROOT=Path('/tmp/ox-f0-r4-candidate-D')", "ROOT=Path('/tmp/ox-f0-r4-candidate-D2')")
    .replace("def run(label,cmd,extra={}):", "def run(label,cmd,extra={}):\n    label='D2-'+label")
    .replace("OUT/'native-compile.log'", "OUT/'D2-native-compile.log'")
    .replace("variant='D'", "variant='D2'")
    .replace("save('D-artifact.json',d)", "save('D2-artifact.json',d)")
)
(OUT / "run_d2.py").write_text(s)
print(D2)
