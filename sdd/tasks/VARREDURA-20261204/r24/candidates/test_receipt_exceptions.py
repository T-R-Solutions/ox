"""Exercise each of the 22 exact receipt exceptions with real directory scans."""

import hashlib
import json
import os
import re
import stat
import subprocess
import sys
import tempfile
import tomllib
import unittest
from collections import Counter
from pathlib import Path, PurePosixPath

sys.path.insert(0, str(Path(__file__).resolve().parents[5] / "scripts/tests"))
from support import environment

ROOT = Path(__file__).resolve().parents[5]
HERE = Path(__file__).parent
ORIGINAL = HERE / "originals/gitleaks.toml.txt"
POLICY = ROOT / "scripts/config/native/gitleaks/gitleaks.toml"
if os.environ.get("OX_RECEIPT_POLICY_ORIGINAL") == "1":
    POLICY = ORIGINAL
SCANNER = ROOT / ".local/tasks/VARREDURA-20261204/recovery-r4/scanner-runtime/gitleaks"
OCCURRENCES = json.loads((HERE / "occurrences.json").read_bytes())
RECORD = os.environ.get("OX_RECEIPT_SCAN_RECORD")
if RECORD is not None and RECORD not in {"current", "original"}:
    raise ValueError("Only the fixed current/original receipt destinations are permitted")
SCAN_NUMBER = 0


def observed_lines():
    result = []
    for item in OCCURRENCES:
        path = ROOT / item["path"]
        data = path.read_bytes()
        if hashlib.sha256(data).hexdigest() != item["source_file_sha256"]:
            raise AssertionError(f"Receipt drift: {item['path']}")
        line = data.decode().splitlines()[item["line"] - 1]
        if hashlib.sha256(line.encode()).hexdigest() != item["line_sha256"]:
            raise AssertionError(f"Line drift: {item['path']}:{item['line']}")
        result.append((item, line))
    return result


def projection(mutation=None):
    files = {}
    expected = set()
    for index, (item, line) in enumerate(observed_lines()):
        path = item["path"]
        if mutation == "path":
            named = Path(path)
            path = str(named.with_name(named.stem + "-changed" + named.suffix))
        changed = line
        if mutation == "digest":
            changed = line.replace(item["sha256"], hashlib.sha256(f"changed {index}".encode()).hexdigest())
        elif mutation == "key":
            changed = line.replace(item["source"], item["source"].replace(".rs", "-changed.rs"))
        elif mutation == "quotes":
            changed = line.replace('"', "'")
        elif mutation == "punctuation":
            changed = line.removesuffix(",") + ";"
        elif mutation == "indent":
            changed = " " + line
        lines = files.setdefault(path, [])
        lines.extend([""] * (item["line"] - len(lines)))
        lines[item["line"] - 1] = changed
        expected.add((path, item["line"]))
    if mutation == "new-secret":
        expected.clear()
        for index, item in enumerate(OCCURRENCES):
            lines = files[item["path"]]
            value = hashlib.sha256(f"synthetic new receipt credential {index}".encode()).hexdigest()
            lines.append(f'  "api_key_{index}": "{value}",')
            expected.add((item["path"], len(lines)))
    return files, expected


def physical_recording_directory(directory):
    if not directory.is_absolute():
        raise ValueError("Recording directory must be absolute")
    for ancestor in [*reversed(directory.parents), directory]:
        if not stat.S_ISDIR(ancestor.lstat().st_mode):
            raise ValueError("Recording ancestor must be a physical directory")


def recording_paths(number, *, create):
    physical_recording_directory(HERE)
    destination = HERE / ("scans-" + RECORD)
    missing = False
    try:
        metadata = destination.lstat()
    except FileNotFoundError:
        if not create:
            raise
        missing = True
    else:
        if not stat.S_ISDIR(metadata.st_mode):
            raise ValueError("Recording destination must be a physical directory")
    stem = f"scan-{number:02d}"
    paths = tuple(destination / (stem + suffix)
                  for suffix in (".stdout.log", ".stderr.log", ".receipt.json"))
    for path in paths:
        try:
            path.lstat()
        except FileNotFoundError:
            continue
        raise FileExistsError(path)
    if missing:
        destination.mkdir()
    physical_recording_directory(destination)
    return destination, paths


def scan(files, policy=POLICY):
    global SCAN_NUMBER
    if not isinstance(files, dict):
        raise ValueError("Scan projection must be a mapping of relative POSIX paths")
    projected_files = tuple(files.items())
    for path, _lines in projected_files:
        if not isinstance(path, str) or not path or "\\" in path or "\x00" in path:
            raise ValueError("Invalid scan projection path")
        relative = PurePosixPath(path)
        if (relative.is_absolute() or relative.as_posix() != path or not relative.parts or
                any(part in {".", ".."} for part in relative.parts)):
            raise ValueError("Noncanonical or escaping scan projection path")
    recording = None
    if RECORD is not None:
        recording = recording_paths(SCAN_NUMBER + 1, create=True)
    SCAN_NUMBER += 1
    with tempfile.TemporaryDirectory(prefix="ox-receipt-exceptions-") as temporary:
        directory = Path(temporary)
        projected = []
        for path, lines in projected_files:
            target = directory / path
            target.parent.mkdir(parents=True, exist_ok=True)
            data = ("\n".join(lines) + "\n").encode()
            with target.open("xb") as output:
                output.write(data)
            projected.append({"path": path, "sha256": hashlib.sha256(data).hexdigest()})
        command = [str(SCANNER), "dir", "--config", str(policy), "--no-banner", "--no-color",
                   "--redact", "--ignore-gitleaks-allow", "--gitleaks-ignore-path",
                   str(directory / "no-ignore-file"), "--report-format", "json", "--report-path",
                   "-", "."]
        result = subprocess.run(command, cwd=directory, text=True, capture_output=True,
                                timeout=30, check=False, env=environment())
        if recording is not None:
            destination, paths = recording_paths(SCAN_NUMBER, create=False)
            for path, data in zip(paths[:2], (result.stdout, result.stderr), strict=True):
                physical_recording_directory(destination)
                with path.open("x") as out:
                    out.write(data)
            receipt = {"command": command, "cwd": str(directory), "exit": result.returncode,
                       "inputs": [{"path": str(policy), "sha256": hashlib.sha256(policy.read_bytes()).hexdigest()},
                                  {"path": str(SCANNER), "sha256": hashlib.sha256(SCANNER.read_bytes()).hexdigest()},
                                  *projected],
                       "stdout_sha256": hashlib.sha256(result.stdout.encode()).hexdigest(),
                       "stderr_sha256": hashlib.sha256(result.stderr.encode()).hexdigest()}
            physical_recording_directory(destination)
            with paths[2].open("x") as out:
                json.dump(receipt, out, indent=2)
        if result.returncode not in (0, 1):
            raise AssertionError(f"Scanner failed ({result.returncode}): {result.stderr}")
        return result.returncode, json.loads(result.stdout)


class ReceiptExceptionsTests(unittest.TestCase):
    def test_exact_22_prefix_preservation_and_individual_conjunctions(self):
        previous_bytes = ORIGINAL.read_bytes()
        current_bytes = POLICY.read_bytes()
        self.assertTrue(current_bytes.startswith(previous_bytes))
        previous = tomllib.loads(previous_bytes.decode())
        current = tomllib.loads(current_bytes.decode())
        self.assertTrue(current["extend"]["useDefault"])
        self.assertEqual(len(previous["allowlists"]), 197)
        self.assertEqual(len(current["allowlists"]), 219)
        self.assertEqual(current["allowlists"][:197], previous["allowlists"])
        self.assertEqual(len(OCCURRENCES), 22)
        for item, (occurrence, line) in zip(current["allowlists"][197:], observed_lines(), strict=True):
            self.assertEqual(item["targetRules"], ["generic-api-key"])
            self.assertEqual(item["condition"], "AND")
            self.assertEqual(item["regexTarget"], "line")
            self.assertEqual(len(item["paths"]), 1)
            self.assertEqual(len(item["regexes"]), 1)
            self.assertIsNotNone(re.fullmatch(item["paths"][0], occurrence["path"]))
            self.assertIsNotNone(re.fullmatch(item["paths"][0], "/project/" + occurrence["path"]))
            self.assertIsNotNone(re.fullmatch(item["regexes"][0], line))
            self.assertEqual(json.loads("{" + line.strip().rstrip(",") + "}")[occurrence["source"]],
                             occurrence["sha256"])

    def test_each_digest_matches_the_named_source_bytes(self):
        for item, _line in observed_lines():
            with self.subTest(path=item["path"], line=item["line"]):
                self.assertEqual(hashlib.sha256((ROOT / item["source"]).read_bytes()).hexdigest(),
                                 item["sha256"])
        self.assertEqual(Counter(item["classification"] for item in OCCURRENCES),
                         {"candidate-awaiting-independent-review": 20,
                          "independently-confirmed-Machete": 2})

    def test_current_policy_accepts_all_22_exact_lines(self):
        files, _expected = projection()
        self.assertEqual(scan(files), (0, []))

    def test_original_policy_detects_all_22_exact_lines(self):
        files, expected = projection()
        code, findings = scan(files, ORIGINAL)
        self.assertEqual(code, 1)
        self.assertEqual({(item["File"], item["StartLine"]) for item in findings}, expected)
        self.assertEqual(len(findings), 22)
        self.assertEqual({item["RuleID"] for item in findings}, {"generic-api-key"})

    def test_each_independent_mutation_is_detected_at_each_occurrence(self):
        for mutation in ("path", "key", "digest", "quotes", "punctuation", "indent", "new-secret"):
            with self.subTest(mutation=mutation):
                files, expected = projection(mutation)
                code, findings = scan(files)
                self.assertEqual(code, 1)
                self.assertEqual(len(findings), 22)
                self.assertEqual({(item["File"], item["StartLine"]) for item in findings}, expected)
                self.assertEqual({item["RuleID"] for item in findings}, {"generic-api-key"})


if __name__ == "__main__":
    unittest.main(verbosity=2)
