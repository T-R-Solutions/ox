"""Finalize D13 source bindings and inherited graph/backend impact without Cargo."""

import hashlib
import json
import runpy
from pathlib import Path

OUT = Path(__file__).resolve().parent
ROOT = Path("/tmp/ox-f0-r5-candidate-D13")
BASE = Path("/tmp/ox-f0-r5-candidate-D12P")
CONTROL = OUT.parents[1] / "r4/optimization"


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def save(n, d):
    return (OUT / n).write_text(json.dumps(d, indent=2, ensure_ascii=False) + "\n")


def main():
    pre = json.loads((OUT / "D13-pre-build-inputs.json").read_text())
    base = json.loads((OUT / "pre-build-inputs.json").read_text())
    control = json.loads((CONTROL / "D12-pre-build-inputs.json").read_text())
    if not (len(pre) == len(base) == len(control) == 389):
        raise AssertionError
    for inputs in (pre, base, control):
        if not (all((sha(p) == h for p, h in inputs.items()))):
            raise AssertionError
    deltas = [
        str(Path(p).relative_to(ROOT))
        for p, h in pre.items()
        if base[str(BASE / Path(p).relative_to(ROOT))] != h
    ]
    if not (
        set(deltas)
        == {"iced_tiny_skia-0.14.0/src/engine.rs", "iced_tiny_skia-0.14.0/src/f0_repaint.rs"}
    ):
        raise AssertionError
    artifact = json.loads((OUT / "D13-artifact.json").read_text())
    for key in ("app_binary", "native_test_binary", "renderer_test_binary", "test_binary"):
        if not (sha(artifact[key]) == artifact[key + "_sha256"]):
            raise AssertionError
    save(
        "D13-final-bindings.json",
        {
            "source_inputs": pre,
            "candidate_389_current": True,
            "base_D12P_389_unchanged": True,
            "control_D12_389_unchanged": True,
            "D12P_relative_deltas": deltas,
            "D12_relative_deltas": ["application/Cargo.toml", *deltas],
            "artifact": str(OUT / "D13-artifact.json"),
            "artifact_sha256": sha(OUT / "D13-artifact.json"),
            "frozen": {
                n: sha(ROOT / "frozen" / n)
                for n in [*artifact["binary_sha256"], "native-desktop", "renderer-test"]
            },
            "collector": {"path": artifact["test_binary"], "sha256": sha(artifact["test_binary"])},
        },
    )
    rows = [
        json.loads(line)
        for line in (OUT / "D13-native-compile.log").read_text().splitlines()
        if line.startswith("{")
    ]
    (renderer,) = [
        r
        for r in rows
        if r.get("reason") == "compiler-artifact"
        and r["target"]["name"] == "iced_tiny_skia"
        and not r["profile"]["test"]
    ]
    (app,) = [
        r
        for r in rows
        if r.get("reason") == "compiler-artifact"
        and r["target"]["name"] == "ox"
        and not r["profile"]["test"]
    ]
    if not (renderer["profile"]["opt_level"] == "3" and app["profile"]["opt_level"] == "0"):
        raise AssertionError
    save(
        "D13-native-profile-effective.json",
        {
            "renderer_normal_dependency": renderer,
            "app_normal_bin": app,
            "renderer_test": artifact["test_compile_profiles"]["renderer-test"],
            "method": "Native compile output immediately precedes freeze, same D12 procedure with xtest unified. Immutable copied app is identified by pre/copy/post SHA256 in runner/bindings; mutable target is never used by GUI.",
            "artifact": str(OUT / "D13-artifact.json"),
        },
    )
    helper = runpy.run_path(str(OUT / "finalize.py"))
    meta = json.loads((OUT / "D13-metadata.log").read_text())
    old = json.loads((CONTROL / "D12-metadata.log").read_text())
    graph = helper["graph"](meta)
    if not (graph == helper["graph"](old) == json.loads((OUT / "graph.json").read_text())):
        raise AssertionError

    def licenses(m):
        return {p["name"] + "@" + p["version"]: p["license"] for p in m["packages"]}

    if not (licenses(meta) == licenses(old)):
        raise AssertionError
    save("D13-graph.json", graph)
    save(
        "D13-graph-summary.json",
        {
            "metadata": str(OUT / "D13-metadata.log"),
            "metadata_sha256": sha(OUT / "D13-metadata.log"),
            "control_metadata": str(CONTROL / "D12-metadata.log"),
            "control_metadata_sha256": sha(CONTROL / "D12-metadata.log"),
            "packages": len(graph),
            "D12_D12P_D13_normalized_equal": True,
            "versions_features_edges_licenses_equal": True,
            "paths_rebased_only": True,
            "limits": "No advisory refresh/download; package graph equality does not establish raster correctness or native performance.",
        },
    )
    previous = json.loads((OUT / "backend-impact.json").read_text())
    backend = []
    for row in previous["source_inputs"]:
        path = ROOT / row["relative"]
        if not (sha(path) == row["D12P_sha256"]):
            raise AssertionError
        backend.append(
            {
                "relative": row["relative"],
                "D13_path": str(path),
                "D13_sha256": sha(path),
                "equal_D12P": True,
            }
        )
    fixtures = {}
    for name, row in previous["fixture_binaries"].items():
        path = ROOT / "frozen" / name
        if not (sha(path) == row["D12P_sha256"]):
            raise AssertionError
        fixtures[name] = {
            "D13_path": str(path),
            "D13_sha256": sha(path),
            "D12P_sha256": row["D12P_sha256"],
            "equal": True,
        }
    if not (len(backend) == 129 and len(fixtures) == 6):
        raise AssertionError
    save(
        "D13-backend-impact.json",
        {
            "source_inputs": backend,
            "fixtures": fixtures,
            "prior": str(OUT / "backend-impact.json"),
            "prior_sha256": sha(OUT / "backend-impact.json"),
            "normalized_graph_equal": True,
            "decision": "D13 changes only renderer quad fill AA selection and regression tests; the 129 inherited backend inputs and six helpers are byte-identical to D12P. Retain earlier backend/history observations inside inherited scope and remeasure GUI.",
            "limits": "No new backend/history benchmark; source/dependency impact reasoning, not proof that every possible linker effect is absent.",
        },
    )
    save(
        "D13-rebuild.json",
        {
            "candidate": "D13",
            "root": str(ROOT),
            "base": str(BASE),
            "base_manifest": str(OUT / "pre-build-inputs.json"),
            "base_manifest_sha256": sha(OUT / "pre-build-inputs.json"),
            "candidate_manifest": str(OUT / "D13-pre-build-inputs.json"),
            "candidate_manifest_sha256": sha(OUT / "D13-pre-build-inputs.json"),
            "inputs": 389,
            "runtime_patch": str(OUT / "D13-iced_tiny_skia-0.14.0_src_engine.rs.diff"),
            "tests_patch": str(OUT / "D13-iced_tiny_skia-0.14.0_src_f0_repaint.rs.diff"),
            "profile": artifact["profile"],
            "commands": [
                "python3 prepare_d13.py",
                "python3 run_d13.py integral (initial test corpus before two tiling cases were appended; initial inputs retained separately)",
                "python3 run_d13.py build",
                "python3 replay_d13.py",
                "python3 run_d13.py checks",
                "python3 run_d13.py metadata",
                "python3 finalize_d13.py",
            ],
            "rebuild_method": "From 389 retained D12P manifest inputs create a new nominal root and apply the final engine/test patches, then build bins/native/renderer in order and freeze into a new directory. For a replay of final sources, use final patches rather than reconstructing intermediate test edit chronology. Rebase ROOT in scripts for another copy; preserve locked/offline cache and toolchain.",
            "environment": {
                "CARGO_HOME": "/home/rodrigo/Projetos/ox/.cache/ox/cargo-home",
                "CARGO_TARGET_DIR": "/tmp/ox-f0-r5-candidate-D12P/target",
                "toolchain": "1.99.1",
                "cargo": "locked/offline",
            },
            "profile_lineage": str(OUT / "rebuild.json"),
            "profile_lineage_sha256": sha(OUT / "rebuild.json"),
            "artifact": str(OUT / "D13-artifact.json"),
            "artifact_sha256": sha(OUT / "D13-artifact.json"),
            "limits": "Source/config/command reproducibility is delivered, not an independently rebuilt byte-identical binary. Control D12/D12P and diagnostic sources/frozens untouched; no promotion.",
        },
    )
    print(
        json.dumps(
            {
                "D13_sources": len(pre),
                "D12P_deltas": deltas,
                "packages": len(graph),
                "backend_inputs": len(backend),
                "fixtures_equal": len(fixtures),
                "app_sha256": artifact["app_binary_sha256"],
            }
        )
    )


if __name__ == "__main__":
    main()
