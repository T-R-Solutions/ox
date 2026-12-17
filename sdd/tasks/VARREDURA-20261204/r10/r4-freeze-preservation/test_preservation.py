"""Private files and stubbed processes; historical startup is never executed."""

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

HERE = Path(__file__).parent
ROOT = HERE.resolve().parents[4]
RECORDS = json.loads((HERE / "preservation.receipt.json").read_bytes())["sources"]
NAMES = ("ox", "local-task", "task-oracle", "held-task-oracle", "local-agent", "local-oracle", "local-plugin")
SENTINEL = b"preserve prior or racing bytes\n"
LOADER = importlib.machinery.SourceFileLoader("preservation_method", str(HERE / "method.py"))
METHOD = importlib.util.module_from_spec(importlib.util.spec_from_loader(LOADER.name, LOADER))
with mock.patch.object(sys, "dont_write_bytecode", True):
    LOADER.exec_module(METHOD)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


class Preservation(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory(prefix="ox-private-freeze-", dir=HERE)
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.events, self.handles = [], []
        self.race = self.fault = self.replace = None
        self.raced = self.replaced = False
        self.code = self.copies = self.children = 0

    def fixture(self, index):
        self.index, self.variant = index, "D" if index == 1 else "D" + str(index)
        self.prefix = "" if index == 1 else self.variant + "-"
        self.render = index in (5, 6, 8, 9, 10, 11, 12)
        row = RECORDS[index - 1]
        source = ROOT / row["original" if os.environ.get("OX_R4_PREIMAGE") == "1" else "path"]
        self.module = METHOD.load_projection(source, self.root / "helpers.py")
        self.out, self.clone, self.task, self.target = [self.root / name for name in ("out", "clone", "task", "target")]
        for folder in (self.out, self.clone / "application", self.task / "r3/candidate", self.target / "debug"):
            folder.mkdir(parents=True)
        self.module.OUT, self.module.ROOT, self.module.TASK, self.module.TARGET = self.out, self.clone, self.task, self.target
        self.module.ENV = {"CARGO_HOME": "private-home", "CARGO_TARGET_DIR": "private-target", "RUSTFLAGS": "", "RUSTC_WRAPPER": ""}
        self.source = self.target / "debug/ox"
        for name in NAMES:
            binary = self.target / "debug" / name
            binary.write_bytes(("inert binary " + name + "\n").encode())
            binary.chmod(0o750)
        os.utime(self.source, ns=(1700000000000000000, 1700000001000000000))
        for label, name, target in (("native-compile", "native", "desktop"), ("renderer-compile", "renderer", "iced_tiny_skia")):
            executable = self.target / name
            executable.write_bytes(("inert " + name).encode())
            row = {"reason": "compiler-artifact", "executable": str(executable), "target": {"name": target}, "profile": {"opt_level": "3"}}
            (self.out / (self.prefix + label + ".log")).write_text("compiler preamble\n" + json.dumps(row) + "\n")
        self.collector = self.task / "collector"
        self.collector.write_bytes(b"inert collector\n")
        self.old = {"test_binary": str(self.collector), "test_binary_sha256": sha(self.collector), "profile": "profile ação", "instrument": {"bound": True}}
        (self.task / "r3/candidate/B-artifact.json").write_text(json.dumps(self.old))
        (self.clone / "application/Cargo.lock").write_bytes(b"private lock\n")
        native = self.clone / "application/crates/ox-app/tests/desktop.rs"
        native.parent.mkdir(parents=True)
        native.write_bytes(b"private native\n")
        self.frozen = self.clone / "frozen"
        self.artifacts = [self.out / (self.variant + "-artifact.json")]
        if index <= 3:
            self.artifacts.insert(0, self.out / "artifact.json")
        self.binary = self.clone / "diagnostic-ox"
        self.diag_artifact = self.out / ("D9-build-output.json" if index == 9 else "diagnostic-artifact.json")
        self.log, self.receipt = [self.out / (self.prefix + "diagnostic-build" + ext) for ext in (".log", ".json")]

    def peer(self, path, kind):
        if kind == "file":
            path.write_bytes(SENTINEL)
            return path
        if kind == "directory":
            path.mkdir()
            (path / "sentinel").write_bytes(SENTINEL)
            return path / "sentinel"
        target = self.root / ("peer-" + path.name)
        if kind == "link-valid":
            target.write_bytes(SENTINEL)
        path.symlink_to(target)
        return target

    def replace_path(self, path):
        self.held = path.with_name(path.name + ".held")
        path.rename(self.held)
        path.write_bytes(SENTINEL)
        self.replaced = True

    @contextlib.contextmanager
    def controlled(self):
        real_open, real_mkdir, real_copy, real_copyobj = Path.open, Path.mkdir, shutil.copy2, shutil.copyfileobj
        real_chmod, real_utime = os.fchmod, os.utime

        def compete(path):
            with mock.patch.object(Path, "open", real_open), mock.patch.object(Path, "mkdir", real_mkdir):
                self.peer_target = self.peer(path, self.race[1])
            self.raced = True

        def opening(path, mode="r", *args, **kwargs):
            self.assertTrue(path.is_relative_to(self.root), path)
            if self.race and path == self.race[0] and not self.raced and ("x" in mode or "w" in mode):
                compete(path)
            self.events.append(("reserve" if "x" in mode else "read" if "r" in mode else "write", path, mode))
            stream = real_open(path, mode, *args, **kwargs)
            self.handles.append(stream)
            return stream

        def mkdir(path, *args, **kwargs):
            self.assertTrue(path.is_relative_to(self.root))
            if self.race and path == self.race[0] and not self.raced:
                compete(path)
            self.events.append(("mkdir", path))
            return real_mkdir(path, *args, **kwargs)

        def copying(source, destination, *args, **kwargs):
            self.copies += 1
            self.events.append(("copy", source, destination))
            self.assertTrue(source.is_relative_to(self.root) and destination.is_relative_to(self.root))
            if self.fault == "copy" and self.copies == 2:
                raise OSError("copy failure")
            if self.replace == "artifact" and not self.replaced:
                self.replace_path(self.artifacts[-1])
            result = real_copy(source, destination, *args, **kwargs)
            if self.fault == "hash" and self.copies == 1:
                destination.write_bytes(b"wrong copy")
            return result

        def copyfd(source, destination, *args, **kwargs):
            self.copies += 1
            self.events.append(("copyfd", destination.fileno()))
            if self.fault == "copy":
                raise OSError("copy failure")
            result = real_copyobj(source, destination, *args, **kwargs)
            if self.fault == "hash":
                destination.write(b"wrong copy")
            return result

        def child(command, **kwargs):
            self.children += 1
            self.events.append(("child", command, kwargs))
            self.assertEqual(command, ["cargo", "build", "-p", "ox-app", "--bin", "ox", "--locked", "--offline"])
            self.assertEqual(kwargs["cwd"], self.clone / "application")
            self.assertEqual(kwargs["env"], self.module.ENV)
            self.assertIs(kwargs["stderr"], subprocess.STDOUT)
            kwargs["stdout"].write(b"combined modeled streams\n")
            if self.replace in ("binary", "diag-artifact") and not self.replaced:
                self.replace_path(self.binary if self.replace == "binary" else self.diag_artifact)
            if self.fault == "startup":
                raise OSError("startup failure")
            if self.fault == "timeout":
                raise subprocess.TimeoutExpired(command, 60)
            return types.SimpleNamespace(returncode=self.code)

        def chmod(fd, mode):
            self.assertIsInstance(fd, int)
            self.events.append(("chmodfd", fd, mode))
            return real_chmod(fd, mode)

        def utime(fd, *args, **kwargs):
            if isinstance(fd, int):
                self.events.append(("utimefd", fd, kwargs))
            else:
                self.assertTrue(Path(fd).is_relative_to(self.root))
            return real_utime(fd, *args, **kwargs)

        with mock.patch.object(Path, "open", opening), mock.patch.object(Path, "mkdir", mkdir), \
                mock.patch.object(shutil, "copy2", copying), mock.patch.object(shutil, "copyfileobj", copyfd), \
                mock.patch.object(subprocess, "run", child), mock.patch.object(subprocess, "Popen") as popen, \
                mock.patch.object(os, "fchmod", chmod), mock.patch.object(os, "utime", utime), \
                mock.patch.object(self.module.time, "monotonic", side_effect=[10.0, 13.0]), \
                contextlib.redirect_stdout(io.StringIO()):
            yield
            popen.assert_not_called()
        self.assertTrue(all(handle.closed for handle in self.handles))

    def collision(self, index, action, position, kind, race):
        self.fixture(index)
        paths = [self.frozen, *self.artifacts] if action == "freeze" else [self.log, self.receipt, self.binary, self.diag_artifact]
        path = paths[position]
        if race:
            self.race = (path, kind)
        else:
            self.peer_target = self.peer(path, kind)
        with self.controlled():
            with self.assertRaises((FileExistsError, IsADirectoryError)):
                getattr(self.module, action)()
        if kind == "link-dangling":
            self.assertFalse(self.peer_target.exists())
        else:
            self.assertEqual(self.peer_target.read_bytes(), SENTINEL)
        if kind.startswith("link"):
            self.assertTrue(path.is_symlink())
            self.assertEqual(path.readlink(), self.peer_target)
        self.assertEqual((self.copies, self.children), (0, 0))
        if not race:
            self.assertFalse(any(e[0] == "read" for e in self.events))
        for other in paths:
            if other != path:
                if not race:
                    self.assertFalse(other.exists() or other.is_symlink(), other)
                elif other.is_file():
                    self.assertEqual(other.read_bytes(), b"")

    def freeze_positive(self, index):
        self.fixture(index)
        with self.controlled():
            self.module.freeze()
        raw = self.artifacts[0].read_bytes()
        d = json.loads(raw)
        self.assertEqual(raw, (json.dumps(d, indent=2) + "\n").encode())
        for path in self.artifacts:
            self.assertEqual(path.read_bytes(), raw)
        keys = {"variant", "application", "app_binary", "app_binary_sha256", "native_app_binary", "native_app_binary_sha256",
                "native_test_binary", "native_test_binary_sha256", "native_env", "test_binary", "test_binary_sha256",
                "binary_sha256", "clone_lock_sha256", "native_source_sha256", "profile", "instrument"}
        if self.render:
            keys.update(("renderer_test_binary", "renderer_test_binary_sha256", "renderer_test_env"))
        self.assertEqual(set(d), keys)
        self.assertEqual(d["variant"], self.variant)
        for key in ("test_binary", "test_binary_sha256", "profile", "instrument"):
            self.assertEqual(d[key], self.old[key])
        self.assertEqual(d["native_env"], {"OX_F0_BINARY": str(self.frozen / "ox")})
        self.assertEqual(d["binary_sha256"], {name: sha(self.frozen / name) for name in NAMES})
        for key in ("app_binary", "native_app_binary", "native_test_binary"):
            self.assertEqual(d[key + "_sha256"], sha(Path(d[key])))
        if self.render:
            self.assertEqual(d["renderer_test_binary_sha256"], sha(Path(d["renderer_test_binary"])))
            self.assertEqual(d["renderer_test_env"]["OX_F0_OFFSCREEN_STRATEGY"], "grouped")
        self.assertEqual(self.copies, 8 + self.render)
        self.assertEqual([e[0] for e in self.events[:len(self.artifacts) + 1]], ["reserve"] * len(self.artifacts) + ["mkdir"])

    def diag_positive(self, index, code):
        self.fixture(index)
        self.code = code
        with self.controlled():
            result = self.module.diagnostic()
        self.assertEqual(result, code)
        self.assertEqual(self.log.read_bytes(), b"combined modeled streams\n")
        receipt = json.loads(self.receipt.read_bytes())
        self.assertEqual(receipt["exit"], code)
        self.assertEqual(receipt["elapsed_seconds"], 3.0)
        self.assertEqual(receipt["extra_env"], {})
        self.assertEqual([e[1] for e in self.events[:4]], [self.binary, self.diag_artifact, self.log, self.receipt])
        if code:
            self.assertEqual(self.copies, 0)
            self.assertEqual(self.binary.read_bytes(), b"")
            self.assertEqual(self.diag_artifact.read_bytes(), b"")
        else:
            self.assertEqual(json.loads(self.diag_artifact.read_bytes()), {"app_binary": str(self.binary), "sha256": sha(self.binary)})
            self.assertEqual(self.binary.read_bytes(), self.source.read_bytes())
            self.assertEqual(self.binary.stat().st_mode, self.source.stat().st_mode)
            self.assertEqual(self.binary.stat().st_mtime_ns, self.source.stat().st_mtime_ns)
            self.assertEqual(self.copies, 1)
            self.assertEqual(sum(e[0] == "chmodfd" for e in self.events), 1)
            self.assertEqual(sum(e[0] == "utimefd" for e in self.events), 1)

    def fault_case(self, index, action, fault):
        self.fixture(index)
        self.fault = fault
        if fault == "collector":
            self.collector.write_bytes(b"altered collector")
        if fault == "compiler":
            (self.out / (self.prefix + "native-compile.log")).write_bytes(b"no compiler artifact\n")
        with self.controlled():
            with self.assertRaises((AssertionError, OSError, subprocess.TimeoutExpired, StopIteration)):
                getattr(self.module, action)()
        paths = self.artifacts if action == "freeze" else [self.binary, self.diag_artifact]
        for path in paths:
            self.assertTrue(path.is_file())
        for path in self.artifacts if action == "freeze" else [self.diag_artifact]:
            self.assertEqual(path.read_bytes(), b"")
        if action == "freeze":
            self.assertTrue(self.frozen.is_dir())
        else:
            self.assertTrue(self.log.is_file() and self.receipt.is_file())

    def repeat(self, index, action):
        self.fixture(index)
        with self.controlled():
            getattr(self.module, action)()
        paths = self.artifacts if action == "freeze" else [self.log, self.receipt, self.binary, self.diag_artifact]
        before = {path: path.read_bytes() for path in paths}
        self.events.clear()
        self.copies = self.children = 0
        with self.controlled():
            with self.assertRaises(FileExistsError):
                getattr(self.module, action)()
        self.assertEqual((self.copies, self.children), (0, 0))
        self.assertEqual({path: path.read_bytes() for path in paths}, before)

    def descriptor(self, index, target):
        self.fixture(index)
        self.replace = target
        with self.controlled():
            getattr(self.module, "freeze" if target == "artifact" else "diagnostic")()
        path = self.artifacts[-1] if target == "artifact" else self.binary if target == "binary" else self.diag_artifact
        self.assertTrue(self.replaced)
        self.assertEqual(path.read_bytes(), SENTINEL)
        if target == "binary":
            self.assertEqual(self.held.read_bytes(), self.source.read_bytes())
            self.assertEqual(json.loads(self.diag_artifact.read_bytes())["sha256"], sha(self.held))
        else:
            self.assertIsInstance(json.loads(self.held.read_bytes()), dict)

    def unchanged(self, index):
        self.fixture(index)
        row = RECORDS[index - 1]
        trees = [ast.parse((ROOT / row[key]).read_bytes()) for key in ("path", "original")]
        for tree in trees:
            tree.body.remove(next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "freeze"))
            branch = METHOD.diagnostic_branch(tree)
            if branch:
                branch.body = [ast.Pass()]
        self.assertEqual(ast.dump(trees[0]), ast.dump(trees[1]))
        direct = self.out / "ordinary-save.json"
        direct.write_bytes(SENTINEL)
        self.module.save(direct.name, {"general_save_unchanged": True})
        self.assertEqual(json.loads(direct.read_bytes()), {"general_save_unchanged": True})


def add(name, method, *args):
    def test(self):
        getattr(self, method)(*args)
    setattr(Preservation, "test_" + name, test)


for number in range(1, 13):
    for position in range(3 if number <= 3 else 2):
        for kind in ("file", "directory", "link-valid", "link-dangling"):
            for race in (False, True):
                add(f"{number}_freeze_{position}_{kind}_{race}", "collision", number, "freeze", position, kind, race)
    for label, method in (("positive", "freeze_positive"), ("unchanged", "unchanged")):
        add(f"{number}_{label}", method, number)
    add(f"{number}_freeze_repeat", "repeat", number, "freeze")
    add(f"{number}_freeze_descriptor", "descriptor", number, "artifact")
    for fault in ("copy", "hash", "collector", "compiler"):
        add(f"{number}_freeze_fault_{fault}", "fault_case", number, "freeze", fault)
    if number >= 3:
        for position in range(4):
            for kind in ("file", "directory", "link-valid", "link-dangling"):
                for race in (False, True):
                    add(f"{number}_diag_{position}_{kind}_{race}", "collision", number, "diagnostic", position, kind, race)
        for code in (0, 7):
            add(f"{number}_diag_positive_{code}", "diag_positive", number, code)
        add(f"{number}_diag_repeat", "repeat", number, "diagnostic")
        for target in ("binary", "diag-artifact"):
            add(f"{number}_diag_descriptor_{target}", "descriptor", number, target)
        for fault in ("copy", "hash", "startup", "timeout"):
            add(f"{number}_diag_fault_{fault}", "fault_case", number, "diagnostic", fault)

if __name__ == "__main__":
    unittest.main(verbosity=2)
