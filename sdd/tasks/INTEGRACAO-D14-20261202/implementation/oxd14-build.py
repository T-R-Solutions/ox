import difflib
import hashlib
import json
import os
import shutil
import stat
import subprocess
import sys as sys
import time
import tomllib
from pathlib import Path


def require_private_directory(path):
    """Refuse foreign, shared or symlinked scratch roots before reusing them."""
    info = path.lstat()
    if (
        not stat.S_ISDIR(info.st_mode)
        or info.st_uid != os.getuid()
        or stat.S_IMODE(info.st_mode) & 0o077
    ):
        raise ValueError(f"Scratch directory must be owned, private and regular: {path}")


ROOT = Path("/home/rodrigo/Projetos/ox")
APP = ROOT / "application"
OUT = ROOT / "sdd/tasks/INTEGRACAO-D14-20261202/implementation"
WORK = Path("/tmp/oxd14-build")
WORK.mkdir(mode=0o700, exist_ok=True)
require_private_directory(WORK)
FROZEN = Path("/tmp/oxd14-frozen")
FROZEN.mkdir(mode=0o700, exist_ok=True)
require_private_directory(FROZEN)
ENV = os.environ.copy()
ENV.update(
    CARGO_HOME="/tmp/oxd14-cargo-home",
    CARGO_TARGET_DIR=str(APP / "target/ox-d14-normal"),
    TMPDIR=str(WORK),
)
require_private_directory(Path(ENV["CARGO_HOME"]))
for key in ["RUSTFLAGS", "RUSTC_WRAPPER", "RUSTC_WORKSPACE_WRAPPER", "CARGO_ENCODED_RUSTFLAGS"]:
    ENV.pop(key, None)


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def save(n, v):
    contents = json.dumps(v, indent=2) + "\n"
    with (OUT / n).open("x") as output:
        output.write(contents)


def run(n, args, cwd=APP, env=None):
    e = env or ENV
    stdout_path = OUT / (n + ".stdout")
    stderr_path = OUT / (n + ".stderr")
    receipt_path = OUT / (n + ".json")
    for output_path in (stdout_path, stderr_path, receipt_path):
        if os.path.lexists(output_path):
            raise FileExistsError(f"Preserving existing output: {output_path}")
    t = time.monotonic()
    with (
        stdout_path.open("xb") as a,
        stderr_path.open("xb") as b,
        receipt_path.open("x") as receipt,
    ):
        p = subprocess.run(args, cwd=cwd, env=e, stdout=a, stderr=b)
        json.dump(
            {
                "command": args,
                "cwd": str(cwd),
                "exit": p.returncode,
                "seconds": time.monotonic() - t,
                "env": {
                    k: e.get(k)
                    for k in [
                        "CARGO_HOME",
                        "CARGO_TARGET_DIR",
                        "TMPDIR",
                        "RUSTFLAGS",
                        "RUSTC_WRAPPER",
                        "RUSTC_WORKSPACE_WRAPPER",
                        "CARGO_ENCODED_RUSTFLAGS",
                        "OX_F0_BINARY",
                    ]
                },
            },
            receipt,
            indent=2,
        )
        receipt.write("\n")
    print(n, p.returncode, flush=True)
    if p.returncode:
        raise SystemExit(p.returncode)
    return stdout_path.read_text()


def require_snapshot_path(path, directory=False):
    """Check each component without following links before reading/enumerating."""
    if not path.is_absolute() or ".." in path.parts:
        raise ValueError(f"Expected an absolute snapshot path without traversal: {path}")
    for parent in reversed(path.parents):
        if not stat.S_ISDIR(parent.lstat().st_mode):
            raise ValueError(f"Expected a regular snapshot ancestor: {parent}")
    mode = path.lstat().st_mode
    if not (stat.S_ISDIR(mode) if directory else stat.S_ISREG(mode)):
        raise ValueError(f"Expected a regular snapshot input: {path}")


def snapshot():
    # This bounds the five declared local patches, not Cargo's resolved graph.
    # Updating the selected patch set requires an explicit coverage update.
    allowed = {
        "cryoglyph": "vendor/cryoglyph-0.1.0",
        "png": "vendor/png-0.18.1",
        "iced_tiny_skia": "vendor/iced_tiny_skia-0.14.0",
        "tiny-skia": "vendor/tiny-skia-0.11.4",
        "usvg": "vendor/usvg-0.45.1",
    }
    require_snapshot_path(APP, directory=True)
    files = [APP / "Cargo.toml", APP / "Cargo.lock", APP / "rust-toolchain.toml"]
    for path in files:
        require_snapshot_path(path)
    manifest = tomllib.loads(files[0].read_text())
    patches = manifest.get("patch", {})
    if set(patches) != {"crates-io"}:
        raise ValueError("Snapshot requires the qualified crates-io local patch set")
    selected = patches["crates-io"]
    if not isinstance(selected, dict) or set(selected) != set(allowed):
        raise ValueError("Local patch selection differs from snapshot coverage")
    for name, relative in allowed.items():
        if selected[name] != {"path": relative}:
            raise ValueError(f"Unqualified local patch path: {name}")
    bases = [APP / "crates", *(APP / relative for relative in allowed.values())]
    # Validate every root before enumerating any. A symlinked root/ancestor or
    # missing fork cannot silently disappear from an otherwise valid snapshot.
    for base in bases:
        require_snapshot_path(base, directory=True)
    for base in bases[1:]:
        require_snapshot_path(base / "Cargo.toml")
    pending = list(bases)
    while pending:
        directory = pending.pop()
        require_snapshot_path(directory, directory=True)
        for path in directory.iterdir():
            mode = path.lstat().st_mode
            if stat.S_ISDIR(mode):
                pending.append(path)
            elif stat.S_ISREG(mode):
                files.append(path)
            else:
                raise ValueError(f"Unsupported snapshot entry: {path}")
    result = {}
    for path in sorted(files):
        require_snapshot_path(path)
        result[str(path)] = sha(path)
    return result


def artifacts(log):
    a = []
    for line in log.splitlines():
        if not line.lstrip().startswith("{"):
            continue
        v = json.loads(line)
        if v.get("reason") == "compiler-artifact":
            a.append(v)
    return a


def freeze_normal(log):
    dest = FROZEN / "normal"
    dest.mkdir(exist_ok=False)
    for n in ["ox", "local-task", "task-oracle", "held-task-oracle"]:
        p = Path(ENV["CARGO_TARGET_DIR"]) / "debug" / n
        if not (p.is_file()):
            raise AssertionError
        shutil.copy2(p, dest / n)
    save(
        "build-normal-freeze.json",
        {
            "binaries": {str(p): sha(p) for p in dest.iterdir()},
            "source_inputs": snapshot(),
            "artifacts": artifacts(log),
            "frozen_before_native_or_test": True,
        },
    )
    return dest


def main():
    # Reserve before any child can change Cargo.lock. Keep partial evidence on failure.
    with (OUT / "build-lock.diff").open("x") as lock_diff:
        run("build-toolchain", ["rustc", "-vV"])
        run("build-cargo-version", ["cargo", "-V"])
        before = (APP / "Cargo.lock").read_text()
        run(
            "build-update-lock",
            ["cargo", "update", "-p", "iced_tiny_skia", "--precise", "0.14.0", "--offline"],
        )
        lock_diff.write(
            "".join(
                difflib.unified_diff(
                    before.splitlines(True),
                    (APP / "Cargo.lock").read_text().splitlines(True),
                    fromfile="before/Cargo.lock",
                    tofile="after/Cargo.lock",
                )
            )
        )
        run(
            "dependencies-metadata",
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
        save("build-normal-pre-inputs.json", snapshot())
        log = run(
            "build-normal",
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
        freeze_normal(log)
        save("build-normal-post-inputs.json", snapshot())
        print("NORMAL FROZEN", flush=True)


if __name__ == "__main__":
    main()
