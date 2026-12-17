from pathlib import Path
import os
import signal
import socket
import subprocess
import tempfile
import uuid

from gi.repository import Gio, GLib


def stop(process):
    if process.poll() is None:
        os.killpg(process.pid, signal.SIGTERM)
        try:
            process.wait(timeout=3)
        except subprocess.TimeoutExpired:
            os.killpg(process.pid, signal.SIGKILL)
            process.wait(timeout=3)


def start_bus(bus_path):
    controller, broker = socket.socketpair()
    listener = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
    listener.setblocking(False)
    listener.bind(str(bus_path))
    listener.listen(32)
    broker.setblocking(False)
    process = subprocess.Popen(
        ["dbus-broker", f"--controller={broker.fileno()}", f"--machine-id={uuid.uuid4().hex}"],
        pass_fds=(broker.fileno(),),
        start_new_session=True,
        env={"PATH": "/usr/bin:/bin"},
    )
    broker.close()
    try:
        endpoint = Gio.Socket.new_from_fd(controller.detach())
        endpoint.set_timeout(4)
        conn = Gio.DBusConnection.new_sync(
            endpoint.connection_factory_create_connection(), None,
            Gio.DBusConnectionFlags.AUTHENTICATION_CLIENT, None, None,
        )
        endpoint.set_timeout(0)
        conn.set_exit_on_close(False)
        batch_type = "bta(btbs)a(btssssuutt)a(btssssuutt)"
        any_message = (True, 1, "", "", "", "", 0, 0, 0, (1 << 64) - 1)
        deny = (False, 0, [], [], [])
        allow = (True, 1, [(True, 1, True, "")], [any_message], [any_message])
        policy = GLib.Variant(
            f"(a(u({batch_type}))a(buu({batch_type}))a(ss)bs)",
            ([(0xFFFFFFFF, deny), (os.getuid(), allow)], [], [], False, "session"),
        )
        fds = Gio.UnixFDList.new()
        fd_index = fds.append(listener.fileno())
        conn.call_with_unix_fd_list_sync(
            None, "/org/bus1/DBus/Broker", "org.bus1.DBus.Broker", "AddListener",
            GLib.Variant("(ohv)", ("/org/bus1/DBus/Listener/fixture", fd_index, policy)),
            None, Gio.DBusCallFlags.NONE, 4000, fds, None,
        )
        return process, conn
    except BaseException:
        stop(process)
        raise
    finally:
        listener.close()


def probe(directory):
    path = directory / "bus"
    process, controller = start_bus(path)
    try:
        subprocess.run(
            ["gdbus", "call", "--timeout", "4", "--address", f"unix:path={path}",
             "--dest", "org.freedesktop.DBus", "--object-path", "/org/freedesktop/DBus",
             "--method", "org.freedesktop.DBus.ListNames"],
            env={"PATH": "/usr/bin:/bin"},
            check=True,
            timeout=5,
        )
    finally:
        try:
            if not controller.is_closed():
                controller.close_sync(None)
        finally:
            stop(process)


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(prefix="ox-f0-bus-") as directory:
        probe(Path(directory))
