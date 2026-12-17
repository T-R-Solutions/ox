import importlib
import json
import os
import runpy
import stat
import subprocess
import threading
import time
from hashlib import sha256
from pathlib import Path

import gi

DESKTOP_COMMANDS = (
    "/usr/bin/Xwayland",
    "/usr/bin/xprop",
    "/usr/bin/mutter",
    "/usr/bin/gdbus",
    "/usr/bin/dbus-broker",
    "/usr/bin/pw-cli",
    "/usr/bin/pipewire",
    "/usr/bin/wireplumber",
    "/usr/bin/gst-launch-1.0",
)


def checked_desktop_command(command):
    if not isinstance(command, str) or command not in DESKTOP_COMMANDS:
        raise ValueError("Expected one of the nine literal desktop utility paths")
    unsafe_mode = 0o022 | stat.S_ISUID | stat.S_ISGID
    try:
        for ancestor in (Path("/"), Path("/usr"), Path("/usr/bin")):
            info = ancestor.lstat()
            if (
                not stat.S_ISDIR(info.st_mode)
                or info.st_uid != 0
                or info.st_mode & unsafe_mode
                or not info.st_mode & 0o111
                or not os.access(ancestor, os.X_OK)
            ):
                raise ValueError(f"Expected a protected root-owned desktop ancestor: {ancestor}")
        binary = Path(command)
        info = binary.lstat()
        if (
            not stat.S_ISREG(info.st_mode)
            or info.st_uid != 0
            or info.st_mode & unsafe_mode
            or not info.st_mode & 0o111
            or not os.access(binary, os.X_OK)
        ):
            raise ValueError(f"Expected a protected root-owned executable desktop utility: {command}")
    except OSError as error:
        raise ValueError(f"Cannot qualify desktop utility: {command}") from error


gi.require_version("Gst", "1.0")
Gst = importlib.import_module("gi.repository.Gst")

journey = runpy.run_path(str(Path(__file__).with_name("ox-f0-wayland-journey.py")))
wait_for = journey["wait_for"]
RemoteDesktop = journey["RemoteDesktop"]
GLib = journey["GLib"]


class FrameStream:
    def __init__(self, node, logical_width, scale):
        self.width = logical_width
        self.scale = scale
        self.pipeline = Gst.parse_launch(
            f"pipewiresrc path={node} ! videoconvert ! video/x-raw,format=BGRx "
            "! appsink name=frames sync=false max-buffers=1 drop=true"
        )
        self.sink = self.pipeline.get_by_name("frames")
        self.pipeline.set_state(Gst.State.PLAYING)
        self.last = self.sample(5.0)
        if self.last is None:
            self.close()
            raise RuntimeError("PipeWire stream produced no frames")

    def sample(self, timeout):
        sample = self.sink.emit("try-pull-sample", int(timeout * Gst.SECOND))
        if sample is None:
            return None
        caps = sample.get_caps().get_structure(0)
        frame_width = caps.get_value("width")
        frame_height = caps.get_value("height")
        buffer = sample.get_buffer()
        stride = frame_width * 4
        if buffer.get_size() != frame_height * stride:
            raise RuntimeError("Expected packed BGRx frames without row padding")
        left = int(frame_width / 2 - self.width * self.scale / 2)
        top = int(frame_height / 2)
        x = left + int(50 * self.scale)
        count = int(170 * self.scale) * 4
        regions = [
            buffer.extract_dup((top + offset) * stride + 4 * x, count)
            for offset in (-60, -30, 0, 30, 60)
        ]
        return sha256(b"".join(regions)).hexdigest()

    def close(self):
        self.pipeline.set_state(Gst.State.NULL)


class RssSamples:
    def __init__(self, pid):
        self.samples = []
        self.stop = threading.Event()
        self.worker = threading.Thread(target=self.run, args=(pid,))
        self.worker.start()

    def run(self, pid):
        while not self.stop.is_set():
            try:
                status = Path(f"/proc/{pid}/status").read_text()
            except FileNotFoundError:
                return
            line = next((line for line in status.splitlines() if line.startswith("VmRSS:")), "")
            if line:
                self.samples.append([time.monotonic_ns(), int(line.split()[1])])
            self.stop.wait(0.05)

    def close(self):
        self.stop.set()
        self.worker.join(timeout=1)


def cpu_ticks(pid):
    stat = Path(f"/proc/{pid}/stat").read_text().rsplit(")", 1)[1].split()
    return int(stat[11]) + int(stat[12])


def capture_cell(remote, env, output, width, height, scale):
    checked_desktop_command("/usr/bin/gst-launch-1.0")
    path = output / "workbench.png"
    border = round(18 * scale)
    left = (2400 - round(width * scale)) // 2 - border
    top = (1800 - round((height + 35) * scale)) // 2 - border
    subprocess.run(
        [
            "/usr/bin/gst-launch-1.0",
            "-q",
            "pipewiresrc",
            f"path={remote.node}",
            "num-buffers=1",
            "!",
            "videoconvert",
            "!",
            "videocrop",
            f"left={left}",
            f"right={left}",
            f"top={top}",
            f"bottom={top}",
            "!",
            "pngenc",
            "snapshot=true",
            "compression-level=9",
            "!",
            "filesink",
            f"location={path}",
        ],
        env=env,
        cwd=output,
        check=True,
        timeout=8,
    )


def exercise_cell(
    directory, env, binary, output, scale, dimensions, remote, stop, quick, instrument, visual_only
):
    width, height = dimensions
    workspace = directory / "fixture"
    workspace.mkdir()
    (workspace / "sentinel").write_bytes(b"user content")
    fixture_bin = directory / "bin"
    fixture_bin.mkdir()
    marker = directory / "picker-invoked"
    picker = fixture_bin / "zenity"
    picker.write_text('#!/bin/sh\nprintf invoked > "$OX_NATIVE_PICKER_MARKER"\nexit 2\n')
    picker.chmod(0o700)
    app_env = {
        **env,
        "PATH": f"{fixture_bin}:{env['PATH']}",
        "OX_NATIVE_PICKER_MARKER": str(marker),
        "XDG_STATE_HOME": str(directory / "state"),
        "OX_VALIDATION_SESSION": f"F0 Wayland {scale} {width}x{height}",
        "OX_F0_WIDTH": str(width),
        "OX_F0_HEIGHT": str(height),
        "WAYLAND_DEBUG": "client",
        "OX_F0_MEASURE": "1" if instrument else "0",
    }
    with (output / "client.log").open("x") as log:
        app = subprocess.Popen(
            [str(binary)],
            cwd=directory,
            env=app_env,
            stdout=log,
            stderr=subprocess.STDOUT,
            start_new_session=True,
        )
        rss = RssSamples(app.pid)
        result = {
            "pid": app.pid,
            "scale": scale,
            "logical_size": [width, height],
            "physical_client_size": [round(width * scale), round(height * scale)],
            "binary": str(binary),
            "binary_sha256": sha256(binary.read_bytes()).hexdigest(),
            "client_timer_active": instrument,
            "warmups": [],
            "response": [],
            "idle_cpu": [],
            "rss_interval_ms": 50,
            "frame_observer": "PipeWire 60 Hz ceiling, current raw BGRx ROIs, PTS independent",
        }
        stream = None
        try:
            log_path = output / "client.log"
            wait_for(
                lambda: f"preferred_scale({round(120 * scale)})" in log_path.read_text(),
                "client fractional-scale event",
            )
            wait_for(
                lambda: f"set_destination({width}, {height})" in log_path.read_text(),
                "Wayland client buffer viewport with the exact logical size",
            )
            remote.key(0xFFE1)
            wait_for(
                lambda: ".enter(" in log_path.read_text()
                and "wl_keyboard#" in log_path.read_text(),
                "native input seat",
            )
            time.sleep(0.2)
            for _ in range(3):
                remote.tab()
            remote.key(0xFF0D)
            wait_for(marker.is_file, "controlled picker invocation")
            time.sleep(0.2)
            for character in str(workspace):
                remote.key(ord(character))
            remote.key(0xFF0D)
            wait_for(
                lambda: "Tarefas — fixture" in log_path.read_text(), "selected fixture workbench"
            )
            result["observed_client_scale"] = round(120 * scale)
            result["client_geometry_events"] = [
                line
                for line in log_path.read_text().splitlines()
                if ".set_window_geometry(" in line
                or (".configure(" in line and "xdg_toplevel" in line)
                or ".set_destination(" in line
            ][-8:]
            if visual_only:
                time.sleep(0.5)
                capture_cell(remote, env, output, width, height, scale)
                (output / "workbench.png").rename(output / "workbench-before-scroll.png")
                for index in range(3 if height == 480 else 1):
                    remote.key(0xFF56)  # Page Down.
                    time.sleep(0.1)
                    if index == 1:
                        time.sleep(0.35)
                        capture_cell(remote, env, output, width, height, scale)
                        (output / "workbench.png").rename(output / "workbench-scroll-middle.png")
                time.sleep(0.45)
                capture_cell(remote, env, output, width, height, scale)
                result["outcome"] = "visual capture only"
                return
            stream = FrameStream(remote.node, width, scale)
            result["last_observed_frame"] = stream.last
            time.sleep(0.35)
            for trial in range(5 if quick else 23):
                before = stream.sample(0.4)
                if before is None:
                    # A damage-driven stream need not deliver unchanged frames.
                    before = result.get("last_observed_frame")
                if before is None:
                    raise RuntimeError("No rendered baseline available from PipeWire")
                remote.control("NotifyKeyboardKeysym", "(ub)", (0xFFE3, True))
                wall_started = time.time_ns()
                started = time.monotonic_ns()
                try:
                    remote.key(ord("b"))
                finally:
                    remote.control("NotifyKeyboardKeysym", "(ub)", (0xFFE3, False))
                deadline = started + 2_000_000_000
                while time.monotonic_ns() < deadline:
                    observed = stream.sample(0.12)
                    if observed is not None and observed != before:
                        break
                else:
                    raise RuntimeError(f"No changed pixels observed for trial {trial}")
                ended = time.monotonic_ns()
                wall_ended = time.time_ns()
                result["last_observed_frame"] = observed
                output_kind = "warmups" if trial < 3 else "response"
                result[output_kind].append(
                    {
                        "start_ns": started,
                        "observed_ns": ended,
                        "start_unix_ns": wall_started,
                        "observed_unix_ns": wall_ended,
                        "response_ms": (ended - started) / 1e6,
                    }
                )
                time.sleep(0.05)
            stream.close()
            stream = None
            clock_hz = os.sysconf("SC_CLK_TCK")
            for _ in range(1 if quick else 3):
                wall_start = time.monotonic_ns()
                ticks_start = cpu_ticks(app.pid)
                time.sleep(1 if quick else 10)
                ticks = cpu_ticks(app.pid) - ticks_start
                wall = (time.monotonic_ns() - wall_start) / 1e9
                result["idle_cpu"].append(
                    {
                        "ticks": ticks,
                        "clock_hz": clock_hz,
                        "wall_s": wall,
                        "percent_of_one_core": ticks / clock_hz / wall * 100,
                    }
                )
            result["outcome"] = "observed"
        except Exception as exc:
            result["outcome"] = "failed observation"
            result["failure"] = str(exc)
            raise
        finally:
            if stream is not None:
                stream.close()
            rss.close()
            result["rss_samples_kib"] = rss.samples
            result["max_rss_kib"] = max((item[1] for item in rss.samples), default=None)
            (output / "samples.json").write_text(json.dumps(result, indent=2) + "\n")
            stop(app)


def matrix(
    directory, env, binary, output, configure_scale, stop, cells, quick, instrument, visual_only
):
    checked_desktop_command("/usr/bin/pipewire")
    output.mkdir()
    os.environ["PIPEWIRE_RUNTIME_DIR"] = str(directory)
    os.environ["GST_REGISTRY"] = str(directory / "gst-registry")
    Gst.init(None)
    with (output / "pipewire.log").open("x") as log:
        pipewire = subprocess.Popen(
            ["/usr/bin/pipewire"],
            env=env,
            cwd=directory,
            start_new_session=True,
            stdout=log,
            stderr=subprocess.STDOUT,
        )
        policy = None
        try:
            wait_for((directory / "pipewire-0").is_socket, "private PipeWire socket")
            checked_desktop_command("/usr/bin/wireplumber")
            policy = subprocess.Popen(
                ["/usr/bin/wireplumber", "--profile", "policy"],
                env=env,
                cwd=directory,
                start_new_session=True,
                stdout=log,
                stderr=subprocess.STDOUT,
            )
            time.sleep(0.2)
            failures = []
            for scale, dims in cells:
                cell = f"wayland-{round(scale * 100)}-{dims[0]}x{dims[1]}"
                print(f"Measuring {cell}", flush=True)
                scratch = directory / cell
                scratch.mkdir()
                evidence = output / cell
                evidence.mkdir()
                try:
                    configure_scale(env["DBUS_SESSION_BUS_ADDRESS"], scale)
                    remote = RemoteDesktop(env["DBUS_SESSION_BUS_ADDRESS"])
                    try:
                        exercise_cell(
                            scratch,
                            env,
                            binary,
                            evidence,
                            scale,
                            dims,
                            remote,
                            stop,
                            quick,
                            instrument,
                            visual_only,
                        )
                    finally:
                        remote.close()
                except (
                    AssertionError,
                    OSError,
                    RuntimeError,
                    ValueError,
                    subprocess.SubprocessError,
                    GLib.Error,
                ) as exc:
                    print(f"{cell}: {exc}", flush=True)
                    failures.append(cell)
            if failures:
                raise RuntimeError(f"Matrix observations failed: {failures}")
        finally:
            if policy is not None:
                stop(policy)
            stop(pipewire)
