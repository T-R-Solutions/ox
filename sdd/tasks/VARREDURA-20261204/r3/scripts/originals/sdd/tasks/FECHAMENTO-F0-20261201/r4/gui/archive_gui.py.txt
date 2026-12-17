"""Archive specified r4 GUI runs and summarize their observed checks."""

import argparse
import json
from pathlib import Path
import re
import runpy


TASK = Path(__file__).resolve().parents[2]
RUN = re.compile(r"[A-Z][0-9]*-(x11|wayland)-(diagnostic|journey|matrix)")


def archive(root, output, names):
    old = runpy.run_path(str(TASK / "r3/gui/archive_measurements.py"))
    compare = runpy.run_path(str(TASK / "r3/gui/compare_pixels.py"))["compare"]
    wayland = runpy.run_path(str(TASK / "gui/summarize-wayland.py"))["summarize_cell"]
    output.mkdir()
    sources = []
    summary = {}
    for name in names:
        match = RUN.fullmatch(name)
        if not match:
            raise ValueError(f"Invalid run name: {name}")
        backend, mode = match.groups()
        run = root / name
        sources.extend((run / "launch.json", run / "mutter.log", root / f"{name}.launch.log",
                        root / f"{name}.exit", root / f"{name}.load-before", root / f"{name}.load-after"))
        if backend == "x11":
            sources.append(run / "xwayland.log")
        else:
            sources.append(run / "pipewire.log" if mode == "journey" else run / "wayland-matrix/pipewire.log")

        if mode == "journey":
            result = {"launcher_exit": int((root / f"{name}.exit").read_text())}
            if backend == "wayland":
                sources.append(run / "wayland-app.log")
            else:
                tests = ("local_task_rendered_flow", "cancel_verification_observes_oracle_exit_in_ui",
                         "keyboard_focus_activation_and_exit")
                sources.extend(run / f"{case}.log" for case in tests)
                prefix = run / "ppm/keyboard_focus_activation_and_exit--keyboard-"
                before = prefix.with_name(prefix.name + "before-focus.ppm")
                after = prefix.with_name(prefix.name + "file-focus-backward.ppm")
                if before.is_file() and after.is_file():
                    sources.extend((before, after))
                    result["focus_return"] = compare(before, after)
            summary[name] = result
        elif backend == "x11":
            folder = run / f"x11-{mode}"
            result = json.loads((folder / "summary.json").read_bytes())
            sources.extend((folder / "inputs.json", folder / "summary.json"))
            cells = [old["x11_observation"](cell) for cell in result["cells"]]
            for cell in cells:
                sources.extend(folder / cell["name"] / log for log in ("raw.log", "app-stderr.log"))
            summary[name] = {"cells": cells}
        else:
            wanted = [(200, "900x700")] if mode == "diagnostic" else [
                (scale, size) for scale in old["SCALES"] for size in old["SIZES"]
            ]
            directories = [run / "wayland-matrix" / f"wayland-{scale}-{size}" for scale, size in wanted]
            cells = [old["wayland_observation"](folder, wayland) for folder in directories]
            for folder in directories:
                sources.extend((folder / "samples.json", folder / "client.log"))
            summary[name] = {"cells": cells}
    (output / "manifest.json").write_text(json.dumps(
        [old["describe_file"](root, output, path) for path in sources], indent=2
    ) + "\n")
    (output / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("runs", nargs="+")
    args = parser.parse_args()
    root = args.root.resolve(strict=True)
    if not root.is_relative_to("/tmp") or not root.parts[2].startswith("ox-f0-r4-gui-"):
        parser.error("root must be an owned r4 GUI capture directory")
    if len(set(args.runs)) != len(args.runs):
        parser.error("run names must be unique")
    archive(root, args.output, args.runs)
