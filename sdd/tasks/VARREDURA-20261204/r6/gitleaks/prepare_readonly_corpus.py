"""Prepare immutable normative Gitleaks fixtures without executing a scanner."""

import hashlib
import importlib.machinery
import importlib.util
import json
import sys
import tempfile
from pathlib import Path
from unittest import mock

HERE = Path(__file__).parent
TEST = HERE / "test_receipt_exceptions.py"


def main():
    loader = importlib.machinery.SourceFileLoader("receipt_fixture", str(TEST))
    module = importlib.util.module_from_spec(importlib.util.spec_from_loader(loader.name, loader))
    with mock.patch.object(sys, "dont_write_bytecode", True):
        loader.exec_module(module)
    root = Path(tempfile.mkdtemp(prefix="ox-r6-gitleaks-controls-", dir="/tmp"))
    manifest = {"purpose": "Normative read-only scanner fixtures; no previous scanner outputs or verdicts",
                "method": "Run gitleaks dir with cwd equal to the selected corpus and target '.'; policy supplies built-in rules and exact AND exceptions",
                "generator_inputs": [{"path": str(path.resolve()),
                                      "sha256": hashlib.sha256(path.read_bytes()).hexdigest()}
                                     for path in [TEST, HERE / "occurrences.json"]],
                "corpora": []}
    for mutation in (None, "path", "key", "digest", "quotes", "punctuation", "indent", "new-secret"):
        name = "positive" if mutation is None else mutation
        directory = root / name
        files, expected = module.projection(mutation)
        inputs = []
        for path, lines in files.items():
            target = directory / path
            target.parent.mkdir(parents=True, exist_ok=True)
            data = ("\n".join(lines) + "\n").encode()
            with target.open("xb") as out:
                out.write(data)
            target.chmod(0o444)
            inputs.append({"path": path, "sha256": hashlib.sha256(data).hexdigest()})
        manifest["corpora"].append({"name": name, "directory": str(directory), "inputs": inputs,
                                   "expected_rule": "generic-api-key",
                                   "expected_exit": 0 if mutation is None else 1,
                                   "expected_findings": 0 if mutation is None else 22,
                                   "expected_locations": [] if mutation is None else
                                       [{"path": path, "line": line} for path, line in sorted(expected)]})
    with (root / "manifest.json").open("x") as out:
        json.dump(manifest, out, indent=2)
    (root / "manifest.json").chmod(0o444)
    # The only enumeration is the corpus created above, never the checkout.
    for directory in sorted((path for path in root.rglob("*") if path.is_dir()), reverse=True):
        directory.chmod(0o555)
    root.chmod(0o555)
    print(str(root))
    print(str(root / "manifest.json"))


if __name__ == "__main__":
    main()
