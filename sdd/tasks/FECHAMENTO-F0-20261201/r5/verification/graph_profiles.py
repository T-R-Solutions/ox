"""Recompose archived Linux metadata and actual compiler-artifact profiles."""

import argparse
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
IMPL = HERE.parent / "implementation"
OPT = HERE.parents[1] / "r4/optimization"


def read(path):
    if not (all(not p.is_symlink() for p in [path, *path.parents])):
        raise AssertionError
    return path.read_bytes()


def graph(path):
    data = json.loads(read(path))
    names = {p["id"]: (p["name"], p["version"]) for p in data["packages"]}
    if not (len(set(names.values())) == len(names)):
        raise AssertionError
    nodes = {}
    for row in data["resolve"]["nodes"]:
        edges = sorted(
            (
                d["name"],
                names[d["pkg"]],
                tuple(
                    sorted(
                        (kind["kind"] or "normal", kind["target"] or "") for kind in d["dep_kinds"]
                    )
                ),
            )
            for d in row["deps"]
        )
        nodes[names[row["id"]]] = {"features": sorted(row["features"]), "edges": edges}
    licenses = {names[p["id"]]: p["license"] for p in data["packages"]}
    return nodes, licenses


def artifacts(path):
    return [
        r
        for line in read(path).decode().splitlines()
        if line.startswith("{")
        for r in [json.loads(line)]
        if r.get("reason") == "compiler-artifact"
    ]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--variant", choices=("D12P", "D13", "D14"), default="D12P")
    args = parser.parse_args()
    prefix = "" if args.variant == "D12P" else args.variant + "-"
    old_graph, old_licenses = graph(OPT / "D12-metadata.log")
    new_graph, new_licenses = graph(IMPL / (prefix + "metadata.log"))
    if not (old_graph == new_graph and old_licenses == new_licenses and (len(new_graph) == 213)):
        raise AssertionError
    old_rows, new_rows = (
        artifacts(OPT / "D12-native-compile.log"),
        artifacts(IMPL / (prefix + "native-compile.log")),
    )
    old_profiles, new_profiles = {}, {}
    for target in ("iced_tiny_skia", "tiny_skia", "ox", "x11rb"):
        (old,) = [r for r in old_rows if r["target"]["name"] == target and not r["profile"]["test"]]
        (new,) = [r for r in new_rows if r["target"]["name"] == target and not r["profile"]["test"]]
        if not (old["features"] == new["features"]):
            raise AssertionError
        old_profiles[target], new_profiles[target] = old["profile"], new["profile"]
        expected = dict(old["profile"])
        if target == "iced_tiny_skia":
            if not (expected["opt_level"] == "0"):
                raise AssertionError
            expected["opt_level"] = "3"
        if not (expected == new["profile"]):
            raise AssertionError
    (renderer,) = [
        r for r in new_rows if r["target"]["name"] == "iced_tiny_skia" and not r["profile"]["test"]
    ]
    (app,) = [r for r in new_rows if r["target"]["name"] == "ox" and not r["profile"]["test"]]
    if args.variant == "D12P":
        effective = json.loads(read(IMPL / "native-profile-effective.json"))
        if not (effective["frozen_producing_native_renderer"] == renderer):
            raise AssertionError
        if not (effective["frozen_producing_native_ox"] == app):
            raise AssertionError
        (ordinary,) = [
            r
            for r in artifacts(IMPL / "dev-profile.log")
            if r["target"]["name"] == "iced_tiny_skia" and not r["profile"]["test"]
        ]
        if not (ordinary == json.loads(read(IMPL / "dev-profile-effective.json"))):
            raise AssertionError
        if not (
            ordinary["profile"]["opt_level"] == "3" and ordinary["features"] == renderer["features"]
        ):
            raise AssertionError
    seen, pending = set(), [("ox-verification", "0.1.0")]
    while pending:
        node = pending.pop()
        if node not in seen:
            seen.add(node)
            pending.extend(edge[1] for edge in new_graph[node]["edges"])
    if not (not any((name in ("tiny-skia", "iced_tiny_skia") for name, version in seen))):
        raise AssertionError
    result = {
        "status": "ARCHIVED_GRAPHS_AND_COMPILER_PROFILES_RECOMPOSED",
        "variant": args.variant,
        "linux_nodes": len(new_graph),
        "names_versions_edges_kinds_targets_features_licenses_equal_D12": True,
        "control_native_normal_profiles": old_profiles,
        "candidate_native_normal_profiles": new_profiles,
        "native_test_normal_renderer_opt3_confirmed": True,
        "ordinary_dev_normal_renderer_opt3_confirmed": args.variant == "D12P",
        "native_x11rb_features_equal_D12": True,
        "history_reaches_renderer": False,
        "history_reachable": sorted(f"{name}@{version}" for name, version in seen),
        "method": "Own normalized graph construction from two archived Cargo metadata logs; compare actual compiler-artifact rows of D12/current native compile, parse normal non-test profiles and features. D12P also has separate ordinary dev build observation.",
        "limits": "Cargo metadata not independently rerun here; no fresh advisory review or rebuild. Native compilation enables xtest as in D12. Mutable target output after later ordinary build is not the frozen application; freeze binding is checked separately.",
    }
    (HERE / (prefix + "graph-profiles-independent.json")).write_text(
        json.dumps(result, indent=2) + "\n"
    )
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
