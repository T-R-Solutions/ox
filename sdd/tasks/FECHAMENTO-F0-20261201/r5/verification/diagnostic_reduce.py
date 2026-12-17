"""Independent stage/class reduction of one explicitly archived diagnostic cell."""

import argparse
import importlib
import json
import re
import statistics
import sys
from pathlib import Path

sys.dont_write_bytecode = True
reduce_gui = importlib.import_module("reduce_gui")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("cell", type=Path)
    args = parser.parse_args()
    path = args.cell.absolute()
    raw = reduce_gui.read(path / "raw.log").decode()
    stderr = reduce_gui.read(path / "app-stderr.log").decode()
    responses, bad = reduce_gui.records(
        raw,
        "OX_F0_X11_RESPONSE",
        "pid sample phase elapsed_ms action_unix_ns changed_unix_ns".split(),
    )
    if not (not bad and len(responses) == 23):
        raise AssertionError
    measured = [r for r in responses if r["phase"] == "measured"]
    if not (len(measured) == 20):
        raise AssertionError
    events = []
    for line in stderr.splitlines():
        if "OX_F0_DIAGNOSTIC_B" not in line:
            continue
        header = dict(
            re.findall(r"(pid|sequence|unix_ns|total_ns|width|height|success)=([^\s]+)", line)
        )
        if not (set(header) == set("pid sequence unix_ns total_ns width height success".split())):
            raise AssertionError
        row = {k: int(v) if k != "success" else v for k, v in header.items()}
        for name, size in [
            ("stage_ns", 24),
            ("stage_calls", 24),
            ("class_attempts", 16),
            ("class_skipped", 16),
            ("class_fills", 16),
            ("class_fill_ns", 16),
        ]:
            (match,) = re.findall(r"\b" + name + r"=(\[[^\]]*\])", line)
            row[name] = json.loads(match)
            if not (
                len(row[name]) == size and all(isinstance(v, int) and v >= 0 for v in row[name])
            ):
                raise AssertionError
        if not (row["success"] == "true"):
            raise AssertionError
        if not (
            all(
                (
                    a - s == f
                    for a, s, f in zip(
                        row["class_attempts"],
                        row["class_skipped"],
                        row["class_fills"],
                        strict=False,
                    )
                )
            )
        ):
            raise AssertionError
        if not (sum(row["class_fills"]) == row["stage_calls"][19]):
            raise AssertionError
        if not (sum(row["class_fill_ns"]) == row["stage_ns"][19]):
            raise AssertionError
        if not (sum(row["stage_ns"][:5]) <= row["total_ns"]):
            raise AssertionError
        if not (row["stage_ns"][19] <= row["stage_ns"][7] <= row["stage_ns"][2] <= row["total_ns"]):
            raise AssertionError
        if not (sum(row["stage_ns"][7:11]) <= row["stage_ns"][2]):
            raise AssertionError
        if not (row["stage_ns"][11] == row["stage_ns"][21] == 0):
            raise AssertionError
        events.append(row)
    if not (events):
        raise AssertionError
    heavy = []
    for response in measured:
        correlated = [
            r
            for r in events
            if r["pid"] == int(response["pid"])
            and int(response["action_unix_ns"])
            <= r["unix_ns"]
            <= int(response["changed_unix_ns"]) + 2_000_000
        ]
        if not (correlated):
            raise AssertionError
        largest = max(correlated, key=lambda r: r["total_ns"])
        heavy.append(
            dict(
                largest,
                sample=response["sample"],
                response_ms=float(response["elapsed_ms"]),
                correlated_count=len(correlated),
            )
        )
    by_class = []
    for index in range(16):
        by_class.append(
            {
                "class": index,
                "solid": bool(index & 1),
                "normalized_radius_zero": bool(index & 2),
                "physical_edges_integral": bool(index & 4),
                "mask_some": bool(index & 8),
                "attempts": sum(r["class_attempts"][index] for r in heavy),
                "skipped": sum(r["class_skipped"][index] for r in heavy),
                "fills": sum(r["class_fills"][index] for r in heavy),
                "fill_ms_total": sum(r["class_fill_ns"][index] for r in heavy) / 1e6,
            }
        )
    result = {
        "status": "DIAGNOSTIC_STAGES_CLASSES_RECOMPOSED",
        "cell": str(path),
        "events_parsed": len(events),
        "heavy_frames": len(heavy),
        "maximum_response_ms": max(r["response_ms"] for r in heavy),
        "median_stage_ms": [
            statistics.median(r["stage_ns"][i] / 1e6 for r in heavy) for i in range(24)
        ],
        "maximum_stage_ms": [max(r["stage_ns"][i] / 1e6 for r in heavy) for i in range(24)],
        "classes_over_heavy_frames": by_class,
        "heavy_frame_records": heavy,
        "method": "Own parser of raw diagnostic arrays; validate lengths/nonnegative values, class count/time equalities, disjoint top spans and nested containment; correlate PID/epoch to all twenty measured responses and select largest total per response.",
        "limits": "Diagnostic instrumented binary only, not acceptance timing; sequential subspans contain instrumentation and scheduler time. Class denominator is non-discarded fill calls, excluding background/border/shadow/text/images. No CPU-exclusive attribution or raster equivalence inferred.",
    }
    out = Path(__file__).resolve().parent / "diagnostic-stages-independent.json"
    out.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({k: v for k, v in result.items() if k != "heavy_frame_records"}, indent=2))


if __name__ == "__main__":
    main()
