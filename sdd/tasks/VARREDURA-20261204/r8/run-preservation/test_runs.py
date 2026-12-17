"""Run only twelve selected helpers with private paths and a simulated child."""

import ast
import contextlib
import importlib.machinery
import importlib.util
import io
import json
import os
import subprocess
import sys
import tempfile
import types
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[5]
HERE = Path(__file__).parent
RECORDS = json.loads((HERE / "preservation.receipt.json").read_bytes())["sources"]
SENTINEL = b"prior or concurrent evidence: preserve exactly\n"


class RunPreservationTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory(prefix="ox-run-preservation-", dir="/tmp")
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.race = None
        self.raced = False
        self.peer = None
        self.exception = None
        self.replace_receipt = False
        self.reserved_at_child = False
        self.handles = []
        self.exit_code = 0

    def fixture(self, index):
        record = RECORDS[index]
        source = ROOT / record["path"]
        if os.environ.get("OX_RUNS_ORIGINAL") == "1":
            source = ROOT / record["original"]
        target = self.root / "source/sdd/tasks/F0/r4/candidate" / Path(record["path"]).name
        target.parent.mkdir(parents=True)
        target.write_bytes(source.read_bytes())
        loader = importlib.machinery.SourceFileLoader("selected_run_helper", str(target))
        self.module = importlib.util.module_from_spec(importlib.util.spec_from_loader(loader.name, loader))
        with mock.patch.object(sys, "dont_write_bytecode", True), mock.patch.dict(
            os.environ, {"RUSTFLAGS": "", "RUSTC_WRAPPER": "", "RUSTC_WORKSPACE_WRAPPER": ""}
        ):
            loader.exec_module(self.module)
        self.module.ROOT = self.root / "clone"
        (self.module.ROOT / "application").mkdir(parents=True)
        self.module.OUT = self.root / "outputs"
        self.module.OUT.mkdir()
        self.module.ENV = {"CARGO_HOME": "fixture-base-home", "CARGO_TARGET_DIR": "fixture-base-target",
                           "FIXTURE_RETAINED": "base"}
        name = Path(record["path"]).stem
        self.label = "case" if name == "run" else name.removeprefix("run_").upper() + "-case"
        self.destinations = [self.module.OUT / (self.label + suffix) for suffix in (".log", ".json")]
        self.command = ["fixture-command-never-launched", "--arg", "with spaces"]
        self.extra = None
        self.printed = io.StringIO()

    def create_peer(self, path, kind):
        if kind == "file":
            path.write_bytes(SENTINEL)
            return path
        if kind == "directory":
            path.mkdir()
            (path / "sentinel").write_bytes(SENTINEL)
            return path / "sentinel"
        target = self.root / ("peer-" + path.name)
        if kind == "symlink-valid":
            target.write_bytes(SENTINEL)
        path.symlink_to(target)
        return target

    def assert_peer(self, path, kind, target):
        if kind in ("file", "directory", "symlink-valid"):
            self.assertEqual(target.read_bytes(), SENTINEL)
        if kind.startswith("symlink"):
            self.assertTrue(path.is_symlink())
            self.assertEqual(path.readlink(), target)
        if kind == "symlink-dangling":
            self.assertFalse(target.exists())

    def child(self, command, **kwargs):
        self.assertEqual(command, self.command)
        self.assertEqual(set(kwargs), {"cwd", "env", "stdout", "stderr"})
        self.assertEqual(kwargs["cwd"], self.module.ROOT / "application")
        self.assertEqual(kwargs["env"], dict(self.module.ENV, **(self.extra or {})))
        self.assertEqual(kwargs["stderr"], subprocess.STDOUT)
        self.assertEqual(Path(kwargs["stdout"].name), self.destinations[0])
        self.reserved_at_child = all(path.is_file() for path in self.destinations)
        if self.replace_receipt:
            receipt = self.destinations[1]
            self.held = receipt.with_name(receipt.name + ".held-reservation")
            if receipt.exists():
                receipt.rename(self.held)
            receipt.write_bytes(SENTINEL)
        kwargs["stdout"].write(b"fixture stdout\nfixture stderr\n")
        if self.exception is not None:
            raise self.exception
        return types.SimpleNamespace(returncode=self.exit_code)

    @contextlib.contextmanager
    def controlled(self):
        real_open = Path.open

        def opening(path, mode="r", *args, **kwargs):
            self.assertTrue(path.is_relative_to(self.root), str(path))
            if path in self.destinations and any(flag in mode for flag in "xw"):
                if self.race is not None and path == self.race[0] and not self.raced:
                    self.raced = True
                    with mock.patch.object(Path, "open", real_open):
                        self.peer = self.create_peer(path, self.race[1])
                handle = real_open(path, mode, *args, **kwargs)
                self.handles.append(handle)
                return handle
            return real_open(path, mode, *args, **kwargs)

        with (
            mock.patch.object(Path, "open", opening),
            mock.patch("subprocess.run", side_effect=self.child) as child,
            mock.patch("subprocess.Popen") as popen,
            mock.patch("time.monotonic", side_effect=[100.0, 102.25]),
            mock.patch.object(self.module, "save", wraps=self.module.save) as save,
            contextlib.redirect_stdout(self.printed),
        ):
            yield child, save
            popen.assert_not_called()
        self.assertTrue(all(handle.closed for handle in self.handles))

    def invoke(self):
        return self.module.run("case", self.command, self.extra)

    def check_collision(self, index, position, kind):
        self.fixture(index)
        destination = self.destinations[position]
        target = self.create_peer(destination, kind)
        with self.controlled() as (child, _save):
            with self.assertRaises((FileExistsError, IsADirectoryError)):
                self.invoke()
            child.assert_not_called()
        self.assert_peer(destination, kind, target)
        for other in self.destinations:
            if other != destination:
                self.assertFalse(other.exists())

    def check_race(self, index, position, kind):
        self.fixture(index)
        destination = self.destinations[position]
        self.race = (destination, kind)
        with self.controlled() as (child, _save):
            with self.assertRaises((FileExistsError, IsADirectoryError)):
                self.invoke()
            child.assert_not_called()
        self.assertTrue(self.raced)
        self.assert_peer(destination, kind, self.peer)
        for number, other in enumerate(self.destinations):
            if number < position:
                self.assertEqual(other.read_bytes(), b"")
            elif number > position:
                self.assertFalse(other.exists())

    def check_valid(self, index, exit_code, extra):
        self.fixture(index)
        self.exit_code = exit_code
        self.extra = {"CARGO_HOME": "fixture-override", "FIXTURE_EXTRA": "extra"} if extra else None
        before = dict(self.module.ENV)
        with self.controlled() as (child, save):
            self.assertEqual(self.invoke(), exit_code)
            child.assert_called_once()
            save.assert_not_called()
        self.assertTrue(self.reserved_at_child)
        self.assertEqual(self.module.ENV, before)
        self.assertEqual(self.destinations[0].read_bytes(), b"fixture stdout\nfixture stderr\n")
        expected = {"command": self.command, "cwd": str(self.module.ROOT / "application"),
                    "env": {key: before.get(key) for key in ("CARGO_HOME", "CARGO_TARGET_DIR", "RUSTFLAGS", "RUSTC_WRAPPER")},
                    "extra_env": self.extra or {}, "exit": exit_code, "elapsed_seconds": 2.25}
        self.assertEqual(self.destinations[1].read_text(), json.dumps(expected, indent=2) + "\n")
        self.assertEqual(json.loads(self.printed.getvalue()), expected)

    def check_exception(self, index, kind):
        self.fixture(index)
        self.exception = OSError("fixture child startup failure") if kind == "startup" else subprocess.TimeoutExpired(self.command, 5)
        with self.controlled() as (child, save):
            with self.assertRaises(type(self.exception)):
                self.invoke()
            child.assert_called_once()
            save.assert_not_called()
        self.assertTrue(self.reserved_at_child)
        self.assertEqual(self.destinations[0].read_bytes(), b"fixture stdout\nfixture stderr\n")
        self.assertEqual(self.destinations[1].read_bytes(), b"")

    def check_repeat(self, index):
        self.fixture(index)
        with self.controlled():
            self.invoke()
        original = [path.read_bytes() for path in self.destinations]
        with self.controlled() as (child, _save):
            with self.assertRaises(FileExistsError):
                self.invoke()
            child.assert_not_called()
        self.assertEqual([path.read_bytes() for path in self.destinations], original)

    def check_descriptor(self, index):
        self.fixture(index)
        self.replace_receipt = True
        with self.controlled():
            self.invoke()
        self.assertEqual(self.destinations[1].read_bytes(), SENTINEL)
        self.assertEqual(json.loads(self.held.read_bytes())["exit"], 0)

    def check_compatibility(self, index):
        record = RECORDS[index]
        current = ast.parse((ROOT / record["path"]).read_bytes())
        original = ast.parse((ROOT / record["original"]).read_bytes())
        for tree in (current, original):
            tree.body = [node for node in tree.body if not (isinstance(node, ast.FunctionDef) and node.name == "run")]
        self.assertEqual(ast.dump(current), ast.dump(original))

    def check_repeated_global_save(self, index):
        self.fixture(index)
        self.module.save("artifacts.json", {"revision": 1})
        self.module.save("artifacts.json", {"revision": 2})
        self.assertEqual(json.loads((self.module.OUT / "artifacts.json").read_bytes()), {"revision": 2})


def make_test(method, *args):
    def test(self):
        getattr(self, method)(*args)
    return test


for _index, _record in enumerate(RECORDS):
    _name = Path(_record["path"]).stem
    for _position in range(2):
        for _kind in ("file", "directory", "symlink-valid", "symlink-dangling"):
            for _method in ("collision", "race"):
                setattr(RunPreservationTests, f"test_{_name}_{_method}_{_position}_{_kind.replace('-', '_')}",
                        make_test("check_" + _method, _index, _position, _kind))
    for _exit in (0, 17, -9):
        for _extra in (False, True):
            setattr(RunPreservationTests, f"test_{_name}_valid_{_exit}_{_extra}",
                    make_test("check_valid", _index, _exit, _extra))
    for _kind in ("startup", "timeout"):
        setattr(RunPreservationTests, f"test_{_name}_exception_{_kind}",
                make_test("check_exception", _index, _kind))
    for _method in ("repeat", "descriptor", "compatibility", "repeated_global_save"):
        setattr(RunPreservationTests, f"test_{_name}_{_method}", make_test("check_" + _method, _index))


if __name__ == "__main__":
    unittest.main(verbosity=2)
