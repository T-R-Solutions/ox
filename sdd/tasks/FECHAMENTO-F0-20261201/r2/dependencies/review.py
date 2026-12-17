#!/usr/bin/env python3
"""Offline, bounded review of named manifests, lock and archived RustSec text.

No directory discovery, subprocess, network or fetched-code execution. Reads
only this task's named inputs, application root/lock/toolchain, the 16 own
manifests and exact manifest/license paths declared in the existing inventories.
All path components must be non-symlink; outputs are only in r2/dependencies.
The SemVer requirement parser deliberately supports only the full-three-number
comparisons/caret grammar found in this snapshot and fails on other grammar.
"""

import functools
import hashlib
import json
import re
import stat
import tomllib
from collections import Counter, deque
from pathlib import Path

TASK = Path(__file__).resolve().parents[2]
ROOT = TASK.parents[2]
OUT = TASK / "r2/dependencies"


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


def regular(path):
    path = Path(path).absolute()
    for component in reversed([path, *path.parents]):
        if component.is_symlink():
            raise ValueError(f"symlink refused: {component}")
    if not (stat.S_ISREG(path.stat().st_mode)):
        raise AssertionError(path)
    return path.read_bytes()


def digest(path):
    raw = regular(path)
    return {"path": str(path), "bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def data(path):
    return json.loads(regular(path))


def save(name, value):
    (OUT / name).write_text(json.dumps(value, indent=2, ensure_ascii=False, default=str) + "\n")


@functools.total_ordering
class Version:
    def __init__(self, text):
        m = re.fullmatch(
            r"(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)(?:-([0-9A-Za-z.-]+))?(?:\+([0-9A-Za-z.-]+))?",
            text,
        )
        if not m:
            raise ValueError(f"unsupported version: {text}")
        self.core = tuple(map(int, m.group(1, 2, 3)))
        self.pre = tuple(m.group(4).split(".")) if m.group(4) else ()
        if any(not x or (x.isdigit() and len(x) > 1 and x[0] == "0") for x in self.pre):
            raise ValueError("invalid prerelease identifier")

    def key(self):
        return (
            self.core,
            not self.pre,
            tuple((0, int(x)) if x.isdigit() else (1, x) for x in self.pre),
        )

    def __eq__(self, other):
        return self.key() == other.key()

    def __lt__(self, other):
        return self.key() < other.key()


def matches(version, requirement):
    v = Version(version)
    comparators = []
    for clause in requirement.split(","):
        m = re.fullmatch(
            r"\s*(>=|<=|>|<|=|\^)?\s*(\d+\.\d+\.\d+(?:-[0-9A-Za-z.-]+)?(?:\+[0-9A-Za-z.-]+)?)\s*",
            clause,
        )
        if not m:
            raise ValueError(f"unsupported requirement: {requirement}")
        comparators.append((m.group(1) or "^", Version(m.group(2))))
    # Cargo excludes prereleases unless a comparator names that same core.
    if v.pre and not any(x.pre and x.core == v.core for _, x in comparators):
        return False
    for op, x in comparators:
        if op == "^":
            a, b, c = x.core
            upper = Version(f"{a + 1}.0.0" if a else f"0.{b + 1}.0" if b else f"0.0.{c + 1}")
            ok = x <= v < upper
        else:
            ok = {">=": v >= x, "<=": v <= x, ">": v > x, "<": v < x, "=": v == x}[op]
        if not ok:
            return False
    return True


def disposition(version, advisory):
    meta, versions = advisory["advisory"], advisory["versions"]
    if meta.get("withdrawn"):
        return "withdrawn"
    if any(matches(version, req) for req in versions.get("unaffected", [])):
        return "unaffected"
    if any(matches(version, req) for req in versions.get("patched", [])):
        return "patched"
    return "affected"


def main():
    graph = data(TASK / "dependencies.json")
    packages = graph["packages"]
    if not (len(packages) == 213 and sum(p["first_party"] for p in packages) == 16):
        raise AssertionError
    selection = data(OUT / "selection.json")
    acquisition = data(OUT / "acquisition.json")
    for item in acquisition:
        got = digest(TASK / item["path"])
        if not (
            got["sha256"] == item["sha256"]
            and got["bytes"] == item["bytes"]
            and (item["http"] == 200)
        ):
            raise AssertionError
    tree = data(OUT / "sources/tree.json")
    if not (not tree["truncated"] and tree["sha"] == selection["commit"]):
        raise AssertionError
    names = {p["name"] for p in packages}
    paths = sorted(
        e["path"]
        for e in tree["tree"]
        if e["type"] == "blob"
        and e["path"].startswith("crates/")
        and e["path"].endswith(".md")
        and e["path"].split("/")[1] in names
    )
    if not (paths == selection["selected_paths"]):
        raise AssertionError
    advisories = []
    tree_entries = {e["path"]: e for e in tree["tree"]}
    for path in paths:
        raw = regular(OUT / "sources" / path)
        verify_advisory_sha256(f"r2/dependencies/sources/{path}", raw)
        if not (
            hashlib.sha1(
                b"blob " + str(len(raw)).encode() + b"\x00" + raw, usedforsecurity=False
            ).hexdigest()
            == tree_entries[path]["sha"]
        ):
            raise AssertionError
        text = raw.decode()
        if not (text.startswith("```toml\n")):
            raise AssertionError
        item = tomllib.loads(text.split("```toml\n", 1)[1].split("```", 1)[0])
        if not (item["advisory"]["package"] == path.split("/")[1]):
            raise AssertionError
        advisories.append((path, item))
    lock = tomllib.loads(regular(ROOT / "application/Cargo.lock").decode())["package"]
    lockmap = {(p["name"], p["version"]): p for p in lock}
    graphkeys = {(p["name"], p["version"]) for p in packages}
    if not (len(graphkeys) == len(packages) and graphkeys <= set(lockmap)):
        raise AssertionError
    baseline = data(TASK / "exec/sources-final.json")
    own = [p for p in packages if p["first_party"]]
    config_paths = [
        ROOT / "application/Cargo.lock",
        ROOT / "application/Cargo.toml",
        ROOT / "application/rust-toolchain.toml",
    ] + [Path(p["manifest_path"]) for p in own]
    binding = []
    for path in config_paths:
        entry = digest(path)
        key = str(path.relative_to(ROOT))
        entry["baseline_sha256"] = baseline.get(key)
        entry["unchanged_from_f0"] = entry["sha256"] == baseline.get(key)
        binding.append(entry)
    if not (all(x["unchanged_from_f0"] for x in binding)):
        raise AssertionError
    save("config-binding.json", binding)
    manifests = []
    for p in packages:
        path = Path(p["manifest_path"])
        manifest = tomllib.loads(regular(path).decode())
        if not (manifest["package"]["name"] == p["name"]):
            raise AssertionError
        manifests.append(
            {
                "name": p["name"],
                "version": p["version"],
                **digest(path),
                "dependencies": {
                    k: manifest.get(k, {})
                    for k in ["dependencies", "build-dependencies", "dev-dependencies", "target"]
                },
                "features_table": manifest.get("features", {}),
                "effective_features_archived": p["features"],
            }
        )
    save("manifest-review.json", manifests)
    rows = []
    for p in packages:
        matching = []
        for path, a in advisories:
            if a["advisory"]["package"] == p["name"]:
                matching.append(
                    {
                        "path": path,
                        "id": a["advisory"]["id"],
                        "status": disposition(p["version"], a),
                        "advisory": a["advisory"],
                        "versions": a["versions"],
                        "affected_scope": a.get("affected", {}),
                    }
                )
        rows.append(
            {
                "name": p["name"],
                "version": p["version"],
                "source": p["source"],
                "first_party": p["first_party"],
                "features": p["features"],
                "advisories": matching,
                "outcome": "affected-advisory"
                if any(a["status"] == "affected" for a in matching)
                else "no-affected-advisory-in-snapshot",
            }
        )
    save("package-review.json", rows)
    licenses = data(TASK / "license-files.json")
    if not ({(p["name"], p["version"]) for p in licenses["packages"]} == graphkeys):
        raise AssertionError
    checked = []
    for p in licenses["packages"]:
        for f in p["license_files"]:
            entry = digest(Path(f["path"]))
            if not (entry["sha256"] == f["sha256"]):
                raise AssertionError
            checked.append({"name": p["name"], "version": p["version"], **entry})
    save(
        "license-recheck.json",
        {
            "packages_reviewed": len(licenses["packages"]),
            "packages_with_text": sum(bool(p["license_files"]) for p in licenses["packages"]),
            "files_including_shared": len(checked),
            "unlocated": licenses["unlocated"],
            "checked": checked,
        },
    )
    # Lock edges lose target/kind; retain that conservative union explicitly.
    adjacency = {}
    for key in graphkeys:
        edges = []
        for dep in lockmap[key].get("dependencies", []):
            fields = dep.split()
            targets = [
                k for k in lockmap if k[0] == fields[0] and (len(fields) == 1 or k[1] == fields[1])
            ]
            if not (len(targets) == 1):
                raise AssertionError(dep)
            if targets[0] in graphkeys:
                edges.append(targets[0])
        adjacency[key] = edges

    def chain(destination):
        queue = deque([[("ox-app", "0.1.0")]])
        seen = set()
        while queue:
            path = queue.popleft()
            if path[-1] == destination:
                return [" ".join(x) for x in path]
            if path[-1] not in seen:
                seen.add(path[-1])
                queue.extend(path + [x] for x in adjacency[path[-1]])
        return None

    boundaries = data(TASK / "native-boundary-inventory.json")
    save(
        "boundary-chains.json",
        {
            "method": "Conservative lock-edge union restricted to all 213 archived Linux inventory packages; target/kind/optional activation not inferred from lock edges",
            "packages": [
                {**p, "lock_chain_from_app": chain((p["name"], p["version"]))} for p in boundaries
            ],
        },
    )
    statuses = Counter(a["status"] for p in rows for a in p["advisories"])
    summary = {
        "snapshot_commit": selection["commit"],
        "snapshot_commit_date": selection["commit_date"],
        "packages": len(packages),
        "first_party": len(own),
        "third_party": len(packages) - len(own),
        "lock_packages": len(lock),
        "lock_outside_archived_linux_inventory": len(set(lockmap) - graphkeys),
        "selected_advisories": len(paths),
        "package_advisory_comparisons": sum(statuses.values()),
        "statuses": dict(statuses),
        "affected": [
            {
                "name": p["name"],
                "version": p["version"],
                "id": a["id"],
                "informational": a["advisory"].get("informational"),
            }
            for p in rows
            for a in p["advisories"]
            if a["status"] == "affected"
        ],
        "metadata_reexecuted": False,
        "candidate_reviewed": False,
        "scope_limit": "All 213 archived Linux inventory packages, including build/dev and inactive optional packages conservatively. Features/target come from archived metadata; configuration and all exact manifests re-read, not Cargo resolution rerun. 107 lock-only platform packages are outside adopted Linux review.",
    }
    save("summary.json", summary)
    print(json.dumps(summary, ensure_ascii=False))


if __name__ == "__main__":
    main()
