"""Current backend/history observation in the coordinated exclusive window."""

import csv
import hashlib
import io
import json
import os
import re
import subprocess
import time
from contextlib import ExitStack
from pathlib import Path

ROOT = Path("/home/rodrigo/Projetos/ox")
BASE = ROOT / "sdd/tasks/INTEGRACAO-D14-20261202"
FROZEN = Path("/tmp/oxd14-check-frozen/debug")
OUT = Path("/tmp/oxd14-v-benchmark")


def read(path):
    if not (path.is_file() and path.resolve(strict=True) == path):
        raise AssertionError(path)
    return path.read_bytes()


def replay(outputs, receipt):
    binding = json.loads(read(BASE / "implementation/backend-current-binding.json"))
    for name, expected in binding["binaries"].items():
        path = Path(name)
        if not (path.is_relative_to(FROZEN)):
            raise AssertionError
        if not (hashlib.sha256(read(path)).hexdigest() == expected):
            raise AssertionError
    OUT.mkdir(mode=0o700, exist_ok=False)
    env = {
        k: v
        for k, v in os.environ.items()
        if not k.startswith(("OX_F0_", "LLVM_", "CARGO_LLVM_COV"))
    }
    env.update(TMPDIR=str(OUT), LC_ALL="C")
    records = []

    def run(name, arguments):
        log = BASE / "verification" / (name + ".log")
        usage = BASE / "verification" / (name + "-time.log")
        usage_stream = outputs[name]["usage"]
        command = ["/usr/bin/time", "-v", "-o", f"/proc/self/fd/{usage_stream.fileno()}"] + list(map(str, arguments))
        start = time.monotonic()
        with outputs[name]["log"] as stream:
            child = subprocess.run(
                command, cwd=OUT, env=env, stdout=stream, stderr=subprocess.STDOUT, timeout=120,
                pass_fds=(usage_stream.fileno(),)
            )
        record = {
            "command": command,
            "cwd": str(OUT),
            "exit": child.returncode,
            "elapsed_seconds": time.monotonic() - start,
            "log": str(log.relative_to(ROOT)),
            "time_log": str(usage.relative_to(ROOT)),
        }
        records.append(record)
        outputs[name]["execution"].write(
            json.dumps(record, indent=2) + "\n"
        )
        if not (child.returncode == 0):
            raise AssertionError
        usage_stream.seek(0)
        (peak,) = re.findall(r"Maximum resident set size \(kbytes\): (\d+)", usage_stream.read().decode())
        return read(log).decode(), int(peak)

    raw, backend_rss = run(
        "backend-current", [FROZEN / "examples/f0_measure", FROZEN, OUT / "backend"]
    )
    samples = list(csv.DictReader(io.StringIO(raw)))
    if not (len(samples) == 20 and [int(r["iteration"]) for r in samples] == list(range(20))):
        raise AssertionError
    maxima = {
        name: max(float(r[name]) for r in samples)
        for name in ("execute_ms", "verify_ms", "runtime_cancel_exit_ms", "verify_cancel_exit_ms")
    }
    histories = []
    for index in range(3):
        raw, rss = run(
            "history-current-" + str(index),
            [
                FROZEN / "examples/history_measure",
                OUT / ("history-" + str(index)),
                FROZEN / "local-oracle",
            ],
        )
        if (
            "admission_refused=history content budget (128 MiB) exhausted; no oracle launched; previous observations retained"
            not in raw
        ):
            raise AssertionError
        count, payload = re.search(
            r"observations=(\d+),elapsed_ms=[\d.]+,before_payload_bytes=(\d+)", raw
        ).groups()
        if not (int(count) == 2 and int(payload) == 63869984):
            raise AssertionError
        for file in ("0", "1"):
            path = OUT / ("history-" + str(index)) / file
            if not (path.stat().st_size == 15 * 1024 * 1024):
                raise AssertionError
        histories.append(
            {
                "run": index,
                "peak_rss_kib": rss,
                "observations": int(count),
                "before_payload_bytes": int(payload),
            }
        )
    for name, expected in binding["binaries"].items():
        if not (hashlib.sha256(read(Path(name))).hexdigest() == expected):
            raise AssertionError
    passed = (
        maxima["execute_ms"] <= 50
        and maxima["verify_ms"] <= 50
        and maxima["runtime_cancel_exit_ms"] <= 100
        and maxima["verify_cancel_exit_ms"] <= 100
        and backend_rss <= 32768
        and all(r["peak_rss_kib"] <= 262144 for r in histories)
    )
    result = {
        "status": "CURRENT_BACKEND_HISTORY_REPLAYED",
        "passed": passed,
        "commands": records,
        "warmups": 3,
        "measured_samples": 20,
        "maxima_ms": maxima,
        "backend_peak_rss_kib": backend_rss,
        "history_runs": histories,
        "binaries_pre_post_equal": True,
        "exclusive_window": "Orchestrator reserved window after Cargo/coverage and all functional replays stopped; root matrix held until completion. Implementer confirmed no concurrent tests/builds.",
        "method": "Execute current frozen f0_measure with real helper binaries and a new corpus; parse all20 measured rows after3 internal warmups and GNU time RSS; execute history_measure3 times on new two15MiB sparse-zero input corpora and verify admission/preservation assertions and process high-water RSS.",
        "limits": "Controlled host/corpus, no cache drop, arbitrary content or filesystem guarantee. High-water is process/wait RSS, not simultaneous process-tree RSS. Internal identity/effect/reap assertions remain in retained harness source. This does not substitute GUI12-cell budgets.",
    }
    receipt.write(json.dumps(result, indent=2) + "\n")
    print(json.dumps({k: v for k, v in result.items() if k != "commands"}, indent=2))
    if not (passed):
        raise AssertionError


def main():
    names = ["backend-current", *("history-current-" + str(index) for index in range(3))]
    paths = {
        name: {
            "log": BASE / "verification" / (name + ".log"),
            "usage": BASE / "verification" / (name + "-time.log"),
            "execution": BASE / "verification" / (name + "-execution.json"),
        }
        for name in names
    }
    receipt_path = BASE / "verification/backend-independent.json"
    for path in [OUT, *(path for group in paths.values() for path in group.values()), receipt_path]:
        if os.path.lexists(path):
            raise FileExistsError(f"Preserving existing backend output: {path}")
    # GNU time opens the inherited descriptor, never the persistent evidence name.
    # Reservations are exclusive but not a multi-file transaction.
    with ExitStack() as stack:
        outputs = {
            name: {
                kind: stack.enter_context(path.open("x" if kind == "execution" else "x+b"))
                for kind, path in group.items()
            }
            for name, group in paths.items()
        }
        receipt = stack.enter_context(receipt_path.open("x"))
        replay(outputs, receipt)


if __name__ == "__main__":
    main()
