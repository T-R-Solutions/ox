"""Run four explicitly selected fixture commands, retain streams and input hashes."""

import hashlib
import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[5] / "scripts/tests"))
from support import environment

REPO = Path(__file__).resolve().parents[5]
HERE = Path(__file__).resolve().parent

INPUTS = (
    "tools/governance/tests/test_check_ox.py",
    "tools/governance/scripts/check-ox.py",
    "tools/governance/scripts/governance_support.py",
    "sdd/tools/sddtask.py",
    "scripts/tests/test_gitleaks_manifest_exceptions.py",
    "scripts/tests/support.py",
    "scripts/lib/progress.sh", "scripts/lib/common.sh", "scripts/lib/logs.sh",
    "sdd/tasks/VARREDURA-20261204/r24/candidates/test_gitleaks_manifest_exceptions.py",
    "sdd/tasks/VARREDURA-20261204/r24/candidates/test_gitleaks_scan_environment.py",
    "sdd/tasks/VARREDURA-20261204/r24/governance-diagnostic/test_public_governance.py",
    "sdd/tasks/VARREDURA-20261204/r24/governance-diagnostic/test_progress_synthetic.py",
    "sdd/tasks/VARREDURA-20261204/r24/governance-diagnostic/run_checks.py",
)


def hashes():
    return {name: hashlib.sha256((REPO / name).read_bytes()).hexdigest() for name in INPUTS}


def main():
    candidate = REPO / "sdd/tasks/VARREDURA-20261204/r24/candidates/test_gitleaks_manifest_exceptions.py"
    commands = (
        ("public-governance", HERE / "test_public_governance.py", (), 0),
        ("gitleaks-candidate", candidate.with_name("test_gitleaks_scan_environment.py"), (), 0),
        ("gitleaks-original-counterexample", candidate.with_name("test_gitleaks_scan_environment.py"), ("--original",), 1),
        ("progress-synthetic", HERE / "test_progress_synthetic.py", (), 0),
    )
    destinations = [HERE / f"{label}.{stream}" for label, *_ in commands
                    for stream in ("stdout", "stderr")]
    destinations.append(HERE / "execution.json")
    for destination in destinations:
        if destination.is_symlink() or destination.exists():
            raise FileExistsError(f"Refusing to replace previous observation: {destination}")
    before = hashes()
    original = (REPO / "scripts/tests/test_gitleaks_manifest_exceptions.py").read_text()
    expected = original.replace("from pathlib import Path\n", "from pathlib import Path\n\nfrom support import environment\n", 1)
    expected = expected.replace("timeout=30, check=False)", "timeout=30, check=False, env=environment())", 1)
    if candidate.read_text() != expected:
        raise AssertionError("candidate changed beyond explicit environment contract")
    observations = []
    for label, script, arguments, expected_exit in commands:
        argv = [sys.executable, "-I", "-B", str(script), *arguments]
        result = subprocess.run(argv, cwd=REPO, env=environment(), capture_output=True,
                                timeout=30, check=False)
        for stream in ("stdout", "stderr"):
            with (HERE / f"{label}.{stream}").open("xb") as output:
                output.write(getattr(result, stream))
        observations.append({"label": label, "argv": argv, "cwd": str(REPO),
                             "exit_code": result.returncode, "expected_exit": expected_exit,
                             "stdout_sha256": hashlib.sha256(result.stdout).hexdigest(),
                             "stderr_sha256": hashlib.sha256(result.stderr).hexdigest()})
    after = hashes()
    receipt = {"inputs_before": before, "inputs_after": after, "inputs_unchanged": before == after,
               "observations": observations,
               "limits": ["Fixture execution, not original run diagnosis or native scanner execution.",
                          "No global discovery, RealRepositoryTests, canonical check root or protected logs.",
                          "No acceptance verdict, promotion, pin or baseline change."]}
    with (HERE / "execution.json").open("x", encoding="utf-8") as output:
        output.write(json.dumps(receipt, indent=2) + "\n")
    print(json.dumps({"inputs_unchanged": before == after,
                      "exits": {row["label"]: row["exit_code"] for row in observations}}))
    return int(before != after or any(row["exit_code"] != row["expected_exit"] for row in observations))


if __name__ == "__main__":
    raise SystemExit(main())
