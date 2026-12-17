"""Bind diagnostic compositor stages to recorded X11 client frames."""

import argparse
import json
import re
from hashlib import file_digest
from pathlib import Path
from statistics import median

FIELD = re.compile(r"(\w+)=(\[[^\]]*\]|[^\s]+)")


def fields(line):
    return dict(FIELD.findall(line))


def fingerprint(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def correlate(summary_path, log, plan):
    config = json.loads(plan.read_bytes())
    summary = json.loads(summary_path.read_bytes())
    (cell,) = summary["cells"]
    pending = None
    paired = {}
    diagnostic_count = 0
    for line in log.read_text().splitlines():
        if line.startswith("OX_F0_DIAGNOSTIC_B "):
            if pending is not None:
                raise ValueError("Unpaired compositor marker")
            pending = fields(line)
            diagnostic_count += 1
        elif line.startswith("OX_F0_CLIENT_FRAME "):
            current = fields(line)
            if pending is None:
                raise ValueError("Unpaired client frame")
            if (pending["pid"], pending["width"], pending["height"], pending["success"]) != (
                current["pid"],
                current["physical_width"],
                current["physical_height"],
                current["success"],
            ):
                raise ValueError("Compositor/client frame identity mismatch")
            if int(current["unix_ns"]) < int(pending["unix_ns"]):
                raise ValueError("Unexpected marker order")
            key = (current["pid"], current["unix_ns"])
            if key in paired:
                raise ValueError("Repeated client frame identity")
            paired[key] = pending
            pending = None
    if pending is not None:
        raise ValueError("Unpaired final compositor marker")

    samples = []
    for attempt in cell["frame_correlations"]:
        frame = max(attempt["frames"], key=lambda frame: float(frame["elapsed_ms"]))
        item = paired[(str(frame["pid"]), str(frame["unix_ns"]))]
        stages = json.loads(item["stage_ns"])
        fill_classes = json.loads(item["class_fill_ns"])
        names = config["stages"]
        if len(stages) != len(names) or len(fill_classes) != 16:
            raise ValueError("Unexpected diagnostic schema")
        samples.append(
            {
                "sample": attempt["response"]["sample"],
                "sequence": int(item["sequence"]),
                "response_ms": float(attempt["response"]["elapsed_ms"]),
                "frame_ms": float(frame["elapsed_ms"]),
                "compositor_ms": int(item["total_ns"]) / 1e6,
                "stages_ms": {name: value / 1e6 for name, value in zip(names, stages, strict=True)},
                "classes_ms": [value / 1e6 for value in fill_classes],
                "class_fills": json.loads(item["class_fills"]),
            }
        )
    return {
        "cell": cell["cell"],
        "diagnostic_count": diagnostic_count,
        "sha256": {str(path): fingerprint(path) for path in (summary_path, log, plan)},
        "stage_medians_ms": {
            name: median(row["stages_ms"][name] for row in samples) for name in names
        },
        "fill_class_medians_ms": [
            median(row["classes_ms"][i] for row in samples) for i in range(16)
        ],
        "samples": samples,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("summary", type=Path)
    parser.add_argument("client_log", type=Path)
    parser.add_argument("plan", type=Path)
    arguments = parser.parse_args()
    print(json.dumps(correlate(arguments.summary, arguments.client_log, arguments.plan), indent=2))
