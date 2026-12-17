"""Own reduction of nominally authorized X11 diagnostic raw logs."""

import json
import math
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = Path("/tmp/ox-f0-r4-gui-ncSJzZ52/D-x11-diagnostic/x11-diagnostic")


def text(path):
    if not (path.is_relative_to(ROOT)):
        raise AssertionError
    if not (all(not part.is_symlink() for part in [path, *path.parents])):
        raise AssertionError
    return path.read_text()


def records(raw, marker, fields):
    valid, malformed = [], []
    for line_number, line in enumerate(raw.splitlines(), 1):
        if marker not in line:
            continue
        payload = line.split(marker, 1)[1]
        payload = re.split(r"\bOX_[A-Z0-9_]+\b", payload, maxsplit=1)[0]
        found = dict(re.findall(r"([a-z_]+)=([^\s]+)", payload))
        if not set(fields).issubset(found):
            malformed.append(line_number)
        else:
            found["line"] = line_number
            valid.append(found)
    return valid, malformed


def num(value):
    result = float(value)
    if not (math.isfinite(result)):
        raise AssertionError
    return result


def observe(scale, width, height):
    name = f"x11-{scale:g}-{width}x{height}"
    raw = text(ROOT / name / "raw.log")
    stderr = text(ROOT / name / "app-stderr.log")
    responses, bad_response = records(
        raw,
        "OX_F0_X11_RESPONSE",
        ("pid", "sample", "phase", "elapsed_ms", "action_unix_ns", "changed_unix_ns"),
    )
    cpu, bad_cpu = records(
        raw,
        "OX_F0_X11_CPU",
        (
            "pid",
            "sample",
            "before_ticks",
            "after_ticks",
            "clock_ticks_per_second",
            "wall_seconds",
            "cpu_percent_one_core",
        ),
    )
    rss, bad_rss = records(raw, "OX_F0_X11_RSS", ("pid", "unix_ns", "rss_kib"))
    geometry, bad_geometry = records(
        raw,
        "OX_F0_X11_CELL",
        ("pid", "logical_width", "logical_height", "scale", "physical_width", "physical_height"),
    )
    inputs, bad_input = records(
        raw, "OX_F0_X11_INPUT", ("target_x", "target_y", "actual_x", "actual_y")
    )
    frames, bad_frame = records(
        stderr,
        "OX_F0_CLIENT_FRAME",
        (
            "pid",
            "unix_ns",
            "elapsed_ms",
            "success",
            "logical_width",
            "logical_height",
            "scale",
            "physical_width",
            "physical_height",
        ),
    )
    measured = [r for r in responses if r["phase"] == "measured"]
    warmups = [r for r in responses if r["phase"] == "warmup"]
    matched = [
        [
            f
            for f in frames
            if f["pid"] == r["pid"]
            and int(r["action_unix_ns"])
            <= int(f["unix_ns"])
            <= int(r["changed_unix_ns"]) + 2_000_000
        ]
        for r in measured
    ]
    expected = (width, height, scale, int(width * scale), int(height * scale))

    def identity(f):
        return (
            num(f["logical_width"]),
            num(f["logical_height"]),
            num(f["scale"]),
            int(f["physical_width"]),
            int(f["physical_height"]),
        )

    percentages = []
    for window in cpu:
        ticks = int(window["after_ticks"]) - int(window["before_ticks"])
        if not (
            ticks >= 0
            and num(window["clock_ticks_per_second"]) > 0
            and (num(window["wall_seconds"]) >= 10)
        ):
            raise AssertionError
        percent = ticks / num(window["clock_ticks_per_second"]) / num(window["wall_seconds"]) * 100
        if not (abs(percent - num(window["cpu_percent_one_core"])) < 1e-06):
            raise AssertionError
        percentages.append(percent)
    maximum_response = max(num(r["elapsed_ms"]) for r in measured)
    maximum_frame = max(num(f["elapsed_ms"]) for group in matched for f in group)
    maximum_rss = max(int(r["rss_kib"]) for r in rss)
    checks = {
        "counts": len(responses) == 23
        and len(warmups) == 3
        and len(measured) == 20
        and sorted(int(r["sample"]) for r in responses) == list(range(23)),
        "frames_correlated": len(matched) == 20
        and all(matched)
        and all(
            f["success"] == "true" and identity(f) == expected for group in matched for f in group
        ),
        "pid_consistent": len({r["pid"] for r in responses + rss + cpu + geometry}) == 1,
        "geometry": len(geometry) == 1 and identity(geometry[0]) == expected,
        "input": len(inputs) == 1
        and inputs[0]["target_x"] == inputs[0]["actual_x"]
        and inputs[0]["target_y"] == inputs[0]["actual_y"],
        "no_malformed_records": not any(
            (bad_response, bad_cpu, bad_rss, bad_geometry, bad_input, bad_frame)
        )
        and "OX_F0_X11_RSS_ERROR" not in raw,
        "response_budget": maximum_response <= 120,
        "frame_budget": maximum_frame <= 125,
        "rss_budget": maximum_rss <= 65536,
        "cpu_budget": len(percentages) == 3 and max(percentages) <= 5,
    }
    return {
        "cell": name,
        "warmups": len(warmups),
        "measured": len(measured),
        "matched_trials": sum(bool(m) for m in matched),
        "maximum_response_ms": maximum_response,
        "maximum_frame_ms": maximum_frame,
        "maximum_rss_kib": maximum_rss,
        "cpu_percent_each": percentages,
        "checks": checks,
        "passed": all(checks.values()),
    }


def main():
    rows = [observe(s, 900, 700) for s in (1.5, 2)]
    output = {
        "status": "DIAGNOSTIC_RAW_RECOMPOSED",
        "rows": rows,
        "method": "Own raw parser; response maxima, PID/geometry/time frame correlation, RSS and CPU ticks/Hz/wall independently recomputed.",
        "limits": "Two D diagnostic cells only, not twelve-cell acceptance. GUI not rerun. Adopted +2ms X11 correlation allowance retained; nested capture/observer overhead, sampled RSS and client return do not establish physical scanout.",
    }
    (HERE / "D-x11-diagnostic-independent.json").write_text(json.dumps(output, indent=2) + "\n")
    print(json.dumps(output, indent=2))


if __name__ == "__main__":
    main()
