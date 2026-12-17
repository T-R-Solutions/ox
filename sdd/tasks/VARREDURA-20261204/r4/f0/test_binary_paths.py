"""Exercise the four probe CLI guards without starting graphical processes."""

import contextlib
import io
import os
import runpy
import stat
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[5]
SOURCE = ROOT / "sdd/tasks/FECHAMENTO-F0-20261201/gui"
NAMES = (
    "ox-f0-mutter-probe.py",
    "ox-f0-mutter-probe-bound.py",
    "ox-f0-mutter-probe-final.py",
    "ox-f0-mutter-probe-union.py",
)


def load_main(source):
    run_path = runpy.run_path
    with mock.patch("runpy.run_path", return_value={}):
        module = run_path(str(source), run_name="probe_test")
    return module["main"]


class BinaryCliTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.programs = {name: load_main(SOURCE / name) for name in NAMES}

    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix="ox-f0-binary-test-")
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        self.repo = self.root / "fixture-repo"
        self.repo.mkdir()
        self.binary = self.root / "build/debug/ox"
        self.binary.parent.mkdir(parents=True)
        self.binary.write_bytes(b"fixture executable, never launched\n")
        self.binary.chmod(0o700)

    def invoke(self, binary, accepted, mismatched_owner=None):
        real_lstat = Path.lstat

        def fixture_lstat(path):
            result = real_lstat(path)
            if path == mismatched_owner:
                fields = list(result)
                fields[stat.ST_UID] = os.getuid() + 1
                return os.stat_result(fields)
            return result

        for name, main in self.programs.items():
            with self.subTest(probe=name):
                namespace = main.__globals__
                namespace["repo"] = self.repo
                probe = mock.Mock()
                runtime = mock.Mock(return_value=contextlib.nullcontext(self.root / "runtime"))
                namespace["probe"] = probe
                namespace["runtime_directory"] = runtime
                with (
                    mock.patch.object(sys, "argv", [name, "--binary", str(binary)]),
                    mock.patch("resource.setrlimit"),
                    mock.patch("subprocess.Popen") as popen,
                    mock.patch("subprocess.run") as run,
                    mock.patch.object(Path, "lstat", fixture_lstat),
                    contextlib.redirect_stderr(io.StringIO()),
                ):
                    if accepted:
                        main()
                        probe.assert_called_once()
                        self.assertEqual(probe.call_args.args[7], binary.absolute())
                        runtime.assert_called_once()
                    else:
                        with self.assertRaises(SystemExit) as result:
                            main()
                        self.assertEqual(result.exception.code, 2)
                        probe.assert_not_called()
                        runtime.assert_not_called()
                    popen.assert_not_called()
                    run.assert_not_called()

    def test_owned_temp_binary_with_private_root(self):
        self.invoke(self.binary, accepted=True)

    def test_owned_temp_binary_with_readable_root(self):
        self.root.chmod(0o755)
        self.binary.chmod(0o755)
        self.invoke(self.binary, accepted=True)

    def test_repository_target_binary(self):
        binary = self.repo / "application/target/debug/ox"
        binary.parent.mkdir(parents=True)
        binary.write_bytes(b"repository fixture, never launched\n")
        binary.chmod(0o755)
        self.invoke(binary, accepted=True)

    def test_symlink_file(self):
        link = self.binary.parent / "alias/ox"
        link.parent.mkdir()
        link.symlink_to(self.binary)
        self.invoke(link, accepted=False)

    def test_symlink_ancestor(self):
        link = self.root / "alias"
        link.symlink_to(self.binary.parent, target_is_directory=True)
        self.invoke(link / "ox", accepted=False)

    def test_symlink_temp_root(self):
        link = self.root.with_name(self.root.name + "-alias")
        link.symlink_to(self.root, target_is_directory=True)
        self.addCleanup(link.unlink)
        self.invoke(link / self.binary.relative_to(self.root), accepted=False)

    def test_group_writable_binary(self):
        self.binary.chmod(0o770)
        self.invoke(self.binary, accepted=False)

    def test_world_writable_binary(self):
        self.binary.chmod(0o707)
        self.invoke(self.binary, accepted=False)

    def test_group_writable_ancestor(self):
        self.binary.parent.chmod(0o770)
        self.invoke(self.binary, accepted=False)

    def test_world_writable_temp_root(self):
        self.root.chmod(0o707)
        self.invoke(self.binary, accepted=False)

    def test_group_writable_temp_root(self):
        self.root.chmod(0o770)
        self.invoke(self.binary, accepted=False)

    def test_binary_owner_mismatch(self):
        self.invoke(self.binary, accepted=False, mismatched_owner=self.binary)

    def test_root_owner_mismatch(self):
        self.invoke(self.binary, accepted=False, mismatched_owner=self.root)

    def test_non_executable_binary(self):
        self.binary.chmod(0o600)
        self.invoke(self.binary, accepted=False)

    def test_directory_named_ox(self):
        binary = self.root / "directory/ox"
        binary.mkdir(parents=True)
        self.invoke(binary, accepted=False)

    def test_missing_binary(self):
        self.invoke(self.root / "missing/ox", accepted=False)

    def test_uncontracted_temp_root(self):
        with tempfile.TemporaryDirectory(prefix="uncontracted-f0-") as directory:
            binary = Path(directory) / "ox"
            binary.write_bytes(b"uncontracted fixture\n")
            binary.chmod(0o700)
            self.invoke(binary, accepted=False)

    def test_wrong_binary_name(self):
        binary = self.binary.with_name("task-oracle")
        binary.write_bytes(b"other executable fixture\n")
        binary.chmod(0o700)
        self.invoke(binary, accepted=False)

    def test_parent_traversal(self):
        self.invoke(self.binary.parent / ".." / "debug/ox", accepted=False)


if __name__ == "__main__":
    unittest.main(verbosity=2)
