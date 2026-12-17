#!/usr/bin/env python3
"""Recompute X11 measurement summaries from explicitly named stable raw logs."""

import hashlib
import json
import sys
from pathlib import Path

OUT = Path(__file__).resolve().parent
TMP = Path("/tmp/ox-f0-r3-gui-bFCjJJtX")
CANON = OUT.parent / "gui"


def raw(p):
    if not (p.is_relative_to(TMP) or p.is_relative_to(CANON)):
        raise AssertionError(p)
    for x in [p, *p.parents]:
        if not (not x.is_symlink()):
            raise AssertionError(x)
    return p.read_bytes()


def sha(value):
    return hashlib.sha256(value).hexdigest()


def markers(text, prefix):
    return [
        dict(token.split("=", 1) for token in line.split()[1:] if "=" in token)
        for line in text.splitlines()
        if line.startswith(prefix + " ")
    ]


def main():
    label, argument = sys.argv[1:]
    if label not in ["C-x11", "A-x11", "B-x11"]:
        raise AssertionError
    source = Path(argument).absolute()
    body = raw(source)
    summary = json.loads(body)
    rows = []
    inputs = [dict(path=str(source), sha256=sha(body))]
    for cell in summary["cells"]:
        folder = source.parent / cell["cell"]
        stdout = raw(folder / "raw.log")
        stderr = raw(folder / "app-stderr.log")
        if not (sha(stdout) == cell["raw_log_sha256"] and sha(stderr) == cell["app_stderr_sha256"]):
            raise AssertionError
        inputs.extend(
            [
                dict(path=str(folder / name), sha256=sha(value))
                for name, value in [("raw.log", stdout), ("app-stderr.log", stderr)]
            ]
        )
        text = stdout.decode()
        client = stderr.decode()
        responses = markers(text, "OX_F0_X11_RESPONSE")
        measured = [r for r in responses if r["phase"] == "measured"]
        frames = markers(client, "OX_F0_CLIENT_FRAME")
        rss = markers(text, "OX_F0_X11_RSS")
        cpu = markers(text, "OX_F0_X11_CPU")
        correlations = [
            [
                f
                for f in frames
                if f["pid"] == r["pid"]
                and int(r["action_unix_ns"])
                <= int(f["unix_ns"])
                <= int(r["changed_unix_ns"]) + 2000000
            ]
            for r in measured
        ]
        max_response = max(float(r["elapsed_ms"]) for r in measured)
        max_frame = max(float(f["elapsed_ms"]) for group in correlations for f in group)
        peak_rss = max(int(r["rss_kib"]) for r in rss)
        cpus = [
            (int(c["after_ticks"]) - int(c["before_ticks"]))
            / float(c["clock_ticks_per_second"])
            / float(c["wall_seconds"])
            * 100
            for c in cpu
        ]
        if not (
            max_response == cell["maximum_response_ms"]
            and max_frame == cell["maximum_client_frame_ms"]
            and (peak_rss == cell["peak_rss_kib"])
        ):
            raise AssertionError
        checks = dict(
            command=cell["exit"] == 0 and not cell["timeout"],
            warmups=len(responses) - len(measured) == 3,
            measured=len(measured) == 20,
            response=max_response <= 120,
            frame=max_frame <= 125,
            every_response_has_frame=all(correlations),
            all_frames_success=all(f["success"] == "true" for f in frames),
            rss=peak_rss <= 65536,
            cpu=len(cpu) == 3
            and all(float(c["wall_seconds"]) >= 10 for c in cpu)
            and all(c <= 5 for c in cpus),
        )
        rows.append(
            dict(
                cell=cell["cell"],
                scale=cell["scale"],
                logical_size=[cell["logical_width"], cell["logical_height"]],
                samples=len(measured),
                warmups=len(responses) - len(measured),
                cpu_windows=len(cpu),
                max_response_ms=max_response,
                max_client_frame_ms=max_frame,
                peak_rss_kib=peak_rss,
                cpu_percent_one_core=cpus,
                checks=checks,
                passed=all(checks.values()),
            )
        )
    result = dict(
        label=label,
        source=str(source),
        inputs=inputs,
        cells=rows,
        passed=all(c["passed"] for c in rows),
        maxima=dict(
            response_ms=max(c["max_response_ms"] for c in rows),
            frame_ms=max(c["max_client_frame_ms"] for c in rows),
            rss_kib=max(c["peak_rss_kib"] for c in rows),
            cpu_percent_one_core=max(n for c in rows for n in c["cpu_percent_one_core"]),
        ),
        limits="Recomposes quantitative markers/hashes only; native equivalence and scene correctness remain separate. Geometry/input/screenshots binding stays in root collector and independent verifier. No new GUI execution.",
    )
    (OUT / f"{label}-summary.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({k: result[k] for k in ["label", "passed", "maxima"]}))


if __name__ == "__main__":
    main()
