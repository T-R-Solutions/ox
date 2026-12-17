"""Check the two reviewed manifest exceptions with an actual directory scan.

Only nominal manifest lines and the explicit policy are projected. No repository
fixture copier, Git/history mode, or broad directory scan is used.
"""

import hashlib
import json
import os
import re
import subprocess
import tempfile
import tomllib
import unittest
from pathlib import Path

from support import environment

ROOT = Path(__file__).resolve().parents[2]
POLICY = ROOT / "scripts/config/native/gitleaks/gitleaks.toml"
ORIGINAL = ROOT / "sdd/tasks/VARREDURA-20261204/r5/gitleaks/originals/gitleaks.toml"
if os.environ.get("OX_GITLEAKS_ORIGINAL") == "1":
    POLICY = ORIGINAL
MANIFEST = Path("sdd/tasks/VARREDURA-20261204/r4/rust/inputs.json")
SOURCES = (
    "application/crates/ox-ui/src/tokens.rs",
    "application/vendor/png-0.18.1/src/benchable_apis.rs",
)
SCANNER = ROOT / ".local/tasks/VARREDURA-20261204/recovery-r4/scanner-runtime/gitleaks"


def reviewed_lines():
    lines = (ROOT / MANIFEST).read_text().splitlines()
    return [next(line for line in lines if json.dumps(key) + ":" in line) for key in SOURCES]


def scan(lines, path=MANIFEST, policy=POLICY):
    with tempfile.TemporaryDirectory(prefix="ox-gitleaks-exact-") as temporary:
        directory = Path(temporary)
        target = directory / path
        target.parent.mkdir(parents=True)
        target.write_text("\n".join(lines) + "\n")
        command = [str(SCANNER), "dir", "--config", str(policy), "--no-banner", "--no-color",
                   "--redact", "--ignore-gitleaks-allow", "--gitleaks-ignore-path",
                   str(directory / "no-ignore-file"), "--report-format", "json", "--report-path",
                   "-", "."]
        result = subprocess.run(command, cwd=directory, text=True, capture_output=True,
                                timeout=30, check=False, env=environment())
        if result.returncode not in (0, 1):
            raise AssertionError(f"Scanner failed ({result.returncode}): {result.stderr}")
        return result.returncode, json.loads(result.stdout)


class ManifestExceptionTests(unittest.TestCase):
    def test_policy_preserves_195_entries_and_defaults(self):
        original = ORIGINAL.read_bytes()
        self.assertTrue(POLICY.read_bytes().startswith(original))
        previous = tomllib.loads(original.decode())
        current = tomllib.loads(POLICY.read_text())
        self.assertTrue(current["extend"]["useDefault"])
        self.assertEqual(len(previous["allowlists"]), 195)
        self.assertGreaterEqual(len(current["allowlists"]), 197)
        self.assertEqual(current["allowlists"][:195], previous["allowlists"])
        for item, line in zip(current["allowlists"][195:197], reviewed_lines(), strict=True):
            self.assertEqual(item["targetRules"], ["generic-api-key"])
            self.assertEqual(item["condition"], "AND")
            self.assertEqual(item["regexTarget"], "line")
            self.assertEqual(len(item["paths"]), 1)
            self.assertEqual(len(item["regexes"]), 1)
            self.assertIsNotNone(re.fullmatch(item["paths"][0], str(MANIFEST)))
            self.assertIsNotNone(re.fullmatch(item["paths"][0], "/project/" + str(MANIFEST)))
            self.assertIsNotNone(re.fullmatch(item["regexes"][0], line))

    def test_manifest_hashes_match_current_rust_bytes(self):
        manifest = json.loads((ROOT / MANIFEST).read_bytes())
        for key in SOURCES:
            self.assertEqual(manifest[key], hashlib.sha256((ROOT / key).read_bytes()).hexdigest())

    def test_original_policy_detects_both_occurrences(self):
        code, findings = scan(reviewed_lines(), policy=ORIGINAL)
        self.assertEqual(code, 1)
        self.assertEqual(len(findings), 2)
        self.assertEqual({item["RuleID"] for item in findings}, {"generic-api-key"})

    def test_exact_pair_passes(self):
        self.assertEqual(scan(reviewed_lines()), (0, []))

    def test_path_mutation_detects_both(self):
        code, findings = scan(reviewed_lines(), path=MANIFEST.with_name("inputs-other.json"))
        self.assertEqual(code, 1)
        self.assertEqual(len(findings), 2)

    def test_independent_line_mutations_are_detected(self):
        for index, line in enumerate(reviewed_lines()):
            digest = json.loads("{" + line.rstrip(",") + "}")[SOURCES[index]]
            mutations = {
                "digest": line.replace(digest, hashlib.sha256(b"changed reviewed bytes").hexdigest()),
                "key": line.replace(".rs", "-changed.rs"),
                "quote": line.replace('"', "'"),
                "punctuation": line.removesuffix(",") + ";",
                "indent": " " + line,
            }
            for mutation, changed in mutations.items():
                with self.subTest(source=SOURCES[index], mutation=mutation):
                    code, findings = scan([changed])
                    self.assertEqual(code, 1)
                    self.assertEqual(len(findings), 1)
                    self.assertEqual(findings[0]["RuleID"], "generic-api-key")

    def test_new_synthetic_secret_is_detected_in_allowed_file(self):
        # Generated fixture value; no operational credential is used or copied.
        synthetic = hashlib.sha256(b"synthetic new secret for exact allowlist regression").hexdigest()
        code, findings = scan([*reviewed_lines(), f'  "api_key": "{synthetic}",'])
        self.assertEqual(code, 1)
        self.assertEqual(len(findings), 1)
        self.assertEqual(findings[0]["RuleID"], "generic-api-key")


if __name__ == "__main__":
    unittest.main(verbosity=2)
