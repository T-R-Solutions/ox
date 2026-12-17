"""Prepare inert physical helper fixtures; no collector or test is executed."""

import hashlib
import importlib.machinery
import importlib.util
import json
import sys
import tempfile
from pathlib import Path
from unittest import mock

HERE = Path(__file__).parent
TEST = HERE / "test_wayland_helpers.py"


def main():
    loader = importlib.machinery.SourceFileLoader("helper_fixture", str(TEST))
    module = importlib.util.module_from_spec(importlib.util.spec_from_loader(loader.name, loader))
    with mock.patch.object(sys, "dont_write_bytecode", True):
        loader.exec_module(module)
    root = Path(tempfile.mkdtemp(prefix="ox-r6-helper-controls-", dir="/tmp"))
    manifest = {"purpose": "Normative physical fixtures with inert non-program bytes; never execute these files",
                "method": "Call checked_wayland_helpers(artifact, Path(artifact['native_app_binary'])); inspect metadata and hash without executing binaries",
                "generator_inputs": [{"path": str(TEST.resolve()), "sha256": hashlib.sha256(TEST.read_bytes()).hexdigest()}],
                "cases": []}
    for case in ("positive", "group-write", "no-exec", "setuid", "setgid", "symlink", "bad-hash", "missing-path", "wrong-path"):
        directory = root / case
        artifact = module.fixture_artifact(directory)
        binary = Path(artifact["native_app_binary"])
        for name in ("ox", *module.NAMES):
            binary.with_name(name).chmod(0o500)
        helper = binary.with_name("local-task")
        if case == "group-write":
            helper.chmod(0o570)
        elif case == "no-exec":
            helper.chmod(0o400)
        elif case == "setuid":
            helper.chmod(0o4500)
        elif case == "setgid":
            helper.chmod(0o2500)
        elif case == "symlink":
            helper.unlink()
            helper.symlink_to(binary)
        elif case == "bad-hash":
            artifact["wayland_helpers"]["local-task"]["sha256"] = "0" * 64
        elif case == "missing-path":
            helper.unlink()
        elif case == "wrong-path":
            artifact["wayland_helpers"]["local-task"]["path"] = str(binary.with_name("missing-name"))
        artifact_file = directory / "artifact.json"
        with artifact_file.open("x") as out:
            json.dump(artifact, out, indent=2)
        artifact_file.chmod(0o444)
        metadata = []
        for name in ("ox", *module.NAMES):
            path = binary.with_name(name)
            if not path.exists() and not path.is_symlink():
                metadata.append({"path": str(path), "present": False})
                continue
            info = path.lstat()
            record = {"path": str(path), "mode": oct(info.st_mode), "uid": info.st_uid,
                      "symlink": path.is_symlink()}
            if not path.is_symlink():
                record["sha256"] = hashlib.sha256(path.read_bytes()).hexdigest()
            metadata.append(record)
        manifest["cases"].append({"name": case, "artifact": str(artifact_file),
                                  "artifact_sha256": hashlib.sha256(artifact_file.read_bytes()).hexdigest(),
                                  "expected": "accept" if case == "positive" else "reject before effects",
                                  "metadata": metadata})
    with (root / "manifest.json").open("x") as out:
        json.dump(manifest, out, indent=2)
    (root / "manifest.json").chmod(0o444)
    for path in sorted((path for path in root.rglob("*") if path.is_dir()), reverse=True):
        path.chmod(0o555)
    root.chmod(0o555)
    print(str(root / "manifest.json"))


if __name__ == "__main__":
    main()
