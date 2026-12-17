#!/usr/bin/env python3
"""Bind observed Cargo graph and prepare fixed-scope handoff. No Cargo execution."""

import json
from pathlib import Path

from prepare import BUILD, ROOT, TASK, preserve, safe, sha


def main():
    path = TASK / "cargo-commands.json"
    old = path.read_bytes()
    commands = json.loads(old)
    command = commands[3]
    if "stdout" in command:
        data = command["stdout"].encode()
        preserve(BUILD / "metadata-3.json", data)
        preserve(BUILD / "cargo-commands-first-observation.json", old)
        command["stdout_artifact"] = str((BUILD / "metadata-3.json").relative_to(ROOT))
        command["stdout_sha256"] = sha(data)
        del command["stdout"]
        # Explicit content precondition; keep complete prior observation under BUILD.
        if not (path.read_bytes() == old):
            raise AssertionError
        path.write_text(json.dumps(commands, indent=2) + "\n")
    metadata_path = safe(ROOT / command["stdout_artifact"])
    metadata_bytes = metadata_path.read_bytes()
    metadata = json.loads(metadata_bytes)
    nodes = {n["id"]: n for n in metadata["resolve"]["nodes"]}
    packages = {p["id"]: p for p in metadata["packages"]}
    root = metadata["resolve"]["root"]
    reachable = set()
    pending = [root]
    while pending:
        node = pending.pop()
        if node in reachable:
            continue
        reachable.add(node)
        pending.extend(nodes[node]["dependencies"])
    archives = json.loads((TASK / "dependency-archives.json").read_bytes())
    by_archive = {(r["name"], r["version"]): r for r in archives}
    licenses = json.loads((TASK / "license-checks.json").read_bytes())
    by_license = {(r["name"], r["version"]): r for r in licenses}
    rows = []
    for ident in sorted(reachable - {root}):
        p = packages[ident]
        key = (p["name"], p["version"])
        a = by_archive[key]
        if not (a["available"]):
            raise AssertionError
        # Archive identity was checked. Source manifest is checked separately.
        source = safe(Path(p["manifest_path"]))
        expected = (
            ROOT
            / ".cache/ox/cargo-home/registry/src/index.crates.io-1949cf8c6b5b557f"
            / ("-".join(key))
            / "Cargo.toml"
        )
        if not (source == expected):
            raise AssertionError(source)
        if not (sha(source.read_bytes()) == a["manifest_sha256"]):
            raise AssertionError(key)
        rows.append(
            dict(
                id=ident,
                name=key[0],
                version=key[1],
                features=nodes[ident]["features"],
                dependencies=nodes[ident]["dependencies"],
                source_manifest=str(source),
                manifest_sha256=a["manifest_sha256"],
                registry_checksum=a["sha256"],
                archive=a["archive"],
                license_gap=by_license[key]["gap"],
                root_notice_candidates=by_license[key]["root_notice_candidates"],
            )
        )
    missing = [r for r in archives if not r["available"]]
    result = dict(
        target="x86_64-unknown-linux-gnu",
        command=commands[3],
        metadata_sha256=sha(metadata_bytes),
        method="BFS from metadata.resolve.root over resolve.nodes[].dependencies from offline --locked --filter-platform Linux; not packages-list counting",
        root=root,
        registry_packages_reachable=len(rows),
        packages=rows,
        missing_archives_reachable=[],
        missing_archives_excluded=[r["name"] + "@" + r["version"] for r in missing],
        notice_gaps=[r["name"] + "@" + r["version"] for r in rows if r["license_gap"]],
        equal_to_conservative_set=set("@".join((r["name"], r["version"])) for r in rows)
        == set(json.loads((TASK / "linux-closure.json").read_text())["packages"]),
        build="NOT RUN: notice provenance gaps and pre-run executable fixtures remain; package resolution alone is not compilation/runtime evidence",
    )
    preserve(TASK / "linux-resolved.json", (json.dumps(result, indent=2) + "\n").encode())
    print(
        "root-reachable Linux registry packages:",
        len(rows),
        "missing archives: 0; notice gaps:",
        len(result["notice_gaps"]),
    )


if __name__ == "__main__":
    main()
