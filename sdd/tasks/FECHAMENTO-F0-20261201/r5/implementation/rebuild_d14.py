"""Reconstruct final D14 sources in a fresh nominal root, without build/download."""
from pathlib import Path
import hashlib
import json
import sys

OUT = Path(__file__).resolve().parent
BASE = Path('/tmp/ox-f0-r5-candidate-D13')
ORIGINAL = Path('/tmp/ox-f0-r5-candidate-D14')
ROOT = Path(sys.argv[1])
assert ROOT.is_absolute() and ROOT != ORIGINAL and ROOT.parent == Path('/tmp')
sha = lambda b: hashlib.sha256(b).hexdigest()
inputs = json.loads((OUT / 'D13-pre-build-inputs.json').read_text())
expected = json.loads((OUT / 'D14-pre-build-inputs.json').read_text())
assert len(inputs) == len(expected) == 389
for name, digest in inputs.items():
    path = Path(name)
    assert path.is_relative_to(BASE) and all(not p.is_symlink() for p in [path, *path.parents])
    assert sha(path.read_bytes()) == digest
ROOT.mkdir(exist_ok=False)
for name, digest in inputs.items():
    path = Path(name)
    data = path.read_bytes()
    assert sha(data) == digest
    dst = ROOT / path.relative_to(BASE)
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_bytes(data)
    assert sha(path.read_bytes()) == digest
for filename, rel in [('D14-final-engine.rs', 'iced_tiny_skia-0.14.0/src/engine.rs'), ('D14-final-f0_repaint.rs', 'iced_tiny_skia-0.14.0/src/f0_repaint.rs')]:
    data = (OUT / filename).read_bytes()
    assert sha(data) == expected[str(ORIGINAL / rel)]
    (ROOT / rel).write_bytes(data)
for name, digest in expected.items():
    assert sha((ROOT / Path(name).relative_to(ORIGINAL)).read_bytes()) == digest
print('Final D14 reconstructed:389 exact relative input hashes; no build or artifact claim')
