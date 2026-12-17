"""Synthetic streams only; source common/progress/logs, no catalog or runner."""

import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[5] / "scripts/tests"))
from support import environment

REPO = Path(__file__).resolve().parents[5]
sys.dont_write_bytecode = True

LINK = b"FAIL: Broken/escaping link: docs/a.md: gone.md\n"
PRIVATE = b"SYNTHETIC_PRIVATE_DIAGNOSTIC"
SHELL = '''source "$1/scripts/lib/common.sh"
ROOT=$2
source "$1/scripts/lib/progress.sh"
PROGRESS_RUN=$2 PROGRESS_TOTAL=3 PROGRESS_DONE=0 PROGRESS_INDEX=1
PROGRESS_ID=$3 PROGRESS_STARTED=$SECONDS PROGRESS_ACTIVE=true
PROGRESS_WATCH='' PROGRESS_TTY=false PROGRESS_CONTROL=false PROGRESS_COLOR=false
PROGRESS_CANCELLED=false PROGRESS_REFERENCES=() PROGRESS_PUBLISHED=''
PROGRESS_DIRECTORY=$2
progress_end "$2/result.json"
'''


class SyntheticProgressTests(unittest.TestCase):
    def observe(self, stdout=b"", stderr=b"", phase="ox", code=1, extra_sources=()):
        with tempfile.TemporaryDirectory(prefix="ox-progress-synthetic-") as temporary:
            root = Path(temporary)
            (root / "docs").mkdir()
            (root / "docs/a.md").write_text("[missing](gone.md)\n")
            for source in extra_sources:
                (root / source).write_text("[missing](gone.md)\n")
            raw = {"stdout.log": stdout, "stderr.log": stderr,
                   "result.json": json.dumps({"state": "failed", "exit_code": code,
                                              "tool_exit_code": code,
                                              "reason": PRIVATE.decode()}).encode()}
            for name, data in raw.items():
                (root / name).write_bytes(data)
            observed = subprocess.run(["/bin/bash", "-c", SHELL, "_", str(REPO), str(root), phase],
                                      env=environment(HOME=temporary, TMPDIR=temporary),
                                      capture_output=True, timeout=30, check=False)
            self.assertEqual(observed.returncode, 0, observed.stderr.decode(errors="replace"))
            self.assertEqual(observed.stdout, b"")
            text = observed.stderr.decode("utf-8")
            self.assertIn("[FALHA]", text)
            self.assertIn(f"Código: {code}.", text)
            self.assertNotIn(PRIVATE.decode(), text)
            self.assertNotIn("\x1b", text)
            for name, data in raw.items():
                self.assertEqual((root / name).read_bytes(), data, name)
            projection = root / "progress-governance.json"
            parsed = json.loads(projection.read_bytes()) if projection.exists() else None
            if parsed is not None:
                for row in parsed["streams"]:
                    data = raw[row["stream"] + ".log"]
                    self.assertEqual(row["sample_sha256"], hashlib.sha256(data[:65536]).hexdigest())
                    self.assertEqual(row["raw_sha256"], None if len(data) > 65536 else hashlib.sha256(data).hexdigest())
                    self.assertEqual(row["truncated"], len(data) > 65536)
            return parsed, text

    def test_stdout_links_and_empty_stderr(self):
        projection, text = self.observe(LINK)
        self.assertEqual(projection["selected"], ["stdout"])
        self.assertEqual([s["recognized"] for s in projection["streams"]], [1, 0])
        self.assertIn("stream vazio", text)

    def test_stderr_links_and_empty_stdout(self):
        projection, _ = self.observe(stderr=LINK)
        self.assertEqual(projection["selected"], ["stderr"])
        self.assertEqual([s["recognized"] for s in projection["streams"]], [0, 1])

    def test_both_streams_preserve_provenance(self):
        projection, _ = self.observe(LINK, LINK)
        self.assertEqual(projection["selected"], ["stdout", "stderr"])
        self.assertEqual([s["recognized"] for s in projection["streams"]], [1, 1])

    def test_nine_unknown_sdd_records_have_no_inferred_cause(self):
        projection, text = self.observe((b"FAIL: SDD: " + PRIVATE + b"\n") * 9)
        self.assertEqual(projection["streams"][0]["recognized"], 0)
        self.assertEqual(projection["streams"][0]["unknown_records"], 9)
        self.assertIn("causa não determinada", text)

    def test_unknown_stderr_remains_counted_when_stdout_is_known(self):
        projection, text = self.observe(LINK, PRIVATE + b"\n")
        self.assertEqual(projection["selected"], ["stdout"])
        self.assertEqual(projection["streams"][1]["unknown_records"], 1)
        self.assertIn("Diagnóstico Ox (stderr)", text)

    def test_empty_streams_are_explicit(self):
        projection, text = self.observe()
        self.assertEqual(projection["selected"], [])
        self.assertEqual([s["status"] for s in projection["streams"]], ["empty", "empty"])
        self.assertIn("causa não determinada", text)

    def test_controls_invalid_utf8_and_unsafe_fields_are_not_echoed(self):
        data = b"\x1b]0;" + PRIVATE + b"\x07\n\xff\nFAIL: Broken/escaping link: docs/" + PRIVATE + b".md: gone.md\n"
        projection, text = self.observe(data)
        self.assertEqual(projection["streams"][0]["unknown_records"], 2)
        self.assertEqual(projection["streams"][0]["recognized"], 1)
        self.assertEqual(projection["streams"][0]["unsafe_fields"], 1)
        self.assertNotIn("\ufffd", text)

    def test_exact_limit_and_truncated_final_fragment(self):
        for extra in (0, 1):
            with self.subTest(extra=extra):
                data = LINK + b"X" * (65536 - len(LINK) + extra)
                projection, text = self.observe(data)
                row = projection["streams"][0]
                self.assertEqual(row["bytes_read"], 65536)
                self.assertEqual(row["recognized"], 1)
                self.assertEqual(row["unknown_records"], 1 if extra == 0 else 0)
                self.assertEqual("leitura truncada em 65536 bytes" in text, bool(extra))

    def test_display_budget_discloses_omissions(self):
        # Each source field must be bound to its own local document.
        data = b"".join(b"FAIL: Broken/escaping link: docs/unknown%d.md: gone.md\n" % i for i in range(12))
        projection, text = self.observe(data, extra_sources=[f"docs/unknown{i}.md" for i in range(12)])
        row = projection["streams"][0]
        self.assertEqual(row["recognized"], 12)
        self.assertEqual(row["unsafe_fields"], 0)
        self.assertEqual(len(row["display_groups"]), 10)
        self.assertEqual(row["omitted_groups"], 2)
        self.assertEqual(row["omitted_occurrences"], 2)
        self.assertIn("2 grupos, 2 ocorrências", text)
        self.assertEqual(sum(g["count"] for g in row["groups"]), 12)

    def test_governance_test_failure_references_nonempty_stream_without_echo(self):
        for stdout, stderr in ((PRIVATE + b"\n", b""), (b"", PRIVATE + b"\n"),
                               (PRIVATE + b"\n", PRIVATE + b"\n")):
            with self.subTest(stdout=bool(stdout), stderr=bool(stderr)):
                projection, text = self.observe(stdout, stderr, "governance-tests", 2)
                self.assertIsNone(projection)
                self.assertIn("stderr.log" if stderr else "stdout.log", text)


if __name__ == "__main__":
    unittest.main(verbosity=2)
