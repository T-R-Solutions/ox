import hashlib
import json
import re
import sys
import tomllib
from pathlib import Path

R = Path("/home/rodrigo/Projetos/ox")
OUTPUT_DIR = R / "sdd/tasks/INTEGRACAO-D14-20261202/implementation"
OLD = R / "sdd/tasks/FECHAMENTO-F0-20261201"


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


control = len(sys.argv) > 1 and sys.argv[1] == "control"
metadata = OUTPUT_DIR / (
    "dependencies-metadata-preserved.stdout" if control else "dependencies-metadata-final.stdout"
)
m = json.loads(metadata.read_text())
pkgs = {p["id"]: p for p in m["packages"]}


def identity(p):
    return p["name"] + "@" + p["version"]


graph = {
    identity(pkgs[n["id"]]): {
        "features": n["features"],
        "dependencies": sorted(identity(pkgs[i]) for i in n["dependencies"]),
        "edges": [
            {"name": e["name"], "package": identity(pkgs[e["pkg"]]), "kinds": e["dep_kinds"]}
            for e in n["deps"]
        ],
    }
    for n in m["resolve"]["nodes"]
}
baseline = json.loads((OLD / "r5/implementation/D14-graph.json").read_text())
added = sorted(set(graph) - set(baseline))
removed = sorted(set(baseline) - set(graph))
common = sorted(set(graph) & set(baseline))
if not control:
    if not (
        not any(p["name"] == "iced_tiny_skia" and p["version"] == "0.14.1" for p in pkgs.values())
    ):
        raise AssertionError
lock = tomllib.loads((R / "application/Cargo.lock").read_text())
locks = {(p["name"], p["version"]): p for p in lock["package"]}
treefile = OLD / "r2/dependencies/sources/tree.json"
tree = json.loads(treefile.read_text())
if not (not tree["truncated"]):
    raise AssertionError
names = {p["name"] for p in pkgs.values()}
selected = [
    v
    for v in tree["tree"]
    if v["path"].startswith("crates/")
    and len(v["path"].split("/")) == 3
    and v["path"].split("/")[1] in names
    and v["path"].endswith(".md")
]
oldsel = json.loads((OLD / "r2/dependencies/selection.json").read_text())
oldpaths = set(oldsel["selected_paths"])
selection = {
    "tree": str(treefile),
    "tree_sha256": sha(treefile),
    "commit": tree["sha"],
    "commit_date": oldsel["commit_date"],
    "full_tree_entries": len(tree["tree"]),
    "packages": len(graph),
    "selected": selected,
    "not_previously_selected": [v for v in selected if v["path"] not in oldpaths],
    "limit": "Offline official retained snapshot; no assertion of advisory freshness after snapshot date.",
}
rows = []
for p in pkgs.values():
    ident = identity(p)
    row = {
        "identity": ident,
        "source": p["source"],
        "license": p["license"],
        "license_file": p["license_file"],
        "manifest_path": p["manifest_path"],
        "features": graph[ident]["features"],
        "links": p["links"],
        "build_scripts": [t["src_path"] for t in p["targets"] if "custom-build" in t["kind"]],
    }
    if p["source"] and p["source"].startswith("registry+"):
        lockp = locks[(p["name"], p["version"])]
        archive = Path("/tmp/oxd14-cargo-home/registry/cache/index.crates.io-1949cf8c6b5b557f") / (
            ident.replace("@", "-") + ".crate"
        )
        if not (sha(archive) == lockp["checksum"]):
            raise AssertionError
        row["archive"] = {"path": str(archive), "sha256": sha(archive)}
    if ident in added or p["name"] in ["iced_tiny_skia", "tiny-skia"]:
        directory = Path(p["manifest_path"]).parent
        candidates = [
            v
            for v in directory.iterdir()
            if v.is_file()
            and v.name.lower().startswith(("license", "copying", "notice", "ox-notice"))
        ]
        if p["license_file"]:
            f = directory / p["license_file"]
            if not (f.is_file()):
                raise AssertionError
            if f not in candidates:
                candidates.append(f)
        row["notices"] = [
            {"path": str(v), "sha256": sha(v), "bytes": v.stat().st_size}
            for v in sorted(candidates)
        ]
        row["unsafe_lexical_occurrences"] = []
        for f in (directory / "src").rglob("*.rs"):
            if not (not f.is_symlink()):
                raise AssertionError
            for n, line in enumerate(f.read_text().splitlines(), 1):
                if re.search(r"\bunsafe\b", line):
                    row["unsafe_lexical_occurrences"].append(
                        {"path": str(f), "line": n, "source_sha256": sha(f)}
                    )
    rows.append(row)
for name, value in [
    ("dependencies-graph.json", graph),
    (
        "dependencies-graph-comparison.json",
        {
            "baseline_count": len(baseline),
            "current_count": len(graph),
            "added": added,
            "removed": removed,
            "changed_common": [
                {"identity": i, "before": baseline[i], "after": graph[i]}
                for i in common
                if baseline[i] != graph[i]
            ],
        },
    ),
    ("dependencies-advisory-selection.json", selection),
    ("dependencies-identities-notices.json", rows),
]:
    (
        OUTPUT_DIR
        / name.replace("dependencies-", "dependencies-control-" if control else "dependencies-")
    ).write_text(json.dumps(value, indent=2) + "\n")
if not control:
    artifacts = json.loads((OUTPUT_DIR / "final/build-normal-freeze.json").read_text())["artifacts"]
    compiled_ids = {a["package_id"] for a in artifacts}
    actual = {
        identity(pkgs[i]): {
            "features": sorted(
                set(f for a in artifacts if a["package_id"] == i for f in a["features"])
            ),
            "profiles": [a["profile"] for a in artifacts if a["package_id"] == i],
            "metadata_features": graph[identity(pkgs[i])]["features"],
        }
        for i in compiled_ids
    }
    if not (not any(n.startswith(("rustybuzz@", "iced_wgpu@")) for n in actual)):
        raise AssertionError
    (OUTPUT_DIR / "dependencies-actual-build.json").write_text(
        json.dumps(
            {
                "compiled_packages": actual,
                "compiled_package_count": len(actual),
                "compiler_artifact_count": len(artifacts),
                "metadata_superset_count": len(graph),
                "metadata_only_packages": sorted(set(graph) - set(actual)),
                "rustybuzz_disposition": "Inactive optional iced_wgpu/svg closure in lock/metadata. Absent from effective software build tree and every normal/instrumental compiler artifact. Not accepted as an active dependency. Any activation reopens D09/Q10.",
                "effective_tree_input": str(OUTPUT_DIR / "dependencies-effective-tree.stdout"),
                "all239_metadata_nodes_conservatively_retained_for_review": True,
            },
            indent=2,
        )
        + "\n"
    )
print(
    "Linux metadata superset packages",
    len(graph),
    "new",
    len(added),
    "removed",
    len(removed),
    "advisories",
    len(selected),
    "new-selection",
    len(selection["not_previously_selected"]),
)
