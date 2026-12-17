"""Independent D12 matrix reduction from exact nominal raw runs."""

import json
import sys
from pathlib import Path

import diagnostics
import x11_metrics

HERE = Path(__file__).resolve().parent
RAW = Path("/tmp/ox-f0-r4-gui-ncSJzZ52")
SCALES = (1, 1.5, 2)
SIZES = ((640, 480), (900, 700))


def x11():
    x11_metrics.ROOT = RAW / "D12-x11-matrix/x11-matrix"
    summary = json.loads((x11_metrics.ROOT / "summary.json").read_text())
    rows = []
    for scale in SCALES:
        for width, height in SIZES:
            row = x11_metrics.observe(scale, width, height)
            path = x11_metrics.ROOT / row["cell"]
            frames, malformed = x11_metrics.records(
                (path / "app-stderr.log").read_text(), "OX_F0_CLIENT_FRAME", ("success",)
            )
            if not (frames and (not malformed) and all(f["success"] == "true" for f in frames)):
                raise AssertionError
            (material,) = [c for c in summary["cells"] if c["cell"] == row["cell"]]
            if not (material["exit"] == 0 and (not material["timeout"])):
                raise AssertionError
            if not (row["maximum_response_ms"] == material["maximum_response_ms"]):
                raise AssertionError
            if not (row["maximum_frame_ms"] == material["maximum_client_frame_ms"]):
                raise AssertionError
            if not (row["maximum_rss_kib"] == material["peak_rss_kib"]):
                raise AssertionError
            row["collector_exit"] = material["exit"]
            row["all_logged_frame_success"] = True
            rows.append(row)
    return rows


def wayland():
    root = RAW / "D12-wayland-matrix/wayland-matrix"
    return [
        diagnostics.wayland_cell(
            root / f"wayland-{int(scale * 100)}-{width}x{height}", scale, width, height
        )
        for scale in SCALES
        for width, height in SIZES
    ]


def main():
    mode = sys.argv[1] if len(sys.argv) == 2 else "x11"
    if mode not in ("x11", "both"):
        raise AssertionError
    rows = [{"backend": "x11", **r} for r in x11()]
    if mode == "both":
        rows += [{"backend": "wayland", **r} for r in wayland()]
    result = {
        "status": "D12_MATRIX_RECOMPOSED",
        "mode": mode,
        "rows": rows,
        "cells": len(rows),
        "passed_cells": sum(r["passed"] for r in rows),
        "measured_responses": sum(r["measured"] for r in rows),
        "warmups": sum(r["warmups"] for r in rows),
        "idle_cpu_windows": sum(len(r["cpu_percent_each"]) for r in rows),
        "method": "Own raw parsers; exact counts, PID/geometry/time frame correlation, response/frame maxima, sampled RSS and CPU ticks/Hz/wall. Summary values only cross-checked after independent reduction.",
        "limits": "No GUI replay. X11 adopted +2 ms correlation allowance; nested capture/input observer overhead and sampled RSS; client return is not physical scanout. Valid D12 diagnostic failure remains part of the budget verdict regardless of matrix results.",
    }
    output = HERE / (
        "D12-matrix-independent.json" if mode == "both" else "D12-x11-matrix-independent.json"
    )
    output.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
