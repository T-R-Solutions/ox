"""Check exactly the named implementation delivery files, no discovery."""

import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
IMPL = HERE.parent / "implementation"
REPO = HERE.parents[4]


def main():
    manifest = json.loads((IMPL / "D14-delivery.json").read_bytes())
    if not (len(manifest["files"]) == 69):
        raise AssertionError
    for row in manifest["files"]:
        path = Path(row["path"])
        path = path if path.is_absolute() else REPO / path
        if not (path.is_relative_to(IMPL) and ".." not in path.relative_to(IMPL).parts):
            raise AssertionError
        if not (all(not p.is_symlink() for p in [path, *path.parents])):
            raise AssertionError
        raw = path.read_bytes()
        if not (len(raw) == row["bytes"] and hashlib.sha256(raw).hexdigest() == row["sha256"]):
            raise AssertionError
    result = {
        "status": "DELIVERY_BYTES_CURRENT",
        "files_checked": len(manifest["files"]),
        "method": "Check every explicitly listed implementation delivery file against retained bytes, size and digest after scope and symlink preflight.",
        "limits": "Bytes only. Source reconstruction/replay and measured results checked independently by other methods; this check does not prove build reproducibility or behavioral completeness.",
    }
    (HERE / "D14-delivery-independent.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
