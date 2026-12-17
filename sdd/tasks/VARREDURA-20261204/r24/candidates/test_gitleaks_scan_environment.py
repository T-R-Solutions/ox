"""Focused scan boundary contract; scanner execution and nominal source I/O mocked."""

import json
import os
import subprocess
import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[5] / "scripts/tests"))
from support import environment

REPO = Path(__file__).resolve().parents[5]
sys.dont_write_bytecode = True

CANONICAL = REPO / "scripts/tests/test_gitleaks_manifest_exceptions.py"
CANDIDATE = Path(__file__).with_name("test_gitleaks_manifest_exceptions.py")
SUBJECT = CANONICAL if "--original" in sys.argv else CANDIDATE
sys.argv = [arg for arg in sys.argv if arg != "--original"]


def load_subject():
    # Compile candidate bytes with the canonical filename: ROOT and default
    # parameters retain their production identities without reading policy/data.
    namespace = {"__file__": str(CANONICAL), "__name__": "gitleaks_boundary_subject"}
    exec(compile(SUBJECT.read_bytes(), str(CANONICAL), "exec"), namespace)
    return namespace


SCAN = load_subject()


class ScanEnvironmentTests(unittest.TestCase):
    def invoke(self, code=0, stdout="[]", stderr="", error=None, environ=None):
        result = subprocess.CompletedProcess([], code, stdout, stderr)
        contamination = {"GITLEAKS_CONFIG": "/synthetic/untrusted.toml",
                         "GITLEAKS_ENABLE_RULE_ID": "fake", "BANDIT_CONFIG": "fake",
                         "GIT_CONFIG_COUNT": "8", "GIT_DIR": "/synthetic/git",
                         "PYTHONPATH": "/synthetic/python", "OX_UNDECLARED": "fake",
                         "HOME": "/tmp/synthetic-home", "TMPDIR": "/tmp"}
        if environ is not None:
            contamination = environ
        with mock.patch.dict(os.environ, contamination, clear=True):
            expected_environment = {
                "PATH": "/usr/bin:/bin", "LANG": "C.UTF-8", "LC_ALL": "C.UTF-8",
                "PYTHONDONTWRITEBYTECODE": "1", "GIT_CONFIG_NOSYSTEM": "1",
                "GIT_CONFIG_GLOBAL": "/dev/null", "GIT_CONFIG_SYSTEM": "/dev/null",
                "GIT_CONFIG_COUNT": "0", "GIT_TERMINAL_PROMPT": "0",
            }
            expected_environment.update({key: contamination[key] for key in ("HOME", "TMPDIR")
                                         if key in contamination})
            self.assertEqual(environment(), expected_environment)
            with mock.patch.object(subprocess, "run", return_value=result, side_effect=error) as run:
                observed = SCAN["scan"](["synthetic line"])
            args, kwargs = run.call_args
        self.assertIn("env", kwargs, "scanner environment must be selected explicitly")
        self.assertEqual(kwargs["env"], expected_environment)
        self.assertEqual(set(kwargs), {"cwd", "text", "capture_output", "timeout", "check", "env"})
        directory = kwargs["cwd"]
        self.assertEqual(args[0], [str(SCAN["SCANNER"]), "dir", "--config", str(SCAN["POLICY"]),
                                  "--no-banner", "--no-color", "--redact", "--ignore-gitleaks-allow",
                                  "--gitleaks-ignore-path", str(directory / "no-ignore-file"),
                                  "--report-format", "json", "--report-path", "-", "."])
        self.assertEqual(kwargs["timeout"], 30)
        self.assertIs(kwargs["text"], True)
        self.assertIs(kwargs["capture_output"], True)
        self.assertIs(kwargs["check"], False)
        self.assertFalse(directory.exists(), "temporary fixture must be cleaned")
        return observed

    def test_contaminated_environment_is_selected_and_success_contract_retained(self):
        self.assertEqual(self.invoke(), (0, []))

    def test_finding_exit_and_json_are_retained(self):
        finding = [{"RuleID": "synthetic-rule"}]
        self.assertEqual(self.invoke(1, json.dumps(finding)), (1, finding))

    def test_defaults_without_home_or_tmpdir(self):
        self.assertEqual(self.invoke(environ={"GITLEAKS_CONFIG": "fake"}), (0, []))

    def test_other_exit_preserves_diagnostic_error(self):
        with self.assertRaisesRegex(AssertionError, r"Scanner failed \(2\): synthetic stderr"):
            self.invoke(2, "[]", "synthetic stderr")

    def test_invalid_json_propagates(self):
        with self.assertRaises(json.JSONDecodeError):
            self.invoke(stdout="synthetic invalid json")

    def test_timeout_and_process_exception_propagate(self):
        for error in (subprocess.TimeoutExpired(["synthetic"], 30), OSError("synthetic spawn error")):
            with self.subTest(error=type(error).__name__), self.assertRaises(type(error)):
                self.invoke(error=error)


if __name__ == "__main__":
    unittest.main(verbosity=2)
