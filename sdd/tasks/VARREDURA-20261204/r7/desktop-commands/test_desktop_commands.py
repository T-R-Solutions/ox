"""Qualify desktop paths with controlled metadata and private-only collaborators."""

import ast
import contextlib
import importlib.machinery
import importlib.util
import inspect
import io
import json
import os
import stat
import subprocess
import sys
import tempfile
import types
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[5]
HERE = Path(__file__).parent
GUI = ROOT / "sdd/tasks/FECHAMENTO-F0-20261201/gui"
NAMES = tuple(item["path"].rsplit("/", 1)[1] for item in json.loads(
    (HERE / "preservation.receipt.json").read_bytes())["sources"])
TOOLS = ("Xwayland", "xprop", "mutter", "gdbus", "dbus-broker", "pw-cli", "pipewire",
         "wireplumber", "gst-launch-1.0")
COMMANDS = tuple("/usr/bin/" + name for name in TOOLS)
ANCESTORS = (Path("/"), Path("/usr"), Path("/usr/bin"))
ORIGINAL = os.environ.get("OX_DESKTOP_ORIGINAL") == "1"


def selected_path(name):
    return HERE / "originals" / (name + ".txt") if ORIGINAL else GUI / name


def info(mode, uid=0):
    return os.stat_result((mode, 1, 1, 1, uid, 0, 1, 0, 0, 0))


@contextlib.contextmanager
def installation(target=None, field=None, value=None):
    """No real installation is accepted using the sandbox's mapped metadata."""
    real_lstat = Path.lstat

    def lstat(path):
        if path in ANCESTORS:
            result = info(stat.S_IFDIR | (0o555 if path == Path("/usr/bin") else 0o755))
        elif str(path) in COMMANDS:
            result = info(stat.S_IFREG | 0o755)
        else:
            return real_lstat(path)
        if path == target:
            if field == "missing":
                raise FileNotFoundError(path)
            fields = list(result)
            if field in (stat.ST_UID, stat.ST_MODE):
                fields[field] = value
            return os.stat_result(fields)
        return result

    def access(path, _mode):
        return not (Path(path) == target and field == "access")

    with mock.patch.object(Path, "lstat", lstat), mock.patch("os.access", side_effect=access):
        yield


def desktop_calls(tree):
    parents = {child: node for node in ast.walk(tree) for child in ast.iter_child_nodes(node)}
    result = []
    for node in ast.walk(tree):
        if not (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
                and isinstance(node.func.value, ast.Name) and node.func.value.id == "subprocess"
                and node.func.attr in {"run", "Popen"}):
            continue
        function = node
        while not isinstance(function, ast.FunctionDef):
            function = parents[function]
        arg = node.args[0]
        if isinstance(arg, ast.List) and isinstance(arg.elts[0], ast.Constant):
            first = arg.elts[0].value
        elif isinstance(arg, ast.Name) and arg.id == "pipeline":
            assignment = next(item for item in ast.walk(function) if isinstance(item, ast.Assign)
                              and any(isinstance(target, ast.Name) and target.id == "pipeline"
                                      for target in item.targets))
            first = assignment.value.elts[0].value
        else:
            continue
        if first in TOOLS or first in COMMANDS:
            result.append((node, function, first, parents))
    return result


class Normalized(ast.NodeTransformer):
    def __init__(self, original):
        self.old_imports = {ast.unparse(node) for node in original.body
                            if isinstance(node, (ast.Import, ast.ImportFrom))}

    def visit_FunctionDef(self, node):
        return None if node.name == "checked_desktop_command" else self.generic_visit(node)

    def visit_Assign(self, node):
        if any(isinstance(target, ast.Name) and target.id == "DESKTOP_COMMANDS" for target in node.targets):
            return None
        return self.generic_visit(node)

    def visit_Expr(self, node):
        if isinstance(node.value, ast.Call) and isinstance(node.value.func, ast.Name) and node.value.func.id == "checked_desktop_command":
            return None
        return self.generic_visit(node)

    def visit_Import(self, node):
        return node if ast.unparse(node) in self.old_imports else None

    def visit_Constant(self, node):
        if isinstance(node.value, str) and node.value in COMMANDS:
            node.value = Path(node.value).name
        return node


class DesktopTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temporary = tempfile.TemporaryDirectory(prefix="ox-desktop-commands-", dir="/tmp")
        cls.addClassCleanup(cls.temporary.cleanup)
        cls.root = Path(cls.temporary.name)
        gi = types.ModuleType("gi")
        gi.require_version = mock.Mock()
        repository = types.ModuleType("gi.repository")
        cls.Gio = mock.Mock()
        cls.Gio.DBusConnectionFlags.AUTHENTICATION_CLIENT = 1
        cls.Gio.DBusConnectionFlags.MESSAGE_BUS_CONNECTION = 2
        cls.GLib = mock.Mock()
        cls.GLib.Error = type("FixtureGLibError", (Exception,), {})
        cls.GLib.Variant.side_effect = lambda *args: args
        repository.Gio, repository.GLib = cls.Gio, cls.GLib
        gst = types.ModuleType("gi.repository.Gst")
        gst.init = mock.Mock()
        cls.Gst = gst
        pil = types.ModuleType("PIL")
        cls.Image = mock.Mock()
        pil.Image = cls.Image
        cls.modules = {}

        def run_path(path):
            name = Path(path).name
            if name == "ox-f0-private-bus-probe.py":
                return {"stop": mock.Mock(), "start_bus": mock.Mock()}
            if name == "ox-f0-wayland-journey.py":
                return {"wait_for": mock.Mock(), "RemoteDesktop": mock.Mock(), "GLib": cls.GLib}
            raise AssertionError(f"Unqualified module load: {name}")

        for index, name in enumerate(NAMES):
            target = cls.root / name
            target.write_bytes(selected_path(name).read_bytes())
            loader = importlib.machinery.SourceFileLoader(f"desktop_fixture_{index}", str(target))
            module = importlib.util.module_from_spec(importlib.util.spec_from_loader(loader.name, loader))
            with (
                mock.patch.dict(sys.modules, {"gi": gi, "gi.repository": repository,
                                             "gi.repository.Gst": gst, "PIL": pil}),
                mock.patch("runpy.run_path", side_effect=run_path),
                mock.patch.object(sys, "dont_write_bytecode", True),
            ):
                loader.exec_module(module)
            cls.modules[name] = module

    def setUp(self):
        temporary = tempfile.TemporaryDirectory(prefix="ox-desktop-case-", dir="/tmp")
        self.addCleanup(temporary.cleanup)
        self.case = Path(temporary.name)
        self.observed = set()

    def test_all_29_argv_heads_are_literal_absolute_paths_with_dominating_checks(self):
        sites = 0
        pipelines = 0
        for name in NAMES:
            calls = desktop_calls(ast.parse(selected_path(name).read_bytes()))
            for call, function, first, parents in calls:
                sites += 1
                pipelines += isinstance(call.args[0], ast.Name)
                with self.subTest(source=name, line=call.lineno, utility=first):
                    self.assertIn(first, COMMANDS)
                    statement = call
                    while not isinstance(statement, ast.stmt):
                        statement = parents[statement]
                    parent = parents[statement]
                    blocks = [value for _field, value in ast.iter_fields(parent)
                              if isinstance(value, list) and statement in value]
                    previous = blocks[0][blocks[0].index(statement) - 1] if blocks[0].index(statement) else None

                    def guard(node, first=first):
                        return (isinstance(node, ast.Expr) and isinstance(node.value, ast.Call)
                                and isinstance(node.value.func, ast.Name)
                                and node.value.func.id == "checked_desktop_command"
                                and isinstance(node.value.args[0], ast.Constant)
                                and node.value.args[0].value == first)
                    self.assertTrue(guard(function.body[0]) or guard(previous))
        self.assertEqual(sites, 29)
        self.assertEqual(pipelines, 2)

    def test_original_ast_is_preserved_apart_from_paths_guards_and_required_imports(self):
        for name in NAMES:
            with self.subTest(source=name):
                original = ast.parse((HERE / "originals" / (name + ".txt")).read_bytes())
                current = ast.parse(selected_path(name).read_bytes())
                normalized = Normalized(original).visit(current)
                self.assertEqual(ast.dump(normalized), ast.dump(original))

    def test_identical_local_helpers_and_exact_nine_path_allowlist(self):
        definitions = []
        for name in NAMES:
            with self.subTest(source=name):
                tree = ast.parse(selected_path(name).read_bytes())
                helpers = [node for node in tree.body if isinstance(node, ast.FunctionDef)
                           and node.name == "checked_desktop_command"]
                self.assertEqual(len(helpers), 1)
                definitions.append(ast.dump(helpers[0]))
                self.assertEqual(tuple(self.modules[name].DESKTOP_COMMANDS), COMMANDS)
        self.assertEqual(len(definitions), 8)
        self.assertEqual(len(set(definitions)), 1)

    def test_validator_positive_modes_for_all_eight_modules_and_nine_utilities(self):
        for name, module in self.modules.items():
            with self.subTest(source=name):
                self.assertTrue(callable(getattr(module, "checked_desktop_command", None)))
                for command in COMMANDS:
                    for mode in (0o755, 0o555):
                        with self.subTest(command=command, mode=oct(mode)), installation(
                            Path(command), stat.ST_MODE, stat.S_IFREG | mode
                        ):
                            self.assertIsNone(module.checked_desktop_command(command))

    def test_validator_denies_file_and_each_ancestor_partition(self):
        file_cases = [
            ("missing", None), (stat.ST_UID, 1000), (stat.ST_UID, 65534),
            (stat.ST_MODE, stat.S_IFREG | 0o644), ("access", False),
            *[(stat.ST_MODE, stat.S_IFREG | mode) for mode in (0o775, 0o757, 0o4755, 0o2755)],
            *[(stat.ST_MODE, kind | 0o755) for kind in (stat.S_IFDIR, stat.S_IFIFO, stat.S_IFLNK)],
        ]
        ancestor_cases = [
            ("missing", None), (stat.ST_UID, 1000), (stat.ST_UID, 65534), ("access", False),
            *[(stat.ST_MODE, stat.S_IFDIR | mode) for mode in (0o775, 0o757, 0o4755, 0o2755, 0o600)],
            *[(stat.ST_MODE, kind | 0o755) for kind in (stat.S_IFREG, stat.S_IFLNK)],
        ]
        self.assertEqual(len(file_cases) + 3 * len(ancestor_cases), 45)
        for name, module in self.modules.items():
            with self.subTest(source=name):
                self.assertTrue(callable(getattr(module, "checked_desktop_command", None)))
                for command in COMMANDS:
                    for target, cases in [(Path(command), file_cases), *[(path, ancestor_cases) for path in ANCESTORS]]:
                        for field, value in cases:
                            with self.subTest(command=command, target=target, field=field, value=value), installation(target, field, value):
                                with self.assertRaises(ValueError):
                                    module.checked_desktop_command(command)

    def test_unlisted_paths_stop_before_metadata_lookups(self):
        unlisted = [*TOOLS, *["/bin/" + name for name in TOOLS], "/usr/bin/../bin/mutter",
                    "/usr/bin/./mutter", "/usr/bin/unknown", Path("/usr/bin/mutter"), None]
        for name, module in self.modules.items():
            with self.subTest(source=name):
                self.assertTrue(callable(getattr(module, "checked_desktop_command", None)))
                for path in unlisted:
                    with self.subTest(path=path), mock.patch.object(Path, "lstat") as lstat:
                        with self.assertRaises(ValueError):
                            module.checked_desktop_command(path)
                        lstat.assert_not_called()

    @contextlib.contextmanager
    def processes(self, name, *, run_error=None, popen_error=None, denied=None):
        module = self.modules[name]
        checks = []
        original_guard = getattr(module, "checked_desktop_command", None)
        created = []

        def checked(command):
            checks.append(command)
            if original_guard is not None:
                original_guard(command)

        def process(argv, **kwargs):
            utility = argv[0]
            if utility in COMMANDS or utility in TOOLS:
                self.assertIn(utility, COMMANDS)
                self.assertTrue(checks)
                self.assertEqual(checks[-1], utility)
                self.observed.add((name, utility))
            if utility == "/usr/bin/Xwayland":
                os.write(kwargs["pass_fds"][0], b"7\n")
            if popen_error == utility:
                raise OSError("fixture process startup failure")
            result = mock.Mock()
            result.poll.return_value = None
            result.pid = 999999
            return result

        def run(argv, **kwargs):
            process(argv, **kwargs)
            if run_error == argv[0]:
                raise subprocess.TimeoutExpired(argv, kwargs["timeout"])
            return types.SimpleNamespace(returncode=0)

        def launch(argv, **kwargs):
            result = process(argv, **kwargs)
            created.append(result)
            return result

        target = Path(denied) if denied else None
        with (
            installation(target, stat.ST_UID if denied else None, 1000),
            mock.patch.object(module, "checked_desktop_command", side_effect=checked, create=True),
            mock.patch("subprocess.Popen", side_effect=launch) as popen,
            mock.patch("subprocess.run", side_effect=run) as run_mock,
            mock.patch("time.sleep"),
            contextlib.redirect_stdout(io.StringIO()),
        ):
            popen.fixture_processes = created
            yield module, popen, run_mock

    def xwayland(self, name, timeout=False):
        directory = self.case / name
        directory.mkdir()
        env = {"PATH": "/private/hostile", "DBUS_SESSION_BUS_ADDRESS": "fixture:bus"}
        stop = mock.Mock()
        with self.processes(name, run_error="/usr/bin/xprop" if timeout else None) as (module, popen, run):
            options = {key: False for key in inspect.signature(module.xwayland_probe).parameters}
            options.update(directory=directory, env=env, resolution="900x700")
            with mock.patch.dict(module.bus, {"stop": stop}):
                if timeout:
                    with self.assertRaises(subprocess.TimeoutExpired):
                        module.xwayland_probe(**options)
                else:
                    module.xwayland_probe(**options)
            self.assertEqual(popen.call_args.args[0][0], "/usr/bin/Xwayland")
            self.assertEqual(popen.call_args.kwargs["env"], env)
            self.assertTrue(popen.call_args.kwargs["start_new_session"])
            self.assertEqual(popen.call_args.kwargs["cwd"], directory)
            self.assertEqual(run.call_args.args[0], ["/usr/bin/xprop", "-root", "RESOURCE_MANAGER"])
            self.assertEqual(run.call_args.kwargs["timeout"], 5)
            self.assertTrue(run.call_args.kwargs["check"])
            self.assertEqual(run.call_args.kwargs["env"]["DISPLAY"], ":7")
            stop.assert_called_once_with(popen.fixture_processes[0])

    def mutter(self, name, timeout=False):
        directory = self.case / (name + "-mutter")
        directory.mkdir()
        stop = mock.Mock()
        broker, controller = mock.Mock(), mock.Mock()
        controller.is_closed.return_value = False
        with self.processes(name, run_error="/usr/bin/gdbus" if timeout else None) as (module, popen, run):
            options = {key: False for key in inspect.signature(module.probe).parameters}
            options.update(directory=directory, binary=self.case / "ox", resolution="900x700")
            with mock.patch.dict(module.bus, {"start_bus": mock.Mock(return_value=(broker, controller)), "stop": stop}), mock.patch.object(Path, "is_socket", return_value=True):
                if timeout:
                    with self.assertRaises(subprocess.TimeoutExpired):
                        module.probe(**options)
                else:
                    module.probe(**options)
            self.assertEqual(popen.call_args.args[0][0], "/usr/bin/mutter")
            self.assertEqual(run.call_args.args[0][0], "/usr/bin/gdbus")
            self.assertEqual(run.call_args.kwargs["timeout"], 5)
            self.assertEqual(popen.call_args.kwargs["env"]["PATH"], "/usr/bin:/bin")
            self.assertEqual(stop.call_count, 2)
            self.assertEqual(stop.call_args_list, [mock.call(popen.fixture_processes[0]), mock.call(broker)])
            self.assertEqual(stop.call_args.args[0], broker)
            controller.close_sync.assert_called_once_with(None)
            self.assertTrue(popen.call_args.kwargs["stdout"].closed)

    def bus(self, timeout=False):
        name = "ox-f0-private-bus-probe.py"
        controller_socket, broker_socket, listener = mock.Mock(), mock.Mock(), mock.Mock()
        broker_socket.fileno.return_value = 73
        listener.fileno.return_value = 74
        controller_socket.detach.return_value = 75
        connection = mock.Mock()
        self.Gio.DBusConnection.new_sync.return_value = connection
        stop = mock.Mock()
        with self.processes(name, run_error="/usr/bin/gdbus" if timeout else None) as (module, popen, run):
            with mock.patch("socket.socketpair", return_value=(controller_socket, broker_socket)), mock.patch("socket.socket", return_value=listener), mock.patch.object(module, "stop", stop):
                process, actual_connection = module.start_bus(self.case / "bus")
                self.assertIs(actual_connection, connection)
                self.assertEqual(popen.call_args.args[0][0], "/usr/bin/dbus-broker")
                self.assertEqual(popen.call_args.kwargs["pass_fds"], (73,))
                self.assertEqual(popen.call_args.kwargs["env"], {"PATH": "/usr/bin:/bin"})
                listener.close.assert_called_once()
                broker_socket.close.assert_called_once()
                connection.is_closed.return_value = False
                with mock.patch.object(module, "start_bus", return_value=(process, connection)):
                    if timeout:
                        with self.assertRaises(subprocess.TimeoutExpired):
                            module.probe(self.case)
                    else:
                        module.probe(self.case)
                self.assertEqual(run.call_args.args[0][0], "/usr/bin/gdbus")
                self.assertEqual(run.call_args.kwargs["timeout"], 5)
                stop.assert_called_once_with(process)
                connection.close_sync.assert_called_once_with(None)

    def capture(self, name, env, timeout=False, denied=None):
        directory = self.case / (name + "-capture")
        directory.mkdir()
        frame = mock.Mock()
        frame.size = (1920, 1440)
        frame.convert.return_value.crop.return_value.tobytes.return_value = b"fixture RGB"
        with self.processes(name, run_error="/usr/bin/gst-launch-1.0" if timeout else None,
                            denied=denied) as (module, popen, run), mock.patch.object(module.Image, "open", return_value=contextlib.nullcontext(frame)):
            if timeout:
                with self.assertRaises(ValueError if denied else subprocess.TimeoutExpired):
                    module.capture(71, directory / "capture.png", env)
                self.assertEqual(run.call_count, 1 if denied else 2)
                if not denied:
                    self.assertEqual(run.call_args.args[0], ["/usr/bin/pw-cli", "list-objects", "Node"])
                    self.assertEqual(run.call_args.kwargs["timeout"], 2)
                    self.assertEqual(run.call_args.kwargs["env"], env)
            else:
                self.assertEqual(module.capture(71, directory / "capture.png", env), b"fixture RGB")
            first = run.call_args_list[0]
            self.assertEqual(first.args[0][0], "/usr/bin/gst-launch-1.0")
            self.assertEqual(first.kwargs["env"], {**env, "GST_DEBUG": "pipewire*:4"})
            self.assertEqual(first.kwargs["timeout"], 8)
            self.assertTrue(first.kwargs["check"])
            self.assertTrue(first.kwargs["stdout"].closed)
            popen.assert_not_called()

    def journey(self, name, wireplumber_failure=False):
        directory = self.case / (name + "-journey")
        directory.mkdir()
        env = {"PATH": "/private/hostile", "DBUS_SESSION_BUS_ADDRESS": "fixture:bus"}
        remote = mock.Mock()
        remote.node = 71
        stop = mock.Mock()
        with self.processes(name, popen_error="/usr/bin/wireplumber" if wireplumber_failure else None) as (module, popen, _run), mock.patch.object(module, "wait_for", return_value=True), mock.patch.object(module, "RemoteDesktop", return_value=remote), mock.patch.object(module, "capture", side_effect=(f"fixture frame {index}".encode() for index in range(16))), mock.patch.object(module, "task_journey"):
            if wireplumber_failure:
                with self.assertRaises(OSError):
                    module.probe(directory, env, self.case, directory / "out", stop)
                self.assertEqual(popen.call_count, 2)
                stop.assert_called_once()
            else:
                module.probe(directory, env, self.case, directory / "out", stop)
                self.assertEqual(popen.call_count, 3)
                app_env = popen.call_args_list[2].kwargs["env"]
                self.assertEqual(app_env["PATH"], f"{directory / 'bin'}:{env['PATH']}")
                self.assertTrue((directory / "bin/zenity").is_file())
                self.assertEqual(stop.call_count, 3)
                remote.close.assert_called_once()
            self.assertEqual(popen.call_args_list[0].args[0], ["/usr/bin/pipewire"])
            self.assertEqual(popen.call_args_list[1].args[0], ["/usr/bin/wireplumber", "--profile", "policy"])
            self.assertEqual(popen.call_args_list[0].kwargs["env"], env)
            self.assertTrue(popen.call_args_list[0].kwargs["stdout"].closed)

    def matrix(self, wireplumber_failure=False):
        name = "ox-f0-wayland-matrix.py"
        directory = self.case / "matrix"
        directory.mkdir()
        env = {"PATH": "", "DBUS_SESSION_BUS_ADDRESS": "fixture:bus"}
        stop = mock.Mock()
        with self.processes(name, popen_error="/usr/bin/wireplumber" if wireplumber_failure else None) as (module, popen, _run), mock.patch.object(module, "wait_for", return_value=True), mock.patch.dict(os.environ):
            if wireplumber_failure:
                with self.assertRaises(OSError):
                    module.matrix(directory, env, self.case / "ox", directory / "out", mock.Mock(), stop, [], False, False, False)
                stop.assert_called_once()
            else:
                module.matrix(directory, env, self.case / "ox", directory / "out", mock.Mock(), stop, [], False, False, False)
                self.assertEqual(stop.call_count, 2)
            self.assertEqual(popen.call_args_list[0].args[0], ["/usr/bin/pipewire"])
            self.assertEqual(popen.call_args_list[1].args[0], ["/usr/bin/wireplumber", "--profile", "policy"])
            self.assertEqual(os.environ["PIPEWIRE_RUNTIME_DIR"], str(directory))
            self.assertTrue(popen.call_args_list[0].kwargs["stdout"].closed)

    def matrix_capture(self, env):
        name = "ox-f0-wayland-matrix.py"
        remote = types.SimpleNamespace(node=71)
        with self.processes(name) as (module, popen, run):
            module.capture_cell(remote, env, self.case, 640, 480, 1.5)
            self.assertEqual(run.call_args.args[0][0], "/usr/bin/gst-launch-1.0")
            self.assertEqual(run.call_args.kwargs["env"], env)
            self.assertEqual(run.call_args.kwargs["timeout"], 8)
            self.assertTrue(run.call_args.kwargs["check"])
            popen.assert_not_called()

    def test_all_29_sites_with_controlled_collaborators(self):
        for name in NAMES[:4]:
            self.xwayland(name)
            self.mutter(name)
        self.bus()
        for name in NAMES[5:7]:
            self.capture(name, {"PATH": "/private/hostile"}, timeout=True)
            self.journey(name)
        self.matrix_capture({})
        self.matrix()
        self.assertEqual(len(self.observed), 29)

    def test_hostile_empty_and_absent_path_for_capture_entry_points(self):
        for index, env in enumerate(({"PATH": "/private/hostile"}, {"PATH": ""}, {})):
            for name in NAMES[5:7]:
                with self.subTest(source=name, env=env):
                    nested = self.case / str(index)
                    nested.mkdir(exist_ok=True)
                    previous = self.case
                    self.case = nested
                    try:
                        self.capture(name, env)
                    finally:
                        self.case = previous
            self.matrix_capture(env)

    def test_cleanup_on_timeouts_and_wireplumber_startup_failure(self):
        for name in NAMES[:4]:
            self.xwayland(name, timeout=True)
            self.mutter(name, timeout=True)
        self.bus(timeout=True)
        for name in NAMES[5:7]:
            self.journey(name, wireplumber_failure=True)
        self.matrix(wireplumber_failure=True)

    def test_timeout_fallback_rejects_unqualified_pw_cli_without_launching_it(self):
        for name in NAMES[5:7]:
            self.capture(name, {"PATH": "/private/hostile"}, timeout=True, denied="/usr/bin/pw-cli")

    def test_missing_app_path_contract_is_preserved_without_desktop_launch(self):
        for name in NAMES[5:7]:
            directory = self.case / name
            directory.mkdir()
            with self.processes(name) as (module, popen, run):
                with self.assertRaises(KeyError):
                    module.probe(directory, {}, self.case, directory / "out", mock.Mock())
                popen.assert_not_called()
                run.assert_not_called()


if __name__ == "__main__":
    unittest.main(verbosity=2)
