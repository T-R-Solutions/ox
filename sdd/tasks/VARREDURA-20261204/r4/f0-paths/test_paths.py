"""Exercise F0 readers and output entry points with owned fixture trees."""

import contextlib
import hashlib
import io
import json
import os
import runpy
import stat
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from PIL import Image

ROOT = Path(__file__).resolve().parents[5]
TASK = ROOT / "sdd/tasks/FECHAMENTO-F0-20261201"
RECEIPTS = Path(__file__).resolve().parent
SOURCE_PATHS = {
    "archive_measurements": "r3/gui/archive_measurements.py",
    "compare_pixels": "r3/gui/compare_pixels.py",
    "archive_gui": "r4/gui/archive_gui.py",
    "probe_x11": "r4/gui/probe_x11.py",
    "probe_wayland": "r4/gui/probe_wayland.py",
}


class PathBoundaryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.originals = os.environ.get("F0_PATH_TEST_ORIGINALS") == "1"
        cls.modules = {}
        for name, relative in SOURCE_PATHS.items():
            path = (
                RECEIPTS / (relative.replace("/", "-") + ".txt")
                if cls.originals
                else TASK / relative
            )
            module = runpy.run_path(str(path))
            entry = module.get("main", module.get("archive"))
            entry.__globals__["TASK"] = TASK
            cls.modules[name] = module
        cls.summarizer = runpy.run_path(str(TASK / "gui/summarize-wayland.py"))

    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix="ox-f0-path-test-")
        self.addCleanup(self.temporary.cleanup)
        self.workspace = Path(self.temporary.name)

    def fixture(self, name):
        prefix = "ox-f0-r3-gui-" if name in ("archive_measurements", "compare_pixels") else "ox-f0-r4-gui-"
        directory = tempfile.TemporaryDirectory(prefix=prefix)
        self.addCleanup(directory.cleanup)
        root = Path(directory.name)
        (root / "measurement-exits.log").write_text("retained fixture\n")
        (root / "A-wayland-journey.exit").write_text("0\n")
        for variant in ("A", "B", "C"):
            x11 = root / f"{variant}-x11-journey/ppm"
            x11.mkdir(parents=True)
            for state in ("before-focus", "file-focus-backward"):
                path = x11 / f"keyboard_focus_activation_and_exit--keyboard-{state}.ppm"
                Image.new("RGB", (2, 2), "white").save(path)
            wayland = root / f"{variant}-wayland-journey"
            wayland.mkdir()
            Image.new("RGB", (2, 2), "white").save(wayland / "capture.png")
        artifact = self.workspace / (root.name + "-artifact.json")
        artifact.write_text("{}\n")
        return root, self.workspace / (root.name + "-archive"), artifact

    def invoke(self, name, root, output, artifact, *, owner_mismatch=None, mode_override=None):
        module = self.modules[name]
        native_calls = mock.Mock()
        runtime = self.workspace / "runtime"
        native = {
            "PRIV_BUS": "fixture-private-bus",
            "MUTTER": "fixture-mutter",
            "RESOLUTION": "2400x1800",
            "checked_artifact": lambda *_: runtime / "ox",
            "identity": lambda path: hashlib.sha256(path.read_bytes()).hexdigest(),
            "private_mutter": lambda *_: contextlib.nullcontext({}),
            "private_xwayland": lambda *_: contextlib.nullcontext({}),
            "x11_matrix": native_calls,
        }
        mutter = {
            "runtime_directory": lambda: contextlib.nullcontext(runtime),
            "configure_scale": mock.Mock(),
        }
        modules = {
            str(TASK / "r3/gui/archive_measurements.py"): self.modules["archive_measurements"],
            str(TASK / "r3/gui/compare_pixels.py"): self.modules["compare_pixels"],
            str(TASK / "gui/summarize-wayland.py"): self.summarizer,
            str(TASK / "r3/gui/run_native.py"): native,
            "fixture-private-bus": {"stop": mock.Mock()},
            "fixture-mutter": mutter,
            str(TASK / "gui/ox-f0-wayland-matrix.py"): {"matrix": native_calls},
        }
        if name == "probe_wayland":
            modules[str(TASK / "gui/summarize-wayland.py")] = {
                "summarize_cell": lambda _: {"meets_numeric_limits": True}
            }
        argv = [name, str(root)]
        if name == "archive_measurements":
            argv.append(str(output))
        elif name == "archive_gui":
            argv.extend((str(output), "A-wayland-journey"))
        elif name.startswith("probe_"):
            argv = [name, str(artifact), str(output)]
        real_lstat = Path.lstat
        real_read_bytes = Path.read_bytes
        real_read_text = Path.read_text
        reads = []

        def checked_lstat(path):
            result = real_lstat(path)
            if path == owner_mismatch or (mode_override is not None and path == mode_override[0]):
                fields = list(result)
                if path == owner_mismatch:
                    fields[stat.ST_UID] = os.getuid() + 1
                if mode_override is not None and path == mode_override[0]:
                    fields[stat.ST_MODE] = mode_override[1]
                return os.stat_result(fields)
            return result

        def read_bytes(path):
            reads.append(path)
            return real_read_bytes(path)

        def read_text(path, *args, **kwargs):
            reads.append(path)
            return real_read_text(path, *args, **kwargs)

        error = None
        with (
            mock.patch.object(sys, "argv", argv),
            mock.patch("runpy.run_path", side_effect=lambda path: modules[path]),
            mock.patch("resource.setrlimit"),
            mock.patch("subprocess.Popen") as popen,
            mock.patch("subprocess.run") as run,
            mock.patch.object(Path, "lstat", checked_lstat),
            mock.patch.object(Path, "read_bytes", read_bytes),
            mock.patch.object(Path, "read_text", read_text),
            contextlib.redirect_stdout(io.StringIO()),
            contextlib.redirect_stderr(io.StringIO()),
        ):
            try:
                if self.originals and name == "archive_gui":
                    module["archive"](root, output, ["A-wayland-journey"])
                else:
                    module["main"]()
            except (OSError, ValueError, SystemExit) as observed:
                error = observed
            popen.assert_not_called()
            run.assert_not_called()
        return error, reads, native_calls.call_count

    def assert_rejected(self, name, root, output, artifact, **kwargs):
        error, reads, native_calls = self.invoke(name, root, output, artifact, **kwargs)
        self.assertIsNotNone(error)
        self.assertEqual(native_calls, 0)
        return reads

    def test_valid_readers_and_missing_optional_measurements(self):
        for name in ("archive_measurements", "compare_pixels", "archive_gui"):
            with self.subTest(entry=name):
                root, output, artifact = self.fixture(name)
                root.chmod(0o755)
                error, _, calls = self.invoke(name, root, output, artifact)
                self.assertIsNone(error)
                self.assertEqual(calls, 0)
                if name != "compare_pixels":
                    self.assertTrue((output / "manifest.json").is_file())
                if name == "archive_measurements":
                    self.assertEqual((output / "measurement-exits.log").read_text(), "retained fixture\n")

    def test_readers_reject_symlink_root_before_reads(self):
        for name in ("archive_measurements", "compare_pixels", "archive_gui"):
            with self.subTest(entry=name):
                root, output, artifact = self.fixture(name)
                alias = root.with_name(root.name + "-alias")
                alias.symlink_to(root, target_is_directory=True)
                self.addCleanup(alias.unlink)
                reads = self.assert_rejected(name, alias, output, artifact)
                self.assertEqual(reads, [])

    def test_readers_reject_group_writable_root(self):
        for name in ("archive_measurements", "compare_pixels", "archive_gui"):
            with self.subTest(entry=name):
                root, output, artifact = self.fixture(name)
                root.chmod(0o770)
                reads = self.assert_rejected(name, root, output, artifact)
                self.assertEqual(reads, [])

    def test_readers_reject_foreign_root_owner(self):
        for name in ("archive_measurements", "compare_pixels", "archive_gui"):
            with self.subTest(entry=name):
                root, output, artifact = self.fixture(name)
                reads = self.assert_rejected(name, root, output, artifact, owner_mismatch=root)
                self.assertEqual(reads, [])

    def test_readers_reject_parent_traversal(self):
        for name in ("archive_measurements", "compare_pixels", "archive_gui"):
            with self.subTest(entry=name):
                root, output, artifact = self.fixture(name)
                reads = self.assert_rejected(name, root / ".." / root.name, output, artifact)
                self.assertEqual(reads, [])

    def material(self, name, root):
        if name == "archive_measurements":
            return root / "measurement-exits.log"
        if name == "archive_gui":
            return root / "A-wayland-journey.exit"
        return root / "A-x11-journey/ppm/keyboard_focus_activation_and_exit--keyboard-before-focus.ppm"

    def test_readers_reject_writable_material_before_read(self):
        for name in ("archive_measurements", "compare_pixels", "archive_gui"):
            with self.subTest(entry=name):
                root, output, artifact = self.fixture(name)
                material = self.material(name, root)
                material.chmod(0o666)
                reads = self.assert_rejected(name, root, output, artifact)
                self.assertNotIn(material, reads)

    def test_readers_reject_foreign_material_before_read(self):
        for name in ("archive_measurements", "compare_pixels", "archive_gui"):
            with self.subTest(entry=name):
                root, output, artifact = self.fixture(name)
                material = self.material(name, root)
                reads = self.assert_rejected(
                    name, root, output, artifact, owner_mismatch=material
                )
                self.assertNotIn(material, reads)

    def test_archive_summary_symlink_is_rejected_before_read(self):
        root, output, artifact = self.fixture("archive_measurements")
        summary = root / "C-x11-matrix/x11-matrix/summary.json"
        summary.parent.mkdir(parents=True)
        target = root / "target-summary.json"
        target.write_text(json.dumps({"cells": [], "passed": True}))
        summary.symlink_to(target)
        reads = self.assert_rejected("archive_measurements", root, output, artifact)
        self.assertNotIn(summary, reads)

    def test_archive_gui_exit_symlink_is_rejected_before_read(self):
        root, output, artifact = self.fixture("archive_gui")
        original = root / "A-wayland-journey.exit"
        target = root / "exit-target"
        original.rename(target)
        original.symlink_to(target)
        reads = self.assert_rejected("archive_gui", root, output, artifact)
        self.assertNotIn(original, reads)

    def test_compare_capture_symlink_ancestor_is_rejected(self):
        root, output, artifact = self.fixture("compare_pixels")
        folder = root / "A-x11-journey/ppm"
        target = folder.with_name("captures")
        folder.rename(target)
        folder.symlink_to(target, target_is_directory=True)
        reads = self.assert_rejected("compare_pixels", root, output, artifact)
        self.assertEqual(reads, [])

    def test_archives_reject_existing_output_without_changes(self):
        for name in ("archive_measurements", "archive_gui"):
            with self.subTest(entry=name):
                root, output, artifact = self.fixture(name)
                output.mkdir()
                marker = output / "manifest.json"
                marker.write_bytes(b"existing bytes\n")
                self.assert_rejected(name, root, output, artifact)
                self.assertEqual(marker.read_bytes(), b"existing bytes\n")

    def test_archives_reject_symlink_output_parent(self):
        for name in ("archive_measurements", "archive_gui"):
            with self.subTest(entry=name):
                root, _, artifact = self.fixture(name)
                alias = self.workspace / (name + "-alias")
                target = self.workspace / (name + "-target")
                target.mkdir()
                alias.symlink_to(target, target_is_directory=True)
                self.assert_rejected(name, root, alias / "output", artifact)
                self.assertFalse((target / "output").exists())

    def test_archives_reject_writable_output_parent(self):
        for name in ("archive_measurements", "archive_gui"):
            with self.subTest(entry=name):
                root, output, artifact = self.fixture(name)
                self.workspace.chmod(0o777)
                self.assert_rejected(name, root, output, artifact)
                self.assertFalse(output.exists())
                self.workspace.chmod(0o700)

    def test_output_creation_rejects_invalid_system_tmp(self):
        invalid_modes = (stat.S_IFLNK | 0o777, stat.S_IFREG | 0o1777, stat.S_IFDIR | 0o777)
        for name in ("archive_measurements", "compare_pixels", "archive_gui", "probe_x11", "probe_wayland"):
            for mode in invalid_modes:
                with self.subTest(entry=name, tmp_mode=oct(mode)):
                    root, output, artifact = self.fixture(name)
                    if name.startswith("probe_"):
                        output = root / "output"
                    reads = self.assert_rejected(
                        name, root, output, artifact, mode_override=(Path("/tmp"), mode)
                    )
                    self.assertEqual(reads, [])
                    self.assertFalse(output.exists())

    def probe_fixture(self, name):
        root, _, artifact = self.fixture(name)
        return root, root / "output", artifact

    def test_probes_create_exclusive_output(self):
        for name in ("probe_x11", "probe_wayland"):
            with self.subTest(entry=name):
                root, output, artifact = self.probe_fixture(name)
                root.chmod(0o755)
                error, _, calls = self.invoke(name, root, output, artifact)
                self.assertIsNone(error)
                self.assertEqual(calls, 1)
                before = (output / "launch.json").read_bytes()
                self.assert_rejected(name, root, output, artifact)
                self.assertEqual((output / "launch.json").read_bytes(), before)

    def test_probes_reject_symlink_output_parent_before_artifact_read(self):
        for name in ("probe_x11", "probe_wayland"):
            with self.subTest(entry=name):
                root, _, artifact = self.probe_fixture(name)
                alias = root / "alias"
                target = root / "target"
                target.mkdir()
                alias.symlink_to(target, target_is_directory=True)
                reads = self.assert_rejected(name, root, alias / "output", artifact)
                self.assertNotIn(artifact, reads)
                self.assertFalse((target / "output").exists())

    def test_probes_reject_group_writable_output_parent(self):
        for name in ("probe_x11", "probe_wayland"):
            with self.subTest(entry=name):
                root, output, artifact = self.probe_fixture(name)
                root.chmod(0o770)
                reads = self.assert_rejected(name, root, output, artifact)
                self.assertNotIn(artifact, reads)

    def test_probes_reject_foreign_output_parent_owner(self):
        for name in ("probe_x11", "probe_wayland"):
            with self.subTest(entry=name):
                root, output, artifact = self.probe_fixture(name)
                self.assert_rejected(name, root, output, artifact, owner_mismatch=root)

    def test_probes_reject_parent_traversal(self):
        for name in ("probe_x11", "probe_wayland"):
            with self.subTest(entry=name):
                root, output, artifact = self.probe_fixture(name)
                reads = self.assert_rejected(name, root, root / ".." / root.name / output.name, artifact)
                self.assertNotIn(artifact, reads)

    def test_probes_reject_symlink_artifact_before_read(self):
        for name in ("probe_x11", "probe_wayland"):
            with self.subTest(entry=name):
                root, output, artifact = self.probe_fixture(name)
                alias = artifact.with_name(artifact.stem + "-alias.json")
                alias.symlink_to(artifact)
                reads = self.assert_rejected(name, root, output, alias)
                self.assertNotIn(alias, reads)

    def test_probes_reject_writable_artifact_before_read(self):
        for name in ("probe_x11", "probe_wayland"):
            with self.subTest(entry=name):
                root, output, artifact = self.probe_fixture(name)
                artifact.chmod(0o666)
                reads = self.assert_rejected(name, root, output, artifact)
                self.assertNotIn(artifact, reads)

    def test_probes_reject_foreign_artifact_before_read(self):
        for name in ("probe_x11", "probe_wayland"):
            with self.subTest(entry=name):
                root, output, artifact = self.probe_fixture(name)
                reads = self.assert_rejected(
                    name, root, output, artifact, owner_mismatch=artifact
                )
                self.assertNotIn(artifact, reads)


if __name__ == "__main__":
    unittest.main(verbosity=2)
