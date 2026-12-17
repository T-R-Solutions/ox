import hashlib
import json
import re
import tarfile
from pathlib import Path

OUT = Path(__file__).resolve().parent
BASE = Path("/tmp/ox-f0-r4-candidate-D10")
ROOT = Path("/tmp/ox-f0-r4-candidate-D11")
ROOT.mkdir(exist_ok=False)
(OUT / "D11-location.json").write_text(
    json.dumps(
        {
            "root": str(ROOT),
            "base": str(BASE),
            "scope": "T24 future Source clear output-span pruning after unchanged AA coverage, original 16-lane origins; local same-version tiny-skia source",
        },
        indent=2,
    )
    + "\n"
)
d = json.loads((OUT / "D10-pre-build-inputs.json").read_text())
copied = {}
for p, h in d.items():
    src = Path(p)
    b = src.read_bytes()
    if not (hashlib.sha256(b).hexdigest() == h):
        raise AssertionError
    dst = ROOT / src.relative_to(BASE)
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_bytes(b)
    if not (hashlib.sha256(src.read_bytes()).hexdigest() == h):
        raise AssertionError
    copied[str(dst)] = h
origin = json.loads((OUT / "D5-tiny-skia-origin.json").read_text())
archive = Path(origin["pristine_archive"])
if not (hashlib.sha256(archive.read_bytes()).hexdigest() == origin["archive_sha256"]):
    raise AssertionError
with tarfile.open(archive) as tf:
    for m in tf.getmembers():
        if not (m.name.startswith("tiny-skia-0.11.4/") and ".." not in Path(m.name).parts):
            raise AssertionError
        if m.isdir():
            continue
        if not (m.isfile()):
            raise AssertionError
        b = tf.extractfile(m).read()
        p = ROOT / m.name
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(b)
        copied[str(p)] = hashlib.sha256(b).hexdigest()
(OUT / "D11-source-copy.json").write_text(json.dumps(copied, indent=2) + "\n")
p = ROOT / "application/Cargo.toml"
p.write_text(p.read_text() + '\ntiny-skia = { path = "../tiny-skia-0.11.4" }\n')
p = ROOT / "application/Cargo.lock"
s = p.read_text()
s, n = re.subn(
    r'(\[\[package\]\]\nname = "tiny-skia"\nversion = "0.11.4"\n)source = "[^\n]+"\nchecksum = "[^\n]+"\n',
    r"\1",
    s,
)
if not (n == 1):
    raise AssertionError
p.write_text(s)
s = (
    (OUT / "run_d10.py")
    .read_text()
    .replace("candidate-D10'", "candidate-D11'")
    .replace("label='D10-'", "label='D11-'")
    .replace("D10-native-compile", "D11-native-compile")
    .replace("D10-renderer-compile", "D11-renderer-compile")
    .replace("variant='D10'", "variant='D11'")
    .replace("D10-artifact.json", "D11-artifact.json")
    .replace("OUT/'D10-offscreen'", "OUT/'D11-offscreen'")
    .replace("OUT/'D10-independent-output'", "OUT/'D11-independent-output'")
)
(OUT / "run_d11.py").write_text(s)
print("D11copied", len(copied), "inputs")
