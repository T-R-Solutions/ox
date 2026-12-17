"""Independent release-only interval evaluation of archived official advisories."""
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
import tomllib

HERE = Path(__file__).resolve().parent
TASK = HERE.parents[1]
R2 = TASK / "r2/dependencies"


def version(value):
    assert re.fullmatch(r"\d+\.\d+\.\d+", value), value
    return tuple(map(int, value.split(".")))


def clause(actual, expression):
    match = re.fullmatch(r"(>=|<=|>|<|=|\^)\s*(\d+\.\d+\.\d+)", expression.strip())
    assert match, expression
    operator, reference = match.groups()
    bound = version(reference)
    if operator == "^":
        position = next((index for index, component in enumerate(bound) if component), 2)
        upper = list(bound)
        upper[position] += 1
        upper[position + 1:] = [0] * (2 - position)
        return bound <= actual < tuple(upper)
    return {">=": actual >= bound, "<=": actual <= bound, ">": actual > bound,
            "<": actual < bound, "=": actual == bound}[operator]


def matches(actual, ranges):
    return any(all(clause(actual, piece) for piece in expression.split(",")) for expression in ranges)


def observe():
    assert matches(version("0.41.0"), [">= 0.41.0"])
    assert not matches(version("0.40.9"), [">= 0.41.0"])
    assert not matches(version("0.4.0"), ["^0.3.4"])
    assert matches(version("0.3.4"), ["^0.3.4"])
    metadata = json.loads((HERE.parent / "candidate/C-metadata.log").read_text())
    reported = json.loads((HERE.parent / "dependencies/rustsec-review.json").read_text())
    selection = json.loads((R2 / "selection.json").read_text())
    tree = json.loads((R2 / "sources/tree.json").read_text())
    assert not tree["truncated"]
    names = {package["name"] for package in metadata["packages"]}
    selected = sorted(entry["path"] for entry in tree["tree"]
                      if entry["type"] == "blob" and entry["path"].startswith("crates/")
                      and entry["path"].endswith(".md") and entry["path"].split("/")[1] in names)
    assert selected == selection["selected_paths"] and len(selected) == 31
    entries = {entry["path"]: entry for entry in tree["tree"]}
    advisories = []
    for name in selected:
        assert re.fullmatch(r"crates/[A-Za-z0-9_-]+/RUSTSEC-\d{4}-\d{4}\.md", name), name
        path = R2 / "sources" / name
        assert all(not item.is_symlink() for item in [path, *path.parents])
        data = path.read_bytes()
        assert hashlib.sha1(f"blob {len(data)}\0".encode() + data).hexdigest() == entries[name]["sha"]
        document = tomllib.loads(data.decode().split("```toml\n", 1)[1].split("```", 1)[0])
        advisories.append(document)
    expected = {(package["name"], package["version"], advisory["id"]): advisory["status"]
                for package in reported["packages"] for advisory in package["advisories"]}
    rows = []
    for package in metadata["packages"]:
        actual = version(package["version"])
        for advisory in advisories:
            if advisory["advisory"]["package"] != package["name"]:
                continue
            identifier = advisory["advisory"]["id"]
            withdrawn = advisory["advisory"].get("withdrawn")
            status = ("withdrawn" if withdrawn else
                      "patched" if matches(actual, advisory["versions"].get("patched", [])) else
                      "unaffected" if matches(actual, advisory["versions"].get("unaffected", [])) else "affected")
            key = package["name"], package["version"], identifier
            assert expected[key] == status
            rows.append({"name": key[0], "version": key[1], "advisory": identifier, "status": status})
    assert len(rows) == len(expected) == 33
    return {"status": "PASS", "packages": len(metadata["packages"]), "official_files_reparsed": 31,
            "comparisons_recomputed": len(rows), "counts": dict(Counter(row["status"] for row in rows)),
            "affected": [row for row in rows if row["status"] == "affected"],
            "method": "Rebuilt official filename selection; checked Git blob IDs; reparsed TOML; independent numeric release interval evaluator.",
            "limits": ["Only archived r2 RustSec snapshot; no new advisory acquisition.",
                       "Evaluator intentionally limited to full numeric release versions and required comparators; rejects other syntax.",
                       "Existing F0 ttf-parser disposition only; no security audit, distribution grant or new exception."]}


if __name__ == "__main__":
    print(json.dumps(observe(), indent=2))
