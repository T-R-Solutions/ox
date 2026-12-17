"""Own reduction of D3 diagnostic raw inputs; callable helpers for successors."""

import json
from pathlib import Path

import x11_metrics

HERE = Path(__file__).resolve().parent


def wayland_cell(path, scale, width, height):
    if not (all(not p.is_symlink() for p in [path, *path.parents])):
        raise AssertionError
    material = json.loads((path / "samples.json").read_text())
    raw = (path / "client.log").read_text()
    frames, bad = x11_metrics.records(
        raw,
        "OX_F0_CLIENT_FRAME",
        (
            "pid",
            "unix_ns",
            "elapsed_ms",
            "success",
            "logical_width",
            "logical_height",
            "physical_width",
            "physical_height",
            "scale",
        ),
    )
    expected = (
        material["pid"],
        int(width * scale),
        int(height * scale),
        width,
        height,
        scale,
        "true",
    )
    correlated = []
    first = material["warmups"][0]["start_unix_ns"]
    if not (
        all(any(f["line"] > line and int(f["unix_ns"]) < first for f in frames) for line in bad)
    ):
        raise AssertionError
    for trial in material["response"]:
        if not (trial["observed_ns"] >= trial["start_ns"]):
            raise AssertionError
        if not (trial["response_ms"] == (trial["observed_ns"] - trial["start_ns"]) / 1000000.0):
            raise AssertionError
        group = [
            f
            for f in frames
            if trial["start_unix_ns"] <= int(f["unix_ns"]) <= trial["observed_unix_ns"]
        ]
        if not (group):
            raise AssertionError
        if not (
            all(
                (
                    int(f["pid"]),
                    int(f["physical_width"]),
                    int(f["physical_height"]),
                    float(f["logical_width"]),
                    float(f["logical_height"]),
                    float(f["scale"]),
                    f["success"],
                )
                == expected
                for f in group
            )
        ):
            raise AssertionError
        correlated.append(group)
    cpu = []
    for window in material["idle_cpu"]:
        if not (window["wall_s"] >= 10 and window["ticks"] >= 0 and (window["clock_hz"] > 0)):
            raise AssertionError
        percent = window["ticks"] / window["clock_hz"] / window["wall_s"] * 100
        if not (percent == window["percent_of_one_core"]):
            raise AssertionError
        cpu.append(percent)
    response = max(r["response_ms"] for r in material["response"])
    frame = max(float(f["elapsed_ms"]) for group in correlated for f in group)
    rss = max(r[1] for r in material["rss_samples_kib"])
    if not (rss == material["max_rss_kib"]):
        raise AssertionError
    if not (
        len(material["response"]) == len(correlated) == 20
        and len(material["warmups"]) == len(cpu) == 3
    ):
        raise AssertionError
    if not (material["outcome"] == "observed"):
        raise AssertionError
    return {
        "cell": path.name,
        "maximum_response_ms": response,
        "maximum_frame_ms": frame,
        "maximum_rss_kib": rss,
        "cpu_percent_each": cpu,
        "warmups": 3,
        "measured": 20,
        "matched_trials": len(correlated),
        "malformed_startup_lines_disposed": len(bad),
        "passed": response <= 120 and frame <= 125 and rss <= 65536 and max(cpu) <= 5,
    }


def main():
    base = HERE.parent / "gui/D3-observations"
    x11_metrics.ROOT = base / "D3-x11-diagnostic/x11-diagnostic"
    x11 = x11_metrics.observe(2, 900, 700)
    wl = wayland_cell(
        base / "D3-wayland-diagnostic/wayland-matrix/wayland-200-900x700", 2, 900, 700
    )
    result = {
        "status": "D3_DIAGNOSTICS_RECOMPOSED",
        "x11": x11,
        "wayland": wl,
        "method": "Own parser of raw logs/samples; exact counts, PID/geometry/time correlation, maxima and ticks/Hz/wall.",
        "limits": "Diagnostic cells only, not twelve-cell matrix. No GUI/renderer replay. Valid failures preserved; D3 restricted fill not accepted by a passing Wayland cell.",
    }
    (HERE / "D3-diagnostics-independent.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
