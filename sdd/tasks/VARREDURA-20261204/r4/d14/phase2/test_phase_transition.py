"""Check the D14 two-phase transition using private inputs and controlled children."""

import argparse
import contextlib
import hashlib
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

IMPLEMENTATION = Path(__file__).resolve().parents[4] / (
    "INTEGRACAO-D14-20261202/implementation"
)
SOURCE = IMPLEMENTATION / "oxd14-preserve-lock.py"
BINARY_NAMES = ("ox", "local-task", "task-oracle", "held-task-oracle")
NEW_OUTPUTS = (
    "build-resolver-lock.snapshot",
    "build-normal-initial-resolver-freeze.json",
    "build-lock-initial-resolver.diff",
    "build-normal-final-pre-inputs.json",
    "build-normal-final-post-inputs.json",
    "dependencies-metadata-preserved.stdout",
    "dependencies-metadata-preserved.stderr",
    "dependencies-metadata-preserved.json",
    "build-normal-final.stdout",
    "build-normal-final.stderr",
    "build-normal-final.json",
)


def files_below(root):
    contents = {}
    for path in root.rglob("*"):
        if path.is_symlink():
            contents[str(path.relative_to(root))] = ("symlink", str(path.readlink()))
        elif path.is_file():
            contents[str(path.relative_to(root))] = path.read_bytes()
        else:
            contents[str(path.relative_to(root))] = "directory"
    return contents


@contextlib.contextmanager
def fixture(recovery=None):
    with tempfile.TemporaryDirectory(prefix="ox-d14-phase-test-") as directory:
        root = Path(directory)
        app = root / "application"
        output = root / "task/implementation"
        frozen = root / "frozen"
        target = app / "target/debug"
        for path in (app, output, frozen, target, output.parent / "preflight"):
            path.mkdir(mode=0o700, parents=True, exist_ok=True)
        base = 'version = 4\n' + "".join(
            f'[[package]]\nname = "{name}"\nversion = "1.0.0"\nsource = "base"\n'
            for name in ("one", "two", "three")
        )
        initial_lock = base.replace('source = "base"', 'source = "resolver"').encode()
        if recovery is not None:
            initial_lock = recovery["lock"]
        (app / "Cargo.lock").write_bytes(initial_lock)
        (app / "Cargo.toml").write_text("[workspace]\n")
        (app / "rust-toolchain.toml").write_text('[toolchain]\nchannel = "fixture"\n')
        (output.parent / "preflight/application__Cargo.lock").write_text(base)
        for name in BINARY_NAMES:
            binary = ("initial " + name).encode()
            if recovery is not None:
                binary = recovery["binaries"][name]
            (target / name).write_bytes(binary)
        private_directory = SimpleNamespace(st_mode=stat.S_IFDIR | 0o700, st_uid=os.getuid())
        with (
            mock.patch.object(Path, "mkdir"),
            mock.patch.object(Path, "lstat", return_value=private_directory),
        ):
            builder = runpy.run_path(str(IMPLEMENTATION / "oxd14-build.py"), run_name="module")
        overrides = {
            "APP": app, "OUT": output, "FROZEN": frozen,
            "ENV": {"CARGO_TARGET_DIR": str(target.parent), "TMPDIR": str(root)},
        }
        builder.update(overrides)
        builder["run"].__globals__.update(overrides)
        builder["run"].__defaults__ = (app, None)
        builder["freeze_normal"]("")
        initial_receipt = (output / "build-normal-freeze.json").read_bytes()
        initial_diff = b"initial resolver diff\n"
        if recovery is not None:
            initial_diff = recovery["diff"]
        (output / "build-lock.diff").write_bytes(initial_diff)
        scripts = root / "scripts"
        scripts.mkdir()
        caller = scripts / "oxd14-preserve-lock.py"
        caller.write_bytes(SOURCE.read_bytes())
        builder_path = scripts / "oxd14-build.py"
        builder_path.write_bytes((IMPLEMENTATION / "oxd14-build.py").read_bytes())
        yield SimpleNamespace(
            root=root, app=app, output=output, frozen=frozen, target=target,
            base=base, initial_lock=initial_lock, initial_receipt=initial_receipt,
            initial_diff=initial_diff, caller=caller, builder_path=builder_path,
            builder=builder, calls=[],
        )


def execute_transition(state, failure=None):
    real_run_path = runpy.run_path
    process_module = state.builder["subprocess"]
    real_subprocess_run = process_module.run

    def load_builder(path, **kwargs):
        if Path(path) != state.builder_path:
            raise AssertionError(f"Unexpected module load: {path}")
        return state.builder

    def controlled_child(args, **kwargs):
        state.calls.append(args)
        if args[:2] == ["cargo", "metadata"]:
            phase = "metadata"
        elif args[:2] == ["cargo", "build"]:
            phase = "build"
            if failure != phase:
                for name in BINARY_NAMES:
                    (state.target / name).write_bytes(("final " + name).encode())
        else:
            raise AssertionError(f"Unexpected command: {args}")
        code = 7 if failure == phase else 0
        command = [
            "/usr/bin/python3", "-I", "-S", "-c",
            "import sys\nprint('controlled stdout')\n"
            "print('controlled stderr', file=sys.stderr)\n"
            "raise SystemExit(int(sys.argv[1]))\n", str(code),
        ]
        return real_subprocess_run(command, **kwargs)

    with (
        mock.patch.object(runpy, "run_path", side_effect=load_builder),
        mock.patch.object(process_module, "run", side_effect=controlled_child),
        contextlib.redirect_stdout(io.StringIO()),
    ):
        return real_run_path(str(state.caller), run_name="__main__")


class PhaseTransitionTests(unittest.TestCase):
    def assert_initial_archived(self, state):
        self.assertEqual(
            (state.output / "build-normal-initial-resolver-freeze.json").read_bytes(),
            state.initial_receipt,
        )
        self.assertEqual(
            (state.output / "build-lock-initial-resolver.diff").read_bytes(),
            state.initial_diff,
        )
        self.assertEqual(
            (state.output / "build-resolver-lock.snapshot").read_bytes(),
            state.initial_lock,
        )
        for name in BINARY_NAMES:
            self.assertEqual(
                (state.frozen / "normal-initial-resolver" / name).read_bytes(),
                ("initial " + name).encode(),
            )

    def test_both_phases_keep_initial_bytes_and_publish_final_consumer_name(self):
        with fixture() as state:
            execute_transition(state)
            self.assert_initial_archived(state)
            receipt = json.loads((state.output / "build-normal-freeze.json").read_text())
            for name in BINARY_NAMES:
                path = state.frozen / "normal" / name
                self.assertEqual(path.read_bytes(), ("final " + name).encode())
                self.assertEqual(receipt["binaries"][str(path)], hashlib.sha256(path.read_bytes()).hexdigest())
            self.assertEqual((state.app / "Cargo.lock").read_text(), state.base)
            self.assertEqual(len(state.calls), 2)

    def test_every_existing_output_refuses_before_lock_artifact_or_child_changes(self):
        for name in NEW_OUTPUTS:
            with self.subTest(name=name), fixture() as state:
                (state.output / name).write_bytes(b"existing phase evidence")
                before = files_below(state.root)
                with self.assertRaises(FileExistsError):
                    execute_transition(state)
                self.assertEqual(files_below(state.root), before)
                self.assertEqual(state.calls, [])

    def test_existing_archive_directory_refuses_without_changes(self):
        with fixture() as state:
            (state.frozen / "normal-initial-resolver").mkdir()
            before = files_below(state.root)
            with self.assertRaises(FileExistsError):
                execute_transition(state)
            self.assertEqual(files_below(state.root), before)
            self.assertEqual(state.calls, [])

    def test_dangling_output_symlink_refuses_without_following_or_child(self):
        with fixture() as state:
            path = state.output / "build-normal-final.json"
            path.symlink_to(state.root / "missing")
            before = files_below(state.root)
            with self.assertRaises(FileExistsError):
                execute_transition(state)
            self.assertEqual(files_below(state.root), before)
            self.assertEqual(state.calls, [])

    def test_metadata_failure_keeps_initial_package_and_failed_attempt(self):
        with fixture() as state:
            with self.assertRaises(SystemExit) as raised:
                execute_transition(state, failure="metadata")
            self.assertEqual(raised.exception.code, 7)
            self.assert_initial_archived(state)
            self.assertFalse((state.output / "build-normal-freeze.json").exists())
            self.assertFalse((state.frozen / "normal").exists())
            result = json.loads((state.output / "dependencies-metadata-preserved.json").read_text())
            self.assertEqual(result["exit"], 7)
            before = files_below(state.root)
            with self.assertRaises(FileExistsError):
                execute_transition(state)
            self.assertEqual(files_below(state.root), before)

    def test_build_failure_keeps_initial_package_and_failed_attempt(self):
        with fixture() as state:
            with self.assertRaises(SystemExit) as raised:
                execute_transition(state, failure="build")
            self.assertEqual(raised.exception.code, 7)
            self.assert_initial_archived(state)
            self.assertFalse((state.output / "build-normal-freeze.json").exists())
            self.assertFalse((state.frozen / "normal").exists())
            result = json.loads((state.output / "build-normal-final.json").read_text())
            self.assertEqual(result["exit"], 7)
            self.assertTrue((state.output / "build-normal-final-pre-inputs.json").is_file())

    def test_successful_transition_cannot_be_repeated(self):
        with fixture() as state:
            execute_transition(state)
            before = files_below(state.root)
            with self.assertRaises(FileExistsError):
                execute_transition(state)
            self.assertEqual(files_below(state.root), before)

    def test_failed_phases_can_seed_a_new_package_without_changing_failed_attempt(self):
        for phase in ("metadata", "build"):
            with self.subTest(phase=phase), fixture() as failed:
                with self.assertRaises(SystemExit):
                    execute_transition(failed, failure=phase)
                before = files_below(failed.root)
                recovery = {
                    "lock": (failed.output / "build-resolver-lock.snapshot").read_bytes(),
                    "diff": (failed.output / "build-lock-initial-resolver.diff").read_bytes(),
                    "binaries": {
                        name: (failed.frozen / "normal-initial-resolver" / name).read_bytes()
                        for name in BINARY_NAMES
                    },
                }
                with fixture(recovery=recovery) as resumed:
                    execute_transition(resumed)
                    self.assert_initial_archived(resumed)
                    self.assertEqual((resumed.app / "Cargo.lock").read_text(), resumed.base)
                    self.assertEqual(len(resumed.calls), 2)
                self.assertEqual(files_below(failed.root), before)

    def test_changed_initial_binary_refuses_before_archiving_or_lock_mutation(self):
        with fixture() as state:
            (state.frozen / "normal/ox").write_bytes(b"changed after initial freeze")
            before = files_below(state.root)
            with self.assertRaises(ValueError):
                execute_transition(state)
            self.assertEqual(files_below(state.root), before)
            self.assertEqual(state.calls, [])

    def test_final_diff_collision_preserves_both_initial_and_competing_evidence(self):
        with fixture() as state:
            original_open = Path.open
            destination = state.output / "build-lock.diff"

            def collide(path, mode="r", *args, **kwargs):
                if path == destination and mode == "x":
                    with original_open(path, "xb") as stream:
                        stream.write(b"concurrent final diff")
                return original_open(path, mode, *args, **kwargs)

            with mock.patch.object(Path, "open", collide):
                with self.assertRaises(FileExistsError):
                    execute_transition(state)
            self.assert_initial_archived(state)
            self.assertEqual(destination.read_bytes(), b"concurrent final diff")
            self.assertTrue((state.output / "build-normal-freeze.json").is_file())

    def test_concurrent_receipt_archive_cannot_replace_competing_file(self):
        with fixture() as state:
            original_link = os.link
            archive = state.output / "build-normal-initial-resolver-freeze.json"

            def collide(source, destination, **kwargs):
                if destination == archive:
                    archive.write_bytes(b"concurrent archive")
                return original_link(source, destination, **kwargs)

            with mock.patch.object(os, "link", side_effect=collide):
                with self.assertRaises(FileExistsError):
                    execute_transition(state)
            self.assertEqual(archive.read_bytes(), b"concurrent archive")
            self.assertEqual((state.output / "build-normal-freeze.json").read_bytes(), state.initial_receipt)
            self.assertEqual((state.app / "Cargo.lock").read_bytes(), state.initial_lock)
            self.assertEqual(state.calls, [])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument("--source", type=Path, default=SOURCE)
    options, remaining = parser.parse_known_args()
    SOURCE = options.source
    unittest.main(argv=[__file__, *remaining])
