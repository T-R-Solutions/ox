"""Reobserve the four inspected fixture commands without overwriting prior evidence."""

import hashlib
import importlib.util
import json
import subprocess
import sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
REPO = Path(__file__).resolve().parents[5]
spec = importlib.util.spec_from_file_location("nominal_fixture_commands", HERE / "run_checks.py")
commands = importlib.util.module_from_spec(spec)
spec.loader.exec_module(commands)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def main():
    previous = json.loads((HERE / "execution.json").read_bytes())
    before = commands.hashes()
    prior_inputs_current = (before == previous["inputs_before"] == previous["inputs_after"])
    prior_streams_intact = all(
        digest((HERE / (row["label"] + "." + stream)).read_bytes()) == row[stream + "_sha256"]
        for row in previous["observations"] for stream in ("stdout", "stderr")
    )
    original = (REPO / "scripts/tests/test_gitleaks_manifest_exceptions.py").read_text()
    expected = original.replace("from pathlib import Path\n", "from pathlib import Path\n\nfrom support import environment\n", 1)
    expected = expected.replace("timeout=30, check=False)", "timeout=30, check=False, env=environment())", 1)
    candidate = REPO / "sdd/tasks/VARREDURA-20261204/r24/candidates/test_gitleaks_manifest_exceptions.py"
    candidate_is_exact_environment_change = candidate.read_text() == expected
    if not (prior_inputs_current and prior_streams_intact and candidate_is_exact_environment_change):
        raise AssertionError("prior fixture evidence or candidate identity is no longer current")

    output = HERE / "qualification"
    output.mkdir()  # Exclusive: never replace a prior observation.
    observations = []
    selected = (
        ("public-governance", HERE / "test_public_governance.py", (), 0),
        ("gitleaks-candidate", candidate.with_name("test_gitleaks_scan_environment.py"), (), 0),
        ("gitleaks-original-counterexample", candidate.with_name("test_gitleaks_scan_environment.py"), ("--original",), 1),
        ("progress-synthetic", HERE / "test_progress_synthetic.py", (), 0),
    )
    for label, script, arguments, expected_exit in selected:
        argv = [sys.executable, "-I", "-B", str(script), *arguments]
        result = subprocess.run(argv, cwd=REPO, env=commands.environment(),
                                capture_output=True, timeout=30, check=False)
        for stream in ("stdout", "stderr"):
            (output / (label + "." + stream)).write_bytes(getattr(result, stream))
        observations.append({
            "label": label, "argv": argv, "cwd": str(REPO),
            "exit_code": result.returncode, "expected_exit": expected_exit,
            "stdout_sha256": digest(result.stdout), "stderr_sha256": digest(result.stderr),
        })
    after = commands.hashes()
    receipt = {
        "prior_inputs_current": prior_inputs_current,
        "prior_streams_intact": prior_streams_intact,
        "candidate_is_exact_environment_change": candidate_is_exact_environment_change,
        "inputs_before": before, "inputs_after": after, "inputs_unchanged": before == after,
        "qualifier_sha256": digest(Path(__file__).read_bytes()),
        "observations": observations,
        "limits": previous["limits"],
    }
    (output / "execution.json").write_text(json.dumps(receipt, indent=2) + "\n")
    print(json.dumps({"prior_inputs_current": prior_inputs_current,
                      "prior_streams_intact": prior_streams_intact,
                      "inputs_unchanged": before == after,
                      "exits": {row["label"]: row["exit_code"] for row in observations}}))
    return int(before != after or any(row["exit_code"] != row["expected_exit"] for row in observations))


if __name__ == "__main__":
    raise SystemExit(main())
