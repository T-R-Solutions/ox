"""Verify bytes of exact named archival manifests, without directory traversal."""

import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
RAW = Path("/tmp/ox-f0-r3-gui-bFCjJJtX")
ORIGIN = Path("/tmp/ox-f0-r3-origin-iN6qcGOQ")


def raw(path):
    if not (all(not item.is_symlink() for item in [path, *path.parents])):
        raise AssertionError
    if not (path.is_file()):
        raise AssertionError
    return path.read_bytes()


def observe(receipt):
    measurement_root = HERE.parent / "gui/measurements"
    measurement_manifest = json.loads(raw(measurement_root / "manifest.json"))
    for item in measurement_manifest:
        source = Path(item["path"])
        relative = Path(item["retained_as"])
        if not (
            source.is_relative_to(RAW)
            and (not relative.is_absolute())
            and (".." not in relative.parts)
        ):
            raise AssertionError
        first, second = raw(source), raw(measurement_root / relative)
        if not (first == second):
            raise AssertionError
        if not (
            len(second) == item["bytes"] and hashlib.sha256(second).hexdigest() == item["sha256"]
        ):
            raise AssertionError
    journeys_root = HERE.parent / "gui/journeys"
    journey_manifest = json.loads(raw(journeys_root / "manifest.json"))
    for item in journey_manifest:
        relative = Path(item["path"])
        if not (not relative.is_absolute() and ".." not in relative.parts):
            raise AssertionError
        first, second = raw(RAW / relative), raw(journeys_root / relative)
        if not (first == second):
            raise AssertionError
        if not (
            len(second) == item["bytes"] and hashlib.sha256(second).hexdigest() == item["sha256"]
        ):
            raise AssertionError
    for name in [
        "registry-index.jsonl",
        "upstream-LICENSE",
        "upstream-commit.json",
        "upstream-tree-object.json",
        "upstream-workspace.toml",
    ]:
        if not (raw(ORIGIN / name) == raw(HERE.parent / "origin" / name)):
            raise AssertionError
    result = {
        "status": "PASS_ARCHIVED_BYTES",
        "measurement_files": len(measurement_manifest),
        "journey_files": len(journey_manifest),
        "official_origin_responses": 5,
        "method": "Reopened each explicitly listed raw/archive pair, compared bytes, lengths and manifest hashes.",
        "limits": [
            "Manifest and byte validation does not reexecute collectors or their derived summarizers.",
            "Independent recomposition and actual test/Cargo replay are recorded separately.",
        ],
    }
    receipt.write(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result))


def main():
    # Reserve before opening any archival pair, including the manifests.
    with (HERE / "archives-independent.json").open("x") as receipt:
        observe(receipt)


if __name__ == "__main__":
    main()
