"""Retain measured F0 cells and reduce them to the adopted budget checks."""

import argparse
import json
import os
import runpy
import shutil
import stat
from hashlib import file_digest
from pathlib import Path

TASK = Path(__file__).resolve().parents[2]
RETAIN_LIMIT = 1024 * 1024
SCALES = (100, 150, 200)
SIZES = ("640x480", "900x700")


def checked_input(root, path, *, directory=False, optional=False):
    if ".." in path.parts:
        raise ValueError(f"Parent traversal is not permitted: {path}")
    path = path.absolute()
    if not path.is_relative_to(root):
        raise ValueError(f"Input is outside the measurement root: {path}")
    components = [root]
    for part in path.relative_to(root).parts:
        components.append(components[-1] / part)
    for current in components:
        try:
            info = current.lstat()
        except FileNotFoundError:
            if optional:
                return None
            raise
        is_directory = current != path or directory
        valid_type = stat.S_ISDIR(info.st_mode) if is_directory else stat.S_ISREG(info.st_mode)
        if not valid_type or info.st_uid != os.getuid() or info.st_mode & 0o022:
            raise ValueError(f"Expected an owned input protected from other writers: {current}")
    return path


def checked_root(path, prefix):
    if ".." in path.parts:
        raise ValueError("Measurement root must not contain parent traversal")
    path = path.absolute()
    temporary_root = Path("/tmp")
    if (
        not path.is_relative_to(temporary_root)
        or len(path.parts) < 3
        or not path.parts[2].startswith(prefix)
    ):
        raise ValueError(f"Expected an owned {prefix} measurement directory under /tmp")
    info = temporary_root.lstat()
    if not stat.S_ISDIR(info.st_mode) or (info.st_mode & 0o022 and not info.st_mode & stat.S_ISVTX):
        raise ValueError("Expected an ordinary temporary root protected by the sticky bit")
    return checked_input(Path(*path.parts[:3]), path, directory=True)


def create_output(path):
    if ".." in path.parts:
        raise ValueError("Output must not contain parent traversal")
    path = path.absolute()
    current = Path(path.anchor)
    for part in path.parent.parts[1:]:
        current = current / part
        info = current.lstat()
        trusted_tmp = current == Path("/tmp") and info.st_mode & stat.S_ISVTX
        if (
            not stat.S_ISDIR(info.st_mode)
            or (info.st_uid not in (0, os.getuid()) and not trusted_tmp)
            or (info.st_mode & 0o022 and not trusted_tmp)
        ):
            raise ValueError(f"Output parent is not a protected ordinary directory: {current}")
    path.mkdir(mode=0o700)
    return path


def describe_file(root, output, path):
    if checked_input(root, path, optional=True) is None:
        return {"path": str(path), "observed": False}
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
        "name": result["cell"],
        "response_ms": result.get("max_response_ms"),
        "client_frame_ms": result.get("max_frame_ms"),
        "rss_kib": result.get("max_rss_kib"),
        "cpu_percent_each": result.get("idle_percent"),
        "measured_responses": result.get("response_count"),
        "all_checks_pass": result.get("meets_numeric_limits", False),
        "outcome": result.get("outcome"),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("archive", type=Path)
    options = parser.parse_args()
    try:
        root = checked_root(options.root, "ox-f0-r3-gui-")
        output = create_output(options.archive)
    except (OSError, ValueError) as error:
        parser.error(str(error))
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
            if checked_input(root, summary, optional=True) is not None:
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
            for cell in cell_paths:
                checked_input(root, cell / "samples.json", optional=True)
                checked_input(root, cell / "client.log", optional=True)
            cells = [wayland_observation(cell, summarize) for cell in cell_paths]
            runs[name] = {
                "cells": cells,
                "full_matrix_pass": all(cell["all_checks_pass"] for cell in cells),
            }
            for cell in cell_paths:
                material.extend(cell / item for item in ("samples.json", "client.log"))
    with (output / "manifest.json").open("x") as destination:
        destination.write(
            json.dumps([describe_file(root, output, path) for path in material], indent=2) + "\n"
        )
    with (output / "summary.json").open("x") as destination:
        destination.write(json.dumps(runs, indent=2) + "\n")


if __name__ == "__main__":
    main()
