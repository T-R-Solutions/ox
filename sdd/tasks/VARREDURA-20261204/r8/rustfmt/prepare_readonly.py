"""Prepare exact source data and a minimal, explicitly modeled read-only adapter."""

import ast
import hashlib
import json
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]
HERE = Path(__file__).parent
ADAPTER = r'''"""Memory-only adapters for source functions, not filesystem or compiler proof.

No stored outcomes. The observer chooses its own model state and assertions.
The original files are documentary AST inputs only and are never imported.
"""

import ast
import contextlib
import importlib.machinery
import importlib.util
import io
import os
import stat
import subprocess
import sys
import types
from pathlib import Path, PurePosixPath
from unittest import mock

MATERIAL = Path(__file__).resolve().parent
NAMES = ("run", "run_d2", "run_d3", "run_d4", "run_d5", "run_d6", "run_d7", "run_d8",
         "run_d9", "run_d10", "run_d11", "run_d12", "runtime_bindings", "reobserve_candidate")
FORMATTER = "/home/rodrigo/.rustup/toolchains/1.99.1-x86_64-unknown-linux-gnu/bin/rustfmt"


def source_ast(name, original=False):
    if name not in NAMES:
        raise ValueError("Source name is outside the qualified list")
    folder = "originals" if original else "sources"
    suffix = ".py.txt" if original else ".py"
    return ast.parse((MATERIAL / folder / "qualified/modules" / (name + suffix)).read_bytes())


def _load(name):
    if name not in NAMES:
        raise ValueError("Source name is outside the qualified list")
    path = MATERIAL / "sources/qualified/modules" / (name + ".py")
    loader = importlib.machinery.SourceFileLoader("readonly_selected_source", str(path))
    module = importlib.util.module_from_spec(importlib.util.spec_from_loader(loader.name, loader))
    with mock.patch.object(sys, "dont_write_bytecode", True), mock.patch.dict(
        os.environ, {"RUSTFLAGS": "", "RUSTC_WRAPPER": "", "RUSTC_WORKSPACE_WRAPPER": ""}
    ):
        loader.exec_module(module)
    return module


class BinaryStream(io.BytesIO):
    def __init__(self, node, writing):
        super().__init__(node["data"])
        self.node, self.writing = node, writing

    def close(self):
        if not self.closed and self.writing:
            self.node["data"] = self.getvalue()
        super().close()


class TextStream(io.StringIO):
    def __init__(self, node, writing, encoding):
        super().__init__(node["data"].decode(encoding))
        self.node, self.writing, self.codec = node, writing, encoding

    def close(self):
        if not self.closed and self.writing:
            self.node["data"] = self.getvalue().encode(self.codec)
        super().close()


class MemoryFS:
    """Small state machine; its exclusive-open behavior is a model assumption.

    before_open(path_string, mode) may inject a competing node before an open.
    Streams retain their node object when names are replaced. No real lstat,
    filesystem open, process, archive or historical clone is accessed here.
    """
    def __init__(self):
        self.nodes = {"/": {"kind": "directory", "mode": stat.S_IFDIR | 0o755, "uid": 0}}
        self.trace = []
        self.before_open = None
        self.denied_access = set()

    def path(self, value):
        return MemoryPath(self, str(value))

    def directory(self, path, uid=1000, mode=0o755):
        key = str(PurePosixPath(path))
        self.nodes[key] = {"kind": "directory", "mode": stat.S_IFDIR | mode, "uid": uid}

    def file(self, path, data=b"", uid=1000, mode=0o600):
        node = {"kind": "file", "data": data, "uid": uid, "mode": stat.S_IFREG | mode}
        self.nodes[str(PurePosixPath(path))] = node
        return node

    def link(self, path, target):
        self.nodes[str(PurePosixPath(path))] = {"kind": "link", "target": str(target),
                                               "mode": stat.S_IFLNK | 0o777, "uid": 1000}

    def followed(self, path):
        for _ in range(16):
            node = self.nodes.get(path)
            if node is None or node["kind"] != "link":
                return node
            path = node["target"]
        raise OSError("Modeled symlink cycle")


class MemoryPath:
    def __init__(self, fs, value):
        self.fs, self.lexical = fs, PurePosixPath(value)

    def __str__(self):
        return str(self.lexical)

    def __fspath__(self):
        return str(self)

    def __truediv__(self, value):
        return MemoryPath(self.fs, self.lexical / value)

    def exists(self):
        return self.fs.followed(str(self)) is not None

    def is_symlink(self):
        return self.fs.nodes.get(str(self), {}).get("kind") == "link"

    def is_file(self):
        return (self.fs.followed(str(self)) or {}).get("kind") == "file"

    def lstat(self):
        self.fs.trace.append(("lstat", str(self)))
        node = self.fs.nodes.get(str(self))
        if node is None:
            raise FileNotFoundError(str(self))
        return os.stat_result((node["mode"], 1, 1, 1, node["uid"], 0, 1, 0, 0, 0))

    def read_bytes(self):
        self.fs.trace.append(("read", str(self)))
        node = self.fs.followed(str(self))
        if node is None:
            raise FileNotFoundError(str(self))
        if node["kind"] != "file":
            raise IsADirectoryError(str(self))
        return node["data"]

    def read_text(self, encoding="utf-8"):
        return self.read_bytes().decode(encoding)

    def open(self, mode="r", encoding="utf-8"):
        self.fs.trace.append(("open", str(self), mode))
        if self.fs.before_open is not None:
            self.fs.before_open(str(self), mode)
        writing = mode[0] in "xw"
        if mode[0] == "x" and str(self) in self.fs.nodes:
            raise FileExistsError(str(self))
        if writing:
            parent = self.fs.nodes.get(str(self.lexical.parent))
            if parent is None or parent["kind"] != "directory":
                raise FileNotFoundError(str(self.lexical.parent))
            node = self.fs.file(str(self))
        else:
            node = self.fs.followed(str(self))
            if node is None:
                raise FileNotFoundError(str(self))
            if node["kind"] != "file":
                raise IsADirectoryError(str(self))
        return BinaryStream(node, writing) if "b" in mode else TextStream(node, writing, encoding)


def _forbidden(*_args, **_kwargs):
    raise AssertionError("Real process/archive execution is outside this adapter")


def invoke_run(name, fs, label, argv, *, env=None, extra=None, exit_code=0,
               combined_output=b"modeled combined output\n", child_error=None, calls=None):
    if name not in NAMES[:12]:
        raise ValueError("Expected a selected run helper")
    module = _load(name)
    module.OUT, module.ROOT, module.ENV = fs.path("/out"), fs.path("/clone"), dict(env or {})

    def child(command, **kwargs):
        if calls is not None:
            calls.append((command, kwargs))
        kwargs["stdout"].write(combined_output)
        if child_error == "startup":
            raise OSError("Modeled startup failure")
        if child_error == "timeout":
            raise subprocess.TimeoutExpired(command, 1)
        return types.SimpleNamespace(returncode=exit_code)

    printed = io.StringIO()
    with mock.patch("subprocess.run", side_effect=child), mock.patch("subprocess.Popen", side_effect=_forbidden), contextlib.redirect_stdout(printed):
        result = module.run(label, argv, extra)
    return {"return": result, "printed": printed.getvalue()}


def runtime_receipt_entry(fs):
    """Only initial/concurrent receipt controls; no archive/context reconstruction."""
    module = _load("runtime_bindings")
    module.OUT, module.TASK, module.ARCHIVE = fs.path("/out"), fs.path("/task"), fs.path("/archive")
    module.Path = fs.path
    with mock.patch("subprocess.run", side_effect=_forbidden), mock.patch("subprocess.Popen", side_effect=_forbidden), mock.patch.object(module.tarfile, "open", side_effect=_forbidden):
        return module.main()


def formatter_guard(name, fs, command, *, fixture_pin=None):
    module = _load(name)
    if name not in NAMES[12:]:
        raise ValueError("Expected a selected formatter source")
    module.Path = fs.path
    if fixture_pin is not None:
        module.RUSTFMT_SHA256 = fixture_pin
    with mock.patch("os.access", side_effect=lambda path, _mode: str(path) not in fs.denied_access), mock.patch("subprocess.run", side_effect=_forbidden), mock.patch("subprocess.Popen", side_effect=_forbidden):
        return module.checked_rustfmt(command)


def formatted_bytes(fs, source, *, fixture_pin=None, output=b"modeled format\n", exit_code=0, calls=None):
    module = _load("reobserve_candidate")
    module.Path = fs.path
    if fixture_pin is not None:
        module.RUSTFMT_SHA256 = fixture_pin

    def child(command, **kwargs):
        if calls is not None:
            calls.append((command, kwargs))
        if exit_code:
            raise subprocess.CalledProcessError(exit_code, command, output, b"modeled stderr")
        return types.SimpleNamespace(returncode=0, stdout=output)

    with mock.patch("os.access", side_effect=lambda path, _mode: str(path) not in fs.denied_access), mock.patch("subprocess.run", side_effect=child), mock.patch("subprocess.Popen", side_effect=_forbidden):
        return module.formatted(source)
'''


def main():
    run = ROOT / "sdd/tasks/VARREDURA-20261204/r8/run-preservation"
    records = json.loads((run / "preservation.receipt.json").read_bytes())["sources"] + json.loads(
        (HERE / "preservation.receipt.json").read_bytes())["sources"]
    root = Path(tempfile.mkdtemp(prefix="readonly-run-format-", dir="/tmp"))
    for folder in ("sources", "originals"):
        (root / folder / "qualified/modules").mkdir(parents=True)
    manifest = {"purpose": "Neutral source and documentary preimage data with memory-only observation adapter",
                "method": "Import adapter.py using -B; choose own MemoryFS state and assertions. invoke_run models child output/exit; runtime_receipt_entry exercises receipt preflight/reservation only; formatter_guard and formatted_bytes use supplied metadata/data; source_ast exposes all actual current/original source algorithms.",
                "limits": ["MemoryFS is a behavioral assumption, not real filesystem exclusivity, uid or durability evidence",
                           "No real subprocess, formatter, archive or historical clone is accessed",
                           "Runtime text formatter and source reconstruction are available as AST only in this minimal adapter",
                           "A supplied fixture_pin is synthetic. The production pin and successor provenance must be examined separately from fixture outcomes"],
                "requirements": ["No child after initial or reservation collision; preserve prior/concurrent bytes",
                                 "Retain raw exits, combined output, argv, CWD and environment contracts",
                                 "Formatter requires qualified absolute current path, owner/mode/ancestor/execute checks and SHA-256 before process",
                                 "Reserve runtime receipt before location or archive reads; count actual rows",
                                 "Global save publications remain repeatable"], "inputs": []}
    for record in records:
        name = Path(record["path"]).name
        for folder, path in (("sources", ROOT / record["path"]), ("originals", ROOT / record["original"])):
            data = path.read_bytes()
            if folder == "originals" and hashlib.sha256(data).hexdigest() != record["sha256"]:
                raise ValueError("Documentary preimage drift")
            target = root / folder / "qualified/modules" / (name + (".txt" if folder == "originals" else ""))
            with target.open("xb") as out:
                out.write(data)
            target.chmod(0o444)
            manifest["inputs"].append({"path": str(target.relative_to(root)), "sha256": hashlib.sha256(data).hexdigest()})
    ast.parse(ADAPTER)
    with (root / "adapter.py").open("x") as out:
        out.write(ADAPTER)
    (root / "adapter.py").chmod(0o444)
    manifest["inputs"].append({"path": "adapter.py", "sha256": hashlib.sha256((root / "adapter.py").read_bytes()).hexdigest()})
    with (root / "manifest.json").open("x") as out:
        json.dump(manifest, out, indent=2)
    (root / "manifest.json").chmod(0o444)
    for directory in sorted((path for path in root.rglob("*") if path.is_dir()), reverse=True):
        directory.chmod(0o555)
    root.chmod(0o555)
    print(str(root / "manifest.json"))


if __name__ == "__main__":
    main()
