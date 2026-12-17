"""Run configured scanners on two explicit one-file test projections."""

import hashlib
import json
import os
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]
HERE = Path(__file__).parent
DESTINATION = HERE / "scanners-v2"
RUNTIME = ROOT / ".local/tasks/VARREDURA-20261204/recovery-r4/scanner-runtime"
CURRENT = ROOT / "sdd/tasks/VARREDURA-20261204/r5/artifact-boundary/test_artifact_boundary.py"
ORIGINAL = HERE / "originals/test_artifact_boundary.py.txt"
BANDIT_CONFIG = ROOT / "scripts/config/native/bandit/bandit.yaml"
BANDIT_INI = ROOT / "scripts/config/native/bandit/bandit.ini"
OPENGREP_CONFIGS = [ROOT / "scripts/rules/opengrep/ox.yml", ROOT / "scripts/rules/opengrep/rust.yml"]


def record(name, command, env, cwd, inputs):
    result = subprocess.run(command, env={**os.environ, **env}, cwd=cwd, capture_output=True,
                            timeout=60, check=False)
    for stream, data in (("stdout", result.stdout), ("stderr", result.stderr)):
        with (DESTINATION / (name + "." + stream + ".log")).open("xb") as out:
            out.write(data)
    receipt = {"command": command, "environment_overrides": env, "cwd": str(cwd),
               "exit": result.returncode,
               "inputs": [{"path": str(path), "sha256": hashlib.sha256(path.read_bytes()).hexdigest()}
                          for path in inputs],
               "stdout_sha256": hashlib.sha256(result.stdout).hexdigest(),
               "stderr_sha256": hashlib.sha256(result.stderr).hexdigest()}
    with (DESTINATION / (name + ".receipt.json")).open("x") as out:
        json.dump(receipt, out, indent=2)
    report = json.loads(result.stdout)
    print(name, "exit", result.returncode, "findings", len(report.get("results", [])), flush=True)
    return result.returncode, report


def main():
    DESTINATION.mkdir(exist_ok=False)
    accepted = True
    with tempfile.TemporaryDirectory(prefix="ox-r6-loader-scans-", dir="/tmp") as temporary:
        root = Path(temporary)
        (root / "opengrep-config").mkdir()
        (root / "opengrep-cache").mkdir()
        for label, source in (("current", CURRENT), ("original", ORIGINAL)):
            directory = root / label
            directory.mkdir()
            target = directory / "test_artifact_boundary.py"
            target.write_bytes(source.read_bytes())
            bandit = ["/usr/bin/python3", "-B", "-m", "bandit", "--quiet", "--configfile",
                      str(BANDIT_CONFIG), "--ini", str(BANDIT_INI), "--ignore-nosec", "-f", "json", str(target)]
            code, report = record("bandit-" + label, bandit, {"PYTHONPATH": str(RUNTIME / "bandit")},
                                  directory, [source, target, BANDIT_CONFIG, BANDIT_INI])
            if label == "current":
                # This observation targets removal of B102. Retained B108 fixture
                # findings remain visible and unaccepted; no baseline is applied.
                accepted = accepted and code in (0, 1) and report["errors"] == [] and not any(
                    item["test_id"] == "B102" for item in report["results"]
                )
            else:
                accepted = accepted and code == 1 and any(item["test_id"] == "B102" for item in report["results"])
            opengrep = [str(RUNTIME / "opengrep"), "scan"]
            for config in OPENGREP_CONFIGS:
                opengrep.extend(["--config", str(config)])
            opengrep.extend(["--disable-version-check", "--strict", "--no-git-ignore", "--experimental",
                             "--x-ignore-semgrepignore-files", "--disable-nosem", "--max-target-bytes", "0",
                             "--taint-intrafile", "--timeout", "0", "--timeout-threshold", "0", "--error",
                             "--json", "--project-root", str(directory), str(target)])
            env = {"XDG_CONFIG_HOME": str(root / "opengrep-config"),
                   "XDG_CACHE_HOME": str(root / "opengrep-cache"), "SEMGREP_SEND_METRICS": "off"}
            code, report = record("opengrep-" + label, opengrep, env, directory,
                                  [source, target, RUNTIME / "opengrep", *OPENGREP_CONFIGS])
            if label == "current":
                accepted = accepted and code == 0 and report["results"] == [] and report["errors"] == []
            else:
                accepted = accepted and code == 1 and any(item["check_id"].endswith("ox.python.dynamic-eval")
                                                         for item in report["results"])
    print("Targeted B102/Opengrep comparison only; other Bandit findings remain unaccepted")
    return 0 if accepted else 1


if __name__ == "__main__":
    raise SystemExit(main())
