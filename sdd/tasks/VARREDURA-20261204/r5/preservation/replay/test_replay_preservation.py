"""Replay fixtures keep the complete ABC orchestration and byte comparisons."""

import argparse
import contextlib
import hashlib
import io
import json
import runpy
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

SOURCE = Path(__file__).resolve().parents[4] / (
    "FECHAMENTO-F0-20261201/r3/verification/replay_renderer.py"
)
OUTPUT_NAMES = tuple(f"renderer-{variant}-independent.log" for variant in "ABC") + (
    "renderer-replay-independent.json",
)
RGBA_NAMES = tuple(
    f"{scale}-{kind}.rgba"
    for scale in ("1", "1.25", "1.5", "2")
    for kind in ("previous", "full", "grouped", "union", "flattened")
)


def payload(variant, name):
    return f"{variant}/{name}".encode() + b"\x00\xff\r\n"


@contextlib.contextmanager
def fixture(failure=None, mismatch=None):
    namespace = runpy.run_path(str(SOURCE), run_name="module")
    with tempfile.TemporaryDirectory(prefix="ox-replay-test-") as directory:
        root = Path(directory)
        here = root / "verification"
        candidates = root / "candidates"
        target = root / "compiled"
        destination = root / "replay"
        for path in (here, target):
            path.mkdir()
        source = root / "equivalence/offscreen.rs"
        source.parent.mkdir()
        source.write_bytes(b"fixture source\x00\r\n")
        for variant in "ABC":
            (target / namespace["BINARIES"][variant]).write_bytes(f"compiled {variant}".encode())
            font = candidates / variant / "application/crates/ox-ui/assets/fonts/IBMPlexSans-Regular.ttf"
            font.parent.mkdir(parents=True)
            font.write_bytes(b"fixture font")
            vendor = candidates / variant / f"iced_tiny_skia-0.14.{1 if variant == 'A' else 0}/src"
            vendor.mkdir(parents=True)
            (vendor / "f0_offscreen.rs").write_bytes(source.read_bytes())
            archive = source.parent / variant
            archive.mkdir()
            for name in RGBA_NAMES:
                (archive / name).write_bytes(payload(variant, name))
        namespace["main"].__globals__.update(HERE=here, ROOT=candidates, TARGET=target)
        state = SimpleNamespace(
            namespace=namespace, root=root, here=here, source=source, destination=destination,
            calls=[], copied=[], scratches=[],
        )
        original_copy = namespace["shutil"].copy2

        def scratch(**kwargs):
            state.scratches.append(kwargs)
            destination.mkdir()
            return str(destination)

        def copy(source, destination, **kwargs):
            state.copied.append((source, destination))
            return original_copy(source, destination, **kwargs)

        def child(command, **kwargs):
            variant = Path(command[0]).name[-1]
            state.calls.append(variant)
            kwargs["stdout"].write(f"raw {variant}".encode() + b"\x00\xff\n")
            output = Path(kwargs["env"]["OX_F0_OFFSCREEN_OUT"])
            output.mkdir()
            for name in RGBA_NAMES:
                data = payload(variant, name)
                if mismatch == variant and name == RGBA_NAMES[-1]:
                    data += b"difference"
                (output / name).write_bytes(data)
            return SimpleNamespace(returncode=7 if failure == variant else 101 if variant == "B" else 0)

        with (
            mock.patch.object(namespace["tempfile"], "mkdtemp", side_effect=scratch),
            mock.patch.object(namespace["shutil"], "copy2", side_effect=copy),
            mock.patch.object(namespace["subprocess"], "run", side_effect=child),
            contextlib.redirect_stdout(io.StringIO()),
        ):
            yield state


class ReplayPreservationTests(unittest.TestCase):
    def test_each_destination_and_existing_kind_prevents_all_effects(self):
        for name in OUTPUT_NAMES:
            for kind in ("file", "directory", "live-symlink", "dangling-symlink"):
                with self.subTest(name=name, kind=kind), fixture() as state:
                    path = state.here / name
                    target = state.root / "retained"
                    if kind == "file":
                        path.write_bytes(b"previous evidence\x00\xff")
                    elif kind == "directory":
                        path.mkdir()
                    else:
                        if kind == "live-symlink":
                            target.write_bytes(b"previous target\x00\xff")
                        path.symlink_to(target)
                    with self.assertRaises(FileExistsError):
                        state.namespace["main"]()
                    self.assertEqual(state.calls, [])
                    self.assertEqual(state.copied, [])
                    self.assertEqual(state.scratches, [])
                    self.assertEqual(list(state.here.iterdir()), [path])
                    if kind == "file":
                        self.assertEqual(path.read_bytes(), b"previous evidence\x00\xff")
                    elif kind == "directory":
                        self.assertTrue(path.is_dir())
                    else:
                        self.assertEqual(path.readlink(), target)
                        if kind == "live-symlink":
                            self.assertEqual(target.read_bytes(), b"previous target\x00\xff")
                        else:
                            self.assertFalse(target.exists())

    def test_concurrent_creation_at_every_reservation_including_last_stops_effects(self):
        for index, name in enumerate(OUTPUT_NAMES):
            with self.subTest(name=name), fixture() as state:
                competing = state.here / name
                original_open = Path.open

                def collide(path, mode="r", *args, destination=competing, opener=original_open, **kwargs):
                    if path == destination and mode.startswith(("x", "w")):
                        with opener(path, "xb") as stream:
                            stream.write(b"concurrent evidence\x00\xff")
                    return opener(path, mode, *args, **kwargs)

                with mock.patch.object(Path, "open", collide), self.assertRaises(FileExistsError):
                    state.namespace["main"]()
                self.assertEqual(competing.read_bytes(), b"concurrent evidence\x00\xff")
                self.assertEqual(state.calls, [])
                self.assertEqual(state.copied, [])
                self.assertEqual(state.scratches, [])
                for reserved in OUTPUT_NAMES[:index]:
                    self.assertEqual((state.here / reserved).read_bytes(), b"")
                self.assertEqual(set(path.name for path in state.here.iterdir()), set(OUTPUT_NAMES[:index + 1]))

    def test_abc_success_keeps_expected_b_failure_full_bytes_fields_and_names(self):
        with fixture() as state:
            state.namespace["main"]()
            self.assertEqual(state.calls, list("ABC"))
            self.assertEqual(len(state.copied), 3)
            self.assertEqual(set(path.name for path in state.here.iterdir()), set(OUTPUT_NAMES))
            receipt = json.loads((state.here / OUTPUT_NAMES[-1]).read_bytes())
            self.assertEqual(receipt["status"], "REPLAY_MATCHES_ARCHIVED_RESULTS")
            self.assertEqual(receipt["directory"], str(state.destination))
            self.assertEqual(len(receipt["limits"]), 3)
            self.assertIn("B exit101", receipt["limits"][1])
            for record, variant in zip(receipt["records"], "ABC", strict=True):
                self.assertEqual(record["variant"], variant)
                self.assertEqual(record["exit"], 101 if variant == "B" else 0)
                self.assertEqual(record["command"], [
                    str(state.destination / f"renderer-{variant}"), "--exact",
                    "f0_offscreen::f0_offscreen_equivalence", "--nocapture",
                ])
                self.assertEqual(record["fixture_source_sha256"], hashlib.sha256(state.source.read_bytes()).hexdigest())
                self.assertEqual(record["compiled_binary_sha256"], hashlib.sha256(f"compiled {variant}".encode()).hexdigest())
                self.assertEqual(record["font_sha256"], hashlib.sha256(b"fixture font").hexdigest())
                self.assertEqual(record["environment"], {
                    "OX_F0_OFFSCREEN_OUT": str(state.destination / variant),
                    "OX_F0_OFFSCREEN_FONT": str(state.root / "candidates" / variant / "application/crates/ox-ui/assets/fonts/IBMPlexSans-Regular.ttf"),
                    "OX_F0_OFFSCREEN_STRATEGY": "union" if variant == "C" else "grouped",
                })
                self.assertEqual(record["compared_outputs"], [
                    {"name": name, "matches_archived_bytes": True,
                     "sha256": hashlib.sha256(payload(variant, name)).hexdigest()}
                    for name in RGBA_NAMES
                ])
                self.assertEqual((state.here / f"renderer-{variant}-independent.log").read_bytes(), f"raw {variant}".encode() + b"\x00\xff\n")
                for name in RGBA_NAMES:
                    self.assertEqual((state.destination / variant / name).read_bytes(), payload(variant, name))

    def test_repeat_preserves_every_published_byte_without_new_effects(self):
        with fixture() as state:
            state.namespace["main"]()
            before = {path.name: path.read_bytes() for path in state.here.iterdir()}
            with self.assertRaises(FileExistsError):
                state.namespace["main"]()
            self.assertEqual(state.calls, list("ABC"))
            self.assertEqual(len(state.copied), 3)
            self.assertEqual(len(state.scratches), 1)
            self.assertEqual({path.name: path.read_bytes() for path in state.here.iterdir()}, before)

    def test_child_failure_and_comparison_failure_keep_raw_without_success_receipt(self):
        for reason in ("failure", "mismatch"):
            for variant in "ABC":
                with self.subTest(reason=reason, variant=variant), fixture(**{reason: variant}) as state:
                    with self.assertRaises(AssertionError):
                        state.namespace["main"]()
                    reached = "ABC"[:"ABC".index(variant) + 1]
                    self.assertEqual(state.calls, list(reached))
                    self.assertEqual((state.here / OUTPUT_NAMES[-1]).read_bytes(), b"")
                    for current in reached:
                        self.assertEqual((state.here / f"renderer-{current}-independent.log").read_bytes(), f"raw {current}".encode() + b"\x00\xff\n")
                        for name in RGBA_NAMES:
                            expected = payload(current, name)
                            if reason == "mismatch" and current == variant and name == RGBA_NAMES[-1]:
                                expected += b"difference"
                            self.assertEqual((state.destination / current / name).read_bytes(), expected)
                    for current in "ABC"[len(reached):]:
                        self.assertEqual((state.here / f"renderer-{current}-independent.log").read_bytes(), b"")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument("--source", type=Path, default=SOURCE)
    options, remaining = parser.parse_known_args()
    SOURCE = options.source
    unittest.main(argv=[__file__, *remaining])
