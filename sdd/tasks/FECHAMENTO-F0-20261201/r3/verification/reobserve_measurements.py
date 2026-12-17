"""Independent reduction of exact named F0 GUI raw inputs; no collector imports."""

import json
import math
import re
import sys
from pathlib import Path

ROOT = Path("/tmp/ox-f0-r3-gui-bFCjJJtX")
SCALES = [100, 150, 200]
SIZES = [(640, 480), (900, 700)]


def data(path):
    if not (path.is_relative_to(ROOT)):
        raise AssertionError
    if not (all(not item.is_symlink() for item in [path, *path.parents])):
        raise AssertionError
    return path.read_text()


def number(value):
    result = float(value)
    if not (math.isfinite(result)):
        raise AssertionError
    return result


def records(text, marker, required):
    output = []
    rejected = []
    for index, line in enumerate(text.splitlines(), 1):
        if marker not in line:
            continue
        payload = line.split(marker, 1)[1]
        payload = re.split(r"\bOX_[A-Z0-9_]+\b", payload, maxsplit=1)[0]
        fields = dict(re.findall(r"([a-z_]+)=([^\s]+)", payload))
        if not all(key in fields for key in required):
            rejected.append(index)
            continue
        fields["line"] = index
        output.append(fields)
    return output, rejected


def frame_records(text):
    return records(
        text,
        "OX_F0_CLIENT_FRAME",
        [
            "pid",
            "unix_ns",
            "elapsed_ms",
            "success",
            "physical_width",
            "physical_height",
            "logical_width",
            "logical_height",
            "scale",
        ],
    )


def x11_cell(variant, scale, width, height, diagnostic):
    run = f"{variant}-x11-{'diagnostic' if diagnostic else 'matrix'}"
    name = f"x11-{scale / 100:g}-{width}x{height}"
    path = ROOT / run / ("x11-diagnostic" if diagnostic else "x11-matrix") / name
    aggregate = json.loads(data(path.parent / "summary.json"))
    material = next(cell for cell in aggregate["cells"] if cell["cell"] == name)
    raw = data(path / "raw.log")
    frames, invalid_frame_lines = frame_records(data(path / "app-stderr.log"))
    responses, invalid_response_lines = records(
        raw,
        "OX_F0_X11_RESPONSE",
        ["pid", "sample", "phase", "elapsed_ms", "action_unix_ns", "changed_unix_ns"],
    )
    rss, invalid_rss_lines = records(raw, "OX_F0_X11_RSS", ["pid", "unix_ns", "rss_kib"])
    cpu, invalid_cpu_lines = records(
        raw,
        "OX_F0_X11_CPU",
        [
            "pid",
            "sample",
            "before_ticks",
            "after_ticks",
            "clock_ticks_per_second",
            "wall_seconds",
            "cpu_percent_one_core",
        ],
    )
    geometry, invalid_geometry = records(
        raw, "OX_F0_X11_CELL", ["pid", "physical_width", "physical_height"]
    )
    inputs, invalid_inputs = records(
        raw, "OX_F0_X11_INPUT", ["target_x", "target_y", "actual_x", "actual_y"]
    )
    measured = [item for item in responses if item["phase"] == "measured"]
    warmup = [item for item in responses if item["phase"] == "warmup"]
    correlated = []
    invalid_identity = []
    for trial in measured:
        candidates = [
            frame
            for frame in frames
            if frame["pid"] == trial["pid"]
            and int(trial["action_unix_ns"])
            <= int(frame["unix_ns"])
            <= int(trial["changed_unix_ns"]) + 2_000_000
        ]
        correlated.append(candidates)
        for frame in candidates:
            if (
                number(frame["logical_width"]),
                number(frame["logical_height"]),
                number(frame["scale"]),
                int(frame["physical_width"]),
                int(frame["physical_height"]),
            ) != (width, height, scale / 100, width * scale // 100, height * scale // 100):
                invalid_identity.append(frame["line"])
    cpu_values = []
    for window in cpu:
        delta = int(window["after_ticks"]) - int(window["before_ticks"])
        wall = number(window["wall_seconds"])
        if not (delta >= 0 and wall >= 10 and (number(window["clock_ticks_per_second"]) > 0)):
            raise AssertionError
        percent = delta / number(window["clock_ticks_per_second"]) / wall * 100
        if not (abs(percent - number(window["cpu_percent_one_core"])) <= 1e-06):
            raise AssertionError
        cpu_values.append(percent)
    maximum_response = max((number(item["elapsed_ms"]) for item in measured), default=None)
    maximum_frame = max(
        (number(frame["elapsed_ms"]) for group in correlated for frame in group), default=None
    )
    maximum_rss = max((int(item["rss_kib"]) for item in rss), default=None)
    if not (maximum_response == material["maximum_response_ms"]):
        raise AssertionError
    if not (maximum_frame == material["maximum_client_frame_ms"]):
        raise AssertionError
    if not (maximum_rss == material["peak_rss_kib"]):
        raise AssertionError
    checks = {
        "command": material["exit"] == 0,
        "sampling": len(responses) == 23
        and len(warmup) == 3
        and len(measured) == 20
        and sorted(int(item["sample"]) for item in responses) == list(range(23)),
        "response": maximum_response is not None and maximum_response <= 120,
        "frame": len(correlated) == 20
        and all(correlated)
        and maximum_frame is not None
        and maximum_frame <= 125
        and all(frame["success"] == "true" for frame in frames)
        and not invalid_identity,
        "rss": maximum_rss is not None and maximum_rss <= 65536,
        "cpu": len(cpu_values) == 3 and all(value <= 5 for value in cpu_values),
        "geometry": len(geometry) == 1
        and int(geometry[0]["physical_width"]) == width * scale // 100
        and int(geometry[0]["physical_height"]) == height * scale // 100,
        "input": len(inputs) == 1
        and inputs[0]["target_x"] == inputs[0]["actual_x"]
        and inputs[0]["target_y"] == inputs[0]["actual_y"],
        "complete": not any(
            [
                invalid_frame_lines,
                invalid_response_lines,
                invalid_rss_lines,
                invalid_cpu_lines,
                invalid_geometry,
                invalid_inputs,
            ]
        )
        and "OX_F0_X11_RSS_ERROR" not in raw,
    }
    return {
        "variant": variant,
        "cell": name,
        "checks": checks,
        "response_ms": maximum_response,
        "frame_ms": maximum_frame,
        "rss_kib": maximum_rss,
        "cpu_percent_each": cpu_values,
        "warmups": len(warmup),
        "measured": len(measured),
        "matched_trials": sum(bool(group) for group in correlated),
        "passed": all(checks.values()),
        "exit": material["exit"],
    }


def wayland_cell(scale, width, height):
    name = f"wayland-{scale}-{width}x{height}"
    path = ROOT / "C-wayland-matrix/wayland-matrix" / name
    material = json.loads(data(path / "samples.json"))
    frames, rejected = frame_records(data(path / "client.log"))
    first = (material["warmups"] + material["response"])[0]
    startup_rejections = all(
        any(
            frame["line"] > line and int(frame["unix_ns"]) < first["start_unix_ns"]
            for frame in frames
        )
        for line in rejected
    )
    expected = (
        material["pid"],
        width * scale // 100,
        height * scale // 100,
        width,
        height,
        scale / 100,
    )
    correlated = []
    invalid = []
    for trial in material["response"]:
        if not (trial["observed_ns"] >= trial["start_ns"]):
            raise AssertionError
        if not (trial["response_ms"] == (trial["observed_ns"] - trial["start_ns"]) / 1000000.0):
            raise AssertionError
        interval = [
            frame
            for frame in frames
            if trial["start_unix_ns"] <= int(frame["unix_ns"]) <= trial["observed_unix_ns"]
        ]
        valid = []
        for frame in interval:
            identity = (
                int(frame["pid"]),
                int(frame["physical_width"]),
                int(frame["physical_height"]),
                number(frame["logical_width"]),
                number(frame["logical_height"]),
                number(frame["scale"]),
            )
            if identity == expected and frame["success"] == "true":
                valid.append(number(frame["elapsed_ms"]))
            else:
                invalid.append(frame["line"])
        correlated.append(valid)
    cpu_values = []
    for window in material["idle_cpu"]:
        if not (window["ticks"] >= 0 and window["wall_s"] >= 10 and (window["clock_hz"] > 0)):
            raise AssertionError
        percent = window["ticks"] / window["clock_hz"] / window["wall_s"] * 100
        if not (percent == window["percent_of_one_core"]):
            raise AssertionError
        cpu_values.append(percent)
    maximum_response = max((trial["response_ms"] for trial in material["response"]), default=None)
    maximum_frame = max((value for group in correlated for value in group), default=None)
    maximum_rss = max((sample[1] for sample in material["rss_samples_kib"]), default=None)
    if not (maximum_rss == material["max_rss_kib"]):
        raise AssertionError
    checks = {
        "observed": material["outcome"] == "observed",
        "warmups": len(material["warmups"]) == 3,
        "sampling": len(material["response"]) == len(correlated) == 20 and all(correlated),
        "frame_identity": not invalid and startup_rejections,
        "response": maximum_response is not None and maximum_response <= 120,
        "frame": maximum_frame is not None and maximum_frame <= 125,
        "rss": maximum_rss is not None and maximum_rss <= 65536,
        "cpu": len(cpu_values) == 3 and all(value <= 5 for value in cpu_values),
    }
    return {
        "variant": "C",
        "cell": name,
        "checks": checks,
        "response_ms": maximum_response,
        "frame_ms": maximum_frame,
        "rss_kib": maximum_rss,
        "cpu_percent_each": cpu_values,
        "warmups": len(material["warmups"]),
        "measured": len(material["response"]),
        "matched_trials": sum(bool(group) for group in correlated),
        "passed": all(checks.values()),
        "startup_malformed_lines_disposed": len(rejected),
        "binary_sha256": material["binary_sha256"],
    }


def main():
    global ROOT
    if len(sys.argv) > 1:
        requested = Path(sys.argv[1]).resolve(strict=True)
        archived = Path(__file__).resolve().parent.parent / "gui/measurements"
        if requested not in [ROOT, archived]:
            raise AssertionError
        ROOT = requested
    rows = [
        x11_cell("C", scale, width, height, False) for scale in SCALES for width, height in SIZES
    ]
    rows += [wayland_cell(scale, width, height) for scale in SCALES for width, height in SIZES]
    rows += [x11_cell(variant, scale, 900, 700, True) for variant in "AB" for scale in [150, 200]]
    if not (len(rows) == 16 and sum(row["variant"] == "C" for row in rows) == 12):
        raise AssertionError
    print(
        json.dumps(
            {
                "status": "RECOMPOSED",
                "input_root": str(ROOT),
                "rows": rows,
                "C_passed_cells": sum(row["passed"] for row in rows if row["variant"] == "C"),
                "method": "Independent parser of raw logs/samples; timestamps, PID/geometry correlation, RSS maxima and CPU ticks/Hz/wall recomputed without producer imports.",
                "limits": [
                    "Existing GUI measurement commands not rerun; raw observations reduced independently.",
                    "X11 client correlation retains adopted +2ms capture tolerance; response includes observer/input overhead.",
                    "Sampled RSS; client present-return and nested capture are not physical scanout.",
                    "Startup malformed Wayland frame lines must be strictly before first warmup; unresolved lines reject.",
                ],
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
