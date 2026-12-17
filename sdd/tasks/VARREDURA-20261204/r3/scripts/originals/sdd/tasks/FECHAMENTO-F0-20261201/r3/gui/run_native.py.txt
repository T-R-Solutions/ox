"""Run the F0 collectors against an explicitly bound experimental build."""

import argparse
from contextlib import contextmanager
from hashlib import file_digest
import json
import os
from pathlib import Path
import resource
import runpy
import secrets
import select
import struct
import subprocess
import time


TASK = Path(__file__).resolve().parents[2]
LEGACY = TASK / "gui"
PRIV_BUS = LEGACY / "ox-f0-private-bus-probe.py"
MUTTER = LEGACY / "ox-f0-mutter-probe-union.py"
RESOLUTION = "2400x1800"
CELLS = [(scale, width, height) for scale in (1.0, 1.5, 2.0)
         for width, height in ((640, 480), (900, 700))]
X11_JOURNEYS = ("local_task_rendered_flow", "cancel_verification_observes_oracle_exit_in_ui",
                "keyboard_focus_activation_and_exit")


def identity(path):
    with path.open("rb") as source:
        return file_digest(source, "sha256").hexdigest()


def checked_artifact(artifact, key):
    binary = Path(artifact[key])
    if binary.resolve(strict=True) != binary or not binary.is_relative_to("/tmp"):
        raise ValueError(f"Expected a regular frozen executable in the experiment directory: {key}")
    if not binary.is_file() or identity(binary) != artifact[f"{key}_sha256"]:
        raise ValueError(f"Executable does not match its recorded SHA-256: {key}")
    return binary


@contextmanager
def private_mutter(runtime, output, resolution, bus):
    broker, controller = bus["start_bus"](runtime / "bus")
    stop = bus["stop"]
    env = {
        "PATH": "/usr/bin:/bin",
        "DBUS_SESSION_BUS_ADDRESS": f"unix:path={runtime / 'bus'}",
        "DBUS_SYSTEM_BUS_ADDRESS": f"unix:path={runtime / 'no-system-bus'}",
        "XDG_RUNTIME_DIR": str(runtime),
        "XDG_CONFIG_HOME": str(runtime / "config"),
        "XDG_STATE_HOME": str(runtime / "state"),
        "XDG_CACHE_HOME": str(runtime / "cache"),
        "XDG_DATA_HOME": str(runtime / "data"),
        "TMPDIR": str(runtime),
        "XDG_SESSION_TYPE": "wayland",
        "GSETTINGS_BACKEND": "memory",
        "LIBGL_ALWAYS_SOFTWARE": "1",
        "WAYLAND_DISPLAY": "wayland-ox-f0",
    }
    try:
        with (output / "mutter.log").open("xb") as log:
            command = ["mutter", "--headless", "--no-x11", "--virtual-monitor", resolution,
                       "--wayland-display", env["WAYLAND_DISPLAY"]]
            compositor = subprocess.Popen(command, cwd=runtime, env=env, stdout=log,
                                          stderr=subprocess.STDOUT, start_new_session=True)
            try:
                deadline = time.monotonic() + 10
                while not (runtime / env["WAYLAND_DISPLAY"]).is_socket():
                    if compositor.poll() is not None or time.monotonic() >= deadline:
                        raise RuntimeError(f"Private Mutter unavailable, exit {compositor.poll()}")
                    time.sleep(0.05)
                yield env
            finally:
                stop(compositor)
    finally:
        try:
            if not controller.is_closed():
                controller.close_sync(None)
        finally:
            stop(broker)


@contextmanager
def private_xwayland(runtime, env, output, stop):
    auth = runtime / "Xauthority"
    fields = (b"", b"", b"MIT-MAGIC-COOKIE-1", secrets.token_bytes(16))
    with open(auth, "xb", opener=_private_file) as token:
        token.write(struct.pack(">H", 0xFFFF))
        for field in fields:
            token.write(struct.pack(">H", len(field)) + field)
    read_fd, write_fd = os.pipe()
    try:
        with (output / "xwayland.log").open("xb") as log:
            command = ["Xwayland", "-displayfd", str(write_fd), "-geometry", RESOLUTION,
                       "-nolisten", "tcp", "-auth", str(auth)]
            process = subprocess.Popen(command, env=env, cwd=runtime, pass_fds=(write_fd,),
                                       stdout=log, stderr=subprocess.STDOUT, start_new_session=True)
            try:
                if not select.select([read_fd], [], [], 8)[0]:
                    raise RuntimeError("Private Xwayland did not publish a display")
                display = os.read(read_fd, 32).decode("ascii").strip()
                if not display.isdecimal():
                    raise RuntimeError(f"Invalid private Xwayland display: {display!r}")
                yield {**env, "DISPLAY": f":{display}", "XAUTHORITY": str(auth)}
            finally:
                stop(process)
    finally:
        os.close(read_fd)
        os.close(write_fd)


def _private_file(path, flags):
    return os.open(path, flags, 0o600)


def x11_matrix(output, env, artifact_path, cells, diagnostic):
    path = TASK / "runner_x11.py"
    runner = runpy.run_path(str(path))["_run_cells"]
    result = runner(output, env, RESOLUTION, cells, artifact_path, True, diagnostic)
    if not diagnostic and not result["passed"]:
        raise RuntimeError("X11 matrix recorded a failed criterion")


def x11_journeys(runtime, output, env, test, app):
    bridge = runpy.run_path(str(LEGACY / "ox-f0-x11-modifier-bridge.py"))["modifier_bridge"]
    capture = output / "ppm"
    capture.mkdir()
    with bridge(runtime, env["DBUS_SESSION_BUS_ADDRESS"]) as socket:
        test_env = {
            **env, "WINIT_X11_SCALE_FACTOR": "1", "OX_NATIVE_MODIFIER_SOCKET": str(socket),
            "OX_DESKTOP_CAPTURE_DIR": str(capture), "OX_F0_BINARY": str(app),
        }
        failed = []
        for case in X11_JOURNEYS:
            with (output / (case + ".log")).open("xb") as log:
                command = [str(test), "--ignored", "--test-threads=1", "--nocapture", "--exact", case]
                result = subprocess.run(command, cwd=runtime, env=test_env, stdout=log,
                                        stderr=subprocess.STDOUT, timeout=90)
                if result.returncode != 0:
                    failed.append(case)
        if failed:
            raise RuntimeError(f"X11 journeys failed: {failed}")


def wayland_journey(runtime, output, env, binary, stop):
    repo = runtime / "fixture-repo"
    bin_dir = repo / "application" / "target" / "debug"
    bin_dir.mkdir(parents=True)
    for name in ("ox", "local-task", "task-oracle", "held-task-oracle"):
        source = binary if name == "ox" else binary.with_name(name)
        if not source.is_file() or source.is_symlink():
            raise ValueError(f"Missing regular executable required by the Wayland fixture: {name}")
        os.link(source, bin_dir / name)
    os.environ["PIPEWIRE_RUNTIME_DIR"] = str(runtime)
    module = runpy.run_path(str(LEGACY / "ox-f0-wayland-journey-final.py"))
    module["probe"](runtime, env, repo, output, stop)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("artifact", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("backend", choices=("x11", "wayland"))
    parser.add_argument("mode", choices=("matrix", "diagnostic", "journey"))
    args = parser.parse_args()
    if args.mode == "diagnostic" and args.backend != "x11":
        parser.error("diagnostic mode exercises the two previously failing X11 cells")
    output = args.output.resolve()
    if not output.is_relative_to("/tmp"):
        parser.error("raw output must go to an experiment directory in /tmp")
    artifact_path = args.artifact.resolve(strict=True)
    artifact = json.loads(artifact_path.read_bytes())
    app_key = "native_app_binary" if args.mode == "journey" and "native_app_binary" in artifact else "app_binary"
    app = checked_artifact(artifact, app_key)
    test = None
    if args.backend == "x11":
        test_key = "native_test_binary" if args.mode == "journey" else "test_binary"
        test = checked_artifact(artifact, test_key)
    output.mkdir()
    (output / "launch.json").write_text(json.dumps({
        "backend": args.backend, "mode": args.mode, "artifact": str(artifact_path),
        "artifact_sha256": identity(artifact_path), "artifact_contents": artifact,
        "launcher_sha256": identity(Path(__file__)),
    }, indent=2) + "\n")

    bus = runpy.run_path(str(PRIV_BUS))
    mutter = runpy.run_path(str(MUTTER))
    stop = bus["stop"]
    resolution = "1920x1440" if args.backend == "wayland" and args.mode == "journey" else RESOLUTION
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
    with mutter["runtime_directory"]() as runtime:
        with private_mutter(runtime, output, resolution, bus) as env:
            if args.backend == "x11":
                with private_xwayland(runtime, env, output, stop) as x11:
                    if args.mode == "journey":
                        x11_journeys(runtime, output, x11, test, app)
                    else:
                        diagnostic = args.mode == "diagnostic"
                        cells = [(1.5, 900, 700), (2.0, 900, 700)] if diagnostic else CELLS
                        x11_matrix(output, x11, artifact_path, cells, diagnostic)
            elif args.mode == "journey":
                wayland_journey(runtime, output, env, app, stop)
            else:
                module = runpy.run_path(str(LEGACY / "ox-f0-wayland-matrix.py"))
                cells = [(scale, (width, height)) for scale, width, height in CELLS]
                module["matrix"](runtime, env, app, output / "wayland-matrix",
                                 mutter["configure_scale"], stop, cells, False, True, False)
    checked_artifact(artifact, app_key)
    if test is not None:
        checked_artifact(artifact, test_key)


if __name__ == "__main__":
    main()
