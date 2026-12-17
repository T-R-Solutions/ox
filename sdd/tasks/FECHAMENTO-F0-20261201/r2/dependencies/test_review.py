#!/usr/bin/env python3
"""Independent examples from Cargo range rules and advisory boundaries."""

import unittest
from itertools import pairwise

from review import Version, disposition, matches


class SemverTests(unittest.TestCase):
    def test_numeric_not_lexicographic(self):
        self.assertGreater(Version("0.18.5"), Version("0.9.0"))
        self.assertGreater(Version("1.12.1"), Version("1.11.1"))

    def test_patched_boundary(self):
        for actual, expected in [("0.40.9", False), ("0.41.0", True), ("0.41.1", True)]:
            with self.subTest(actual=actual):
                self.assertEqual(matches(actual, ">= 0.41.0"), expected)

    def test_unaffected_boundary(self):
        self.assertTrue(matches("0.3.9", "<= 0.3.9"))
        self.assertFalse(matches("0.3.10", "<= 0.3.9"))

    def test_conjunction(self):
        for actual, expected in [
            ("0.2.8", False),
            ("0.2.9", True),
            ("0.2.10", True),
            ("0.3.0", False),
        ]:
            self.assertEqual(matches(actual, ">= 0.2.9, < 0.3.0"), expected)

    def test_caret_zero_major(self):
        self.assertTrue(matches("0.3.9", "^0.3.4"))
        self.assertFalse(matches("0.4.0", "^0.3.4"))
        self.assertTrue(matches("0.0.3", "^0.0.3"))
        self.assertFalse(matches("0.0.4", "^0.0.3"))
        self.assertTrue(matches("1.9.0", "1.2.3"))
        self.assertFalse(matches("2.0.0", "1.2.3"))

    def test_exact_and_strict(self):
        self.assertTrue(matches("0.15.0", "=0.15.0"))
        self.assertFalse(matches("0.15.1", "=0.15.0"))
        self.assertFalse(matches("1.0.0", "> 1.0.0"))
        self.assertTrue(matches("1.0.1", "> 1.0.0"))

    def test_prerelease_admission_and_order(self):
        ordered = [
            "1.0.0-alpha",
            "1.0.0-alpha.1",
            "1.0.0-alpha.beta",
            "1.0.0-beta",
            "1.0.0-beta.2",
            "1.0.0-beta.11",
            "1.0.0-rc.1",
            "1.0.0",
        ]
        for a, b in pairwise(ordered):
            self.assertLess(Version(a), Version(b))
        self.assertFalse(matches("1.1.0-beta", ">= 1.0.0"))
        self.assertTrue(matches("1.0.0-beta", ">= 1.0.0-alpha"))
        self.assertFalse(matches("1.0.1-beta", ">= 1.0.0-alpha"))
        self.assertTrue(matches("1.0.1", ">= 1.0.0-alpha"))

    def test_build_metadata_ignored(self):
        self.assertEqual(Version("1.0.0+build.1"), Version("1.0.0+build.2"))

    def test_unknown_grammar_rejected(self):
        for req in [">= 1", "1.*", "~1.2.3", "1.0.0 || 2.0.0", "malformed"]:
            with self.assertRaises(ValueError):
                matches("1.2.3", req)

    def test_union_and_unmaintained(self):
        advisory = {"advisory": {"informational": "unmaintained"}, "versions": {"patched": []}}
        self.assertEqual(disposition("0.25.1", advisory), "affected")
        advisory["versions"] = {"patched": [">= 0.10.3, < 1.0.0", ">= 1.0.2"]}
        self.assertEqual(disposition("1.0.2", advisory), "patched")
        self.assertEqual(disposition("1.0.1", advisory), "affected")

    def test_withdrawn_precedes_range(self):
        self.assertEqual(
            disposition(
                "1.0.0", {"advisory": {"withdrawn": "2026-01-01"}, "versions": {"patched": []}}
            ),
            "withdrawn",
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
