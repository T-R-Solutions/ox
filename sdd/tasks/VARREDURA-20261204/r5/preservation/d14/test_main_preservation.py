"""Run the complete D14 entry points against nominal, disposable inputs."""

import argparse
import contextlib
import difflib
import hashlib
import io
import json
import runpy
import subprocess
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

IMPLEMENTATION = Path(__file__).resolve().parents[4] / "INTEGRACAO-D14-20261202/implementation"
SOURCE = IMPLEMENTATION / "oxd14-build.py"
CONSUMER = IMPLEMENTATION / "oxd14-preserve-lock.py"
BINARY_NAMES = ("ox", "local-task", "task-oracle", "held-task-oracle")


@contextlib.contextmanager
def fixture():
    with tempfile.TemporaryDirectory(prefix="ox-d14-main-") as directory:
        root = Path(directory)
        app = root / "application"
        output = root / "sdd/tasks/INTEGRACAO-D14-20261202/implementation"
        target = app / "target/ox-d14-normal/debug"
        for path in (app, output, target, root / "cargo-home", output.parent / "preflight"):
            path.mkdir(parents=True, mode=0o700, exist_ok=True)
        base = 'version = 4\n' + "".join(
            f'[[package]]\nname = "{name}"\nversion = "1.0.0"\nsource = "base"\n'
            for name in ("one", "two", "three")
        )
        (app / "Cargo.lock").write_text(base)
        (app / "Cargo.toml").write_text("[workspace]\n")
        (app / "rust-toolchain.toml").write_text('[toolchain]\nchannel = "fixture"\n')
        (output.parent / "preflight/application__Cargo.lock").write_text(base)
        # Project only the four fixed roots. No code or control flow is replaced.
        projected = SOURCE.read_text()
        for old, new in (
            ("/home/rodrigo/Projetos/ox", str(root)),
            ("/tmp/oxd14-build", str(root / "work")),
            ("/tmp/oxd14-frozen", str(root / "frozen")),
            ("/tmp/oxd14-cargo-home", str(root / "cargo-home")),
        ):
            if projected.count(old) != 1:
                raise AssertionError(f"Unexpected root binding: {old}")
            projected = projected.replace(old, new)
        builder = root / "oxd14-build.py"
        builder.write_text(projected)
        consumer = root / "oxd14-preserve-lock.py"
        consumer.write_bytes(CONSUMER.read_bytes())
        yield SimpleNamespace(
            root=root, app=app, output=output, target=target, base=base,
            builder=builder, consumer=consumer, calls=[], builds=0,
        )


def execute(state, consumer=False, failure=None):
    def child(args, **kwargs):
        state.calls.append(args)
        if args[:2] == ["cargo", "update"]:
            (state.app / "Cargo.lock").write_text(state.base.replace('"base"', '"resolver"'))
        if args[:2] == ["cargo", "build"]:
            state.builds += 1
            for name in BINARY_NAMES:
                (state.target / name).write_bytes(f"phase{state.builds} {name}".encode())
        kwargs["stdout"].write(b"controlled stdout\n")
        kwargs["stderr"].write(b"controlled stderr\n")
        return SimpleNamespace(returncode=7 if args[:2] == failure else 0)

    with (
        mock.patch.object(subprocess, "run", side_effect=child),
        contextlib.redirect_stdout(io.StringIO()),
    ):
        return runpy.run_path(str(state.consumer if consumer else state.builder), run_name="__main__")


class MainPreservationTests(unittest.TestCase):
    def test_each_existing_diff_kind_prevents_every_child_and_lock_change(self):
        for kind in ("file", "directory", "live-symlink", "dangling-symlink"):
            with self.subTest(kind=kind), fixture() as state:
                diff = state.output / "build-lock.diff"
                target = state.root / "retained"
                if kind == "file":
                    diff.write_bytes(b"retained diff\x00\xff")
                elif kind == "directory":
                    diff.mkdir()
                else:
                    if kind == "live-symlink":
                        target.write_bytes(b"retained target\x00\xff")
                    diff.symlink_to(target)
                lock = (state.app / "Cargo.lock").read_bytes()
                with self.assertRaises(FileExistsError):
                    execute(state)
                self.assertEqual(state.calls, [])
                self.assertEqual((state.app / "Cargo.lock").read_bytes(), lock)
                self.assertEqual(list(state.output.iterdir()), [diff])
                if kind == "file":
                    self.assertEqual(diff.read_bytes(), b"retained diff\x00\xff")
                elif kind == "directory":
                    self.assertTrue(diff.is_dir())
                else:
                    self.assertEqual(diff.readlink(), target)
                    if kind == "live-symlink":
                        self.assertEqual(target.read_bytes(), b"retained target\x00\xff")
                    else:
                        self.assertFalse(target.exists())

    def test_concurrent_creation_at_reservation_prevents_child_and_preserves_bytes(self):
        with fixture() as state:
            diff = state.output / "build-lock.diff"
            lock = (state.app / "Cargo.lock").read_bytes()
            original_open = Path.open

            def collide(path, mode="r", *args, **kwargs):
                if path == diff and mode in ("x", "w"):
                    with original_open(path, "xb") as stream:
                        stream.write(b"concurrent diff\x00\xff")
                return original_open(path, mode, *args, **kwargs)

            with mock.patch.object(Path, "open", collide), self.assertRaises(FileExistsError):
                execute(state)
            self.assertEqual(state.calls, [])
            self.assertEqual((state.app / "Cargo.lock").read_bytes(), lock)
            self.assertEqual(diff.read_bytes(), b"concurrent diff\x00\xff")

    def test_completed_main_refuses_repeat_before_child_or_lock_changes(self):
        with fixture() as state:
            execute(state)
            before = {path.name: path.read_bytes() for path in state.output.iterdir()}
            lock = (state.app / "Cargo.lock").read_bytes()
            state.calls.clear()
            with self.assertRaises(FileExistsError):
                execute(state)
            self.assertEqual(state.calls, [])
            self.assertEqual((state.app / "Cargo.lock").read_bytes(), lock)
            self.assertEqual({path.name: path.read_bytes() for path in state.output.iterdir()}, before)

    def test_update_failure_retains_reserved_diff_and_raw_failure_without_freeze(self):
        with fixture() as state:
            with self.assertRaises(SystemExit) as raised:
                execute(state, failure=["cargo", "update"])
            self.assertEqual(raised.exception.code, 7)
            self.assertEqual((state.output / "build-lock.diff").read_bytes(), b"")
            self.assertEqual((state.output / "build-update-lock.stdout").read_bytes(), b"controlled stdout\n")
            receipt = json.loads((state.output / "build-update-lock.json").read_bytes())
            self.assertEqual(receipt["exit"], 7)
            self.assertFalse((state.output / "build-normal-freeze.json").exists())

    def test_both_real_entry_points_preserve_initial_and_final_consumer_contract(self):
        with fixture() as state:
            execute(state)
            lock = (state.app / "Cargo.lock").read_bytes()
            initial_receipt = (state.output / "build-normal-freeze.json").read_bytes()
            initial_diff = (state.output / "build-lock.diff").read_bytes()
            expected_diff = "".join(difflib.unified_diff(
                state.base.splitlines(True), lock.decode().splitlines(True),
                fromfile="before/Cargo.lock", tofile="after/Cargo.lock",
            )).encode()
            self.assertEqual(initial_diff, expected_diff)
            self.assertTrue(initial_diff)
            execute(state, consumer=True)
            self.assertEqual((state.output / "build-resolver-lock.snapshot").read_bytes(), lock)
            self.assertEqual((state.output / "build-normal-initial-resolver-freeze.json").read_bytes(), initial_receipt)
            self.assertEqual((state.output / "build-lock-initial-resolver.diff").read_bytes(), initial_diff)
            self.assertEqual((state.output / "build-lock.diff").read_bytes(), b"")
            self.assertEqual((state.app / "Cargo.lock").read_text(), state.base)
            final = json.loads((state.output / "build-normal-freeze.json").read_bytes())
            self.assertTrue(final["frozen_before_native_or_test"])
            self.assertEqual(final["artifacts"], [])
            for name in BINARY_NAMES:
                original = state.root / "frozen/normal-initial-resolver" / name
                current = state.root / "frozen/normal" / name
                self.assertEqual(original.read_bytes(), f"phase1 {name}".encode())
                self.assertEqual(current.read_bytes(), f"phase2 {name}".encode())
                self.assertEqual(final["binaries"][str(current)], hashlib.sha256(current.read_bytes()).hexdigest())
            self.assertEqual(len(state.calls), 7)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument("--source", type=Path, default=SOURCE)
    options, remaining = parser.parse_known_args()
    SOURCE = options.source
    unittest.main(argv=[__file__, *remaining])
