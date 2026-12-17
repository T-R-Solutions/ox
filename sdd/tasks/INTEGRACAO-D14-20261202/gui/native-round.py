"""Run a bound F0 matrix or native journey and retain the observed inputs."""

import argparse
import importlib.util
import json
import runpy
import shutil
import subprocess
import sys
import tempfile
import time
from hashlib import file_digest
from pathlib import Path

from PIL import Image, ImageChops

REPO = Path(__file__).resolve().parents[4]
PREVIOUS = REPO / "sdd/tasks/FECHAMENTO-F0-20261201"
LAUNCHER = PREVIOUS / "r3/gui/run_native.py"
RESULTS = REPO / "sdd/tasks/INTEGRACAO-D14-20261202/gui"
LIMIT = 1024 * 1024
JOURNEYS = (
    "local_task_rendered_flow",
    "cancel_verification_observes_oracle_exit_in_ui",
    "keyboard_focus_activation_and_exit",
    "explorer_replaces_the_active_document_heading",
    "real_window_toggle_and_exit_button",
    "native_close_returns_success",
)
FOCUS = ("keyboard-before-focus", "keyboard-file-focus-backward")
HELPERS = ("local-task", "task-oracle", "held-task-oracle")


def sha(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def write_json(path, value):
    with path.open("x") as stream:
        stream.write(json.dumps(value, indent=2, ensure_ascii=False) + "\n")


def regular(path):
    return path.is_file() and path.resolve(strict=True) == path


def cell_material(run, backend):
    matrix = run / f"{backend}-matrix"
    records = []
    if backend == "x11":
        records.extend((matrix / "inputs.json", matrix / "summary.json"))
        cells = (
            f"x11-{scale}-{size}" for scale in ("1", "1.5", "2") for size in ("640x480", "900x700")
        )
        names = ("raw.log", "app-stderr.log", "summary.json")
    else:
        records.append(matrix / "pipewire.log")
        cells = (
            f"wayland-{scale}-{size}"
            for scale in (100, 150, 200)
            for size in ("640x480", "900x700")
        )
        names = ("samples.json", "client.log")
    records.extend(matrix / cell / name for cell in cells for name in names)
    return records


def journey_material(run, backend):
    if backend == "x11":
        return [run / f"{case}.log" for case in JOURNEYS] + [
            run / "ppm" / f"keyboard_focus_activation_and_exit--{name}.ppm" for name in FOCUS
        ]
    return [run / name for name in ("pipewire.log", "wayland-app.log", "gstreamer.log")] + sorted(
        run.glob("wayland-*.png")
    )


def archive(raw, output, files):
    records = []
    for path in files:
        relative = path.relative_to(raw)
        entry = {"raw_path": str(path), "relative": str(relative), "observed": path.exists()}
        if path.exists():
            if not regular(path):
                raise ValueError(f"Unexpected measurement path: {path}")
            size, digest = path.stat().st_size, sha(path)
            entry.update(bytes=size, sha256=digest)
            if size <= LIMIT:
                target = output / relative
                target.parent.mkdir(exist_ok=True, parents=True)
                shutil.copyfile(path, target)
                if sha(target) != digest:
                    raise ValueError(f"Measurement changed during retention: {path}")
                entry["retained_as"] = str(relative)
            else:
                entry["retention_limit"] = "over the 1 MiB per-file SDD limit"
        records.append(entry)
    return records


def focus_result(run, output):
    captures = journey_material(run, "x11")[-2:]
    if not all(regular(path) for path in captures):
        return None
    frames = []
    for name, source in zip(FOCUS, captures, strict=False):
        with Image.open(source) as opened:
            frame = opened.convert("RGB")
        destination = output / f"{name}.png"
        frame.save(destination)
        with Image.open(destination) as saved:
            if frame.tobytes() != saved.convert("RGB").tobytes():
                raise ValueError(f"PNG retained with a pixel difference: {destination}")
        frames.append(frame)
    if frames[0].size != frames[1].size:
        raise ValueError("Focus observations have different image sizes")
    diff = ImageChops.difference(*frames)
    return {
        "size": list(frames[0].size),
        "changed_rgb_pixels": sum(pixel != (0, 0, 0) for pixel in diff.get_flattened_data()),
        "max_channel_delta": max(channel[1] for channel in diff.getextrema()),
        "images": {f"{name}.png": sha(output / f"{name}.png") for name in FOCUS},
    }


def matrix_result(run, backend):
    matrix = run / f"{backend}-matrix"
    if backend == "x11":
        summary = matrix / "summary.json"
        if not regular(summary):
            return []
        return [
            {
                "cell": row["cell"],
                "passed": row["passed"],
                "response_ms": row["maximum_response_ms"],
                "frame_ms": row["maximum_client_frame_ms"],
                "rss_kib": row["peak_rss_kib"],
                "idle_cpu_percent": [
                    float(window["cpu_percent_one_core"]) for window in row["cpu_windows"]
                ],
            }
            for row in json.loads(summary.read_bytes())["cells"]
        ]
    summarize = runpy.run_path(str(PREVIOUS / "gui/summarize-wayland.py"))["summarize_cell"]
    records = []
    for scale in (100, 150, 200):
        for size in ("640x480", "900x700"):
            cell = matrix / f"wayland-{scale}-{size}"
            if all(regular(cell / name) for name in ("samples.json", "client.log")):
                row = summarize(cell)
                records.append(
                    {
                        "cell": cell.name,
                        "passed": row.get("meets_numeric_limits", False),
                        "response_ms": row.get("max_response_ms"),
                        "frame_ms": row.get("max_frame_ms"),
                        "rss_kib": row.get("max_rss_kib"),
                        "idle_cpu_percent": row.get("idle_percent"),
                    }
                )
    return records


def collect(artifact, mode, label):
    raw = Path(tempfile.mkdtemp(prefix="oxd14-"))
    output = RESULTS / label
    output.mkdir(parents=True)
    print(f"Raw outputs: {raw}", flush=True)
    data = json.loads(artifact.read_bytes())
    names = (
        ("app_binary", "test_binary")
        if mode == "matrix"
        else ("native_app_binary", "native_test_binary")
    )
    bound = {}
    for name in names:
        binary = Path(data[name])
        if (
            not binary.is_relative_to(artifact.parent)
            or not regular(binary)
            or sha(binary) != data[f"{name}_sha256"]
        ):
            raise ValueError(f"Unexpected or changed executable: {name}")
        bound[binary] = data[f"{name}_sha256"]
    if mode == "journey":
        app = Path(data["native_app_binary"])
        for name in HELPERS:
            helper = app.with_name(name)
            if not regular(helper):
                raise ValueError(f"Missing Wayland fixture executable: {name}")
            bound[helper] = sha(helper)
    if data.get("extra_env"):
        raise ValueError("Unexpected environment overrides in artifact")
    input_digest = sha(artifact)
    runner = Path(__file__).resolve()
    runner_digest = sha(runner)
    records = []
    summary = {}
    for backend in ("x11", "wayland"):
        run_name = f"{backend}-{mode}"
        run = raw / run_name
        if mode == "journey" and backend == "x11":
            command = [
                "/usr/bin/python3",
                "-B",
                str(runner),
                "--x11-private-journeys",
                str(artifact),
                str(run),
            ]
        else:
            command = [
                "/usr/bin/python3",
                "-B",
                str(LAUNCHER),
                str(artifact),
                str(run),
                backend,
                mode,
            ]
        print(f"Launching {run_name}", flush=True)
        before = Path("/proc/loadavg").read_text().strip()
        started = time.monotonic()
        log_path = raw / f"{run_name}.log"
        with log_path.open("x") as log:
            result = subprocess.run(
                command,
                cwd=raw,
                env={"PATH": "/usr/bin:/bin", "TMPDIR": "/tmp"},
                stdout=log,
                stderr=subprocess.STDOUT,
                check=False,
            )
        summary[backend] = {
            "command": command,
            "exit": result.returncode,
            "elapsed_s": time.monotonic() - started,
            "load_before": before,
            "load_after": Path("/proc/loadavg").read_text().strip(),
        }
        material = [log_path, run / "launch.json", run / "mutter.log"]
        if backend == "x11":
            material.append(run / "xwayland.log")
        material.extend(
            cell_material(run, backend) if mode == "matrix" else journey_material(run, backend)
        )
        records.extend(archive(raw, output, material))
        if mode == "matrix":
            cells = matrix_result(run, backend)
            summary[backend]["cells"] = cells
            summary[backend]["passed"] = (
                result.returncode == 0 and len(cells) == 6 and all(row["passed"] for row in cells)
            )
        elif backend == "x11":
            focus = focus_result(run, output)
            summary[backend]["cases"] = list(JOURNEYS)
            summary[backend]["focus_return"] = focus
            summary[backend]["passed"] = (
                result.returncode == 0 and focus is not None and focus["changed_rgb_pixels"] == 0
            )
        else:
            summary[backend]["passed"] = result.returncode == 0
        print(f"{run_name} exit {result.returncode}", flush=True)
    if (
        sha(artifact) != input_digest
        or sha(runner) != runner_digest
        or any(not regular(path) or sha(path) != value for path, value in bound.items())
    ):
        raise ValueError("Artifact binding changed during the round")
    write_json(output / "manifest.json", records)
    write_json(
        output / "summary.json",
        {
            "artifact": str(artifact),
            "artifact_sha256": input_digest,
            "executables": {str(path): value for path, value in bound.items()},
            "runner_sha256": runner_digest,
            "launcher_sha256": sha(LAUNCHER),
            "runs": summary,
        },
    )
    return int(not all(value["passed"] for value in summary.values()))


def private_x11_journeys(artifact, output):
    if (
        not artifact.is_relative_to("/tmp")
        or artifact.parent == Path("/tmp")
        or not regular(artifact)
    ):
        raise ValueError("Expected frozen artifact under a named temporary directory")
    if (
        output.parent.parent != Path("/tmp")
        or not output.parent.name.startswith("oxd14-")
        or output.name != "x11-journey"
    ):
        raise ValueError("Expected a private output directory for X11 journeys")
    spec = importlib.util.spec_from_file_location("f0_reference_launcher", LAUNCHER)
    launcher = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(launcher)
    launcher.X11_JOURNEYS = JOURNEYS
    sys.argv = [str(LAUNCHER), str(artifact), str(output), "x11", "journey"]
    launcher.main()


if __name__ == "__main__":
    if len(sys.argv) == 4 and sys.argv[1] == "--x11-private-journeys":
        private_x11_journeys(Path(sys.argv[2]), Path(sys.argv[3]))
        sys.exit(0)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("artifact", type=Path)
    parser.add_argument("mode", choices=("matrix", "journey"))
    parser.add_argument("label")
    args = parser.parse_args()
    if (
        not args.artifact.is_relative_to("/tmp")
        or args.artifact.parent == Path("/tmp")
        or not regular(args.artifact)
        or not args.label.isidentifier()
    ):
        parser.error("Supply an absolute regular artifact under /tmp and a simple output label")
    sys.exit(collect(args.artifact, args.mode, args.label))
