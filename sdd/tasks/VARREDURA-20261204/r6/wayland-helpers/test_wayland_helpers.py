"""Pin all Wayland helpers before either launcher entry point creates effects."""

import contextlib
import hashlib
import importlib.machinery
import importlib.util
import inspect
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
if os.environ.get("OX_WAYLAND_ORIGINAL") == "1":
    SOURCE = Path(__file__).parent / "originals/run_native.py.txt"
NAMES = ("local-task", "task-oracle", "held-task-oracle")


def fixture_artifact(root):
    directory = root / "normal"
    directory.mkdir(parents=True)
    binary = directory / "ox"
    binary.write_bytes(b"bound app fixture, never executed\n")
    binary.chmod(0o700)
    artifact = {
        "native_app_binary": str(binary),
        "native_app_binary_sha256": hashlib.sha256(binary.read_bytes()).hexdigest(),
        "app_binary": str(root / "unused-instrumental/ox"),
        "wayland_helpers": {},
    }
    for name in NAMES:
        helper = directory / name
        helper.write_bytes((name + ": bound fixture, never executed\n").encode())
        helper.chmod(0o700)
        artifact["wayland_helpers"][name] = {
            "path": str(helper), "sha256": hashlib.sha256(helper.read_bytes()).hexdigest(),
        }
    return artifact


class WaylandHelperTests(unittest.TestCase):
    def setUp(self):
        loader = importlib.machinery.SourceFileLoader("wayland_launcher", str(SOURCE))
        spec = importlib.util.spec_from_loader(loader.name, loader)
        self.module = importlib.util.module_from_spec(spec)
        with mock.patch.object(sys, "dont_write_bytecode", True):
            loader.exec_module(self.module)
        temporary = tempfile.TemporaryDirectory(prefix="ox-wayland-helpers-")
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.artifact = fixture_artifact(self.root)
        self.directory = self.root / "normal"
        self.binary = self.directory / "ox"
        self.runtime = self.root / "runtime"
        self.runtime.mkdir()
        self.output = self.root / "output"

    def invoke(self, entry, accepted, override=None, during_probe=None, before_link=None):
        artifact_file = self.root / "artifact.json"
        artifact_file.write_text(json.dumps(self.artifact))
        real_lstat = Path.lstat
        real_link = os.link

        def fixture_lstat(path):
            info = real_lstat(path)
            if override is not None and path == override[0]:
                fields = list(info)
                fields[override[1]] = override[2]
                return os.stat_result(fields)
            return info

        def fixture_link(source, target):
            if before_link is not None:
                before_link(source)
            return real_link(source, target)

        probe = mock.Mock(side_effect=during_probe)
        bus = {"stop": mock.Mock()}
        runtime = mock.Mock(return_value=contextlib.nullcontext(self.runtime))
        mutter = {"runtime_directory": runtime}
        loader = mock.Mock(side_effect=[bus, mutter, {"probe": probe}] if entry == "main"
                           else [{"probe": probe}])
        with (
            mock.patch.object(sys, "argv", ["run_native", str(artifact_file), str(self.output),
                                           "wayland", "journey"]),
            mock.patch.object(Path, "lstat", fixture_lstat),
            mock.patch("runpy.run_path", loader),
            mock.patch("resource.setrlimit"),
            mock.patch("subprocess.Popen") as popen,
            mock.patch("subprocess.run") as run,
            mock.patch("os.link", side_effect=fixture_link) as link,
            mock.patch.dict(os.environ),
            mock.patch.object(self.module, "private_mutter",
                              return_value=contextlib.nullcontext({})) as compositor,
        ):
            def invoke():
                if entry == "main":
                    self.module.main()
                else:
                    args = [self.runtime, self.output, {}, self.binary, bus["stop"]]
                    if "artifact" in inspect.signature(self.module.wayland_journey).parameters:
                        args.append(self.artifact)
                    self.module.wayland_journey(*args)

            if accepted:
                invoke()
                probe.assert_called_once()
                self.assertEqual(link.call_count, 4)
                for name in ("ox", *NAMES):
                    target = self.runtime / "fixture-repo/application/target/debug" / name
                    self.assertEqual(target.stat().st_ino, (self.directory / name).stat().st_ino)
            else:
                with self.assertRaises((ValueError, OSError)):
                    invoke()
                if during_probe is None and before_link is None:
                    self.assertFalse(self.output.exists())
                    self.assertFalse((self.runtime / "fixture-repo").exists())
                    loader.assert_not_called()
                    runtime.assert_not_called()
                    compositor.assert_not_called()
                    link.assert_not_called()
                if during_probe is None:
                    probe.assert_not_called()
                if before_link is not None:
                    self.assertEqual(link.call_count, 1)
                    self.assertEqual(link.call_args.args[0], self.binary)
            popen.assert_not_called()
            run.assert_not_called()

    def check_case(self, name, mutation, entry):
        helper = self.directory / name
        binding = self.artifact["wayland_helpers"][name]
        override = None
        if mutation in ("0700", "0755", "0500"):
            mode = int(mutation, 8)
            self.directory.chmod(mode)
            self.binary.chmod(mode)
            for other in NAMES:
                (self.directory / other).chmod(mode)
        elif mutation == "app-only":
            self.artifact["app_binary"] = self.artifact.pop("native_app_binary")
            self.artifact["app_binary_sha256"] = self.artifact.pop("native_app_binary_sha256")
        elif mutation == "missing-map":
            self.artifact.pop("wayland_helpers")
        elif mutation == "missing-helper":
            del self.artifact["wayland_helpers"][name]
        elif mutation == "extra-helper":
            self.artifact["wayland_helpers"]["unbound"] = dict(binding)
        elif mutation == "missing-hash":
            del binding["sha256"]
        elif mutation == "altered-hash":
            binding["sha256"] = "0" * 64
        elif mutation == "altered-bytes":
            helper.write_bytes(b"substituted helper bytes\n")
        elif mutation == "owner":
            override = (helper, stat.ST_UID, os.getuid() + 1)
        elif mutation == "ancestor-owner":
            override = (self.directory, stat.ST_UID, os.getuid() + 1)
        elif mutation == "group-write":
            helper.chmod(0o770)
        elif mutation == "other-write":
            helper.chmod(0o707)
        elif mutation == "ancestor-write":
            self.directory.chmod(0o770)
        elif mutation == "not-executable":
            helper.chmod(0o600)
        elif mutation == "setuid":
            helper.chmod(0o4700)
        elif mutation == "setgid":
            helper.chmod(0o2700)
        elif mutation == "symlink":
            helper.unlink()
            helper.symlink_to(self.binary)
        elif mutation == "ancestor-symlink":
            alias = self.root / "alias"
            alias.symlink_to(self.directory, target_is_directory=True)
            binding["path"] = str(alias / name)
        elif mutation == "directory":
            helper.unlink()
            helper.mkdir()
        elif mutation == "fifo":
            helper.unlink()
            os.mkfifo(helper)
        elif mutation == "missing-file":
            helper.unlink()
        elif mutation == "wrong-path":
            binding["path"] = str(self.directory / "wrong-name")
        elif mutation == "traversal":
            binding["path"] = str(self.directory / ".." / "normal" / name)
        elif mutation == "extra-field":
            binding["fallback"] = str(helper)
        else:
            self.fail(mutation)
        self.invoke(entry, mutation in ("0700", "0755", "0500", "app-only"), override)

    def test_postcheck_detects_probe_substitution(self):
        def change(*_args):
            (self.directory / "local-task").write_bytes(b"changed during probe\n")
        self.invoke("direct", False, during_probe=change)

    def test_recheck_before_link_detects_substitution_after_mkdir(self):
        changed = False

        def change(source):
            nonlocal changed
            if not changed and source == self.binary:
                (self.directory / "local-task").write_bytes(b"changed after fixture reservation\n")
                changed = True
        self.invoke("direct", False, before_link=change)


def make_test(name, mutation, entry):
    def test(self):
        self.check_case(name, mutation, entry)
    return test


for _name in NAMES:
    for _mutation in (
        "0700", "0755", "0500", "app-only", "missing-map", "missing-helper", "extra-helper", "missing-hash",
        "altered-hash", "altered-bytes", "owner", "ancestor-owner", "group-write", "other-write",
        "ancestor-write", "not-executable", "setuid", "setgid", "symlink", "ancestor-symlink",
        "directory", "fifo", "missing-file", "wrong-path", "traversal", "extra-field",
    ):
        for _entry in ("main", "direct"):
            setattr(WaylandHelperTests,
                    "test_" + _name.replace("-", "_") + "_" + _mutation.replace("-", "_") + "_" + _entry,
                    make_test(_name, _mutation, _entry))


if __name__ == "__main__":
    unittest.main(verbosity=2)
