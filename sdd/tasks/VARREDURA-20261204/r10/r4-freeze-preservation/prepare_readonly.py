"""Retain source bytes and fixed helper projections with a neutral memory model."""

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
MODEL = '''"""Inspect fixed projections using memory effects, without historical startup.

The caller controls peers, races, child return codes and failures. This is a
creation/descriptor model, not native filesystem permission, durability or
arbitrary same-uid actor evidence. Documentary sources are never imported.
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


class BinaryStream(io.BytesIO):
    def __init__(self, fs, node):
        super().__init__(node["data"])
        self.node = node
        self.number = fs.next_descriptor
        fs.next_descriptor += 1
        fs.descriptors[self.number] = node

    def fileno(self):
        return self.number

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

    def __truediv__(self, value):
        return MemoryPath(self.fs, PurePosixPath(self.value) / str(value))

    def exists(self):
        node = self.fs.nodes.get(self.value)
        return node is not None and (node["kind"] != "link" or node["target"] in self.fs.nodes)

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
            self.fs.file(self.value)
            node = self.fs.nodes[self.value]
        if node is None:
            raise FileNotFoundError(self.value)
        return BinaryStream(self.fs, node) if "b" in mode else TextStream(node)

    def read_bytes(self):
        with self.open("rb") as stream:
            return stream.read()

    def read_text(self):
        return self.read_bytes().decode("utf-8")

    def write_text(self, text):
        with self.open("w", encoding="utf-8") as stream:
            return stream.write(text)

    def stat(self):
        return types.SimpleNamespace(**self.fs.nodes[self.value]["metadata"])


class MemoryFiles:
    def __init__(self):
        self.nodes, self.events, self.descriptors = {}, [], {}
        self.next_descriptor = 100
        self.before_open = self.before_mkdir = self.before_child = None
        self.copy_fault = self.child_fault = None
        self.returncode = self.ticks = 0

    def path(self, value):
        return MemoryPath(self, value)

    def tick(self):
        self.ticks += 1
        return float(self.ticks)

    def file(self, value, data=b"", metadata=None):
        self.nodes[str(value)] = {"kind": "file", "data": data,
                                 "metadata": dict(metadata or {"st_mode": 0o100750,
                                 "st_atime_ns": 1700000000000000000, "st_mtime_ns": 1700000001000000000})}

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
        self.file(destination, source.read_bytes(), self.nodes[str(source)]["metadata"])
        return destination

    def copy_stream(self, source, destination):
        self.events.append(("copyfd", destination.fileno()))
        if self.copy_fault:
            raise self.copy_fault
        destination.write(source.read())

    def chmod(self, fd, mode):
        self.events.append(("chmodfd", fd, mode))
        self.descriptors[fd]["metadata"]["st_mode"] = mode

    def utime(self, fd, ns):
        self.events.append(("utimefd", fd, ns))
        self.descriptors[fd]["metadata"].update(st_atime_ns=ns[0], st_mtime_ns=ns[1])

    def child(self, command, **kwargs):
        self.events.append(("child", command, kwargs))
        if self.before_child:
            self.before_child(self)
        if self.child_fault:
            raise self.child_fault
        kwargs["stdout"].write(b"modeled combined streams\\n")
        return types.SimpleNamespace(returncode=self.returncode)


def context(index, original=False):
    """Return module, memory filesystem, and destinations; index is zero based.

    Caller may precreate peers, inject reservation races using before_open or
    before_mkdir, or replace a pathname after reservation using before_child.
    nodes and descriptors remain separately inspectable for inode identity.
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
    module.TARGET, module.TASK = fs.path("/model/target"), fs.path("/model/task")
    module.ENV = {"CARGO_HOME": "model-home", "CARGO_TARGET_DIR": "model-target", "RUSTFLAGS": "", "RUSTC_WRAPPER": ""}
    module.shutil = types.SimpleNamespace(copy2=fs.copy, copyfileobj=fs.copy_stream)
    module.os = types.SimpleNamespace(fchmod=fs.chmod, utime=fs.utime)
    module.subprocess = types.SimpleNamespace(run=fs.child, STDOUT=-2)
    module.time = types.SimpleNamespace(monotonic=fs.tick)
    variant = "D" if index == 0 else "D" + str(index + 1)
    prefix = "" if index == 0 else variant + "-"
    for name in ("ox", "local-task", "task-oracle", "held-task-oracle", "local-agent", "local-oracle", "local-plugin"):
        fs.file("/model/target/debug/" + name, ("inert " + name).encode())
    for label, name, target in (("native-compile", "native", "desktop"), ("renderer-compile", "renderer", "iced_tiny_skia")):
        fs.file("/model/target/" + name, ("inert " + name).encode())
        row = {"reason": "compiler-artifact", "executable": "/model/target/" + name, "target": {"name": target}}
        fs.file("/model/out/" + prefix + label + ".log", (json.dumps(row) + "\\n").encode())
    fs.file("/model/task/collector", b"inert collector")
    old = {"test_binary": "/model/task/collector", "test_binary_sha256": hashlib.sha256(b"inert collector").hexdigest(),
           "profile": "model profile", "instrument": {"retained": True}}
    fs.file("/model/task/r3/candidate/B-artifact.json", json.dumps(old).encode())
    fs.file("/model/clone/application/Cargo.lock", b"inert lock")
    fs.file("/model/clone/application/crates/ox-app/tests/desktop.rs", b"inert native source")
    artifacts = ["/model/out/" + variant + "-artifact.json"]
    if index <= 2:
        artifacts.insert(0, "/model/out/artifact.json")
    paths = {"frozen": "/model/clone/frozen", "artifacts": artifacts,
             "binary": "/model/clone/diagnostic-ox", "diagnostic_artifact": "/model/out/" +
             ("D9-build-output.json" if index == 8 else "diagnostic-artifact.json"),
             "log": "/model/out/" + prefix + "diagnostic-build.log", "receipt": "/model/out/" + prefix + "diagnostic-build.json"}
    return module, fs, paths
'''


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    loader = importlib.machinery.SourceFileLoader("projection_method", str(HERE / "method.py"))
    method = importlib.util.module_from_spec(importlib.util.spec_from_loader(loader.name, loader))
    with mock.patch.object(sys, "dont_write_bytecode", True):
        loader.exec_module(method)
    records = json.loads((HERE / "preservation.receipt.json").read_bytes())["sources"]
    parent = ROOT / ".local/tasks/VARREDURA-20261204/recovery-r4"
    output = Path(tempfile.mkdtemp(prefix="readonly-r4-freeze-", dir=parent))
    projections, documents = [], []
    for index, record in enumerate(records):
        entries = {}
        for label, key in (("current", "path"), ("original", "original")):
            source = ROOT / record[key]
            document = output / (str(index) + "-" + label + ".py.txt")
            document.write_bytes(source.read_bytes())
            documents.append({"path": document.name, "sha256": sha(document), "source": record[key]})
            projection = output / (str(index) + "-" + label + "-helpers.py")
            projection.write_text(method.projection_text(source), encoding="utf-8")
            entries[label] = {"path": projection.name, "sha256": sha(projection), "document": document.name}
        projections.append(entries)
    model = output / "model.py"
    model.write_text(MODEL, encoding="utf-8")
    manifest = {"method": "Four selected functions per source plus a function wrapping only the diagnostic branch where present; SourceFileLoader without bytecode. All helper effects use memory.",
                "limits": "No native filesystem permission, durability, arbitrary same-uid or process execution evidence. Documentation is never imported.",
                "projections": projections, "documents": documents, "adapter": {"path": model.name, "sha256": sha(model)}}
    (output / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    for path in output.iterdir():
        path.chmod(0o444)
    output.chmod(0o555)
    print(output, flush=True)


if __name__ == "__main__":
    main()
