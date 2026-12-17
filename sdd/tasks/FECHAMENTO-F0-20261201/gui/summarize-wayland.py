"""Summarize an explicitly selected Wayland measurement directory."""

import argparse
import json
import re
from hashlib import sha256
from pathlib import Path

FRAME = re.compile(
    r"^OX_F0_CLIENT_FRAME pid=(?P<pid>\d+) window=\S+ "
    r"elapsed_ms=(?P<ms>[\d.]+) unix_ns=(?P<time>\d+) success=(?P<ok>true|false) "
    r"result=.* physical_width=(?P<pw>\d+) physical_height=(?P<ph>\d+) "
    r"logical_width=(?P<lw>[\d.]+) logical_height=(?P<lh>[\d.]+) scale=(?P<scale>[\d.]+)$"
)


def summarize_cell(folder):
    results = folder / "samples.json"
    if not results.is_file():
        return {"cell": folder.name, "outcome": "missing observations"}
    samples = json.loads(results.read_text())
    frames = []
    rejected = []
    for line_number, line in enumerate((folder / "client.log").read_text().splitlines(), start=1):
        if (match := FRAME.fullmatch(line)) is not None:
            frames.append({"line": line_number, **match.groupdict()})
        elif "OX_F0_CLIENT_FRAME " in line:
            rejected.append({"line": line_number, "line_sha256": sha256(line.encode()).hexdigest()})
    trials = samples["response"]
    first_trial = next(iter(samples["warmups"] + trials), None)
    for item in rejected:
        next_frame = next((frame for frame in frames if frame["line"] > item["line"]), None)
        before_trials = (
            first_trial is not None
            and next_frame is not None
            and int(next_frame["time"]) < first_trial["start_unix_ns"]
        )
        item["phase"] = "startup before first warmup" if before_trials else "unresolved"
        if next_frame is not None:
            item["next_valid_frame_line"] = next_frame["line"]
            item["next_valid_frame_unix_ns"] = int(next_frame["time"])
    key = (
        samples["pid"],
        *samples["physical_client_size"],
        *samples["logical_size"],
        samples["scale"],
    )
    matching = []
    invalid = []
    for index, trial in enumerate(trials):
        interval = [
            frame
            for frame in frames
            if trial["start_unix_ns"] <= int(frame["time"]) <= trial["observed_unix_ns"]
        ]
        durations = []
        for frame in interval:
            identity = (
                int(frame["pid"]),
                int(frame["pw"]),
                int(frame["ph"]),
                float(frame["lw"]),
                float(frame["lh"]),
                float(frame["scale"]),
            )
            if frame["ok"] == "true" and identity == key:
                durations.append(float(frame["ms"]))
            else:
                invalid.append({"trial": index, "frame": frame})
        matching.append(durations)
    output = {
        "cell": folder.name,
        "outcome": samples["outcome"],
        "failure": samples.get("failure"),
        "pid": samples["pid"],
        "binary_sha256": samples["binary_sha256"],
        "warmup_count": len(samples["warmups"]),
        "response_count": len(trials),
        "max_response_ms": max((trial["response_ms"] for trial in trials), default=None),
        "matched_frames": sum(bool(group) for group in matching),
        "max_frame_ms": max((ms for group in matching for ms in group), default=None),
        "invalid_frames": invalid,
        "malformed_frame_lines": rejected,
        "max_rss_kib": samples["max_rss_kib"],
        "idle_percent": [idle["percent_of_one_core"] for idle in samples["idle_cpu"]],
        "frame_intervals_ms": matching,
    }
    output["meets_numeric_limits"] = (
        output["outcome"] == "observed"
        and output["warmup_count"] == 3
        and output["response_count"] == output["matched_frames"] == 20
        and not invalid
        and all(item["phase"] == "startup before first warmup" for item in rejected)
        and len(output["idle_percent"]) == 3
        and output["max_response_ms"] <= 120
        and output["max_frame_ms"] <= 125
        and output["max_rss_kib"] <= 64 * 1024
        and max(output["idle_percent"]) <= 5
    )
    return output


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("matrix", type=Path)
    args = parser.parse_args()
    cells = [
        summarize_cell(args.matrix / f"wayland-{scale}-{size}")
        for scale in (100, 150, 200)
        for size in ("640x480", "900x700")
    ]
    print(json.dumps(cells, indent=2))
    return 0 if all(cell.get("meets_numeric_limits") for cell in cells) else 1


if __name__ == "__main__":
    raise SystemExit(main())
