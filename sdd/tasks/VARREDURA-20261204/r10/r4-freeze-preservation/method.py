"""Project fixed helpers and the diagnostic body, excluding historical startup."""

import ast
import importlib.machinery
import importlib.util
import sys
import textwrap
from unittest import mock

FUNCTIONS = {"sha", "save", "run", "freeze"}


def diagnostic_branch(tree):
    branches = [node for node in ast.walk(tree) if isinstance(node, ast.If)
                and ast.unparse(node.test) == "mode == 'diag'"]
    if len(branches) > 1:
        raise ValueError("ambiguous diagnostic branch")
    return branches[0] if branches else None


def projection_text(source):
    raw = source.read_bytes()
    tree = ast.parse(raw)
    lines = raw.decode("utf-8").splitlines(keepends=True)
    selected = [node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name in FUNCTIONS]
    if {node.name for node in selected} != FUNCTIONS:
        raise ValueError("qualified function set changed")
    texts = ["".join(lines[node.lineno - 1:node.end_lineno]).rstrip() for node in selected]
    branch = diagnostic_branch(tree)
    if branch:
        body = "".join(lines[branch.body[0].lineno - 1:branch.body[-1].end_lineno])
        texts.append("def diagnostic():\n" + textwrap.indent(textwrap.dedent(body), "    ")
                     + "    return code")
    imports = "import hashlib\nimport json\nimport os\nimport shutil\nimport subprocess\nimport time\nfrom pathlib import Path\n\n"
    inspected = selected + (branch.body if branch else [])
    if not any(isinstance(node, ast.Name) and node.id == "os" for part in inspected for node in ast.walk(part)):
        imports = imports.replace("import os\n", "")
    globals_text = "OUT = ROOT = TARGET = TASK = None\nENV = {}\n\n\n"
    return imports + globals_text + "\n\n\n".join(texts) + "\n"


def load_projection(source, destination):
    destination.write_text(projection_text(source), encoding="utf-8")
    loader = importlib.machinery.SourceFileLoader("fixed_helpers", str(destination))
    module = importlib.util.module_from_spec(importlib.util.spec_from_loader(loader.name, loader))
    with mock.patch.object(sys, "dont_write_bytecode", True):
        loader.exec_module(module)
    return module
