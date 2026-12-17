"""Run the four exact frozen functional suites with scoped local fixtures."""

import hashlib
import json
import os
import re
import subprocess
import time
from pathlib import Path

ROOT = Path("/home/rodrigo/Projetos/ox")
BASE = ROOT / "sdd/tasks/INTEGRACAO-D14-20261202"
FROZEN = Path("/tmp/oxd14-check-frozen/debug")
OUT = Path("/tmp/oxd14-v-controls")


def read(path):
    if not (path.is_file() and path.resolve(strict=True) == path):
        raise AssertionError(path)
    return path.read_bytes()


def main():
    manifest = json.loads(read(BASE / "implementation/checks-frozen-tests-examples.json"))
    if not (
        {row["target"] for row in manifest["tests"]}
        == {
            "host",
            "runtime",
            "engine",
            "local_task",
        }
    ):
        raise AssertionError
    bound = {}
    for row in manifest["helpers"]:
        if row["name"] not in {
            "local-agent",
            "local-task",
            "local-plugin",
            "local-oracle",
            "task-oracle",
            "held-task-oracle",
        }:
            raise AssertionError
        for key in ("embedded_path", "frozen_copy"):
            path = Path(row[key])
            if not (
                path
                == (
                    ROOT / "application/target/ox-d14-normal/debug"
                    if key == "embedded_path"
                    else FROZEN
                )
                / row["name"]
            ):
                raise AssertionError
            if not (hashlib.sha256(read(path)).hexdigest() == row["sha256"]):
                raise AssertionError
            bound[path] = row["sha256"]
    for row in manifest["tests"]:
        path = Path(row["binary"])
        if not (path == FROZEN / "deps" / row["target"]):
            raise AssertionError
        if not (hashlib.sha256(read(path)).hexdigest() == row["sha256"]):
            raise AssertionError
        bound[path] = row["sha256"]
    OUT.mkdir(mode=0o700, exist_ok=False)
    (OUT / "state").mkdir()
    env = {
        k: v
        for k, v in os.environ.items()
        if not k.startswith(("OX_F0_", "LLVM_", "CARGO_LLVM_COV"))
    }
    env.update(TMPDIR=str(OUT), XDG_STATE_HOME=str(OUT / "state"))
    rows = []
    for row in manifest["tests"]:
        target = row["target"]
        command = [row["binary"], "--nocapture", "--test-threads=1"]
        log = BASE / "verification" / ("controls-" + target + ".log")
        started = time.monotonic()
        with log.open("xb") as stream:
            child = subprocess.run(
                command, cwd=OUT, env=env, stdout=stream, stderr=subprocess.STDOUT, timeout=120
            )
        text = read(log).decode()
        result = {
            "target": target,
            "command": command,
            "exit": child.returncode,
            "elapsed_seconds": time.monotonic() - started,
            "log": str(log.relative_to(ROOT)),
        }
        (BASE / "verification" / ("controls-" + target + "-execution.json")).write_text(
            json.dumps(result, indent=2) + "\n"
        )
        if not (child.returncode == 0 and "FAILED" not in text):
            raise AssertionError
        totals = re.findall(r"test result: ok\. (\d+) passed; (\d+) failed; (\d+) ignored;", text)
        if not (totals and totals[-1][1:] == ("0", "0")):
            raise AssertionError
        result["passed"] = int(totals[-1][0])
        result["ignored"] = 0
        rows.append(result)
    for path, expected in bound.items():
        if not (hashlib.sha256(read(path)).hexdigest() == expected):
            raise AssertionError
    result = {
        "status": "CURRENT_FROZEN_FUNCTIONAL_CONTROLS_REPLAYED",
        "rows": rows,
        "passed": sum(r["passed"] for r in rows),
        "frozen_and_embedded_helpers_pre_post_equal": True,
        "environment": {"TMPDIR": str(OUT), "XDG_STATE_HOME": str(OUT / "state")},
        "method": "Run exact current frozen Host/Runtime/Engine/Controller test executables unfiltered and serially; validate both frozen helpers and compile-time embedded helper paths before/after, inspect complete logs and final summaries. Oracles assert denied CALL/effects, markers/sentinels, malformed/correlation handling, actual exit/reap/socket cleanup, stale ordering and restart without approval.",
        "limits": "Functional verdict only; concurrent coverage jobs exclude these times from performance acceptance. Trusted local fixtures, direct children, cooperative I/O; no sandbox, hostile descendant containment, arbitrary filesystem deadline or durable task history claim.",
    }
    (BASE / "verification/controls-independent.json").write_text(
        json.dumps(result, indent=2) + "\n"
    )
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
