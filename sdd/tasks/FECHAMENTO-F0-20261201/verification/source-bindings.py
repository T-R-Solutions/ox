"""Hash exact already-reviewed source lists; never discovers files or runs generators."""

import hashlib
import json
from datetime import UTC, datetime
from pathlib import Path

ROOT = Path("/home/rodrigo/Projetos/ox")
TASK = ROOT / "sdd/tasks/FECHAMENTO-F0-20261201"
OUT = TASK / "verification/current-source-bindings.json"
NAMES = ["exec/sources-before.json", "exec/sources-summary.json", "client/source-inputs.json"]
manifests = {}
manifest_identities = {}
for name in NAMES:
    path = TASK / name
    if not (path.resolve() == path.absolute()):
        raise AssertionError
    content = path.read_bytes()
    manifests[name] = json.loads(content)
    manifest_identities[name] = hashlib.sha256(content).hexdigest()

paths = sorted(set().union(*(set(m) for m in manifests.values())))
current = {}
for name in paths:
    path = ROOT / name
    if not (not Path(name).is_absolute() and ".." not in Path(name).parts):
        raise AssertionError
    if not (
        path.is_relative_to(ROOT / "application/crates")
        or path.is_relative_to(ROOT / "application/vendor/cryoglyph-0.1.0")
        or path.is_relative_to(ROOT / "application/vendor/png-0.18.1")
        or path.is_relative_to(
            ROOT
            / ".cache/ox/cargo-home/registry/src/index.crates.io-1949cf8c6b5b557f/iced_winit-0.14.1"
        )
        or (
            path
            in (
                ROOT / "application/Cargo.toml",
                ROOT / "application/Cargo.lock",
                ROOT / "application/rust-toolchain.toml",
            )
        )
    ):
        raise AssertionError(path)
    if not (path.resolve() == path.absolute()):
        raise AssertionError(path)
    current[name] = hashlib.sha256(path.read_bytes()).hexdigest()

changes = {
    name: [p for p, prior in source.items() if current[p] != prior]
    for name, source in manifests.items()
}
expected = {
    "exec/sources-before.json": [
        "application/crates/ox-app/tests/desktop.rs",
        "application/crates/ox-ui/examples/f0_measure.rs",
    ],
    "exec/sources-summary.json": ["application/crates/ox-app/tests/desktop.rs"],
    "client/source-inputs.json": ["application/crates/ox-app/tests/desktop.rs"],
}
for name in NAMES:
    if not (sorted(changes[name]) == sorted(expected[name])):
        raise AssertionError((name, changes[name]))
result = dict(
    observed_utc=datetime.now(UTC).isoformat(),
    command="python3 sdd/tasks/FECHAMENTO-F0-20261201/verification/source-bindings.py",
    scope="Exact union of the three preserved source manifests; no discovery, Git or executable run",
    source_manifest_sha256=manifest_identities,
    compared_entries={k: len(v) for k, v in manifests.items()},
    current_entries=len(current),
    differences=changes,
    explanations={
        "application/crates/ox-ui/examples/f0_measure.rs": "Measurement instrument repair and domain assertions; reviewed in r1; production unchanged",
        "application/crates/ox-app/tests/desktop.rs": "Native test/input/capture instrumentation and controlled producer-failure scenario; reviewed in r2/r3; production unchanged",
    },
    freshness_limit="Hashes identify current bytes of the listed sources/configuration/assets only. Hashing a list neither reruns its generator nor tests/builds/coverage/benchmarks; historical execution requires its own input/result bindings. No mutable application executable artifact is used as current material here.",
    sources=current,
)
OUT.write_text(json.dumps(result, indent=2) + "\n")
print(
    json.dumps(
        {k: v for k, v in result.items() if k not in ("sources", "source_manifest_sha256")},
        indent=2,
    )
)
