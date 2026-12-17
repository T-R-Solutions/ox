"""Export exact source/catalog data and selected pure comparison projections."""

import ast
import hashlib
import importlib.machinery
import importlib.util
import json
import sys
import tempfile
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[5]
HERE = Path(__file__).parent
ADAPTER = r'''"""Pure comparison adapter; no formatter, clone, archive or producer main.

Memory reads/writes model only string transport, not real filesystem behavior.
No outcomes are stored; the observer supplies inputs and chooses assertions.
"""

import ast
import contextlib
import importlib.machinery
import importlib.util
import sys
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent
NAMES = {"runtime": "runtime_bindings.py", "finalize": "finalize.py"}


def source_ast(producer, original=False):
    if producer not in NAMES:
        raise ValueError("Unqualified producer")
    folder = "originals" if original else "sources"
    name = NAMES[producer] + (".txt" if original else "")
    return ast.parse((ROOT / folder / name).read_bytes())


def projection(producer, original=False):
    if producer not in NAMES:
        raise ValueError("Unqualified producer")
    mode = "original" if original else "current"
    loader = importlib.machinery.SourceFileLoader("pure_comparison_projection", str(ROOT / "projections" / (producer + "_" + mode + ".py")))
    module = importlib.util.module_from_spec(importlib.util.spec_from_loader(loader.name, loader))
    with mock.patch.object(sys, "dont_write_bytecode", True):
        loader.exec_module(module)
    return module


def _forbidden(*_args, **_kwargs):
    raise AssertionError("Process execution is outside this adapter")


@contextlib.contextmanager
def blocked():
    with mock.patch("subprocess.run", side_effect=_forbidden), mock.patch("subprocess.Popen", side_effect=_forbidden):
        yield


def retained(producer, raw, *, variant, relative, side, original=False):
    with blocked():
        return projection(producer, original).retained_runtime(raw.decode("utf-8"), variant, relative, side).encode("utf-8")


def compositor_diff(before, after, original=False):
    with blocked():
        return projection("finalize", original).runtime_compositor_diff(before.decode("utf-8"), after.decode("utf-8")).encode("utf-8")


class MemoryOutput:
    def __init__(self, files=None, name=""):
        self.files = {} if files is None else files
        self.name = name

    def __truediv__(self, name):
        return MemoryOutput(self.files, str(name))

    def write_text(self, text):
        self.files[self.name] = text.encode("utf-8")
        return len(text)


class MemorySource:
    def __init__(self, sources, name=""):
        self.sources, self.name = sources, name

    def __truediv__(self, name):
        return MemorySource(self.sources, str(name))

    def read_bytes(self):
        return self.sources[self.name]

    def read_text(self):
        # Model universal newline translation of the documentary preimage.
        return self.read_bytes().decode("utf-8").replace("\r\n", "\n").replace("\r", "\n")


def transported_sources(before, after, original=False):
    sources = {"B/iced_tiny_skia-0.14.0/src/window/compositor.rs": before,
               "C/iced_tiny_skia-0.14.0/src/window/compositor.rs": after}
    with blocked():
        result = projection("finalize", original).read_compositors(MemorySource(sources))
        return tuple(text.encode("utf-8") for text in result)


def emitted_diffs(before, after, original=False):
    output = MemoryOutput()
    with blocked():
        projection("finalize", original).emit_compositor_diffs(output, before.decode("utf-8"), after.decode("utf-8"))
    return output.files
'''


def main():
    loader = importlib.machinery.SourceFileLoader("qualified_projection_method", str(HERE / "method.py"))
    method = importlib.util.module_from_spec(importlib.util.spec_from_loader(loader.name, loader))
    with mock.patch.object(sys, "dont_write_bytecode", True):
        loader.exec_module(method)
    records = json.loads((HERE / "preservation.receipt.json").read_bytes())["sources"][:2]
    catalog = HERE.parent / "runtime-catalog"
    root = Path(tempfile.mkdtemp(prefix="readonly-runtime-comparison-", dir="/tmp"))
    for folder in ("sources", "originals", "catalog", "projections"):
        (root / folder).mkdir()
    manifest = {"purpose": "Neutral exact source, documentary preimage and suffix catalog with pure comparison methods",
                "method": "Use adapter.py with -B. retained calls the selected actual helper; compositor_diff and emitted_diffs call selected actual diff statements; transported_sources models only byte/text transport. source_ast exposes complete current/original source. Producer main/import side effects are never loaded.",
                "requirements": ["Only one exact EOF suffix, bound by side/variant/relative path/bytes/hash",
                                 "Whole remaining content is compared or diffed; defaults retain the entire file",
                                 "Expected libraries and compositor A remain whole; current lib literal is a present contract, not proof of historical A attachments",
                                 "Unknown, mutated, duplicated, reordered, truncated or nonfinal content must survive in the remainder",
                                 "UTF-8 terminators must survive before matching; original full diff labels and inputs remain"],
                "limits": ["No real formatter, archive, clone, compilation or binary equivalence observation",
                           "Memory transport is a model, not filesystem evidence",
                           "The adapter stores no expected outcomes or previous execution results; observers choose their own cases and comparisons"],
                "inputs": [], "projections": []}
    def write(path, data):
        with path.open("xb") as out:
            out.write(data)
        path.chmod(0o444)
        manifest["inputs"].append({"path": str(path.relative_to(root)), "sha256": hashlib.sha256(data).hexdigest()})
    for record, producer in zip(records, ("runtime", "finalize"), strict=True):
        for original in (False, True):
            path = ROOT / record["original" if original else "path"]
            data = path.read_bytes()
            if original and hashlib.sha256(data).hexdigest() != record["sha256"]:
                raise ValueError("Documentary preimage drift")
            folder = "originals" if original else "sources"
            write(root / folder / path.name, data)
            text = method.projection_text(path)
            ast.parse(text)
            projected = root / "projections" / (producer + ("_original.py" if original else "_current.py"))
            write(projected, text.encode("utf-8"))
            manifest["projections"].append({"path": str(projected.relative_to(root)), "source": str((root / folder / path.name).relative_to(root)), "selection": "Only suffix constants/pure helpers and the named compositor read/diff statements; documentary legacy split is projected for comparison without main."})
    for path in [catalog / "material.json", *sorted(catalog.glob("*.rs.txt"))]:
        write(root / "catalog" / path.name, path.read_bytes())
    write(root / "method.py", (HERE / "method.py").read_bytes())
    ast.parse(ADAPTER)
    write(root / "adapter.py", ADAPTER.encode("utf-8"))
    with (root / "manifest.json").open("x") as out:
        json.dump(manifest, out, indent=2)
    (root / "manifest.json").chmod(0o444)
    for folder in ("sources", "originals", "catalog", "projections"):
        (root / folder).chmod(0o555)
    root.chmod(0o555)
    print(str(root / "manifest.json"))


if __name__ == "__main__":
    main()
