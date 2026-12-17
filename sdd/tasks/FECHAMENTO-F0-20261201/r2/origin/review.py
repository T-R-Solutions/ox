#!/usr/bin/env python3
"""Review exact iced_tiny_skia identities; no network, enumeration or archive.

Reads only task inputs, lock and the three explicit paths for iced_tiny_skia
0.14.1 authorized by the orchestrator. Refuses symlink path components. Writes
only this origin directory. HTML is parsed as text, never executed.
"""

import hashlib
import json
import tomllib
from html.parser import HTMLParser
from pathlib import Path

OUT = Path(__file__).resolve().parent
TASK = OUT.parents[1]
ROOT = TASK.parents[2]
EXPECTED = "c267596d742714b1853cc10c3983a367762816fc4836bd3b79f76ce76787d6f8"
COMMIT = "0ecf60664df7b8ac7d7aef5f7279d5323027f693"


def read(path):
    path = Path(path).absolute()
    if not (not any(p.is_symlink() for p in [path, *path.parents])):
        raise AssertionError(path)
    if not (path.is_file()):
        raise AssertionError(path)
    return path.read_bytes()


def digest(path):
    b = read(path)
    return {"path": str(path), "bytes": len(b), "sha256": hashlib.sha256(b).hexdigest()}


class Source(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.depth = 0
        self.parts = []
        self.links = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "a":
            self.links.append(attrs.get("href", ""))
        if tag == "div":
            if attrs.get("id") == "source-code":
                if not (self.depth == 0):
                    raise AssertionError
                self.depth = 1
            elif self.depth:
                self.depth += 1

    def handle_endtag(self, tag):
        if tag == "div" and self.depth:
            self.depth -= 1

    def handle_data(self, text):
        if self.depth:
            self.parts.append(text)


def parse(name):
    p = Source()
    p.feed(read(OUT / "sources" / name).decode())
    return p


def main():
    acquisition = json.loads(read(OUT / "acquisition.json"))
    for a in acquisition:
        if not (digest(TASK / a["path"])["sha256"] == a["sha256"]):
            raise AssertionError
    identity = next(
        p
        for p in json.loads(read(TASK / "license-source-recheck/package-origin.json"))
        if p["name"] == "iced_tiny_skia"
    )
    local = {}
    for name, info in identity["inputs"].items():
        path = Path(info["path"])
        got = digest(path)
        if not (got["sha256"] == info["sha256"]):
            raise AssertionError
        local[name] = got
    local_vcs = json.loads(read(local[".cargo_vcs_info.json"]["path"]))
    if not (local_vcs["git"]["sha1"] == COMMIT):
        raise AssertionError
    vcs_text = "".join(parse("docs-vcs.html").parts)
    manifest_text = "".join(parse("docs-Cargo.toml.orig.html").parts)
    if not (json.loads(vcs_text) == local_vcs):
        raise AssertionError
    if not (manifest_text.encode() == read(local["Cargo.toml.orig"]["path"])):
        raise AssertionError
    (OUT / "docs-vcs.json").write_text(vcs_text)
    (OUT / "docs-Cargo.toml.orig").write_text(manifest_text)
    metadata = json.loads(read(OUT / "sources/crates-metadata.json"))["version"]
    lock = next(
        p
        for p in tomllib.loads(read(ROOT / "application/Cargo.lock").decode())["package"]
        if p["name"] == "iced_tiny_skia"
    )
    if not (metadata["checksum"] == lock["checksum"] == EXPECTED):
        raise AssertionError
    if not (metadata["num"] == lock["version"] == "0.14.1"):
        raise AssertionError
    if not (
        tomllib.loads(read(local["Cargo.toml"]["path"]).decode())["package"]["license"]
        == metadata["license"]
        == "MIT"
    ):
        raise AssertionError
    if not (tomllib.loads(manifest_text)["package"]["license"] == {"workspace": True}):
        raise AssertionError
    links = sorted(set(x for x in parse("docs-package-list.html").links if x.startswith("./")))
    result = {
        "package": "iced_tiny_skia",
        "version": "0.14.1",
        "registry_checksum_declared": EXPECTED,
        "archive_checksum_recomputed": False,
        "vcs_commit_declared": COMMIT,
        "path_in_vcs": local_vcs["path_in_vcs"],
        "declared_license": "MIT",
        "original_manifest_inherits_workspace_license": True,
        "docs_original_manifest_matches_local_bytes": True,
        "docs_vcs_matches_local": True,
        "exact_upstream_license_http": next(
            a["http"] for a in acquisition if a["path"].endswith("exact-LICENSE.txt")
        ),
        "exact_upstream_commit_http": next(
            a["http"] for a in acquisition if a["path"].endswith("exact-commit.json")
        ),
        "docs_top_level_links": links,
        "local_inputs": local,
        "limits": [
            "No archive acquired or currently rehashed",
            "Registry checksum and VCS metadata are declarations, not proof of a byte-identical Git checkout",
            "404 and missing notice establish documentary gaps, not absence of copyright permission",
            "No maintainer eligibility/risk/legal decision inferred",
            "An altered fork has independent identity; publication checksum cannot identify a modified tree",
        ],
    }
    (OUT / "summary.json").write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n")
    print(
        json.dumps(
            {k: v for k, v in result.items() if k not in ["local_inputs", "limits"]},
            ensure_ascii=False,
        )
    )


if __name__ == "__main__":
    main()
