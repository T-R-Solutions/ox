"""Observe nominal governance producer/consumer boundaries with synthetic inputs."""

import contextlib
import hashlib
import importlib.util
import io
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[5] / "scripts/tests"))
from support import environment

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
REPO = Path(__file__).resolve().parents[5]

RUNNER = REPO / "tools/governance/scripts/run-tests.py"
spec = importlib.util.spec_from_file_location("synthetic_governance_runner", RUNNER)
producer = importlib.util.module_from_spec(spec)
spec.loader.exec_module(producer)


class SyntheticCase(unittest.TestCase):
    def __init__(self, outcome="pass", integration=False):
        super().__init__("runTest")
        self.outcome = outcome
        self.integration = integration

    def runTest(self):
        if self.outcome == "failure":
            self.fail("synthetic assertion failure")
        if self.outcome == "error":
            raise ValueError("synthetic test exception")
        if self.outcome == "skip":
            self.skipTest("synthetic unavailable fixture")


class ProducerContract(unittest.TestCase):
    def observe(self, cases, group="fast", occupied=False):
        with tempfile.TemporaryDirectory(prefix="ox-governance-producer-") as temporary:
            report = Path(temporary) / "timings.json"
            if occupied:
                report.write_text("synthetic prior observation\n")
            output = io.StringIO()
            suites = [unittest.TestSuite(cases), unittest.TestSuite(), unittest.TestSuite()]
            args = [str(RUNNER), "--group", group, "--timings", str(report)]
            with mock.patch.object(sys, "argv", args), mock.patch.object(
                    unittest.TestLoader, "discover", side_effect=suites) as discover:
                with contextlib.redirect_stderr(output):
                    if occupied:
                        with self.assertRaises(FileExistsError):
                            producer.main()
                        self.assertEqual(report.read_text(), "synthetic prior observation\n")
                        code = None
                    else:
                        code = producer.main()
                self.assertEqual(discover.call_args_list, [
                    mock.call(str(REPO / "tools/governance/tests")),
                    mock.call(str(REPO / "sdd/tools/tests"), top_level_dir=str(REPO / "sdd/tools/tests")),
                    mock.call(str(REPO / "scripts/tests")),
                ])
            return code, None if occupied else json.loads(report.read_bytes()), output.getvalue()

    def test_success_failure_error_and_skip_have_explicit_counts_and_exit(self):
        for outcome, code, failures, errors, skipped in (
            ("pass", 0, 0, 0, 0), ("failure", 1, 1, 0, 0),
            ("error", 1, 0, 1, 0), ("skip", 0, 0, 0, 1),
        ):
            with self.subTest(outcome=outcome):
                observed, report, text = self.observe([SyntheticCase(outcome)])
                self.assertEqual(observed, code)
                self.assertEqual({key: report[key] for key in (
                    "group", "discovered", "executed", "failures", "errors", "skipped")},
                    {"group": "fast", "discovered": 1, "executed": 1,
                     "failures": failures, "errors": errors, "skipped": skipped})
                self.assertEqual(len(report["tests"]), 1)
                self.assertGreaterEqual(report["tests"][0]["seconds"], 0)
                self.assertIn("FAILED" if code else "OK", text)

    def test_group_filtering_occurs_after_all_discovery_calls(self):
        for group, expected in (("fast", 1), ("integration", 1), ("all", 2)):
            with self.subTest(group=group):
                code, report, _ = self.observe([
                    SyntheticCase(), SyntheticCase(integration=True)], group)
                self.assertEqual(code, 0)
                self.assertEqual(report["discovered"], 2)
                self.assertEqual(report["executed"], expected)

    def test_existing_timings_are_not_overwritten(self):
        self.observe([SyntheticCase()], occupied=True)


SHELL = '''source "$1/scripts/lib/common.sh"
source "$1/scripts/lib/process.sh"
source "$1/scripts/lib/progress.sh"
ROOT=$2
PROGRESS_RUN=$2 PROGRESS_TOTAL=3 PROGRESS_DONE=0 PROGRESS_INDEX=1
PROGRESS_ID=governance-tests PROGRESS_STARTED=$SECONDS PROGRESS_ACTIVE=true
PROGRESS_WATCH='' PROGRESS_TTY=false PROGRESS_CONTROL=false PROGRESS_COLOR=false
PROGRESS_CANCELLED=false PROGRESS_REFERENCES=() PROGRESS_PUBLISHED=''
PROGRESS_DIRECTORY=$2/process
execute "$2/process" "$2" /usr/bin/python3 -I -B -c \
  'import sys; print("synthetic stdout"); print("synthetic stderr", file=sys.stderr); sys.exit(int(sys.argv[1]))' "$3"
jq '.+{check:"governance-tests"}' "$2/process/process.json" >"$2/process/result.json"
progress_end "$2/process/result.json" "$2/process/assessment.json"
'''


class ConsumerContract(unittest.TestCase):
    def test_exit_only_governance_consumption_preserves_streams_and_failure(self):
        for code, state, label in ((0, "passed", "[SUCESSO]"),
                                   (1, "failed", "[FALHA]"),
                                   (2, "failed", "[FALHA]"),
                                   (127, "blocked", "[BLOQUEADA]")):
            with self.subTest(code=code), tempfile.TemporaryDirectory(
                    prefix="ox-governance-consumer-") as temporary:
                root = Path(temporary)
                observed = subprocess.run(["/bin/bash", "-c", SHELL, "_", str(REPO), temporary, str(code)],
                                          env=environment(HOME=temporary, TMPDIR=temporary),
                                          capture_output=True, timeout=30, check=False)
                self.assertEqual(observed.returncode, 0, observed.stderr)
                result = json.loads((root / "process/result.json").read_bytes())
                self.assertEqual(result["state"], state)
                self.assertEqual(result["exit_code"], code)
                self.assertEqual((root / "process/stdout.log").read_bytes(), b"synthetic stdout\n")
                self.assertEqual((root / "process/stderr.log").read_bytes(), b"synthetic stderr\n")
                self.assertFalse((root / "process/assessment.json").exists())
                self.assertFalse((root / "process/report.json").exists())
                self.assertIn(label, observed.stderr.decode())
                if state == "failed":
                    self.assertIn("falha de execução ou relatório inválido", observed.stderr.decode())


INPUTS = (
    "tools/governance/scripts/run-tests.py", "scripts/tests/support.py",
    "scripts/lib/common.sh", "scripts/lib/process.sh", "scripts/lib/progress.sh",
    "scripts/lib/logs.sh", "scripts/lib/reports.sh", "scripts/automate.sh",
    "scripts/lib/registry.sh", "scripts/lib/backends.sh",
)


def hashes():
    return {name: hashlib.sha256((REPO / name).read_bytes()).hexdigest() for name in INPUTS}


def main():
    before = hashes()
    stream = io.StringIO()
    suite = unittest.TestSuite()
    for case in (ProducerContract, ConsumerContract):
        suite.addTests(unittest.TestLoader().loadTestsFromTestCase(case))
    result = unittest.TextTestRunner(verbosity=2, stream=stream).run(suite)
    after = hashes()
    data = stream.getvalue().encode()
    with (HERE / "producer-consumer.stderr").open("xb") as output:
        output.write(data)
    receipt = {"inputs_before": before, "inputs_after": after, "inputs_unchanged": before == after,
               "tests": result.testsRun, "failures": len(result.failures), "errors": len(result.errors),
               "success": result.wasSuccessful(), "stderr_sha256": hashlib.sha256(data).hexdigest(),
               "probe_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
               "limits": ["Discovery replaced before main; no repository test discovery occurred.",
                          "Only synthetic test outcomes and synthetic child streams were executed.",
                          "No diagnosis or causal attribution to the unavailable original run."]}
    with (HERE / "producer-consumer.json").open("x") as output:
        json.dump(receipt, output, indent=2)
        output.write("\n")
    print(json.dumps({"tests": result.testsRun, "success": result.wasSuccessful(),
                      "inputs_unchanged": before == after}))
    return int(not result.wasSuccessful() or before != after)


if __name__ == "__main__":
    raise SystemExit(main())
