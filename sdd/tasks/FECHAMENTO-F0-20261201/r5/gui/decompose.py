"""Decompose the X11 timing of one recorded cell without changing its oracle."""

import argparse
import json
from collections import Counter
from hashlib import file_digest
from itertools import pairwise
from pathlib import Path
from statistics import median


def view(source, cell_name):
    with source.open("rb") as stream:
        fingerprint = file_digest(stream, "sha256").hexdigest()
    record = json.loads(source.read_bytes())
    if "cells" in record:
        (cell,) = [value for value in record["cells"] if value["cell"] == cell_name]
    else:
        cell = record
        if cell["cell"] != cell_name:
            raise ValueError("The file does not identify the requested X11 cell")

    samples = []
    for example in cell["frame_correlations"]:
        response = example["response"]
        action = int(response["action_unix_ns"])
        pixel = int(response["changed_unix_ns"])
        frames = sorted(example["frames"], key=lambda frame: int(frame["unix_ns"]))
        if not frames or any(frame["pid"] != response["pid"] for frame in frames):
            raise ValueError(f"Unbound frame for sample {response['sample']}")
        intervals = [
            {
                "ret_ms": (int(frame["unix_ns"]) - action) / 1e6,
                "frame_ms": float(frame["elapsed_ms"]),
            }
            for frame in frames
        ]
        # Keep clocks at their observed precision. A small negative gap can be
        # a timestamp effect, and must not be clamped or removed.
        pre = intervals[0]["ret_ms"] - intervals[0]["frame_ms"]
        post = (pixel - int(frames[-1]["unix_ns"])) / 1e6
        cadence = [
            following["ret_ms"] - following["frame_ms"] - previous["ret_ms"]
            for previous, following in pairwise(intervals)
        ]
        samples.append(
            {
                "sample": response["sample"],
                "response_ms": float(response["elapsed_ms"]),
                "frames": intervals,
                "pre_frame_ms": pre,
                "gaps_ms": cadence,
                "longest_frame_ms": max(frame["frame_ms"] for frame in intervals),
                "post_last_frame_ms": post,
            }
        )
    keys = ("response_ms", "pre_frame_ms", "longest_frame_ms", "post_last_frame_ms")
    return {
        "cell": cell["cell"],
        "material_path": str(source),
        "material_sha256": fingerprint,
        "frames_per_sample": dict(sorted(Counter(len(row["frames"]) for row in samples).items())),
        "median_ms": {key: median(row[key] for row in samples) for key in keys},
        "maximum_ms": {key: max(row[key] for row in samples) for key in keys},
        "worst_response": max(samples, key=lambda row: row["response_ms"])["sample"],
        "samples": samples,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("summary", type=Path)
    parser.add_argument("--cell", default="x11-2-900x700")
    arguments = parser.parse_args()
    print(json.dumps(view(arguments.summary, arguments.cell), indent=2))
