import argparse
import hashlib
import json
import os
import resource
import runpy
import secrets
import select
import stat
import struct
import subprocess
import sys
import tempfile
import time
from contextlib import contextmanager, nullcontext
from pathlib import Path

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


bus = runpy.run_path(str(Path(__file__).with_name("ox-f0-private-bus-probe.py")))
repo = Path("/home/rodrigo/Projetos/ox")
gui_evidence = repo / "sdd/tasks/FECHAMENTO-F0-20261201/gui"


def checked_binary(path):
    if ".." in path.parts:
        raise ValueError("binary path must not contain parent traversal")
    binary = path.absolute()
    if binary.name != "ox":
        raise ValueError("binary must be named ox")
    if binary.is_relative_to(repo / "application/target"):
        root = repo
    elif (
        len(binary.parts) > 3
        and binary.is_relative_to("/tmp")
        and binary.parts[2].startswith("ox-f0-")
    ):
        root = Path(*binary.parts[:3])
    else:
        raise ValueError("binary must be in the repository build or an owned F0 temp build")
    current = root
    for part in binary.relative_to(root).parts:
        info = current.lstat()
        if not stat.S_ISDIR(info.st_mode) or info.st_uid != os.getuid() or info.st_mode & 0o022:
            raise ValueError(
                f"binary directory must be owned and protected from other writers: {current}"
            )
        current = current / part
    info = binary.lstat()
    if not stat.S_ISREG(info.st_mode) or info.st_uid != os.getuid() or info.st_mode & 0o022:
        raise ValueError("binary must be a regular owned file protected from other writers")
    if not info.st_mode & 0o111 or not os.access(binary, os.X_OK):
        raise ValueError("binary must be executable")
    return binary


def xwayland_probe(
    directory,
    env,
    run_tests,
    resolution,
    keyboard_only,
    modifiers,
    run_matrix,
    diagnostic,
    diagnostic_artifact,
    diagnostic_timer,
    native_filters,
    visual,
    breakdown,
    union,
):
    checked_desktop_command("/usr/bin/Xwayland")
    auth = directory / "Xauthority"
    cookie = secrets.token_bytes(16)
    fields = [b"", b"", b"MIT-MAGIC-COOKIE-1", cookie]
    fd = os.open(auth, os.O_WRONLY | os.O_EXCL | os.O_CREAT, 0o600)
    with os.fdopen(fd, "wb") as stream:
        stream.write(struct.pack(">H", 0xFFFF))
        for field in fields:
            stream.write(struct.pack(">H", len(field)))
            stream.write(field)
    read_fd, write_fd = os.pipe()
    xwayland = subprocess.Popen(
        [
            "/usr/bin/Xwayland",
            "-displayfd",
            str(write_fd),
            "-geometry",
            resolution,
            "-nolisten",
            "tcp",
            "-auth",
            str(auth),
        ],
        env=env,
        cwd=directory,
        pass_fds=(write_fd,),
        start_new_session=True,
    )
    os.close(write_fd)
    try:
        with os.fdopen(read_fd, "rb") as display_fd:
            if not select.select([display_fd], [], [], 8)[0]:
                raise RuntimeError("Xwayland did not publish a display")
            display = display_fd.readline().decode("ascii").strip()
        if not display.isdecimal():
            raise RuntimeError(f"Xwayland display not available, status {xwayland.poll()}")
        print(f"Observed private Xwayland display :{display}", flush=True)
        x11_env = {
            **env,
            "DISPLAY": f":{display}",
            "XAUTHORITY": str(auth),
            "TMPDIR": str(directory),
        }
        checked_desktop_command("/usr/bin/xprop")
        subprocess.run(
            ["/usr/bin/xprop", "-root", "RESOURCE_MANAGER"],
            env=x11_env,
            cwd=directory,
            timeout=5,
            check=True,
        )
        if modifiers:
            module = runpy.run_path(str(Path(__file__).with_name("ox-f0-x11-modifier-bridge.py")))
            context = module["modifier_bridge"](directory, env["DBUS_SESSION_BUS_ADDRESS"])
        else:
            context = nullcontext(None)
        with context as modifier_socket:
            if modifier_socket is not None:
                x11_env["OX_NATIVE_MODIFIER_SOCKET"] = str(modifier_socket)
            if run_tests:
                for case in native_filters or [None]:
                    desktop_tests(directory, x11_env, resolution, keyboard_only, case)
            if run_matrix or diagnostic or visual or breakdown or union:
                runner = runpy.run_path(str(gui_evidence.parent / "runner_x11.py"))
                prefix = (
                    "x11-union-run-"
                    if union
                    else "x11-breakdown-run-"
                    if breakdown
                    else "x11-visual-run-"
                    if visual
                    else "x11-diagnostic-run-"
                    if diagnostic
                    else "x11-run-"
                )
                output = gui_evidence / (prefix + secrets.token_hex(4))
                print(f"X11 matrix evidence: {output}", flush=True)
                if union:
                    runner["run_union_diagnostic"](output, x11_env, resolution)
                elif breakdown:
                    runner["run_render_breakdown"](output, x11_env, resolution)
                elif visual:
                    result = runner["run_visual_matrix"](output, x11_env, resolution)
                    if len(result["cells"]) != 6 or any(
                        cell["exit"] != 0 for cell in result["cells"]
                    ):
                        raise RuntimeError(
                            f"X11 visual collection failed in at least one cell: {output}"
                        )
                elif diagnostic:
                    runner["run_diagnostic_cells"](
                        output,
                        x11_env,
                        resolution,
                        artifact_path=diagnostic_artifact,
                        measure=diagnostic_timer,
                    )
                else:
                    result = runner["run_matrix"](output, x11_env, resolution)
                    if not result["passed"]:
                        raise RuntimeError(f"X11 numeric checks did not all pass: {output}")
    finally:
        bus["stop"](xwayland)


def desktop_tests(directory, env, resolution, keyboard_only, native_filter=None):
    gui_evidence.mkdir(exist_ok=True)
    raw = Path(tempfile.mkdtemp(prefix="ox-f0-x11-frames-"))
    binary = repo / "application/target/debug/deps/desktop-c64b02931dbbe2e6"
    test_env = {
        **env,
        "TMPDIR": str(directory),
        "OX_DESKTOP_CAPTURE_DIR": str(raw),
        "WINIT_X11_SCALE_FACTOR": "1",
    }
    command = [str(binary), "--ignored", "--test-threads=1", "--nocapture"]
    if keyboard_only:
        command += ["--exact", "keyboard_focus_activation_and_exit"]
        name = "shift-tab-mutter-bridge" if "OX_NATIVE_MODIFIER_SOCKET" in env else "shift-tab"
    elif native_filter:
        command += ["--exact", native_filter]
        name = f"{native_filter}-{secrets.token_hex(4)}"
    else:
        name = f"native-{resolution}-keyboard-safe"
    with (gui_evidence / f"x11-{name}.log").open("x") as log:
        print(f"Command: {command}", file=log)
        print(f"Raw PPM captures: {raw}", file=log)
        print(
            f"Mutter headless {resolution}, Xwayland rootful {resolution}, Winit scale=1", file=log
        )
        log.flush()
        result = subprocess.run(
            command, cwd=directory, env=test_env, timeout=170, stdout=log, stderr=subprocess.STDOUT
        )
        print(f"Exit: {result.returncode}", file=log)
    print(f"X11 native tests exit {result.returncode}, raw captures {raw}", flush=True)
    result.check_returncode()


def configure_scale(address, scale):
    from gi.repository import Gio, GLib

    service = "org.gnome.Mutter.DisplayConfig"
    path = "/org/gnome/Mutter/DisplayConfig"
    connection = Gio.DBusConnection.new_for_address_sync(
        address,
        Gio.DBusConnectionFlags.AUTHENTICATION_CLIENT
        | Gio.DBusConnectionFlags.MESSAGE_BUS_CONNECTION,
        None,
        None,
    )
    try:

        def call(method, parameters=None):
            return connection.call_sync(
                service, path, service, method, parameters, None, Gio.DBusCallFlags.NONE, 5000, None
            ).unpack()

        serial, monitors, _logical, properties = call("GetCurrentState")
        if len(monitors) != 1 or monitors[0][0][0] != "Meta-0":
            raise RuntimeError("Expected only the private virtual monitor")
        monitor, modes, _ = monitors[0]
        mode = next(item for item in modes if item[6].get("is-current"))
        print(f"Mutter resolution {mode[1]}x{mode[2]}, supported scales {mode[5]}", flush=True)
        if scale not in mode[5]:
            raise RuntimeError(f"Mutter did not advertise scale {scale}")
        props = {}
        if properties.get("supports-changing-layout-mode"):
            props["layout-mode"] = GLib.Variant("u", 1)
        call(
            "ApplyMonitorsConfig",
            GLib.Variant(
                "(uua(iiduba(ssa{sv}))a{sv})",
                (serial, 1, [(0, 0, scale, 0, True, [(monitor[0], mode[0], {})])], props),
            ),
        )
        _, _, effective, _ = call("GetCurrentState")
        if len(effective) != 1 or effective[0][2] != scale:
            raise RuntimeError(f"Mutter configured unexpected scale {effective}")
        print(f"Mutter temporary scale applied and read back: {scale}", flush=True)
    finally:
        connection.close_sync(None)


def probe(
    directory,
    with_xwayland,
    run_tests,
    wayland_tests,
    resolution,
    check_scales,
    wayland_matrix,
    binary,
    smoke,
    keyboard_only,
    baseline,
    visual_only,
    modifiers,
    x11_matrix,
    x11_diagnostic,
    diagnostic_artifact,
    diagnostic_timer,
    native_filters,
    x11_visual,
    x11_breakdown,
    x11_union,
):
    checked_desktop_command("/usr/bin/mutter")
    broker, controller = bus["start_bus"](directory / "bus")
    display = "wayland-ox-f0"
    env = {
        "PATH": "/usr/bin:/bin",
        "DBUS_SESSION_BUS_ADDRESS": f"unix:path={directory / 'bus'}",
        "DBUS_SYSTEM_BUS_ADDRESS": f"unix:path={directory / 'no-system-bus'}",
        "XDG_RUNTIME_DIR": str(directory),
        "XDG_CONFIG_HOME": str(directory / "config"),
        "XDG_STATE_HOME": str(directory / "state"),
        "XDG_CACHE_HOME": str(directory / "cache"),
        "XDG_DATA_HOME": str(directory / "data"),
        "XDG_SESSION_TYPE": "wayland",
        "GSETTINGS_BACKEND": "memory",
        "LIBGL_ALWAYS_SOFTWARE": "1",
    }
    try:
        with (directory / "mutter.log").open("w+") as log:
            compositor = subprocess.Popen(
                [
                    "/usr/bin/mutter",
                    "--headless",
                    "--no-x11",
                    "--virtual-monitor",
                    resolution,
                    "--wayland-display",
                    display,
                ],
                cwd=directory,
                env=env,
                stdout=log,
                stderr=subprocess.STDOUT,
                start_new_session=True,
            )
            try:
                deadline = time.monotonic() + 10
                while time.monotonic() < deadline:
                    if compositor.poll() is not None or (directory / display).is_socket():
                        break
                    time.sleep(0.05)
                if compositor.poll() is not None or not (directory / display).is_socket():
                    raise RuntimeError(
                        f"private Wayland compositor unavailable: exit {compositor.poll()}"
                    )
                print(
                    f"Observed private Wayland socket, compositor PID {compositor.pid}", flush=True
                )
                checked_desktop_command("/usr/bin/gdbus")
                subprocess.run(
                    [
                        "/usr/bin/gdbus",
                        "call",
                        "--session",
                        "--timeout",
                        "4",
                        "--dest",
                        "org.freedesktop.DBus",
                        "--object-path",
                        "/org/freedesktop/DBus",
                        "--method",
                        "org.freedesktop.DBus.ListNames",
                    ],
                    cwd=directory,
                    env=env,
                    check=True,
                    timeout=5,
                )
                if with_xwayland:
                    xwayland_probe(
                        directory,
                        {**env, "WAYLAND_DISPLAY": display},
                        run_tests,
                        resolution,
                        keyboard_only,
                        modifiers,
                        x11_matrix,
                        x11_diagnostic,
                        diagnostic_artifact,
                        diagnostic_timer,
                        native_filters,
                        x11_visual,
                        x11_breakdown,
                        x11_union,
                    )
                if check_scales:
                    for scale in (1.5, 2.0, 1.0):
                        configure_scale(env["DBUS_SESSION_BUS_ADDRESS"], scale)
                if wayland_tests:
                    gui_evidence.mkdir(exist_ok=True)
                    harness = runpy.run_path(
                        str(Path(__file__).with_name("ox-f0-wayland-journey.py"))
                    )
                    output = gui_evidence / ("wayland-" + secrets.token_hex(4))
                    harness["probe"](
                        directory, {**env, "WAYLAND_DISPLAY": display}, repo, output, bus["stop"]
                    )
                if wayland_matrix:
                    gui_evidence.mkdir(exist_ok=True)
                    module = runpy.run_path(
                        str(Path(__file__).with_name("ox-f0-wayland-matrix.py"))
                    )
                    prefix = "visual" if visual_only else "baseline" if baseline else "matrix"
                    output = gui_evidence / (prefix + "-" + secrets.token_hex(4))
                    print(f"Wayland matrix directory: {output}", flush=True)
                    if smoke:
                        cells = ((1.0, (1280, 820)),)
                    elif baseline:
                        cells = ((1.0, (640, 480)),)
                    else:
                        cells = [
                            (scale, dimensions)
                            for scale in (1.0, 1.5, 2.0)
                            for dimensions in ((640, 480), (900, 700))
                        ]
                    module["matrix"](
                        directory,
                        {**env, "WAYLAND_DISPLAY": display},
                        binary,
                        output,
                        configure_scale,
                        bus["stop"],
                        cells,
                        smoke,
                        not baseline,
                        visual_only,
                    )
            finally:
                bus["stop"](compositor)
                log.seek(0)
                print(log.read(12000), end="")
    finally:
        try:
            if not controller.is_closed():
                controller.close_sync(None)
        finally:
            bus["stop"](broker)


@contextmanager
def runtime_directory():
    while True:
        with tempfile.TemporaryDirectory(prefix="ox-f0-mutter-") as directory:
            path = Path(directory)
            if "_" not in path.name:
                yield path
                return


def file_identity(path):
    with path.open("rb") as stream:
        sha256 = hashlib.file_digest(stream, "sha256").hexdigest()
    return {"path": str(path), "bytes": path.stat().st_size, "sha256": sha256}


@contextmanager
def bind_native_journal():
    target = repo / "application/target/debug"
    scripts = Path(__file__).parent
    observed = [
        target / "deps/desktop-c64b02931dbbe2e6",
        *(target / name for name in ("ox", "local-task", "task-oracle", "held-task-oracle")),
        *(
            scripts / name
            for name in (
                "ox-f0-mutter-probe.py",
                "ox-f0-private-bus-probe.py",
                "ox-f0-x11-modifier-bridge.py",
                "ox-f0-wayland-journey.py",
            )
        ),
        repo / "application/Cargo.lock",
        repo / "application/crates/ox-app/tests/desktop.rs",
    ]
    before = [file_identity(path) for path in observed]
    existing = set(gui_evidence.iterdir())
    journal = gui_evidence / f"native-bound-{secrets.token_hex(4)}.json"
    print(f"Native binary binding: {journal}", flush=True)
    finished = False
    try:
        yield
        finished = True
    finally:
        after = [file_identity(path) for path in observed]
        produced = sorted(set(gui_evidence.iterdir()) - existing)
        outputs = []
        for path in produced:
            if path.is_file() and path.name.startswith("x11-") and path.suffix == ".log":
                outputs.append(file_identity(path))
            if path.is_dir() and path.name.startswith("wayland-"):
                outputs.extend(
                    file_identity(item) for item in sorted(path.iterdir()) if item.is_file()
                )
        journal.write_text(
            json.dumps(
                {
                    "command": [sys.executable, *sys.argv],
                    "journeys_finished": finished,
                    "identity_stable": before == after,
                    "before": before,
                    "after": after,
                    "outputs": outputs,
                },
                indent=2,
            )
            + "\n"
        )
        if before != after and finished:
            raise RuntimeError("Native input identity changed during the run")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--xwayland", action="store_true")
    parser.add_argument("--desktop-tests", action="store_true")
    parser.add_argument("--keyboard-test", action="store_true")
    parser.add_argument(
        "--native-test",
        action="append",
        choices=("local_task_rendered_flow", "cancel_verification_observes_oracle_exit_in_ui"),
    )
    parser.add_argument("--modifier-bridge", action="store_true")
    parser.add_argument("--x11-matrix", action="store_true")
    parser.add_argument("--x11-visual", action="store_true")
    parser.add_argument("--x11-breakdown", action="store_true")
    parser.add_argument("--x11-union", action="store_true")
    parser.add_argument("--x11-diagnostic", action="store_true")
    parser.add_argument("--x11-diagnostic-artifact", type=Path)
    parser.add_argument("--x11-diagnostic-timer", action="store_true")
    parser.add_argument("--wayland-tests", action="store_true")
    parser.add_argument("--bind-native-journal", action="store_true")
    parser.add_argument(
        "--resolution", choices=("900x700", "1920x1440", "2400x1800"), default="900x700"
    )
    parser.add_argument("--check-scales", action="store_true")
    parser.add_argument("--wayland-matrix", action="store_true")
    parser.add_argument("--matrix-smoke", action="store_true")
    parser.add_argument("--matrix-baseline", action="store_true")
    parser.add_argument("--matrix-visual", action="store_true")
    parser.add_argument("--binary", type=Path, default=repo / "application/target/debug/ox")
    args = parser.parse_args()
    if args.wayland_tests and args.resolution != "1920x1440":
        parser.error("--wayland-tests requires --resolution 1920x1440")
    if args.wayland_matrix and args.resolution != "2400x1800":
        parser.error("--wayland-matrix requires --resolution 2400x1800")
    try:
        binary = checked_binary(args.binary)
    except (OSError, ValueError) as error:
        parser.error(str(error))
    diagnostic_artifact = args.x11_diagnostic_artifact
    if diagnostic_artifact is not None:
        diagnostic_artifact = diagnostic_artifact.resolve(strict=True)
        if not diagnostic_artifact.is_relative_to(gui_evidence.parent / "client"):
            parser.error(
                "diagnostic artifact must be a reviewed binding in the F0 client directory"
            )
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
    binding = bind_native_journal() if args.bind_native_journal else nullcontext()
    with binding, runtime_directory() as directory:
        x11_tests = args.desktop_tests or args.keyboard_test or bool(args.native_test)
        x11_mode = (
            args.xwayland
            or x11_tests
            or args.x11_matrix
            or args.x11_diagnostic
            or args.x11_visual
            or args.x11_breakdown
            or args.x11_union
        )
        probe(
            directory,
            x11_mode,
            x11_tests,
            args.wayland_tests,
            args.resolution,
            args.check_scales,
            args.wayland_matrix,
            binary,
            args.matrix_smoke,
            args.keyboard_test,
            args.matrix_baseline,
            args.matrix_visual,
            args.modifier_bridge,
            args.x11_matrix,
            args.x11_diagnostic,
            diagnostic_artifact,
            args.x11_diagnostic_timer,
            args.native_test,
            args.x11_visual,
            args.x11_breakdown,
            args.x11_union,
        )


if __name__ == "__main__":
    main()
