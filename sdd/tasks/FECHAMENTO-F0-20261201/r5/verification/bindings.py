"""Check current explicit D12/D12P paths, no directory discovery or rebuilding."""

import difflib
import hashlib
import json
import tomllib
from pathlib import Path

HERE = Path(__file__).resolve().parent
IMPL = HERE.parent / "implementation"
OPT = HERE.parents[1] / "r4/optimization"
CONTROL = Path("/tmp/ox-f0-r4-candidate-D12")
CANDIDATE = Path("/tmp/ox-f0-r5-candidate-D12P")


def read(path):
    if not (all(not p.is_symlink() for p in (path, *path.parents))):
        raise AssertionError
    return path.read_bytes()


def digest(path):
    return hashlib.sha256(read(path)).hexdigest()


def main():
    control = json.loads(read(OPT / "D12-pre-build-inputs.json"))
    candidate = json.loads(read(IMPL / "pre-build-inputs.json"))
    post = json.loads(read(IMPL / "post-build-bindings.json"))
    if not (len(control) == len(candidate) == 389 and post["source_inputs"] == candidate):
        raise AssertionError
    differences = []
    for path, expected in control.items():
        left = Path(path)
        if not (left.is_relative_to(CONTROL)):
            raise AssertionError
        right = CANDIDATE / left.relative_to(CONTROL)
        if str(right) not in candidate:
            raise AssertionError
        if not (digest(left) == expected and digest(right) == candidate[str(right)]):
            raise AssertionError
        if read(left) != read(right):
            differences.append(str(left.relative_to(CONTROL)))
    if not (differences == ["application/Cargo.toml"]):
        raise AssertionError
    left = tomllib.loads(read(CONTROL / "application/Cargo.toml").decode())
    right = tomllib.loads(read(CANDIDATE / "application/Cargo.toml").decode())
    if not (left["profile"]["dev"]["package"]["tiny-skia"] == {"opt-level": 3}):
        raise AssertionError
    if not (right["profile"]["dev"]["package"].pop("iced_tiny_skia") == {"opt-level": 3}):
        raise AssertionError
    if not (left == right):
        raise AssertionError
    patch = "".join(
        difflib.unified_diff(
            read(CONTROL / "application/Cargo.toml").decode().splitlines(True),
            read(CANDIDATE / "application/Cargo.toml").decode().splitlines(True),
            fromfile="D12/application/Cargo.toml",
            tofile="D12P/application/Cargo.toml",
        )
    )
    if not (patch.encode() == read(IMPL / "profile.diff")):
        raise AssertionError
    artifacts = []
    for root, directory, name in (
        (CONTROL, OPT, "D12-artifact.json"),
        (CANDIDATE, IMPL, "artifact.json"),
    ):
        artifact = json.loads(read(directory / name))
        for key in ("app_binary", "native_test_binary", "renderer_test_binary"):
            target = Path(artifact[key])
            if not (target.is_relative_to(root / "frozen")):
                raise AssertionError
            if not (digest(target) == artifact[key + "_sha256"]):
                raise AssertionError
        for name, expected in artifact["binary_sha256"].items():
            if not ("/" not in name and digest(root / "frozen" / name) == expected):
                raise AssertionError
        artifacts.append(artifact)
    if not (artifacts[0]["test_binary"] == artifacts[1]["test_binary"]):
        raise AssertionError
    if not (artifacts[0]["test_binary_sha256"] == artifacts[1]["test_binary_sha256"]):
        raise AssertionError
    for key in ("clone_lock_sha256", "native_source_sha256"):
        if not (artifacts[0][key] == artifacts[1][key]):
            raise AssertionError
    fixture_names = [name for name in artifacts[0]["binary_sha256"] if name != "ox"]
    if not (len(fixture_names) == 6):
        raise AssertionError
    if not (
        all(
            read(CONTROL / "frozen" / name) == read(CANDIDATE / "frozen" / name)
            for name in fixture_names
        )
    ):
        raise AssertionError
    profiles = {}
    for label, target in (("renderer-compile", "iced_tiny_skia"), ("native-compile", "desktop")):
        lines = read(IMPL / (label + ".log")).decode().splitlines()
        matches = [
            r
            for line in lines
            if line.startswith("{")
            for r in [json.loads(line)]
            if r.get("reason") == "compiler-artifact"
            and r.get("executable")
            and r["target"]["name"] == target
        ]
        (row,) = matches
        profiles[label] = row["profile"]
        if not (
            row["profile"]
            == artifacts[1]["test_compile_profiles"][
                "renderer-test" if label.startswith("renderer") else "native-desktop"
            ]
        ):
            raise AssertionError
    if not (profiles["renderer-compile"]["opt_level"] == "3"):
        raise AssertionError
    result = {
        "status": "CURRENT_BINDINGS_CHECKED",
        "control_paths": 389,
        "candidate_paths": 389,
        "byte_identical_inputs": 388,
        "changed": differences,
        "profile_diff_recomposed": True,
        "lockfile_toolchain_features_instrument_sources_unchanged": True,
        "renderer_and_native_test_compiler_profiles": profiles,
        "frozen_app_native_renderer_current_each_variant": True,
        "fixture_binaries_identical": fixture_names,
        "collector_binding_identical": True,
        "method": "Read each explicit source path from frozen manifests, compare current bytes and pre/post bindings, parse TOML and recompose diff; compare frozen binaries and compiler-artifact rows.",
        "limits": "No rebuild, no GUI claim, collector external bytes not read by this method. Effective normal dev dependency compiler profile awaited separately; test profile verified directly.",
    }
    (HERE / "bindings-independent.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
