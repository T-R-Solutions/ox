"""Private Mutter/Xwayland session for REDESIGN-CANVAS-20261212 captures (OX_* passthrough).

Reuses the F0 private D-Bus probe; starts headless Mutter (no X11), a rootful
Xwayland with a fresh MIT cookie, then runs one ignored native test with
OX_DESKTOP_CAPTURE_DIR set. Nothing touches the user's session.
"""
import os
import runpy
import secrets
import select
import struct
import subprocess
import sys
import tempfile
import time
from pathlib import Path

REPO = Path("/home/rodrigo/Projetos/ox")
GUI = REPO / "sdd/tasks/FECHAMENTO-F0-20261201/gui"
bus = runpy.run_path(str(GUI / "ox-f0-private-bus-probe.py"))


def main(binary, test, frames, resolution="1600x1000"):
    frames = Path(frames)
    frames.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="ox-redesign-") as tmp:
        directory = Path(tmp)
        broker, controller = bus["start_bus"](directory / "bus")
        display = "wayland-ox-redesign"
        env = {
            "PATH": "/usr/bin:/bin",
            "HOME": str(directory),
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
        log = (directory / "mutter.log").open("w+")
        compositor = subprocess.Popen(
            ["/usr/bin/mutter", "--headless", "--no-x11", "--virtual-monitor", resolution,
             "--wayland-display", display],
            cwd=directory, env=env, stdout=log, stderr=subprocess.STDOUT, start_new_session=True,
        )
        xwayland = None
        try:
            deadline = time.monotonic() + 10
            while time.monotonic() < deadline and not (directory / display).is_socket():
                if compositor.poll() is not None:
                    break
                time.sleep(0.05)
            if not (directory / display).is_socket():
                raise RuntimeError(f"compositor unavailable: {compositor.poll()}")
            auth = directory / "Xauthority"
            cookie = secrets.token_bytes(16)
            fd = os.open(auth, os.O_WRONLY | os.O_EXCL | os.O_CREAT, 0o600)
            with os.fdopen(fd, "wb") as stream:
                stream.write(struct.pack(">H", 0xFFFF))
                for field in [b"", b"", b"MIT-MAGIC-COOKIE-1", cookie]:
                    stream.write(struct.pack(">H", len(field)))
                    stream.write(field)
            read_fd, write_fd = os.pipe()
            xwayland = subprocess.Popen(
                ["/usr/bin/Xwayland", "-displayfd", str(write_fd), "-geometry", resolution,
                 "-nolisten", "tcp", "-auth", str(auth)],
                env={**env, "WAYLAND_DISPLAY": display}, cwd=directory, pass_fds=(write_fd,),
                start_new_session=True,
            )
            os.close(write_fd)
            with os.fdopen(read_fd, "rb") as display_fd:
                if not select.select([display_fd], [], [], 8)[0]:
                    raise RuntimeError("Xwayland did not publish a display")
                number = display_fd.readline().decode("ascii").strip()
            print(f"private Xwayland :{number} at {resolution}", flush=True)
            test_env = {
                **env,
                "DISPLAY": f":{number}",
                "XAUTHORITY": str(auth),
                "TMPDIR": str(directory),
                "OX_DESKTOP_CAPTURE_DIR": str(frames),
                "WINIT_X11_SCALE_FACTOR": "1",
                **{k: v for k, v in os.environ.items() if k.startswith("OX_") and k != "OX_DESKTOP_CAPTURE_DIR"},
            }
            command = [binary, "--ignored", "--test-threads=1", "--nocapture", "--exact", test]
            result = subprocess.run(command, cwd=directory, env=test_env, timeout=900)
            print(f"native test exit {result.returncode}", flush=True)
            return result.returncode
        finally:
            if xwayland is not None:
                bus["stop"](xwayland)
            bus["stop"](compositor)
            try:
                if not controller.is_closed():
                    controller.close_sync(None)
            finally:
                bus["stop"](broker)
            log.seek(0)
            tail = log.read()[-3000:]
            if tail.strip():
                print("--- mutter log tail ---\n" + tail)


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:]))
