"""Build new bound projections without starting the historical runner."""

import hashlib
import json
from pathlib import Path

from method import extract

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parents[2] / "FECHAMENTO-F0-20261201/runner_backend.py"


def write(path, data):
    with path.open("xb") as stream:
        stream.write(data)


def prepare():
    pairs = {"current": SOURCE.read_bytes(), "preimage": (HERE / "backend.preimage.py.txt").read_bytes()}
    manifest = {}
    for name, raw in pairs.items():
        material = extract(raw).encode()
        write(HERE / (name + ".py.txt"), material)
        manifest[name] = {
            "source_sha256": hashlib.sha256(raw).hexdigest(),
            "projection_sha256": hashlib.sha256(material).hexdigest(),
        }
    write(HERE / "bindings.json", (json.dumps(manifest, indent=2) + "\n").encode())
    print(json.dumps(manifest))


if __name__ == "__main__":
    prepare()
