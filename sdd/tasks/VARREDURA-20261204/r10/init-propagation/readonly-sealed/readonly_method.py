"""Extract selected definitions and init statements; never execute a full module.

The caller supplies all globals, including filesystem and child-process adapters.
Loading reads only fixed sibling projection files and their binding manifest.
"""

import ast
import copy
import hashlib
import importlib.machinery
import importlib.util
import json
import sys
from pathlib import Path

PROJECTIONS = {'current': 'init-current.py.txt', 'preimage': 'init-preimage.py.txt'}


def extract(source):
    tree = ast.parse(source)
    functions = {
        node.name: node for node in tree.body if isinstance(node, ast.FunctionDef)
    }
    main = functions['main']
    branch = main.body[1]
    if not (
        isinstance(branch, ast.If)
        and isinstance(branch.test, ast.Compare)
        and ast.literal_eval(branch.test.comparators[0]) == 'init'
    ):
        raise ValueError('Expected the init action branch')
    init = ast.FunctionDef(
        name='init', args=ast.arguments(
            posonlyargs=[], args=[], kwonlyargs=[], kw_defaults=[], defaults=[],
        ), body=copy.deepcopy(branch.body), decorator_list=[],
    )
    module = ast.Module(body=[
        copy.deepcopy(functions['reserve_evidence']),
        copy.deepcopy(functions['run']), init,
    ], type_ignores=[])
    return ast.unparse(ast.fix_missing_locations(module)) + '\n'


def load(source, namespace):
    """Load a sealed projection after checking source, bytes and recomputed AST."""
    if not sys.dont_write_bytecode:
        raise ValueError('Projection loading requires Python -B')
    root = Path(__file__).resolve().parent
    bindings = json.loads((root / 'projection-bindings.json').read_bytes())
    source_hash = hashlib.sha256(source).hexdigest()
    for variant in PROJECTIONS:
        record = bindings[variant]
        if record['source_sha256'] == source_hash:
            break
    else:
        raise ValueError('Source is not a sealed projection input')
    path = root / PROJECTIONS[variant]
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != record['projection_sha256']:
        raise ValueError('Projection hash differs from binding')
    if raw != extract(source).encode():
        raise ValueError('Projection differs from recomputed source AST')
    loader = importlib.machinery.SourceFileLoader('sealed_init_' + variant, str(path))
    module = importlib.util.module_from_spec(importlib.util.spec_from_loader(loader.name, loader))
    module.__dict__.update({key: value for key, value in namespace.items() if not key.startswith('__')})
    loader.exec_module(module)
    return module


def bind(source, namespace):
    return load(source, namespace).__dict__
