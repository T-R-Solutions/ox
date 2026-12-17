"""Bind and publish final D14 source patches; no Cargo or GUI execution."""

import difflib
import hashlib
import json
import runpy
from pathlib import Path

OUT = Path(__file__).resolve().parent
ROOT = Path("/tmp/ox-f0-r5-candidate-D14")
BASE = Path("/tmp/ox-f0-r5-candidate-D13")
D12P = Path("/tmp/ox-f0-r5-candidate-D12P")
D12 = Path("/tmp/ox-f0-r4-candidate-D12")
CONTROL = OUT.parents[1] / "r4/optimization"


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def save(n, d):
    return (OUT / n).write_text(json.dumps(d, indent=2, ensure_ascii=False) + "\n")


def main():
    pre = json.loads((OUT / "D14-pre-build-inputs.json").read_text())
    base = json.loads((OUT / "D13-pre-build-inputs.json").read_text())
    control = json.loads((CONTROL / "D12-pre-build-inputs.json").read_text())
    if not (len(pre) == len(base) == len(control) == 389):
        raise AssertionError
    for manifest in (pre, base, control, json.loads((OUT / "pre-build-inputs.json").read_text())):
        if not (all((sha(p) == h for p, h in manifest.items()))):
            raise AssertionError
    changed = [
        str(Path(p).relative_to(ROOT))
        for p, h in pre.items()
        if base[str(BASE / Path(p).relative_to(ROOT))] != h
    ]
    if not (
        set(changed)
        == {"iced_tiny_skia-0.14.0/src/engine.rs", "iced_tiny_skia-0.14.0/src/f0_repaint.rs"}
    ):
        raise AssertionError
    original_changed = [
        str(Path(p).relative_to(ROOT))
        for p, h in pre.items()
        if control[str(D12 / Path(p).relative_to(ROOT))] != h
    ]
    if not (set(original_changed) == {"application/Cargo.toml", *changed}):
        raise AssertionError
    patches = []
    for rel in changed:
        old = (BASE / rel).read_text()
        new = (ROOT / rel).read_text()
        name = "D14-" + rel.replace("/", "_") + ".diff"
        (OUT / name).write_text(
            "".join(
                difflib.unified_diff(
                    old.splitlines(True),
                    new.splitlines(True),
                    fromfile="D13/" + rel,
                    tofile="D14/" + rel,
                )
            )
        )
        snapshot = "D14-final-" + ("engine.rs" if rel.endswith("/engine.rs") else "f0_repaint.rs")
        (OUT / snapshot).write_bytes((ROOT / rel).read_bytes())
        patches.append(
            {
                "path": str(OUT / name),
                "sha256": sha(OUT / name),
                "target": str(ROOT / rel),
                "target_sha256": sha(ROOT / rel),
                "base": str(BASE / rel),
                "base_sha256": sha(BASE / rel),
                "snapshot": str(OUT / snapshot),
            }
        )
    consolidated = []
    for rel in original_changed:
        name = "D14-consolidated-" + rel.replace("/", "_") + ".diff"
        (OUT / name).write_text(
            "".join(
                difflib.unified_diff(
                    (D12 / rel).read_text().splitlines(True),
                    (ROOT / rel).read_text().splitlines(True),
                    fromfile="D12/" + rel,
                    tofile="D14/" + rel,
                )
            )
        )
        consolidated.append(
            {
                "path": str(OUT / name),
                "sha256": sha(OUT / name),
                "base": str(D12 / rel),
                "base_sha256": sha(D12 / rel),
                "target": str(ROOT / rel),
                "target_sha256": sha(ROOT / rel),
            }
        )
    # Publish the exact final appended corpus rather than the earlier proposal.
    previous_tests = OUT / "D14-tests.rs"
    if not (OUT / "D14-proposed-tests.rs").exists():
        (OUT / "D14-proposed-tests.rs").write_bytes(previous_tests.read_bytes())
    final_test = (ROOT / "iced_tiny_skia-0.14.0/src/f0_repaint.rs").read_text()
    base_test = (BASE / "iced_tiny_skia-0.14.0/src/f0_repaint.rs").read_text()
    if not (final_test.startswith(base_test)):
        raise AssertionError
    previous_tests.write_text(final_test[len(base_test) :])
    save(
        "D14-source-deltas.json",
        {
            "inputs": 389,
            "relative_deltas_from_D13": changed,
            "relative_deltas_from_D12": original_changed,
            "D13_387_unchanged": True,
            "D12_386_unchanged": True,
            "D13_patches": patches,
            "D12_consolidated_patches": consolidated,
            "runtime": "Engine only; tests/oracles are cfg(test). D12P dev override retained unchanged.",
            "guards": "Integral rectangle Color alpha1, AAfalse, force_hq=false, actual transformed edges integer; clip_state bounds/address/dimensions current; every mask byte checked against exact inferred binary rectangle immediately before use.",
            "fallback": "Original D13 whole pipeline for failed guards; D2 reference remains exact for valid engine-generated masks. Adversarial exterior-mask D2/D13 negative separately preserved.",
        },
    )
    artifact = json.loads((OUT / "D14-artifact.json").read_text())
    for k in ("app_binary", "native_test_binary", "renderer_test_binary", "test_binary"):
        if not (sha(artifact[k]) == artifact[k + "_sha256"]):
            raise AssertionError
    save(
        "D14-final-bindings.json",
        {
            "source_inputs": pre,
            "candidate_389_current": True,
            "controls_D12_D12P_D13_389_current": True,
            "relative_deltas_from_D13": changed,
            "relative_deltas_from_D12": original_changed,
            "artifact": str(OUT / "D14-artifact.json"),
            "artifact_sha256": sha(OUT / "D14-artifact.json"),
            "frozen": {
                n: sha(ROOT / "frozen" / n)
                for n in [*artifact["binary_sha256"], "native-desktop", "renderer-test"]
            },
            "collector": {"path": artifact["test_binary"], "sha256": sha(artifact["test_binary"])},
        },
    )
    rows = [
        json.loads(line)
        for line in (OUT / "D14-native-compile.log").read_text().splitlines()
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
        "D14-native-profile-effective.json",
        {
            "renderer_normal": renderer,
            "app_normal": app,
            "renderer_test": artifact["test_compile_profiles"]["renderer-test"],
            "method": "Compiler-artifacts from native compile immediately preceding freeze; same sequence and xtest feature unification as D12/D13. No new profiling/build invocation.",
            "artifact": str(OUT / "D14-artifact.json"),
        },
    )
    graph_fn = runpy.run_path(str(OUT / "finalize.py"))["graph"]
    meta = json.loads((OUT / "D14-metadata.log").read_text())
    old = json.loads((CONTROL / "D12-metadata.log").read_text())
    graph = graph_fn(meta)
    if not (graph == graph_fn(old) == json.loads((OUT / "D13-graph.json").read_text())):
        raise AssertionError

    def licenses(m):
        return {p["name"] + "@" + p["version"]: p["license"] for p in m["packages"]}

    if not (licenses(meta) == licenses(old)):
        raise AssertionError
    save("D14-graph.json", graph)
    save(
        "D14-graph-summary.json",
        {
            "metadata": str(OUT / "D14-metadata.log"),
            "metadata_sha256": sha(OUT / "D14-metadata.log"),
            "control_metadata": str(CONTROL / "D12-metadata.log"),
            "control_metadata_sha256": sha(CONTROL / "D12-metadata.log"),
            "packages": len(graph),
            "versions_features_edges_licenses_equal_D12_D12P_D13": True,
            "nominal_local_paths_rebased": True,
            "limits": "No advisory refresh/download; graph equality is not raster or timing evidence.",
        },
    )
    prior = json.loads((OUT / "D13-backend-impact.json").read_text())
    backend = []
    for row in prior["source_inputs"]:
        path = ROOT / row["relative"]
        if not (sha(path) == row["D13_sha256"]):
            raise AssertionError
        backend.append(
            {
                "relative": row["relative"],
                "D14_path": str(path),
                "D14_sha256": sha(path),
                "equal_D13": True,
            }
        )
    fixtures = {}
    for name, row in prior["fixtures"].items():
        path = ROOT / "frozen" / name
        if not (sha(path) == row["D13_sha256"]):
            raise AssertionError
        fixtures[name] = {
            "D14_path": str(path),
            "D14_sha256": sha(path),
            "D13_sha256": row["D13_sha256"],
            "equal": True,
        }
    if not (len(backend) == 129 and len(fixtures) == 6):
        raise AssertionError
    save(
        "D14-backend-impact.json",
        {
            "source_inputs": backend,
            "fixtures": fixtures,
            "prior": str(OUT / "D13-backend-impact.json"),
            "prior_sha256": sha(OUT / "D13-backend-impact.json"),
            "normalized_graph_equal": True,
            "decision": "Only renderer fill eligibility/mask proof and cfg(test) corpus change;129 backend inputs and6 helpers remain identical. Retain backend/history observations within inherited limits, remeasure GUI.",
            "limits": "No fresh backend/history timing; no assertion that all possible linker effects disappear.",
        },
    )
    save(
        "D14-rebuild.json",
        {
            "candidate": "D14",
            "root": str(ROOT),
            "base_D13_manifest": str(OUT / "D13-pre-build-inputs.json"),
            "base_D13_manifest_sha256": sha(OUT / "D13-pre-build-inputs.json"),
            "base_D12_manifest": str(CONTROL / "D12-pre-build-inputs.json"),
            "base_D12_manifest_sha256": sha(CONTROL / "D12-pre-build-inputs.json"),
            "inputs": 389,
            "final_manifest": str(OUT / "D14-pre-build-inputs.json"),
            "final_manifest_sha256": sha(OUT / "D14-pre-build-inputs.json"),
            "source_deltas": str(OUT / "D14-source-deltas.json"),
            "source_deltas_sha256": sha(OUT / "D14-source-deltas.json"),
            "method": "Either copy389 exact D13 inputs then apply two final D13 patches, or copy389 exact D12 inputs then apply three consolidated D12 patches. All other input bytes are identical. For reconstruction from pristine renderer/tiny-skia, first apply the five runtime patches and test/config inputs in D12-rebuild.json, then the consolidated D12→D14 deltas. Build real bins/native/renderer in same order; freeze to new nominal directory. Final snapshots additionally allow byte-exact patch replay.",
            "D12_pristine_lineage": str(CONTROL / "D12-rebuild.json"),
            "D12_pristine_lineage_sha256": sha(CONTROL / "D12-rebuild.json"),
            "profile": artifact["profile"],
            "toolchain": "1.99.1",
            "cargo": "locked/offline",
            "runner": str(OUT / "run_d14.py"),
            "final_source_builder": str(OUT / "rebuild_d14.py"),
            "artifact": str(OUT / "D14-artifact.json"),
            "artifact_sha256": sha(OUT / "D14-artifact.json"),
            "limits": "No independently rebuilt byte-identical artifact claim; no canonical promotion. Diagnostic, profile-only and AA-only negatives remain retained.",
        },
    )
    print(
        json.dumps(
            {
                "D14_inputs": len(pre),
                "D12_consolidated_deltas": original_changed,
                "packages": len(graph),
                "backend_inputs": len(backend),
                "fixtures_equal": len(fixtures),
                "app_sha256": artifact["app_binary_sha256"],
            }
        )
    )


if __name__ == "__main__":
    main()
