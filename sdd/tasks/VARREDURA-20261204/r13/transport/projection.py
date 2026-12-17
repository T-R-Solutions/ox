"""Pure, pinned Python source projections and copy-identity checks.

No source is executed. Call validate_catalog once, select a record by its exact
path, and pass original bytes to project_python. Unknown paths have no projection.
counter_labels maps SHA256 of UTF8 descriptions to delivered labels; project_label
applies that same map without embedding the excluded descriptions.
"""

import ast
import copy
import hashlib
import io
import json
import tokenize
from pathlib import PurePosixPath
from types import MappingProxyType

_RECORD_PINS = MappingProxyType({
    'sdd/tasks/FECHAMENTO-F0-20261201/r2/origin/review.py': '1542397eaa11ab86925e909ae21a0ccd59377df573366fdf37b2d70959780ce5',
    'sdd/tasks/FECHAMENTO-F0-20261201/r4/candidate/finalize_d2.py': '9b26a15bd347c75e6fbe658f9bbc0d901fea1b58fdded4098f7e6eb9928bc35e',
    'sdd/tasks/FECHAMENTO-F0-20261201/r4/verification/prepare_renderer.py': '79a5471bea0ac9a06dbd0fec3ed4b4da7ee839b20f66aaf747bdee3fa6e1548d',
    'sdd/tasks/FECHAMENTO-F0-20261201/verification/recompose-r3.py': '436a205e45c792335368fbb7f56c2a5fe2152f0cc9e21d0bc077693f540651c8',
    'sdd/tasks/INTEGRACAO-D14-20261202/implementation/native-cancel-oxd14-native-cancel-build.py': 'fe29327d948ff03ead190a1769a5beed211ae2bc94c4e1a4fe8e50e02a66962a',
    'sdd/tasks/INTEGRACAO-D14-20261202/implementation/native-cancel-oxd14-native-cancel-resume.py': '35759493e515b85fb26cb333ceb2bd72142fd1c00d5c176caca18b1e64a54b9e',
    'sdd/tasks/INTEGRACAO-D14-20261202/implementation/oxd14-backend.py': '87096906f21944dff81daa81519313efa4cf5a7c6598b75ab02e8906a72def75',
    'sdd/tasks/INTEGRACAO-D14-20261202/verification/backend_replay.py': 'd8e6660d5474216ecab6104940dc71ca336009096aecf36404c9b7bdf1da4366',
    'sdd/tasks/PREFLIGHT-PERSISTENCIA-20261201/neutral/execute.py': 'e74400508c93326eb525ca71226c5a9d612005b50138b77dc3599b4302624628',
    'sdd/tasks/VARREDURA-20261204/r5/preservation/extended/preimages/backend_replay.py.txt': '4036492c1dc760e75d5d7cf7540d04c7a7d26d5f059158b4eb1ac81e630d8764',
    'sdd/tasks/VARREDURA-20261204/r6/gitleaks/test_receipt_exceptions.py': 'db5ccd32b3c3d50302cec9e654798d38aa7b116ac700bd33d0d2e1685c9b45b2',
})
COUNTER_LABELS = MappingProxyType({
    '22292191ac47f46b923cc79b3ab3a0195198d2cece28a74d8d419f2608a706e6': 'receipt-location-group',
    '7fe3deeac8cc14c1ab6d1741759ebe3ac67d8e5fcf75eeaa0938d2f327a7e2b5': 'machete-location-group',
})
_ROLES = frozenset({
    'material', 'configuration', 'method', 'reference-preimage', 'oracle',
    'oracle-source', 'origin-reference', 'coverage-reference-method',
    'coverage-reference-binding', 'inventory-contract', 'syntax-context-material',
    'dependency-selection-material', 'syntax-bindings',
})


def _sha(raw):
    return hashlib.sha256(raw).hexdigest()


def _record_digest(record):
    return _sha(json.dumps(record, sort_keys=True, separators=(',', ':'), ensure_ascii=False).encode())


def _ast_digest(node):
    return _sha(ast.dump(node, include_attributes=False).encode())


def _at(node, route):
    for field, index in route:
        if field not in node._fields:
            raise ValueError('Unknown AST field')
        node = getattr(node, field)
        if index is not None:
            if type(index) is not int or index < 0 or not isinstance(node, list) or index >= len(node):
                raise ValueError('Invalid AST index')
            node = node[index]
        if not isinstance(node, ast.AST):
            raise ValueError('Route does not identify an AST node')
    return node


def validate_catalog(catalog):
    if type(catalog) is not dict or set(catalog) != {'version', 'records', 'counter_labels'} or type(catalog['version']) is not int or catalog['version'] != 1:
        raise ValueError('Unexpected projection catalog schema')
    records = catalog['records']
    if type(records) is not list or len(records) != len(_RECORD_PINS):
        raise ValueError('Unexpected projection source count')
    paths = []
    for record in records:
        _validate_record(record)
        paths.append(record['path'])
    if len(set(paths)) != len(paths) or set(paths) != set(_RECORD_PINS):
        raise ValueError('Projection source identities differ')
    if catalog['counter_labels'] != dict(COUNTER_LABELS):
        raise ValueError('Counter labels differ from bound projections')


def _validate_record(record):
    if type(record) is not dict or type(record.get('path')) is not str:
        raise ValueError('Projection requires an exact path record')
    expected = _RECORD_PINS.get(record['path'])
    if expected is None or _record_digest(record) != expected:
        raise ValueError('Projection record differs from its immutable pin')


def project_label(description):
    if type(description) is not str:
        raise ValueError('Classification description must be a string')
    return COUNTER_LABELS.get(_sha(description.encode()), description)


def _shape(tree, node, change):
    context = change['context']
    parent = _at(tree, context['parent_route'])
    kind = change['kind']
    if kind == 'module_docstring':
        valid = isinstance(parent, ast.Expr) and bool(tree.body) and tree.body[0] is parent and parent.value is node
    elif kind == 'dict_value':
        index = context['index']
        valid = (
            isinstance(parent, ast.Dict) and parent.values[index] is node
            and isinstance(parent.keys[index], ast.Constant)
            and parent.keys[index].value == context['field_key']
            and context['field_key'] in {'handoff_T24', 'execution', 'jornadas_reexecution', 'exclusive_window'}
        )
    elif kind == 'configuration_keyword':
        assignment = _at(tree, context['assignment_route'])
        sink = _at(tree, context['sink_route'])
        valid = (
            isinstance(parent, ast.keyword) and parent.arg == context['field_key'] == 'authorization'
            and parent.value is node and isinstance(assignment, ast.Assign)
            and len(assignment.targets) == 1 and isinstance(assignment.targets[0], ast.Name)
            and assignment.targets[0].id == context['variable'] == 'configuration'
            and isinstance(assignment.value, ast.Call) and isinstance(assignment.value.func, ast.Name)
            and assignment.value.func.id == 'dict' and parent in assignment.value.keywords
            and _ast_digest(sink) == context['sink_ast_sha256']
            and isinstance(sink, ast.Expr) and isinstance(sink.value, ast.Call)
            and isinstance(sink.value.func, ast.Name) and sink.value.func.id == 'write_new'
            and isinstance(sink.value.args[0], ast.BinOp)
            and isinstance(sink.value.args[0].op, ast.Div)
            and isinstance(sink.value.args[0].right, ast.Constant)
            and sink.value.args[0].right.value == context['destination'] == 'configuration.json'
        )
        if valid:
            loads = [item for item in ast.walk(tree) if isinstance(item, ast.Name) and item.id == 'configuration' and isinstance(item.ctx, ast.Load)]
            valid = len(loads) == 1 and any(item is loads[0] for item in ast.walk(sink))
    elif kind == 'counter_label':
        counter = _at(tree, context['counter_route'])
        equality = _at(tree, context['parent_route'][:-1])
        valid = (
            isinstance(parent, ast.Dict) and parent.keys[context['index']] is node
            and isinstance(counter, ast.Call) and isinstance(counter.func, ast.Name)
            and counter.func.id == 'Counter' and _ast_digest(counter) == context['counter_ast_sha256']
            and context['field_key'] == 'classification'
            and context['delivered_label'] == COUNTER_LABELS.get(change['before_value_sha256'])
            and isinstance(equality, ast.Call) and len(equality.args) == 2
            and equality.args[0] is counter and equality.args[1] is parent
            and isinstance(equality.func, ast.Attribute) and equality.func.attr == 'assertEqual'
            and isinstance(equality.func.value, ast.Name) and equality.func.value.id == 'self'
        )
    else:
        raise ValueError('Unqualified AST constant kind')
    if not valid:
        raise ValueError('AST scalar is outside the qualified metadata form')


def _prove_ast(raw, projected, record):
    before, after = ast.parse(raw), ast.parse(projected)
    routes = []
    for change in record['ast_changes']:
        route = change['route']
        if route in routes:
            raise ValueError('Duplicate AST scalar')
        routes.append(route)
        for tree, prefix in ((before, 'before'), (after, 'delivered')):
            node = _at(tree, route)
            if not isinstance(node, ast.Constant) or type(node.value) is not str:
                raise ValueError('Projection requires a string scalar')
            position = [node.lineno, node.col_offset, node.end_lineno, node.end_col_offset]
            if position != change[prefix + '_position'] or _sha(node.value.encode()) != change[prefix + '_value_sha256']:
                raise ValueError('AST scalar coordinate or digest differs')
            _shape(tree, node, change)
            node.value = '[qualified scalar]'
    if ast.dump(before, include_attributes=False) != ast.dump(after, include_attributes=False):
        raise ValueError('Projection changed nonqualified Python AST')
    comment = record.get('comment')
    if comment is not None:
        if record['ast_changes'] or len(record['edits']) != 1 or record['edits'][0]['line'] != comment['line']:
            raise ValueError('Unexpected comment projection shape')
        for content in (raw, projected):
            tokens = [token for token in tokenize.generate_tokens(io.StringIO(content.decode()).readline)
                      if token.type == tokenize.COMMENT and token.start == (comment['line'], comment['column'])]
            if len(tokens) != 1 or tokens[0].line[:comment['column']].strip():
                raise ValueError('Projection is not a standalone comment')


def _project_checked(raw, record):
    """Layer checks; the public entry additionally requires an immutable record pin."""
    if type(raw) is not bytes or _sha(raw) != record['source_sha256']:
        raise ValueError('Original source differs from its binding')
    lines = raw.splitlines(keepends=True)
    edited = []
    for edit in record['edits']:
        line = edit['line']
        if type(line) is not int or line < 1 or line > len(lines) or line in edited:
            raise ValueError('Invalid or duplicate line edit')
        if _sha(lines[line - 1]) != edit['before_sha256']:
            raise ValueError('Original line differs from its binding')
        replacement = edit['delivered_line'].encode()
        if len(replacement.splitlines(keepends=True)) != 1:
            raise ValueError('Projection must retain line structure')
        lines[line - 1] = replacement
        edited.append(line)
    if not edited or edited != sorted(edited):
        raise ValueError('Projection line edits must be nonempty and ordered')
    projected = b''.join(lines)
    _prove_ast(raw, projected, record)
    if _sha(projected) != record['delivered_sha256']:
        raise ValueError('Delivered source differs from its binding')
    return projected


def project_python(raw, record):
    _validate_record(record)
    return _project_checked(raw, record)


def qualify_reuse(existing_row, path, source_bytes, delivered_bytes, role, expected_source_sha=None):
    """Verify caller-supplied canonical bytes and return a copy with merged roles.

This checks copy identity, not source origin or projection policy; callers must
rederive delivered_bytes using their declared projection before invoking it.
"""
    allowed = {'path', 'role', 'source_sha256', 'sha256', 'bytes', 'roles', 'projection', 'changed_lines', 'line_counts', 'line_mapping_limit'}
    required = {'path', 'role', 'sha256', 'bytes'}
    if type(existing_row) is not dict or not required <= set(existing_row) or not set(existing_row) <= allowed:
        raise ValueError('Unexpected reused row fields')
    if type(path) is not str or not path or path == '.' or PurePosixPath(path).is_absolute() or PurePosixPath(path).as_posix() != path or '..' in PurePosixPath(path).parts or '\\' in path:
        raise ValueError('Reused path must be a canonical relative identity')
    if existing_row['path'] != path:
        raise ValueError('Reused member identity differs')
    if type(source_bytes) is not bytes or type(delivered_bytes) is not bytes:
        raise ValueError('Reused source and delivered content must be bytes')
    source_sha = _sha(source_bytes)
    if expected_source_sha is not None and source_sha != expected_source_sha:
        raise ValueError('Source differs from the expected canonical digest')
    if existing_row.get('source_sha256', existing_row['sha256']) != source_sha:
        raise ValueError('Reused original source differs')
    if existing_row['sha256'] != _sha(delivered_bytes) or type(existing_row['bytes']) is not int or existing_row['bytes'] != len(delivered_bytes):
        raise ValueError('Reused delivered content or size differs')
    primary = existing_row['role']
    roles = existing_row.get('roles', [primary])
    if type(primary) is not str or type(role) is not str or primary not in _ROLES or role not in _ROLES or type(roles) is not list or not roles or any(type(item) is not str or item not in _ROLES for item in roles) or len(set(roles)) != len(roles) or primary not in roles:
        raise ValueError('Unexpected reused roles')
    result = copy.deepcopy(existing_row)
    result['roles'] = [*roles, *([] if role in roles else [role])]
    return result
