"""Explicit public fixture classes only; never discover repository tests."""

import contextlib
import importlib.util
import io
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

REPO = Path(__file__).resolve().parents[5]
sys.dont_write_bytecode = True
# Do this before governance_support captures GIT_ENV. No inherited GIT_* survives.
os.environ.clear()
os.environ.update(PATH="/usr/bin:/bin", LANG="C.UTF-8", LC_ALL="C.UTF-8",
                  HOME="/tmp", TMPDIR="/tmp", PYTHONDONTWRITEBYTECODE="1",
                  GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL="/dev/null",
                  GIT_CONFIG_SYSTEM="/dev/null", GIT_CONFIG_COUNT="0",
                  GIT_TERMINAL_PROMPT="0", GIT_CEILING_DIRECTORIES="/tmp",
                  GIT_DISCOVERY_ACROSS_FILESYSTEM="0")


def load():
    path = REPO / "tools/governance/tests/test_check_ox.py"
    spec = importlib.util.spec_from_file_location("public_ox_fixtures", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


PUBLIC = load()
OX = PUBLIC.OX
ORIGINAL_FILES = OX.governance_files


def fixture_files(root):
    root = Path(root).resolve()
    if root == REPO or not root.is_relative_to(Path(tempfile.gettempdir())):
        raise AssertionError("governance_files must receive a disposable /tmp root")
    return ORIGINAL_FILES(root)


class MainContractTests(unittest.TestCase):
    def observe(self, result=None, error=None):
        with tempfile.TemporaryDirectory(prefix="ox-public-main-") as temporary:
            output = io.StringIO()
            with mock.patch.object(OX, "check", return_value=result, side_effect=error) as check:
                with contextlib.redirect_stdout(output):
                    code = OX.main(["--root", temporary])
                check.assert_called_once_with(Path(temporary).resolve())
            return code, output.getvalue()

    def test_success_has_exit_zero_and_explicit_product_limit(self):
        code, output = self.observe([])
        self.assertEqual(code, 0)
        self.assertTrue(output.startswith("PASS: SDD,"))
        self.assertIn("No product acceptance.", output)

    def test_each_failure_category_is_preserved_with_exit_one(self):
        errors = ["SDD: synthetic structure violation", "Duplicate local normative ID: POL-01",
                  "Mapped skill not installed: alpha", "Broken/escaping link: docs/a.md: gone.md",
                  "External document content: docs/a.md: synthetic-study.md"]
        code, output = self.observe(errors)
        self.assertEqual(code, 1)
        self.assertEqual(output.splitlines(), ["FAIL: " + error for error in errors])

    def test_handled_configuration_read_and_encoding_errors_exit_two(self):
        errors = [OSError("synthetic read error"), ValueError("synthetic configuration error"),
                  KeyError("synthetic missing key"), TypeError("synthetic type error"),
                  UnicodeDecodeError("utf-8", b"\xff", 0, 1, "synthetic encoding error")]
        for error in errors:
            with self.subTest(error=type(error).__name__):
                code, output = self.observe(error=error)
                self.assertEqual(code, 2)
                self.assertTrue(output.startswith("FAIL: "))

    def test_unhandled_exception_is_not_transformed_to_success(self):
        with self.assertRaisesRegex(RuntimeError, "synthetic unexpected error"):
            self.observe(error=RuntimeError("synthetic unexpected error"))


if __name__ == "__main__":
    names = ("SkillMapTests", "NormativeIdTests", "LinkTests", "LinkOriginTests",
             "LinkReferenceTests", "ExternalContentTests")
    suite = unittest.TestSuite()
    loader = unittest.TestLoader()
    for name in names:
        suite.addTests(loader.loadTestsFromTestCase(getattr(PUBLIC, name)))
    suite.addTests(loader.loadTestsFromTestCase(MainContractTests))
    with mock.patch.object(OX, "governance_files", side_effect=fixture_files):
        result = unittest.TextTestRunner(verbosity=2).run(suite)
    raise SystemExit(not result.wasSuccessful())
