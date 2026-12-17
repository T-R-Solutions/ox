"""Recompose a named Linux metadata result and compare with the 213-node baseline."""

import argparse
import json
import tomllib
from pathlib import Path

ROOT = Path("/home/rodrigo/Projetos/ox")
BASE = ROOT / "sdd/tasks/INTEGRACAO-D14-20261202"


def read(path):
    if not (path.is_file() and path.resolve(strict=True) == path):
        raise AssertionError(path)
    return path.read_bytes()


def graph(path):
    data = json.loads(read(path))
    packages = {p["id"]: p for p in data["packages"]}
    names = {key: p["name"] + "@" + p["version"] for key, p in packages.items()}
    if not (len(set(names.values())) == len(names)):
        raise AssertionError
    nodes = {}
    for node in data["resolve"]["nodes"]:
        package = packages[node["id"]]
        edges = sorted(
            (
                dep["name"],
                names[dep["pkg"]],
                sorted(
                    (kind["kind"] or "normal", kind["target"] or "") for kind in dep["dep_kinds"]
                ),
            )
            for dep in node["deps"]
        )
        nodes[names[node["id"]]] = {
            "features": sorted(node["features"]),
            "edges": edges,
            "license": package["license"],
            "source": package["source"],
            "manifest_path": package["manifest_path"],
        }
    if not (len(nodes) == len(packages)):
        raise AssertionError
    return nodes, data


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("metadata", type=Path)
    parser.add_argument("--output", default="graph-independent.json")
    args = parser.parse_args()
    metadata = args.metadata.absolute()
    if not (metadata.is_relative_to(BASE / "implementation")):
        raise AssertionError
    if not (Path(args.output).name == args.output and args.output.endswith(".json")):
        raise AssertionError
    current, data = graph(metadata)
    previous, _ = graph(ROOT / "sdd/tasks/FECHAMENTO-F0-20261201/r4/optimization/D12-metadata.log")
    if not (len(previous) == 213):
        raise AssertionError
    lock = tomllib.loads(read(ROOT / "application/Cargo.lock").decode())
    locked = {p["name"] + "@" + p["version"]: p for p in lock["package"]}
    for name, row in current.items():
        if name not in locked:
            raise AssertionError
        if not (row["source"] == locked[name].get("source")):
            raise AssertionError
    if not ("iced_tiny_skia@0.14.1" not in current):
        raise AssertionError
    for package in ("iced_tiny_skia-0.14.0", "tiny-skia-0.11.4"):
        name, version = package.rsplit("-", 1)
        row = current[name + "@" + version]
        if row["source"] is not None:
            raise AssertionError
        if not (row["manifest_path"] == str(ROOT / "application/vendor" / package / "Cargo.toml")):
            raise AssertionError
    changed = []
    for name in sorted(previous.keys() & current.keys()):
        fields = {
            field: {"previous": previous[name][field], "current": current[name][field]}
            for field in ("features", "edges", "license")
            if previous[name][field] != current[name][field]
        }
        if fields:
            changed.append({"package": name, "changes": fields})
    result = {
        "status": "LINUX_GRAPH_RECOMPOSED",
        "metadata": str(metadata),
        "packages": len(current),
        "baseline_packages": len(previous),
        "added": sorted(current.keys() - previous.keys()),
        "removed": sorted(previous.keys() - current.keys()),
        "changed_common": changed,
        "renderer_old_absent": True,
        "rustybuzz_present": any(n.startswith("rustybuzz@") for n in current),
        "graph": current,
        "method": "Normalize actual raw Cargo metadata package/node identities, full edges/kinds/targets/features/licenses, compare with raw 213-node D12 Linux metadata, bind each resolved identity/source to current lock and both local fork manifests.",
        "limits": "Cargo metadata not rerun independently. Graph comparison establishes identity and configuration differences; notices, advisories, effective compiler profiles and actual source bytes require separate observations.",
    }
    (BASE / "verification" / args.output).write_text(json.dumps(result, indent=2) + "\n")
    print(
        json.dumps(
            {k: v for k, v in result.items() if k not in ("graph", "changed_common")}, indent=2
        )
    )


if __name__ == "__main__":
    main()
