"""Validate r10 observation names; only owned fixtures and mocked children are used."""

import contextlib
import hashlib
import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from enum import Enum
from pathlib import Path
from unittest import mock

HERE = Path(__file__).resolve().parent
ROOT = Path(__file__).resolve().parents[5]
CANONICAL = ROOT / "sdd/tasks/VARREDURA-20261204/r10/init-propagation/run_checks.py"
CANDIDATE = HERE / "run_checks_r10.py"
PREIMAGE = HERE / "run_checks_r10.original.py.txt"
ORIGINAL_MODE = "--original" in sys.argv
RECORD = "--record" in sys.argv
sys.argv = [arg for arg in sys.argv if arg not in {"--original", "--record"}]
SUBJECT = PREIMAGE if ORIGINAL_MODE else CANDIDATE
SUFFIXES = (".stdout", ".stderr", ".json")
SENTINEL = b"synthetic prior observation\n"


class CaptureNamesTests(unittest.TestCase):
    def load_subject(self, base, subject=None):
        path = SUBJECT if subject is None else subject
        namespace = {"__file__": str(CANONICAL), "__name__": "synthetic_capture_subject"}
        exec(compile(path.read_bytes(), str(CANONICAL), "exec"), namespace)
        namespace.update(HERE=base / "observations", ROOT=base / "root", RUNTIME=base / "runtime")
        namespace["HERE"].mkdir()
        namespace["ROOT"].mkdir()
        return namespace

    def child(self, code=0):
        def run(argv, **kwargs):
            kwargs["stdout"].write(b"synthetic stdout\n")
            kwargs["stderr"].write(b"synthetic stderr\n")
            return subprocess.CompletedProcess(argv, code)
        return run

    def test_candidate_has_only_the_name_guard_and_exact_preimage(self):
        original = CANONICAL.read_bytes()
        self.assertEqual(hashlib.sha256(original).hexdigest(),
                         "4c927faec5a2e84de2fe4b1a70c4b22a6029d68d4aff0738f0638804d18496cf")
        self.assertEqual(PREIMAGE.read_bytes(), original)
        needle = b"def capture(name, command, env=None):\n"
        guard = (b"    if type(name) is not str or not re.fullmatch('[a-z0-9-]+', name):\n"
                 b"        raise ValueError('Invalid observation name')\n")
        self.assertEqual(original.count(needle), 1)
        self.assertEqual(CANDIDATE.read_bytes(), original.replace(needle, needle + guard))

    def test_original_creates_three_outputs_outside_here_only_in_owned_temp(self):
        with tempfile.TemporaryDirectory(prefix="ox-r10-original-name-") as temporary:
            base = Path(temporary)
            namespace = self.load_subject(base, PREIMAGE)
            text = io.StringIO()
            with mock.patch.object(subprocess, "run", side_effect=self.child()) as run:
                with contextlib.redirect_stdout(text):
                    self.assertIsNone(namespace["capture"]("../outside", ["synthetic-command"]))
                run.assert_called_once()
            self.assertEqual(list(namespace["HERE"].iterdir()), [])
            self.assertEqual((base / "outside.stdout").read_bytes(), b"synthetic stdout\n")
            self.assertEqual((base / "outside.stderr").read_bytes(), b"synthetic stderr\n")
            self.assertEqual(json.loads((base / "outside.json").read_bytes()),
                             {"argv": ["synthetic-command"], "exit": 0})

    def test_invalid_names_are_refused_before_output_consultation_or_child(self):
        invalid = ("", "..", "../outside", "/synthetic-absolute", "a/b", "a\\b", "a b",
                   "a\tb", "a\nb", "UPPER", "a_b", "a.b", None, 1, b"bytes", Path("name"), [])
        with tempfile.TemporaryDirectory(prefix="ox-r10-invalid-names-") as temporary:
            namespace = self.load_subject(Path(temporary))
            for name in invalid:
                with self.subTest(name=name), mock.patch.object(
                        Path, "lstat", side_effect=AssertionError("unexpected output ancestor lookup")) as lstat:
                    with mock.patch.object(os.path, "lexists", side_effect=AssertionError("unexpected output lookup")) as exists:
                        with mock.patch.object(Path, "open", side_effect=AssertionError("unexpected output open")) as opened:
                            with mock.patch.object(subprocess, "run") as run:
                                with self.assertRaisesRegex(ValueError, "Invalid observation name"):
                                    namespace["capture"](name, ["synthetic-command"])
                                lstat.assert_not_called()
                                exists.assert_not_called()
                                opened.assert_not_called()
                                run.assert_not_called()
            self.assertEqual(list(namespace["HERE"].iterdir()), [])

    def test_string_subclasses_are_refused_without_parser_operators_or_io(self):
        class PlainName(str):
            pass

        class EnumName(str, Enum):
            ATTEMPT = "attempt"

        hooks = []

        class InstrumentedName(str):
            def __add__(self, other):
                hooks.append("add")
                raise AssertionError("Unexpected string operator")

            def __radd__(self, other):
                hooks.append("radd")
                raise AssertionError("Unexpected string operator")

            def __fspath__(self):
                hooks.append("fspath")
                raise AssertionError("Unexpected path conversion")

        names = (PlainName("attempt"), EnumName.ATTEMPT, InstrumentedName("attempt"))
        with tempfile.TemporaryDirectory(prefix="ox-r10-name-subclasses-") as temporary:
            namespace = self.load_subject(Path(temporary))
            for index, name in enumerate(names):
                with self.subTest(case=index), mock.patch.object(
                        namespace["re"], "fullmatch", side_effect=AssertionError("Unexpected name parser")) as parser:
                    with mock.patch.object(Path, "lstat", side_effect=AssertionError("Unexpected ancestor lookup")) as lstat:
                        with mock.patch.object(os.path, "lexists", side_effect=AssertionError("Unexpected output lookup")) as exists:
                            with mock.patch.object(Path, "open", side_effect=AssertionError("Unexpected output open")) as opened:
                                with mock.patch.object(subprocess, "run", side_effect=AssertionError("Unexpected child")) as run:
                                    with self.assertRaisesRegex(ValueError, "Invalid observation name"):
                                        namespace["capture"](name, ["synthetic-command"])
                                    parser.assert_not_called()
                                    lstat.assert_not_called()
                                    exists.assert_not_called()
                                    opened.assert_not_called()
                                    run.assert_not_called()
            self.assertEqual(hooks, [])
            self.assertEqual(list(namespace["HERE"].iterdir()), [])

    def test_valid_names_preserve_argv_cwd_env_bytes_receipt_printing_and_return(self):
        for name, code, settings in (("attempt-01", 0, None), ("a--b", 1, {"SYNTHETIC": "explicit"}),
                                      ("0", 2, {}), ("-", 0, None)):
            with self.subTest(name=name), tempfile.TemporaryDirectory(prefix="ox-r10-valid-name-") as temporary:
                namespace = self.load_subject(Path(temporary))
                command = ["synthetic-command", "argument with spaces", ";literal"]
                printed = io.StringIO()
                with mock.patch.object(subprocess, "run", side_effect=self.child(code)) as run:
                    with contextlib.redirect_stdout(printed):
                        observed = namespace["capture"](name, command, settings)
                    run.assert_called_once()
                    call = run.call_args
                    self.assertIs(call.args[0], command)
                    self.assertEqual(set(call.kwargs), {"cwd", "env", "stdout", "stderr", "check"})
                    self.assertEqual(call.kwargs["cwd"], namespace["ROOT"])
                    self.assertIs(call.kwargs["env"], settings)
                    self.assertIs(call.kwargs["check"], False)
                    self.assertTrue(call.kwargs["stdout"].closed)
                    self.assertTrue(call.kwargs["stderr"].closed)
                self.assertIsNone(observed)  # Existing return semantics, including nonzero child exits.
                self.assertEqual((namespace["HERE"] / (name + ".stdout")).read_bytes(), b"synthetic stdout\n")
                self.assertEqual((namespace["HERE"] / (name + ".stderr")).read_bytes(), b"synthetic stderr\n")
                self.assertEqual(json.loads((namespace["HERE"] / (name + ".json")).read_bytes()),
                                 {"argv": command, "exit": code})
                self.assertEqual(printed.getvalue(),
                                 f"{name} {code}\nsynthetic stdout\n\nsynthetic stderr\n\n")

    def test_existing_outputs_remain_intact_before_any_child(self):
        for suffix in SUFFIXES:
            for kind in ("file", "directory", "symlink"):
                with self.subTest(suffix=suffix, kind=kind), tempfile.TemporaryDirectory(
                        prefix="ox-r10-existing-output-") as temporary:
                    base = Path(temporary)
                    namespace = self.load_subject(base)
                    target = namespace["HERE"] / ("attempt" + suffix)
                    outside = base / "sentinel.txt"
                    outside.write_bytes(SENTINEL)
                    if kind == "file":
                        target.write_bytes(SENTINEL)
                    elif kind == "directory":
                        target.mkdir()
                    else:
                        target.symlink_to(outside)
                    with mock.patch.object(subprocess, "run") as run:
                        with self.assertRaises(FileExistsError):
                            namespace["capture"]("attempt", ["synthetic-command"])
                        run.assert_not_called()
                    self.assertEqual(outside.read_bytes(), SENTINEL)
                    self.assertEqual(set(path.name for path in namespace["HERE"].iterdir()), {target.name})
                    if kind == "file":
                        self.assertEqual(target.read_bytes(), SENTINEL)
                    elif kind == "directory":
                        self.assertEqual(list(target.iterdir()), [])
                    else:
                        self.assertTrue(target.is_symlink())


def main():
    inputs = (CANONICAL, CANDIDATE, PREIMAGE, Path(__file__))
    before = {str(path.relative_to(ROOT)): hashlib.sha256(path.read_bytes()).hexdigest() for path in inputs}
    stream = io.StringIO()
    result = unittest.TextTestRunner(verbosity=2, stream=stream).run(
        unittest.TestLoader().loadTestsFromTestCase(CaptureNamesTests))
    after = {str(path.relative_to(ROOT)): hashlib.sha256(path.read_bytes()).hexdigest() for path in inputs}
    if RECORD:
        collection = HERE / "capture-r10-names-01"
        if not collection.exists():
            collection.mkdir()
        if collection.is_symlink() or not collection.is_dir():
            raise ValueError("Observation collection must be an ordinary directory")
        destination = collection / ("original" if ORIGINAL_MODE else "candidate")
        destination.mkdir()
        data = stream.getvalue().encode()
        with (destination / "stderr.log").open("xb") as output:
            output.write(data)
        with (destination / "execution.json").open("x") as output:
            json.dump({"inputs_before": before, "inputs_after": after, "inputs_unchanged": before == after,
                       "tests": result.testsRun, "failures": len(result.failures), "errors": len(result.errors),
                       "success": result.wasSuccessful(), "stderr_sha256": hashlib.sha256(data).hexdigest(),
                       "subject": str(SUBJECT), "limits": ["All child execution mocked and outputs restricted to owned temporary bases.",
                           "Original escape demonstration creates only synthetic outputs beside a disposable HERE fixture.",
                           "No scanner, tools.json, historical test, main entrypoint or global runner executed.",
                           "Only name validation changed; environment, timeout, return and CLI exit semantics remain unresolved."]}, output, indent=2)
            output.write("\n")
    else:
        sys.stderr.write(stream.getvalue())
    print(json.dumps({"tests": result.testsRun, "failures": len(result.failures), "errors": len(result.errors),
                      "success": result.wasSuccessful(), "inputs_unchanged": before == after}))
    return int(not result.wasSuccessful() or before != after)


if __name__ == "__main__":
    raise SystemExit(main())
