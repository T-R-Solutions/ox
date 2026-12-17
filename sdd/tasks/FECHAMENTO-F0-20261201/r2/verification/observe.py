"""Independent offline observation of explicitly released F0 r2 artifacts.

Only named task artifacts/public-text bodies, current root/own Cargo
configuration and one explicitly released exact registry archive are read.
No cache discovery, subprocesses, extraction or network.
Output is restricted to /tmp/ox-f0-r2-verify-result.json.
"""

import collections
import hashlib
import html
import io
import json
import re
import tarfile
import tomllib
from itertools import pairwise
from pathlib import Path

ROOT = Path("/home/rodrigo/Projetos/ox")
TASK = ROOT / "sdd/tasks/FECHAMENTO-F0-20261201"


def verify_advisory_sha256(relative, raw):
    """Authenticate the body against the preexisting I-56 SHA-256 receipt."""
    receipt = TASK / "r2/dependencies/acquisition.json"
    if any(part.is_symlink() for part in (receipt, *receipt.parents)):
        raise ValueError("Acquisition receipt has a symlink component")
    encoded = receipt.read_bytes()
    if (
        hashlib.sha256(encoded).hexdigest()
        != "5e77fd58c861f7cd3763de50c431793af24eb14d375b4f9b12ce8d9830fcb69b"
    ):
        raise ValueError("Acquisition receipt differs from the preserved I-56 input")
    entries = [row for row in json.loads(encoded) if row["path"] == relative]
    if len(entries) != 1:
        raise ValueError("Body must have exactly one preserved SHA-256 binding")
    expected = entries[0]
    if expected["bytes"] != len(raw) or expected["sha256"] != hashlib.sha256(raw).hexdigest():
        raise ValueError("Body differs from the preserved SHA-256 binding")


def raw(p):
    p = Path(p)
    if not (p.is_absolute() and ".." not in p.parts):
        raise AssertionError
    if not (not any(x.is_symlink() for x in (p, *p.parents))):
        raise AssertionError(p)
    if not (p.is_file()):
        raise AssertionError(p)
    return p.read_bytes()


def obj(rel):
    return json.loads(raw(TASK / rel))


def bodies(area):
    entries = obj(f"r2/{area}/acquisition.json")
    if not (len({e["path"] for e in entries}) == len(entries)):
        raise AssertionError
    for e in entries:
        rel = Path(e["path"])
        if not (not rel.is_absolute() and ".." not in rel.parts):
            raise AssertionError
        if not (rel.parts[:3] == ("r2", area, "sources")):
            raise AssertionError(rel)
        b = raw(TASK / rel)
        if not (len(b) == e["bytes"]):
            raise AssertionError
        if not (hashlib.sha256(b).hexdigest() == e["sha256"]):
            raise AssertionError
    return entries


origin_acquisition = bodies("origin")
deps_acquisition = bodies("dependencies")
selection = obj("r2/dependencies/selection.json")
tree = obj("r2/dependencies/sources/tree.json")
head = obj("r2/dependencies/sources/head.json")
if not (head["sha"] == selection["commit"] == tree["sha"]):
    raise AssertionError
if not (head["commit"]["committer"]["date"] == selection["commit_date"]):
    raise AssertionError
if tree["truncated"] is not False:
    raise AssertionError
graph = obj("dependencies.json")
packages = graph["packages"]
if not (graph["exit"] == 0 and graph["target"] == "x86_64-unknown-linux-gnu"):
    raise AssertionError
names = {p["name"] for p in packages}
selected = sorted(
    e["path"]
    for e in tree["tree"]
    if e["type"] == "blob"
    and e["path"].startswith("crates/")
    and e["path"].endswith(".md")
    and e["path"].split("/")[1] in names
)
if not (sorted(names) == selection["names"]):
    raise AssertionError
if not (selected == selection["selected_paths"]):
    raise AssertionError
tree_entries = {e["path"]: e for e in tree["tree"]}
advisories = []
blob_matches = []
for rel in selected:
    b = raw(TASK / "r2/dependencies/sources" / rel)
    verify_advisory_sha256(f"r2/dependencies/sources/{rel}", b)
    blob_matches.append(
        hashlib.sha1(b"blob " + str(len(b)).encode() + b"\0" + b, usedforsecurity=False).hexdigest()
        == tree_entries[rel]["sha"]
    )
    if not (b.startswith(b"```toml\n")):
        raise AssertionError
    a = tomllib.loads(b.split(b"```", 2)[1][5:].decode())
    if not (a["advisory"]["package"] == rel.split("/")[1]):
        raise AssertionError
    advisories.append((rel, a))


# The released graph contains only stable three-component versions. Use a
# deliberately different, bounded numeric-tuple oracle for this snapshot.
def version(s):
    if not (re.fullmatch("\\d+\\.\\d+\\.\\d+", s)):
        raise AssertionError(s)
    return tuple(map(int, s.split(".")))


def contains(v, req):
    value = version(v)
    for part in req.split(","):
        m = re.fullmatch(r"\s*(>=|<=|>|<|=|\^)?\s*(\d+\.\d+\.\d+)\s*", part)
        if not (m):
            raise AssertionError(req)
        op, vtext = m.groups()
        bound = version(vtext)
        if not op or op == "^":
            major, minor, patch = bound
            upper = (
                (major + 1, 0, 0) if major else (0, minor + 1, 0) if minor else (0, 0, patch + 1)
            )
            answer = bound <= value < upper
        elif op == ">=":
            answer = value >= bound
        elif op == "<=":
            answer = value <= bound
        elif op == ">":
            answer = value > bound
        elif op == "<":
            answer = value < bound
        else:
            answer = value == bound
        if not answer:
            return False
    return True


comparisons = []
for p in packages:
    version(p["version"])
    for _rel, a in advisories:
        if a["advisory"]["package"] != p["name"]:
            continue
        ranges = a["versions"]
        if a["advisory"].get("withdrawn"):
            status = "withdrawn"
        elif any(contains(p["version"], q) for q in ranges.get("unaffected", [])):
            status = "unaffected"
        elif any(contains(p["version"], q) for q in ranges.get("patched", [])):
            status = "patched"
        else:
            status = "affected"
        comparisons.append((p["name"], p["version"], a["advisory"]["id"], status))
reported = obj("r2/dependencies/package-review.json")
if not (
    sorted(comparisons)
    == sorted(
        (p["name"], p["version"], a["id"], a["status"]) for p in reported for a in p["advisories"]
    )
):
    raise AssertionError
if not (
    {(p["name"], p["version"], p["source"]) for p in reported}
    == {(p["name"], p["version"], p["source"]) for p in packages}
):
    raise AssertionError

# Exact current configurations only: no third-party manifest paths followed.
lock = tomllib.loads(raw(ROOT / "application/Cargo.lock").decode())["package"]
lockmap = {(p["name"], p["version"]): p for p in lock}
if not (len(lockmap) == len(lock)):
    raise AssertionError
for p in packages:
    if not (lockmap[p["name"], p["version"]].get("source") == p["source"]):
        raise AssertionError
paths = [ROOT / "application" / n for n in ("Cargo.lock", "Cargo.toml", "rust-toolchain.toml")]
for p in packages:
    if p["first_party"]:
        path = Path(p["manifest_path"])
        if not (path == ROOT / "application/crates" / p["name"] / "Cargo.toml"):
            raise AssertionError
        paths.append(path)
baseline = obj("exec/sources-final.json")
config_report = obj("r2/dependencies/config-binding.json")
for path in paths:
    digest = hashlib.sha256(raw(path)).hexdigest()
    if not (digest == baseline[str(path.relative_to(ROOT))]):
        raise AssertionError
    row = next(x for x in config_report if x["path"] == str(path))
    if not (row["sha256"] == digest and row["unchanged_from_f0"] is True):
        raise AssertionError


# Independent extraction: locate the exact source div then strip syntax spans.
def source(name):
    s = raw(TASK / "r2/origin/sources" / name).decode()
    chunk = s.split('<div id="source-code"', 1)[1].split("<code>", 1)[1].split("</code>", 1)[0]
    return html.unescape(re.sub(r"<[^>]+>", "", chunk))


manifest = source("docs-Cargo.toml.orig.html")
if not (manifest.encode() == raw(TASK / "r2/origin/docs-Cargo.toml.orig")):
    raise AssertionError
vcs = json.loads(source("docs-vcs.html"))
if not (vcs == obj("r2/origin/docs-vcs.json")):
    raise AssertionError
metadata = obj("r2/origin/sources/crates-metadata.json")["version"]
tiny = lockmap[("iced_tiny_skia", "0.14.1")]
if not (tiny["checksum"] == metadata["checksum"]):
    raise AssertionError
if not (metadata["license"] == "MIT"):
    raise AssertionError
if not (tomllib.loads(manifest)["package"]["license"] == {"workspace": True}):
    raise AssertionError
summary = obj("r2/origin/summary.json")
if not (summary["vcs_commit_declared"] == vcs["git"]["sha1"]):
    raise AssertionError
if not (summary["registry_checksum_declared"] == tiny["checksum"]):
    raise AssertionError
if not (summary["path_in_vcs"] == vcs["path_in_vcs"]):
    raise AssertionError

archive = (
    ROOT
    / ".cache/ox/cargo-home/registry/cache/index.crates.io-1949cf8c6b5b557f/iced_tiny_skia-0.14.1.crate"
)
archive_bytes = raw(archive)
if not (len(archive_bytes) == 32172):
    raise AssertionError
if not (hashlib.sha256(archive_bytes).hexdigest() == tiny["checksum"]):
    raise AssertionError
with tarfile.open(fileobj=io.BytesIO(archive_bytes), mode="r:gz") as tar:
    archive_names = tar.getnames()  # Listing only; never extract or read members.
if not (len(archive_names) == 15):
    raise AssertionError
if not (
    not any(
        "license" in Path(n).name.lower() or "notice" in Path(n).name.lower() for n in archive_names
    )
):
    raise AssertionError

boundaries = obj("native-boundary-inventory.json")
chains = obj("r2/dependencies/boundary-chains.json")["packages"]
if not (
    {(p["name"], p["version"]) for p in boundaries} == {(p["name"], p["version"]) for p in chains}
):
    raise AssertionError
for p in chains:
    if not (p["lock_chain_from_app"]):
        raise AssertionError(p["name"])
    keys = [tuple(x.split(" ")) for x in p["lock_chain_from_app"]]
    if not (keys[0] == ("ox-app", "0.1.0") and keys[-1] == (p["name"], p["version"])):
        raise AssertionError
    for a, b in pairwise(keys):
        choices = [dep.split() for dep in lockmap[a].get("dependencies", [])]
        if not (any(x[0] == b[0] and (len(x) == 1 or x[1] == b[1]) for x in choices)):
            raise AssertionError((a, b))
licenses = obj("license-files.json")
license_recheck = obj("r2/dependencies/license-recheck.json")
license_rows = [
    (p["name"], p["version"], f["path"], f["sha256"])
    for p in licenses["packages"]
    for f in p["license_files"]
]
if not (
    sorted(license_rows)
    == sorted((p["name"], p["version"], p["path"], p["sha256"]) for p in license_recheck["checked"])
):
    raise AssertionError
with_local_text = sum(bool(p["license_files"]) for p in licenses["packages"])

result = {
    "method": "Independent offline reconstruction from released archived primary text, numeric stable SemVer tuple comparator, current exact Cargo configuration comparison; one explicitly allowed archive only; no network or collector main executed",
    "origin_bodies_checked": len(origin_acquisition),
    "dependency_bodies_checked": len(deps_acquisition),
    "docs_manifest_and_vcs_extracted_independently": True,
    "registry_checksum_matches_current_lock_declaration": True,
    "exact_notice_missing_http": [
        (e["path"], e["http"]) for e in origin_acquisition if e["http"] != 200
    ],
    "tree_entries": len(tree["tree"]),
    "all_crate_advisories": sum(
        e["type"] == "blob" and e["path"].startswith("crates/") and e["path"].endswith(".md")
        for e in tree["tree"]
    ),
    "tree_selected_complete": True,
    "selected_advisories": len(selected),
    "git_blob_matches": sum(blob_matches),
    "git_blob_mismatches": [rel for rel, ok in zip(selected, blob_matches, strict=False) if not ok],
    "packages": len(packages),
    "own": sum(p["first_party"] for p in packages),
    "comparisons": len(comparisons),
    "statuses": dict(collections.Counter(x[3] for x in comparisons)),
    "affected": [x for x in comparisons if x[3] == "affected"],
    "comparisons_match_report": True,
    "configurations_current_and_unchanged": len(paths),
    "lock_packages": len(lock),
    "outside_archived_graph": len(lock) - len(packages),
    "current_archive_matches_lock_checksum": True,
    "archive_entries": len(archive_names),
    "archive_license_notice_entries": 0,
    "boundary_lock_chains_checked": len(chains),
    "license_inventory_records_compared": len(license_rows),
    "packages_with_local_license_text": with_local_text,
    "limits": [
        "Graph metadata not regenerated; config/own manifests unchanged; third-party manifest/cache bytes not independently reread",
        "Existing exact archive hash recomputed and members listed; no extraction or Git source acquisition",
        "No candidate exists in reviewed inputs",
        "No product/GUI/performance tests rerun; historical observations preserved",
        "Native/unsafe inventory is not an exhaustive source-level audit; license record comparison did not reread license bodies",
    ],
}
with Path("/tmp/ox-f0-r2-verify-result.json").open("x", encoding="utf-8") as output:
    output.write(json.dumps(result, indent=2) + "\n")
print(json.dumps(result, indent=2))
