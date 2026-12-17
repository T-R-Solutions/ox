"""Observe standard loading and bytecode behaviour of the nominal launcher tests."""

import ast
import contextlib
import importlib.machinery
import importlib.util
import io
import os
import sys
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[5]
TEST = ROOT / "sdd/tasks/VARREDURA-20261204/r5/artifact-boundary/test_artifact_boundary.py"
ORIGINAL = Path(__file__).parent / "originals/test_artifact_boundary.py.txt"


def calls(path):
    return [node.func for node in ast.walk(ast.parse(path.read_bytes())) if isinstance(node, ast.Call)]


class LoaderContractTests(unittest.TestCase):
    def test_source_uses_standard_loader_without_manual_exec_compile(self):
        invoked = calls(TEST)
        self.assertFalse(any(isinstance(call, ast.Name) and call.id in {"exec", "compile"}
                             for call in invoked))
        self.assertTrue(any(isinstance(call, ast.Attribute) and call.attr == "SourceFileLoader"
                            for call in invoked))
        self.assertTrue(any(isinstance(call, ast.Attribute) and call.attr == "exec_module"
                            for call in invoked))

    def test_preserved_test_has_the_original_manual_execution(self):
        self.assertEqual({call.id for call in calls(ORIGINAL) if isinstance(call, ast.Name)
                          and call.id in {"exec", "compile"}}, {"exec", "compile"})

    def test_both_fixed_paths_preserve_92_cases_without_bytecode_writes(self):
        for original in (False, True):
            with self.subTest(original=original), mock.patch.dict(
                os.environ, {"OX_RUN_NATIVE_ORIGINAL": "1" if original else "0"}
            ):
                loader = importlib.machinery.SourceFileLoader("artifact_tests", str(TEST))
                spec = importlib.util.spec_from_loader(loader.name, loader)
                module = importlib.util.module_from_spec(spec)
                with mock.patch.object(sys, "dont_write_bytecode", True):
                    loader.exec_module(module)
                suite = unittest.defaultTestLoader.loadTestsFromModule(module)
                report = io.StringIO()
                with (
                    mock.patch.object(sys, "dont_write_bytecode", False),
                    mock.patch.object(importlib.machinery.SourceFileLoader, "set_data") as writes,
                    contextlib.redirect_stdout(io.StringIO()),
                ):
                    result = unittest.TextTestRunner(stream=report).run(suite)
                self.assertEqual(result.testsRun, 92, report.getvalue())
                self.assertEqual(len(result.failures), 44 if original else 0, report.getvalue())
                self.assertEqual(result.errors, [], report.getvalue())
                writes.assert_not_called()


if __name__ == "__main__":
    unittest.main(verbosity=2)
