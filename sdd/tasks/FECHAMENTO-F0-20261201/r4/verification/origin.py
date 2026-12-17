"""Recompute origin bindings from named archived official responses and archive."""

import hashlib
import json
import tarfile
import tomllib
from pathlib import Path

HERE = Path(__file__).resolve().parent
ORIGIN = HERE.parents[1] / "r3" / "origin"
ARCHIVE = Path("/tmp/ox-f0-r3-origin-iN6qcGOQ/iced_tiny_skia-0.14.0.crate")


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


def git_blob(raw):
    return hashlib.sha1(
        b"blob " + str(len(raw)).encode() + b"\0" + raw, usedforsecurity=False
    ).hexdigest()


def main():
    (publication,) = [
        json.loads(line)
        for line in (ORIGIN / "registry-index.jsonl").read_text().splitlines()
        if json.loads(line)["vers"] == "0.14.0"
    ]
    if not (publication["name"] == "iced_tiny_skia" and (not publication["yanked"])):
        raise AssertionError
    if not (hashlib.sha256(ARCHIVE.read_bytes()).hexdigest() == publication["cksum"]):
        raise AssertionError
    bindings = preserved_origin_json(ORIGIN, "upstream-bindings.json")
    tree = preserved_origin_json(ORIGIN, "upstream-tree-object.json")
    commit = preserved_origin_json(ORIGIN, "upstream-commit.json")
    if not (not tree["truncated"] and tree["sha"] == commit["tree"]["sha"]):
        raise AssertionError
    entries = {row["path"]: row for row in tree["tree"]}
    with tarfile.open(ARCHIVE) as tf:
        members = tf.getmembers()
        if not (len(members) == 15):
            raise AssertionError
        if not (
            all(
                m.isfile()
                and m.name.startswith("iced_tiny_skia-0.14.0/")
                and (".." not in Path(m.name).parts)
                for m in members
            )
        ):
            raise AssertionError
        files = {m.name.split("/", 1)[1]: tf.extractfile(m).read() for m in members}
    vcs = json.loads(files[".cargo_vcs_info.json"])
    if not (vcs["git"]["sha1"] == commit["sha"] == "3997291f318a8bc06fa522f5579836fb3feb94df"):
        raise AssertionError
    if not (vcs["path_in_vcs"] == "tiny_skia"):
        raise AssertionError
    checked = []
    for path, raw in files.items():
        if path.startswith("src/") or path == "Cargo.toml.orig":
            upstream = "tiny_skia/" + ("Cargo.toml" if path == "Cargo.toml.orig" else path)
            verify_preserved_blob(bindings, upstream, raw)
            if not (
                git_blob(raw) == entries[upstream]["sha"] and len(raw) == entries[upstream]["size"]
            ):
                raise AssertionError
            checked.append(upstream)
    original = tomllib.loads(files["Cargo.toml.orig"].decode())
    normalized = tomllib.loads(files["Cargo.toml"].decode())
    if not (original["package"]["license"] == {"workspace": True}):
        raise AssertionError
    if not (normalized["package"]["license"] == "MIT"):
        raise AssertionError
    if not (normalized["features"] == publication["features"]):
        raise AssertionError
    if not (len(normalized["dependencies"]) == len(publication["deps"]) == 10):
        raise AssertionError
    for dep in publication["deps"]:
        actual = normalized["dependencies"][dep["name"]]
        if not (dep["req"] == "^" + actual["version"]):
            raise AssertionError
        if not (dep["features"] == actual.get("features", [])):
            raise AssertionError
        if not (dep["optional"] == actual.get("optional", False)):
            raise AssertionError
        if not (dep["default_features"] == actual.get("default-features", True)):
            raise AssertionError
    workspace = (ORIGIN / "upstream-workspace.toml").read_bytes()
    notice = (ORIGIN / "upstream-LICENSE").read_bytes()
    verify_preserved_blob(bindings, "Cargo.toml", workspace)
    verify_preserved_blob(bindings, "LICENSE", notice)
    if not (git_blob(workspace) == entries["Cargo.toml"]["sha"]):
        raise AssertionError
    if not (git_blob(notice) == entries["LICENSE"]["sha"]):
        raise AssertionError
    if not (tomllib.loads(workspace.decode())["workspace"]["package"]["license"] == "MIT"):
        raise AssertionError
    if b"Permission is hereby granted, free of charge" not in notice:
        raise AssertionError
    if b"shall be included in all" not in notice:
        raise AssertionError
    result = {
        "status": "ORIGIN_RECOMPOSED",
        "archive_members": len(files),
        "source_and_manifest_blobs_checked": checked,
        "publication_dependencies_checked": 10,
        "features_equal_publication": True,
        "notice_in_archive": "LICENSE" in files,
        "notice_attribution": "Exact upstream workspace license inheritance and LICENSE blob",
        "method": "Archive checksum against official index; raw source Git blobs and normalized manifest against official responses. No producer verifier imported.",
        "limits": "Archived responses only; no signature verification or fresh network. Full tree reconstruction was inspected from r3, not rerun here. Candidate patch/runtime/graph require separate observation.",
    }
    (HERE / "origin-independent.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
