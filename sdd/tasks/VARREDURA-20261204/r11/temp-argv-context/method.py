"""Verify selected allocator sites and lexical executable guards without running producers."""

import argparse
import ast
import hashlib
import json
from collections import Counter
from pathlib import Path, PurePosixPath

SCOPE = (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.Lambda)


def source_hash(data):
    return hashlib.sha256(data).hexdigest()


def read_source(root, name):
    path = PurePosixPath(name)
    if path.is_absolute() or not name.endswith(".py") or set(path.parts) & {"..", ".git", "auditor"}:
        raise ValueError(f"Unqualified source: {name}")
    source = root.joinpath(*path.parts)
    if source.resolve(strict=True) != source or not source.is_file():
        raise ValueError(f"Source is not a regular exact path: {name}")
    return source.read_bytes()


def imported_module(tree, module):
    direct = any(
        isinstance(node, ast.Import)
        and any(alias.name == module and alias.asname is None for alias in node.names)
        for node in tree.body
    )
    for node in ast.walk(tree):
        if isinstance(node, ast.Name) and node.id == module and isinstance(node.ctx, (ast.Store, ast.Del)):
            return False
        if isinstance(node, ast.arg) and node.arg == module:
            return False
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.ExceptHandler, ast.MatchAs, ast.MatchStar)):
            if node.name == module:
                return False
        if isinstance(node, ast.MatchMapping) and node.rest == module:
            return False
        if isinstance(node, (ast.Global, ast.Nonlocal)) and module in node.names:
            return False
        if isinstance(node, ast.ImportFrom):
            if any(alias.name == "*" or (alias.asname or alias.name) == module for alias in node.names):
                return False
        if isinstance(node, ast.Import):
            for item in node.names:
                if (item.asname or item.name.split(".")[0]) == module and not (item.name == module and item.asname is None):
                    return False
    return direct


def call_member(node, module):
    return (
        isinstance(node, ast.Call)
        and isinstance(node.func, ast.Attribute)
        and isinstance(node.func.value, ast.Name)
        and node.func.value.id == module
    )


def preceding_statements(node, parents):
    cursor = node
    while cursor in parents:
        parent = parents[cursor]
        if isinstance(cursor, ast.stmt):
            for _, items in ast.iter_fields(parent):
                if isinstance(items, list) and cursor in items:
                    yield from reversed(items[:items.index(cursor)])
        if isinstance(parent, SCOPE):
            break
        cursor = parent


def rustfmt_binding(tree, path):
    values = []
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(
            isinstance(target, ast.Name) and target.id == "RUSTFMT" for target in node.targets
        ):
            values.append(node.value)
    return len(values) == 1 and isinstance(values[0], ast.Constant) and values[0].value == path


def unique_guard(tree, name):
    definitions = [node for node in ast.walk(tree) if isinstance(node, SCOPE[:-1]) and node.name == name]
    if len(definitions) != 1 or definitions[0] not in tree.body:
        return None
    if any(
        (isinstance(node, ast.Name) and node.id == name and isinstance(node.ctx, (ast.Store, ast.Del)))
        or (isinstance(node, ast.arg) and node.arg == name)
        for node in ast.walk(tree)
    ):
        return None
    return definitions[0]


def executable_guard(tree, parents, node, executable, formatter):
    name = "checked_rustfmt" if executable == formatter else "checked_desktop_command"
    definition = unique_guard(tree, name)
    if definition is None:
        return None
    for statement in preceding_statements(node, parents):
        if not isinstance(statement, ast.Expr) or not isinstance(statement.value, ast.Call):
            continue
        guard = statement.value
        if not isinstance(guard.func, ast.Name) or guard.func.id != name or len(guard.args) != 1 or guard.keywords:
            continue
        arg = guard.args[0]
        if isinstance(arg, ast.Constant) and arg.value == executable:
            return statement, definition
        if name == "checked_rustfmt" and isinstance(arg, ast.Name) and arg.id == "RUSTFMT":
            if rustfmt_binding(tree, executable):
                return statement, definition
    return None


def ast_hash(node):
    return source_hash(ast.dump(node, include_attributes=True).encode())


def allocator(tree, parents, literal, directory):
    arg = parents.get(literal)
    if not isinstance(arg, ast.keyword) or arg.arg != "dir" or literal.value != directory:
        return None
    call = parents.get(arg)
    if not call_member(call, "tempfile") or not imported_module(tree, "tempfile"):
        return None
    if call.func.attr not in {"mkdtemp", "TemporaryDirectory"} or call.args or len(call.keywords) != 2:
        return None
    prefix = next((kw.value for kw in call.keywords if kw.arg == "prefix"), None)
    if not isinstance(prefix, ast.Constant) or not isinstance(prefix.value, str):
        return None
    if not prefix.value or not all(c.isascii() and (c.isalnum() or c in "-_.") for c in prefix.value):
        return None
    return {"ast_sha256": ast_hash(call), "allocator": call.func.attr, "prefix": prefix.value}


def process(tree, parents, call, approved, formatter):
    if not call_member(call, "subprocess") or not imported_module(tree, "subprocess"):
        return None
    if any(
        kw.arg is None or (kw.arg == "shell" and (not isinstance(kw.value, ast.Constant) or kw.value.value is not False))
        for kw in call.keywords
    ):
        return None
    args = call.args[0] if call.args else next((kw.value for kw in call.keywords if kw.arg == "args"), None)
    if not isinstance(args, (ast.List, ast.Tuple)) or not args.elts or not isinstance(args.elts[0], ast.Constant):
        return None
    executable = args.elts[0].value
    if executable not in approved:
        return None
    guard = executable_guard(tree, parents, call, executable, formatter)
    if guard is None:
        return None
    statement, definition = guard
    return {
        "ast_sha256": ast_hash(call),
        "guard_ast_sha256": ast_hash(statement),
        "guard_definition_sha256": ast_hash(definition),
        "guard_line": statement.lineno,
        "executable": executable,
        "argv_shapes": [type(node).__name__ for node in args.elts[1:]],
    }


def inspect(data, rule, line, column, config):
    tree = ast.parse(data)
    parents = {child: parent for parent in ast.walk(tree) for child in ast.iter_child_nodes(parent)}
    target = ast.Constant if rule == "B108" else ast.Call
    for node in ast.walk(tree):
        if isinstance(node, target) and (node.lineno, node.col_offset) == (line, column):
            if rule == "B108":
                result = allocator(tree, parents, node, config["directory"])
            else:
                result = process(tree, parents, node, config["executables"], config["formatter"])
            if result is not None:
                return {"source_sha256": source_hash(data), **result}
    return None


def verify(root, config):
    checked = Counter()
    seen = set()
    sources = {}
    for row in config["rows"]:
        file, rule, line, column = (row[key] for key in ("file", "rule", "line", "column"))
        identity = file, rule, line, column
        if identity in seen or rule not in {"B108", "B603"}:
            raise ValueError(f"Ambiguous finding: {identity}")
        seen.add(identity)
        if file not in sources:
            sources[file] = read_source(root, file)
        actual = inspect(sources[file], rule, line, column, config)
        expected = {key: value for key, value in row.items() if key not in {"file", "rule", "line", "column"}}
        if actual != expected:
            raise ValueError(f"Source or guard differs at {identity}")
        checked[rule] += 1
    return dict(checked)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("material", type=Path)
    cli.add_argument("root", type=Path)
    args = cli.parse_args()
    index = json.loads(args.material.read_bytes())
    print(json.dumps(verify(args.root.resolve(), index)))


if __name__ == "__main__":
    main()
