"""Project only pure comparison nodes and the two named diff/read statements."""

import ast
import copy
import importlib.machinery
import importlib.util
import sys
from unittest import mock

CONSTANTS = {"RUNTIME_SUFFIXES", "_RUNTIME_C_FROZEN", "_RUNTIME_B_CURRENT",
             "_RUNTIME_C_CURRENT", "_RUNTIME_LIB_CURRENT"}


def projection_text(source):
    tree = ast.parse(source.read_bytes())
    selected = [node for node in tree.body if (
        isinstance(node, ast.Assign) and any(isinstance(target, ast.Name) and target.id in CONSTANTS
                                            for target in node.targets)
    ) or (isinstance(node, ast.FunctionDef) and node.name in {"retained_runtime", "runtime_compositor_diff"})]
    main = next(node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == "main")
    helper_present = any(isinstance(node, ast.FunctionDef) and node.name == "retained_runtime" for node in selected)
    extra = []
    if not helper_present and source.name.startswith("runtime_bindings"):
        prefix = next(node for node in ast.walk(main) if isinstance(node, ast.FunctionDef) and node.name == "prefix")
        selected.append(prefix)
        extra.append("def retained_runtime(text, variant, relative, side):\n    return prefix(text)\n")
    if source.name.startswith("finalize"):
        writes = []
        for node in main.body:
            if isinstance(node, ast.Expr) and isinstance(node.value, ast.Call):
                callee = node.value.func
                if isinstance(callee, ast.Attribute) and callee.attr == "write_text" and isinstance(callee.value, ast.BinOp) and isinstance(callee.value.right, ast.Constant) and callee.value.right.value in {"runtime-compositor.diff", "union-compositor-final.diff"}:
                    writes.append(node)
        if not helper_present:
            old_diff = writes[0].value.args[0]
            extra.append("def runtime_compositor_diff(before, after):\n    return " + ast.unparse(old_diff) + "\n")
            old_prefix = next(node for node in ast.walk(old_diff) if isinstance(node, ast.Subscript))

            class Rename(ast.NodeTransformer):
                def visit_Name(self, node):
                    return ast.Name(id="text", ctx=ast.Load()) if node.id == "before" else node
            extra.append("def retained_runtime(text, variant, relative, side):\n    return " + ast.unparse(Rename().visit(copy.deepcopy(old_prefix))) + "\n")
        reads = [node for node in main.body if isinstance(node, ast.Assign) and any(
            isinstance(target, ast.Name) and target.id in {"before", "after"} for target in node.targets)]
        extra.append("def read_compositors(ROOT):\n" + "\n".join(
            "    " + line for node in reads for line in ast.unparse(node).splitlines()) + "\n    return before, after\n")
        extra.append("def emit_compositor_diffs(OUT, before, after):\n" + "\n".join(
            "    " + line for node in writes for line in ast.unparse(node).splitlines()) + "\n")
    imports = "import difflib\n" if source.name.startswith("finalize") else ""
    if helper_present:
        imports += "import hashlib\n"
    bodies = [ast.unparse(node) for node in selected] + extra
    gap = "\n\n" if bodies[0].startswith("def ") else "\n"
    return imports + (gap if imports else "") + "\n\n\n".join(body.rstrip("\n") for body in bodies) + "\n"


def load_projection(source, destination):
    destination.write_text(projection_text(source), encoding="utf-8")
    loader = importlib.machinery.SourceFileLoader("selected_runtime_comparison", str(destination))
    module = importlib.util.module_from_spec(importlib.util.spec_from_loader(loader.name, loader))
    with mock.patch.object(sys, "dont_write_bytecode", True):
        loader.exec_module(module)
    return module
