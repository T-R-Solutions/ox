"""Verify the authorized crates.io archive against pinned official metadata."""

import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath
import tarfile
import tomllib

ROOT = Path(__file__).resolve().parent
PACKAGE = "iced_tiny_skia"
VERSION = "0.14.0"
PREFIX = f"{PACKAGE}-{VERSION}"


def verify(archive_path):
    commit = json.loads((ROOT / "upstream-commit.json").read_bytes())
    tree = json.loads((ROOT / "upstream-tree-object.json").read_bytes())
    assert not tree["truncated"] and tree["sha"] == commit["tree"]["sha"]
    blobs = {entry["path"]: entry["sha"] for entry in tree["tree"] if entry["type"] == "blob"}

    def verify_blob(path, data):
        blob = b"blob %d\x00" % len(data) + data
        digest = hashlib.sha1(blob).hexdigest()
        assert digest == blobs[path], path
        return {
            "upstream_path": path,
            "git_blob_sha1": digest,
            "sha256": hashlib.sha256(data).hexdigest(),
            "bytes": len(data),
        }

    index = (ROOT / "registry-index.jsonl").read_bytes().splitlines()
    entry, = [row for row in map(json.loads, index) if (row["name"], row["vers"]) == (PACKAGE, VERSION)]
    assert not entry["yanked"] and hashlib.sha256(archive_path.read_bytes()).hexdigest() == entry["cksum"]
    checks = []
    with tarfile.open(archive_path, "r:gz") as bundle:
        members = bundle.getmembers()
        paths = [PurePosixPath(member.name) for member in members]
        assert len(paths) == len(set(paths)) == 15
        for member, path in zip(members, paths, strict=True):
            assert member.isfile() and not path.is_absolute() and ".." not in path.parts
            assert path.parts[0] == PREFIX
            name = path.relative_to(PREFIX).as_posix()
            if name.startswith("src/") or name == "Cargo.toml.orig":
                upstream = "Cargo.toml" if name == "Cargo.toml.orig" else name
                checks.append(verify_blob(f"tiny_skia/{upstream}", bundle.extractfile(member).read()))
        vcs = json.load(bundle.extractfile(f"{PREFIX}/.cargo_vcs_info.json"))
        assert vcs["git"]["sha1"] == commit["sha"] and vcs["path_in_vcs"] == "tiny_skia"
        original = tomllib.loads(bundle.extractfile(f"{PREFIX}/Cargo.toml.orig").read().decode())
        normalized = tomllib.loads(bundle.extractfile(f"{PREFIX}/Cargo.toml").read().decode())

    manifest = (ROOT / "upstream-workspace.toml").read_bytes()
    assert normalized["package"]["license"] == "MIT" and original["package"]["license"]["workspace"]
    assert tomllib.loads(manifest.decode())["workspace"]["package"]["license"] == "MIT"
    checks.append(verify_blob("Cargo.toml", manifest))
    checks.append(verify_blob("LICENSE", (ROOT / "upstream-LICENSE").read_bytes()))
    return {
        "archive_sha256": entry["cksum"], "commit": commit["sha"], "tree": tree["sha"],
        "untruncated_tree_entries": len(tree["tree"]), "checked_blobs": checks,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    print(json.dumps(verify(parser.parse_args().archive), indent=2))
