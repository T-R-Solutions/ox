import socket
import threading
import time
from contextlib import contextmanager

from gi.repository import Gio, GLib

SERVICE = "org.gnome.Mutter.RemoteDesktop"
PATH = "/org/gnome/Mutter/RemoteDesktop"
CODES = {"shift": 42, "control": 29}


@contextmanager
def modifier_bridge(directory, address):
    connection = Gio.DBusConnection.new_for_address_sync(
        address,
        Gio.DBusConnectionFlags.AUTHENTICATION_CLIENT
        | Gio.DBusConnectionFlags.MESSAGE_BUS_CONNECTION,
        None,
        None,
    )

    def call(path, interface, method, args=None):
        return connection.call_sync(
            SERVICE, path, interface, method, args, None, Gio.DBusCallFlags.NONE, 4000, None
        ).unpack()

    (session,) = call(PATH, SERVICE, "CreateSession")
    interface = SERVICE + ".Session"
    call(session, interface, "Start")
    path = directory / "modifier.sock"
    stop = threading.Event()

    def keycode(code, down):
        call(session, interface, "NotifyKeyboardKeycode", GLib.Variant("(ub)", (code, down)))

    def serve(listener):
        warmed = False
        accept_timeouts = 0
        while not stop.is_set():
            try:
                peer, _ = listener.accept()
            except TimeoutError:
                accept_timeouts += 1
                continue
            with peer:
                peer.settimeout(2.0)
                with peer.makefile("rb") as stream:
                    message = stream.readline(32).decode("ascii").split()
                if len(message) != 2 or message[0] not in CODES or message[1] not in {"down", "up"}:
                    peer.sendall(b"invalid\n")
                    continue
                try:
                    if not warmed:
                        keycode(CODES["shift"], True)
                        time.sleep(0.08)
                        keycode(CODES["shift"], False)
                        time.sleep(0.08)
                        warmed = True
                    keycode(CODES[message[0]], message[1] == "down")
                    print(f"Mutter private modifier bridge {message[0]} {message[1]}", flush=True)
                    peer.sendall(b"ok\n")
                except GLib.Error as exc:
                    print(f"Mutter private modifier bridge error: {exc}", flush=True)
                    peer.sendall(b"error\n")

        print(f"Mutter private modifier bridge accept_timeouts={accept_timeouts}", flush=True)

    try:
        with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as listener:
            listener.bind(str(path))
            listener.listen(1)
            listener.settimeout(0.2)
            worker = threading.Thread(target=serve, args=(listener,))
            worker.start()
            try:
                yield path
            finally:
                stop.set()
                worker.join(timeout=6)
    finally:
        try:
            call(session, interface, "Stop")
        finally:
            connection.close_sync(None)
