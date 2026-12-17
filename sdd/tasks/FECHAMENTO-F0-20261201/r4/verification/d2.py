"""Read-only independent recomposition of named D2 artifacts, not a replay."""

import hashlib
import itertools
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
TASK = HERE.parents[1]
CANDIDATE = HERE.parent / "candidate"


def read(path):
    if not (all(not part.is_symlink() for part in [path, *path.parents])):
        raise AssertionError
    return path.read_bytes()


def graph(path):
    metadata = json.loads(read(path))
    names = {p["id"]: (p["name"], p["version"]) for p in metadata["packages"]}
    if not (len(set(names.values())) == len(names)):
        raise AssertionError
    nodes = {}
    for n in metadata["resolve"]["nodes"]:
        edges = sorted(
            (
                d["name"],
                names[d["pkg"]],
                tuple(sorted((k["kind"] or "normal", k["target"] or "") for k in d["dep_kinds"])),
            )
            for d in n["deps"]
        )
        nodes[names[n["id"]]] = {"features": sorted(n["features"]), "edges": edges}
    licenses = {names[p["id"]]: p["license"] for p in metadata["packages"]}
    return nodes, licenses


def rows(path):
    raw = read(path).decode()
    found = re.findall(
        r"F0_TEXT_DAMAGE cached=(true|false) clip_only=(true|false) scale=([\d.]+) groups=(\d+) diff_pixels=(\d+)",
        raw,
    )
    result = {
        (c == "true", t == "true", float(s)): {"groups": int(g), "diff_pixels": int(d)}
        for c, t, s, g, d in found
    }
    if not (len(found) == len(result) == 16):
        raise AssertionError
    if not (set(result) == set(itertools.product((False, True), (False, True), (1, 1.25, 1.5, 2)))):
        raise AssertionError
    return result


def main():
    before = rows(CANDIDATE / "D2-metadata-negative.log")
    after = rows(CANDIDATE / "D2-metadata-corrected.log")
    if not (all(r["groups"] == 0 and r["diff_pixels"] > 0 for r in before.values())):
        raise AssertionError
    if not (all(r["groups"] > 0 and r["diff_pixels"] == 0 for r in after.values())):
        raise AssertionError
    b_graph, b_license = graph(TASK / "r3/candidate/B-metadata.log")
    d_graph, d_license = graph(CANDIDATE / "D2-metadata.log")
    if not (b_graph == d_graph and b_license == d_license):
        raise AssertionError
    inputs = json.loads(read(CANDIDATE / "D2-source-inputs.json"))
    if not (inputs["root"] == "/tmp/ox-f0-r4-candidate-D2"):
        raise AssertionError
    if not (all(Path(p).is_relative_to(inputs["root"]) for p in inputs["inputs"])):
        raise AssertionError
    changed_inputs = [
        p
        for p, digest in inputs["inputs"].items()
        if hashlib.sha256(read(Path(p))).hexdigest() != digest
    ]
    if not (not changed_inputs):
        raise AssertionError
    raster_rows = []
    for scale in (1, 1.25, 1.5, 2):
        root = HERE.parent / "equivalence/D2"
        raw = {
            kind: read(root / f"{scale}-{kind}.rgba")
            for kind in ("full", "grouped", "flattened", "union")
        }
        if not (all(len(v) == int(300 * scale) * int(200 * scale) * 4 for v in raw.values())):
            raise AssertionError

        def count(a, b):
            return sum(a[i : i + 4] != b[i : i + 4] for i in range(0, len(a), 4))

        raster_rows.append(
            {
                "scale": scale,
                **{
                    f"{k}_vs_full_px": count(raw[k], raw["full"])
                    for k in ("grouped", "flattened", "union")
                },
            }
        )
    if not (
        all(
            r[f"{k}_vs_full_px"] == 0
            for r in raster_rows
            for k in ("grouped", "flattened", "union")
        )
    ):
        raise AssertionError
    result = {
        "status": "D2_ARTIFACTS_RECOMPOSED",
        "text_damage_logged_cases": [
            {
                "cached": c,
                "clip_only": t,
                "scale": s,
                "before": before[c, t, s],
                "after": after[c, t, s],
            }
            for c, t, s in before
        ],
        "raster": raster_rows,
        "active_linux_nodes": len(d_graph),
        "graph_edges_features_equal_B": b_graph == d_graph,
        "licenses_equal_B": b_license == d_license,
        "source_inputs_checked": len(inputs["inputs"]),
        "source_inputs_current": not changed_inputs,
        "method": "Own parsing of sixteen regression log records, whole raw RGBA comparisons, reconstruction of active Linux graph and source-manifest byte checks.",
        "limits": "No Cargo/test replay. Metadata-transition RGBA are not exported by fixture, so only logged counts inspected for those sixteen cases. D2 has no GUI frozen runtime; D journeys cannot be attributed to D2 or D3.",
    }
    (HERE / "D2-independent.json").write_text(json.dumps(result, indent=2) + "\n")
    print(
        json.dumps({k: v for k, v in result.items() if k != "text_damage_logged_cases"}, indent=2)
    )


if __name__ == "__main__":
    main()
