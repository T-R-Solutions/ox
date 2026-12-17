"""Exercise the four actual launcher selections without graphical processes."""

import contextlib
import hashlib
import importlib.machinery
import importlib.util
import json
import os
import stat
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[5]
SOURCE = ROOT / "sdd/tasks/FECHAMENTO-F0-20261201/r3/gui/run_native.py"
if os.environ.get("OX_RUN_NATIVE_ORIGINAL") == "1":
    SOURCE = Path(__file__).parent / "originals/run_native.py.txt"
KEYS = ("app_binary", "test_binary", "native_app_binary", "native_test_binary")


class ArtifactBoundaryTests(unittest.TestCase):
    def setUp(self):
        loader = importlib.machinery.SourceFileLoader("launcher", str(SOURCE))
        module = importlib.util.module_from_spec(importlib.util.spec_from_loader(loader.name, loader))
        with mock.patch.object(sys, "dont_write_bytecode", True):
            loader.exec_module(module)
        self.module = module
        temporary = tempfile.TemporaryDirectory(prefix="ox-artifact-boundary-")
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.artifact = {}
        self.binaries = {}
        for key in KEYS:
            binary = self.root / key / "build" / "ox"
            binary.parent.mkdir(parents=True)
            binary.write_bytes(b"fixture bytes: never execute\n")
            binary.chmod(0o700)
            self.binaries[key] = binary
            self.artifact[key] = str(binary)
            self.artifact[key + "_sha256"] = hashlib.sha256(binary.read_bytes()).hexdigest()

    def invoke(self, key, accepted, stat_override=None):
        journey = key.startswith("native_")
        artifact_file = self.root / "artifact.json"
        artifact_file.write_text(json.dumps(self.artifact))
        output = self.root / "output"
        real_lstat = Path.lstat

        def lstat(path):
            info = real_lstat(path)
            if stat_override is not None:
                target, field, value = stat_override
                if path == target:
                    fields = list(info)
                    fields[field] = value
                    return os.stat_result(fields)
            return info

        bus = {"stop": mock.Mock()}
        mutter = {"runtime_directory": mock.Mock(return_value=contextlib.nullcontext(self.root))}
        helpers = mock.Mock(side_effect=[bus, mutter])
        matrix = mock.Mock()
        journeys = mock.Mock()
        with (
            mock.patch.object(sys, "argv", ["run_native", str(artifact_file), str(output),
                                           "x11", "journey" if journey else "matrix"]),
            mock.patch.object(Path, "lstat", lstat),
            mock.patch("runpy.run_path", helpers),
            mock.patch("resource.setrlimit"),
            mock.patch("subprocess.Popen") as popen,
            mock.patch("subprocess.run") as run,
            mock.patch.object(self.module, "private_mutter", return_value=contextlib.nullcontext({})) as compositor,
            mock.patch.object(self.module, "private_xwayland", return_value=contextlib.nullcontext({})),
            mock.patch.object(self.module, "x11_matrix", matrix),
            mock.patch.object(self.module, "x11_journeys", journeys),
        ):
            if accepted:
                self.module.main()
                self.assertTrue(output.is_dir())
                (journeys if journey else matrix).assert_called_once()
                compositor.assert_called_once()
            else:
                with self.assertRaises((ValueError, OSError)):
                    self.module.main()
                self.assertFalse(output.exists())
                helpers.assert_not_called()
                compositor.assert_not_called()
                mutter["runtime_directory"].assert_not_called()
                matrix.assert_not_called()
                journeys.assert_not_called()
            popen.assert_not_called()
            run.assert_not_called()

    def check_case(self, key, mutation):
        binary = self.binaries[key]
        override = None
        if mutation in ("0700", "0755"):
            mode = int(mutation, 8)
            self.root.chmod(mode)
            binary.parent.chmod(mode)
            binary.chmod(mode)
        elif mutation == "sticky-mapped-tmp":
            override = (Path("/tmp"), stat.ST_UID, 65534)
        elif mutation == "unsafe-tmp":
            override = (Path("/tmp"), stat.ST_MODE, stat.S_IFDIR | 0o777)
        elif mutation == "non-directory-ancestor":
            override = (binary.parent, stat.ST_MODE, stat.S_IFREG | 0o700)
        elif mutation == "file-owner":
            override = (binary, stat.ST_UID, os.getuid() + 1)
        elif mutation == "ancestor-owner":
            override = (self.root / key, stat.ST_UID, os.getuid() + 1)
        elif mutation == "file-group-write":
            binary.chmod(0o770)
        elif mutation == "file-other-write":
            binary.chmod(0o707)
        elif mutation == "ancestor-group-write":
            binary.parent.chmod(0o770)
        elif mutation == "root-other-write":
            self.root.chmod(0o707)
        elif mutation == "not-executable":
            binary.chmod(0o600)
        elif mutation == "setuid":
            binary.chmod(0o4700)
        elif mutation == "directory":
            binary.unlink()
            binary.mkdir()
        elif mutation == "fifo":
            binary.unlink()
            os.mkfifo(binary)
        elif mutation == "missing":
            binary.unlink()
        elif mutation == "hash":
            binary.write_bytes(b"substituted bytes\n")
        elif mutation == "file-symlink":
            alias = binary.with_name("alias")
            alias.symlink_to(binary)
            self.artifact[key] = str(alias)
        elif mutation == "ancestor-symlink":
            alias = binary.parents[1] / "alias"
            alias.symlink_to(binary.parent, target_is_directory=True)
            self.artifact[key] = str(alias / binary.name)
        elif mutation == "traversal":
            self.artifact[key] = str(binary.parent / ".." / "build" / binary.name)
        elif mutation == "dot-component":
            self.artifact[key] = str(binary.parent) + "/./" + binary.name
        elif mutation == "relative":
            self.artifact[key] = str(binary.relative_to("/tmp"))
        elif mutation == "outside":
            self.artifact[key] = "/outside-authorized-experiment/ox"
        else:
            self.fail(mutation)
        self.invoke(key, mutation in ("0700", "0755", "sticky-mapped-tmp"), override)


def make_test(key, mutation):
    def test(self):
        self.check_case(key, mutation)
    return test


for _key in KEYS:
    for _mutation in (
        "0700", "0755", "sticky-mapped-tmp", "unsafe-tmp", "file-owner", "ancestor-owner",
        "file-group-write", "file-other-write", "ancestor-group-write", "root-other-write",
        "not-executable", "setuid", "directory", "fifo", "missing", "hash", "file-symlink",
        "ancestor-symlink", "traversal", "dot-component", "non-directory-ancestor", "relative",
        "outside",
    ):
        setattr(ArtifactBoundaryTests, "test_" + _key + "_" + _mutation.replace("-", "_"),
                make_test(_key, _mutation))


if __name__ == "__main__":
    unittest.main(verbosity=2)
