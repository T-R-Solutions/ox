"""Offline D12P build, checks and immutable artifact publication."""

import hashlib
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

OUT = Path(__file__).resolve().parent
ROOT = Path("/tmp/ox-f0-r5-candidate-D14")
REPO = OUT.parents[4]
CONTROL = OUT.parents[1] / "r4/optimization"
TARGET = Path("/tmp/ox-f0-r5-candidate-D12P/target")
ENV = dict(os.environ, CARGO_HOME=str(REPO / ".cache/ox/cargo-home"), CARGO_TARGET_DIR=str(TARGET))
for key in ("RUSTFLAGS", "RUSTC_WRAPPER", "RUSTC_WORKSPACE_WRAPPER"):
    if not (not ENV.get(key)):
        raise AssertionError(key)


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def save(name, data):
    with (OUT / name).open("x", encoding="utf-8") as destination:
        destination.write(json.dumps(data, indent=2, ensure_ascii=False) + "\n")


def bindings():
    pre = json.loads((OUT / "D14-pre-build-inputs.json").read_text())
    post = {path: sha(path) for path in pre}
    if not (pre == post):
        raise AssertionError
    return post


def run(label, command, extra=None):
    log_path = OUT / ('D14-' + label + ".log")
    receipt_path = OUT / ('D14-' + label + ".json")
    for destination in (log_path, receipt_path):
        if destination.exists() or destination.is_symlink():
            raise FileExistsError(destination)
    with log_path.open("xb") as log, receipt_path.open("x", encoding="utf-8") as receipt:
        bindings()
        start = time.monotonic()
        result = subprocess.run(
            command,
            cwd=ROOT / "application",
            env=dict(ENV, **(extra or {})),
            stdout=log,
            stderr=subprocess.STDOUT,
        )
        data = {
            "command": command,
            "cwd": str(ROOT / "application"),
            "env": {
                k: ENV.get(k)
                for k in (
                    "CARGO_HOME",
                    "CARGO_TARGET_DIR",
                    "RUSTFLAGS",
                    "RUSTC_WRAPPER",
                    "RUSTC_WORKSPACE_WRAPPER",
                )
            },
            "extra_env": extra or {},
            "exit": result.returncode,
            "elapsed_seconds": time.monotonic() - start,
            "source_bindings_equal_after": bindings()
            == json.loads((OUT / "D14-pre-build-inputs.json").read_text()),
        }
        receipt.write(json.dumps(data, indent=2, ensure_ascii=False) + "\n")
    print(json.dumps(data), flush=True)
    return result.returncode


def test_executable(label, target):
    rows = [
        json.loads(line)
        for line in (OUT / ("D14-" + label + ".log")).read_text().splitlines()
        if line.startswith("{")
    ]
    (artifact,) = [
        row
        for row in rows
        if row.get("reason") == "compiler-artifact"
        and row.get("executable")
        and row["target"]["name"] == target
    ]
    return Path(artifact["executable"]), artifact["profile"]


def freeze():
    frozen = ROOT / "frozen"
    artifact_path = OUT / 'D14-artifact.json'
    post_path = OUT / 'D14-post-build-bindings.json'
    for destination in (frozen, artifact_path, post_path):
        if destination.exists() or destination.is_symlink():
            raise FileExistsError(destination)
    with (
        artifact_path.open("x", encoding="utf-8") as artifact_stream,
        post_path.open("x", encoding="utf-8") as post_stream,
    ):
        frozen.mkdir(exist_ok=False)
        hashes = {}
        for name in (
            "ox",
            "local-task",
            "task-oracle",
            "held-task-oracle",
            "local-agent",
            "local-oracle",
            "local-plugin",
        ):
            src = TARGET / "debug" / name
            before = sha(src)
            shutil.copy2(src, frozen / name)
            if not (before == sha(src) == sha(frozen / name)):
                raise AssertionError
            hashes[name] = before
        profiles = {}
        for label, target, name in (
            ("native-compile", "desktop", "native-desktop"),
            ("renderer-compile", "iced_tiny_skia", "renderer-test"),
        ):
            src, profile = test_executable(label, target)
            if not (src.is_relative_to(TARGET)):
                raise AssertionError
            before = sha(src)
            shutil.copy2(src, frozen / name)
            if not (before == sha(src) == sha(frozen / name)):
                raise AssertionError
            profiles[name] = profile
        if not (profiles["renderer-test"]["opt_level"] == "3"):
            raise AssertionError(profiles)
        old = json.loads((CONTROL / "D12-artifact.json").read_text())
        if not (sha(old["test_binary"]) == old["test_binary_sha256"]):
            raise AssertionError
        data = dict(old)
        data.update(
            variant="D14",
            application=str(ROOT / "application"),
            app_binary=str(frozen / "ox"),
            app_binary_sha256=hashes["ox"],
            native_app_binary=str(frozen / "ox"),
            native_app_binary_sha256=hashes["ox"],
            native_test_binary=str(frozen / "native-desktop"),
            native_test_binary_sha256=sha(frozen / "native-desktop"),
            native_env={"OX_F0_BINARY": str(frozen / "ox")},
            renderer_test_binary=str(frozen / "renderer-test"),
            renderer_test_binary_sha256=sha(frozen / "renderer-test"),
            renderer_test_env={
                "OX_F0_OFFSCREEN_OUT": str(ROOT / "rendered"),
                "OX_F0_OFFSCREEN_FONT": str(
                    ROOT / "application/vendor/cryoglyph-0.1.0/examples/Inter-Bold.ttf"
                ),
                "OX_F0_OFFSCREEN_STRATEGY": "grouped",
            },
            binary_sha256=hashes,
            clone_lock_sha256=sha(ROOT / "application/Cargo.lock"),
            native_source_sha256=sha(ROOT / "application/crates/ox-app/tests/desktop.rs"),
            profile="experimental dev; tiny-skia opt-level=3; iced_tiny_skia opt-level=3; test profile inherits package override",
            test_compile_profiles=profiles,
            control_artifact=str(CONTROL / "D12-artifact.json"),
        )
        artifact_stream.write(json.dumps(data, indent=2, ensure_ascii=False) + "\n")
        artifact_stream.flush()
        post_stream.write(
            json.dumps(
                {
                    "source_inputs": bindings(),
                    "all_unchanged_since_pre_build": True,
                    "artifact": str(OUT / "D14-artifact.json"),
                    "artifact_sha256": sha(OUT / "D14-artifact.json"),
                    "binary_sha256": {
                        p.name: sha(p)
                        for p in [frozen / name for name in [*hashes, "native-desktop", "renderer-test"]]
                    },
                    "collector": {"path": data["test_binary"], "sha256": sha(data["test_binary"])},
                },
                indent=2,
                ensure_ascii=False,
            )
            + "\n"
        )
    print("FROZEN " + str(OUT / "D14-artifact.json"), flush=True)


if __name__ == "__main__":
    mode = sys.argv[1]
    code = 0
    if mode == "build":
        for label, command in [
            ("build", ["cargo", "build", "--workspace", "--bins", "--locked", "--offline"]),
            (
                "native-compile",
                [
                    "cargo",
                    "test",
                    "-p",
                    "ox-app",
                    "--test",
                    "desktop",
                    "--locked",
                    "--offline",
                    "--no-run",
                    "--message-format=json",
                ],
            ),
            (
                "renderer-compile",
                [
                    "cargo",
                    "test",
                    "-p",
                    "iced_tiny_skia",
                    "--lib",
                    "--locked",
                    "--offline",
                    "--no-run",
                    "--message-format=json",
                ],
            ),
        ]:
            code = run(label, command)
            if code:
                break
        if not code:
            freeze()
    elif mode == "checks":
        for label, command in [
            ("fmt", ["cargo", "fmt", "--all", "--", "--check"]),
            ("check", ["cargo", "check", "--workspace", "--all-targets", "--locked", "--offline"]),
            (
                "clippy",
                [
                    "cargo",
                    "clippy",
                    "--workspace",
                    "--all-targets",
                    "--locked",
                    "--offline",
                    "--",
                    "-D",
                    "warnings",
                ],
            ),
            ("test", ["cargo", "test", "--workspace", "--locked", "--offline"]),
        ]:
            code = max(code, run(label, command))
    elif mode == "metadata":
        code = run(
            "metadata",
            [
                "cargo",
                "metadata",
                "--format-version",
                "1",
                "--filter-platform",
                "x86_64-unknown-linux-gnu",
                "--locked",
                "--offline",
            ],
        )
    elif mode == "integral":
        code = run(
            "opaque-qualified",
            [
                "cargo",
                "test",
                "-p",
                "iced_tiny_skia",
                "--lib",
                "--locked",
                "--offline",
                "f0_opaque_",
                "--",
                "--nocapture",
                "--test-threads=1",
            ],
        )
    elif mode == "workspace-short-temp":
        code = run(
            "test-relocated-short-temp",
            ["cargo", "test", "--workspace", "--locked", "--offline"],
            {"CARGO_INCREMENTAL": "0", "TMPDIR": "/tmp"},
        )
    elif mode == "workspace-after-relocation":
        temporary = REPO / "application/target/ox-f0-r5-relocated-build/verification-tmp"
        temporary.mkdir(exist_ok=True)
        code = run(
            "test-after-relocation",
            ["cargo", "test", "--workspace", "--locked", "--offline"],
            {"CARGO_INCREMENTAL": "0", "TMPDIR": str(temporary)},
        )
    elif mode == "workspace-no-incremental":
        code = run(
            "test-no-incremental",
            ["cargo", "test", "--workspace", "--locked", "--offline"],
            {"CARGO_INCREMENTAL": "0"},
        )
    elif mode == "proof":
        code = run(
            "inherited-proof",
            [
                "cargo",
                "test",
                "-p",
                "iced_tiny_skia",
                "--lib",
                "--locked",
                "--offline",
                "f0_opaque_inherited_exterior_mask_negative",
                "--",
                "--nocapture",
                "--test-threads=1",
            ],
        )
    elif mode == "dev-profile":
        code = run(
            "dev-profile",
            [
                "cargo",
                "build",
                "--workspace",
                "--bins",
                "--locked",
                "--offline",
                "--message-format=json",
            ],
        )
    else:
        raise ValueError(mode)
    sys.exit(code)
