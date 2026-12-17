"""Select only six source helpers; never import historical startup or main."""

import ast
import importlib.machinery
import importlib.util
import sys
from unittest import mock

FUNCTIONS = {"sha", "save", "bindings", "run", "test_executable", "freeze"}


def projection_text(source):
    tree = ast.parse(source.read_bytes())
    functions = [node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name in FUNCTIONS]
    if {node.name for node in functions} != FUNCTIONS:
        raise ValueError("The qualified helper set changed")
    imports = "import hashlib\nimport json\nimport shutil\nimport subprocess\nimport time\nfrom pathlib import Path\n\n\n"
    imports = imports.rstrip() + "\n\nOUT = ROOT = TARGET = CONTROL = None\nENV = {}\n\n\n"
    return imports + "\n\n\n".join(ast.unparse(node) for node in functions) + "\n"


def load_projection(source, destination):
    destination.write_text(projection_text(source), encoding="utf-8")
    loader = importlib.machinery.SourceFileLoader("qualified_helpers", str(destination))
    module = importlib.util.module_from_spec(importlib.util.spec_from_loader(loader.name, loader))
    with mock.patch.object(sys, "dont_write_bytecode", True):
        loader.exec_module(module)
    return module
