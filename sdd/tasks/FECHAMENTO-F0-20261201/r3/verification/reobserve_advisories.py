"""Independent release-only interval evaluation of archived official advisories."""

import hashlib
import json
import re
import tomllib
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
TASK = HERE.parents[1]
R2 = TASK / "r2/dependencies"


def verify_advisory_sha256(relative, raw):
    """Authenticate the body against the preexisting I-56 SHA-256 receipt."""
    receipt = TASK / "r2/dependencies/acquisition.json"
    if any(part.is_symlink() for part in (receipt, *receipt.parents)):
        raise ValueError("Acquisition receipt has a symlink component")
    encoded = receipt.read_bytes()
    if (
        hashlib.sha256(encoded).hexdigest()
        != "5e77fd58c861f7cd3763de50c431793af24eb14d375b4f9b12ce8d9830fcb69b"
    ):
        raise ValueError("Acquisition receipt differs from the preserved I-56 input")
    entries = [row for row in json.loads(encoded) if row["path"] == relative]
    if len(entries) != 1:
        raise ValueError("Body must have exactly one preserved SHA-256 binding")
    expected = entries[0]
    if expected["bytes"] != len(raw) or expected["sha256"] != hashlib.sha256(raw).hexdigest():
        raise ValueError("Body differs from the preserved SHA-256 binding")


def version(value):
    if not (re.fullmatch("\\d+\\.\\d+\\.\\d+", value)):
        raise AssertionError(value)
    return tuple(map(int, value.split(".")))


def clause(actual, expression):
    match = re.fullmatch(r"(>=|<=|>|<|=|\^)\s*(\d+\.\d+\.\d+)", expression.strip())
    if not (match):
        raise AssertionError(expression)
    operator, reference = match.groups()
    bound = version(reference)
    if operator == "^":
        position = next((index for index, component in enumerate(bound) if component), 2)
        upper = list(bound)
        upper[position] += 1
        upper[position + 1 :] = [0] * (2 - position)
        return bound <= actual < tuple(upper)
    return {
        ">=": actual >= bound,
        "<=": actual <= bound,
        ">": actual > bound,
        "<": actual < bound,
        "=": actual == bound,
    }[operator]


def matches(actual, ranges):
    return any(
        all(clause(actual, piece) for piece in expression.split(",")) for expression in ranges
    )


def observe():
    if not (matches(version("0.41.0"), [">= 0.41.0"])):
        raise AssertionError
    if not (not matches(version("0.40.9"), [">= 0.41.0"])):
        raise AssertionError
    if not (not matches(version("0.4.0"), ["^0.3.4"])):
        raise AssertionError
    if not (matches(version("0.3.4"), ["^0.3.4"])):
        raise AssertionError
    metadata = json.loads((HERE.parent / "candidate/C-metadata.log").read_text())
    reported = json.loads((HERE.parent / "dependencies/rustsec-review.json").read_text())
    selection = json.loads((R2 / "selection.json").read_text())
    tree = json.loads((R2 / "sources/tree.json").read_text())
    if not (not tree["truncated"]):
        raise AssertionError
    names = {package["name"] for package in metadata["packages"]}
    selected = sorted(
        entry["path"]
        for entry in tree["tree"]
        if entry["type"] == "blob"
        and entry["path"].startswith("crates/")
        and entry["path"].endswith(".md")
        and entry["path"].split("/")[1] in names
    )
    if not (selected == selection["selected_paths"] and len(selected) == 31):
        raise AssertionError
    entries = {entry["path"]: entry for entry in tree["tree"]}
    advisories = []
    for name in selected:
        if not (re.fullmatch("crates/[A-Za-z0-9_-]+/RUSTSEC-\\d{4}-\\d{4}\\.md", name)):
            raise AssertionError(name)
        path = R2 / "sources" / name
        if not (all(not item.is_symlink() for item in [path, *path.parents])):
            raise AssertionError
        data = path.read_bytes()
        verify_advisory_sha256(f"r2/dependencies/sources/{name}", data)
        if not (
            hashlib.sha1(f"blob {len(data)}\x00".encode() + data, usedforsecurity=False).hexdigest()
            == entries[name]["sha"]
        ):
            raise AssertionError
        document = tomllib.loads(data.decode().split("```toml\n", 1)[1].split("```", 1)[0])
        advisories.append(document)
    expected = {
        (package["name"], package["version"], advisory["id"]): advisory["status"]
        for package in reported["packages"]
        for advisory in package["advisories"]
    }
    rows = []
    for package in metadata["packages"]:
        actual = version(package["version"])
        for advisory in advisories:
            if advisory["advisory"]["package"] != package["name"]:
                continue
            identifier = advisory["advisory"]["id"]
            withdrawn = advisory["advisory"].get("withdrawn")
            status = (
                "withdrawn"
                if withdrawn
                else "patched"
                if matches(actual, advisory["versions"].get("patched", []))
                else "unaffected"
                if matches(actual, advisory["versions"].get("unaffected", []))
                else "affected"
            )
            key = package["name"], package["version"], identifier
            if not (expected[key] == status):
                raise AssertionError
            rows.append(
                {"name": key[0], "version": key[1], "advisory": identifier, "status": status}
            )
    if not (len(rows) == len(expected) == 33):
        raise AssertionError
    return {
        "status": "PASS",
        "packages": len(metadata["packages"]),
        "official_files_reparsed": 31,
        "comparisons_recomputed": len(rows),
        "counts": dict(Counter(row["status"] for row in rows)),
        "affected": [row for row in rows if row["status"] == "affected"],
        "method": "Rebuilt official filename selection; checked Git blob IDs; reparsed TOML; independent numeric release interval evaluator.",
        "limits": [
            "Only archived r2 RustSec snapshot; no new advisory acquisition.",
            "Evaluator intentionally limited to full numeric release versions and required comparators; rejects other syntax.",
            "Existing F0 ttf-parser disposition only; no security audit, distribution grant or new exception.",
        ],
    }


if __name__ == "__main__":
    print(json.dumps(observe(), indent=2))
