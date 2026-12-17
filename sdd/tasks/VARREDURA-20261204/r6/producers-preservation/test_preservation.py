"""Controlled complete producer paths; no real Cargo, patch, formatter or GUI."""

import argparse
import contextlib
import difflib
import hashlib
import importlib.machinery
import importlib.util
import io
import json
import os
import runpy
import shutil
import stat
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

TASKS = Path(__file__).resolve().parents[3]
F0 = TASKS / "FECHAMENTO-F0-20261201/r3/candidate/build.py"
D14 = TASKS / "INTEGRACAO-D14-20261202/implementation/oxd14-instrument.py"
HELPERS = ("local-task", "task-oracle", "held-task-oracle")
BINARIES = ("ox", *HELPERS, "local-agent", "local-oracle", "local-plugin")
ARCHIVE = Path("/tmp/oxd14-cargo-home/registry/cache/index.crates.io-1949cf8c6b5b557f/iced_winit-0.14.1.crate")
ARCHIVE_HASH = "7589888c8e951899cc688247a69933bb7a0511f0b4b2e122ac3fcd5dacb37f72"
NATIVE = '''fn launch() -> Result<(App, RustConnection, Window)> {
launch_binary(std::path::Path::new(env!("CARGO_BIN_EXE_ox")))
let built = std::path::Path::new(env!("CARGO_BIN_EXE_ox"))
        .parent()
}
'''
COMPOSITOR = '''        let damage = damage::group(
            damage,
            Rectangle::with_size(viewport.logical_size()),
        );
'''


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load(path, name="fixture_producer"):
    loader = importlib.machinery.SourceFileLoader(name, str(path))
    module = importlib.util.module_from_spec(importlib.util.spec_from_loader(name, loader))
    with mock.patch.object(sys, "dont_write_bytecode", True):
        loader.exec_module(module)
    return module


def contents(root):
    result = {}
    pending = [root]
    while pending:
        for path in pending.pop().iterdir():
            info = path.lstat()
            relative = str(path.relative_to(root))
            if stat.S_ISLNK(info.st_mode):
                result[relative] = ("link", os.readlink(path))
            elif stat.S_ISDIR(info.st_mode):
                result[relative] = "directory"
                pending.append(path)
            elif stat.S_ISREG(info.st_mode):
                result[relative] = path.read_bytes()
            else:
                raise AssertionError("Unexpected fixture type")
    return result


def f0_outputs(root, out, operation="build", variant="A"):
    if operation == "patch":
        return [out / name for name in ("C-union-format.log", "C-union-format.json", "union-compositor.diff")]
    native = [out / f"{variant}-{name}" for name in ("native-format.log", "native-format.json", "native.diff")]
    if operation == "native":
        return native
    records = [out / f"{variant}-{label}.{suffix}" for label in ("resolve", "metadata", "build", "native-compile")
               for suffix in ("log", "json")]
    records += [out / f"{variant}-lock.diff", *native, out / f"{variant}-artifact.json"]
    return records + [root / variant / "frozen" / name for name in (*BINARIES, "native-desktop")]


@contextlib.contextmanager
def f0_fixture(operation="build", failure=None):
    with tempfile.TemporaryDirectory(prefix="ox-producer-f0-") as directory:
        root = Path(directory)
        clones = root / "clones"
        out = root / "repo/sdd/tasks/fixture/r3/candidate"
        out.mkdir(parents=True)
        target = root / "target"
        (target / "debug").mkdir(parents=True)
        task = out.parents[1]
        (task / "client").mkdir()
        native = root / "native-test"
        native.write_bytes(b"native test fixture")
        old = root / "collector"
        old.write_bytes(b"collector fixture")
        (task / "client/x11-union-artifact.json").write_text(json.dumps({"test_binary": str(old), "test_binary_sha256": digest(old)}))
        inputs = []
        for variant in "ABC":
            app = clones / variant / "application"
            app.mkdir(parents=True)
            (app / "Cargo.lock").write_text("version = 4\n")
            desktop = app / "crates/ox-app/tests/desktop.rs"
            desktop.parent.mkdir(parents=True)
            desktop.write_text(NATIVE)
            inputs.extend((app / "Cargo.lock", desktop))
        compositor = clones / "C/iced_tiny_skia-0.14.0/src/window/compositor.rs"
        compositor.parent.mkdir(parents=True)
        compositor.write_text(COMPOSITOR)
        inputs.append(compositor)
        for name in BINARIES:
            binary = target / "debug" / name
            binary.write_bytes(("frozen " + name).encode())
            binary.chmod(0o700)
        code = F0.read_text()
        literal = "/tmp/ox-f0-union-20261201-0ghmbk1h/application/target"
        if code.count(literal) != 1:
            raise AssertionError("Unexpected fixed target binding")
        script = out / "build.py"
        script.write_text(code.replace(literal, str(target)))
        (out / "location.json").write_text(json.dumps({"root": str(clones)}))
        with mock.patch.dict(os.environ, {"RUSTFLAGS": "", "RUSTC_WRAPPER": "", "RUSTC_WORKSPACE_WRAPPER": ""}):
            module = load(script)
        state = SimpleNamespace(root=root, clones=clones, out=out, module=module, effects=[], inputs=inputs,
                                outputs=f0_outputs(clones, out, operation), script=script)

        def child(command, **kwargs):
            state.effects.append(command)
            label = "format" if command[0] == "rustfmt" else command[1]
            if command[:2] == ["cargo", "update"]:
                lock = kwargs["cwd"] / "Cargo.lock"
                lock.write_text(lock.read_text() + "# controlled update\n")
            raw = b"controlled raw\x00\n"
            if command[:2] == ["cargo", "test"]:
                raw = (json.dumps({"reason": "compiler-artifact", "executable": str(native),
                                   "target": {"name": "desktop"}}) + "\n").encode()
            kwargs["stdout"].write(raw)
            return SimpleNamespace(returncode=7 if failure == label else 0)

        state.call = {"build": lambda: module.build("A"), "native": lambda: module.instrument_native("A"),
                      "patch": module.patch_union}[operation]
        with mock.patch.object(subprocess, "run", side_effect=child), contextlib.redirect_stdout(io.StringIO()):
            yield state


def d14_outputs(out, frozen):
    paths = [out / name for name in ("build-instrumental-geometry.diff", "build-instrumental-pre-inputs.json",
             "build-instrumental-freeze.json", "build-native-artifacts.json", "build-artifact.json",
             "build-instrumental-post-inputs.json")]
    paths += [out / (name + suffix) for name in ("build-instrumental-update", "build-instrumental-metadata",
              "build-instrumental", "build-native-tests") for suffix in (".stdout", ".stderr", ".json")]
    paths += [frozen / "instrumental" / name for name in ("ox", *HELPERS, "f0_collector")]
    return paths + [frozen / "normal/desktop", frozen / "artifact.json"]


@contextlib.contextmanager
def d14_fixture(failure=None):
    with tempfile.TemporaryDirectory(prefix="ox-producer-d14-") as directory:
        root = Path(directory)
        canonical = root / "canonical"
        app = canonical / "application"
        out = root / "records"
        frozen = root / "frozen"
        clone = root / "clone"
        for path in (app, out, frozen / "normal"):
            path.mkdir(parents=True)
        source_data = {
            "Cargo.toml": "[workspace]\n", "Cargo.lock": 'version = 4\n[[package]]\nname = "one"\nversion = "1"\n',
            "crates/ox-ui/src/desktop.rs": ".window_size((1280.0, 820.0))\n",
            "crates/ox-app/tests/desktop.rs": NATIVE,
        }
        inputs = []
        for relative, data in source_data.items():
            path = app / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(data)
            inputs.append(path)
        old = canonical / "sdd/tasks/FECHAMENTO-F0-20261201/client"
        old.mkdir(parents=True)
        (old / "x11-sampler-collector.after.rs").write_text("// controlled collector\n")
        target = app / "target/ox-d14-instrumental/debug"
        target.mkdir(parents=True)
        for name in ("ox", *HELPERS, "desktop", "f0_collector"):
            binary = target / name
            binary.write_bytes(("instrumental " + name).encode())
            binary.chmod(0o700)
        for name in ("ox", *HELPERS):
            binary = frozen / "normal" / name
            binary.write_bytes(("normal " + name).encode())
            binary.chmod(0o700)
        script = root / "oxd14-instrument.py"
        code = D14.read_text()
        if code.count('/tmp/oxd14-instrumental') != 1:
            raise AssertionError("Unexpected clone binding")
        script.write_text(code.replace('/tmp/oxd14-instrumental', str(clone)))
        builder = script.with_name("oxd14-build.py")
        builder.write_text("# controlled namespace, never executed\n")
        state = SimpleNamespace(root=root, canonical=canonical, app=app, out=out, frozen=frozen, clone=clone,
                                inputs=inputs, outputs=d14_outputs(out, frozen), effects=[], script=script)

        def sha(path):
            return ARCHIVE_HASH if path == ARCHIVE else digest(path)

        def snapshot():
            state.effects.append("snapshot")
            return {str(path): digest(path) for path in inputs}

        def artifacts(raw):
            return [json.loads(line) for line in raw.splitlines() if line.startswith("{")]

        def child(command, **kwargs):
            state.effects.append(command)
            if command[0] == "/usr/bin/patch":
                return SimpleNamespace(returncode=0, stdout="controlled patch\n", stderr="")
            raw = b"controlled stdout\x00\n"
            if command[:2] == ["cargo", "test"]:
                raw = "".join(json.dumps({"reason": "compiler-artifact", "executable": str(target / name),
                    "target": {"name": name}, "profile": {"test": True}}) + "\n" for name in ("desktop", "f0_collector")).encode()
            kwargs["stdout"].write(raw)
            kwargs["stderr"].write(b"controlled stderr\x00\xff\n")
            return SimpleNamespace(returncode=7 if failure == command[1] else 0)

        def save(name, value):
            with (out / name).open("x") as stream:
                stream.write(json.dumps(value) + "\n")

        def legacy_run(name, arguments, cwd=app, env=None):
            started = time.monotonic()
            with (out / (name + ".stdout")).open("xb") as a, (out / (name + ".stderr")).open("xb") as b:
                result = child(arguments, cwd=cwd, env=env, stdout=a, stderr=b)
            save(name + ".json", {
                "command": arguments, "cwd": str(cwd), "exit": result.returncode,
                "seconds": time.monotonic() - started,
                "env": {key: (env or {}).get(key) for key in (
                    "CARGO_HOME", "CARGO_TARGET_DIR", "TMPDIR", "RUSTFLAGS", "RUSTC_WRAPPER",
                    "RUSTC_WORKSPACE_WRAPPER", "CARGO_ENCODED_RUSTFLAGS", "OX_F0_BINARY"
                )},
            })
            if result.returncode:
                raise SystemExit(result.returncode)
            return (out / (name + ".stdout")).read_text()

        namespace = dict(APP=app, ENV={"CARGO_TARGET_DIR": str(app / "target/normal")}, FROZEN=frozen,
            OUT=out, Path=Path, ROOT=canonical, artifacts=artifacts, difflib=difflib, json=json, run=legacy_run,
            save=save, sha=sha, shutil=shutil, snapshot=snapshot, subprocess=subprocess, os=os, stat=stat, time=time)

        def builder_module(path, **kwargs):
            if Path(path) != builder:
                raise AssertionError(f"Unexpected module request: {path}")
            return namespace

        class ControlledTar:
            def __enter__(self):
                return self

            def __exit__(self, *args):
                return False

            def getmembers(self):
                return [SimpleNamespace(name="iced_winit-0.14.1/src/lib.rs", isfile=lambda: True, isdir=lambda: False)]

            def extractall(self, destination, **kwargs):
                path = destination / "iced_winit-0.14.1/src/lib.rs"
                path.parent.mkdir(parents=True)
                path.write_text("// controlled winit\n")

        def execute():
            return load(script)

        state.call = execute
        with (
            mock.patch.object(runpy, "run_path", side_effect=builder_module),
            mock.patch("tarfile.open", return_value=ControlledTar()),
            mock.patch.object(subprocess, "run", side_effect=child),
            contextlib.redirect_stdout(io.StringIO()),
        ):
            yield state


def collision_cases(test, factory, concurrent=False):
    with factory() as state:
        count = len(state.outputs)
    kinds = ("concurrent",) if concurrent else ("file", "directory", "live-link", "dangling-link")
    for index in range(count):
        for kind in kinds:
            with test.subTest(index=index, kind=kind), factory() as state:
                target = state.outputs[index]
                if not concurrent:
                    target.parent.mkdir(parents=True, exist_ok=True)
                linked = state.root / "retained-evidence"
                payload = b"retained evidence\x00\xff\r\n"
                if kind == "file":
                    target.write_bytes(payload)
                elif kind == "directory":
                    target.mkdir()
                elif kind.endswith("link"):
                    if kind == "live-link":
                        linked.write_bytes(payload)
                    target.symlink_to(linked)
                before = contents(state.root)
                source_bytes = {str(path): path.read_bytes() for path in state.inputs}
                original_open = Path.open

                def collide(path, mode="r", *args, selected=target, opener=original_open, data=payload, **kwargs):
                    if path == selected and mode.startswith(("x", "w")):
                        with opener(path, "xb") as stream:
                            stream.write(data)
                    return opener(path, mode, *args, **kwargs)

                patch = mock.patch.object(Path, "open", collide) if concurrent else contextlib.nullcontext()
                with patch, test.assertRaises(FileExistsError):
                    state.call()
                test.assertEqual(state.effects, [])
                test.assertEqual({str(path): path.read_bytes() for path in state.inputs}, source_bytes)
                if concurrent:
                    test.assertEqual(target.read_bytes(), payload)
                else:
                    test.assertEqual(contents(state.root), before)


class ProducerPreservationTests(unittest.TestCase):
    def test_existing_scratch_and_frozen_roots_prevent_all_effects(self):
        for producer, relative in (("f0", "frozen"), ("d14", "clone"), ("d14", "instrumental")):
            factory = f0_fixture if producer == "f0" else d14_fixture
            for kind in ("file", "directory", "live-link", "dangling-link"):
                with self.subTest(producer=producer, relative=relative, kind=kind), factory() as state:
                    path = (state.clones / "A/frozen" if producer == "f0" else
                            state.clone if relative == "clone" else state.frozen / "instrumental")
                    target = state.root / "retained-root"
                    if kind == "file":
                        path.write_bytes(b"retained root")
                    elif kind == "directory":
                        path.mkdir()
                    else:
                        if kind == "live-link":
                            target.mkdir()
                        path.symlink_to(target)
                    before = contents(state.root)
                    with self.assertRaises(FileExistsError):
                        state.call()
                    self.assertEqual(state.effects, [])
                    self.assertEqual(contents(state.root), before)

    def test_f0_existing_destinations(self):
        collision_cases(self, f0_fixture)

    def test_f0_concurrent_destinations_including_last(self):
        collision_cases(self, f0_fixture, concurrent=True)

    def test_f0_standalone_native_and_union_outputs(self):
        for operation in ("native", "patch"):
            def factory(selected=operation):
                return f0_fixture(selected)

            collision_cases(self, factory)
            collision_cases(self, factory, concurrent=True)
            with factory() as state:
                state.call()
                self.assertTrue(all(path.read_bytes() for path in state.outputs))

    def test_f0_success_preserves_artifact_metadata_modes_and_repeat(self):
        with f0_fixture() as state:
            state.call()
            artifact = json.loads((state.out / "A-artifact.json").read_bytes())
            self.assertEqual(artifact["variant"], "A")
            self.assertEqual(set(artifact["binary_sha256"]), set(BINARIES))
            self.assertEqual(artifact["wayland_helpers"], {name: {
                "path": str(state.clones / "A/frozen" / name),
                "sha256": digest(state.clones / "A/frozen" / name)} for name in HELPERS})
            self.assertEqual(artifact["app_binary"], artifact["native_app_binary"])
            self.assertEqual(artifact["native_env"], {"OX_F0_BINARY": artifact["app_binary"]})
            self.assertEqual(artifact["native_test_binary_sha256"], digest(Path(artifact["native_test_binary"])))
            self.assertEqual(len(state.effects), 5)
            self.assertTrue(all(path.read_bytes() for path in state.outputs))
            for name in BINARIES:
                self.assertEqual(stat.S_IMODE((state.clones / "A/frozen" / name).stat().st_mode), 0o700)
            before = contents(state.root)
            effects = list(state.effects)
            with self.assertRaises(FileExistsError):
                state.call()
            self.assertEqual(contents(state.root), before)
            self.assertEqual(state.effects, effects)

    def test_f0_batch_last_variant_collision_prevents_first_variant_effects(self):
        with f0_fixture() as state:
            target = state.out / "B-artifact.json"
            target.write_bytes(b"retained B")
            before = contents(state.root)
            with mock.patch.object(sys, "argv", [str(state.script), "A", "B"]), self.assertRaises(FileExistsError):
                load(state.script, "__main__")
            self.assertEqual(contents(state.root), before)
            self.assertEqual(state.effects, [])

    def test_d14_existing_destinations(self):
        collision_cases(self, d14_fixture)

    def test_d14_concurrent_destinations_including_last(self):
        collision_cases(self, d14_fixture, concurrent=True)

    def test_d14_success_preserves_artifact_helpers_fields_and_repeat(self):
        with d14_fixture() as state:
            state.call()
            artifact = json.loads((state.frozen / "artifact.json").read_bytes())
            self.assertEqual(json.loads((state.out / "build-artifact.json").read_bytes()), artifact)
            for key in ("app_binary", "test_binary", "native_app_binary", "native_test_binary"):
                self.assertEqual(artifact[key + "_sha256"], digest(Path(artifact[key])))
            self.assertEqual(artifact["wayland_helpers"], {name: {
                "path": str(state.frozen / "normal" / name),
                "sha256": digest(state.frozen / "normal" / name)} for name in HELPERS})
            freeze = json.loads((state.out / "build-instrumental-freeze.json").read_bytes())
            self.assertTrue(freeze["frozen_before_native_or_test"])
            self.assertEqual(len(freeze["binaries"]), 4)
            for label in ("build-instrumental-update", "build-instrumental-metadata", "build-instrumental", "build-native-tests"):
                record = json.loads((state.out / (label + ".json")).read_bytes())
                self.assertEqual(record["exit"], 0)
                self.assertIn("seconds", record)
                self.assertIn("env", record)
            before = contents(state.root)
            effects = list(state.effects)
            with self.assertRaises(FileExistsError):
                state.call()
            self.assertEqual(contents(state.root), before)
            self.assertEqual(state.effects, effects)

    def test_failed_children_retain_raw_without_success_artifact(self):
        for factory in (f0_fixture, d14_fixture):
            with self.subTest(factory=factory.__name__), factory(failure="update") as state:
                with self.assertRaises((RuntimeError, SystemExit)):
                    state.call()
                artifact = state.out / ("A-artifact.json" if factory is f0_fixture else "build-artifact.json")
                self.assertEqual(artifact.read_bytes(), b"")
                failed = state.out / ("A-resolve.json" if factory is f0_fixture else "build-instrumental-update.json")
                self.assertEqual(json.loads(failed.read_bytes())["exit"], 7)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument("--f0", type=Path, default=F0)
    parser.add_argument("--d14", type=Path, default=D14)
    options, remaining = parser.parse_known_args()
    F0, D14 = options.f0, options.d14
    unittest.main(argv=[__file__, *remaining])
