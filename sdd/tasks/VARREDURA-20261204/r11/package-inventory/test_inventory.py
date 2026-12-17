"""Independent identity mutations for the package/consumption boundary."""

import copy
import hashlib
import json
import unittest
from pathlib import Path

from inventory import (
    InventoryError,
    derive,
    derive_reference_bindings,
    validate,
    validate_reference_bindings,
)

HERE = Path(__file__).resolve().parent


def row(name, projected=False):
    source = hashlib.sha256(("source:" + name).encode()).hexdigest()
    delivered = hashlib.sha256(("projected:" + name).encode()).hexdigest() if projected else source
    return {"path": name, "source_sha256": source, "sha256": delivered, "projection": projected}


def fixture():
    contract = {
        "schema_version": 1,
        "reference_application_paths": ["application/vendor/a/Cargo.toml.orig"],
        "configuration_paths": ["scripts/config/automation.json"],
    }
    materials = [row("application/Cargo.toml"), row("application/README.md", True), row(contract["reference_application_paths"][0]), row(contract["configuration_paths"][0])]
    consumed = [entry for entry in materials if not entry["path"].endswith(".orig")]
    bindings = [{"path": entry["path"], "sha256": entry["source_sha256"]} for entry in consumed]
    selection = [{"path": "application", "type": "directory", "mode": "755", "sha256": ""}]
    selection += [{"path": entry["path"], "sha256": entry["sha256"], "type": "file", "mode": "644"} for entry in bindings if entry["path"].startswith("application/")]
    return materials, {"inputs": bindings, "selected_inventory": selection}, contract


class InventoryTests(unittest.TestCase):
    def test_roles_and_original_delivered_hashes_are_distinct(self):
        materials, consumption, contract = fixture()
        result = derive(materials, consumption, contract)
        self.assertEqual(result["counts"], {
            "consumed_application_files": 2, "reference_application_files": 1,
            "delivered_application_files": 3, "consumed_configuration_files": 1,
            "consumption_bindings": 3, "selected_files": 2,
            "selected_directories": 1, "selected_entries": 3,
            "projected_application_files": 1,
        })
        projected = next(entry for entry in result["application_materials"] if entry["projected"])
        self.assertNotEqual(projected["source_sha256"], projected["delivered_sha256"])
        self.assertEqual(validate(result, materials, consumption, contract), result)

    def test_duplicate_identity_rejected_before_sets(self):
        for group in ("materials", "inputs", "selected_inventory", "references", "configuration"):
            with self.subTest(group=group):
                materials, consumption, contract = fixture()
                values = {
                    "materials": materials, "inputs": consumption["inputs"],
                    "selected_inventory": consumption["selected_inventory"],
                    "references": contract["reference_application_paths"],
                    "configuration": contract["configuration_paths"],
                }[group]
                values.append(copy.deepcopy(values[0]))
                with self.assertRaises(InventoryError):
                    derive(materials, consumption, contract)

    def test_omissions_and_extras_even_when_counts_match(self):
        for change in ("missing_consumed", "missing_reference", "missing_config", "extra", "replacement", "reference_replacement"):
            with self.subTest(change=change):
                materials, consumption, contract = fixture()
                if change == "missing_consumed":
                    materials.pop(0)
                elif change == "missing_reference":
                    materials.pop(2)
                elif change == "missing_config":
                    materials.pop(3)
                elif change == "extra":
                    materials.append(row("application/extra.rs"))
                elif change == "replacement":
                    materials[0] = row("application/replacement.rs")
                else:
                    materials[2] = row("application/vendor/other/Cargo.toml.orig")
                with self.assertRaises(InventoryError):
                    derive(materials, consumption, contract)

    def test_consumption_and_reference_role_swap_rejected(self):
        materials, consumption, contract = fixture()
        extra = materials[2]
        consumption["inputs"][0] = {"path": extra["path"], "sha256": extra["source_sha256"]}
        with self.assertRaises(InventoryError):
            derive(materials, consumption, contract)

    def test_binding_and_projection_mutations(self):
        for change in ("source", "delivered_as_source", "invalid_hash", "hidden_projection", "false_projection", "bool_projection", "selection_hash"):
            with self.subTest(change=change):
                materials, consumption, contract = fixture()
                if change == "source":
                    materials[0]["source_sha256"] = "a" * 64
                elif change == "delivered_as_source":
                    consumption["inputs"][1]["sha256"] = materials[1]["sha256"]
                elif change == "invalid_hash":
                    materials[0]["sha256"] = "not-a-hash"
                elif change == "hidden_projection":
                    materials[1]["projection"] = False
                elif change == "false_projection":
                    materials[0]["projection"] = True
                elif change == "bool_projection":
                    materials[1]["projection"] = 1
                else:
                    consumption["selected_inventory"][1]["sha256"] = "b" * 64
                with self.assertRaises(InventoryError):
                    derive(materials, consumption, contract)

    def test_identity_aliases_are_not_silently_normalized(self):
        for name in ("/application/a", "application/../a", "application//a", "./application/a", "application\\a", "", ".", "application/a\x00"):
            with self.subTest(name=name):
                materials, consumption, contract = fixture()
                materials[0]["path"] = name
                with self.assertRaises(InventoryError):
                    derive(materials, consumption, contract)

    def test_selected_files_and_directories_have_separate_contracts(self):
        for change in ("missing_file", "extra_file", "hashed_directory", "symlink", "outside", "bad_mode"):
            with self.subTest(change=change):
                materials, consumption, contract = fixture()
                entries = consumption["selected_inventory"]
                if change == "missing_file":
                    entries.pop()
                elif change == "extra_file":
                    entries.append({"path": "application/extra", "type": "file", "mode": "644", "sha256": "a" * 64})
                elif change == "hashed_directory":
                    entries[0]["sha256"] = "a" * 64
                elif change == "symlink":
                    entries[1]["type"] = "symlink"
                elif change == "outside":
                    entries[0]["path"] = "outside"
                else:
                    entries[0]["mode"] = "888"
                with self.assertRaises(InventoryError):
                    derive(materials, consumption, contract)

    def test_claim_is_checked_not_trusted(self):
        materials, consumption, contract = fixture()
        for change in ("count", "boolean_count", "membership", "hash", "extra", "role"):
            with self.subTest(change=change):
                claim = derive(materials, consumption, contract)
                if change == "count":
                    claim["counts"]["delivered_application_files"] += 1
                elif change == "boolean_count":
                    claim["counts"]["reference_application_files"] = True
                elif change == "membership":
                    claim["sets"]["consumed_application"][0] = "application/swapped"
                elif change == "hash":
                    claim["application_materials"][0]["delivered_sha256"] = "f" * 64
                elif change == "extra":
                    claim["unexpected"] = "not part of schema"
                else:
                    claim["application_materials"][0]["purpose"] = "reference"
                with self.assertRaises(InventoryError):
                    validate(claim, materials, consumption, contract)

    def test_qualified_reference_objects_reconcile_by_identity(self):
        reference = HERE.parents[1] / "r10/validation"
        manifest = json.loads((reference / "manifest.json").read_bytes())
        consumption = json.loads((reference / "cargo-consumption-material.json").read_bytes())
        contract = json.loads((HERE / "inventory-contract.json").read_bytes())
        result = derive(manifest["materials"], consumption, contract)
        counts = result["counts"]
        self.assertEqual((counts["consumed_application_files"], counts["reference_application_files"], counts["delivered_application_files"]), (414, 5, 419))
        self.assertEqual((counts["consumption_bindings"], counts["selected_files"], counts["selected_directories"], counts["selected_entries"]), (415, 414, 99, 513))
        self.assertEqual(counts["projected_application_files"], 6)
        self.assertEqual(manifest["application_inputs"], 416)
        self.assertNotEqual(manifest["application_inputs"], counts["delivered_application_files"])


def reference_fixture():
    materials, consumption, contract = fixture()
    materials[0] = row("application/Cargo.toml", True)
    extra = "scripts/config/clippy.toml"
    materials.append(row(extra))
    contract["consumption_only_application_paths"] = ["application/README.md"]
    contract["reference_configuration_paths"] = ["scripts/config/automation.json", extra]
    references = [{"path": entry["path"], "sha256": entry["source_sha256"]}
                  for entry in materials if entry["path"] != "application/README.md"]
    return materials, consumption, contract, references


class ReferenceBindingTests(unittest.TestCase):
    def test_same_cardinality_has_distinct_members(self):
        args = reference_fixture()
        result = derive_reference_bindings(*args)
        self.assertEqual(result["counts"], {
            "reference_application_files": 2, "consumed_application_files": 2,
            "shared_application_files": 1, "reference_only_application_files": 1,
            "consumption_only_application_files": 1, "union_application_files": 3,
            "reference_configuration_files": 2, "reference_bindings": 4,
        })
        self.assertEqual(result["sets"]["consumption_only_application"], ["application/README.md"])
        self.assertTrue(result["reference_materials"][0]["projected"])
        self.assertEqual(validate_reference_bindings(result, *args), result)

    def test_reference_members_hashes_and_roles_fail_closed(self):
        for change in ("duplicate", "missing_reference", "extra_reference", "equal_count_replacement",
                       "consume_reference", "consume_clippy", "missing_configuration", "extra_configuration",
                       "shared_hash", "reference_hash", "projection_hash", "include_consumption_only",
                       "missing_shared", "wrong_consumption_only", "duplicate_contract", "configuration_in_app"):
            with self.subTest(change=change):
                materials, consumption, contract, refs = reference_fixture()
                if change == "duplicate":
                    refs.append(copy.deepcopy(refs[0]))
                elif change == "missing_reference":
                    refs.pop(1)
                elif change == "extra_reference":
                    refs.append({"path": "application/extra.rs", "sha256": "a" * 64})
                elif change == "equal_count_replacement":
                    refs[1]["path"] = "application/replaced.orig"
                elif change == "consume_reference":
                    consumption["inputs"][0] = copy.deepcopy(refs[1])
                elif change == "consume_clippy":
                    consumption["inputs"].append(copy.deepcopy(refs[-1]))
                elif change == "missing_configuration":
                    refs.pop()
                elif change == "extra_configuration":
                    refs.append({"path": "scripts/extra.toml", "sha256": "a" * 64})
                elif change == "shared_hash":
                    refs[0]["sha256"] = "a" * 64
                elif change == "reference_hash":
                    refs[1]["sha256"] = "a" * 64
                elif change == "projection_hash":
                    refs[0]["sha256"] = materials[0]["sha256"]
                elif change == "include_consumption_only":
                    refs.append(copy.deepcopy(consumption["inputs"][1]))
                elif change == "missing_shared":
                    refs.pop(0)
                elif change == "wrong_consumption_only":
                    contract["consumption_only_application_paths"] = ["application/Cargo.toml"]
                elif change == "duplicate_contract":
                    contract["reference_configuration_paths"].append(contract["reference_configuration_paths"][0])
                else:
                    contract["reference_configuration_paths"] = ["application/Cargo.toml"]
                with self.assertRaises(InventoryError):
                    derive_reference_bindings(materials, consumption, contract, refs)

    def test_false_reference_claims_rejected(self):
        args = reference_fixture()
        for change in ("count", "membership", "role", "hash", "extra"):
            with self.subTest(change=change):
                result = derive_reference_bindings(*args)
                if change == "count":
                    result["counts"]["shared_application_files"] = 2
                elif change == "membership":
                    result["sets"]["reference_only_application"] = ["application/README.md"]
                elif change == "role":
                    result["reference_materials"][0]["purpose"] = "consumed"
                elif change == "hash":
                    result["reference_materials"][0]["source_sha256"] = "a" * 64
                else:
                    result["extra"] = True
                with self.assertRaises(InventoryError):
                    validate_reference_bindings(result, *args)

    def test_actual_reference_and_consumption_sets_have_409_shared(self):
        reference = HERE.parents[1] / "r10/validation"
        manifest = json.loads((reference / "manifest.json").read_bytes())
        consumption = json.loads((reference / "cargo-consumption-material.json").read_bytes())
        contract = json.loads((HERE / "inventory-contract.json").read_bytes())
        raw = json.loads((HERE.parents[1] / "r4/rust/inputs.json").read_bytes())
        rows = [{"path": name, "sha256": value} for name, value in raw.items()]
        result = derive_reference_bindings(manifest["materials"], consumption, contract, rows)
        self.assertEqual(result["counts"], {
            "reference_application_files": 414, "consumed_application_files": 414,
            "shared_application_files": 409, "reference_only_application_files": 5,
            "consumption_only_application_files": 5, "union_application_files": 419,
            "reference_configuration_files": 2, "reference_bindings": 416,
        })
        self.assertEqual(result["sets"]["reference_only_application"], sorted(contract["reference_application_paths"]))
        self.assertEqual(result["sets"]["consumption_only_application"], sorted(contract["consumption_only_application_paths"]))


if __name__ == "__main__":
    unittest.main()
