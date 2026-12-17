"""Independent in-memory oracle for the declared snapshot selection contract."""

import fnmatch
import hashlib
import json
import sys


def inventory(entries, selectors, mode="application"):
    rows = []
    for entry in entries:
        path = entry["path"]
        parts = path.split("/")
        if not path or any(part in ("", ".", "..") for part in parts):
            raise ValueError("Noncanonical relative path")
        if any(fnmatch.fnmatchcase(part, pattern) for part in parts for pattern in selectors["exclude_names"]):
            continue
        if any(fnmatch.fnmatchcase("/".join(parts[:index]), pattern)
               for index in range(1, len(parts) + 1) for pattern in selectors["exclude_paths"]):
            continue
        selected = (path == "application" or path.startswith("application/")) if mode == "application" else (
            any(path == root or path.startswith(root + "/") for root in selectors["roots"])
            or (len(parts) == 1 and any(fnmatch.fnmatchcase(path, pattern) for pattern in selectors["root_patterns"]))
        )
        if not selected:
            continue
        kind = entry["type"]
        if kind not in ("file", "directory"):
            raise ValueError("Selected input must be a regular file or directory")
        if kind == "file" and parts[-1] in (".gitleaksignore", ".semgrepignore"):
            raise ValueError("Source ignore requires review")
        if mode == "code" and kind == "file" and not path.endswith((".rs", ".py")):
            continue
        digest = hashlib.sha256(bytes.fromhex(entry["bytes_hex"])).hexdigest() if kind == "file" else ""
        rows.append({"path": path, "type": kind, "mode": entry["mode"], "sha256": digest})
    return sorted(rows, key=lambda item: item["path"])


def compare(case, selectors):
    if any(not case.get(flag, True) for flag in ("enumeration_complete", "capture_ok", "hash_ok", "stat_ok")):
        raise ValueError("Input producer failed; partial records cannot qualify")
    baseline = inventory(case["baseline"], selectors)
    return baseline == inventory(case["original"], selectors) == inventory(case["copy"], selectors)


if __name__ == "__main__":
    with open(sys.argv[1], encoding="utf-8") as source:
        value = json.load(source)
    print(json.dumps({"matches_baseline": compare(value, value["selectors"])}))
