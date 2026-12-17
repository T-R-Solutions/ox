"""Inject the governance collaborator before import; never load real validators."""

import argparse
import contextlib
import hashlib
import io
import json
import runpy
import sys
import tempfile
import unittest
from pathlib import Path
from types import ModuleType, SimpleNamespace
from unittest import mock

from test_metadata_preservation import TASKS, collision_cases, repeat_case

SOURCE = TASKS / "INTEGRACAO-D14-20261202/verification/final_gates_replay.py"
NAMES = ("matrix", "spec", "evidence")


@contextlib.contextmanager
def fixture(input_count=79, fresh_inputs=79, fresh_criteria=5, issue=None,
            states=("APPROVED", "UNVERIFIED"), invalid=None, drift=False, exits=(0, 0, 0)):
    with tempfile.TemporaryDirectory(prefix="ox-gates-preserve-") as directory:
        root = Path(directory)
        base = root / "sdd/tasks/INTEGRACAO-D14-20261202"
        verification = base / "verification"
        verification.mkdir(parents=True)
        task_path = base.with_suffix(".md")
        task_path.write_bytes(b"nominal record; never parsed by the real module\n")
        (root / "sdd/workflow.md").write_bytes(b"nominal workflow\n")
        inputs = {}
        for index in range(input_count):
            path = base / f"inputs/{index:03d}.bin" if index else root / "application/Cargo.lock"
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(f"input {index}".encode())
            inputs[str(index)] = {"source": str(path)}
        if invalid is not None:
            inputs["0"]["source"] = {"unresolved": "unresolved", "outside": str(root / "outside.txt"),
                                     "escape": str(root.parent / "not-in-root")}[invalid]
        outputs = [verification / f"final-gate-{name}.{kind}" for name in NAMES for kind in ("stdout", "stderr")]
        outputs.append(verification / "final-gates-execution.json")
        state = SimpleNamespace(root=root, out=None, outputs=outputs, effects=[], calls=[],
                                input_path=Path(inputs.get("1", inputs["0"])["source"]))
        controlled = ModuleType("sddtask")

        def parse(path):
            state.effects.append(("parse", path))
            if path != task_path:
                raise AssertionError(f"Unexpected parse: {path}")
            return object()

        controlled.parse = parse
        controlled.recorded_inputs = lambda task: (inputs, ["controlled issue"] if issue == "inputs" else [])
        controlled.effective_observations = lambda task: (
            {str(i): {"Estado": value} for i, value in enumerate(states)},
            ["controlled issue"] if issue == "observations" else [],
        )
        controlled.single_path = lambda source, parent, repo: None if source == "unresolved" else Path(source)
        controlled.freshness = lambda task, repo: (
            [{"kind": "input", "status": "fresh"}] * fresh_inputs
            + [{"kind": "criterion", "status": "fresh"}] * fresh_criteria
        )
        # Install the stub BEFORE runpy/importlib can ask for sddtask. Restore
        # sys.path too: the historical module inserts a path at import time.
        with mock.patch.dict(sys.modules, {"sddtask": controlled}), mock.patch.object(sys, "path", list(sys.path)):
            namespace = runpy.run_path(str(SOURCE), run_name="fixture_module")
        namespace["main"].__globals__.update(ROOT=root, BASE=base)
        if namespace["T"] is not controlled:
            raise AssertionError("Controlled import was not used")
        state.main = namespace["main"]

        def child(command, **kwargs):
            index = len(state.calls)
            state.effects.append(("child", command))
            state.calls.append((command, kwargs))
            if drift and index == 2:
                state.input_path.write_bytes(b"changed during checks")
            return SimpleNamespace(returncode=exits[index], stdout=b"raw stdout\x00\xff" + bytes([index]),
                                   stderr=b"raw stderr\xfe\x00" + bytes([index]))

        with mock.patch.object(namespace["subprocess"], "run", side_effect=child), contextlib.redirect_stdout(io.StringIO()):
            yield state


class FinalGatesTests(unittest.TestCase):
    def test_existing_destinations(self):
        collision_cases(self, fixture)

    def test_concurrent_destinations_including_last(self):
        collision_cases(self, fixture, concurrent=True)

    def test_repeat(self):
        repeat_case(self, fixture)

    def test_nominal_79_5_and_binary_stream_contract(self):
        with fixture() as state:
            self.assertEqual(state.main(), 0)
            record = json.loads(state.outputs[-1].read_bytes())
            self.assertEqual(record["status"], "FOCUSED_GATES_PASSED")
            self.assertEqual((record["fresh_inputs"], record["fresh_criteria"]), (79, 5))
            self.assertEqual(set(record["current_recorded_states"].values()), {"APPROVED", "UNVERIFIED"})
            self.assertTrue(record["inputs_before_and_after_equal"])
            self.assertEqual(len(record["snapshots"]), 81)
            for index, (item, (command, kwargs)) in enumerate(zip(record["commands"], state.calls, strict=True)):
                self.assertEqual(item["name"], NAMES[index])
                self.assertEqual(item["argv"], command)
                self.assertEqual(item["exit"], 0)
                self.assertTrue(kwargs["capture_output"])
                self.assertFalse(kwargs["check"])
                self.assertEqual(kwargs["cwd"], state.root)
                self.assertEqual(kwargs["env"]["PYTHONDONTWRITEBYTECODE"], "1")
                for offset, kind in enumerate(("stdout", "stderr")):
                    data = state.outputs[index * 2 + offset].read_bytes()
                    expected = (b"raw stdout\x00\xff" if kind == "stdout" else b"raw stderr\xfe\x00") + bytes([index])
                    self.assertEqual(data, expected)
                    self.assertEqual(item[kind + "_sha256"], hashlib.sha256(data).hexdigest())
                    self.assertEqual(item[kind], f"sdd/tasks/INTEGRACAO-D14-20261202/verification/final-gate-{NAMES[index]}.{kind}")
            self.assertEqual(state.calls[0][0], ["python3", "-B", "sdd/tools/validate.py", "--root", ".",
                "--task", "INTEGRACAO-D14-20261202", "--matrix"])
            self.assertIn("spec_errors(Path('sdd/specs/f0-gate.md'))", state.calls[1][0][-1])
            self.assertEqual(state.calls[2][0], ["python3", "-B", "sdd/tools/sddtask.py", "evidence", "--root", ".",
                "--task", "INTEGRACAO-D14-20261202", "--check", "--require-all"])

    def test_nonzero_distinct_checks_preserve_all_exits_and_streams(self):
        with fixture(exits=(3, 7, 11)) as state:
            self.assertEqual(state.main(), 1)
            record = json.loads(state.outputs[-1].read_bytes())
            self.assertEqual(record["status"], "FOCUSED_GATES_FAILED")
            self.assertEqual([item["exit"] for item in record["commands"]], [3, 7, 11])
            self.assertTrue(all(path.read_bytes() for path in state.outputs))

    def test_wrong_input_counts_parse_issues_paths_and_states_prevent_checks(self):
        cases = [
            {"input_count": 78}, {"input_count": 80}, {"issue": "inputs"}, {"issue": "observations"},
            {"invalid": "unresolved"}, {"invalid": "outside"}, {"invalid": "escape"},
            {"states": ("APPROVED",)}, {"states": ("UNVERIFIED",)},
            {"states": ("APPROVED", "REJECTED")}, {"states": ("APPROVED", "INCONCLUSIVE")},
        ]
        for case in cases:
            with self.subTest(case=case), fixture(**case) as state:
                with self.assertRaises((AssertionError, ValueError)):
                    state.main()
                self.assertEqual(state.calls, [])
                self.assertTrue(all(path.read_bytes() == b"" for path in state.outputs))

    def test_wrong_freshness_counts_and_drift_keep_streams_without_success(self):
        for case in ({"fresh_inputs": 78}, {"fresh_inputs": 80}, {"fresh_criteria": 4},
                     {"fresh_criteria": 6}, {"drift": True}):
            with self.subTest(case=case), fixture(**case) as state:
                with self.assertRaises(AssertionError):
                    state.main()
                self.assertEqual(len(state.calls), 3)
                self.assertEqual(state.outputs[-1].read_bytes(), b"")
                self.assertTrue(all(path.read_bytes() for path in state.outputs[:-1]))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument("--source", type=Path, default=SOURCE)
    options, remaining = parser.parse_known_args()
    SOURCE = options.source
    unittest.main(argv=[__file__, *remaining])
