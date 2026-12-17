"""Governance execution failures and native parser failures have distinct causes."""

import hashlib
import importlib.util
import io
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[5] / "scripts/tests"))
from support import environment

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
REPO = Path(__file__).resolve().parents[5]

ORIGINAL_MODE = "--original" in sys.argv
RECORD = "--record" in sys.argv
sys.argv = [arg for arg in sys.argv if arg not in ("--original", "--record")]
SUBJECT = REPO / "scripts/lib/progress.sh" if ORIGINAL_MODE else HERE / "progress.candidate.sh"
ADDITION = ("    if [[ ${PROGRESS_ID} == governance-tests && ${state} == failed ]]; then\n"
            "        summary='falha de execução dos testes de governança'\n"
            "    fi\n").encode()
NEEDLE = ("        *) label=FALHA; summary='falha de execução ou relatório inválido';;\n"
          "    esac\n").encode()

PRELUDE = '''source "$1/scripts/lib/common.sh"
source "$1/scripts/lib/process.sh"
source "$1/scripts/lib/reports.sh"
source "$4"
ROOT=$2
PROGRESS_RUN=$2 PROGRESS_TOTAL=3 PROGRESS_DONE=0 PROGRESS_INDEX=1
PROGRESS_ID=governance-tests PROGRESS_STARTED=$SECONDS PROGRESS_ACTIVE=true
PROGRESS_WATCH='' PROGRESS_TTY=false PROGRESS_CONTROL=false PROGRESS_COLOR=false
PROGRESS_CANCELLED=false PROGRESS_REFERENCES=() PROGRESS_PUBLISHED=''
PROGRESS_DIRECTORY=$2/process
'''
EXECUTION = '''execute "$2/process" "$2" /usr/bin/python3 -I -B -c \
  'import sys; print("synthetic stdout"); print("synthetic stderr", file=sys.stderr); sys.exit(int(sys.argv[1]))' "$3"
jq '.+{check:"governance-tests"}' "$2/process/process.json" >"$2/process/result.json"
progress_end "$2/process/result.json" "$2/process/assessment.json"
'''
PARSER_FAILURE = '''mkdir "$2/process"
printf 'synthetic stdout\\n' >"$2/process/stdout.log"
printf 'synthetic stderr\\n' >"$2/process/stderr.log"
printf '{"results":' >"$2/process/report.json"
parser_code=0
assess opengrep 0 "$2/process/report.json" >"$2/parser.stdout" 2>"$2/parser.stderr" || parser_code=$?
[[ ${parser_code} != 0 ]] || exit 99
printf '%s\\n' "${parser_code}" >"$2/parser.code"
jq -n '{state:"error",exit_code:2,tool_exit_code:0,reason_code:"REPORT_INVALID",reason:"Invalid/incomplete native report",finding_count:null}' >"$2/process/assessment.json"
cp "$2/process/assessment.json" "$2/process/result.json"
PROGRESS_ID=opengrep
progress_end "$2/process/result.json" "$2/process/assessment.json"
'''


class GovernanceProgressContract(unittest.TestCase):
    def observe(self, code, parser_failure=False):
        with tempfile.TemporaryDirectory(prefix="ox-governance-message-") as temporary:
            root = Path(temporary)
            script = PRELUDE + (PARSER_FAILURE if parser_failure else EXECUTION)
            observed = subprocess.run(["/bin/bash", "-c", script, "_", str(REPO), temporary,
                                       str(code), str(SUBJECT)],
                                      env=environment(HOME=temporary, TMPDIR=temporary),
                                      capture_output=True, timeout=30, check=False)
            self.assertEqual(observed.returncode, 0, observed.stderr)
            self.assertEqual((root / "process/stdout.log").read_bytes(), b"synthetic stdout\n")
            self.assertEqual((root / "process/stderr.log").read_bytes(), b"synthetic stderr\n")
            result = json.loads((root / "process/result.json").read_bytes())
            if parser_failure:
                self.assertNotEqual((root / "parser.code").read_text().strip(), "0")
                self.assertEqual((root / "process/report.json").read_bytes(), b'{"results":')
            else:
                self.assertFalse((root / "process/assessment.json").exists())
                self.assertFalse((root / "process/report.json").exists())
            return result, observed.stderr.decode()

    def test_candidate_is_the_exact_conditional_summary_change(self):
        original = (REPO / "scripts/lib/progress.sh").read_bytes()
        self.assertEqual((HERE / "progress.original.sh.txt").read_bytes(), original)
        self.assertEqual(original.count(NEEDLE), 1)
        self.assertEqual((HERE / "progress.candidate.sh").read_bytes(), original.replace(NEEDLE, NEEDLE + ADDITION))

    def test_nonzero_governance_exit_identifies_execution_failure(self):
        for code in (1, 2):
            with self.subTest(code=code):
                result, text = self.observe(code)
                self.assertEqual((result["state"], result["exit_code"]), ("failed", code))
                self.assertIn("[FALHA]", text)
                self.assertIn(f"Código: {code}.", text)
                self.assertIn("falha de execução dos testes de governança", text)
                self.assertNotIn("relatório inválido", text)

    def test_other_governance_states_retain_success_and_blocked_causes(self):
        for code, state, label in ((0, "passed", "[SUCESSO]"), (127, "blocked", "[BLOQUEADA]")):
            with self.subTest(code=code):
                result, text = self.observe(code)
                self.assertEqual((result["state"], result["exit_code"]), (state, code))
                self.assertIn(label, text)
                self.assertNotIn("falha de execução dos testes de governança", text)

    def test_real_parser_rejection_keeps_report_invalid_diagnostic(self):
        result, text = self.observe(0, parser_failure=True)
        self.assertEqual((result["state"], result["exit_code"], result["tool_exit_code"]), ("error", 2, 0))
        self.assertIn("[FALHA]", text)
        self.assertIn("falha de execução ou relatório inválido", text)
        self.assertIn("relatório rejeitado ou incompatível com a execução", text)
        self.assertNotIn("falha de execução dos testes de governança", text)

    def test_candidate_retains_all_ten_existing_stream_boundary_cases(self):
        path = HERE / "test_progress_synthetic.py"
        spec = importlib.util.spec_from_file_location("candidate_stream_boundaries", path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        before = 'source "$1/scripts/lib/progress.sh"'
        selected = SUBJECT.relative_to(REPO).as_posix()
        self.assertEqual(module.SHELL.count(before), 1)
        module.SHELL = module.SHELL.replace(before, 'source "$1/' + selected + '"')
        suite = unittest.TestLoader().loadTestsFromTestCase(module.SyntheticProgressTests)
        output = io.StringIO()
        result = unittest.TextTestRunner(stream=output).run(suite)
        self.assertEqual(result.testsRun, 10)
        self.assertTrue(result.wasSuccessful(), output.getvalue())


INPUTS = (
    "scripts/lib/progress.sh", "scripts/lib/common.sh", "scripts/lib/process.sh",
    "scripts/lib/reports.sh", "scripts/lib/logs.sh", "scripts/tests/support.py",
    "sdd/tasks/VARREDURA-20261204/r24/governance-diagnostic/progress.candidate.sh",
    "sdd/tasks/VARREDURA-20261204/r24/governance-diagnostic/progress.original.sh.txt",
    "sdd/tasks/VARREDURA-20261204/r24/governance-diagnostic/test_progress_synthetic.py",
)


def hashes():
    return {name: hashlib.sha256((REPO / name).read_bytes()).hexdigest() for name in INPUTS}


def main():
    label = "progress-original-counterexample-final-r2" if ORIGINAL_MODE else "progress-candidate-final-r2"
    before = hashes()
    output = io.StringIO()
    suite = unittest.TestLoader().loadTestsFromTestCase(GovernanceProgressContract)
    result = unittest.TextTestRunner(verbosity=2, stream=output).run(suite)
    data = output.getvalue().encode()
    after = hashes()
    receipt = {"inputs_before": before, "inputs_after": after, "inputs_unchanged": before == after,
               "tests": result.testsRun, "failures": len(result.failures), "errors": len(result.errors),
               "success": result.wasSuccessful(), "stderr_sha256": hashlib.sha256(data).hexdigest(),
               "test_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
               "subject": str(SUBJECT), "mode": label,
               "limits": ["Synthetic child outcomes and native malformed-report fixture only.",
                          "No global test runner or scanner execution; no original-run causal inference."]}
    if RECORD:
        with (HERE / (label + ".stderr")).open("xb") as stream:
            stream.write(data)
        with (HERE / (label + ".json")).open("x") as stream:
            json.dump(receipt, stream, indent=2)
            stream.write("\n")
    else:
        sys.stderr.write(output.getvalue())
    print(json.dumps({"tests": result.testsRun, "success": result.wasSuccessful(),
                      "failures": len(result.failures), "errors": len(result.errors),
                      "inputs_unchanged": before == after}))
    return int(not result.wasSuccessful() or before != after)


if __name__ == "__main__":
    raise SystemExit(main())
