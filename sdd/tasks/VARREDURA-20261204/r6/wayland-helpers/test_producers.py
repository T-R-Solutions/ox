"""Exercise F0 emission with disposable files; inspect D14's top-level producer."""

import ast
import hashlib
import importlib.machinery
import importlib.util
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[5]
HERE = Path(__file__).parent
F0 = ROOT / "sdd/tasks/FECHAMENTO-F0-20261201/r3/candidate/build.py"
D14 = ROOT / "sdd/tasks/INTEGRACAO-D14-20261202/implementation/oxd14-instrument.py"
if os.environ.get("OX_PRODUCER_ORIGINAL") == "1":
    F0 = HERE / "originals/build.py.txt"
    D14 = HERE / "originals/oxd14-instrument.py.txt"
NAMES = ("local-task", "task-oracle", "held-task-oracle")


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


class ProducerTests(unittest.TestCase):
    def test_f0_build_emits_bound_helpers_without_running_cargo(self):
        with tempfile.TemporaryDirectory(prefix="ox-helper-producer-") as temporary:
            root = Path(temporary)
            loader = importlib.machinery.SourceFileLoader("candidate_producer", str(F0))
            module = importlib.util.module_from_spec(importlib.util.spec_from_loader(loader.name, loader))
            real_read = Path.read_text

            def location(path, *args, **kwargs):
                if path.name == "location.json":
                    return json.dumps({"root": str(root)})
                return real_read(path, *args, **kwargs)

            with mock.patch.object(Path, "read_text", location), mock.patch.object(sys, "dont_write_bytecode", True):
                loader.exec_module(module)
            module.ROOT = root
            module.OUT = root / "records"
            module.OUT.mkdir()
            module.TARGET = root / "target"
            (module.TARGET / "debug").mkdir(parents=True)
            module.TASK = root / "task"
            (module.TASK / "client").mkdir(parents=True)
            app = root / "A/application"
            app.mkdir(parents=True)
            (app / "Cargo.lock").write_text("fixture lock\n")
            desktop_source = app / "crates/ox-app/tests/desktop.rs"
            desktop_source.parent.mkdir(parents=True)
            desktop_source.write_text("// fixture native source\n")
            for name in ("ox", *NAMES, "local-agent", "local-oracle", "local-plugin"):
                path = module.TARGET / "debug" / name
                path.write_text(name + ": never executed\n")
                path.chmod(0o700)
            native = root / "native-test"
            native.write_text("native test fixture, never executed\n")
            old_test = root / "old-test"
            old_test.write_text("old collector fixture, never executed\n")
            (module.TASK / "client/x11-union-artifact.json").write_text(json.dumps({
                "test_binary": str(old_test), "test_binary_sha256": digest(old_test),
            }))

            def run(_variant, label, _args, required=True):
                if label == "native-compile":
                    (module.OUT / "A-native-compile.log").write_text(json.dumps({
                        "reason": "compiler-artifact", "executable": str(native),
                        "target": {"name": "desktop"},
                    }) + "\n")
                return 0

            with (
                mock.patch.object(module, "run", run),
                mock.patch.object(module, "instrument_native"),
                mock.patch("subprocess.run") as process,
            ):
                module.build("A")
                process.assert_not_called()
            artifact = json.loads((module.OUT / "A-artifact.json").read_bytes())
            self.assertEqual(artifact.get("wayland_helpers"), {
                name: {"path": str(root / "A/frozen" / name),
                       "sha256": digest(root / "A/frozen" / name)} for name in NAMES
            })
            self.assertEqual(len(artifact["binary_sha256"]), 7)

    def test_d14_binds_normal_helpers_after_existing_binary_hash_loop(self):
        # This producer executes builds at top level. Inspect the exact data-flow
        # subtree instead of executing historical orchestration in this checkout.
        tree = ast.parse(D14.read_bytes())
        matches = [node for node in tree.body if isinstance(node, ast.Assign)
                   and any(isinstance(target, ast.Subscript)
                           and isinstance(target.value, ast.Name) and target.value.id == "artifact"
                           and isinstance(target.slice, ast.Constant)
                           and target.slice.value == "wayland_helpers" for target in node.targets)]
        self.assertEqual(len(matches), 1)
        binding = matches[0]
        self.assertIsInstance(binding.value, ast.DictComp)
        self.assertEqual(ast.literal_eval(binding.value.generators[0].iter), NAMES)
        self.assertEqual(ast.unparse(binding.value.key), "name")
        self.assertEqual([ast.literal_eval(key) for key in binding.value.value.keys], ["path", "sha256"])
        self.assertEqual([ast.unparse(value) for value in binding.value.value.values],
                         ["str(FROZEN / 'normal' / name)", "sha(FROZEN / 'normal' / name)"])
        prior = [node for node in tree.body if isinstance(node, ast.For) and node.lineno < binding.lineno]
        self.assertTrue(any("artifact.items()" in ast.unparse(node.iter) for node in prior))
        writes = [node for node in tree.body if isinstance(node, ast.Expr) and isinstance(node.value, ast.Call)
                  and "artifact.json" in ast.unparse(node.value)]
        self.assertTrue(writes)
        self.assertTrue(all(node.lineno > binding.lineno for node in writes))


if __name__ == "__main__":
    unittest.main(verbosity=2)
