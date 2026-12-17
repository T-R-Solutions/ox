"""Exercise identity-based accounting, including equal-cardinality corruptions."""

import copy
import unittest
from pathlib import Path

from method import derive, validate

ORIGIN = Path(__file__).resolve().parents[5] / "sdd/tasks/FECHAMENTO-F0-20261201/r3/origin"


class ContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bindings = (ORIGIN / "upstream-bindings.json").read_bytes()
        cls.tree = (ORIGIN / "upstream-tree-object.json").read_bytes()
        cls.contract = derive(cls.bindings, cls.tree)

    def test_exact_partition_and_original_manifest_mapping(self):
        validate(self.contract, self.bindings, self.tree)
        self.assertEqual(len(self.contract["package_blobs"]), 12)
        self.assertEqual(len(self.contract["auxiliary_blobs"]), 2)
        self.assertEqual(self.contract["tree_object_count"], 211)
        self.assertTrue(self.contract["package_blobs"][0]["archive_member"].endswith("Cargo.toml.orig"))

    def test_omission_duplicate_substitution_and_compensated_counts_fail(self):
        variants = []
        missing = copy.deepcopy(self.contract)
        missing["package_blobs"].pop()
        variants.append(missing)
        duplicate = copy.deepcopy(self.contract)
        duplicate["package_blobs"][-1] = duplicate["package_blobs"][0]
        variants.append(duplicate)
        swapped = copy.deepcopy(self.contract)
        swapped["package_blobs"][-1], swapped["auxiliary_blobs"][-1] = (
            swapped["auxiliary_blobs"][-1], swapped["package_blobs"][-1]
        )
        variants.append(swapped)
        for changed in variants:
            with self.subTest(changed=changed), self.assertRaises(ValueError):
                validate(changed, self.bindings, self.tree)

    def test_changed_bytes_hash_identity_and_normalized_manifest_fail(self):
        for key, value in (
            ("bytes", 898), ("sha256", "0" * 64),
            ("upstream_path", "tiny_skia/src/other.rs"),
            ("archive_member", "iced_tiny_skia-0.14.0/Cargo.toml"),
        ):
            changed = copy.deepcopy(self.contract)
            changed["package_blobs"][0][key] = value
            with self.subTest(key=key), self.assertRaises(ValueError):
                validate(changed, self.bindings, self.tree)

    def test_changed_trust_input_and_unknown_field_fail(self):
        with self.assertRaises(ValueError):
            derive(self.bindings + b"\n", self.tree)
        with self.assertRaises(ValueError):
            derive(self.bindings, self.tree + b"\n")
        changed = dict(self.contract, accepted=True)
        with self.assertRaises(ValueError):
            validate(changed, self.bindings, self.tree)


if __name__ == "__main__":
    unittest.main(verbosity=2)
