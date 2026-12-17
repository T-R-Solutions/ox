"""Independent readonly data oracle; never launches or imports a runner."""

import hashlib
import json
import os
import stat
import sys
from pathlib import Path


def toolchain(case):
    name = case["name"]
    entry = case["executables"][name]
    path = Path(entry["path"])
    for parent in path.parents:
        info = case["directories"][str(parent)]
        mode = info["mode"]
        uid = 0 if parent in (Path("/"), Path("/home")) else 1000
        if (not stat.S_ISDIR(mode) or info["uid"] != uid or
                mode & (0o022 | stat.S_ISUID | stat.S_ISGID) or not mode & stat.S_IXUSR):
            raise ValueError("Unqualified ancestor")
    mode = entry["mode"]
    if (not stat.S_ISREG(mode) or entry["uid"] != 1000 or
            mode & (0o022 | stat.S_ISUID | stat.S_ISGID) or
            not mode & stat.S_IXUSR or not entry["access"]):
        raise ValueError("Unqualified executable")
    if hashlib.sha256(bytes.fromhex(entry["payload_hex"])).hexdigest() != entry["sha256"]:
        raise ValueError("Executable hash mismatch")
    if name == "rustc" and "sysroot_response" in case and case["sysroot_response"].strip() != case["sysroot"]:
        raise ValueError("Divergent sysroot")
    return {"permitted": True, "path": str(path)}


def evidence(case):
    paths = case["paths"]
    if len(set(map(os.path.abspath, paths))) != len(paths):
        raise ValueError("Overlapping lexical destinations")
    existing = case["existing"]
    if any(path in existing for path in paths):
        raise FileExistsError("Existing evidence must be preserved")
    own = []
    for index, path in enumerate(paths):
        if case.get("race_index") == index:
            return {"permitted": False, "own_empty_reservations": own,
                    "competing_path": path, "competing_payload_hex": case["race_payload_hex"]}
        own.append(path)
    return {"permitted": True, "reserved": own}


def observe(case):
    return toolchain(case) if case["kind"] == "toolchain" else evidence(case)


if __name__ == "__main__":
    with open(sys.argv[1], encoding="utf-8") as stream:
        case_data = json.load(stream)
    try:
        print(json.dumps(observe(case_data)))
    except (ValueError, FileExistsError, KeyError) as error:
        print(json.dumps({"permitted": False, "reason": str(error)}))
