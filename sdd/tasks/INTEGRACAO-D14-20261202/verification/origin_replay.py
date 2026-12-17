"""Check recovered source against named retained official origin responses only."""

import hashlib
import json
import tomllib
from pathlib import Path

ROOT = Path("/home/rodrigo/Projetos/ox")
ORIGIN = ROOT / "sdd/tasks/FECHAMENTO-F0-20261201/r3/origin"
RECOVERED = Path("/tmp/oxd14-v-pristine")
OUT = ROOT / "sdd/tasks/INTEGRACAO-D14-20261202/verification/origin-independent.json"


def read(path):
    if not (path.is_file() and path.resolve(strict=True) == path):
        raise AssertionError(path)
    return path.read_bytes()


def main():
    commit = json.loads(read(ORIGIN / "upstream-commit.json"))
    tree = json.loads(read(ORIGIN / "upstream-tree-object.json"))
    binding = json.loads(read(ORIGIN / "upstream-bindings.json"))
    if not (commit["sha"] == binding["commit"]):
        raise AssertionError
    if not (tree["sha"] == commit["tree"]["sha"] == binding["tree"]):
        raise AssertionError
    if tree["truncated"] is not False:
        raise AssertionError
    if not (len(tree["tree"]) == binding["untruncated_tree_entries"]):
        raise AssertionError
    rows = []
    for item in binding["checked_blobs"]:
        name = item["upstream_path"]
        if name == "Cargo.toml":
            path = ORIGIN / "upstream-workspace.toml"
        elif name == "LICENSE":
            path = RECOVERED / "LICENSE"
        else:
            if not (name.startswith("tiny_skia/")):
                raise AssertionError
            tail = name.removeprefix("tiny_skia/")
            if not (tail == "Cargo.toml" or tail.startswith("src/")):
                raise AssertionError
            path = RECOVERED / ("Cargo.toml.orig" if tail == "Cargo.toml" else tail)
        data = read(path)
        entries = [entry for entry in tree["tree"] if entry["path"] == name]
        (entry,) = entries
        if not (entry["type"] == "blob" and entry["mode"] == "100644"):
            raise AssertionError
        if not (entry["sha"] == item["git_blob_sha1"]):
            raise AssertionError
        # Match the Git object ID; the SHA-256 binding below independently verifies bytes.
        if not (
            hashlib.sha1(b"blob %d\0" % len(data) + data, usedforsecurity=False).hexdigest()
            == entry["sha"]
        ):
            raise AssertionError
        if not (len(data) == item["bytes"]):
            raise AssertionError
        if not (hashlib.sha256(data).hexdigest() == item["sha256"]):
            raise AssertionError
        rows.append({"upstream_path": name, "bytes": len(data), "matches_official_tree": True})
    index = [json.loads(line) for line in read(ORIGIN / "registry-index.jsonl").splitlines()]
    (published,) = [
        row for row in index if row["name"] == "iced_tiny_skia" and row["vers"] == "0.14.0"
    ]
    if not (published["cksum"] == binding["archive_sha256"] and published["yanked"] is False):
        raise AssertionError
    original = tomllib.loads(read(RECOVERED / "Cargo.toml.orig").decode())
    normalized = tomllib.loads(read(RECOVERED / "Cargo.toml").decode())
    workspace = tomllib.loads(read(ORIGIN / "upstream-workspace.toml").decode())
    if original["package"]["license"]["workspace"] is not True:
        raise AssertionError
    if not (
        workspace["workspace"]["package"]["license"] == normalized["package"]["license"] == "MIT"
    ):
        raise AssertionError
    vcs = json.loads(read(RECOVERED / ".cargo_vcs_info.json"))
    if not (vcs["git"]["sha1"] == commit["sha"] and vcs["path_in_vcs"] == "tiny_skia"):
        raise AssertionError
    result = {
        "status": "RECOVERED_SOURCE_MATCHES_RETAINED_OFFICIAL_TREE",
        "blob_checks": rows,
        "notice_and_license_inheritance_verified": True,
        "published_index_entry_not_yanked": True,
        "method": "Independently derive Git blob IDs from recovered bytes and compare directly to retained untruncated official tree response, not just the binding summary; inspect VCS, manifests and exact LICENSE.",
        "limits": [
            "No network acquisition or signature verification repeated.",
            "The publication archive container is absent; its checksum is matched between retained index and prior binding, not remeasured.",
            "Cargo.lock and normalized manifest are publication inputs reconstructed against historical publication bindings; upstream source blobs and LICENSE are checked against official tree objects.",
        ],
    }
    OUT.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
