"""Reconstruct selected inert JSON lines from reviewed coordinates and source digests."""

import argparse
import hashlib
import json
from itertools import product
from pathlib import Path, PurePosixPath

SOURCE_NAMES = {
    "application/crates/ox-ui/src/tokens.rs",
    "application/vendor/png-0.18.1/src/benchable_apis.rs",
    "docs/design/tokens.json",
    ".codex/skills/api-testing/references/access-control-matrix.md",
    ".codex/skills/application-security/references/bound-credentials-and-replay.md",
    ".codex/skills/application-security/references/imported/api-testing/access-control-matrix.md",
    ".codex/skills/database-engineering/references/access-and-change.md",
    ".codex/skills/tool-output-engineering/references/token-measurement.md",
}
POSITIONS = {
    "sdd/tasks/FLUXO-SDD-20261130/migration-evidence-r2.json": (1349, 1355, 1358, 1386, 1506),
    "sdd/tasks/SDD-ENXUTO-20261123/r5/full-verification-inputs.json": (65, 141, 147, 150, 158, 296, 369, 504),
    "sdd/tasks/SDD-AJUSTES-20261124/r4/full-verification-inputs.json": (65, 141, 147, 150, 158, 296, 369, 504),
}


def sha(data):
    return hashlib.sha256(data).hexdigest()


def allowed_field(field, source):
    parts = PurePosixPath(field).parts
    if set(parts) & {"..", ".git", "auditor"}:
        return False
    if field == source:
        return True
    if source.startswith(".codex/skills/"):
        return field == source.removeprefix(".codex/skills/")
    return source.startswith("application/") and parts[:2] == ("/", "tmp") and field.endswith("/" + source)


def reconstruct(row, source_bytes):
    name = row["source"]
    if name not in SOURCE_NAMES or not allowed_field(row["field"], name):
        raise ValueError("This field is outside the explicit source roles")
    actual = sha(source_bytes)
    if actual != row["source_sha256"]:
        raise ValueError("The counterpart bytes changed")
    wanted = row["line_sha256"]
    fields = {json.dumps(row["field"], ensure_ascii=mode) for mode in (True, False)}
    value = json.dumps(actual)
    matches = set()
    for field, prefix, separator, comma in product(fields, range(33), (":", ": "), ("", ",")):
        line = (" " * prefix + field + separator + value + comma).encode("utf-8")
        if sha(line) == wanted:
            matches.add(line)
    if len(matches) != 1:
        raise ValueError("No unique digest match in the declared formatting family")
    return next(iter(matches))


def load_sources(root):
    materials = {}
    for name in sorted(SOURCE_NAMES):
        path = root / name
        if path.resolve(strict=True) != path or not path.is_file():
            raise ValueError(f"Unexpected source alias or type: {name}")
        materials[name] = path.read_bytes()
    return materials


def reconstruct_catalog(rows, sources):
    known = {(name, line) for name, lines in POSITIONS.items() for line in lines}
    actual = {(row["record"], row["line"]) for row in rows}
    if len(rows) != len(known) or actual != known:
        raise ValueError("The exact set of historical coordinates is required")
    return {
        (row["record"], row["line"]): reconstruct(row, sources[row["source"]])
        for row in rows
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("index", type=Path)
    parser.add_argument("source", type=Path)
    args = parser.parse_args()
    data = json.loads(args.index.read_bytes())
    proved = reconstruct_catalog(data["rows"], load_sources(args.source.resolve(strict=True)))
    print(json.dumps({"positions":len(proved),"distinct_reports":len(POSITIONS)}))


if __name__ == "__main__":
    main()
