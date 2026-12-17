#!/usr/bin/env python3
import hashlib
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

OUT = Path(__file__).resolve().parent
ROOT = Path("/tmp/ox-f0-r4-candidate-D12")
TASK = OUT.parents[1]
REPO = TASK.parents[2]
TARGET = Path("/tmp/ox-f0-union-20261201-0ghmbk1h/application/target")
ENV = dict(os.environ, CARGO_HOME=str(REPO / ".cache/ox/cargo-home"), CARGO_TARGET_DIR=str(TARGET))
for k in ["RUSTFLAGS", "RUSTC_WRAPPER", "RUSTC_WORKSPACE_WRAPPER"]:
    if not (not ENV.get(k)):
        raise AssertionError(k)


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def save(n, d):
    (OUT / n).write_text(json.dumps(d, indent=2) + "\n")


def run(label, cmd, extra=None):
    if extra is None:
        extra = {}
    label = "D12-" + label
    start = time.monotonic()
    log_path = OUT / (label + ".log")
    receipt_path = OUT / (label + ".json")
    for destination in (log_path, receipt_path):
        if destination.exists() or destination.is_symlink():
            raise FileExistsError(destination)
    # A reservation race may retain our empty log, never truncate a peer.
    with log_path.open("xb") as f, receipt_path.open("x", encoding="utf-8") as receipt:
        p = subprocess.run(
            cmd,
            cwd=ROOT / "application",
            env=dict(ENV, **extra),
            stdout=f,
            stderr=subprocess.STDOUT,
        )
        d = {
            "command": cmd,
            "cwd": str(ROOT / "application"),
            "env": {
                k: ENV.get(k) for k in ["CARGO_HOME", "CARGO_TARGET_DIR", "RUSTFLAGS", "RUSTC_WRAPPER"]
            },
            "extra_env": extra,
            "exit": p.returncode,
            "elapsed_seconds": time.monotonic() - start,
        }
        receipt.write(json.dumps(d, indent=2) + "\n")
    print(json.dumps(d), flush=True)
    return p.returncode


def freeze():
    frozen = ROOT / "frozen"
    artifact_paths = (OUT / 'D12-artifact.json',)
    for destination in (frozen, *artifact_paths):
        if destination.exists() or destination.is_symlink():
            raise FileExistsError(destination)
    with artifact_paths[0].open("x", encoding="utf-8") as artifact_0:
        frozen.mkdir(exist_ok=False)
        names = [
            "ox",
            "local-task",
            "task-oracle",
            "held-task-oracle",
            "local-agent",
            "local-oracle",
            "local-plugin",
        ]
        hashes = {}
        for name in names:
            p = TARGET / "debug" / name
            digest = sha(p)
            shutil.copy2(p, frozen / name)
            if not (digest == sha(frozen / name) == sha(p)):
                raise AssertionError
            hashes[name] = digest
        rows = [
            json.loads(x)
            for x in (OUT / "D12-native-compile.log").read_text().splitlines()
            if x.startswith("{")
        ]
        p = next(
            Path(x["executable"])
            for x in rows
            if x.get("reason") == "compiler-artifact"
            and x.get("executable")
            and x["target"]["name"] == "desktop"
        )
        shutil.copy2(p, frozen / "native-desktop")
        rows = [
            json.loads(x)
            for x in (OUT / "D12-renderer-compile.log").read_text().splitlines()
            if x.startswith("{")
        ]
        renderer_test = next(
            Path(x["executable"])
            for x in rows
            if x.get("reason") == "compiler-artifact"
            and x.get("executable")
            and x["target"]["name"] == "iced_tiny_skia"
        )
        shutil.copy2(renderer_test, frozen / "renderer-test")
        old = json.loads((TASK / "r3/candidate/B-artifact.json").read_text())
        if not (sha(Path(old["test_binary"])) == old["test_binary_sha256"]):
            raise AssertionError
        d = dict(
            variant="D12",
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
                "OX_F0_OFFSCREEN_OUT": str(OUT / "D12-independent-output"),
                "OX_F0_OFFSCREEN_FONT": str(
                    ROOT / "application/vendor/cryoglyph-0.1.0/examples/Inter-Bold.ttf"
                ),
                "OX_F0_OFFSCREEN_STRATEGY": "grouped",
            },
            test_binary=old["test_binary"],
            test_binary_sha256=old["test_binary_sha256"],
            binary_sha256=hashes,
            clone_lock_sha256=sha(ROOT / "application/Cargo.lock"),
            native_source_sha256=sha(ROOT / "application/crates/ox-app/tests/desktop.rs"),
            profile=old["profile"],
            instrument=old["instrument"],
        )
        serialized = json.dumps(d, indent=2) + "\n"
        artifact_0.write(serialized)
        artifact_0.flush()


if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "offscreen":
        code = run(
            sys.argv[2],
            [
                "cargo",
                "test",
                "-p",
                "iced_tiny_skia",
                "--lib",
                "--locked",
                "--offline",
                "f0_",
                "--",
                "--nocapture",
            ],
            {
                "OX_F0_OFFSCREEN_OUT": str(OUT / "D12-offscreen"),
                "OX_F0_OFFSCREEN_FONT": str(
                    ROOT / "application/vendor/cryoglyph-0.1.0/examples/Inter-Bold.ttf"
                ),
                "OX_F0_OFFSCREEN_STRATEGY": "grouped",
            },
        )
    elif mode == "pipeline":
        code = run(
            sys.argv[2] if len(sys.argv) > 2 else "pipeline-expanded",
            [
                "cargo",
                "test",
                "-p",
                "iced_tiny_skia",
                "--lib",
                "--locked",
                "--offline",
                "f0_fill_mask_clip_pipeline_exact",
                "--",
                "--nocapture",
            ],
        )
    elif mode == "diag":
        diagnostic_binary = ROOT / "diagnostic-ox"
        diagnostic_artifact = OUT / 'diagnostic-artifact.json'
        for destination in (
            OUT / 'D12-diagnostic-build.log',
            OUT / 'D12-diagnostic-build.json',
            diagnostic_binary,
            diagnostic_artifact,
        ):
            if destination.exists() or destination.is_symlink():
                raise FileExistsError(destination)
        with (
            diagnostic_binary.open("x+b") as binary_stream,
            diagnostic_artifact.open("x", encoding="utf-8") as artifact_stream,
        ):
            code = run(
                "diagnostic-build",
                ["cargo", "build", "-p", "ox-app", "--bin", "ox", "--locked", "--offline"],
            )
            if code == 0:
                source = TARGET / "debug/ox"
                before = sha(source)
                with source.open("rb") as source_stream:
                    shutil.copyfileobj(source_stream, binary_stream)
                binary_stream.flush()
                binary_stream.seek(0)
                digest = hashlib.sha256(binary_stream.read()).hexdigest()
                if not (before == digest == sha(source)):
                    raise AssertionError
                metadata = source.stat()
                os.fchmod(binary_stream.fileno(), metadata.st_mode)
                os.utime(binary_stream.fileno(), ns=(metadata.st_atime_ns, metadata.st_mtime_ns))
                artifact_stream.write(
                    json.dumps({"app_binary": str(diagnostic_binary), "sha256": digest}, indent=2)
                    + "\n"
                )
                artifact_stream.flush()
    elif mode == "build":
        code = run("build", ["cargo", "build", "--workspace", "--bins", "--locked", "--offline"])
        if code == 0:
            code = run(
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
            )
        if code == 0:
            code = run(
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
            )
        if code == 0:
            freeze()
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
    elif mode == "checks":
        code = 0
        for label, cmd in [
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
            code = max(code, run(label, cmd))
    else:
        raise ValueError(mode)
    sys.exit(code)
