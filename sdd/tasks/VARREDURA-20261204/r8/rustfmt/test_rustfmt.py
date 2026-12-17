"""Current formatter pins and receipt preservation using private synthetic inputs."""

import ast
import contextlib
import hashlib
import importlib.machinery
import importlib.util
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
RECORDS = json.loads((HERE / "preservation.receipt.json").read_bytes())["sources"]
FORMATTER = "/home/rodrigo/.rustup/toolchains/1.99.1-x86_64-unknown-linux-gnu/bin/rustfmt"
PIN = "68cb47a2a38daa8ff2ec6d623a2374b0a165d77ec74f1f654216665018c04598"
TOOL = b"inert current formatter fixture; never executed\n"
SENTINEL = b"preserve prior or concurrent receipt\n"
ANCESTORS = (("/", 0, 0o755), ("/home", 0, 0o555), ("/home/rodrigo", 1000, 0o700),
             ("/home/rodrigo/.rustup", 1000, 0o755), ("/home/rodrigo/.rustup/toolchains", 1000, 0o755),
             ("/home/rodrigo/.rustup/toolchains/1.99.1-x86_64-unknown-linux-gnu", 1000, 0o755),
             ("/home/rodrigo/.rustup/toolchains/1.99.1-x86_64-unknown-linux-gnu/bin", 1000, 0o755))


class RustfmtTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory(prefix="ox-current-rustfmt-", dir="/tmp")
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.events = []
        self.handles = []
        self.override = None
        self.tool_bytes = TOOL
        self.fixture_pin = hashlib.sha256(TOOL).hexdigest()
        self.exit_code = 0
        self.startup_failure = False
        self.race = None
        self.raced = False
        self.replace_receipt = False

    def load(self, index):
        self.index = index
        record = RECORDS[index]
        source = ROOT / (record["original"] if os.environ.get("OX_FORMATTER_ORIGINAL") == "1" else record["path"])
        target = self.root / "source/sdd/tasks/F0/r3/candidate" / Path(record["path"]).name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(source.read_bytes())
        self.clone = self.root / "clone"
        (target.parent / "location.json").write_text(json.dumps({"root": str(self.clone)}))
        loader = importlib.machinery.SourceFileLoader("current_formatter_fixture", str(target))
        module = importlib.util.module_from_spec(importlib.util.spec_from_loader(loader.name, loader))
        self.import_reads = []
        read_text = Path.read_text

        def read(path, *args, **kwargs):
            if path.name == "location.json":
                self.import_reads.append(path)
            self.assertTrue(path.is_relative_to(self.root))
            return read_text(path, *args, **kwargs)

        with mock.patch.object(sys, "dont_write_bytecode", True), mock.patch.object(Path, "read_text", read):
            loader.exec_module(module)
        self.module = module
        self.module.ROOT = self.clone
        self.out = self.root / "outputs"
        self.out.mkdir()
        module.OUT = self.out
        self.receipt = self.out / "runtime-bindings.json"
        return module

    @contextlib.contextmanager
    def controlled(self):
        real_open = Path.open
        real_lstat = Path.lstat
        model = {name: (stat.S_IFDIR | mode, uid) for name, uid, mode in ANCESTORS}
        model[FORMATTER] = (stat.S_IFREG | 0o755, 1000)

        def lstat(path):
            if str(path) not in model:
                self.assertTrue(path.is_relative_to(self.root), str(path))
                return real_lstat(path)
            mode, uid = model[str(path)]
            if self.override is not None and str(path) == self.override[0]:
                field, value = self.override[1:]
                if field == "missing":
                    raise FileNotFoundError(path)
                if field == "mode":
                    mode = value
                elif field == "uid":
                    uid = value
            self.events.append(("lstat", str(path)))
            return os.stat_result((mode, 1, 1, 1, uid, 0, 1, 0, 0, 0))

        def opening(path, mode="r", *args, **kwargs):
            if str(path) == FORMATTER:
                self.assertEqual(mode, "rb")
                self.events.append(("hash", str(path)))
                stream = io.BytesIO(self.tool_bytes)
                self.handles.append(stream)
                return stream
            self.assertTrue(path.is_relative_to(self.root), str(path))
            if path == self.receipt and any(flag in mode for flag in "wx"):
                self.events.append(("reserve", path))
                if self.race is not None and not self.raced:
                    self.raced = True
                    with mock.patch.object(Path, "open", real_open):
                        self.peer = self.create_peer(self.race)
            elif "r" in mode:
                self.events.append(("read", path))
            handle = real_open(path, mode, *args, **kwargs)
            self.handles.append(handle)
            return handle

        def access(path, _mode):
            return not (self.override is not None and str(path) == self.override[0] and self.override[1] == "access")

        def formatter(argv, **kwargs):
            self.assertTrue(self.events)
            self.assertEqual(self.events[-1][0], "hash")
            self.events.append(("format", argv))
            self.assertEqual(argv[1:5], ["--edition", "2024", "--emit", "stdout"])
            self.assertTrue(kwargs["capture_output"])
            if self.index == 0:
                self.assertEqual(argv[5:], ["--config", "skip_children=true"])
                self.assertEqual(set(kwargs), {"input", "text", "capture_output", "cwd"})
                self.assertIsInstance(kwargs["input"], str)
                self.assertTrue(kwargs["text"])
                self.assertIn(kwargs["cwd"], [self.clone / variant / "application" for variant in "ABC"])
                self.assertTrue(kwargs["cwd"].is_dir())
                formats = {
                    "fn value(){ }\n": "fn value() { }\n",
                    "fn value() { }\n": "fn value() { }\n",
                    "fn second(){ }\n": "fn second() { }\n",
                    "fn second() { }\n": "fn second() { }\n",
                }
                stdout = formats[kwargs["input"]]
            else:
                self.assertEqual(argv[5:], [])
                self.assertEqual(set(kwargs), {"input", "capture_output", "check"})
                self.assertIsInstance(kwargs["input"], bytes)
                self.assertTrue(kwargs["check"])
                stdout = {b"fixture bytes": b"NORMALIZED FIXTURE\n",
                          b"fixture bytes\n": b"NORMALIZED FIXTURE\n"}[kwargs["input"]]
            if self.replace_receipt and not hasattr(self, "held"):
                self.held = self.receipt.with_name("held-runtime-bindings.json")
                if self.receipt.exists():
                    self.receipt.rename(self.held)
                self.receipt.write_bytes(SENTINEL)
            if self.startup_failure:
                raise OSError("formatter fixture startup error")
            if self.exit_code and kwargs.get("check"):
                raise subprocess.CalledProcessError(self.exit_code, argv, stdout, b"fixture stderr")
            return types.SimpleNamespace(returncode=self.exit_code, stdout=stdout, stderr="fixture stderr")

        self.printed = io.StringIO()
        with (
            mock.patch.object(Path, "lstat", lstat),
            mock.patch.object(Path, "open", opening),
            mock.patch("os.access", side_effect=access),
            mock.patch.object(self.module, "RUSTFMT_SHA256", self.fixture_pin, create=True),
            mock.patch("subprocess.run", side_effect=formatter) as process,
            mock.patch("subprocess.Popen") as popen,
            contextlib.redirect_stdout(self.printed),
        ):
            yield process
            popen.assert_not_called()
        self.assertTrue(all(stream.closed for stream in self.handles))

    def runtime_fixture(self, members=1):
        self.load(0)
        originals = {"src/window/compositor.rs": "fn value(){ }\n"}
        if members == 2:
            originals["src/lib.rs"] = "fn second(){ }\n"
        self.archive_bytes = b"synthetic archive fixture"
        self.module.ARCHIVE = self.root / "archive.crate"
        self.module.ARCHIVE.write_bytes(self.archive_bytes)
        (self.out / "location.json").write_text(json.dumps({"root": str(self.clone)}))
        (self.out / "union-compositor.diff").write_text("header\nheader\n")
        self.module.TASK = self.root / "task"
        manifest = {}
        for variant in "ABC":
            (self.clone / variant / "application").mkdir(parents=True, exist_ok=True)
            version = "0.14.1" if variant == "A" else "0.14.0"
            for relative, original in originals.items():
                current = self.clone / variant / ("iced_tiny_skia-" + version) / relative
                current.parent.mkdir(parents=True, exist_ok=True)
                current.write_text(original.replace("(){", "() {"))
                if variant == "A":
                    expected = self.root / "frozen/iced_tiny_skia-0.14.1" / relative
                    expected.parent.mkdir(parents=True, exist_ok=True)
                    expected.write_text(original)
                    manifest[str(expected)] = "fixture-only pin"
        manifest_path = self.module.TASK / "client/union-clone.json"
        manifest_path.parent.mkdir(parents=True)
        manifest_path.write_text(json.dumps({"source_inputs": manifest}))
        real_sha = self.module.sha
        self.module.sha = lambda data: ("fe0acf8b75a3bc914aff5f2329fdffc1b36eeaea29dda0e4bd232f1c62e9cc3d"
                                       if data == self.archive_bytes else real_sha(data))
        archive = mock.Mock()
        members_list = []
        for relative, text in originals.items():
            member = mock.Mock()
            member.name = "iced_tiny_skia-0.14.0/" + relative
            member.isfile.return_value = True
            member.fixture_bytes = text.encode()
            members_list.append(member)
        archive.getmembers.return_value = members_list
        archive.extractfile.side_effect = lambda member: io.BytesIO(member.fixture_bytes)
        self.archive_context = contextlib.nullcontext(archive)

    def create_peer(self, kind):
        if kind == "file":
            self.receipt.write_bytes(SENTINEL)
            return self.receipt
        if kind == "directory":
            self.receipt.mkdir()
            (self.receipt / "sentinel").write_bytes(SENTINEL)
            return self.receipt / "sentinel"
        target = self.root / "peer-receipt"
        if kind == "symlink-valid":
            target.write_bytes(SENTINEL)
        self.receipt.symlink_to(target)
        return target

    def assert_peer(self, kind, target):
        if kind in ("file", "directory", "symlink-valid"):
            self.assertEqual(target.read_bytes(), SENTINEL)
        if kind.startswith("symlink"):
            self.assertTrue(self.receipt.is_symlink())
            self.assertEqual(self.receipt.readlink(), target)
        if kind == "symlink-dangling":
            self.assertFalse(target.exists())

    def main(self):
        with mock.patch.object(self.module.tarfile, "open", return_value=self.archive_context):
            return self.module.main()

    def test_pinned_production_constants_and_identical_guards(self):
        definitions = []
        for index in range(2):
            self.load(index)
            self.assertEqual(getattr(self.module, "RUSTFMT", None), FORMATTER)
            self.assertEqual(getattr(self.module, "RUSTFMT_SHA256", None), PIN)
            record = RECORDS[index]
            tree = ast.parse((ROOT / record["path"]).read_bytes())
            guard = next(node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == "checked_rustfmt")
            definitions.append(ast.dump(guard))
            # Each load uses a separate output directory in the same test.
            self.out.rmdir()
            self.out = self.root / f"unused-{index}"
        self.assertEqual(definitions[0], definitions[1])

    def test_no_location_read_on_module_load(self):
        self.load(0)
        self.assertEqual(self.import_reads, [])

    def test_reobserve_bytes_contract_and_inherited_cwd_with_path_partitions(self):
        self.load(1)
        for env in ({"PATH": "/hostile"}, {"PATH": ""}, {}):
            with self.subTest(env=env), mock.patch.dict(os.environ, env, clear=True), self.controlled() as process:
                self.assertEqual(self.module.formatted(b"fixture bytes\n"), b"NORMALIZED FIXTURE\n")
                self.assertEqual(process.call_args.args[0][0], FORMATTER)
                self.assertNotIn("cwd", process.call_args.kwargs)
                self.assertNotIn("env", process.call_args.kwargs)

    def check_metadata(self, index, target, field, value):
        self.load(index)
        self.override = (target, field, value)
        with self.controlled() as process:
            self.assertTrue(callable(getattr(self.module, "checked_rustfmt", None)))
            with self.assertRaises(ValueError):
                self.module.checked_rustfmt(FORMATTER)
            process.assert_not_called()

    def check_hash(self, index, absent):
        self.load(index)
        if absent:
            self.fixture_pin = None
        else:
            self.tool_bytes = b"modified formatter fixture bytes\n"
        with self.controlled() as process:
            self.assertTrue(callable(getattr(self.module, "checked_rustfmt", None)))
            with self.assertRaises(ValueError):
                self.module.checked_rustfmt(FORMATTER)
            process.assert_not_called()

    def check_positive(self, index):
        self.load(index)
        with self.controlled() as process:
            self.assertTrue(callable(getattr(self.module, "checked_rustfmt", None)))
            self.assertIsNone(self.module.checked_rustfmt(FORMATTER))
            process.assert_not_called()

    def check_unlisted(self, index):
        self.load(index)
        self.assertTrue(callable(getattr(self.module, "checked_rustfmt", None)))
        for command in ("rustfmt", "/usr/bin/rustfmt", FORMATTER + "/../rustfmt", None):
            with self.subTest(command=command), mock.patch.object(Path, "lstat") as lstat:
                with self.assertRaises(ValueError):
                    self.module.checked_rustfmt(command)
                lstat.assert_not_called()

    def check_collision(self, kind, race=False):
        self.runtime_fixture()
        if race:
            self.race = kind
        else:
            self.peer = self.create_peer(kind)
        with self.controlled() as process:
            with self.assertRaises((FileExistsError, IsADirectoryError)):
                self.main()
            process.assert_not_called()
        self.assert_peer(kind, self.peer)
        self.assertFalse(any(event[0] == "read" for event in self.events))
        if race:
            self.assertTrue(self.raced)

    def check_main(self, members):
        self.runtime_fixture(members)
        with self.controlled() as process:
            self.main()
            self.assertEqual(process.call_count, members * 6)
            self.assertTrue(all(call.args[0][0] == FORMATTER for call in process.call_args_list))
        self.assertEqual(self.events[0][0], "reserve")
        receipt = json.loads(self.receipt.read_bytes())
        self.assertEqual(len(receipt["inputs"]), members * 3)
        self.assertIn(f"all {members * 3} runtime source prefixes", self.printed.getvalue())
        self.assertIn("current rustfmt successor", receipt["method"])
        self.assertIn("historical formatter identity is not established", receipt["method"])
        self.assertTrue(all(row["runtime_prefix_equal_after_rustfmt"] for row in receipt["inputs"]))

    def check_formatter_error(self, index, startup):
        if index == 0:
            self.runtime_fixture()
        else:
            self.load(index)
        self.startup_failure = startup
        self.exit_code = 19
        expected = OSError if startup else AssertionError if index == 0 else subprocess.CalledProcessError
        with self.controlled() as process:
            with self.assertRaises(expected):
                self.main() if index == 0 else self.module.formatted(b"fixture bytes")
            process.assert_called_once()
        if index == 0:
            self.assertTrue(self.receipt.is_file())
            self.assertEqual(self.receipt.read_bytes(), b"")

    def check_guard_blocks_format(self, index, bad_hash):
        self.runtime_fixture() if index == 0 else self.load(index)
        if bad_hash:
            self.tool_bytes = b"substituted current formatter fixture\n"
        else:
            self.override = (FORMATTER, "uid", 65534)
        with self.controlled() as process:
            with self.assertRaises(ValueError):
                self.main() if index == 0 else self.module.formatted(b"fixture bytes")
            process.assert_not_called()
        if index == 0:
            self.assertEqual(self.receipt.read_bytes(), b"")

    def test_other_algorithms_and_formatter_arguments_remain_unchanged(self):
        for record in RECORDS:
            with self.subTest(source=record["path"]):
                original = ast.parse((ROOT / record["original"]).read_bytes())
                current = ast.parse((ROOT / record["path"]).read_bytes())
                old_imports = {ast.unparse(node) for node in original.body if isinstance(node, (ast.Import, ast.ImportFrom))}
                old_method = next(node.value for node in ast.walk(original) if isinstance(node, ast.Constant)
                                  and isinstance(node.value, str) and node.value.startswith(("Reconstruct initial C", "Recomputed native diffs")))
                old_prefix = next((node for node in ast.walk(original) if isinstance(node, ast.FunctionDef)
                                   and node.name == "prefix"), None)
                if Path(record["path"]).name == "runtime_bindings.py":
                    old_root = next(node for node in original.body if isinstance(node, ast.Assign)
                                    and any(isinstance(target, ast.Name) and target.id == "ROOT" for target in node.targets))
                    current.body = [old_root if isinstance(node, ast.Assign)
                                    and any(isinstance(target, ast.Name) and target.id == "ROOT" for target in node.targets)
                                    else node for node in current.body]
                    main = next(node for node in current.body if isinstance(node, ast.FunctionDef) and node.name == "main")
                    old_main = next(node for node in original.body if isinstance(node, ast.FunctionDef) and node.name == "main")
                    self.assertEqual(len(main.body), 4)
                    self.assertIsInstance(main.body[0], ast.Global)
                    self.assertIsInstance(main.body[-1], ast.With)
                    self.assertIsInstance(main.body[-1].body[0], ast.Assign)
                    main.body = main.body[-1].body[1:]
                    main.body[-2].value.func = old_main.body[-2].value.func
                    main.body[-1] = old_main.body[-1]

                class Normalize(ast.NodeTransformer):
                    def __init__(self, imports, method, prefix):
                        self.imports = imports
                        self.method = method
                        self.prefix = prefix

                    def visit_Import(self, node):
                        return node if ast.unparse(node) in self.imports else None

                    def visit_Assign(self, node):
                        if any(isinstance(target, ast.Name) and (target.id in {
                            "RUSTFMT", "RUSTFMT_SHA256", "RUNTIME_SUFFIXES", "current_runtime", "expected_runtime"
                        } or target.id.startswith("_RUNTIME_")) for target in node.targets):
                            return None
                        return self.generic_visit(node)

                    def visit_FunctionDef(self, node):
                        return None if node.name in {"checked_rustfmt", "retained_runtime"} else self.generic_visit(node)

                    def visit_For(self, node):
                        node = self.generic_visit(node)
                        for position, statement in enumerate(node.body):
                            if self.prefix is not None and isinstance(statement, ast.Assign) and any(
                                isinstance(target, ast.Name) and target.id == "identical"
                                for target in statement.targets
                            ):
                                node.body.insert(position, self.prefix)
                                break
                        return node

                    def visit_Name(self, node):
                        if node.id in {"current_runtime", "expected_runtime"} and isinstance(node.ctx, ast.Load):
                            return ast.Call(func=ast.Name(id="prefix", ctx=ast.Load()),
                                            args=[ast.Name(id=node.id.removesuffix("_runtime"), ctx=ast.Load())], keywords=[])
                        return node

                    def visit_Call(self, node):
                        node = self.generic_visit(node)
                        if isinstance(node.func, ast.Attribute) and node.func.attr == "decode" and isinstance(
                            node.func.value, ast.Call
                        ) and isinstance(node.func.value.func, ast.Attribute) and node.func.value.func.attr == "read_bytes":
                            return ast.Call(func=ast.Attribute(value=node.func.value.func.value,
                                                              attr="read_text", ctx=ast.Load()), args=[], keywords=[])
                        return node

                    def visit_Expr(self, node):
                        if isinstance(node.value, ast.Call) and isinstance(node.value.func, ast.Name) and node.value.func.id == "checked_rustfmt":
                            return None
                        return self.generic_visit(node)

                    def visit_Constant(self, node):
                        if node.value == FORMATTER:
                            node.value = "rustfmt"
                        elif isinstance(node.value, str) and node.value.startswith(("Reconstruct initial C", "Recomputed native diffs")):
                            node.value = self.method
                        return node

                self.assertEqual(ast.dump(Normalize(old_imports, old_method, old_prefix).visit(current)), ast.dump(original))

    def test_reserved_receipt_survives_replacement(self):
        self.runtime_fixture()
        self.replace_receipt = True
        with self.controlled():
            self.main()
        self.assertEqual(self.receipt.read_bytes(), SENTINEL)
        self.assertEqual(len(json.loads(self.held.read_bytes())["inputs"]), 3)

    def test_repeat_stops_before_reads_or_formats(self):
        self.runtime_fixture()
        with self.controlled():
            self.main()
        previous = self.receipt.read_bytes()
        self.events.clear()
        with self.controlled() as process:
            with self.assertRaises(FileExistsError):
                self.main()
            process.assert_not_called()
        self.assertEqual(self.events, [])
        self.assertEqual(self.receipt.read_bytes(), previous)


def make_test(method, *args):
    def test(self):
        getattr(self, method)(*args)
    return test


metadata_cases = [(FORMATTER, "missing", None), (FORMATTER, "uid", 0), (FORMATTER, "uid", 65534),
                  (FORMATTER, "access", False), (FORMATTER, "mode", stat.S_IFREG | 0o644)]
metadata_cases += [(FORMATTER, "mode", stat.S_IFREG | mode) for mode in (0o775, 0o757, 0o4755, 0o2755)]
metadata_cases += [(FORMATTER, "mode", kind | 0o755) for kind in (stat.S_IFDIR, stat.S_IFIFO, stat.S_IFLNK)]
for _path, _uid, _mode in ANCESTORS:
    metadata_cases += [(_path, "missing", None), (_path, "uid", 65534), (_path, "uid", 1000 if _uid == 0 else 0),
                       (_path, "access", False)]
    metadata_cases += [(_path, "mode", stat.S_IFDIR | mode) for mode in (0o775, 0o757, 0o4755, 0o2755, 0o600)]
    metadata_cases += [(_path, "mode", kind | 0o755) for kind in (stat.S_IFREG, stat.S_IFLNK)]
for _index in range(2):
    for _case, (_target, _field, _value) in enumerate(metadata_cases):
        setattr(RustfmtTests, f"test_metadata_{_index}_{_case:02d}", make_test("check_metadata", _index, _target, _field, _value))
    for _absent in (False, True):
        setattr(RustfmtTests, f"test_hash_{_index}_{_absent}", make_test("check_hash", _index, _absent))
    for _method in ("positive", "unlisted"):
        setattr(RustfmtTests, f"test_{_method}_{_index}", make_test("check_" + _method, _index))
    for _startup in (False, True):
        setattr(RustfmtTests, f"test_formatter_error_{_index}_{_startup}", make_test("check_formatter_error", _index, _startup))
    for _bad_hash in (False, True):
        setattr(RustfmtTests, f"test_guard_blocks_format_{_index}_{_bad_hash}", make_test("check_guard_blocks_format", _index, _bad_hash))
for _kind in ("file", "directory", "symlink-valid", "symlink-dangling"):
    for _race in (False, True):
        setattr(RustfmtTests, f"test_collision_{_kind.replace('-', '_')}_{_race}", make_test("check_collision", _kind, _race))
for _members in (1, 2):
    setattr(RustfmtTests, f"test_main_{_members}", make_test("check_main", _members))


if __name__ == "__main__":
    unittest.main(verbosity=2)
