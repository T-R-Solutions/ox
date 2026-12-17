"""Retain measured F0 cells and reduce them to the adopted budget checks."""

import argparse
from hashlib import file_digest
import json
from pathlib import Path
import runpy
import shutil


TASK = Path(__file__).resolve().parents[2]
RETAIN_LIMIT = 1024 * 1024
SCALES = (100, 150, 200)
SIZES = ("640x480", "900x700")


def describe_file(root, output, path):
    if not path.is_file():
        return {"path": str(path), "observed": False}
    if path.resolve(strict=True) != path or not path.is_relative_to(root):
        raise ValueError(f"Unexpected origin for retained measurement: {path}")
    with path.open("rb") as source:
        digest = file_digest(source, "sha256").hexdigest()
    size = path.stat().st_size
    entry = {"path": str(path), "bytes": size, "sha256": digest}
    if size <= RETAIN_LIMIT:
        dest = output / path.relative_to(root)
        dest.parent.mkdir(parents=True, exist_ok=True)
        with path.open("rb") as source, dest.open("xb") as saved:
            shutil.copyfileobj(source, saved)
        with dest.open("rb") as saved:
            if file_digest(saved, "sha256").hexdigest() != digest:
                raise RuntimeError(f"Measurement changed while archiving: {path}")
        entry["retained_as"] = str(dest.relative_to(output))
    else:
        entry["retention_limit"] = "per-file archive limit is 1 MiB"
    return entry


def x11_observation(cell):
    return {
        "name": cell["cell"],
        "response_ms": cell["maximum_response_ms"],
        "client_frame_ms": cell["maximum_client_frame_ms"],
        "rss_kib": cell["peak_rss_kib"],
        "cpu_percent_each": [float(item["cpu_percent_one_core"]) for item in cell["cpu_windows"]],
        "measured_responses": sum(item["phase"] == "measured" for item in cell["responses"]),
        "failed_checks": [key for key, result in cell["checks"].items() if result is not True],
        "command_exit": cell["exit"],
    }


def wayland_observation(cell, summarize):
    result = summarize(cell)
    return {
        "name": result["cell"], "response_ms": result.get("max_response_ms"),
        "client_frame_ms": result.get("max_frame_ms"), "rss_kib": result.get("max_rss_kib"),
        "cpu_percent_each": result.get("idle_percent"), "measured_responses": result.get("response_count"),
        "all_checks_pass": result.get("meets_numeric_limits", False), "outcome": result.get("outcome"),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("archive", type=Path)
    options = parser.parse_args()
    root = options.root.resolve(strict=True)
    if not root.is_relative_to("/tmp") or not root.parts[2].startswith("ox-f0-r3-gui-"):
        parser.error("root must be an owned r3 measurement directory")
    output = options.archive
    output.mkdir()
    summarize = runpy.run_path(str(TASK / "gui" / "summarize-wayland.py"))["summarize_cell"]
    runs = {}
    material = [root / "measurement-exits.log", root / "C-wayland-budget.json"]
    for name in ("C-x11-matrix", "C-wayland-matrix", "A-x11-diagnostic", "B-x11-diagnostic"):
        base = root / name
        for suffix in ("launch.log", "load-before", "load-after"):
            material.append(root / f"{name}.{suffix}")
        material.extend((base / "launch.json", base / "mutter.log"))
        if "x11" in name:
            selection = "x11-diagnostic" if name.endswith("diagnostic") else "x11-matrix"
            data = base / selection
            summary = data / "summary.json"
            material.extend((base / "xwayland.log", data / "inputs.json", summary))
            if summary.is_file():
                result = json.loads(summary.read_bytes())
                cells = [x11_observation(cell) for cell in result["cells"]]
                runs[name] = {"cells": cells, "full_matrix_pass": result["passed"]}
                for cell in cells:
                    directory = data / cell["name"]
                    material.extend(directory / item for item in ("raw.log", "app-stderr.log"))
            else:
                runs[name] = {"cells": [], "outcome": "missing summary"}
        else:
            data = base / "wayland-matrix"
            material.append(data / "pipewire.log")
            cell_paths = [data / f"wayland-{scale}-{size}" for scale in SCALES for size in SIZES]
            cells = [wayland_observation(cell, summarize) for cell in cell_paths]
            runs[name] = {"cells": cells, "full_matrix_pass": all(cell["all_checks_pass"] for cell in cells)}
            for cell in cell_paths:
                material.extend(cell / item for item in ("samples.json", "client.log"))
    (output / "manifest.json").write_text(json.dumps(
        [describe_file(root, output, path) for path in material], indent=2
    ) + "\n")
    (output / "summary.json").write_text(json.dumps(runs, indent=2) + "\n")


if __name__ == "__main__":
    main()
