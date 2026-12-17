"""Recompose source/artifact bindings, active graph and inherited backend impact."""

import hashlib
import json
import tomllib
from pathlib import Path

OUT = Path(__file__).resolve().parent
CONTROL = OUT.parents[1] / "r4/optimization"
ROOT = Path("/tmp/ox-f0-r5-candidate-D12P")
BASE = Path("/tmp/ox-f0-r4-candidate-D12")


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def save(name, value):
    (OUT / name).write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n")


def graph(meta):
    names = {p["id"]: p["name"] + "@" + p["version"] for p in meta["packages"]}
    if not (len(set(names.values())) == len(names)):
        raise AssertionError
    result = {}
    for node in meta["resolve"]["nodes"]:
        edges = []
        for edge in node["deps"]:
            kinds = sorted(
                [{"kind": k["kind"], "target": k["target"]} for k in edge["dep_kinds"]],
                key=lambda k: json.dumps(k, sort_keys=True),
            )
            edges.append({"name": edge["name"], "package": names[edge["pkg"]], "kinds": kinds})
        result[names[node["id"]]] = {
            "features": sorted(node["features"]),
            "dependencies": sorted(names[d] for d in node["dependencies"]),
            "edges": sorted(edges, key=lambda e: (e["name"], e["package"])),
        }
    return dict(sorted(result.items()))


def main():
    pre = json.loads((OUT / "pre-build-inputs.json").read_text())
    control = json.loads((CONTROL / "D12-pre-build-inputs.json").read_text())
    post = {p: sha(p) for p in pre}
    if not (post == pre and len(post) == 389):
        raise AssertionError
    if not (all((sha(p) == h for p, h in control.items()))):
        raise AssertionError
    delta = [
        str(Path(p).relative_to(ROOT))
        for p, h in pre.items()
        if control[str(BASE / Path(p).relative_to(ROOT))] != h
    ]
    if not (delta == ["application/Cargo.toml"]):
        raise AssertionError
    artifact = json.loads((OUT / "artifact.json").read_text())
    for key in ("app_binary", "native_test_binary", "renderer_test_binary", "test_binary"):
        if not (sha(artifact[key]) == artifact[key + "_sha256"]):
            raise AssertionError
    frozen = {
        name: sha(ROOT / "frozen" / name)
        for name in [*artifact["binary_sha256"], "native-desktop", "renderer-test"]
    }
    save(
        "final-bindings.json",
        {
            "source_inputs": post,
            "control_389_unchanged": True,
            "candidate_389_unchanged_since_pre_build": True,
            "relative_deltas": delta,
            "artifact": str(OUT / "artifact.json"),
            "artifact_sha256": sha(OUT / "artifact.json"),
            "frozen": frozen,
            "collector": {"path": artifact["test_binary"], "sha256": sha(artifact["test_binary"])},
        },
    )
    a = tomllib.loads((BASE / "application/Cargo.toml").read_text())
    b = tomllib.loads((ROOT / "application/Cargo.toml").read_text())
    if not (b["profile"]["dev"]["package"].pop("iced_tiny_skia") == {"opt-level": 3}):
        raise AssertionError
    if not (a == b):
        raise AssertionError
    meta = json.loads((OUT / "metadata.log").read_text())
    old_meta = json.loads((CONTROL / "D12-metadata.log").read_text())
    current_graph = graph(meta)
    if not (
        current_graph == graph(old_meta) == json.loads((CONTROL / "D12-graph.json").read_text())
    ):
        raise AssertionError

    def licenses(m):
        return {p["name"] + "@" + p["version"]: p["license"] for p in m["packages"]}

    if not (licenses(meta) == licenses(old_meta)):
        raise AssertionError
    save("graph.json", current_graph)
    save(
        "graph-summary.json",
        {
            "metadata": str(OUT / "metadata.log"),
            "metadata_sha256": sha(OUT / "metadata.log"),
            "control_metadata": str(CONTROL / "D12-metadata.log"),
            "control_metadata_sha256": sha(CONTROL / "D12-metadata.log"),
            "active_linux_packages": len(current_graph),
            "packages_features_edges_licenses_equal_D12": True,
            "path_rebase": {"from": str(BASE), "to": str(ROOT)},
            "normalization": "Package name/version, all active Linux features and dependency edges/kinds/targets. Local package root paths are separately attributed to nominal copy.",
            "limits": "No download, advisory refresh, independent rebuild or GUI measurement.",
        },
    )
    prior = json.loads((CONTROL / "D12-backend-impact.json").read_text())
    rows = []
    for item in prior["source_inputs"]:
        rel = item["relative"]
        old = BASE / rel
        new = ROOT / rel
        if not (str(old) in control and str(new) in pre):
            raise AssertionError
        if not (sha(old) == item["D12_sha256"]):
            raise AssertionError
        rows.append(
            {
                "relative": rel,
                "D12_sha256": sha(old),
                "D12P_path": str(new),
                "D12P_sha256": sha(new),
                "equal": sha(old) == sha(new),
            }
        )
    if not (len(rows) == 129):
        raise AssertionError
    if not ([r["relative"] for r in rows if not r["equal"]] == ["application/Cargo.toml"]):
        raise AssertionError
    fixtures = {}
    for name, row in prior["fixture_binaries"].items():
        path = ROOT / "frozen" / name
        fixtures[name] = {
            "D12P_path": str(path),
            "D12_sha256": row["D12_sha256"],
            "D12P_sha256": sha(path),
            "equal": sha(path) == row["D12_sha256"],
        }
    if not (len(fixtures) == 6 and all(row["equal"] for row in fixtures.values())):
        raise AssertionError
    examples = []
    for row in prior["examples"]:
        old = Path(row["D12_path"])
        new = ROOT / old.relative_to(BASE)
        if not (sha(old) == sha(new) == row["D12_sha256"]):
            raise AssertionError
        examples.append({"D12P_path": str(new), "sha256": sha(new), "same_as_D12": True})
    save(
        "backend-impact.json",
        {
            "prior_impact": str(CONTROL / "D12-backend-impact.json"),
            "prior_impact_sha256": sha(CONTROL / "D12-backend-impact.json"),
            "source_inputs": rows,
            "changed": ["application/Cargo.toml"],
            "fixture_binaries": fixtures,
            "examples": examples,
            "history_reachable_packages": prior["history_reachable_packages"],
            "history_reaches_tiny_skia": prior["history_reaches_tiny_skia"],
            "decision": "Retain the earlier backend/history observations only within inherited limits: 128 source/config inputs unchanged, sole renderer package profile override, six fixtures byte-identical and active normalized Linux graph unchanged. The executed benchmark loops do not instantiate GUI renderer. GUI requires new measurements.",
            "limits": "Source/dependency impact reasoning; no fresh backend/history timing, no assertion that all build/linker effects vanish.",
        },
    )
    save(
        "rebuild.json",
        {
            "candidate": "D12P",
            "root": str(ROOT),
            "control": str(BASE),
            "control_manifest": str(CONTROL / "D12-pre-build-inputs.json"),
            "control_manifest_sha256": sha(CONTROL / "D12-pre-build-inputs.json"),
            "inputs": 389,
            "pre_build_manifest": str(OUT / "pre-build-inputs.json"),
            "pre_build_manifest_sha256": sha(OUT / "pre-build-inputs.json"),
            "patch": str(OUT / "profile.diff"),
            "patch_sha256": sha(OUT / "profile.diff"),
            "profile": artifact["profile"],
            "prepare": str(OUT / "prepare.py"),
            "runner": str(OUT / "run.py"),
            "commands": [
                "python3 prepare.py",
                "python3 run.py build",
                "python3 replay.py",
                "python3 run.py checks",
                "python3 run.py dev-profile",
                "python3 run.py metadata",
                "python3 finalize.py",
            ],
            "environment": {
                "CARGO_HOME": "/home/rodrigo/Projetos/ox/.cache/ox/cargo-home",
                "CARGO_TARGET_DIR": str(ROOT / "target"),
                "cargo": "locked/offline",
                "toolchain": "1.99.1",
            },
            "method": "Use exact retained 389 manifest inputs from D12, validate all bytes before and after copy, apply sole dev package override, build real app/helpers and native/renderer test executables, freeze after native/renderer compile as in D12. New root/target/frozen must not preexist; rebase nominal script constants for another copy. Compare source bytes before output bytes.",
            "provenance": "D12 runtime patches, notices/licenses and four test sources are inherited unchanged; exact archive and pristine patch identities remain in D12-rebuild.json, linked by digest here.",
            "D12_rebuild": str(CONTROL / "D12-rebuild.json"),
            "D12_rebuild_sha256": sha(CONTROL / "D12-rebuild.json"),
            "limitations": "Requires retained D12 bytes and qualified offline Cargo dependencies. Source/config/command reproduction is delivered; byte-identical independent rebuild is not claimed. Canonical sources/profile/ADR unchanged; no promotion.",
        },
    )
    print(
        json.dumps(
            {
                "sources": 389,
                "delta": delta,
                "active_packages": len(current_graph),
                "backend_inputs": len(rows),
                "fixtures_exact": len(fixtures),
                "app_sha256": artifact["app_binary_sha256"],
            }
        )
    )


if __name__ == "__main__":
    main()
