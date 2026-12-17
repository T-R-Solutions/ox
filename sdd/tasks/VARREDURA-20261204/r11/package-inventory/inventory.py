"""Reconcile supplied inventory objects without opening any path they contain.

This checks identity, role and hash coherence. It does not authenticate the
consumption artifact or reobserve a native consumer or physical source files.
"""

import argparse
import json
import re
from pathlib import Path, PurePosixPath


class InventoryError(ValueError):
    """A supplied set, binding or declared inventory is inconsistent."""


def identity(value):
    if not isinstance(value, str) or not value or "\x00" in value or "\\" in value:
        raise InventoryError("Identity must be a nonempty POSIX relative path")
    path = PurePosixPath(value)
    if path.is_absolute() or ".." in path.parts or str(path) != value or value == ".":
        raise InventoryError("Identity must be canonical and relative")
    return value


def sha256(value):
    if not isinstance(value, str) or re.fullmatch(r"[0-9a-f]{64}", value) is None:
        raise InventoryError("Expected an explicit lowercase SHA-256")
    return value


def indexed(rows, label):
    if not isinstance(rows, list):
        raise InventoryError(label + " must be an array")
    result = {}
    for row in rows:
        if not isinstance(row, dict):
            raise InventoryError(label + " must contain objects")
        name = identity(row.get("path"))
        if name in result:
            raise InventoryError(label + " contains duplicate identity: " + name)
        result[name] = row
    return result


def named_set(values, label):
    if not isinstance(values, list):
        raise InventoryError(label + " must be an array")
    names = [identity(value) for value in values]
    if len(names) != len(set(names)):
        raise InventoryError(label + " contains duplicate identity")
    return set(names)


def same(actual, expected, label):
    if actual != expected:
        missing = sorted(expected - actual)
        extra = sorted(actual - expected)
        raise InventoryError(f"{label}: missing={missing!r}; extra={extra!r}")


def material(row, purpose):
    original = sha256(row.get("source_sha256"))
    delivered = sha256(row.get("sha256"))
    projected = row.get("projection")
    if type(projected) is not bool or projected != (original != delivered):
        raise InventoryError("Projection flag disagrees with original/delivered hashes")
    return {
        "path": identity(row["path"]),
        "purpose": purpose,
        "source_sha256": original,
        "delivered_sha256": delivered,
        "projected": projected,
        "projection_detail": {
            "changed_lines": row.get("changed_lines"),
            "line_counts": row.get("line_counts"),
            "line_mapping_limit": row.get("line_mapping_limit"),
        } if projected else None,
    }


def derive(material_rows, consumption, contract):
    """Derive sets/counts from separately supplied material and consumption data."""
    if not isinstance(consumption, dict) or not isinstance(contract, dict):
        raise InventoryError("Consumption and contract must be objects")
    if type(contract.get("schema_version")) is not int or contract["schema_version"] != 1:
        raise InventoryError("Unsupported inventory contract")
    references = named_set(contract.get("reference_application_paths"), "references")
    configurations = named_set(contract.get("configuration_paths"), "configuration")
    if not references or any(not name.startswith("application/") for name in references):
        raise InventoryError("References must name application material")
    if not configurations or any(name.startswith("application/") for name in configurations):
        raise InventoryError("Configuration must be separate from application material")
    materials = indexed(material_rows, "materials")
    bindings = indexed(consumption.get("inputs"), "consumption bindings")
    consumed = {name for name in bindings if name.startswith("application/")}
    if not consumed:
        raise InventoryError("Application consumption is empty")
    same(set(bindings) - consumed, configurations, "configuration bindings")
    if consumed & references:
        raise InventoryError("Consumption and reference roles overlap")
    delivered = {name for name in materials if name.startswith("application/")}
    same(delivered, consumed | references, "delivered application")
    if not configurations <= set(materials):
        raise InventoryError("Consumed configuration is not delivered")
    for name, binding in bindings.items():
        if sha256(binding.get("sha256")) != sha256(materials[name].get("source_sha256")):
            raise InventoryError("Consumption does not bind the original source: " + name)

    selected = indexed(consumption.get("selected_inventory"), "selected inventory")
    selected_files, directories = set(), set()
    for name, entry in selected.items():
        if name != "application" and not name.startswith("application/"):
            raise InventoryError("Selected entry is outside application")
        if not isinstance(entry.get("mode"), str) or re.fullmatch(r"[0-7]{3,4}", entry["mode"]) is None:
            raise InventoryError("Selected entry lacks an explicit mode")
        if entry.get("type") == "file":
            selected_files.add(name)
            if name not in bindings or sha256(entry.get("sha256")) != bindings[name]["sha256"]:
                raise InventoryError("Selected file binding differs: " + name)
        elif entry.get("type") == "directory" and entry.get("sha256") == "":
            directories.add(name)
        else:
            raise InventoryError("Unknown selected type or hashed directory")
    same(selected_files, consumed, "selected files")
    application = [material(materials[name], "consumed" if name in consumed else "reference") for name in sorted(delivered)]
    configuration = [material(materials[name], "configuration") for name in sorted(configurations)]
    return {
        "schema_version": 1,
        "identity": "Lexical POSIX relative path; no dereference or physical observation",
        "sets": {
            "consumed_application": sorted(consumed),
            "application_references": sorted(references),
            "consumed_configuration": sorted(configurations),
        },
        "counts": {
            "consumed_application_files": len(consumed),
            "reference_application_files": len(references),
            "delivered_application_files": len(delivered),
            "consumed_configuration_files": len(configurations),
            "consumption_bindings": len(bindings),
            "selected_files": len(selected_files),
            "selected_directories": len(directories),
            "selected_entries": len(selected),
            "projected_application_files": sum(entry["projected"] for entry in application),
        },
        "application_materials": application,
        "configuration_materials": configuration,
        "limits": "Coherence of supplied objects only. Source authentication, current physical bytes and native consumption require separate observation.",
    }



def derive_reference_bindings(material_rows, consumption, contract, reference_rows):
    """Reconcile a distinct reference index against consumed and delivered identities."""
    application = derive(material_rows, consumption, contract)
    materials = indexed(material_rows, "materials")
    references = indexed(reference_rows, "reference bindings")
    consumed = set(application["sets"]["consumed_application"])
    reference_only = set(application["sets"]["application_references"])
    consumed_only = named_set(contract.get("consumption_only_application_paths"), "consumption-only paths")
    configurations = named_set(contract.get("reference_configuration_paths"), "reference configuration")
    if not consumed_only or not consumed_only <= consumed:
        raise InventoryError("Consumption-only identities must be positively consumed application paths")
    if not configurations or any(name.startswith("application/") for name in configurations):
        raise InventoryError("Reference configuration must be separate from application")
    reference_application = {name for name in references if name.startswith("application/")}
    same(set(references) - reference_application, configurations, "reference configuration")
    same(reference_application - consumed, reference_only, "reference-only application")
    same(consumed - reference_application, consumed_only, "consumption-only application")
    delivered = {name for name in materials if name.startswith("application/")}
    same(reference_application | consumed, delivered, "reference/consumption union")
    if not set(references) <= set(materials):
        raise InventoryError("Reference binding is not delivered")
    for name, binding in references.items():
        if sha256(binding.get("sha256")) != sha256(materials[name].get("source_sha256")):
            raise InventoryError("Reference does not bind the original source: " + name)
    shared = reference_application & consumed
    return {
        "schema_version": 1,
        "sets": {
            "reference_application": sorted(reference_application),
            "shared_application": sorted(shared),
            "reference_only_application": sorted(reference_only),
            "consumption_only_application": sorted(consumed_only),
            "union_application": sorted(delivered),
            "reference_configuration": sorted(configurations),
            "consumed_configuration": application["sets"]["consumed_configuration"],
        },
        "counts": {
            "reference_application_files": len(reference_application),
            "consumed_application_files": len(consumed),
            "shared_application_files": len(shared),
            "reference_only_application_files": len(reference_only),
            "consumption_only_application_files": len(consumed_only),
            "union_application_files": len(delivered),
            "reference_configuration_files": len(configurations),
            "reference_bindings": len(references),
        },
        "reference_materials": [material(materials[name], "reference-index") for name in sorted(references)],
        "limits": "Distinct supplied index and consumption sets; no paths followed or native observation inferred.",
    }


def validate_reference_bindings(claim, material_rows, consumption, contract, reference_rows):
    expected = derive_reference_bindings(material_rows, consumption, contract, reference_rows)
    if json.dumps(claim, sort_keys=True) != json.dumps(expected, sort_keys=True):
        raise InventoryError("Declared reference inventory differs from its identities and bindings")
    return expected


def validate(claim, material_rows, consumption, contract):
    expected = derive(material_rows, consumption, contract)
    # JSON serialization also distinguishes bool from int and rejects extra keys.
    if json.dumps(claim, sort_keys=True) != json.dumps(expected, sort_keys=True):
        raise InventoryError("Declared inventory differs from its derived sets and bindings")
    return expected


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("consumption", type=Path)
    parser.add_argument("contract", type=Path)
    parser.add_argument("--claim", type=Path)
    options = parser.parse_args()
    manifest = json.loads(options.manifest.read_bytes())
    consumption = json.loads(options.consumption.read_bytes())
    contract = json.loads(options.contract.read_bytes())
    result = derive(manifest["materials"], consumption, contract)
    if options.claim:
        validate(json.loads(options.claim.read_bytes()), manifest["materials"], consumption, contract)
    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
