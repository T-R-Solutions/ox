"""Nominal fixtures and shared collision oracles for the five exact scripts."""

import argparse
import contextlib
import io
import json
import os
import runpy
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

TASKS = Path(__file__).resolve().parents[4]
SOURCE = TASKS / "FECHAMENTO-F0-20261201/r3/verification/replay_metadata.py"


def load(source, **overrides):
    namespace = runpy.run_path(str(source), run_name="fixture_module")
    namespace["main"].__globals__.update(overrides)
    return namespace


def collision_cases(test, factory, concurrent=False):
    """Compare externally observable effects and bytes, including partial reserves."""
    with factory() as state:
        names = [path.name for path in state.outputs]
    kinds = ("concurrent",) if concurrent else ("file", "directory", "live-link", "dangling-link")
    for index, name in enumerate(names):
        for kind in kinds:
            with test.subTest(destination=name, kind=kind), factory() as state:
                target = state.outputs[index]
                linked = state.root / "retained-target"
                payload = b"retained/concurrent evidence\x00\xff\r\n"
                if kind == "file":
                    target.write_bytes(payload)
                elif kind == "directory":
                    target.mkdir()
                elif kind.endswith("link"):
                    if kind == "live-link":
                        linked.write_bytes(payload)
                    target.symlink_to(linked)
                opener = Path.open

                def collide(path, mode="r", *args, expected=target, open_file=opener, data=payload, **kwargs):
                    if path == expected and mode.startswith(("x", "w")):
                        with open_file(path, "xb") as stream:
                            stream.write(data)
                    return open_file(path, mode, *args, **kwargs)

                patch = mock.patch.object(Path, "open", collide) if concurrent else contextlib.nullcontext()
                with patch, test.assertRaises(FileExistsError):
                    state.main()
                test.assertEqual(state.effects, [])
                if state.out is not None:
                    test.assertFalse(state.out.exists())
                if kind in ("file", "concurrent"):
                    test.assertEqual(target.read_bytes(), payload)
                elif kind == "directory":
                    test.assertTrue(target.is_dir())
                else:
                    test.assertEqual(target.readlink(), linked)
                    if kind == "live-link":
                        test.assertEqual(linked.read_bytes(), payload)
                    else:
                        test.assertFalse(linked.exists())
                for earlier in state.outputs[:index]:
                    if concurrent:
                        test.assertEqual(earlier.read_bytes(), b"")
                    else:
                        test.assertFalse(earlier.exists())
                for later in state.outputs[index + 1:]:
                    test.assertFalse(later.exists())


def repeat_case(test, factory):
    with factory() as state:
        state.main()
        before = {path.name: path.read_bytes() for path in state.outputs}
        effects = list(state.effects)
        with test.assertRaises(FileExistsError):
            state.main()
        test.assertEqual(state.effects, effects)
        test.assertEqual({path.name: path.read_bytes() for path in state.outputs}, before)


@contextlib.contextmanager
def fixture(failure=None, mismatch=None, drift=None):
    with tempfile.TemporaryDirectory(prefix="ox-metadata-preserve-") as directory:
        root = Path(directory)
        here = root / "verification"
        candidates = root / "clones"
        archived = root / "candidate"
        output = root / "metadata"
        here.mkdir()
        archived.mkdir()
        for variant in "ABC":
            app = candidates / variant / "application"
            app.mkdir(parents=True)
            (app / "Cargo.lock").write_bytes(b"fixture lock\n")
            (archived / f"{variant}-metadata.log").write_bytes(b'{"fixture":true}\n')
        namespace = load(SOURCE, HERE=here, ROOT=candidates, REPO=root)
        outputs = [here / f"metadata-{v}-independent.stderr" for v in "ABC"]
        outputs.append(here / "metadata-replay-independent.json")
        state = SimpleNamespace(root=root, outputs=outputs, effects=[], out=output,
                                main=namespace["main"], namespace=namespace)

        def scratch(**kwargs):
            state.effects.append(("scratch", kwargs))
            output.mkdir()
            return str(output)

        def child(command, **kwargs):
            variant = kwargs["cwd"].parents[0].name
            state.effects.append(("child", command, kwargs["env"]))
            raw = b'{ "fixture" : true }\n' if variant == "B" else b'{"fixture":true}\n'
            if mismatch == variant:
                raw = b'{"fixture":false}\n'
            kwargs["stdout"].write(raw)
            kwargs["stderr"].write(b"raw stderr\x00\xff\n")
            if drift == variant:
                (kwargs["cwd"] / "Cargo.lock").write_bytes(b"changed lock")
            return SimpleNamespace(returncode=7 if failure == variant else 0)

        with (
            mock.patch.object(namespace["tempfile"], "mkdtemp", side_effect=scratch),
            mock.patch.object(namespace["subprocess"], "run", side_effect=child),
            mock.patch.dict(os.environ, {"RUSTFLAGS": "", "RUSTC_WRAPPER": "", "RUSTC_WORKSPACE_WRAPPER": ""}),
            contextlib.redirect_stdout(io.StringIO()),
        ):
            yield state


class MetadataTests(unittest.TestCase):
    def test_existing_destinations(self):
        collision_cases(self, fixture)

    def test_concurrent_destinations_including_last(self):
        collision_cases(self, fixture, concurrent=True)

    def test_repeat(self):
        repeat_case(self, fixture)

    def test_abc_json_equality_retains_distinct_byte_observation(self):
        with fixture() as state:
            state.main()
            record = json.loads(state.outputs[-1].read_bytes())
            self.assertEqual(record["status"], "PASS_METADATA_REPLAY")
            self.assertEqual([r["variant"] for r in record["records"]], list("ABC"))
            self.assertEqual([r["matches_archived_bytes"] for r in record["records"]], [True, False, True])
            for item in record["records"]:
                self.assertTrue(item["matches_archived_json"])
                self.assertTrue(item["lock_unchanged"])
                self.assertEqual(item["exit"], 0)
                self.assertEqual(item["command"], ["cargo", "metadata", "--format-version", "1",
                    "--filter-platform", "x86_64-unknown-linux-gnu", "--locked", "--offline"])
                self.assertEqual((Path(item["cwd"]) / "Cargo.lock").read_bytes(), b"fixture lock\n")
            self.assertEqual(len(record["limits"]), 2)
            for path in state.outputs[:-1]:
                self.assertEqual(path.read_bytes(), b"raw stderr\x00\xff\n")

    def test_failures_keep_raw_without_success_receipt(self):
        for reason in ("failure", "mismatch", "drift"):
            with self.subTest(reason=reason), fixture(**{reason: "B"}) as state:
                with self.assertRaises(AssertionError):
                    state.main()
                self.assertEqual(state.outputs[-1].read_bytes(), b"")
                self.assertEqual(state.outputs[1].read_bytes(), b"raw stderr\x00\xff\n")
                self.assertTrue((state.out / "B.json").is_file())
                self.assertEqual(state.outputs[2].read_bytes(), b"")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument("--source", type=Path, default=SOURCE)
    options, remaining = parser.parse_known_args()
    SOURCE = options.source
    unittest.main(argv=[__file__, *remaining])
