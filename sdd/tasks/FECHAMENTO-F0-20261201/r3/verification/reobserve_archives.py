"""Verify bytes of exact named archival manifests, without directory traversal."""
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
RAW = Path("/tmp/ox-f0-r3-gui-bFCjJJtX")
ORIGIN = Path("/tmp/ox-f0-r3-origin-iN6qcGOQ")


def raw(path):
    assert all(not item.is_symlink() for item in [path, *path.parents])
    assert path.is_file()
    return path.read_bytes()


def main():
    measurement_root = HERE.parent / "gui/measurements"
    measurement_manifest = json.loads(raw(measurement_root / "manifest.json"))
    for item in measurement_manifest:
        source = Path(item["path"])
        relative = Path(item["retained_as"])
        assert source.is_relative_to(RAW) and not relative.is_absolute() and ".." not in relative.parts
        first, second = raw(source), raw(measurement_root / relative)
        assert first == second
        assert len(second) == item["bytes"] and hashlib.sha256(second).hexdigest() == item["sha256"]
    journeys_root = HERE.parent / "gui/journeys"
    journey_manifest = json.loads(raw(journeys_root / "manifest.json"))
    for item in journey_manifest:
        relative = Path(item["path"])
        assert not relative.is_absolute() and ".." not in relative.parts
        first, second = raw(RAW / relative), raw(journeys_root / relative)
        assert first == second
        assert len(second) == item["bytes"] and hashlib.sha256(second).hexdigest() == item["sha256"]
    for name in ["registry-index.jsonl", "upstream-LICENSE", "upstream-commit.json", "upstream-tree-object.json", "upstream-workspace.toml"]:
        assert raw(ORIGIN / name) == raw(HERE.parent / "origin" / name)
    result = {"status": "PASS_ARCHIVED_BYTES", "measurement_files": len(measurement_manifest),
              "journey_files": len(journey_manifest), "official_origin_responses": 5,
              "method": "Reopened each explicitly listed raw/archive pair, compared bytes, lengths and manifest hashes.",
              "limits": ["Manifest and byte validation does not reexecute collectors or their derived summarizers.",
                         "Independent recomposition and actual test/Cargo replay are recorded separately."]}
    (HERE / "archives-independent.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result))


if __name__ == "__main__":
    main()
