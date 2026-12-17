"""Open only fixture manifests and explicitly named pairs after reservation."""

import argparse
import contextlib
import hashlib
import io
import json
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

from test_metadata_preservation import TASKS, collision_cases, load, repeat_case

SOURCE = TASKS / "FECHAMENTO-F0-20261201/r3/verification/reobserve_archives.py"
ORIGIN_NAMES = ("registry-index.jsonl", "upstream-LICENSE", "upstream-commit.json",
                "upstream-tree-object.json", "upstream-workspace.toml")


@contextlib.contextmanager
def fixture(corruption=None):
    with tempfile.TemporaryDirectory(prefix="ox-archive-preserve-") as directory:
        root = Path(directory)
        here = root / "verification"
        here.mkdir()
        raw = root / "raw"
        origin = root / "origin-raw"
        retained_origin = root / "origin"
        measurement = root / "gui/measurements"
        journey = root / "gui/journeys"
        for path in (raw, origin, retained_origin, measurement, journey):
            path.mkdir(parents=True)
        data = b"fixture archival bytes\x00\xff\r\n"
        (raw / "measurement.bin").write_bytes(data)
        (measurement / "measurement.bin").write_bytes(data)
        (raw / "journey.bin").write_bytes(data)
        (journey / "journey.bin").write_bytes(data)
        item = {"bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}
        manifests = [
            (measurement, [{**item, "path": str(raw / "measurement.bin"), "retained_as": "measurement.bin"}]),
            (journey, [{**item, "path": "journey.bin"}]),
        ]
        if corruption == "path":
            manifests[0][1][0]["retained_as"] = "../escape"
        if corruption == "hash":
            manifests[0][1][0]["sha256"] = "0" * 64
        for path, records in manifests:
            (path / "manifest.json").write_text(json.dumps(records))
        if corruption == "bytes":
            (journey / "journey.bin").write_bytes(b"different")
        for name in ORIGIN_NAMES:
            (origin / name).write_bytes(data)
            (retained_origin / name).write_bytes(data)
        namespace = load(SOURCE, HERE=here, RAW=raw, ORIGIN=origin)
        state = SimpleNamespace(root=root, out=None, outputs=[here / "archives-independent.json"],
                                effects=[], main=namespace["main"])
        original_raw = namespace["raw"]

        def read(path):
            state.effects.append(("read", path))
            return original_raw(path)

        with mock.patch.dict(namespace["main"].__globals__, raw=read), contextlib.redirect_stdout(io.StringIO()):
            yield state


class ArchivesTests(unittest.TestCase):
    def test_existing_destinations_prevent_even_manifest_reads(self):
        collision_cases(self, fixture)

    def test_concurrent_reservation_prevents_reads(self):
        collision_cases(self, fixture, concurrent=True)

    def test_repeat(self):
        repeat_case(self, fixture)

    def test_nominal_pairs_and_counts(self):
        with fixture() as state:
            state.main()
            record = json.loads(state.outputs[0].read_bytes())
            self.assertEqual(record["status"], "PASS_ARCHIVED_BYTES")
            self.assertEqual(record["measurement_files"], 1)
            self.assertEqual(record["journey_files"], 1)
            self.assertEqual(record["official_origin_responses"], 5)
            self.assertEqual(record["method"], "Reopened each explicitly listed raw/archive pair, compared bytes, lengths and manifest hashes.")
            self.assertEqual(len(record["limits"]), 2)
            self.assertEqual(len(state.effects), 16)

    def test_bad_pair_hash_or_path_keeps_empty_reservation(self):
        for corruption in ("path", "hash", "bytes"):
            with self.subTest(corruption=corruption), fixture(corruption) as state:
                with self.assertRaises(AssertionError):
                    state.main()
                self.assertEqual(state.outputs[0].read_bytes(), b"")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument("--source", type=Path, default=SOURCE)
    options, remaining = parser.parse_known_args()
    SOURCE = options.source
    unittest.main(argv=[__file__, *remaining])
