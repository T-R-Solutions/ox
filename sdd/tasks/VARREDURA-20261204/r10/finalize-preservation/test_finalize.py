"""Exercise finalize only on a private, synthetic clone and receipt set."""

import ast
import hashlib
import io
import json
import os
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

from method import load_selected

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
CURRENT = ROOT / "sdd/tasks/FECHAMENTO-F0-20261201/r3/candidate/finalize.py"
PREIMAGE = HERE / "originals/finalize.py.txt"
SCRATCH = ROOT / ".local/tasks/VARREDURA-20261204/recovery-r4"
USE_PREIMAGE = os.environ.get("OX_FINALIZE_PREIMAGE") == "1"
NAMES = (
    "canonical-binding.json",
    "frozen-postcheck.json",
    "runtime-compositor.diff",
    "union-compositor-final.diff",
    "impact.json",
    "test-instrumentation.json",
)
SENTINEL = b"earlier or competing receipt bytes\n"


def write(path, contents):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(contents)
    return hashlib.sha256(contents).hexdigest()


def json_data(data):
    return (json.dumps(data, indent=2) + "\n").encode("utf-8")


class FinalizeTests(unittest.TestCase):
    def setUp(self):
        self.lease = tempfile.TemporaryDirectory(prefix="finalize-r10-", dir=SCRATCH)
        self.addCleanup(self.lease.cleanup)
        self.base = Path(self.lease.name)

    def fixture(self, name, source):
        base = self.base / name
        base.mkdir()
        module = load_selected(source, base / "tested.py", "bound_finalize_" + name)
        module.TASK = base / "task"
        module.OUT = module.TASK / "r3/candidate"
        module.OUT.mkdir(parents=True)
        module.ROOT = base / "clones"
        module.REPO = base / "repository"
        module.BASE = base / "baseline" / "application"
        impact = module.TASK / "r3/backend-history/impact.json"
        impact.parent.mkdir()
        location = module.OUT / "location.json"
        write(location, json_data({"root": str(module.ROOT)}))
        source_rel = Path("src/example.rs")
        source_data = b"pub fn fixture() {}\n"
        baseline = module.BASE / source_rel
        digest = write(baseline, source_data)
        write(module.REPO / "application" / source_rel, source_data)
        write(module.TASK / "client/union-clone.json", json_data({"source_inputs": {str(baseline): digest}}))

        prior = module.TASK / "existing"
        old_binary = prior / "ox"
        old_hash = write(old_binary, b"prior binary")
        write(module.TASK / "client/x11-union-artifact.json", json_data({
            "app_binary": str(old_binary), "binary_sha256": {"ox": old_hash},
        }))
        for variant in "ABC":
            build = module.ROOT / variant
            write(build / "application" / source_rel, source_data)
            frozen = build / "frozen"
            binary = frozen / "ox"
            test = frozen / "native-desktop"
            app_hash = write(binary, ("binary " + variant).encode())
            local_hash = write(frozen / "local-task", b"shared fixture")
            test_hash = write(test, b"native test")
            write(module.OUT / f"{variant}-artifact.json", json_data({
                "app_binary": str(binary),
                "native_test_binary": str(test),
                "native_test_binary_sha256": test_hash,
                "binary_sha256": {"ox": app_hash, "local-task": local_hash},
            }))
            tiny = build / ("iced_tiny_skia-0.14.1" if variant == "A" else "iced_tiny_skia-0.14.0")
            write(tiny / "src/lib.rs", b"pub mod window;\r\n")
            write(tiny / "src/f0_offscreen.rs", b"// inert test\n")
            value = 2 if variant == "C" else 1
            write(tiny / "src/window/compositor.rs", f"// café\r\npub fn value() -> u8 {{ {value} }}\r\n".encode())
        paths = {name: impact if name == "impact.json" else module.OUT / name for name in NAMES}
        return module, paths, location

    def assert_no_sources_opened(self):
        def unexpected(path, *args, **kwargs):
            self.fail(f"An input was read after a rejected reservation: {path.name}")
        return mock.patch.multiple(Path, read_text=unexpected, read_bytes=unexpected)

    def test_success_matches_predecessor_bytes_and_diffs(self):
        module, outputs, _ = self.fixture("success", CURRENT)
        original = load_selected(PREIMAGE, self.base / "legacy.py", "bound_finalize_reference")
        names = ("TASK", "OUT", "ROOT", "REPO", "BASE")
        for name in names:
            setattr(original, name, getattr(module, name))
        with redirect_stdout(io.StringIO()) as positive:
            module.main()
        current = {name: path.read_bytes() for name, path in outputs.items()}
        previous = self.base / "references"
        previous.mkdir()
        for name, path in outputs.items():
            path.rename(previous / name)
        with redirect_stdout(io.StringIO()) as compare:
            original.main()
        self.assertEqual(current, {name: path.read_bytes() for name, path in outputs.items()})
        self.assertEqual(positive.getvalue(), compare.getvalue())
        self.assertIn("named baseline inputs and all frozen bins unchanged", positive.getvalue())
        self.assertIn(b"-pub fn value() -> u8 { 1 }\r\n", current["runtime-compositor.diff"])
        self.assertIn(b"B/compositor.rs", current["union-compositor-final.diff"])
        self.assertTrue(json.loads(current["impact.json"])["all_fixtures_identical_A_B_C"])

    def test_prior_receipts_are_refused_without_input_reads_or_new_outputs(self):
        source = PREIMAGE if USE_PREIMAGE else CURRENT
        for index, name in enumerate(NAMES):
            for kind in ("file", "directory", "valid-link", "dangling-link"):
                with self.subTest(name=name, kind=kind):
                    module, outputs, _ = self.fixture(f"prior_{index}_{kind}", source)
                    target = outputs[name]
                    anchor = self.base / "anchor"
                    anchor.write_bytes(SENTINEL)
                    if kind == "file":
                        target.write_bytes(SENTINEL)
                    elif kind == "directory":
                        target.mkdir()
                    else:
                        target.symlink_to(anchor if kind == "valid-link" else self.base / "missing")
                    with self.assert_no_sources_opened(), self.assertRaises(FileExistsError):
                        module.main()
                    self.assertEqual({r for r, p in outputs.items() if p.exists() or p.is_symlink()}, {name})
                    self.assertEqual(anchor.read_bytes(), SENTINEL)
                    if kind == "file":
                        self.assertEqual(target.read_bytes(), SENTINEL)
                    elif kind == "directory":
                        self.assertTrue(target.is_dir())
                    else:
                        self.assertTrue(target.is_symlink())

    def test_exclusive_open_loses_to_competing_writer_and_closes_reservations(self):
        source = PREIMAGE if USE_PREIMAGE else CURRENT
        open_file = Path.open
        for index, name in enumerate(NAMES):
            with self.subTest(destination=name):
                module, outputs, _ = self.fixture(f"race_{index}", source)
                handles = []

                def losing_open(path, mode="r", *args, target=outputs[name], opened=handles, **kwargs):
                    if mode == "x" and path == target:
                        with open_file(path, "xb") as rival:
                            rival.write(SENTINEL)
                    handle = open_file(path, mode, *args, **kwargs)
                    if mode == "x":
                        opened.append(handle)
                    return handle

                with (
                    mock.patch.object(Path, "open", losing_open),
                    self.assert_no_sources_opened(),
                    self.assertRaises(FileExistsError),
                ):
                    module.main()
                self.assertEqual(outputs[name].read_bytes(), SENTINEL)
                self.assertEqual(len(handles), index)
                self.assertTrue(all(handle.closed for handle in handles))
                for reserved in NAMES[:index]:
                    self.assertEqual(outputs[reserved].read_bytes(), b"")
                self.assertTrue(all(not outputs[remaining].exists() for remaining in NAMES[index + 1:]))

    def test_invalid_output_parent_is_refused_before_inputs_and_attempt(self):
        module, outputs, _ = self.fixture("ancestor", CURRENT)
        impact = outputs["impact.json"]
        elsewhere = self.base / "unrelated"
        impact.parent.rename(elsewhere)
        impact.parent.symlink_to(elsewhere, target_is_directory=True)
        with self.assert_no_sources_opened(), self.assertRaises(ValueError):
            module.main()
        self.assertFalse(any(path.exists() for path in outputs.values()))
        self.assertFalse((elsewhere / "impact.json").exists())

    def test_failed_location_load_keeps_owned_empty_reservations_without_success(self):
        module, outputs, location = self.fixture("read_failure", CURRENT)
        location.write_bytes(b"not JSON\n")
        with redirect_stdout(io.StringIO()) as report, self.assertRaises(json.JSONDecodeError):
            module.main()
        self.assertEqual(report.getvalue(), "")
        self.assertTrue(all(path.read_bytes() == b"" for path in outputs.values()))
        with self.assert_no_sources_opened(), self.assertRaises(FileExistsError):
            module.main()

    def test_direct_impact_replay_does_not_replace_prior_bytes(self):
        source = PREIMAGE if USE_PREIMAGE else CURRENT
        module, outputs, _ = self.fixture("impact_replay", source)
        impact = outputs["impact.json"]
        impact.write_bytes(SENTINEL)
        with redirect_stdout(io.StringIO()), self.assertRaises(FileExistsError):
            module.main()
        self.assertEqual(impact.read_bytes(), SENTINEL)

    def test_runtime_oracle_and_main_dispatch_remain_bound_to_the_current_producer(self):
        def functions(path):
            return {
                node.name:ast.dump(node)
                for node in ast.parse(path.read_bytes()).body
                if isinstance(node, ast.FunctionDef)
            }
        before, after = functions(PREIMAGE), functions(CURRENT)
        for name in ("digest","retained_runtime","runtime_compositor_diff"):
            self.assertEqual(before[name], after[name])
        root_assignment = any(
            isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "ROOT" for t in node.targets)
            for node in ast.parse(CURRENT.read_bytes()).body
        )
        self.assertFalse(root_assignment)


if __name__ == "__main__":
    unittest.main(verbosity=2)
