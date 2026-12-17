#!/usr/bin/env python3
"""Explicitly released execution only. phases neutral/deps; own logs, no shell.

The deps phase is prepared for coordination to run separately with jobs=2.
"""

import argparse
import hashlib
import json
import os
import subprocess
import sys
import time
from pathlib import Path as Path

from admission import CAP, allocation
from supervisor import BUILD, FIXTURE, ROOT, identifier, safe

TASK = ROOT / "sdd/tasks/PREFLIGHT-PERSISTENCIA-20261201"
SOURCE = TASK / "neutral"
CACHE = ROOT / ".cache/ox/cargo-home"


def sha(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        while chunk := f.read(1024 * 1024):
            h.update(chunk)
    return h.hexdigest()


def write_new(path, data):
    for p in (path, *path.parents):
        if p.is_symlink():
            raise ValueError(f"symlink forbidden: {p}")
    with path.open("xb") as f:
        f.write(data)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--phase", choices=["neutral", "deps"], required=True)
    parser.add_argument("--observation", required=True)
    args = parser.parse_args()
    if not (identifier(args.observation)):
        raise AssertionError
    logdir = SOURCE / "observations" / args.observation
    logdir.mkdir(parents=True, exist_ok=False)
    config = []
    for base in (BUILD, *BUILD.parents):
        for name in (".cargo/config", ".cargo/config.toml"):
            p = base / name
            if p.is_symlink() or p.exists():
                raise RuntimeError(f"unreviewed Cargo config: {p}")
            config.append(str(p))
    for name in ("config", "config.toml"):
        p = CACHE / name
        if p.is_symlink() or p.exists():
            raise RuntimeError(f"unreviewed Cargo config: {p}")
        config.append(str(p))
    used = allocation()
    free = os.statvfs(BUILD.parent).f_bavail * os.statvfs(BUILD.parent).f_frsize
    if not (used < CAP and free > CAP):
        raise AssertionError
    env = {k: os.environ[k] for k in ("PATH", "HOME", "RUSTUP_HOME", "TMPDIR") if k in os.environ}
    env.update(
        CARGO_HOME=str(CACHE),
        CARGO_TARGET_DIR=str(BUILD.parent / "target"),
        CARGO_NET_OFFLINE="true",
        CARGO_BUILD_JOBS="2",
    )
    source_ids = []
    for name in ("fixture.rs", "supervisor.py", "admission.py", "execute.py"):
        p = SOURCE / name
        data = p.read_bytes()
        write_new(logdir / (name + ".source"), data)
        source_ids.append(
            dict(path=str(p), sha256=hashlib.sha256(data).hexdigest(), bytes=len(data))
        )
    configuration = dict(
        phase=args.phase,
        environment=env,
        absent_configs=config,
        build_logical_file_bytes_before=used,
        free_bytes_before=free,
        cap_bytes=CAP,
        source_identities=source_ids,
        authorization="explicit coordination signal after GUI X11 measurements",
    )
    write_new(logdir / "configuration.json", (json.dumps(configuration, indent=2) + "\n").encode())
    lock = BUILD.parent / "Cargo.lock"
    before_lock = sha(lock)
    if args.phase == "neutral":
        safe(BUILD).mkdir(parents=True, exist_ok=True)
        if not (not FIXTURE.exists()):
            raise AssertionError("preserve existing fixture binary; explicit successor needed")
        commands = [
            (["rustc", "-vV"], ROOT),
            (
                [
                    "rustc",
                    "--edition=2024",
                    "-C",
                    "opt-level=1",
                    "-C",
                    "debuginfo=0",
                    "-C",
                    "strip=symbols",
                    str(SOURCE / "fixture.rs"),
                    "-o",
                    str(FIXTURE),
                ],
                ROOT,
            ),
            (
                [sys.executable, "-B", str(SOURCE / "supervisor.py"), "--run-id", args.observation],
                ROOT,
            ),
            ([sys.executable, "-B", str(SOURCE / "admission.py")], ROOT),
        ]
    else:
        commands = [
            (["cargo", "--version"], BUILD.parent),
            (
                [
                    "cargo",
                    "check",
                    "--offline",
                    "--locked",
                    "--target",
                    "x86_64-unknown-linux-gnu",
                    "--jobs",
                    "2",
                ],
                BUILD.parent,
            ),
        ]
    results = []
    failure = 0
    for i, (command, cwd) in enumerate(commands):
        stdout_path = logdir / f"{i}-stdout.log"
        stderr_path = logdir / f"{i}-stderr.log"
        started = time.monotonic()
        with stdout_path.open("xb") as out, stderr_path.open("xb") as err:
            child = subprocess.Popen(command, cwd=cwd, env=env, stdout=out, stderr=err)
            # Own compiler/Cargo subprocess only. Preserve all artifacts if cap reached.
            stopped_for_cap = False
            while child.poll() is None:
                if allocation() > CAP:
                    child.terminate()
                    stopped_for_cap = True
                    try:
                        child.wait(timeout=5)
                    except subprocess.TimeoutExpired:
                        child.kill()
                        child.wait()
                    break
                try:
                    child.wait(timeout=1)
                except subprocess.TimeoutExpired:
                    # A child may finish between the timed wait and this observation.
                    if child.poll() is not None:
                        break
            code = child.wait()
        result = dict(
            command=command,
            cwd=str(cwd),
            exit=code,
            elapsed_seconds=time.monotonic() - started,
            cap_stop=stopped_for_cap,
            stdout=dict(
                path=str(stdout_path), bytes=stdout_path.stat().st_size, sha256=sha(stdout_path)
            ),
            stderr=dict(
                path=str(stderr_path), bytes=stderr_path.stat().st_size, sha256=sha(stderr_path)
            ),
        )
        results.append(result)
        write_new(logdir / f"{i}-result.json", (json.dumps(result, indent=2) + "\n").encode())
        print(json.dumps(dict(command=command, exit=code)), flush=True)
        if code or stopped_for_cap:
            failure = 1
            break
    if not (sha(lock) == before_lock):
        raise AssertionError("isolated lock changed")
    report = dict(
        commands=results,
        phase_exit=failure,
        lock_sha256=before_lock,
        build_logical_file_bytes_after=allocation(),
        no_candidate_execution=True,
    )
    if FIXTURE.exists():
        report["fixture"] = dict(
            path=str(FIXTURE), bytes=FIXTURE.stat().st_size, sha256=sha(FIXTURE)
        )
    write_new(logdir / "results.json", (json.dumps(report, indent=2) + "\n").encode())
    raise SystemExit(failure)


if __name__ == "__main__":
    main()
