"""Independent offline origin check; no producer verifier or bindings as oracle."""
import hashlib
import json
from pathlib import Path, PurePosixPath
import sys
import tarfile
import tomllib


def object_id(kind, payload):
    return hashlib.sha1(f"{kind} {len(payload)}\0".encode() + payload).hexdigest()


def observe(root):
    archive = root / "iced_tiny_skia-0.14.0.crate"
    index = [json.loads(line) for line in (root / "registry-index.jsonl").read_text().splitlines()]
    rows = [row for row in index if row["vers"] == "0.14.0"]
    assert len(rows) == 1
    publication = rows[0]
    checksum = hashlib.sha256(archive.read_bytes()).hexdigest()
    assert checksum == publication["cksum"]
    assert publication["name"] == "iced_tiny_skia" and not publication["yanked"]
    commit = json.loads((root / "upstream-commit.json").read_text())
    tree = json.loads((root / "upstream-tree-object.json").read_text())
    assert not tree["truncated"]
    entries = {entry["path"]: entry for entry in tree["tree"]}
    assert len(entries) == len(tree["tree"])
    # Recompose every tree object bottom-up. This checks the tree representation,
    # rather than trusting its asserted root SHA or merely checking selected blobs.
    directories = [""] + [path for path, entry in entries.items() if entry["type"] == "tree"]
    reconstructed = {}
    for directory in sorted(directories, key=lambda path: len(PurePosixPath(path).parts), reverse=True):
        children = [(path.rsplit("/", 1)[-1], entry) for path, entry in entries.items()
                    if str(PurePosixPath(path).parent) == (directory or ".")]
        children.sort(key=lambda item: (item[0] + ("/" if item[1]["type"] == "tree" else "")).encode())
        payload = b""
        for name, entry in children:
            if entry["type"] == "tree":
                assert reconstructed[entry["path"]] == entry["sha"]
            mode = entry["mode"].lstrip("0")
            payload += mode.encode() + b" " + name.encode() + b"\0" + bytes.fromhex(entry["sha"])
        reconstructed[directory] = object_id("tree", payload)
    assert reconstructed[""] == tree["sha"] == commit["tree"]["sha"]
    checked = []

    def check_blob(path, data):
        entry = entries[path]
        assert entry["type"] == "blob"
        assert len(data) == entry["size"]
        assert object_id("blob", data) == entry["sha"]
        checked.append(path)

    with tarfile.open(archive, "r:gz") as package:
        members = package.getmembers()
        assert len(members) == 15 and all(member.isfile() for member in members)
        assert all(member.name.startswith("iced_tiny_skia-0.14.0/") and ".." not in PurePosixPath(member.name).parts
                   for member in members)
        contents = {member.name.removeprefix("iced_tiny_skia-0.14.0/"): package.extractfile(member).read()
                    for member in members}
        vcs = json.loads(contents[".cargo_vcs_info.json"])
        assert vcs["git"]["sha1"] == commit["sha"] == "3997291f318a8bc06fa522f5579836fb3feb94df"
        assert vcs["path_in_vcs"] == "tiny_skia"
        for name, data in contents.items():
            if name.startswith("src/"):
                check_blob("tiny_skia/" + name, data)
        check_blob("tiny_skia/Cargo.toml", contents["Cargo.toml.orig"])
        normalized = tomllib.loads(contents["Cargo.toml"].decode())
        original = tomllib.loads(contents["Cargo.toml.orig"].decode())
        assert original["package"]["license"] == {"workspace": True}
        assert normalized["package"]["license"] == "MIT"
        assert normalized["package"]["version"] == publication["vers"]
        assert normalized["features"] == publication["features"]
        assert len(normalized["dependencies"]) == len(publication["deps"]) == 10
        for dependency in publication["deps"]:
            actual = normalized["dependencies"][dependency["name"]]
            assert dependency["req"] == "^" + actual["version"]
            assert actual.get("features", []) == dependency["features"]
            assert actual.get("optional", False) == dependency["optional"]
            assert actual.get("default-features", True) == dependency["default_features"]
        assert "LICENSE" not in contents
    workspace_bytes = (root / "upstream-workspace.toml").read_bytes()
    license_bytes = (root / "upstream-LICENSE").read_bytes()
    check_blob("Cargo.toml", workspace_bytes)
    check_blob("LICENSE", license_bytes)
    workspace = tomllib.loads(workspace_bytes.decode())
    assert workspace["workspace"]["package"]["license"] == "MIT"
    assert workspace["workspace"]["package"]["version"] == "0.14.0"
    assert license_bytes.startswith(b"Copyright 2019")
    assert b"Permission is hereby granted, free of charge" in license_bytes
    assert b"shall be included in all" in license_bytes
    return {"status": "PASS", "source_directory": str(root), "archive_index_match": True,
            "archive_members": len(members), "publication": publication["pubtime"],
            "tree_entries_recomposed": len(entries), "tree_objects_recomposed": len(directories),
            "source_blobs_recomputed": checked, "normalized_dependencies_index_match": 10,
            "features_index_match": True, "license_in_archive": False,
            "license_binding": "exact upstream root LICENSE via original manifest workspace inheritance",
            "limits": ["Archived official responses only; no fresh network acquisition or signature verification.",
                       "Commit ID compared with VCS metadata; signed commit object not reconstructed.",
                       "Origin does not qualify effective candidate graph, patch, behavior or promotion."]}


if __name__ == "__main__":
    print(json.dumps(observe(Path(sys.argv[1])), indent=2))
