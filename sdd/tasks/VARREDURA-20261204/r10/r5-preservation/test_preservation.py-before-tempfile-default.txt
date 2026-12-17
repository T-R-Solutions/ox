"""Exercise four run/save/freeze helpers with private files and inert children."""

import ast
import contextlib
import hashlib
import importlib.machinery
import importlib.util
import io
import json
import os
import shutil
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
PREFIXES = ("", "D13-", "D14-", "diagnostic-")
VARIANTS = ("D12P", "D13", "D14", "diagnostic-B")
BINARIES = ("ox", "local-task", "task-oracle", "held-task-oracle", "local-agent", "local-oracle", "local-plugin")
SENTINEL = b"prior or concurrent evidence: preserve every byte\n"
LOADER = importlib.machinery.SourceFileLoader("qualified_preservation_method", str(HERE / "method.py"))
METHOD = importlib.util.module_from_spec(importlib.util.spec_from_loader(LOADER.name, LOADER))
with mock.patch.object(sys, "dont_write_bytecode", True):
    LOADER.exec_module(METHOD)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


class PreservationTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory(prefix="ox-r5-preservation-", dir="/tmp")
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.handles = []
        self.events = []
        self.race = None
        self.raced = False
        self.peer = None
        self.exit_code = 0
        self.fault = None
        self.copy_count = 0
        self.replace = None
        self.replaced = False
        self.child_reserved = False
        self.copy_reserved = False

    def fixture(self, index):
        self.index, self.prefix = index, PREFIXES[index]
        record = RECORDS[index]
        source = ROOT / record["original" if os.environ.get("OX_R5_PREIMAGE") == "1" else "path"]
        self.module = METHOD.load_projection(source, self.root / "helpers.py")
        self.out = self.root / "outputs"
        self.out.mkdir()
        self.clone = self.root / "clone"
        self.app = self.clone / "application"
        self.app.mkdir(parents=True)
        self.target = self.root / "target"
        (self.target / "debug").mkdir(parents=True)
        self.control = self.root / "control"
        self.control.mkdir()
        self.module.OUT, self.module.ROOT, self.module.TARGET, self.module.CONTROL = self.out, self.clone, self.target, self.control
        self.module.ENV = {"CARGO_HOME": "fixture-home", "CARGO_TARGET_DIR": "fixture-target",
                           "RUSTFLAGS": "", "RUSTC_WRAPPER": "", "RUSTC_WORKSPACE_WRAPPER": ""}
        self.bound = self.root / "source-input.rs"
        self.bound.write_bytes(b"unchanged private source\n")
        self.expected_bindings = {str(self.bound): digest(self.bound)}
        self.pre = self.out / (self.prefix + "pre-build-inputs.json")
        self.pre.write_text(json.dumps(self.expected_bindings))
        (self.app / "Cargo.lock").write_bytes(b"fixture lock\n")
        native_source = self.app / "crates/ox-app/tests/desktop.rs"
        native_source.parent.mkdir(parents=True)
        native_source.write_bytes(b"// fixture native source\n")
        for name in BINARIES:
            path = self.target / "debug" / name
            path.write_bytes(("inert binary: " + name + "\n").encode())
        self.native, self.renderer = self.target / "native-test", self.target / "renderer-test"
        self.native.write_bytes(b"inert desktop test\n")
        self.renderer.write_bytes(b"inert renderer test\n")
        for label, target, path, profile in (("native-compile", "desktop", self.native, {"opt_level": "0"}),
                                              ("renderer-compile", "iced_tiny_skia", self.renderer, {"opt_level": "3"})):
            data = {"reason": "compiler-artifact", "executable": str(path), "target": {"name": target}, "profile": profile}
            (self.out / (self.prefix + label + ".log")).write_text("fixture compiler message\n" + json.dumps(data) + "\n")
        self.collector = self.control / "collector"
        self.collector.write_bytes(b"inert old collector\n")
        self.old_artifact = {"test_binary": str(self.collector), "test_binary_sha256": digest(self.collector), "retained_field": "ação"}
        (self.control / "D12-artifact.json").write_text(json.dumps(self.old_artifact))
        self.log = self.out / (self.prefix + "case.log")
        self.receipt = self.out / (self.prefix + "case.json")
        self.artifact = self.out / (self.prefix + "artifact.json")
        self.post = self.out / (self.prefix + "post-build-bindings.json")
        self.frozen = self.clone / "frozen"
        self.direct = self.out / "direct.json"
        self.writes = {self.log, self.receipt, self.artifact, self.post, self.direct}
        self.command = ["inert-never-launched", "ação"]
        self.extra = None
        self.output = b"modeled stdout\nmodeled stderr\n"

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

    def replace_receipt(self, path):
        self.held = path.with_name(path.name + ".held-reservation")
        if path.exists():
            path.rename(self.held)
        path.write_bytes(SENTINEL)
        self.replaced = True

    @contextlib.contextmanager
    def controlled(self):
        real_open, real_mkdir, real_copy = Path.open, Path.mkdir, shutil.copy2

        def competing(path):
            if self.race is not None and path == self.race[0] and not self.raced:
                self.raced = True
                with mock.patch.object(Path, "open", real_open), mock.patch.object(Path, "mkdir", real_mkdir):
                    self.peer = self.create_peer(path, self.race[1])

        def opening(path, mode="r", *args, **kwargs):
            self.assertTrue(path.is_relative_to(self.root), str(path))
            if "r" in mode:
                self.events.append(("read", path))
            if path in self.writes and any(flag in mode for flag in "xw"):
                self.events.append(("reserve", path, mode))
                competing(path)
            handle = real_open(path, mode, *args, **kwargs)
            self.handles.append(handle)
            return handle

        def mkdir(path, *args, **kwargs):
            self.assertTrue(path.is_relative_to(self.root), str(path))
            if path == self.frozen:
                self.events.append(("mkdir", path))
                competing(path)
            return real_mkdir(path, *args, **kwargs)

        def copy(source, destination, *args, **kwargs):
            self.assertTrue(source.is_relative_to(self.root))
            self.assertTrue(destination.is_relative_to(self.root))
            self.copy_count += 1
            self.events.append(("copy", destination))
            self.copy_reserved = self.artifact.is_file() and self.post.is_file()
            if self.replace == "post" and not self.replaced:
                self.replace_receipt(self.post)
            if self.fault == "copy" and self.copy_count == 3:
                raise OSError("fixture copy failure")
            result = real_copy(source, destination, *args, **kwargs)
            if self.fault == "copy-hash" and self.copy_count == 1:
                destination.write_bytes(b"altered copied bytes")
            return result

        def child(command, **kwargs):
            self.events.append(("child", command))
            self.assertEqual(command, self.command)
            self.assertEqual(set(kwargs), {"cwd", "env", "stdout", "stderr"})
            self.assertEqual(kwargs["cwd"], self.app)
            self.assertEqual(kwargs["env"], dict(self.module.ENV, **(self.extra or {})))
            self.assertEqual(kwargs["stderr"], subprocess.STDOUT)
            self.child_reserved = self.log.is_file() and self.receipt.is_file()
            if self.replace == "run":
                self.replace_receipt(self.receipt)
            kwargs["stdout"].write(self.output)
            if self.fault == "startup":
                raise OSError("fixture child startup failure")
            if self.fault == "timeout":
                raise subprocess.TimeoutExpired(command, 5)
            if self.fault == "post-binding":
                self.bound.write_bytes(b"changed after child")
            return types.SimpleNamespace(returncode=self.exit_code)

        self.printed = io.StringIO()
        with (
            mock.patch.object(Path, "open", opening),
            mock.patch.object(Path, "mkdir", mkdir),
            mock.patch("shutil.copy2", side_effect=copy) as copy_mock,
            mock.patch("subprocess.run", side_effect=child) as process,
            mock.patch("subprocess.Popen") as popen,
            mock.patch("time.monotonic", side_effect=[20.0, 24.0]),
            contextlib.redirect_stdout(self.printed),
        ):
            yield process, copy_mock
            popen.assert_not_called()
        self.assertTrue(all(handle.closed for handle in self.handles))

    def invoke_run(self):
        return self.module.run("case", self.command, self.extra)

    def check_collision(self, index, action, position, kind, race):
        self.fixture(index)
        targets = [self.log, self.receipt] if action == "run" else [self.frozen, self.artifact, self.post] if action == "freeze" else [self.direct]
        target = targets[position]
        if race:
            self.race = (target, kind)
        else:
            self.peer = self.create_peer(target, kind)
        with self.controlled() as (child, copy):
            with self.assertRaises((FileExistsError, IsADirectoryError)):
                if action == "run":
                    self.invoke_run()
                elif action == "freeze":
                    self.module.freeze()
                else:
                    self.module.save("direct.json", {"mensagem": "ação"})
            child.assert_not_called()
            copy.assert_not_called()
        self.assert_peer(target, kind, self.peer)
        if not race:
            for path in targets:
                if path != target:
                    self.assertFalse(path.exists())
            self.assertFalse(any(event[0] == "read" for event in self.events))
        else:
            self.assertTrue(self.raced)
            self.assertFalse(any(event[0] == "read" for event in self.events))
            if action == "run" and position == 1:
                self.assertEqual(self.log.read_bytes(), b"")
            if action == "freeze":
                for path in (self.artifact, self.post):
                    if path != target and path.exists():
                        self.assertEqual(path.read_bytes(), b"")
                if target != self.frozen:
                    self.assertFalse(self.frozen.exists())

    def check_run(self, index, code, override):
        self.fixture(index)
        self.exit_code = code
        self.extra = {"CARGO_HOME": "override-home", "mensagem": "ação"} if override else None
        env_before = dict(self.module.ENV)
        with self.controlled() as (child, copy):
            self.assertEqual(self.invoke_run(), code)
            child.assert_called_once()
            copy.assert_not_called()
        self.assertTrue(self.child_reserved)
        self.assertEqual(self.module.ENV, env_before)
        expected = {"command": self.command, "cwd": str(self.app),
                    "env": {key: env_before.get(key) for key in ("CARGO_HOME", "CARGO_TARGET_DIR", "RUSTFLAGS", "RUSTC_WRAPPER", "RUSTC_WORKSPACE_WRAPPER")},
                    "extra_env": self.extra or {}, "exit": code, "elapsed_seconds": 4.0,
                    "source_bindings_equal_after": True}
        self.assertEqual(self.receipt.read_bytes(), (json.dumps(expected, indent=2, ensure_ascii=False) + "\n").encode())
        self.assertEqual(json.loads(self.printed.getvalue()), expected)
        self.assertEqual(self.log.read_bytes(), self.output)

    def check_run_fault(self, index, fault):
        self.fixture(index)
        self.fault = fault
        if fault == "pre-binding":
            self.bound.write_bytes(b"changed before child")
        expected = OSError if fault == "startup" else subprocess.TimeoutExpired if fault == "timeout" else AssertionError
        with self.controlled() as (child, _copy):
            with self.assertRaises(expected):
                self.invoke_run()
            child.assert_not_called() if fault == "pre-binding" else child.assert_called_once()
        for path in (self.log, self.receipt):
            self.assertTrue(path.is_file())
        self.assertEqual(self.receipt.read_bytes(), b"")
        self.assertEqual(self.log.read_bytes(), b"" if fault == "pre-binding" else self.output)

    def check_compiler_log_consumer(self, index):
        self.fixture(index)
        self.output = ("compiler text\n" + json.dumps({"reason": "compiler-artifact", "executable": str(self.native), "target": {"name": "desktop"}, "profile": {"opt_level": "0"}}) + "\n").encode()
        with self.controlled():
            self.module.run("new-compile", self.command)
        self.assertEqual(self.module.test_executable("new-compile", "desktop"), (self.native, {"opt_level": "0"}))

    def check_freeze(self, index):
        self.fixture(index)
        with self.controlled() as (child, copy):
            self.module.freeze()
            child.assert_not_called()
            self.assertEqual(copy.call_count, 9)
        self.assertTrue(self.copy_reserved)
        artifact_raw = self.artifact.read_bytes()
        artifact = json.loads(artifact_raw)
        post = json.loads(self.post.read_bytes())
        self.assertEqual(artifact["variant"], VARIANTS[index])
        self.assertEqual(artifact["retained_field"], "ação")
        self.assertEqual(artifact["test_binary"], str(self.collector))
        self.assertEqual(artifact["test_binary_sha256"], digest(self.collector))
        self.assertEqual(artifact["binary_sha256"], {name: digest(self.target / "debug" / name) for name in BINARIES})
        self.assertEqual(artifact["native_test_binary_sha256"], digest(self.frozen / "native-desktop"))
        self.assertEqual(artifact["renderer_test_binary_sha256"], digest(self.frozen / "renderer-test"))
        self.assertEqual(post["source_inputs"], self.expected_bindings)
        self.assertEqual(post["artifact_sha256"], hashlib.sha256(artifact_raw).hexdigest())
        self.assertEqual(post["artifact"], str(self.artifact))
        self.assertEqual(post["collector"], {"path": str(self.collector), "sha256": digest(self.collector)})
        self.assertEqual(len(post["binary_sha256"]), 9)
        self.assertEqual(artifact_raw, (json.dumps(artifact, indent=2, ensure_ascii=False) + "\n").encode())
        self.assertEqual(self.post.read_bytes(), (json.dumps(post, indent=2, ensure_ascii=False) + "\n").encode())
        self.assertEqual([event[0] for event in self.events[:3]], ["reserve", "reserve", "mkdir"])

    def check_freeze_fault(self, index, fault):
        self.fixture(index)
        self.fault = fault
        if fault == "profile":
            path = self.out / (self.prefix + "renderer-compile.log")
            path.write_text(path.read_text().replace('"opt_level": "3"', '"opt_level": "0"'))
        elif fault == "binding":
            self.bound.write_bytes(b"changed freeze input")
        elif fault == "collector":
            self.collector.write_bytes(b"changed old collector")
        with self.controlled() as (child, _copy):
            with self.assertRaises(OSError if fault == "copy" else AssertionError):
                self.module.freeze()
            child.assert_not_called()
        self.assertTrue(self.frozen.is_dir())
        self.assertTrue(self.artifact.is_file())
        self.assertTrue(self.post.is_file())
        self.assertEqual(self.post.read_bytes(), b"")
        self.assertTrue(self.artifact.read_bytes()) if fault == "binding" else self.assertEqual(self.artifact.read_bytes(), b"")

    def check_repeat(self, index, action):
        self.fixture(index)
        with self.controlled():
            self.module.freeze() if action == "freeze" else self.invoke_run()
        paths = [self.artifact, self.post] if action == "freeze" else [self.log, self.receipt]
        previous = [path.read_bytes() for path in paths]
        self.events.clear()
        with self.controlled() as (child, copy):
            with self.assertRaises(FileExistsError):
                self.module.freeze() if action == "freeze" else self.invoke_run()
            child.assert_not_called()
            copy.assert_not_called()
        self.assertEqual([path.read_bytes() for path in paths], previous)
        self.assertFalse(any(event[0] == "read" for event in self.events))

    def check_direct_save(self, index):
        self.fixture(index)
        self.module.save("direct.json", {"mensagem": "ação"})
        before = self.direct.read_bytes()
        self.assertEqual(before, (json.dumps({"mensagem": "ação"}, indent=2, ensure_ascii=False) + "\n").encode())
        with self.assertRaises(FileExistsError):
            self.module.save("direct.json", {"mensagem": "changed"})
        self.assertEqual(self.direct.read_bytes(), before)

    def check_descriptor(self, index, action):
        self.fixture(index)
        self.replace = action
        with self.controlled():
            self.module.freeze() if action == "post" else self.invoke_run()
        target = self.post if action == "post" else self.receipt
        self.assertEqual(target.read_bytes(), SENTINEL)
        self.assertTrue(self.held.is_file())
        held = json.loads(self.held.read_bytes())
        self.assertEqual(held["artifact_sha256"], digest(self.artifact)) if action == "post" else self.assertEqual(held["exit"], 0)

    def check_unchanged_contract(self, index):
        record = RECORDS[index]
        old = ast.parse((ROOT / record["original"]).read_bytes())
        new = ast.parse((ROOT / record["path"]).read_bytes())
        def select(tree, names):
            return [node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name in names]
        for before, after in zip(select(old, {"sha", "bindings", "test_executable"}), select(new, {"sha", "bindings", "test_executable"}), strict=True):
            self.assertEqual(ast.dump(before), ast.dump(after))
        for tree in (old, new):
            tree.body = [node for node in tree.body if not (isinstance(node, ast.FunctionDef) and node.name in {"run", "save", "freeze"})]
        self.assertEqual(ast.dump(old), ast.dump(new))


def make_test(method, *args):
    def test(self):
        getattr(self, method)(*args)
    return test


for _index, _record in enumerate(RECORDS):
    _name = Path(_record["path"]).stem
    for _action, _count in (("run", 2), ("freeze", 3), ("save", 1)):
        for _position in range(_count):
            for _kind in ("file", "directory", "symlink-valid", "symlink-dangling"):
                for _race in (False, True):
                    setattr(PreservationTests, f"test_{_name}_{_action}_{_position}_{_kind.replace('-', '_')}_{_race}", make_test("check_collision", _index, _action, _position, _kind, _race))
    for _code in (0, 7):
        for _override in (False, True):
            setattr(PreservationTests, f"test_{_name}_run_positive_{_code}_{_override}", make_test("check_run", _index, _code, _override))
    for _fault in ("pre-binding", "post-binding", "startup", "timeout"):
        setattr(PreservationTests, f"test_{_name}_run_fault_{_fault.replace('-', '_')}", make_test("check_run_fault", _index, _fault))
    for _fault in ("copy", "copy-hash", "profile", "binding", "collector"):
        setattr(PreservationTests, f"test_{_name}_freeze_fault_{_fault.replace('-', '_')}", make_test("check_freeze_fault", _index, _fault))
    for _action in ("run", "freeze"):
        setattr(PreservationTests, f"test_{_name}_repeat_{_action}", make_test("check_repeat", _index, _action))
    for _action in ("run", "post"):
        setattr(PreservationTests, f"test_{_name}_descriptor_{_action}", make_test("check_descriptor", _index, _action))
    for _method in ("compiler_log_consumer", "freeze", "direct_save", "unchanged_contract"):
        setattr(PreservationTests, f"test_{_name}_{_method}", make_test("check_" + _method, _index))


if __name__ == "__main__":
    unittest.main(verbosity=2)
