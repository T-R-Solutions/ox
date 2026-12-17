"""Recompute origin bindings from named archived official responses and archive."""
import hashlib
import json
from pathlib import Path
import tarfile
import tomllib

HERE = Path(__file__).resolve().parent
ORIGIN = HERE.parents[1] / "r3" / "origin"
ARCHIVE = Path("/tmp/ox-f0-r3-origin-iN6qcGOQ/iced_tiny_skia-0.14.0.crate")


def git_blob(raw):
    return hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()


def main():
    publication, = [json.loads(line) for line in (ORIGIN / "registry-index.jsonl").read_text().splitlines()
                    if json.loads(line)["vers"] == "0.14.0"]
    assert publication["name"] == "iced_tiny_skia" and not publication["yanked"]
    assert hashlib.sha256(ARCHIVE.read_bytes()).hexdigest() == publication["cksum"]
    tree = json.loads((ORIGIN / "upstream-tree-object.json").read_text())
    commit = json.loads((ORIGIN / "upstream-commit.json").read_text())
    assert not tree["truncated"] and tree["sha"] == commit["tree"]["sha"]
    entries = {row["path"]: row for row in tree["tree"]}
    with tarfile.open(ARCHIVE) as tf:
        members = tf.getmembers()
        assert len(members) == 15
        assert all(m.isfile() and m.name.startswith("iced_tiny_skia-0.14.0/")
                   and ".." not in Path(m.name).parts for m in members)
        files = {m.name.split("/", 1)[1]: tf.extractfile(m).read() for m in members}
    vcs = json.loads(files[".cargo_vcs_info.json"])
    assert vcs["git"]["sha1"] == commit["sha"] == "3997291f318a8bc06fa522f5579836fb3feb94df"
    assert vcs["path_in_vcs"] == "tiny_skia"
    checked = []
    for path, raw in files.items():
        if path.startswith("src/") or path == "Cargo.toml.orig":
            upstream = "tiny_skia/" + ("Cargo.toml" if path == "Cargo.toml.orig" else path)
            assert git_blob(raw) == entries[upstream]["sha"] and len(raw) == entries[upstream]["size"]
            checked.append(upstream)
    original = tomllib.loads(files["Cargo.toml.orig"].decode())
    normalized = tomllib.loads(files["Cargo.toml"].decode())
    assert original["package"]["license"] == {"workspace": True}
    assert normalized["package"]["license"] == "MIT"
    assert normalized["features"] == publication["features"]
    assert len(normalized["dependencies"]) == len(publication["deps"]) == 10
    for dep in publication["deps"]:
        actual = normalized["dependencies"][dep["name"]]
        assert dep["req"] == "^" + actual["version"]
        assert dep["features"] == actual.get("features", [])
        assert dep["optional"] == actual.get("optional", False)
        assert dep["default_features"] == actual.get("default-features", True)
    workspace = (ORIGIN / "upstream-workspace.toml").read_bytes()
    notice = (ORIGIN / "upstream-LICENSE").read_bytes()
    assert git_blob(workspace) == entries["Cargo.toml"]["sha"]
    assert git_blob(notice) == entries["LICENSE"]["sha"]
    assert tomllib.loads(workspace.decode())["workspace"]["package"]["license"] == "MIT"
    assert b"Permission is hereby granted, free of charge" in notice
    assert b"shall be included in all" in notice
    result = {"status": "ORIGIN_RECOMPOSED", "archive_members": len(files),
              "source_and_manifest_blobs_checked": checked,
              "publication_dependencies_checked": 10, "features_equal_publication": True,
              "notice_in_archive": "LICENSE" in files,
              "notice_attribution": "Exact upstream workspace license inheritance and LICENSE blob",
              "method": "Archive checksum against official index; raw source Git blobs and normalized manifest against official responses. No producer verifier imported.",
              "limits": "Archived responses only; no signature verification or fresh network. Full tree reconstruction was inspected from r3, not rerun here. Candidate patch/runtime/graph require separate observation."}
    (HERE / "origin-independent.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
