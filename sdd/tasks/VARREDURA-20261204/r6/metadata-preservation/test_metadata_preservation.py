"""Exercise six replay entry points using private fixtures and simulated Cargo/d2."""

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
SOURCES = ROOT / "sdd/tasks/FECHAMENTO-F0-20261201/r4/verification"
VARIANTS = (5, 6, 8, 10, 11, 12)
LOCAL_TINY = (5, 11, 12)
REGISTRY = "registry+https://github.com/rust-lang/crates.io-index"
COMMAND = ["cargo", "metadata", "--format-version", "1", "--filter-platform",
           "x86_64-unknown-linux-gnu", "--locked", "--offline"]
SENTINEL = b"concurrent or prior evidence: preserve every byte\n"


def graph_from_fixture(path):
    """Independent small fixture oracle for features, dependency kinds and licenses."""
    metadata = json.loads(path.read_text())
    names = {item["id"]: (item["name"], item["version"]) for item in metadata["packages"]}
    graph = {}
    for node in metadata["resolve"]["nodes"]:
        edges = sorted((edge["name"], names[edge["pkg"]],
                        tuple(sorted((kind["kind"] or "normal", kind["target"] or "")
                                     for kind in edge["dep_kinds"]))) for edge in node["deps"])
        graph[names[node["id"]]] = {"features": sorted(node["features"]), "edges": edges}
    licenses = {names[item["id"]]: item["license"] for item in metadata["packages"]}
    return graph, licenses


class MetadataPreservationTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory(prefix="ox-metadata-preservation-", dir="/tmp")
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.events = []
        self.fault = None
        self.race = None
        self.raced = False
        self.handles = []
        self.peer = None
        self.child_saw_three_reservations = False

    def fixture(self, variant):
        self.variant = variant
        self.here = self.root / "verification"
        self.here.mkdir()
        self.app = self.root / "application"
        self.app.mkdir()
        self.lock = self.app / "Cargo.lock"
        self.lock.write_bytes(b"fixture lock bytes\n")
        self.lock_before = self.lock.read_bytes()
        tiny_path = f"/tmp/ox-f0-r4-candidate-D{variant}/tiny-skia-0.11.4/Cargo.toml"
        renderer_path = f"/tmp/ox-f0-r4-candidate-D{variant}/iced_tiny_skia-0.14.0/Cargo.toml"
        self.metadata = {
            "packages": [
                {"id": "tiny", "name": "tiny-skia", "version": "0.11.4",
                 "manifest_path": tiny_path, "source": None if variant in LOCAL_TINY else REGISTRY,
                 "license": "BSD-3-Clause"},
                {"id": "renderer", "name": "iced_tiny_skia", "version": "0.14.0",
                 "manifest_path": renderer_path, "source": None, "license": "MIT"},
            ],
            "resolve": {"nodes": [
                {"id": "tiny", "features": ["simd"], "deps": []},
                {"id": "renderer", "features": ["svg"], "deps": [
                    {"name": "tiny_skia", "pkg": "tiny", "dep_kinds": [{"kind": None, "target": None}]},
                ]},
            ]},
        }
        baseline = self.here.parent / "candidate/D2-metadata.log"
        baseline.parent.mkdir()
        baseline.write_text(json.dumps(self.metadata))
        self.destinations = [self.here / f"D{variant}-metadata-replay.raw.json",
                             self.here / f"D{variant}-metadata-replay.stderr",
                             self.here / f"D{variant}-metadata-independent.json"]
        d2 = types.ModuleType("d2")

        def graph(path):
            self.assertTrue(path.is_relative_to(self.root))
            self.events.append(("graph", path))
            return graph_from_fixture(path)

        d2.graph = mock.Mock(side_effect=graph)
        self.graph = d2.graph
        source = SOURCES / f"metadata_d{variant}.py"
        if os.environ.get("OX_METADATA_ORIGINAL") == "1":
            source = HERE / f"originals/metadata_d{variant}.py.txt"
        loader = importlib.machinery.SourceFileLoader(f"metadata_d{variant}_fixture", str(source))
        self.module = importlib.util.module_from_spec(importlib.util.spec_from_loader(loader.name, loader))
        with mock.patch.dict(sys.modules, {"d2": d2}), mock.patch.object(sys, "dont_write_bytecode", True):
            loader.exec_module(self.module)
        self.module.APP = self.app
        self.module.HERE = self.here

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

    def assert_peer_preserved(self, path, kind, target):
        if kind in ("file", "directory", "symlink-valid"):
            self.assertEqual(target.read_bytes(), SENTINEL)
        if kind.startswith("symlink"):
            self.assertTrue(path.is_symlink())
            self.assertEqual(path.readlink(), target)
        if kind == "symlink-dangling":
            self.assertFalse(target.exists())

    def fake_cargo(self, command, **kwargs):
        self.events.append(("child", command))
        self.assertEqual(command, COMMAND)
        self.assertEqual(kwargs["cwd"], self.app)
        self.assertEqual(kwargs["timeout"], 60)
        env = kwargs["env"]
        self.assertEqual(env["CARGO_HOME"], "/home/rodrigo/Projetos/ox/.cache/ox/cargo-home")
        self.assertEqual(env["CARGO_TARGET_DIR"], "/tmp/ox-f0-union-20261201-0ghmbk1h/application/target")
        self.assertNotIn("RUSTFLAGS", env)
        self.assertNotIn("RUSTC_WRAPPER", env)
        self.assertEqual(env["RUSTC_WORKSPACE_WRAPPER"], "fixture-retained")
        self.assertEqual(env["OX_METADATA_FIXTURE"], "retained")
        self.child_saw_three_reservations = all(path.is_file() for path in self.destinations)
        if self.fault == "replace-receipt":
            receipt = self.destinations[2]
            self.held = receipt.with_name(receipt.name + ".held-reservation")
            if receipt.exists():
                receipt.rename(self.held)
            receipt.write_bytes(SENTINEL)
        raw = b"{invalid fixture JSON\n" if self.fault == "json" else json.dumps(self.metadata).encode()
        kwargs["stdout"].write(raw)
        kwargs["stderr"].write(b"fixture child stderr\n")
        if self.fault == "timeout":
            raise subprocess.TimeoutExpired(command, 60)
        if self.fault == "lock":
            self.lock.write_bytes(b"changed fixture lock\n")
        return types.SimpleNamespace(returncode=17 if self.fault == "nonzero" else 0)

    @contextlib.contextmanager
    def controlled(self):
        real_open = Path.open
        real_read = Path.read_bytes

        def opening(path, mode="r", *args, **kwargs):
            if path in self.destinations and any(flag in mode for flag in "wx"):
                self.events.append(("open", path, mode))
                if self.race is not None and path == self.race[0] and not self.raced:
                    self.raced = True
                    # The real primitive simulates a peer arriving after preflight.
                    with mock.patch.object(Path, "open", real_open):
                        self.peer = self.create_peer(path, self.race[1])
                handle = real_open(path, mode, *args, **kwargs)
                self.handles.append(handle)
                return handle
            self.assertTrue(path.is_relative_to(self.root), str(path))
            return real_open(path, mode, *args, **kwargs)

        def reading(path):
            self.assertTrue(path.is_relative_to(self.root), str(path))
            if path == self.lock:
                self.events.append(("lock", path))
            return real_read(path)

        with (
            mock.patch.object(Path, "open", opening),
            mock.patch.object(Path, "read_bytes", reading),
            mock.patch("subprocess.run", side_effect=self.fake_cargo) as child,
            mock.patch("subprocess.Popen") as popen,
            mock.patch.dict(os.environ, {"RUSTFLAGS": "fixture-remove", "RUSTC_WRAPPER": "fixture-remove",
                                         "RUSTC_WORKSPACE_WRAPPER": "fixture-retained", "OX_METADATA_FIXTURE": "retained"}),
            contextlib.redirect_stdout(io.StringIO()),
        ):
            yield child
            popen.assert_not_called()
        self.assertTrue(all(handle.closed for handle in self.handles))

    def no_operational_effects(self, child):
        child.assert_not_called()
        self.graph.assert_not_called()
        self.assertFalse(any(event[0] == "lock" for event in self.events))

    def check_collision(self, variant, index, kind):
        self.fixture(variant)
        destination = self.destinations[index]
        target = self.create_peer(destination, kind)
        with self.controlled() as child:
            with self.assertRaises((FileExistsError, IsADirectoryError)):
                self.module.main()
            self.no_operational_effects(child)
        self.assert_peer_preserved(destination, kind, target)
        for other in self.destinations:
            if other != destination:
                self.assertFalse(other.exists())
        self.assertEqual(self.lock.read_bytes(), self.lock_before)

    def check_race(self, variant, index, kind):
        self.fixture(variant)
        destination = self.destinations[index]
        self.race = (destination, kind)
        with self.controlled() as child:
            with self.assertRaises((FileExistsError, IsADirectoryError)):
                self.module.main()
            self.no_operational_effects(child)
        self.assertTrue(self.raced)
        self.assert_peer_preserved(destination, kind, self.peer)
        for position, other in enumerate(self.destinations):
            if position < index:
                self.assertEqual(other.read_bytes(), b"")
            elif position > index:
                self.assertFalse(other.exists())

    def check_valid(self, variant):
        self.fixture(variant)
        with self.controlled() as child:
            self.module.main()
            child.assert_called_once()
        self.assertTrue(self.child_saw_three_reservations)
        self.assertEqual([event[0] for event in self.events[:4]], ["open", "open", "open", "lock"])
        self.assertEqual(json.loads(self.destinations[0].read_bytes()), self.metadata)
        self.assertEqual(self.destinations[1].read_bytes(), b"fixture child stderr\n")
        observation = json.loads(self.destinations[2].read_bytes())
        self.assertEqual(observation["status"], f"D{variant}_METADATA_REPLAYED")
        self.assertEqual(observation["command"], COMMAND)
        self.assertEqual(observation["cwd"], str(self.app))
        self.assertEqual(observation["active_linux_packages"], 2)
        self.assertTrue(observation["graph_edges_features_equal_D2"])
        self.assertTrue(observation["licenses_equal_D2"])
        self.assertTrue(observation["lock_pre_post_bytes_equal"])
        origin = "tiny_skia_path_active" if variant in LOCAL_TINY else "tiny_skia_original_registry_active"
        self.assertTrue(observation[origin])
        self.assertEqual(self.lock.read_bytes(), self.lock_before)

    def check_repeat(self, variant):
        self.fixture(variant)
        with self.controlled():
            self.module.main()
        original = [path.read_bytes() for path in self.destinations]
        self.events.clear()
        self.graph.reset_mock()
        with self.controlled() as child:
            with self.assertRaises(FileExistsError):
                self.module.main()
            self.no_operational_effects(child)
        self.assertEqual([path.read_bytes() for path in self.destinations], original)

    def check_fault(self, variant, fault):
        self.fixture(variant)
        self.fault = fault
        if fault == "features":
            self.metadata["resolve"]["nodes"][0]["features"].append("unexpected-feature")
        elif fault == "edges":
            self.metadata["resolve"]["nodes"][1]["deps"].clear()
        elif fault == "dep-kind":
            self.metadata["resolve"]["nodes"][1]["deps"][0]["dep_kinds"][0]["kind"] = "build"
        elif fault == "licenses":
            self.metadata["packages"][0]["license"] = "unexpected-license"
        elif fault == "tiny-origin":
            if variant in LOCAL_TINY:
                self.metadata["packages"][0]["manifest_path"] = "/wrong-source/tiny-skia/Cargo.toml"
            else:
                self.metadata["packages"][0]["source"] = "registry+https://invalid.example/index"
        elif fault == "renderer-origin":
            self.metadata["packages"][1]["manifest_path"] = "/wrong-source/renderer/Cargo.toml"
        elif fault == "tiny-version":
            self.metadata["packages"][0]["version"] = "0.11.5"
        elif fault == "renderer-version":
            self.metadata["packages"][1]["version"] = "0.14.1"
        expected = subprocess.TimeoutExpired if fault == "timeout" else (AssertionError, json.JSONDecodeError)
        with self.controlled() as child:
            with self.assertRaises(expected):
                self.module.main()
            child.assert_called_once()
        self.assertTrue(self.child_saw_three_reservations)
        self.assertTrue(self.destinations[0].read_bytes())
        self.assertEqual(self.destinations[1].read_bytes(), b"fixture child stderr\n")
        self.assertEqual(self.destinations[2].read_bytes(), b"")
        if fault != "lock":
            self.assertEqual(self.lock.read_bytes(), self.lock_before)
        if fault in ("nonzero", "timeout", "lock"):
            self.graph.assert_not_called()

    def check_descriptor(self, variant):
        self.fixture(variant)
        self.fault = "replace-receipt"
        with self.controlled() as child:
            self.module.main()
            child.assert_called_once()
        self.assertEqual(self.destinations[2].read_bytes(), SENTINEL)
        self.assertEqual(json.loads(self.held.read_bytes())["status"], f"D{variant}_METADATA_REPLAYED")

    def check_contract(self, variant):
        current = ast.parse((SOURCES / f"metadata_d{variant}.py").read_bytes())
        old = ast.parse((HERE / f"originals/metadata_d{variant}.py.txt").read_bytes())

        def assignments(tree, name):
            return [ast.unparse(node.value) for node in ast.walk(tree) if isinstance(node, ast.Assign)
                    and any(isinstance(target, ast.Name) and target.id == name for target in node.targets)]

        for field in ("APP", "command", "env", "observation"):
            self.assertEqual(assignments(current, field), assignments(old, field))
        def assertions(tree):
            return [ast.unparse(node.test) for node in ast.walk(tree) if isinstance(node, ast.If)
                    and any(isinstance(body, ast.Raise) and isinstance(body.exc, ast.Name)
                            and body.exc.id == "AssertionError" for body in node.body)]
        self.assertEqual(assertions(current), assertions(old))
        for field in ("update", "pop", "graph"):
            def calls(tree, field=field):
                return [ast.unparse(node) for node in ast.walk(tree) if isinstance(node, ast.Call)
                        and isinstance(node.func, ast.Attribute) and node.func.attr == field]
            self.assertEqual(calls(current), calls(old))
        self.assertNotIn("213", assignments(current, "observation")[0])


def make_test(method, *args):
    def test(self):
        getattr(self, method)(*args)
    return test


for _variant in VARIANTS:
    for _index in range(3):
        for _kind in ("file", "directory", "symlink-valid", "symlink-dangling"):
            for _method in ("collision", "race"):
                setattr(MetadataPreservationTests,
                        f"test_D{_variant}_{_method}_{_index}_{_kind.replace('-', '_')}",
                        make_test("check_" + _method, _variant, _index, _kind))
    for _method in ("valid", "repeat", "descriptor", "contract"):
        setattr(MetadataPreservationTests, f"test_D{_variant}_{_method}",
                make_test("check_" + _method, _variant))
    for _fault in ("nonzero", "timeout", "lock", "features", "edges", "dep-kind", "licenses",
                   "tiny-origin", "renderer-origin", "tiny-version", "renderer-version", "json"):
        setattr(MetadataPreservationTests, f"test_D{_variant}_{_fault.replace('-', '_')}",
                make_test("check_fault", _variant, _fault))


if __name__ == "__main__":
    unittest.main(verbosity=2)
