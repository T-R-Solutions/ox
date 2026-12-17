"""Receipt scan subprocess contract; no occurrence corpus or scanner is consumed."""

import hashlib
import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from contextlib import nullcontext
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[5] / "scripts/tests"))
from support import environment

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = Path(__file__).resolve().parents[5]

CANONICAL = ROOT / "sdd/tasks/VARREDURA-20261204/r6/gitleaks/test_receipt_exceptions.py"
CANDIDATE = HERE / "test_receipt_exceptions.py"
RECORDING_V1 = HERE / "test_receipt_exceptions.recording-v1.py.txt"
ORIGINAL_MODE = "--original" in sys.argv
RECORDING_PREIMAGE = "--recording-preimage" in sys.argv
RECORD_TESTS = "--record" in sys.argv
if ORIGINAL_MODE and RECORDING_PREIMAGE:
    raise ValueError("Select only one preimage")
sys.argv = [arg for arg in sys.argv if arg not in {"--original", "--recording-preimage", "--record"}]
SUBJECT = RECORDING_V1 if RECORDING_PREIMAGE else CANONICAL if ORIGINAL_MODE else CANDIDATE


class ReceiptScanEnvironmentTests(unittest.TestCase):
    def load_subject(self, record=None, original_policy=False, subject=None):
        raw = (SUBJECT if subject is None else subject).read_bytes()
        namespace = {"__file__": str(CANONICAL), "__name__": "receipt_scan_subject"}
        settings = {}
        if record is not None:
            settings["OX_RECEIPT_SCAN_RECORD"] = record
        if original_policy:
            settings["OX_RECEIPT_POLICY_ORIGINAL"] = "1"

        def only_occurrences(path):
            self.assertEqual(path, CANONICAL.parent / "occurrences.json")
            return b"[]"

        with mock.patch.dict(os.environ, settings, clear=True), mock.patch.object(
                Path, "read_bytes", autospec=True, side_effect=only_occurrences) as read:
            with mock.patch.object(sys, "path", list(sys.path)):
                exec(compile(raw, str(CANONICAL), "exec"), namespace)
            read.assert_called_once_with(CANONICAL.parent / "occurrences.json")
        self.assertEqual(namespace["ROOT"], ROOT)
        self.assertEqual(namespace["HERE"], CANONICAL.parent)
        self.assertEqual(namespace["ORIGINAL"], CANONICAL.parent / "originals/gitleaks.toml.txt")
        self.assertEqual(namespace["POLICY"], namespace["ORIGINAL"] if original_policy else
                         ROOT / "scripts/config/native/gitleaks/gitleaks.toml")
        self.assertEqual(namespace["SCANNER"], ROOT / ".local/tasks/VARREDURA-20261204/recovery-r4/scanner-runtime/gitleaks")
        self.assertEqual(namespace["SCAN_NUMBER"], 0)
        self.assertEqual(namespace["scan"].__defaults__, (namespace["POLICY"],))
        return namespace

    def invoke(self, namespace, code=0, stdout="[]", stderr="", error=None, settings=None,
               before_return=None, recording_inputs=None):
        selected = {"PATH": "/usr/bin:/bin", "LANG": "C.UTF-8", "LC_ALL": "C.UTF-8",
                    "PYTHONDONTWRITEBYTECODE": "1", "GIT_CONFIG_NOSYSTEM": "1",
                    "GIT_CONFIG_GLOBAL": "/dev/null", "GIT_CONFIG_SYSTEM": "/dev/null",
                    "GIT_CONFIG_COUNT": "0", "GIT_TERMINAL_PROMPT": "0"}
        if settings is None:
            settings = {"HOME": "/tmp/synthetic-receipt-home", "TMPDIR": "/tmp",
                        "GITLEAKS_CONFIG": "/synthetic/untrusted.toml", "GITLEAKS_ENABLE_RULE_ID": "fake",
                        "GIT_DIR": "/synthetic/git", "GIT_CONFIG_COUNT": "8",
                        "PYTHONPATH": "/synthetic/python", "OX_UNDECLARED": "fake",
                        "OX_RECEIPT_POLICY_ORIGINAL": "1", "OX_RECEIPT_SCAN_RECORD": "fake"}
        selected.update({key: settings[key] for key in ("HOME", "TMPDIR") if key in settings})
        result = subprocess.CompletedProcess([], code, stdout, stderr)
        before = namespace["SCAN_NUMBER"]
        files = {"fixture/synthetic.txt": ["first", "second"]}
        policy_bytes = b"synthetic policy bytes\n"
        scanner_bytes = b"synthetic scanner bytes\n"
        read_paths = []

        def only_recording_inputs(path):
            read_paths.append(path)
            if path == namespace["POLICY"]:
                return policy_bytes
            if path == namespace["SCANNER"]:
                return scanner_bytes
            raise AssertionError("unexpected recording read")

        def synthetic_child(*args, **kwargs):
            with (kwargs["cwd"] / "fixture/synthetic.txt").open("rb") as projected:
                self.assertEqual(projected.read(), b"first\nsecond\n")
            if before_return is not None:
                before_return()
            if error is not None:
                raise error
            return result

        observed, raised = None, None
        with mock.patch.dict(os.environ, settings, clear=True), mock.patch.object(
                Path, "read_bytes", autospec=True, side_effect=only_recording_inputs):
            self.assertEqual(environment(), selected)
            with mock.patch.object(subprocess, "run", side_effect=synthetic_child) as run:
                try:
                    observed = namespace["scan"](files)
                except (AssertionError, ValueError, subprocess.TimeoutExpired, OSError) as failure:
                    raised = failure
                run.assert_called_once()
                argv = run.call_args.args
                options = run.call_args.kwargs
                directory = options["cwd"]
                self.assertEqual(argv, ([str(namespace["SCANNER"]), "dir", "--config", str(namespace["POLICY"]),
                                         "--no-banner", "--no-color", "--redact", "--ignore-gitleaks-allow",
                                         "--gitleaks-ignore-path", str(directory / "no-ignore-file"),
                                         "--report-format", "json", "--report-path", "-", "."],))
                self.assertEqual({key: value for key, value in options.items() if key != "env"},
                                 dict(cwd=directory, text=True, capture_output=True, timeout=30, check=False))
        self.assertEqual(namespace["SCAN_NUMBER"], before + 1)
        self.assertFalse(directory.exists(), "scan temporary must be cleaned even on error")
        reads_expected = (namespace["RECORD"] is not None and error is None
                          if recording_inputs is None else recording_inputs)
        self.assertEqual(read_paths, [namespace["POLICY"], namespace["SCANNER"]] if reads_expected else [])
        self.assertIn("env", options, "scanner environment must be explicitly selected")
        self.assertEqual(options["env"], selected)
        if raised is not None:
            raise raised
        return observed

    def test_preimages_and_environment_change_are_exact(self):
        original = CANONICAL.read_bytes()
        self.assertEqual(hashlib.sha256(original).hexdigest(), "e18e8a2616f33ce0e9a007cbe5914f0b85414975c5f854c5a048be63bf7681fa")
        self.assertEqual((HERE / "test_receipt_exceptions.original.py.txt").read_bytes(), original)
        expected = original.replace(b"import subprocess\n", b"import subprocess\nimport sys\n", 1)
        expected = expected.replace(b'ROOT = Path(__file__).resolve().parents[5]\n',
                                    b'ROOT = Path(__file__).resolve().parents[5]\nsys.path.insert(0, str(ROOT / "scripts/tests"))\nfrom support import environment\n', 1)
        expected = expected.replace(b"timeout=30, check=False)", b"timeout=30, check=False, env=environment())", 1)
        self.assertEqual((HERE / "test_receipt_exceptions.env-only.py.txt").read_bytes(), expected)

    def test_original_projection_paths_can_truncate_only_our_synthetic_sentinel(self):
        for escaping in ("relative", "absolute"):
            with self.subTest(escaping=escaping), tempfile.TemporaryDirectory(
                    prefix="ox-receipt-original-write-") as temporary:
                base = Path(temporary)
                fixture = base / "fixture"
                fixture.mkdir()
                outside = base / "outside.txt"
                outside.write_bytes(b"synthetic prior observation\n")
                namespace = self.load_subject(subject=CANONICAL)
                key = "../outside.txt" if escaping == "relative" else str(outside)
                with mock.patch.object(tempfile, "TemporaryDirectory", return_value=nullcontext(str(fixture))):
                    with mock.patch.object(subprocess, "run", return_value=subprocess.CompletedProcess([], 0, "[]", "")):
                        self.assertEqual(namespace["scan"]({key: ["synthetic replacement"]}), (0, []))
                self.assertEqual(outside.read_bytes(), b"synthetic replacement\n")

    def test_all_projection_paths_are_validated_before_allocation_or_child(self):
        invalid = ("", ".", "..", "/synthetic-absolute.txt", "../outside.txt", "a/../../outside.txt",
                   "a/./b.txt", "a//b.txt", "a/", "a\\b.txt", "a\x00b.txt", 1, None, Path("a.txt"))
        cases = [{"first/valid.txt": ["first"], path: ["second"]} for path in invalid]
        cases.extend((None, [], [("a.txt", ["first"])]))
        for files in cases:
            with self.subTest(files=files):
                namespace = self.load_subject(subject=CANDIDATE)
                with mock.patch.object(tempfile, "TemporaryDirectory") as allocate:
                    with mock.patch.object(subprocess, "run") as run:
                        with self.assertRaises(ValueError):
                            namespace["scan"](files)
                        allocate.assert_not_called()
                        run.assert_not_called()
                self.assertEqual(namespace["SCAN_NUMBER"], 0)

    def test_candidate_escape_rejection_preserves_sentinel_outside_subfixture(self):
        for escaping in ("relative", "absolute"):
            with self.subTest(escaping=escaping), tempfile.TemporaryDirectory(
                    prefix="ox-receipt-denied-write-") as temporary:
                base = Path(temporary)
                fixture = base / "fixture"
                fixture.mkdir()
                outside = base / "outside.txt"
                outside.write_bytes(b"synthetic prior observation\n")
                namespace = self.load_subject(subject=CANDIDATE)
                key = "../outside.txt" if escaping == "relative" else str(outside)
                with mock.patch.object(tempfile, "TemporaryDirectory", return_value=nullcontext(str(fixture))) as allocate:
                    with mock.patch.object(subprocess, "run") as run:
                        with self.assertRaises(ValueError):
                            namespace["scan"]({"valid.txt": ["first"], key: ["replacement"]})
                        allocate.assert_not_called()
                        run.assert_not_called()
                self.assertEqual(outside.read_bytes(), b"synthetic prior observation\n")
                self.assertEqual(list(fixture.iterdir()), [])

    def test_existing_projection_destinations_are_not_overwritten(self):
        for kind in ("file", "directory", "symlink"):
            with self.subTest(kind=kind), tempfile.TemporaryDirectory(
                    prefix="ox-receipt-exclusive-write-") as temporary:
                base = Path(temporary)
                fixture = base / "fixture"
                fixture.mkdir()
                target = fixture / "existing.txt"
                outside = base / "outside.txt"
                outside.write_bytes(b"synthetic prior observation\n")
                if kind == "file":
                    target.write_bytes(b"synthetic projected sentinel\n")
                elif kind == "directory":
                    target.mkdir()
                else:
                    target.symlink_to(outside)
                namespace = self.load_subject(subject=CANDIDATE)
                with mock.patch.object(tempfile, "TemporaryDirectory", return_value=nullcontext(str(fixture))):
                    with mock.patch.object(subprocess, "run") as run:
                        with self.assertRaises(FileExistsError):
                            namespace["scan"]({"existing.txt": ["replacement"]})
                        run.assert_not_called()
                self.assertEqual(outside.read_bytes(), b"synthetic prior observation\n")
                if kind == "file":
                    self.assertEqual(target.read_bytes(), b"synthetic projected sentinel\n")
                elif kind == "directory":
                    self.assertEqual(list(target.iterdir()), [])
                else:
                    self.assertTrue(target.is_symlink())

    def test_written_paths_are_the_same_snapshot_that_was_validated(self):
        with tempfile.TemporaryDirectory(prefix="ox-receipt-path-snapshot-") as temporary:
            base = Path(temporary)
            fixture = base / "fixture"
            fixture.mkdir()
            outside = base / "outside.txt"
            outside.write_bytes(b"synthetic prior observation\n")
            files = {"valid.txt": ["valid"]}
            namespace = self.load_subject(subject=CANDIDATE)

            def mutate_after_validation(**kwargs):
                files.clear()
                files["../outside.txt"] = ["replacement"]
                return nullcontext(str(fixture))

            with mock.patch.object(tempfile, "TemporaryDirectory", side_effect=mutate_after_validation):
                with mock.patch.object(subprocess, "run", return_value=subprocess.CompletedProcess([], 0, "[]", "")):
                    self.assertEqual(namespace["scan"](files), (0, []))
            self.assertEqual(outside.read_bytes(), b"synthetic prior observation\n")
            self.assertEqual((fixture / "valid.txt").read_bytes(), b"valid\n")

    def test_contaminated_environment_is_selected_with_success(self):
        self.assertEqual(self.invoke(self.load_subject()), (0, []))

    def test_defaults_without_home_or_tmpdir_and_explicit_empty_values(self):
        for settings in ({"GITLEAKS_CONFIG": "fake"}, {"HOME": "", "TMPDIR": "", "GIT_DIR": "fake"}):
            with self.subTest(settings=settings):
                self.assertEqual(self.invoke(self.load_subject(), settings=settings), (0, []))

    def test_finding_exit_and_json_are_preserved(self):
        findings = [{"RuleID": "synthetic-rule", "File": "fixture/synthetic.txt", "StartLine": 1}]
        self.assertEqual(self.invoke(self.load_subject(), 1, json.dumps(findings)), (1, findings))

    def test_exit_two_and_invalid_json_propagate(self):
        with self.assertRaisesRegex(AssertionError, r"Scanner failed \(2\): synthetic stderr"):
            self.invoke(self.load_subject(), 2, "[]", "synthetic stderr")
        with self.assertRaises(json.JSONDecodeError):
            self.invoke(self.load_subject(), stdout="synthetic invalid json")

    def test_timeout_and_spawn_exception_propagate_and_cleanup(self):
        for error in (subprocess.TimeoutExpired(["synthetic"], 30), OSError("synthetic spawn error")):
            with self.subTest(error=type(error).__name__), self.assertRaises(type(error)):
                self.invoke(self.load_subject(), error=error)

    def test_recording_disabled_current_and_original_are_fixture_only(self):
        for recording in (None, "current", "original"):
            with self.subTest(recording=recording), tempfile.TemporaryDirectory(
                    prefix="ox-receipt-recording-contract-") as temporary:
                namespace = self.load_subject(record=recording, original_policy=recording == "original")
                namespace["HERE"] = Path(temporary)  # Only the disposable observation destination.
                for index in (1, 2):
                    self.assertEqual(self.invoke(namespace), (0, []))
                    self.assertEqual(namespace["SCAN_NUMBER"], index)
                if recording is None:
                    self.assertEqual(list(Path(temporary).iterdir()), [])
                    continue
                destination = Path(temporary) / ("scans-" + recording)
                self.assertEqual(sorted(path.name for path in destination.iterdir()), sorted(
                    f"scan-{index:02d}.{suffix}" for index in (1, 2)
                    for suffix in ("stdout.log", "stderr.log", "receipt.json")))
                for index in (1, 2):
                    stem = destination / f"scan-{index:02d}"
                    receipt = json.loads(stem.with_suffix(".receipt.json").read_bytes())
                    self.assertEqual(receipt["exit"], 0)
                    self.assertEqual(receipt["inputs"], [
                        {"path": str(namespace["POLICY"]), "sha256": hashlib.sha256(b"synthetic policy bytes\n").hexdigest()},
                        {"path": str(namespace["SCANNER"]), "sha256": hashlib.sha256(b"synthetic scanner bytes\n").hexdigest()},
                        {"path": "fixture/synthetic.txt", "sha256": hashlib.sha256(b"first\nsecond\n").hexdigest()},
                    ])
                    self.assertEqual(stem.with_suffix(".stdout.log").read_text(), "[]")
                    self.assertEqual(stem.with_suffix(".stderr.log").read_text(), "")
                    self.assertEqual(receipt["stdout_sha256"], hashlib.sha256(b"[]").hexdigest())
                    self.assertEqual(receipt["stderr_sha256"], hashlib.sha256(b"").hexdigest())
                    self.assertFalse(Path(receipt["cwd"]).exists())

    def test_invalid_recording_setting_is_rejected_without_reading_corpus(self):
        with self.assertRaisesRegex(ValueError, "Only the fixed current/original"):
            self.load_subject(record="synthetic-invalid")

    def test_recording_v1_preimages_remain_exact(self):
        self.assertEqual(hashlib.sha256(RECORDING_V1.read_bytes()).hexdigest(),
                         "e5fd89f94d38fd4304a6692ba8840c217ce1b5b7e507358f238fa9b65ac9a84a")
        old_test = HERE / "test_receipt_scan_environment.recording-v1.py.txt"
        self.assertEqual(hashlib.sha256(old_test.read_bytes()).hexdigest(),
                         "2ca9a784a409b4cd40a4055e0afb578b3d6a9b9282109bfecd61e1f7245a2a2d")

    def assert_recording_refused_early(self, namespace, expected=(ValueError, FileExistsError)):
        with mock.patch.object(tempfile, "TemporaryDirectory", side_effect=AssertionError("unexpected scan allocation")) as allocate:
            with mock.patch.object(subprocess, "run") as run:
                with mock.patch.object(Path, "open", side_effect=AssertionError("unexpected file opening")) as opened:
                    with self.assertRaises(expected):
                        namespace["scan"]({"fixture/synthetic.txt": ["synthetic"]})
                    allocate.assert_not_called()
                    run.assert_not_called()
                    opened.assert_not_called()
        self.assertEqual(namespace["SCAN_NUMBER"], 0)

    def test_recording_destination_and_ancestors_must_be_physical_directories(self):
        for recording in ("current", "original"):
            for kind in ("file", "directory-link", "dangling-link", "here-link", "ancestor-link"):
                with self.subTest(recording=recording, kind=kind), tempfile.TemporaryDirectory(
                        prefix="ox-receipt-recording-directory-") as temporary:
                    base = Path(temporary)
                    here = base / "here"
                    here.mkdir()
                    other = base / "other"
                    other.mkdir()
                    sentinel = other / "sentinel.txt"
                    sentinel.write_bytes(b"synthetic retained bytes\n")
                    namespace = self.load_subject(record=recording)
                    namespace["HERE"] = here
                    destination = here / ("scans-" + recording)
                    if kind == "file":
                        destination.write_bytes(b"synthetic file\n")
                    elif kind == "directory-link":
                        destination.symlink_to(other, target_is_directory=True)
                    elif kind == "dangling-link":
                        destination.symlink_to(base / "missing", target_is_directory=True)
                    elif kind == "here-link":
                        alias = base / "alias"
                        alias.symlink_to(here, target_is_directory=True)
                        namespace["HERE"] = alias
                    else:
                        alias = base / "alias"
                        alias.symlink_to(base, target_is_directory=True)
                        namespace["HERE"] = alias / "here"
                    self.assert_recording_refused_early(namespace)
                    self.assertEqual(sentinel.read_bytes(), b"synthetic retained bytes\n")
                    self.assertEqual(sorted(path.name for path in other.iterdir()), ["sentinel.txt"])

    def test_all_three_recording_outputs_are_checked_before_counter_or_scanner(self):
        for suffix in ("stdout.log", "stderr.log", "receipt.json"):
            for kind in ("file", "directory", "symlink"):
                with self.subTest(suffix=suffix, kind=kind), tempfile.TemporaryDirectory(
                        prefix="ox-receipt-recording-collision-") as temporary:
                    base = Path(temporary)
                    namespace = self.load_subject(record="current")
                    namespace["HERE"] = base
                    destination = base / "scans-current"
                    destination.mkdir()
                    target = destination / ("scan-01." + suffix)
                    sentinel = base / "sentinel.txt"
                    sentinel.write_bytes(b"synthetic prior output\n")
                    if kind == "file":
                        target.write_bytes(b"synthetic prior output\n")
                    elif kind == "directory":
                        target.mkdir()
                    else:
                        target.symlink_to(sentinel)
                    self.assert_recording_refused_early(namespace, FileExistsError)
                    self.assertEqual(sentinel.read_bytes(), b"synthetic prior output\n")
                    self.assertEqual([path.name for path in destination.iterdir()], [target.name])
                    if kind == "file":
                        self.assertEqual(target.read_bytes(), b"synthetic prior output\n")
                    elif kind == "directory":
                        self.assertEqual(list(target.iterdir()), [])
                    else:
                        self.assertTrue(target.is_symlink())

    def test_recording_v1_controls_are_isolated_from_environment_and_projection(self):
        for control in ("directory", "existing-output"):
            with self.subTest(control=control), tempfile.TemporaryDirectory(
                    prefix="ox-receipt-recording-v1-") as temporary:
                base = Path(temporary)
                here = base / "here"
                here.mkdir()
                destination = here / "scans-current"
                namespace = self.load_subject(record="current", subject=RECORDING_V1)
                namespace["HERE"] = here
                if control == "directory":
                    other = base / "other"
                    other.mkdir()
                    destination.symlink_to(other, target_is_directory=True)
                    self.assertEqual(self.invoke(namespace), (0, []))
                    self.assertEqual(sorted(path.name for path in other.iterdir()),
                                     ["scan-01.receipt.json", "scan-01.stderr.log", "scan-01.stdout.log"])
                else:
                    destination.mkdir()
                    target = destination / "scan-01.stderr.log"
                    target.write_bytes(b"synthetic previous stderr\n")
                    with self.assertRaises(FileExistsError):
                        self.invoke(namespace, recording_inputs=False)
                    self.assertEqual(target.read_bytes(), b"synthetic previous stderr\n")
                    self.assertTrue((destination / "scan-01.stdout.log").exists())
                    self.assertEqual(namespace["SCAN_NUMBER"], 1)

    def test_concurrent_recording_output_insertion_is_rechecked_before_any_write(self):
        for suffix in ("stdout.log", "stderr.log", "receipt.json"):
            with self.subTest(suffix=suffix), tempfile.TemporaryDirectory(
                    prefix="ox-receipt-recording-recheck-") as temporary:
                base = Path(temporary)
                namespace = self.load_subject(record="current")
                namespace["HERE"] = base
                destination = base / "scans-current"
                destination.mkdir()
                target = destination / ("scan-01." + suffix)

                def insert_before_return(path=target):
                    path.write_bytes(b"synthetic concurrent output\n")

                with self.assertRaises(FileExistsError):
                    self.invoke(namespace, before_return=insert_before_return, recording_inputs=False)
                self.assertEqual(target.read_bytes(), b"synthetic concurrent output\n")
                self.assertEqual([path.name for path in destination.iterdir()], [target.name])

    def test_exclusive_recording_opens_preserve_insertion_after_revalidation(self):
        for suffix in ("stdout.log", "stderr.log", "receipt.json"):
            with self.subTest(suffix=suffix), tempfile.TemporaryDirectory(
                    prefix="ox-receipt-recording-exclusive-") as temporary:
                base = Path(temporary)
                namespace = self.load_subject(record="current")
                namespace["HERE"] = base
                target = base / "scans-current" / ("scan-01." + suffix)
                real_open = Path.open
                inserted = []

                def insert_before_open(path, *args, target=target, inserted=inserted, real_open=real_open, **kwargs):
                    mode = args[0] if args else kwargs.get("mode", "r")
                    if path == target and mode == "x" and not inserted:
                        with real_open(path, "xb") as output:
                            output.write(b"synthetic concurrent output\n")
                        inserted.append(path)
                    return real_open(path, *args, **kwargs)

                with mock.patch.object(Path, "open", autospec=True, side_effect=insert_before_open):
                    with self.assertRaises(FileExistsError):
                        self.invoke(namespace, recording_inputs=suffix == "receipt.json")
                self.assertEqual(inserted, [target])
                self.assertEqual(target.read_bytes(), b"synthetic concurrent output\n")

    def test_directory_changes_are_detected_before_recording_and_creation_is_exclusive(self):
        with tempfile.TemporaryDirectory(prefix="ox-receipt-recording-create-") as temporary:
            base = Path(temporary)
            namespace = self.load_subject(record="current")
            namespace["HERE"] = base
            destination = base / "scans-current"
            other = base / "other"
            other.mkdir()
            real_mkdir = Path.mkdir

            def substitute_before_create(path, *args, **kwargs):
                if path == destination:
                    destination.symlink_to(other, target_is_directory=True)
                return real_mkdir(path, *args, **kwargs)

            with mock.patch.object(Path, "mkdir", autospec=True, side_effect=substitute_before_create):
                with mock.patch.object(tempfile, "TemporaryDirectory", side_effect=AssertionError("unexpected scan allocation")) as allocate:
                    with mock.patch.object(subprocess, "run") as run:
                        with self.assertRaises(FileExistsError):
                            namespace["scan"]({"fixture/synthetic.txt": ["synthetic"]})
                        allocate.assert_not_called()
                        run.assert_not_called()
            self.assertEqual(list(other.iterdir()), [])
            self.assertEqual(namespace["SCAN_NUMBER"], 0)
        with tempfile.TemporaryDirectory(prefix="ox-receipt-recording-final-directory-") as temporary:
            base = Path(temporary)
            namespace = self.load_subject(record="current")
            namespace["HERE"] = base
            destination = base / "scans-current"
            destination.mkdir()
            other = base / "other"
            other.mkdir()

            def change_before_return():
                destination.rmdir()
                destination.symlink_to(other, target_is_directory=True)

            with self.assertRaises(ValueError):
                self.invoke(namespace, before_return=change_before_return, recording_inputs=False)
            self.assertEqual(list(other.iterdir()), [])

    def test_disabled_recording_does_not_consult_recording_paths(self):
        namespace = self.load_subject()
        guard = mock.Mock(side_effect=AssertionError("disabled recording consulted its paths"))
        with mock.patch.dict(namespace, recording_paths=guard, physical_recording_directory=guard):
            self.assertEqual(self.invoke(namespace), (0, []))
            guard.assert_not_called()

    def test_recording_retains_error_receipts_and_does_not_record_spawn_failures(self):
        for recording in ("current", "original"):
            with self.subTest(recording=recording), tempfile.TemporaryDirectory(
                    prefix="ox-receipt-recording-errors-") as temporary:
                namespace = self.load_subject(record=recording, original_policy=recording == "original")
                namespace["HERE"] = Path(temporary)
                destination = Path(temporary) / ("scans-" + recording)
                with self.assertRaisesRegex(AssertionError, r"Scanner failed \(2\): synthetic stderr"):
                    self.invoke(namespace, 2, "[]", "synthetic stderr")
                with self.assertRaises(json.JSONDecodeError):
                    self.invoke(namespace, stdout="synthetic invalid json")
                for index, exit_code, stdout, stderr in (
                    (1, 2, "[]", "synthetic stderr"), (2, 0, "synthetic invalid json", ""),
                ):
                    stem = destination / f"scan-{index:02d}"
                    self.assertEqual(stem.with_suffix(".stdout.log").read_text(), stdout)
                    self.assertEqual(stem.with_suffix(".stderr.log").read_text(), stderr)
                    receipt = json.loads(stem.with_suffix(".receipt.json").read_bytes())
                    self.assertEqual(receipt["exit"], exit_code)
                    self.assertEqual(receipt["stdout_sha256"], hashlib.sha256(stdout.encode()).hexdigest())
                    self.assertEqual(receipt["stderr_sha256"], hashlib.sha256(stderr.encode()).hexdigest())
                saved = {path.name: path.read_bytes() for path in destination.iterdir()}
                for error in (subprocess.TimeoutExpired(["synthetic"], 30), OSError("synthetic spawn error")):
                    with self.assertRaises(type(error)):
                        self.invoke(namespace, error=error)
                self.assertEqual(namespace["SCAN_NUMBER"], 4)
                self.assertEqual({path.name: path.read_bytes() for path in destination.iterdir()}, saved)


def main():
    inputs = (CANONICAL, CANDIDATE, HERE / "test_receipt_exceptions.original.py.txt",
              HERE / "test_receipt_exceptions.env-only.py.txt",
              RECORDING_V1, HERE / "test_receipt_scan_environment.recording-v1.py.txt",
              Path(__file__), ROOT / "scripts/tests/support.py",
              CANONICAL.with_name("prepare_readonly_corpus.py"))
    before = {str(path.relative_to(ROOT)): hashlib.sha256(path.read_bytes()).hexdigest() for path in inputs}
    stream = io.StringIO()
    result = unittest.TextTestRunner(verbosity=2, stream=stream).run(
        unittest.TestLoader().loadTestsFromTestCase(ReceiptScanEnvironmentTests))
    after = {str(path.relative_to(ROOT)): hashlib.sha256(path.read_bytes()).hexdigest() for path in inputs}
    if RECORD_TESTS:
        collection = HERE / "receipt-recording-01"
        if not collection.exists():
            collection.mkdir()
        if collection.is_symlink() or not collection.is_dir():
            raise ValueError("Observation collection must be an ordinary directory")
        destination = collection / ("v1" if RECORDING_PREIMAGE else "original" if ORIGINAL_MODE else "candidate")
        destination.mkdir()
        data = stream.getvalue().encode()
        with (destination / "stderr.log").open("xb") as output:
            output.write(data)
        with (destination / "execution.json").open("x") as output:
            json.dump({"inputs_before": before, "inputs_after": after, "inputs_unchanged": before == after,
                       "tests": result.testsRun, "failures": len(result.failures), "errors": len(result.errors),
                       "success": result.wasSuccessful(), "stderr_sha256": hashlib.sha256(data).hexdigest(),
                       "subject": str(SUBJECT), "limits": ["Synthetic occurrences at module load; real corpus never read.",
                           "subprocess.run and recording policy/scanner reads mocked; recording destination only fixture.",
                           "Only synthetic paths and sentinels under a task-owned temporary base were used.",
                           "Write confinement/exclusivity does not qualify historical observed_lines/projection reads.",
                           "Directory preflight/rechecks are not atomic confinement against ancestor substitution between syscalls.",
                           "No native scanner execution, promotion or renewal of historical observations."]}, output, indent=2)
            output.write("\n")
    else:
        sys.stderr.write(stream.getvalue())
    print(json.dumps({"tests": result.testsRun, "failures": len(result.failures), "errors": len(result.errors),
                      "success": result.wasSuccessful(), "inputs_unchanged": before == after}))
    return int(not result.wasSuccessful() or before != after)


if __name__ == "__main__":
    raise SystemExit(main())
