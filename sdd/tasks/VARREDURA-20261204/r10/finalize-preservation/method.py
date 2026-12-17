"""Load just the finalize producer definitions, with no historical startup or roots."""

import ast
import importlib.machinery
import importlib.util
import sys
from unittest import mock

CONSTANTS = {
    "RUNTIME_SUFFIXES",
    "_RUNTIME_C_FROZEN",
    "_RUNTIME_B_CURRENT",
    "_RUNTIME_C_CURRENT",
    "_RUNTIME_LIB_CURRENT",
}
FUNCTIONS = {"digest", "save", "retained_runtime", "runtime_compositor_diff", "main", "write_results"}


def selected_source(path):
    tree = ast.parse(path.read_bytes())
    selected = []
    for node in tree.body:
        if isinstance(node, ast.Assign):
            if any(isinstance(target, ast.Name) and target.id in CONSTANTS for target in node.targets):
                selected.append(node)
        if isinstance(node, ast.FunctionDef) and node.name in FUNCTIONS:
            selected.append(node)
    imports = (
        "import difflib\nimport hashlib\nimport json\nfrom contextlib import ExitStack\n"
        "from pathlib import Path\n\n"
    )
    return imports + "\n\n\n".join(ast.unparse(node) for node in selected) + "\n"


def load_selected(source, target, name):
    with target.open("x", encoding="utf-8") as stream:
        stream.write(selected_source(source))
    loader = importlib.machinery.SourceFileLoader(name, str(target))
    module = importlib.util.module_from_spec(importlib.util.spec_from_loader(loader.name, loader))
    with mock.patch.object(sys, "dont_write_bytecode", True):
        loader.exec_module(module)
    return module
