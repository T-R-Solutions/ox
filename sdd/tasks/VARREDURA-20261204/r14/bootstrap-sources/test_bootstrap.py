"""Exercise bootstrap origin binding and the complete criterion set."""

import json
import unittest
from pathlib import Path

from prepare import TASK, build, check, criteria, pin, read

REPOSITORY = Path(__file__).resolve().parents[5]


class BootstrapTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.expected = build(REPOSITORY)
        cls.record = read(REPOSITORY, TASK)

    def test_all_documents_and_origins_bind_to_current_bytes(self):
        check(self.expected, dict(self.expected))
        metadata = json.loads(self.expected["bootstrap-origins.json"])
        self.assertEqual(set(metadata),{"schema","documents"})
        self.assertEqual(len(metadata["documents"]), 5)
        for item in metadata["documents"]:
            self.assertEqual(set(item),{"document","sha256","origins"})
            self.assertEqual(item["sha256"],pin(self.expected[item["document"]]))
            for origin in item["origins"]:
                self.assertEqual(set(origin),{"source","selection","form","excerpt_sha256"})

    def test_header_change_with_same_body_fails(self):
        bad = dict(self.expected)
        original = bad["contract.md"]
        bad["contract.md"] = b"# Changed heading\n" + original.split(b"\n",1)[1]
        with self.assertRaises(ValueError):
            check(self.expected,bad)

    def test_declared_origin_change_with_correct_body_fails(self):
        bad = dict(self.expected)
        meta = json.loads(bad["bootstrap-origins.json"])
        meta["documents"][0]["origins"][0]["source"] = "synthetic-authority.md"
        bad["bootstrap-origins.json"] = json.dumps(meta,ensure_ascii=False).encode()
        with self.assertRaises(ValueError):
            check(self.expected,bad)

    def test_unexpected_origin_field_fails(self):
        bad = dict(self.expected)
        meta = json.loads(bad["bootstrap-origins.json"])
        meta["documents"][0]["origins"][0]["author"] = "synthetic field"
        bad["bootstrap-origins.json"] = json.dumps(meta).encode()
        with self.assertRaises(ValueError):
            check(self.expected,bad)

    def test_added_transport_ancestor_is_rejected(self):
        bad = dict(self.expected, **{"prior-context.txt": b"fixture data"})
        with self.assertRaises(ValueError):
            check(self.expected,bad)

    def test_documentary_and_authorized_blob_criteria_are_explicit(self):
        items = criteria(self.record)
        self.assertEqual(len(items), 12)
        self.assertTrue(items[-2].startswith("- AC-11:"))
        self.assertTrue(items[-1].startswith("- AC-12:"))
        self.assertIn("Toolbox", items[-2])
        self.assertIn("dois auxiliares", items[-1])

    def test_equal_count_with_substituted_criterion_is_rejected(self):
        row = criteria(self.record)[-1]
        with self.assertRaises(ValueError):
            criteria(self.record.replace(row, row.replace("AC-12:", "AC-13:"), 1))

    def test_missing_criterion_is_rejected(self):
        row = criteria(self.record)[-1]
        with self.assertRaises(ValueError):
            criteria(self.record.replace(row,"",1))

    def test_duplicated_criterion_is_rejected(self):
        row = criteria(self.record)[-1]
        with self.assertRaises(ValueError):
            criteria(self.record+"\n"+row+"\n")

    def test_protected_scope_and_complete_acceptance_conditions_survive(self):
        rule = self.expected["rules.md"].decode()
        self.assertIn("Nenhum ADR, task, perfil ou autorização revoga a vedação",rule)
        self.assertIn("Contato incidental exige interromper",rule)
        self.assertIn("O executor recebe só o parecer publicado",rule)
        self.assertNotIn("O kit é mantido e operado",rule)
        expected = criteria(self.record)
        for row in expected:
            self.assertIn(row,self.expected["criteria.md"].decode())


if __name__=="__main__":
    unittest.main(verbosity=2)
