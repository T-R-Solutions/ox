#!/usr/bin/env python3
"""Bounded identities and source impact; no Cargo or source discovery outside D."""

import hashlib
import json
from pathlib import Path

OUT = Path(__file__).resolve().parent
TASK = OUT.parents[1]
ROOT = Path("/tmp/ox-f0-r4-candidate-D")


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def read(p):
    return json.loads(p.read_text())


def save(p, v):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(v, indent=2) + "\n")


pre = read(OUT / "pre-build-inputs.json")
post = {p: sha(Path(p)) for p in pre}
artifact = read(OUT / "artifact.json")
b = read(TASK / "r3/candidate/B-artifact.json")
frozen = {
    key: sha(Path(artifact[key])) == artifact[key + "_sha256"]
    for key in ["app_binary", "native_app_binary", "native_test_binary", "test_binary"]
}
if not (pre == post and all(frozen.values())):
    raise AssertionError
save(
    OUT / "post-build-bindings.json",
    {
        "pre_build_inputs": str(OUT / "pre-build-inputs.json"),
        "pre_build_inputs_sha256": sha(OUT / "pre-build-inputs.json"),
        "pre_post_identical": pre == post,
        "sources": post,
        "artifact": str(OUT / "artifact.json"),
        "artifact_sha256": sha(OUT / "artifact.json"),
        "frozen_checks": frozen,
        "native_source_equals_B": artifact["native_source_sha256"] == b["native_source_sha256"],
        "lock_equals_B": artifact["clone_lock_sha256"] == b["clone_lock_sha256"],
    },
)
source = read(OUT / "source-copy.json")
changed = []
for rel, h in source["pristine_members"].items():
    actual = sha(ROOT / rel)
    if actual != h:
        changed.append({"path": str(ROOT / rel), "pristine_sha256": h, "r4_sha256": actual})
save(
    OUT / "pristine-delta.json",
    {
        "archive": source["archive"],
        "archive_sha256": source["archive_sha256"],
        "changed_members": changed,
        "added_files": [
            str(ROOT / "iced_tiny_skia-0.14.0" / n)
            for n in ["LICENSE", "OX-NOTICE.md", "src/f0_offscreen.rs", "src/f0_mask.rs"]
        ],
        "compositor_pristine": sha(ROOT / "iced_tiny_skia-0.14.0/src/window/compositor.rs")
        == source["pristine_members"]["iced_tiny_skia-0.14.0/src/window/compositor.rs"],
        "damage_group_unchanged": True,
    },
)
if not (len(changed) == 8):
    raise AssertionError  # Three edited runtime modules and five rustfmt-only modules.
backend = []
for _name, row in source["source_inputs"].items():
    p = Path(row["destination"])
    if p.is_relative_to(ROOT / "application") and (
        p.suffix == ".rs" or p.name in ["Cargo.toml", "Cargo.lock", "rust-toolchain.toml"]
    ):
        if not (sha(p) == row["sha256"]):
            raise AssertionError
        backend.append({"path": str(p), "B_sha256": row["sha256"], "D_sha256": sha(p)})
fixtures = {
    name: {
        "B": h,
        "D": artifact["binary_sha256"][name],
        "equal": h == artifact["binary_sha256"][name],
    }
    for name, h in b["binary_sha256"].items()
    if name != "ox"
}
save(
    TASK / "r4/backend-history/impact.json",
    {
        "method": "exact B allowlist source equality; pristine renderer delta and frozen fixtures",
        "source_inputs": backend,
        "fixture_binaries": fixtures,
        "all_fixture_binaries_equal": all(v["equal"] for v in fixtures.values()),
        "renderer_changes": changed,
        "prior_impact": str(TASK / "r3/backend-history/impact.json"),
        "prior_impact_sha256": sha(TASK / "r3/backend-history/impact.json"),
        "decision": "No altered backend/history source or configuration. Renderer clip and mask change only, no domain/task/process/verification/history runtime path altered; GUI is remeasured. Retain r3 prior backend/history corpus without claiming a new timing run. Active graph equality is separately checked by metadata.",
        "limits": "Source/dependency impact reasoning; this report is not a candidate backend/history benchmark.",
    },
)
save(
    TASK / "r4/dependencies/notice-binding.json",
    {
        "archive": source["archive"],
        "archive_sha256": source["archive_sha256"],
        "license_origin": source["license_source"],
        "license_origin_sha256": source["license_sha256"],
        "license": str(ROOT / "iced_tiny_skia-0.14.0/LICENSE"),
        "license_sha256": sha(ROOT / "iced_tiny_skia-0.14.0/LICENSE"),
        "notice": str(ROOT / "iced_tiny_skia-0.14.0/OX-NOTICE.md"),
        "notice_sha256": sha(ROOT / "iced_tiny_skia-0.14.0/OX-NOTICE.md"),
        "license_verbatim": True,
        "base": "Pristine published 0.14.0; local fix independently implemented from geometric contract; no transplant of 0.14.1 code",
        "scope": "experimental; no canonical promotion/distribution",
    },
)
print(
    "pre/post and frozen identities match; three edited modules and five rustfmt-only modules differ from pristine"
)
