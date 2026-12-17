"""Offline origin reobservation against preserved SHA-256-bound inputs.

The historical binding receipt is an explicit trust input; it is not an
independent oracle for a new upstream-origin acceptance.
"""

import hashlib
import json
import sys
import tarfile
import tomllib
from pathlib import Path, PurePosixPath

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


def object_id(kind, payload):
    return hashlib.sha1(
        f"{kind} {len(payload)}\0".encode() + payload, usedforsecurity=False
    ).hexdigest()


def observe(root):
    archive = root / "iced_tiny_skia-0.14.0.crate"
    index = [json.loads(line) for line in (root / "registry-index.jsonl").read_text().splitlines()]
    rows = [row for row in index if row["vers"] == "0.14.0"]
    if not (len(rows) == 1):
        raise AssertionError
    publication = rows[0]
    checksum = hashlib.sha256(archive.read_bytes()).hexdigest()
    if not (checksum == publication["cksum"]):
        raise AssertionError
    if not (publication["name"] == "iced_tiny_skia" and (not publication["yanked"])):
        raise AssertionError
    bindings = preserved_origin_json(root, "upstream-bindings.json")
    commit = preserved_origin_json(root, "upstream-commit.json")
    tree = preserved_origin_json(root, "upstream-tree-object.json")
    if not (not tree["truncated"]):
        raise AssertionError
    entries = {entry["path"]: entry for entry in tree["tree"]}
    if not (len(entries) == len(tree["tree"])):
        raise AssertionError
    # Recompose every tree object bottom-up. This checks the tree representation,
    # rather than trusting its asserted root SHA or merely checking selected blobs.
    directories = [""] + [path for path, entry in entries.items() if entry["type"] == "tree"]
    reconstructed = {}
    for directory in sorted(
        directories, key=lambda path: len(PurePosixPath(path).parts), reverse=True
    ):
        children = [
            (path.rsplit("/", 1)[-1], entry)
            for path, entry in entries.items()
            if str(PurePosixPath(path).parent) == (directory or ".")
        ]
        children.sort(
            key=lambda item: (item[0] + ("/" if item[1]["type"] == "tree" else "")).encode()
        )
        payload = b""
        for name, entry in children:
            if entry["type"] == "tree":
                if not (reconstructed[entry["path"]] == entry["sha"]):
                    raise AssertionError
            mode = entry["mode"].lstrip("0")
            payload += mode.encode() + b" " + name.encode() + b"\0" + bytes.fromhex(entry["sha"])
        reconstructed[directory] = object_id("tree", payload)
    if not (reconstructed[""] == tree["sha"] == commit["tree"]["sha"]):
        raise AssertionError
    checked = []

    def check_blob(path, data):
        verify_preserved_blob(bindings, path, data)
        entry = entries[path]
        if not (entry["type"] == "blob"):
            raise AssertionError
        if not (len(data) == entry["size"]):
            raise AssertionError
        if not (object_id("blob", data) == entry["sha"]):
            raise AssertionError
        checked.append(path)

    with tarfile.open(archive, "r:gz") as package:
        members = package.getmembers()
        if not (len(members) == 15 and all(member.isfile() for member in members)):
            raise AssertionError
        if not (
            all(
                member.name.startswith("iced_tiny_skia-0.14.0/")
                and ".." not in PurePosixPath(member.name).parts
                for member in members
            )
        ):
            raise AssertionError
        contents = {
            member.name.removeprefix("iced_tiny_skia-0.14.0/"): package.extractfile(member).read()
            for member in members
        }
        vcs = json.loads(contents[".cargo_vcs_info.json"])
        if not (vcs["git"]["sha1"] == commit["sha"] == "3997291f318a8bc06fa522f5579836fb3feb94df"):
            raise AssertionError
        if not (vcs["path_in_vcs"] == "tiny_skia"):
            raise AssertionError
        for name, data in contents.items():
            if name.startswith("src/"):
                check_blob("tiny_skia/" + name, data)
        check_blob("tiny_skia/Cargo.toml", contents["Cargo.toml.orig"])
        normalized = tomllib.loads(contents["Cargo.toml"].decode())
        original = tomllib.loads(contents["Cargo.toml.orig"].decode())
        if not (original["package"]["license"] == {"workspace": True}):
            raise AssertionError
        if not (normalized["package"]["license"] == "MIT"):
            raise AssertionError
        if not (normalized["package"]["version"] == publication["vers"]):
            raise AssertionError
        if not (normalized["features"] == publication["features"]):
            raise AssertionError
        if not (len(normalized["dependencies"]) == len(publication["deps"]) == 10):
            raise AssertionError
        for dependency in publication["deps"]:
            actual = normalized["dependencies"][dependency["name"]]
            if not (dependency["req"] == "^" + actual["version"]):
                raise AssertionError
            if not (actual.get("features", []) == dependency["features"]):
                raise AssertionError
            if not (actual.get("optional", False) == dependency["optional"]):
                raise AssertionError
            if not (actual.get("default-features", True) == dependency["default_features"]):
                raise AssertionError
        if not ("LICENSE" not in contents):
            raise AssertionError
    workspace_bytes = (root / "upstream-workspace.toml").read_bytes()
    license_bytes = (root / "upstream-LICENSE").read_bytes()
    check_blob("Cargo.toml", workspace_bytes)
    check_blob("LICENSE", license_bytes)
    workspace = tomllib.loads(workspace_bytes.decode())
    if not (workspace["workspace"]["package"]["license"] == "MIT"):
        raise AssertionError
    if not (workspace["workspace"]["package"]["version"] == "0.14.0"):
        raise AssertionError
    if not (license_bytes.startswith(b"Copyright 2019")):
        raise AssertionError
    if b"Permission is hereby granted, free of charge" not in license_bytes:
        raise AssertionError
    if b"shall be included in all" not in license_bytes:
        raise AssertionError
    return {
        "status": "PASS",
        "source_directory": str(root),
        "archive_index_match": True,
        "archive_members": len(members),
        "publication": publication["pubtime"],
        "tree_entries_recomposed": len(entries),
        "tree_objects_recomposed": len(directories),
        "source_blobs_recomputed": checked,
        "normalized_dependencies_index_match": 10,
        "features_index_match": True,
        "license_in_archive": False,
        "license_binding": "exact upstream root LICENSE via original manifest workspace inheritance",
        "limits": [
            "Archived official responses only; no fresh network acquisition or signature verification.",
            "Commit ID compared with VCS metadata; signed commit object not reconstructed.",
            "Origin does not qualify effective candidate graph, patch, behavior or promotion.",
        ],
    }


if __name__ == "__main__":
    print(json.dumps(observe(Path(sys.argv[1])), indent=2))
