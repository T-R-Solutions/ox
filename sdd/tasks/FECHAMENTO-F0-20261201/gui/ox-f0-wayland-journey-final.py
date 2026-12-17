import os
import stat
import subprocess
import time
from pathlib import Path

from gi.repository import Gio, GLib
from PIL import Image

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


def wait_for(condition, description, timeout=8):
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        if result := condition():
            return result
        time.sleep(0.03)
    raise RuntimeError(f"Timed out waiting for {description}")


class RemoteDesktop:
    remote = "org.gnome.Mutter.RemoteDesktop"
    cast = "org.gnome.Mutter.ScreenCast"

    def __init__(self, address):
        self.conn = Gio.DBusConnection.new_for_address_sync(
            address,
            Gio.DBusConnectionFlags.AUTHENTICATION_CLIENT
            | Gio.DBusConnectionFlags.MESSAGE_BUS_CONNECTION,
            None,
            None,
        )
        (self.session,) = self.call(
            self.remote, self.path(self.remote), self.remote, "CreateSession"
        )
        session_id = self.call(
            self.remote,
            self.session,
            "org.freedesktop.DBus.Properties",
            "Get",
            "(ss)",
            (self.remote + ".Session", "SessionId"),
        )[0]
        (cast_session,) = self.call(
            self.cast,
            self.path(self.cast),
            self.cast,
            "CreateSession",
            "(a{sv})",
            ({"remote-desktop-session-id": GLib.Variant("s", session_id)},),
        )
        (self.stream,) = self.call(
            self.cast,
            cast_session,
            self.cast + ".Session",
            "RecordMonitor",
            "(sa{sv})",
            ("Meta-0", {}),
        )
        self.node = None
        self.conn.signal_subscribe(
            self.cast,
            self.cast + ".Stream",
            "PipeWireStreamAdded",
            self.stream,
            None,
            Gio.DBusSignalFlags.NONE,
            self.stream_ready,
        )
        self.control("Start")
        wait_for(self.node_id, "PipeWire stream")

    @staticmethod
    def path(interface):
        return "/" + interface.replace(".", "/")

    def call(self, dest, path, interface, method, types=None, args=()):
        params = GLib.Variant(types, args) if types else None
        return self.conn.call_sync(
            dest,
            path,
            interface,
            method,
            params,
            None,
            Gio.DBusCallFlags.NONE,
            4000,
            None,
        ).unpack()

    def control(self, method, types=None, args=()):
        return self.call(self.remote, self.session, self.remote + ".Session", method, types, args)

    def stream_ready(self, _connection, _sender, _path, _interface, _name, parameters):
        (self.node,) = parameters.unpack()

    def node_id(self):
        context = GLib.MainContext.default()
        while context.pending():
            context.iteration(False)
        return self.node

    def key(self, keysym, shifted=False):
        def event(code, active):
            self.control("NotifyKeyboardKeysym", "(ub)", (code, active))

        if shifted:
            event(0xFFE1, True)
        try:
            event(keysym, True)
            event(keysym, False)
        finally:
            if shifted:
                event(0xFFE1, False)

    def tab(self, shifted=False):
        def event(code, active):
            self.control("NotifyKeyboardKeycode", "(ub)", (code, active))

        if shifted:
            event(42, True)
        try:
            event(15, True)
            time.sleep(0.035)
            event(15, False)
        finally:
            if shifted:
                event(42, False)

    def click(self, x, y):
        self.control("NotifyPointerMotionAbsolute", "(sdd)", (self.stream, x, y))
        time.sleep(0.08)
        self.control("NotifyPointerButton", "(ib)", (272, True))
        self.control("NotifyPointerButton", "(ib)", (272, False))

    def close(self):
        try:
            self.control("Stop")
        finally:
            self.conn.close_sync(None)


def capture(node, path, env):
    checked_desktop_command("/usr/bin/gst-launch-1.0")
    pipeline = [
        "/usr/bin/gst-launch-1.0",
        "-q",
        "pipewiresrc",
        f"path={node}",
        "num-buffers=1",
        "!",
        "videoconvert",
        "!",
        "pngenc",
        "snapshot=true",
        "!",
        "filesink",
        f"location={path}",
    ]
    with (path.parent / "gstreamer.log").open("a") as log:
        try:
            subprocess.run(
                pipeline,
                env={**env, "GST_DEBUG": "pipewire*:4"},
                cwd=path.parent,
                check=True,
                timeout=8,
                stdout=log,
                stderr=subprocess.STDOUT,
            )
        except subprocess.TimeoutExpired:
            checked_desktop_command("/usr/bin/pw-cli")
            subprocess.run(
                ["/usr/bin/pw-cli", "list-objects", "Node"],
                env=env,
                cwd=path.parent,
                timeout=2,
                stdout=log,
                stderr=subprocess.STDOUT,
            )
            raise
    with Image.open(path) as frame:
        if frame.size != (1920, 1440):
            raise RuntimeError(f"Unexpected monitor capture {frame.size}")
        # Restrict comparisons to the centered application's expected screen bounds.
        return frame.convert("RGB").crop((319, 293, 1601, 1149)).tobytes()


def owned_producers(pid):
    producers = set()
    for thread in Path(f"/proc/{pid}/task").iterdir():
        try:
            children = (thread / "children").read_text().split()
        except FileNotFoundError:
            print(f"Producer scan: thread exited before children were read: {thread}", flush=True)
            continue
        for child in children:
            try:
                executable = Path(f"/proc/{child}/cmdline").read_bytes().split(b"\0", 1)[0]
            except FileNotFoundError:
                print(f"Producer scan: child exited before command was read: {child}", flush=True)
                continue
            if executable.endswith(b"/local-task"):
                producers.add(int(child))
    return producers


def task_journey(remote, workspace, output, env, app):
    def frame(name):
        time.sleep(0.45)
        return capture(remote.node, output / f"wayland-{name}.png", env)

    def evidence_frame(name):
        top = frame(name)
        for _ in range(2):
            remote.key(0xFF56)  # Page Down.
            time.sleep(0.15)
        lower = frame(f"{name}-evidence")
        if not (lower != top):
            raise AssertionError(f"No new evidence viewport after scrolling {name}")
        for _ in range(2):
            remote.key(0xFF55)  # Page Up.
            time.sleep(0.15)
        time.sleep(0.3)
        return top

    unverified = frame("project")
    remote.click(667.0, 1015.0)  # Executar correto.
    attempt = wait_for(
        lambda: next(
            (item for item in workspace.iterdir() if (item / "result.txt").is_file()), None
        ),
        "controlled task result",
    )
    expected = (attempt / "request.txt").read_bytes() + b"result=42\n"
    result = attempt / "result.txt"
    if not (result.read_bytes() == expected):
        raise AssertionError
    remote.click(813.0, 1072.0)  # Verificar resultado.
    approved = evidence_frame("approved")
    if not (approved != unverified):
        raise AssertionError
    result.write_bytes(b"incorrect controlled result")
    remote.click(970.0, 1072.0)  # Atualizar inputs.
    stale = evidence_frame("stale")
    if not (stale != approved):
        raise AssertionError
    remote.click(813.0, 1072.0)
    rejected = evidence_frame("rejected")
    if not (rejected != approved):
        raise AssertionError
    remote.click(1067.0, 1015.0)  # Exercitar prazo.
    producers = wait_for(lambda: owned_producers(app.pid), "owned producer process")
    frame("running")
    if not (all(Path(f"/proc/{pid}").exists() for pid in producers)):
        raise AssertionError
    remote.click(400.0, 398.0)  # Global Cancelar operação row, added while busy.
    wait_for(lambda: all(not Path(f"/proc/{pid}").exists() for pid in producers), "producer reaped")
    evidence_frame("cancelled")
    existing_attempts = set(workspace.iterdir())
    remote.click(943.0, 1015.0)  # Provocar falha.
    failed = wait_for(
        lambda: next(
            (
                item
                for item in workspace.iterdir()
                if item not in existing_attempts and (item / "request.txt").is_file()
            ),
            None,
        ),
        "controlled failure attempt",
    )
    time.sleep(0.3)
    evidence_frame("failed-process")
    if not (not (failed / "result.txt").exists()):
        raise AssertionError
    if not (result.read_bytes() == b"incorrect controlled result"):
        raise AssertionError
    if not ((workspace / "sentinel").read_bytes() == b"user content"):
        raise AssertionError
    print(
        f"Wayland task, evidence invalidation and cancellation: attempt {attempt.name}; "
        f"reaped owned producer PIDs {sorted(producers)}",
        flush=True,
    )
    remote.click(1582.0, 310.0)  # Native Wayland close button.
    if not (app.wait(timeout=8) == 0):
        raise AssertionError


def probe(directory, env, repo, output, stop):
    checked_desktop_command("/usr/bin/pipewire")
    workspace = directory / "fixture"
    workspace.mkdir()
    (workspace / "sentinel").write_bytes(b"user content")
    fixture_bin = directory / "bin"
    fixture_bin.mkdir()
    picker = fixture_bin / "zenity"
    picker.write_text('#!/bin/sh\nprintf invoked > "$OX_NATIVE_PICKER_MARKER"\nexit 2\n')
    picker.chmod(0o700)
    marker = directory / "picker-invoked"
    app_env = {
        **env,
        "PATH": f"{fixture_bin}:{env['PATH']}",
        "OX_VALIDATION_SESSION": "F0 private Wayland",
        "OX_NATIVE_PICKER_MARKER": str(marker),
        "WAYLAND_DEBUG": "client",
    }
    output.mkdir(exist_ok=True)
    print(f"Wayland evidence directory: {output}", flush=True)
    with (output / "pipewire.log").open("x") as pipewire_log:
        pw = subprocess.Popen(
            ["/usr/bin/pipewire"],
            env=env,
            cwd=directory,
            start_new_session=True,
            stdout=pipewire_log,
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
                stdout=pipewire_log,
                stderr=subprocess.STDOUT,
            )
            time.sleep(0.15)
            remote = RemoteDesktop(env["DBUS_SESSION_BUS_ADDRESS"])
            try:
                wait_for(remote.node_id, "compositor screencast node")
                with (output / "wayland-app.log").open("x") as app_log:
                    app = subprocess.Popen(
                        [str(repo / "application/target/debug/ox")],
                        env=app_env,
                        cwd=directory,
                        stdout=app_log,
                        stderr=subprocess.STDOUT,
                        start_new_session=True,
                    )
                    try:
                        time.sleep(0.65)
                        if app.poll() is not None:
                            raise RuntimeError(
                                f"Wayland app exited before first capture: {app.returncode}"
                            )
                        remote.click(900.0, 750.0)
                        remote.key(0xFFE1)  # Create the remote keyboard before testing Tab.
                        time.sleep(0.2)
                        before = capture(remote.node, output / "wayland-welcome.png", env)
                        remote.tab()
                        time.sleep(0.25)
                        after = capture(remote.node, output / "wayland-tab.png", env)
                        remote.tab(shifted=True)
                        time.sleep(0.25)
                        shifted = capture(remote.node, output / "wayland-shift-tab.png", env)
                        print(
                            f"Wayland visible transitions: Tab={before != after}, "
                            f"Shift+Tab={after != shifted}",
                            flush=True,
                        )
                        remote.tab()
                        remote.key(0x20)  # Space activates the focused Preferences control.
                        wait_for(
                            lambda: 'set_title("Preferências'
                            in (output / "wayland-app.log").read_text(),
                            "opening Preferences using Space",
                        )
                        time.sleep(0.25)
                        capture(remote.node, output / "wayland-space-preferences.png", env)
                        remote.key(0xFF1B)
                        time.sleep(0.35)
                        remote.click(440.0, 531.0)
                        wait_for(marker.is_file, "controlled picker invocation")
                        time.sleep(0.2)
                        for character in str(directory / "missing-fixture"):
                            remote.key(ord(character))
                        remote.key(0xFF0D)
                        time.sleep(0.55)
                        capture(remote.node, output / "wayland-invalid-path.png", env)
                        remote.click(440.0, 703.0)
                        remote.control("NotifyKeyboardKeysym", "(ub)", (0xFFE3, True))
                        try:
                            remote.key(ord("a"))
                        finally:
                            remote.control("NotifyKeyboardKeysym", "(ub)", (0xFFE3, False))
                        for character in str(workspace):
                            remote.key(ord(character))
                        remote.key(0xFF0D)
                        recent = directory / "state/ox/recent-projects.v1"
                        wait_for(
                            lambda: recent.is_file()
                            and str(workspace).encode() in recent.read_bytes(),
                            "canonical project identity in isolated recents",
                        )
                        if not ((workspace / "sentinel").read_bytes() == b"user content"):
                            raise AssertionError
                        print(
                            "Wayland selected the fixture project and preserved its sentinel",
                            flush=True,
                        )
                        task_journey(remote, workspace, output, env, app)
                        if before == after or after == shifted:
                            raise AssertionError(
                                "A keyboard focus transition had no visible difference"
                            )
                    finally:
                        stop(app)
            finally:
                remote.close()
        finally:
            if policy is not None:
                stop(policy)
            stop(pw)
