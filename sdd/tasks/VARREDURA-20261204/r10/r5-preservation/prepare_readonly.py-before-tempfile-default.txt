"""Retain documentary bytes, fixed helper projections and an inert memory model."""

import hashlib
import importlib.machinery
import importlib.util
import json
import sys
import tempfile
from pathlib import Path
from unittest import mock

HERE = Path(__file__).parent
ROOT = HERE.resolve().parents[4]
MODEL = '''"""Read fixed projections; all helper effects use a caller-inspectable memory model.

This models exclusive creation and descriptor identity, not operating-system
permissions, durability, locking or protection from an arbitrary same-uid actor.
No subprocess or historical startup is executed. No fixture filesystem is used.
"""

import hashlib
import importlib.machinery
import importlib.util
import io
import json
import sys
import types
from pathlib import Path, PurePosixPath
from unittest import mock

HERE = Path(__file__).parent


class BytesStream(io.BytesIO):
    def __init__(self, node):
        super().__init__(node["data"])
        self.node = node

    def flush(self):
        self.node["data"] = self.getvalue()
        super().flush()

    def close(self):
        if not self.closed:
            self.flush()
        super().close()


class TextStream(io.StringIO):
    def __init__(self, node):
        super().__init__(node["data"].decode("utf-8"))
        self.node = node

    def flush(self):
        self.node["data"] = self.getvalue().encode("utf-8")
        super().flush()

    def close(self):
        if not self.closed:
            self.flush()
        super().close()


class MemoryPath:
    def __init__(self, fs, value):
        self.fs, self.value = fs, str(PurePosixPath(str(value)))

    def __str__(self):
        return self.value

    def __truediv__(self, name):
        return MemoryPath(self.fs, PurePosixPath(self.value) / str(name))

    @property
    def name(self):
        return PurePosixPath(self.value).name

    def is_relative_to(self, other):
        return PurePosixPath(self.value).is_relative_to(str(other))

    def exists(self):
        node = self.fs.nodes.get(self.value)
        if node and node["kind"] == "link":
            return node["target"] in self.fs.nodes
        return node is not None

    def is_symlink(self):
        return self.fs.nodes.get(self.value, {}).get("kind") == "link"

    def mkdir(self, exist_ok=False):
        self.fs.events.append(("mkdir", self.value))
        if self.fs.before_mkdir:
            self.fs.before_mkdir(self.fs, self.value)
        if self.value in self.fs.nodes:
            if exist_ok and self.fs.nodes[self.value]["kind"] == "directory":
                return
            raise FileExistsError(self.value)
        self.fs.nodes[self.value] = {"kind": "directory"}

    def open(self, mode="r", encoding=None):
        self.fs.events.append(("open", self.value, mode))
        if self.fs.before_open:
            self.fs.before_open(self.fs, self.value, mode)
        node = self.fs.nodes.get(self.value)
        if "x" in mode and node is not None:
            raise FileExistsError(self.value)
        if node and node["kind"] == "link":
            return self.fs.path(node["target"]).open(mode, encoding=encoding)
        if node and node["kind"] == "directory":
            raise IsADirectoryError(self.value)
        if "x" in mode or "w" in mode:
            node = {"kind": "file", "data": b""}
            self.fs.nodes[self.value] = node
        if node is None:
            raise FileNotFoundError(self.value)
        if "b" in mode:
            return BytesStream(node)
        return TextStream(node)

    def read_bytes(self):
        with self.open("rb") as stream:
            return stream.read()

    def read_text(self):
        return self.read_bytes().decode("utf-8")

    def write_text(self, text):
        with self.open("w", encoding="utf-8") as stream:
            return stream.write(text)


class MemoryFiles:
    def __init__(self):
        self.nodes, self.events = {}, []
        self.before_open = self.before_mkdir = None
        self.copy_fault = self.child_fault = None
        self.returncode = 0
        self.child_output = b"modeled combined output\\n"
        self.elapsed = iter((10.0, 12.0))

    def path(self, value):
        return MemoryPath(self, value)

    def file(self, value, data=b""):
        self.nodes[str(value)] = {"kind": "file", "data": data}

    def peer(self, value, kind="file"):
        if kind == "file":
            self.file(value, b"preserve peer bytes\\n")
        elif kind == "directory":
            self.nodes[str(value)] = {"kind": "directory"}
        elif kind in ("link-valid", "link-dangling"):
            target = str(value) + ".target"
            self.nodes[str(value)] = {"kind": "link", "target": target}
            if kind == "link-valid":
                self.file(target, b"preserve peer target\\n")
        else:
            raise ValueError(kind)

    def copy(self, source, destination):
        self.events.append(("copy", str(source), str(destination)))
        if self.copy_fault:
            raise self.copy_fault
        self.file(destination, source.read_bytes())
        return destination

    def child(self, command, **kwargs):
        self.events.append(("child", command, kwargs))
        if self.child_fault:
            raise self.child_fault
        kwargs["stdout"].write(self.child_output)
        return types.SimpleNamespace(returncode=self.returncode)


def context(index, original=False):
    """Return (projected module, memory filesystem, named modeled destinations).

    Caller may supply peers before calling helpers, or before_open/before_mkdir
    callbacks to create a peer between preflight and exclusive reservation.
    Events expose command options, reads, reservations and copies to the caller.
    """
    manifest = json.loads((HERE / "manifest.json").read_bytes())
    entry = manifest["projections"][index]["original" if original else "current"]
    source = HERE / entry["path"]
    if hashlib.sha256(source.read_bytes()).hexdigest() != entry["sha256"]:
        raise ValueError("projection bytes changed")
    loader = importlib.machinery.SourceFileLoader("inert_helpers", str(source))
    module = importlib.util.module_from_spec(importlib.util.spec_from_loader(loader.name, loader))
    with mock.patch.object(sys, "dont_write_bytecode", True):
        loader.exec_module(module)
    fs = MemoryFiles()
    module.Path = fs.path
    module.OUT, module.ROOT = fs.path("/model/out"), fs.path("/model/clone")
    module.TARGET, module.CONTROL = fs.path("/model/target"), fs.path("/model/control")
    module.ENV = {"CARGO_HOME": "model-home", "CARGO_TARGET_DIR": "model-target",
                  "RUSTFLAGS": "", "RUSTC_WRAPPER": "", "RUSTC_WORKSPACE_WRAPPER": ""}
    module.shutil = types.SimpleNamespace(copy2=fs.copy)
    module.subprocess = types.SimpleNamespace(run=fs.child, STDOUT=-2)
    module.time = types.SimpleNamespace(monotonic=lambda: next(fs.elapsed))
    prefix = ("", "D13-", "D14-", "diagnostic-")[index]
    fs.file("/model/input.rs", b"bound source\\n")
    bound = {"/model/input.rs": hashlib.sha256(b"bound source\\n").hexdigest()}
    fs.file("/model/out/" + prefix + "pre-build-inputs.json", json.dumps(bound).encode())
    fs.file("/model/clone/application/Cargo.lock", b"inert lock\\n")
    fs.file("/model/clone/application/crates/ox-app/tests/desktop.rs", b"inert native source\\n")
    for name in ("ox", "local-task", "task-oracle", "held-task-oracle", "local-agent", "local-oracle", "local-plugin"):
        fs.file("/model/target/debug/" + name, ("inert " + name).encode())
    for label, name, target, opt in (("native-compile", "native", "desktop", "0"),
                                      ("renderer-compile", "renderer", "iced_tiny_skia", "3")):
        executable = "/model/target/" + name
        fs.file(executable, ("inert " + name).encode())
        row = {"reason": "compiler-artifact", "executable": executable,
               "target": {"name": target}, "profile": {"opt_level": opt}}
        fs.file("/model/out/" + prefix + label + ".log", (json.dumps(row) + "\\n").encode())
    fs.file("/model/control/collector", b"inert collector")
    old = {"test_binary": "/model/control/collector",
           "test_binary_sha256": hashlib.sha256(b"inert collector").hexdigest()}
    fs.file("/model/control/D12-artifact.json", json.dumps(old).encode())
    paths = {"log": "/model/out/" + prefix + "case.log", "receipt": "/model/out/" + prefix + "case.json",
             "artifact": "/model/out/" + prefix + "artifact.json",
             "post": "/model/out/" + prefix + "post-build-bindings.json", "frozen": "/model/clone/frozen"}
    return module, fs, paths
'''


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    loader = importlib.machinery.SourceFileLoader("preservation_projection", str(HERE / "method.py"))
    method = importlib.util.module_from_spec(importlib.util.spec_from_loader(loader.name, loader))
    with mock.patch.object(sys, "dont_write_bytecode", True):
        loader.exec_module(method)
    records = json.loads((HERE / "preservation.receipt.json").read_bytes())["sources"]
    output = Path(tempfile.mkdtemp(prefix="readonly-preservation-", dir="/tmp"))
    projections, documents = [], []
    for index, record in enumerate(records):
        entries = {}
        for label, key in (("current", "path"), ("original", "original")):
            source = ROOT / record[key]
            documentary = output / (str(index) + "-" + label + ".py.txt")
            documentary.write_bytes(source.read_bytes())
            documents.append({"path": documentary.name, "sha256": digest(documentary)})
            projection = output / (str(index) + "-" + label + "-helpers.py")
            projection.write_text(method.projection_text(source), encoding="utf-8")
            entries[label] = {"path": projection.name, "sha256": digest(projection)}
        projections.append(entries)
    adapter = output / "model.py"
    adapter.write_text(MODEL, encoding="utf-8")
    manifest = {"method": "Six selected AST functions per source; fixed projections loaded without bytecode. All effects use an inspectable memory model; documentary sources are never imported.",
                "limits": "Memory creation/descriptor/stream semantics only; no native filesystem permission, durability, arbitrary same-uid or process execution proof.",
                "projections": projections, "documents": documents,
                "adapter": {"path": adapter.name, "sha256": digest(adapter)}}
    (output / "manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    for path in output.iterdir():
        path.chmod(0o444)
    output.chmod(0o555)
    print(output, flush=True)


if __name__ == "__main__":
    main()
