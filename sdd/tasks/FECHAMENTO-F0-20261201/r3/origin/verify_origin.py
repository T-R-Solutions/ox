"""Verify the authorized crates.io archive against pinned official metadata."""

import argparse
import hashlib
import json
import tarfile
import tomllib
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parent
PACKAGE = "iced_tiny_skia"
VERSION = "0.14.0"
PREFIX = f"{PACKAGE}-{VERSION}"


PRESERVED_ORIGIN_SHA256 = {
    "upstream-bindings.json": "733399c29b0d84c5c86d7c5d75e6c944166085f1aef6edb9041ce2ff389e217b",
    "upstream-commit.json": "97c4bbd859403fd3938788e5b6901b30e4d89180e5cce45475729a4d874b993d",
    "upstream-tree-object.json": "bced492cdb53b5bea69521e77d3fa23d29707562157b5139778ff3389d1b442d",
}


def preserved_origin_json(root, name):
    """Read the existing I-73/I-76/I-77 bytes, never regenerate trust inputs."""
    path = root / name
    if any(part.is_symlink() for part in (path, *path.parents)):
        raise ValueError("Origin input has a symlink component")
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != PRESERVED_ORIGIN_SHA256[name]:
        raise ValueError("Origin input differs from its preserved SHA-256 input")
    return json.loads(raw)


def verify_preserved_blob(bindings, path, raw):
    entries = [row for row in bindings["checked_blobs"] if row["upstream_path"] == path]
    if len(entries) != 1:
        raise ValueError("Object must have exactly one preserved SHA-256 binding")
    expected = entries[0]
    if expected["bytes"] != len(raw) or expected["sha256"] != hashlib.sha256(raw).hexdigest():
        raise ValueError("Object differs from its preserved SHA-256 binding")


def verify(archive_path):
    bindings = preserved_origin_json(ROOT, "upstream-bindings.json")
    commit = preserved_origin_json(ROOT, "upstream-commit.json")
    tree = preserved_origin_json(ROOT, "upstream-tree-object.json")
    if not (not tree["truncated"] and tree["sha"] == commit["tree"]["sha"]):
        raise AssertionError
    blobs = {entry["path"]: entry["sha"] for entry in tree["tree"] if entry["type"] == "blob"}

    def verify_blob(path, data):
        verify_preserved_blob(bindings, path, data)
        blob = b"blob %d\x00" % len(data) + data
        digest = hashlib.sha1(blob, usedforsecurity=False).hexdigest()
        if not (digest == blobs[path]):
            raise AssertionError(path)
        return {
            "upstream_path": path,
            "git_blob_sha1": digest,
            "sha256": hashlib.sha256(data).hexdigest(),
            "bytes": len(data),
        }

    index = (ROOT / "registry-index.jsonl").read_bytes().splitlines()
    (entry,) = [
        row for row in map(json.loads, index) if (row["name"], row["vers"]) == (PACKAGE, VERSION)
    ]
    if not (
        not entry["yanked"]
        and hashlib.sha256(archive_path.read_bytes()).hexdigest() == entry["cksum"]
    ):
        raise AssertionError
    checks = []
    with tarfile.open(archive_path, "r:gz") as bundle:
        members = bundle.getmembers()
        paths = [PurePosixPath(member.name) for member in members]
        if not (len(paths) == len(set(paths)) == 15):
            raise AssertionError
        for member, path in zip(members, paths, strict=True):
            if not (member.isfile() and (not path.is_absolute()) and (".." not in path.parts)):
                raise AssertionError
            if not (path.parts[0] == PREFIX):
                raise AssertionError
            name = path.relative_to(PREFIX).as_posix()
            if name.startswith("src/") or name == "Cargo.toml.orig":
                upstream = "Cargo.toml" if name == "Cargo.toml.orig" else name
                checks.append(
                    verify_blob(f"tiny_skia/{upstream}", bundle.extractfile(member).read())
                )
        vcs = json.load(bundle.extractfile(f"{PREFIX}/.cargo_vcs_info.json"))
        if not (vcs["git"]["sha1"] == commit["sha"] and vcs["path_in_vcs"] == "tiny_skia"):
            raise AssertionError
        original = tomllib.loads(bundle.extractfile(f"{PREFIX}/Cargo.toml.orig").read().decode())
        normalized = tomllib.loads(bundle.extractfile(f"{PREFIX}/Cargo.toml").read().decode())

    manifest = (ROOT / "upstream-workspace.toml").read_bytes()
    if not (
        normalized["package"]["license"] == "MIT" and original["package"]["license"]["workspace"]
    ):
        raise AssertionError
    if not (tomllib.loads(manifest.decode())["workspace"]["package"]["license"] == "MIT"):
        raise AssertionError
    checks.append(verify_blob("Cargo.toml", manifest))
    checks.append(verify_blob("LICENSE", (ROOT / "upstream-LICENSE").read_bytes()))
    return {
        "archive_sha256": entry["cksum"],
        "commit": commit["sha"],
        "tree": tree["sha"],
        "untruncated_tree_entries": len(tree["tree"]),
        "checked_blobs": checks,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    print(json.dumps(verify(parser.parse_args().archive), indent=2))
