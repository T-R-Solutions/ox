"""Recompute bounded AST projections and load only fixed sibling source files."""

import ast
import copy
import hashlib
import importlib.machinery
import importlib.util
import json
import sys
from pathlib import Path

PROJECTIONS = {'current': 'current.py.txt', 'preimage': 'preimage.py.txt'}


def function(name, statements):
    node = ast.parse('def placeholder():\n    pass\n').body[0]
    node.name = name
    node.body = copy.deepcopy(statements)
    return node


def extract(source):
    tree = ast.parse(source)
    definitions = {node.name: node for node in tree.body if isinstance(node, ast.FunctionDef)}
    names = ('reserve_evidence', 'parse_coverage_json', 'run', 'summarize', '_summarize')
    selected = [copy.deepcopy(definitions[name]) for name in names if name in definitions]
    branch = definitions['main'].body[1]
    branches = {}
    while isinstance(branch, ast.If):
        branches[ast.literal_eval(branch.test.comparators[0])] = branch.body
        branch = branch.orelse[0]
    summary = definitions['_summarize'].body if '_summarize' in definitions else branches['summarize']
    if 'summarize' not in definitions:
        selected.append(function('summarize', summary))
    report = branches['coverage'][-1].value.args[0]
    exports = next(node for node in summary if isinstance(node, ast.For))
    consumer = [node for node in summary if isinstance(node, ast.Assign)
                and isinstance(node.targets[0], ast.Name)
                and node.targets[0].id in ('coverage', 'changed_coverage', 'per_file')]
    result = ast.parse("return coverage['totals'], per_file", mode='exec').body[0]
    selected.extend((
        function('report', [ast.Return(value=copy.deepcopy(report))]),
        function('exports', [exports]), function('consume', [*consumer, result]),
        function('init', branches['init']),
    ))
    return ast.unparse(ast.fix_missing_locations(ast.Module(body=selected, type_ignores=[]))) + '\n'


def load(source, namespace):
    if not sys.dont_write_bytecode:
        raise ValueError('Python -B is required for projection loading')
    root = Path(__file__).resolve().parent
    bindings = json.loads((root / 'bindings.json').read_bytes())
    source_hash = hashlib.sha256(source).hexdigest()
    for variant in PROJECTIONS:
        if bindings[variant]['source_sha256'] == source_hash:
            break
    else:
        raise ValueError('Unbound source bytes')
    path = root / PROJECTIONS[variant]
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != bindings[variant]['projection_sha256'] or raw != extract(source).encode():
        raise ValueError('Projection differs from its source or binding')
    loader = importlib.machinery.SourceFileLoader('coverage_' + variant, str(path))
    module = importlib.util.module_from_spec(importlib.util.spec_from_loader(loader.name, loader))
    module.__dict__.update({key: value for key, value in namespace.items() if not key.startswith('__')})
    loader.exec_module(module)
    return module
