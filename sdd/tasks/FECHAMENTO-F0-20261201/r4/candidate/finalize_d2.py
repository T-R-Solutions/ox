#!/usr/bin/env python3
import difflib
import hashlib
import json
import tarfile
from pathlib import Path

OUT = Path(__file__).resolve().parent
TASK = OUT.parents[1]
ROOT = Path("/tmp/ox-f0-r4-candidate-D2")


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def read(p):
    return json.loads(p.read_text())


def save(p, d):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(d, indent=2) + "\n")


inputs = {
    str(p): sha(p)
    for root in [ROOT / "application", ROOT / "iced_winit-0.14.1", ROOT / "iced_tiny_skia-0.14.0"]
    for p in root.rglob("*")
    if p.is_file()
}
save(
    OUT / "D2-source-inputs.json",
    {
        "root": str(ROOT),
        "inputs": inputs,
        "method": "exact new candidate roots, no target/cache/git traversal",
        "status": "corrected source after offline tests; not frozen GUI runtime",
    },
)
for n in ["f0_offscreen.rs", "f0_mask.rs", "f0_text_damage.rs"]:
    (TASK / "r4/equivalence" / ("D2-" + n)).write_bytes(
        (ROOT / "iced_tiny_skia-0.14.0/src" / n).read_bytes()
    )
with tarfile.open("/tmp/ox-f0-r3-origin-iN6qcGOQ/iced_tiny_skia-0.14.0.crate", "r:gz") as a:
    for n in ["src/lib.rs", "src/layer.rs", "src/engine.rs"]:
        before = a.extractfile("iced_tiny_skia-0.14.0/" + n).read().decode()
        after = (ROOT / "iced_tiny_skia-0.14.0" / n).read_text()
        (OUT / ("D2-" + n.replace("/", "_") + ".diff")).write_text(
            "".join(
                difflib.unified_diff(
                    before.splitlines(True),
                    after.splitlines(True),
                    fromfile="pristine-0.14.0/" + n,
                    tofile="D2/" + n,
                )
            )
        )


def normalized(raw):
    byid = {p["id"]: p for p in raw["packages"]}

    def key(identity):
        return byid[identity]["name"] + "@" + byid[identity]["version"]

    return {
        key(n["id"]): dict(
            features=sorted(n["features"]),
            dependencies=sorted(key(x) for x in n["dependencies"]),
            edges=sorted(
                [
                    dict(name=x["name"], package=key(x["pkg"]), kinds=x["dep_kinds"])
                    for x in n["deps"]
                ],
                key=lambda x: (x["name"], x["package"]),
            ),
        )
        for n in raw["resolve"]["nodes"]
    }


b = read(TASK / "r3/candidate/B-metadata.log")
d = read(OUT / "D2-metadata.log")
graphs = {"B": normalized(b), "D2": normalized(d)}
if not (graphs["B"] == graphs["D2"]):
    raise AssertionError
if not (
    sorted((p["name"], p["version"], p["license"]) for p in b["packages"])
    == sorted((p["name"], p["version"], p["license"]) for p in d["packages"])
):
    raise AssertionError
save(TASK / "r4/dependencies/graphs.json", graphs)
save(
    TASK / "r4/dependencies/graph-summary.json",
    {
        "packages": {k: len(v) for k, v in graphs.items()},
        "B_equals_D2": True,
        "licenses_identical": True,
        "inputs": {
            str(p): sha(p)
            for p in [
                TASK / "r3/candidate/B-metadata.log",
                OUT / "D2-metadata.log",
                TASK / "r3/dependencies/rustsec-review.json",
            ]
        },
        "normalization": "name/version, all active Linux features, dependency edges/kind/target; path identity excluded",
        "advisories": "No new acquisition. Prior r3 review retained for identical graph; ttf-parser 0.25.1 unmaintained disposition unchanged. Not a current online advisory check.",
        "lock_B_equals_D2": sha(ROOT / "application/Cargo.lock")
        == read(TASK / "r3/candidate/B-artifact.json")["clone_lock_sha256"],
    },
)
checks = {}
for label in [
    "metadata-negative",
    "metadata-corrected",
    "metadata",
    "fmt",
    "check",
    "clippy",
    "test",
]:
    p = OUT / ("D2-" + label + ".json")
    checks[label] = dict(
        read(p), record=str(p), record_sha256=sha(p), log_sha256=sha(p.with_suffix(".log"))
    )
save(
    OUT / "handoff.json",
    {
        "task": "FECHAMENTO-F0-20261201 r4 T22\u2013T26",
        "root": str(ROOT),
        "source_manifest": str(OUT / "D2-source-inputs.json"),
        "source_manifest_sha256": sha(OUT / "D2-source-inputs.json"),
        "D_frozen_artifact": str(OUT / "D-artifact.json"),
        "D_frozen_preserved": True,
        "D2_GUI_frozen": False,
        "source_runtime_delta": "D2 equals D engine/lib runtime; layer additionally invalidates old/new effective text placements on transform or clip change. Five D formatting-only modules restored pristine. D2 cfgtest adds metadata negative/control and explicit primitive clip oracle.",
        "checks": checks,
        "fmt_failure": "Inherited B application ox-ui/src/desktop.rs OX_F0_WIDTH/HEIGHT one-line instrumentation; no logic failure. Format only this source in successor before final freeze.",
        "negative": "16 Group/Cached text transform-only/clip-only cases have groups=0 and 432\u20133872 divergent pixels on uncorrected D layer; corrected D2 all zero in 4 scales.",
        "handoff_T24": "D mask optimization is exact locally but native D diagnostics fail. Measure quad stages then eliminate raster redundancy without altering regions/order/mask None/shadow/alpha semantics. Extra-high implementer owns new D3 and r4/optimization; no D/D2 changes.",
        "limitations": "D2 workspace tests skip native ignored tests. GUI and 12-cell budget remain root responsibility; no promotion. No claim of exhaustive renderer equivalence.",
    },
)
save(
    TASK / "r4/equivalence/summary.json",
    {
        "variant": "D2 source",
        "tests_passed": 6,
        "affine_scales": [1.0, 1.25, 1.5, 2.0],
        "grouped_full_diff_pixels": [0, 0, 0, 0],
        "explicit_geometry_diff_pixels": [0, 0, 0, 0],
        "changed_primitive_group_cache": "8 cases, Group/Cached each 4 scales, exact",
        "text_group_cache_metadata": "16 cases, Group/Cached \u00d7 transform-only/clip-only \u00d74 scales; negative observed before patch; corrected exact",
        "mask": "entire buffers after repeated, large/small/disjoint/negative/fractional/empty/edge transitions, resize and external residue reset; original fill_path retained",
        "inputs": {
            str(p): sha(p)
            for p in [
                OUT / "D2-metadata-negative.log",
                OUT / "D2-metadata-corrected.log",
                OUT / "D2-source-inputs.json",
            ]
        },
        "limits": "finite offscreen corpus; D2 is not GUI frozen candidate; native pixel/focus/Shift+Tab need independent root collection",
    },
)
print("D2 allowlist, handoff, source deltas, graph comparison and offscreen summary ready")
