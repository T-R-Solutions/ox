"""Exercise the versioned builder's output contract in private fixtures."""

import argparse
import contextlib
import io
import json
import os
import runpy
import stat
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

SOURCE = Path(__file__).resolve().parents[3] / (
    "INTEGRACAO-D14-20261202/implementation/oxd14-build.py"
)


def load_functions(source, output):
    private_directory = SimpleNamespace(st_mode=stat.S_IFDIR | 0o700, st_uid=os.getuid())
    # The module initializes three historical scratch roots at import time.
    # Replace those filesystem operations before loading the real functions.
    with (
        mock.patch.object(Path, "mkdir"),
        mock.patch.object(Path, "lstat", return_value=private_directory),
    ):
        namespace = runpy.run_path(str(source), run_name="module")
    namespace["run"].__globals__.update(
        OUT=output, APP=output, ENV={"TMPDIR": str(output)},
    )
    return namespace


class OutputPreservationTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory(prefix="ox-d14-output-test-")
        self.addCleanup(self.directory.cleanup)
        self.output = Path(self.directory.name)
        self.builder = load_functions(SOURCE, self.output)
        self.marker = self.output / "child-started"

    def command(self, exit_code=0):
        return [
            "/usr/bin/python3", "-I", "-S", "-c",
            "import pathlib, sys\n"
            "pathlib.Path(sys.argv[1]).write_bytes(b'child executed')\n"
            "print('captured stdout')\n"
            "print('captured stderr', file=sys.stderr)\n"
            "raise SystemExit(int(sys.argv[2]))\n",
            str(self.marker), str(exit_code),
        ]

    def run_command(self, name="sample", exit_code=0):
        with contextlib.redirect_stdout(io.StringIO()):
            return self.builder["run"](
                name, self.command(exit_code), cwd=self.output,
                env={"TMPDIR": str(self.output), "OX_F0_BINARY": "fixture"},
            )

    def test_new_run_preserves_consumer_fields_and_captured_streams(self):
        result = self.run_command()
        self.assertEqual(result, "captured stdout\n")
        self.assertEqual((self.output / "sample.stderr").read_text(), "captured stderr\n")
        receipt = json.loads((self.output / "sample.json").read_text())
        self.assertEqual(receipt["command"], self.command())
        self.assertEqual(receipt["cwd"], str(self.output))
        self.assertEqual(receipt["exit"], 0)
        self.assertGreaterEqual(receipt["seconds"], 0)
        self.assertEqual(receipt["env"]["OX_F0_BINARY"], "fixture")
        self.assertEqual(self.marker.read_bytes(), b"child executed")

    def test_failed_child_keeps_logs_and_receipt_before_system_exit(self):
        with self.assertRaises(SystemExit) as raised:
            self.run_command(exit_code=7)
        self.assertEqual(raised.exception.code, 7)
        self.assertEqual((self.output / "sample.stdout").read_text(), "captured stdout\n")
        self.assertEqual((self.output / "sample.stderr").read_text(), "captured stderr\n")
        self.assertEqual(json.loads((self.output / "sample.json").read_text())["exit"], 7)

    def test_each_existing_destination_prevents_child_and_preserves_all_bytes(self):
        for suffix in ("stdout", "stderr", "json"):
            with self.subTest(suffix=suffix):
                name = "existing-" + suffix
                target = self.output / (name + "." + suffix)
                target.write_bytes(b"retained evidence\x00\xff")
                before = {path.name: path.read_bytes() for path in self.output.iterdir()}
                with self.assertRaises(FileExistsError):
                    self.run_command(name)
                after = {path.name: path.read_bytes() for path in self.output.iterdir()}
                self.assertEqual(after, before)
                self.assertFalse(self.marker.exists())

    def test_existing_directory_prevents_child_and_new_output_files(self):
        (self.output / "sample.stderr").mkdir()
        with self.assertRaises(FileExistsError):
            self.run_command()
        self.assertFalse(self.marker.exists())
        self.assertFalse((self.output / "sample.stdout").exists())
        self.assertFalse((self.output / "sample.json").exists())

    def test_dangling_and_live_symlinks_prevent_child_and_preserve_targets(self):
        for suffix in ("stdout", "stderr", "json"):
            for live in (False, True):
                with self.subTest(suffix=suffix, live=live):
                    name = f"symlink-{suffix}-{live}"
                    destination = self.output / (name + ".target")
                    if live:
                        destination.write_bytes(b"protected target")
                    link = self.output / (name + "." + suffix)
                    link.symlink_to(destination)
                    with self.assertRaises(FileExistsError):
                        self.run_command(name)
                    self.assertEqual(link.readlink(), destination)
                    self.assertFalse(self.marker.exists())
                    if live:
                        self.assertEqual(destination.read_bytes(), b"protected target")
                    else:
                        self.assertFalse(destination.exists())

    def test_race_at_each_reservation_preserves_competing_bytes_without_child(self):
        original_open = Path.open
        for suffix in ("stdout", "stderr", "json"):
            with self.subTest(suffix=suffix):
                name = "race-" + suffix
                competing = self.output / (name + "." + suffix)

                def collide(path, mode="r", *args, reserved_path=competing, **kwargs):
                    if path == reserved_path and mode.startswith("x"):
                        with original_open(path, "xb") as stream:
                            stream.write(b"concurrent evidence")
                    return original_open(path, mode, *args, **kwargs)

                with mock.patch.object(Path, "open", collide):
                    with self.assertRaises(FileExistsError):
                        self.run_command(name)
                self.assertEqual(competing.read_bytes(), b"concurrent evidence")
                self.assertFalse(self.marker.exists())

    def test_completed_run_cannot_be_repeated_or_replace_receipt(self):
        self.run_command()
        before = {path.name: path.read_bytes() for path in self.output.iterdir()}
        with self.assertRaises(FileExistsError):
            self.run_command()
        self.assertEqual({path.name: path.read_bytes() for path in self.output.iterdir()}, before)

    def test_save_creates_json_once_and_preserves_preexisting_bytes(self):
        self.builder["save"]("observation.json", {"value": "original"})
        target = self.output / "observation.json"
        original = target.read_bytes()
        self.assertEqual(json.loads(original), {"value": "original"})
        with self.assertRaises(FileExistsError):
            self.builder["save"]("observation.json", {"value": "replacement"})
        self.assertEqual(target.read_bytes(), original)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument("--source", type=Path, default=SOURCE)
    options, remaining = parser.parse_known_args()
    SOURCE = options.source
    unittest.main(argv=[__file__, *remaining])
