"""Prepare the neutral readonly transport of selected finalize definitions."""

import argparse
import hashlib
import json
import tempfile
from pathlib import Path

from method import selected_source

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
CURRENT = ROOT / "sdd/tasks/FECHAMENTO-F0-20261201/r3/candidate/finalize.py"
ORIGINAL = HERE / "originals/finalize.py.txt"
STAGING = ROOT / ".local/tasks/VARREDURA-20261204/recovery-r4"


def write(path, data):
    with path.open("xb") as target:
        target.write(data)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--directory", type=Path, default=STAGING)
    args = parser.parse_args()
    output = Path(tempfile.mkdtemp(prefix="readonly-finalize-r10-", dir=args.directory))
    files = []
    for name, path in (("current_producer", CURRENT), ("preceding_producer", ORIGINAL)):
        copied = output / (name + ".py")
        material = selected_source(path).encode("utf-8")
        write(copied, material)
        files.append({
            "path": copied.name,
            "source": path.relative_to(ROOT).as_posix(),
            "source_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
            "sha256": hashlib.sha256(material).hexdigest(),
            "bytes": len(material),
            "material": "Selected AST definitions and literal suffix bindings only, with fixed imports. No startup or external path assignment.",
        })
    model = (HERE / "readonly_model.py").read_bytes()
    write(output / "readonly_model.py", model)
    files.append({
        "path": "readonly_model.py",
        "source": (HERE / "readonly_model.py").relative_to(ROOT).as_posix(),
        "source_sha256": hashlib.sha256(model).hexdigest(),
        "sha256": hashlib.sha256(model).hexdigest(),
        "bytes": len(model),
        "material": "Control adapter uses Path methods with synthetic values; the current producer's data phase is a stub.",
    })
    details = {
        "files": files,
        "limits": "File reservation, ordering, handles and entry into the data phase are modeled. The producer is never started with real historical paths, and the model does not claim durable or transactional publication.",
    }
    write(output / "manifest.json", (json.dumps(details, indent=2) + "\n").encode())
    print(output)


if __name__ == "__main__":
    main()
