"""Independent reduction of the two named algorithm-candidate critical probes."""

import argparse
import importlib
import json
import statistics
import sys
from pathlib import Path

sys.dont_write_bytecode = True
matrix_reduce = importlib.import_module("matrix_reduce")
reduce_gui = importlib.import_module("reduce_gui")

HERE = Path(__file__).resolve().parent


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--variant", choices=("D13", "D14"), default="D14")
    args = parser.parse_args()
    folder, label = (
        ("integer-rect-probe", "C") if args.variant == "D13" else ("opaque-rect-probe", "D")
    )
    base = HERE.parent / "gui" / folder
    checked = matrix_reduce.bundle_bytes(base)
    cell = base / (label + "-x11-diagnostic/x11-diagnostic/x11-2-900x700")
    result = reduce_gui.x11(cell, 2, 900, 700)
    inputs = json.loads(reduce_gui.read(cell.parent / "inputs.json"))
    if not (
        inputs["artifact"]
        == json.loads(
            (HERE.parent / "implementation" / (args.variant + "-artifact.json")).read_bytes()
        )
    ):
        raise AssertionError
    result["variant"] = args.variant
    result["archived_files_checked"] = len(checked)
    result["median_response_ms"] = statistics.median(
        r["response_ms"] for r in result["decomposition"]
    )
    result["median_heavy_frame_ms"] = statistics.median(
        max(r["frame_ms"]) for r in result["decomposition"]
    )
    result["median_post_last_frame_ms"] = statistics.median(
        r["post_last_return_ms"] for r in result["decomposition"]
    )
    result["method"] = (
        "Own archived raw parser and archive byte check; current candidate artifact input exact; recompute all twenty response/frame correlations, RSS and ticks/Hz/wall."
    )
    result["limits"] = (
        "Critical cell only, not matrix; nested observer client return not physical scanout; sequential comparison not randomized CPU attribution. Valid failures retained."
    )
    (HERE / (args.variant + "-critical-independent.json")).write_text(
        json.dumps(result, indent=2) + "\n"
    )
    print(json.dumps({k: v for k, v in result.items() if k != "decomposition"}, indent=2))


if __name__ == "__main__":
    main()
