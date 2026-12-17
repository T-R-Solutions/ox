import hashlib
import json
from pathlib import Path

OUT = Path(__file__).resolve().parent
BASE = Path("/tmp/ox-f0-r4-candidate-D11")
ROOT = Path("/tmp/ox-f0-r4-candidate-D12")
ROOT.mkdir(exist_ok=False)
(OUT / "D12-location.json").write_text(
    json.dumps(
        {
            "root": str(ROOT),
            "base": str(BASE),
            "scope": "combine D11 future output pruning, D5 conservative mask clip, D6 validated alpha-zero skip; same existing sources and profile",
        },
        indent=2,
    )
    + "\n"
)
d = json.loads((OUT / "D11-pre-build-inputs.json").read_text())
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
(OUT / "D12-source-copy.json").write_text(json.dumps(copied, indent=2) + "\n")
s = (
    (OUT / "run_d11.py")
    .read_text()
    .replace("candidate-D11'", "candidate-D12'")
    .replace("label='D11-'", "label='D12-'")
    .replace("D11-native-compile", "D12-native-compile")
    .replace("D11-renderer-compile", "D12-renderer-compile")
    .replace("variant='D11'", "variant='D12'")
    .replace("D11-artifact.json", "D12-artifact.json")
    .replace("OUT/'D11-offscreen'", "OUT/'D12-offscreen'")
    .replace("OUT/'D11-independent-output'", "OUT/'D12-independent-output'")
)
(OUT / "run_d12.py").write_text(s)
print("D12copied389")
