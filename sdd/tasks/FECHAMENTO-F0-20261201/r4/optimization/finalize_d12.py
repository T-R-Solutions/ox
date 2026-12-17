import difflib
import hashlib
import json
import tarfile
import tomllib
from pathlib import Path

OUT = Path(__file__).resolve().parent
ROOT = Path("/tmp/ox-f0-r4-candidate-D12")
BASE = Path("/tmp/ox-f0-r4-candidate-D2")
D = Path("/tmp/ox-f0-r4-candidate-D")
TASK = OUT.parents[1]


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def save(n, d):
    return (OUT / n).write_text(json.dumps(d, indent=2, ensure_ascii=False) + "\n")


pre = json.loads((OUT / "D12-pre-build-inputs.json").read_text())
post = {p: sha(p) for p in pre}
if not (pre == post):
    raise AssertionError
art = json.loads((OUT / "D12-artifact.json").read_text())
for key in ["app_binary", "native_test_binary", "renderer_test_binary", "test_binary"]:
    if not (sha(art[key]) == art[key + "_sha256"]):
        raise AssertionError(key)
save(
    "D12-post-build-bindings.json",
    {
        "source_inputs": post,
        "all_unchanged_since_pre_build": True,
        "artifact": str(OUT / "D12-artifact.json"),
        "artifact_sha256": sha(OUT / "D12-artifact.json"),
        "frozen_app_sha256": art["app_binary_sha256"],
        "frozen_native_test_sha256": art["native_test_binary_sha256"],
        "frozen_renderer_test_sha256": art["renderer_test_binary_sha256"],
        "collector_sha256": art["test_binary_sha256"],
        "binary_sha256": {n: sha(ROOT / "frozen" / n) for n in art["binary_sha256"]},
    },
)
for rel in ["src/engine.rs", "src/lib.rs"]:
    before = (BASE / "iced_tiny_skia-0.14.0" / rel).read_text()
    after = (ROOT / "iced_tiny_skia-0.14.0" / rel).read_text()
    (OUT / ("D12-renderer-" + rel.replace("/", "_") + ".diff")).write_text(
        "".join(
            difflib.unified_diff(
                before.splitlines(True),
                after.splitlines(True),
                fromfile="D2/iced_tiny_skia-0.14.0/" + rel,
                tofile="D12/iced_tiny_skia-0.14.0/" + rel,
            )
        )
    )
origin = json.loads((OUT / "D5-tiny-skia-origin.json").read_text())
archive = Path(origin["pristine_archive"])
if not (sha(archive) == origin["archive_sha256"]):
    raise AssertionError
with tarfile.open(archive) as tf:
    for rel in ["src/painter.rs", "src/pipeline/blitter.rs"]:
        before = tf.extractfile("tiny-skia-0.11.4/" + rel).read().decode()
        after = (ROOT / "tiny-skia-0.11.4" / rel).read_text()
        (OUT / ("D12-tiny-skia-" + rel.replace("/", "_") + ".diff")).write_text(
            "".join(
                difflib.unified_diff(
                    before.splitlines(True),
                    after.splitlines(True),
                    fromfile="tiny-skia-0.11.4-pristine/" + rel,
                    tofile="D12/tiny-skia-0.11.4/" + rel,
                )
            )
        )
origin.update(
    candidate="D12",
    license_file=str(ROOT / "tiny-skia-0.11.4/LICENSE"),
    license_sha256=sha(ROOT / "tiny-skia-0.11.4/LICENSE"),
    modified_source=["src/painter.rs", "src/pipeline/blitter.rs"],
)
save("D12-tiny-skia-origin.json", origin)
(OUT / "D12-f0_repaint.rs").write_bytes(
    (ROOT / "iced_tiny_skia-0.14.0/src/f0_repaint.rs").read_bytes()
)
# Recompose the active Linux graph from the actual final metadata, not a manifest guess.
meta = json.loads((OUT / "D12-metadata.log").read_text())
base_meta = json.loads((TASK / "r4/candidate/D2-metadata.log").read_text())


def graph(meta):
    keys = {p["id"]: p["name"] + "@" + p["version"] for p in meta["packages"]}
    out = {}
    for n in meta["resolve"]["nodes"]:
        edges = []
        for e in n["deps"]:
            kinds = sorted(
                [{"kind": v["kind"], "target": v["target"]} for v in e["dep_kinds"]],
                key=lambda x: json.dumps(x, sort_keys=True),
            )
            edges.append({"name": e["name"], "package": keys[e["pkg"]], "kinds": kinds})
        out[keys[n["id"]]] = {
            "features": sorted(n["features"]),
            "dependencies": sorted(keys[x] for x in n["dependencies"]),
            "edges": sorted(edges, key=lambda x: (x["name"], x["package"])),
        }
    return dict(sorted(out.items()))


g = graph(meta)
old = graph(base_meta)
if not (g == old):
    raise AssertionError


def licenses(m):
    return {p["name"] + "@" + p["version"]: p["license"] for p in m["packages"]}


if not (licenses(meta) == licenses(base_meta)):
    raise AssertionError
save("D12-graph.json", g)
source_changes = []
old_p = {p["name"] + "@" + p["version"]: p for p in base_meta["packages"]}
for p in meta["packages"]:
    k = p["name"] + "@" + p["version"]
    a = old_p[k]
    if a["source"] != p["source"]:
        source_changes.append(
            {
                "package": k,
                "D2_source": a["source"],
                "D12_source": p["source"],
                "D12_manifest": p["manifest_path"],
            }
        )
if not ([x["package"] for x in source_changes] == ["tiny-skia@0.11.4"]):
    raise AssertionError
save(
    "D12-graph-summary.json",
    {
        "metadata": str(OUT / "D12-metadata.log"),
        "metadata_sha256": sha(OUT / "D12-metadata.log"),
        "metadata_command_record": str(OUT / "D12-metadata.json"),
        "baseline_metadata": str(TASK / "r4/candidate/D2-metadata.log"),
        "baseline_metadata_sha256": sha(TASK / "r4/candidate/D2-metadata.log"),
        "packages": len(g),
        "D2_equals_D12_normalized": True,
        "licenses_identical": True,
        "source_identity_changes": source_changes,
        "normalization": "name/version; every active Linux feature; dependency edges with names, kind and target; source/path identity recorded separately",
        "versions_added": [],
        "packages_added": [],
        "dependency_edges_changed": [],
        "limit": "Not an advisory refresh or native timing observation; known same-version source patch is separately attributed.",
    },
)
impact = json.loads((TASK / "r4/backend-history/impact.json").read_text())
rows = []
for row in impact["source_inputs"]:
    rel = Path(row["path"]).relative_to(D)
    a = BASE / rel
    b = ROOT / rel
    rows.append(
        {
            "relative": str(rel),
            "D2_path": str(a),
            "D2_sha256": sha(a),
            "D12_path": str(b),
            "D12_sha256": sha(b),
            "equal": sha(a) == sha(b),
        }
    )
if not (len(rows) == 129):
    raise AssertionError
changed = [r["relative"] for r in rows if not r["equal"]]
if not (
    set(changed)
    == {
        "application/Cargo.toml",
        "application/Cargo.lock",
        "application/crates/ox-ui/src/desktop.rs",
    }
):
    raise AssertionError(changed)
# Configuration delta is only the same-version local renderer dependency source.
a = tomllib.loads((BASE / "application/Cargo.toml").read_text())
b = tomllib.loads((ROOT / "application/Cargo.toml").read_text())
if not (b["patch"]["crates-io"].pop("tiny-skia") == {"path": "../tiny-skia-0.11.4"}):
    raise AssertionError
if not (a == b):
    raise AssertionError
fixtures = {}
for name, old_hashes in impact["fixture_binaries"].items():
    h = sha(ROOT / "frozen" / name)
    fixtures[name] = {
        "path": str(ROOT / "frozen" / name),
        "D2_via_equal_D_baseline_sha256": old_hashes["D"],
        "D12_sha256": h,
        "equal": h == old_hashes["D"],
    }
if not (len(fixtures) == 6 and all(v["equal"] for v in fixtures.values())):
    raise AssertionError
examples = []
for rel in [
    "application/crates/ox-ui/examples/f0_measure.rs",
    "application/crates/ox-verification/examples/history_measure.rs",
]:
    a = BASE / rel
    b = ROOT / rel
    if not (sha(a) == sha(b)):
        raise AssertionError
    examples.append(
        {"D12_path": str(b), "D12_sha256": sha(b), "D2_path": str(a), "D2_sha256": sha(a)}
    )


def reachable(root):
    seen = set()
    todo = [root]
    while todo:
        k = todo.pop()
        if k in seen:
            continue
        seen.add(k)
        todo.extend(g[k]["dependencies"])
    return sorted(seen)


backend = {
    "method": "Exact 129-source allowlist inherited from r4 impact; current D2/D12 bytes, six frozen fixture hashes and final active Linux graph; no benchmark execution",
    "source_inputs": rows,
    "changed_source_inputs": changed,
    "configuration_delta": "Only Cargo patch tiny-skia 0.11.4 registry -> identical-version local source; normalized package/features/edges/licenses unchanged. desktop.rs is prior rustfmt-only instrumentation formatting.",
    "fixture_binaries": fixtures,
    "all_six_fixture_binaries_equal": True,
    "examples": examples,
    "f0_measure_boundary": "Unchanged example invokes local_task::Controller execute/verify, Runtime spawn/cancel and verification Engine; no GUI renderer is instantiated by that measured loop. ox-ui still has renderer dependencies, so graph presence alone is not a claim of a renderer-free package.",
    "history_measure_boundary": "Unchanged example uses ox_verification::engine Check/Engine, admission and retained input history; no GUI.",
    "history_reachable_packages": reachable("ox-verification@0.1.0"),
    "history_reaches_tiny_skia": "tiny-skia@0.11.4" in reachable("ox-verification@0.1.0"),
    "graph_summary": str(OUT / "D12-graph-summary.json"),
    "prior_impact": str(TASK / "r4/backend-history/impact.json"),
    "prior_impact_sha256": sha(TASK / "r4/backend-history/impact.json"),
    "decision": "Retain prior backend/history corpus by unchanged executed sources, fixtures and relevant dependency features/edges. Remeasure GUI. This is source/dependency impact reasoning, not new backend/history timings or proof that build/linker effects are absent.",
    "limits": "No backend/history benchmark reexecution; no advisory refresh; GUI acceptance remains separate. Whole application renderer sources and tiny-skia output code did change.",
}
save("D12-backend-impact.json", backend)
print(
    json.dumps(
        {
            "sources_bound": len(post),
            "packages": len(g),
            "source_identity_changes": source_changes,
            "backend_sources": len(rows),
            "fixture_equal": len(fixtures),
            "source_changes": changed,
            "app_sha256": art["app_binary_sha256"],
            "renderer_test_sha256": art["renderer_test_binary_sha256"],
        }
    )
)
