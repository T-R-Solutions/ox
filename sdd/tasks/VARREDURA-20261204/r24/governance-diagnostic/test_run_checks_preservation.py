"""Check observation preservation in disposable fixtures; child execution mocked."""

import hashlib
import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from contextlib import contextmanager, redirect_stdout
from pathlib import Path
from unittest import mock

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
SOURCE = HERE / "run_checks.py"
LABELS = ("public-governance", "gitleaks-candidate",
          "gitleaks-original-counterexample", "progress-synthetic")
DESTINATIONS = tuple(f"{label}.{stream}" for label in LABELS for stream in ("stdout", "stderr")) + ("execution.json",)
SENTINEL = b"previous observation must survive\n"


class ObservationPreservationTests(unittest.TestCase):
    @contextmanager
    def fixture(self, original=False):
        path = HERE / "run_checks.original.py.txt" if original else SOURCE
        namespace = {"__file__": str(SOURCE), "__name__": "preservation_subject"}
        exec(compile(path.read_bytes(), str(SOURCE), "exec"), namespace)
        with tempfile.TemporaryDirectory(prefix="ox-observation-preservation-") as temporary:
            root = Path(temporary)
            output = root / "output"
            output.mkdir()
            original_source = root / "scripts/tests/test_gitleaks_manifest_exceptions.py"
            original_source.parent.mkdir(parents=True)
            source = "from pathlib import Path\n# timeout=30, check=False)\n"
            original_source.write_text(source)
            candidate = root / "sdd/tasks/VARREDURA-20261204/r24/candidates/test_gitleaks_manifest_exceptions.py"
            candidate.parent.mkdir(parents=True)
            candidate.write_text(source.replace("from pathlib import Path\n", "from pathlib import Path\n\nfrom support import environment\n").replace("timeout=30, check=False)", "timeout=30, check=False, env=environment())"))
            (root / "fixture-input.txt").write_bytes(b"stable input\n")
            namespace.update(REPO=root, HERE=output, INPUTS=("fixture-input.txt",))
            results = [subprocess.CompletedProcess([], code, f"stdout-{i}\n".encode(),
                                                  f"stderr-{i}\n".encode())
                       for i, code in enumerate((0, 0, 1, 0))]
            with mock.patch.dict(os.environ, {"HOME": temporary, "TMPDIR": temporary}, clear=True):
                with redirect_stdout(io.StringIO()):
                    yield namespace, root, output, candidate, results

    def test_original_overwrites_a_previous_stream(self):
        with self.fixture(original=True) as (subject, _, output, _, results):
            target = output / DESTINATIONS[0]
            target.write_bytes(SENTINEL)
            with mock.patch.object(subprocess, "run", side_effect=results):
                self.assertEqual(subject["main"](), 0)
            self.assertEqual(target.read_bytes(), results[0].stdout)
            self.assertNotEqual(target.read_bytes(), SENTINEL)

    def test_every_existing_output_is_refused_before_child_execution(self):
        for name in DESTINATIONS:
            with self.subTest(name=name), self.fixture() as (subject, _, output, _, _):
                target = output / name
                target.write_bytes(SENTINEL)
                with mock.patch.object(subprocess, "run") as run:
                    with self.assertRaises(FileExistsError):
                        subject["main"]()
                    run.assert_not_called()
                self.assertEqual(target.read_bytes(), SENTINEL)
                self.assertEqual(set(p.name for p in output.iterdir()), {name})

    def test_existing_directory_and_live_or_dangling_symlink_are_refused(self):
        for name in (DESTINATIONS[0], "execution.json"):
            for kind in ("directory", "symlink", "dangling"):
                with self.subTest(name=name, kind=kind), self.fixture() as (subject, root, output, _, _):
                    target = output / name
                    outside = root / "previous.txt"
                    if kind == "directory":
                        target.mkdir()
                    else:
                        if kind == "symlink":
                            outside.write_bytes(SENTINEL)
                        target.symlink_to(outside)
                    with mock.patch.object(subprocess, "run") as run:
                        with self.assertRaises(FileExistsError):
                            subject["main"]()
                        run.assert_not_called()
                    if kind == "directory":
                        self.assertEqual(list(target.iterdir()), [])
                    else:
                        self.assertTrue(target.is_symlink())
                        if kind == "symlink":
                            self.assertEqual(outside.read_bytes(), SENTINEL)
                        else:
                            self.assertFalse(outside.exists())

    def test_creation_race_cannot_replace_stream_or_receipt(self):
        for name, spawn in ((DESTINATIONS[0], 0), ("execution.json", 3)):
            with self.subTest(name=name), self.fixture() as (subject, _, output, _, results):
                calls = []

                def create_before_write(*args, calls=calls, spawn=spawn, output=output, name=name, results=results, **kwargs):
                    index = len(calls)
                    calls.append((args, kwargs))
                    if index == spawn:
                        (output / name).write_bytes(SENTINEL)
                    return results[index]

                with mock.patch.object(subprocess, "run", side_effect=create_before_write):
                    with self.assertRaises(FileExistsError):
                        subject["main"]()
                self.assertEqual((output / name).read_bytes(), SENTINEL)
                self.assertEqual(len(calls), spawn + 1)

    def test_first_execution_preserves_argv_streams_receipt_and_reexecution(self):
        with self.fixture() as (subject, root, output, candidate, results):
            with mock.patch.object(subprocess, "run", side_effect=results) as run:
                self.assertEqual(subject["main"](), 0)
                self.assertEqual(run.call_count, 4)
                for index, call in enumerate(run.call_args_list):
                    script = output / ("test_public_governance.py" if index == 0 else "test_progress_synthetic.py")
                    if index in (1, 2):
                        script = candidate.with_name("test_gitleaks_scan_environment.py")
                    argv = [sys.executable, "-I", "-B", str(script)]
                    if index == 2:
                        argv.append("--original")
                    self.assertEqual(call.args, (argv,))
                    self.assertEqual(call.kwargs, dict(cwd=root, env=subject["environment"](),
                                                      capture_output=True, timeout=30, check=False))
            receipt = json.loads((output / "execution.json").read_bytes())
            self.assertTrue(receipt["inputs_unchanged"])
            self.assertEqual(receipt["inputs_before"], receipt["inputs_after"])
            self.assertEqual([row["exit_code"] for row in receipt["observations"]], [0, 0, 1, 0])
            for index, label in enumerate(LABELS):
                for stream in ("stdout", "stderr"):
                    data = getattr(results[index], stream)
                    self.assertEqual((output / f"{label}.{stream}").read_bytes(), data)
                    self.assertEqual(receipt["observations"][index][stream + "_sha256"], hashlib.sha256(data).hexdigest())
            saved = {name: (output / name).read_bytes() for name in DESTINATIONS}
            with mock.patch.object(subprocess, "run") as run:
                with self.assertRaises(FileExistsError):
                    subject["main"]()
                run.assert_not_called()
            self.assertEqual({name: (output / name).read_bytes() for name in DESTINATIONS}, saved)


if __name__ == "__main__":
    unittest.main(verbosity=2)
