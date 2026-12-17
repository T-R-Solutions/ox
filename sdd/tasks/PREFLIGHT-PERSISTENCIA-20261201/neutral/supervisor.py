#!/usr/bin/env python3
"""Finite neutral process/real-file-effect tests, not persistence-engine tests.

Only fixed fixture executable, new own run dirs, own Popen child kill/wait. Streams
are drained concurrently, bounded frames, all raw bytes/events retained. Never
relaunches an operation after uncertain outcome. Run only on coordination signal.
"""

import argparse
import hashlib
import json
import os
import selectors
import subprocess
import time
from pathlib import Path

ROOT = Path("/home/rodrigo/Projetos/ox")
BUILD = ROOT / ".local/build/persistence-experiment-preflight-20261201/neutral"
FIXTURE = BUILD / "fixture"
TIMEOUT = 5.0
CASES = (
    ("success", "exit0", 0, 1),
    ("failure", "exit17", 17, 1),
    ("cancel_before", "wait", 130, 0),
    ("kill_before", "wait", -9, 0),
    ("cancel_after", "wait", 130, 1),
    ("kill_after", "wait", -9, 1),
)


def safe(path):
    if not (path.is_absolute() and (path == BUILD or path.is_relative_to(BUILD))):
        raise AssertionError
    for p in (path, *path.parents):
        if p.is_symlink():
            raise ValueError(f"symlink forbidden: {p}")
    return path


def identifier(value):
    return (
        bool(value)
        and len(value) <= 64
        and value.isascii()
        and all(c.isalnum() or c in "_-" for c in value)
    )


def persist(stream, value):
    stream.write((json.dumps(value, sort_keys=True) + "\n").encode())
    stream.flush()
    os.fsync(stream.fileno())


def run_case(run, spec):
    name, outcome, expected_exit, expected_effects = spec
    operation = "neutral_" + name
    case = safe(run / name)
    if not (not case.exists()):
        raise AssertionError
    events = safe(run / (name + "-events.jsonl")).open("xb")
    effects = safe(run / (name + "-effects.jsonl")).open("xb")
    acks = safe(run / (name + "-acks.jsonl")).open("xb")
    raw = {
        label: safe(run / (name + "-" + label + ".bin")).open("xb")
        for label in ("stdout", "stderr")
    }
    child = None
    sequence = 0
    observed_effects = 0
    frames = []
    buffers = {"stdout": b"", "stderr": b""}

    def log(kind, **fields):
        nonlocal sequence
        sequence += 1
        persist(
            events,
            dict(
                sequence=sequence,
                monotonic_ns=time.monotonic_ns(),
                kind=kind,
                operation=operation,
                **fields,
            ),
        )

    def send(verb):
        if child.poll() is not None:
            raise AssertionError
        data = f"{verb} {operation}\n".encode()
        log("command", frame=data.decode().rstrip())
        child.stdin.write(data)
        child.stdin.flush()

    def kill_owned():
        if not (child is not None):
            raise AssertionError
        if child.poll() is None:
            log("kill_requested", pid=child.pid)
            child.kill()  # Popen owns this unreaped child; no arbitrary PID/process tree.

    try:
        child = subprocess.Popen(
            [str(safe(FIXTURE)), str(case), operation, outcome],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            cwd=run,
            env={"PATH": "/usr/bin:/bin"},
            bufsize=0,
        )
        log("spawned", pid=child.pid, outcome=outcome)
        selector = selectors.DefaultSelector()
        for label, pipe in (("stdout", child.stdout), ("stderr", child.stderr)):
            os.set_blocking(pipe.fileno(), False)
            selector.register(pipe, selectors.EVENT_READ, label)
        deadline = time.monotonic() + TIMEOUT
        byte_count = 0
        while selector.get_map():
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                raise TimeoutError("neutral fixture watchdog")
            for key, _ in selector.select(min(remaining, 0.25)):
                label = key.data
                chunk = os.read(key.fileobj.fileno(), 4096)
                if not chunk:
                    selector.unregister(key.fileobj)
                    if buffers[label]:
                        raise ValueError("partial terminal frame")
                    continue
                raw[label].write(chunk)
                raw[label].flush()
                os.fsync(raw[label].fileno())
                byte_count += len(chunk)
                if byte_count > 8192:
                    raise ValueError("output budget exceeded; raw retained")
                buffers[label] += chunk
                while b"\n" in buffers[label]:
                    line, buffers[label] = buffers[label].split(b"\n", 1)
                    if len(line) > 256 or not line.isascii():
                        raise ValueError("invalid frame")
                    if label == "stderr":
                        log("stderr", line=line.decode())
                        continue
                    words = line.decode().split(" ")
                    if len(words) not in (3, 4) or words[1] != operation:
                        raise ValueError("invalid frame identity")
                    event = words[0]
                    if int(words[2]) != len(frames) + 1:
                        raise ValueError("frame sequence gap")
                    frames.append(line.decode())
                    log("frame", frame=line.decode())
                    if event == "READY":
                        if not (len(frames) == 1 and not (case / "effect.txt").exists()):
                            raise AssertionError
                        log("before_admission_effect_count", count=0)
                        if name == "kill_before":
                            kill_owned()
                        elif name == "cancel_before":
                            send("CANCEL")
                        else:
                            send("ADMIT")
                    elif event == "EFFECT":
                        if not (len(frames) == 2 and observed_effects == 0):
                            raise AssertionError
                        effect = safe(case / "effect.txt").read_bytes()
                        if not (effect == f"EFFECT {operation}\n".encode()):
                            raise AssertionError
                        observed_effects += 1
                        persist(
                            effects,
                            dict(
                                sequence=observed_effects,
                                operation=operation,
                                path=str(case / "effect.txt"),
                                sha256=hashlib.sha256(effect).hexdigest(),
                            ),
                        )
                        # This is external observation of a file effect, never a DB commit ack.
                        persist(
                            acks,
                            dict(
                                kind="effect_observed",
                                sequence=1,
                                operation=operation,
                                effect_sha256=hashlib.sha256(effect).hexdigest(),
                                candidate_commit_ack=False,
                            ),
                        )
                        log("external_effect_observed", count=1)
                        if name == "kill_after":
                            kill_owned()
                        else:
                            send("RELEASE")
                    elif event == "WAIT":
                        if not (name == "cancel_after" and len(frames) == 3):
                            raise AssertionError
                        send("CANCEL")
                    elif event == "RESULT":
                        if not (name in ("success", "failure") and int(words[3]) == expected_exit):
                            raise AssertionError
                    elif event == "CANCELLED":
                        if name not in ("cancel_before", "cancel_after"):
                            raise AssertionError
                    else:
                        raise ValueError("unknown fixture event")
                if len(buffers[label]) > 256:
                    raise ValueError("oversized partial frame")
        observed_exit = child.wait(timeout=max(0.001, deadline - time.monotonic()))
        log("reaped", pid=child.pid, exit=observed_exit)
        if not (observed_exit == expected_exit):
            raise AssertionError
        if not (observed_effects == expected_effects):
            raise AssertionError
        # Reopen only files after child death. No executable restart/effect replay.
        external_rows = [
            json.loads(line) for line in (run / (name + "-effects.jsonl")).read_bytes().splitlines()
        ]
        if not (len(external_rows) == expected_effects):
            raise AssertionError
        on_disk = safe(case / "effect.txt")
        if not (on_disk.exists() == bool(expected_effects)):
            raise AssertionError
        log(
            "after_death_reconciliation",
            effect_count=len(external_rows),
            no_relaunch=True,
            candidate_commit_ack_count=0,
        )
        return dict(
            case=name,
            exit=observed_exit,
            effect_count=observed_effects,
            effect_observed_ack_count=observed_effects,
            candidate_commit_ack_count=0,
            restarted=False,
            frames=frames,
        )
    except BaseException as error:
        log("failure", error=type(error).__name__, message=str(error))
        raise
    finally:
        if child is not None:
            if child.poll() is None:
                kill_owned()
            child.wait(timeout=TIMEOUT)
            for pipe in (child.stdin, child.stdout, child.stderr):
                pipe.close()
        for stream in (*raw.values(), events, effects, acks):
            stream.close()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--run-id", required=True)
    args = parser.parse_args()
    if not (identifier(args.run_id)):
        raise AssertionError
    run = safe(BUILD / "runs" / args.run_id)
    run.parent.mkdir(parents=True, exist_ok=True)
    run.mkdir()  # refuse existing run
    results = [run_case(run, spec) for spec in CASES]
    report = dict(
        scope="neutral real-effect supervision; no backend or persistence acceptance",
        fixture_sha256=hashlib.sha256(safe(FIXTURE).read_bytes()).hexdigest(),
        watchdog_seconds=TIMEOUT,
        cases=results,
        limits=[
            "effect_observed acknowledgement is not a candidate commit acknowledgement",
            "only owned fixture child is killed/reaped; no restart/replay",
            "no crash/power-loss guarantee; no database operations",
        ],
    )
    with safe(run / "results.json").open("xb") as output:
        output.write((json.dumps(report, indent=2) + "\n").encode())
    print(json.dumps(dict(run=str(run), cases=len(results), result="passed")))


if __name__ == "__main__":
    main()
