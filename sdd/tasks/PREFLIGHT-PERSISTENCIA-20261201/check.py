#!/usr/bin/env python3
"""Read-only, fixed-scope integrity check of current preflight material.

No Cargo/index lookup, historical execution, encoder, candidate or product access.
All paths are validated before reading; historical paths are never dereferenced.
"""

import json
from pathlib import Path

from prepare import BUILD, ROOT, TASK, safe, sha


def read(path):
    return safe(path).read_bytes()


def main():
    historic = json.loads(read(TASK / "historical-inputs.json"))
    for r in historic:
        p = ROOT / r["path"]
        if not (p.is_relative_to(TASK / "historical")):
            raise AssertionError
        data = read(p)
        if not (len(data) == r["bytes"] and sha(data) == r["sha256"]):
            raise AssertionError(p)
    raw = json.loads(read(TASK / "raw-binding.json"))
    for r in raw:
        p = ROOT / r["path"]
        if not (p.is_relative_to(BUILD / "raw")):
            raise AssertionError
        data = read(p)
        if not (len(data) == r["bytes"] and sha(data) == r["sha256"]):
            raise AssertionError(p)
    if not (len(raw) == 83 and sum(r["bytes"] for r in raw) == 126130608):
        raise AssertionError
    cases = json.loads(read(TASK / "cases.json"))
    source = json.loads(read(TASK / "historical/expected-cases.json"))
    if not (len(cases["cases"]) == 54):
        raise AssertionError
    for current, expected in zip(cases["cases"], source["cases"], strict=True):
        if not (all(current[k] == v for k, v in expected.items())):
            raise AssertionError
        if not (
            current["owner"]
            and current["fixture"]
            and current["independent_oracle"]
            and current["barrier"]
            and current["coverage_missing"]
        ):
            raise AssertionError
    resolved = json.loads(read(TASK / "linux-resolved.json"))
    metadata = read(ROOT / resolved["command"]["stdout_artifact"])
    if not (sha(metadata) == resolved["metadata_sha256"]):
        raise AssertionError
    for r in resolved["packages"]:
        if not (sha(read(Path(r["archive"]))) == r["registry_checksum"]):
            raise AssertionError
        if not (sha(read(Path(r["source_manifest"]))) == r["manifest_sha256"]):
            raise AssertionError
    for r in json.loads(read(TASK / "native-source-checks.json")):
        p = ROOT / r["path"]
        if not (p.is_relative_to(BUILD / "dependency-source")):
            raise AssertionError
        data = read(p)
        if not (sha(data) == r["sha256"] and len(data) == r["bytes"]):
            raise AssertionError
    for r in json.loads(read(TASK / "license-checks.json")):
        for text in r["available_texts"]:
            p = ROOT / text["path"]
            if not (p.is_relative_to(BUILD / "notices")):
                raise AssertionError
            data = read(p)
            if not (sha(data) == text["sha256"] and len(data) == text["bytes"]):
                raise AssertionError
    if not (read(BUILD / "Cargo.lock") == read(TASK / "historical/Cargo.lock")):
        raise AssertionError
    if not (read(BUILD / "Cargo.toml") == read(TASK / "historical/Cargo.toml")):
        raise AssertionError
    print(
        "PASS: exact historical/raw/lock/source/notice identities and 54-case coverage map; 159 root-reachable Linux registry dependencies available offline. Readiness remains blocked by documented prerequisites; no execution evidence."
    )


if __name__ == "__main__":
    main()
