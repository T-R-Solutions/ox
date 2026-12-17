"""Reconcile published Bandit findings against exact, positively scoped source bytes."""

import argparse
import ast
import gzip
import hashlib
import json
import stat
from collections import Counter
from pathlib import Path, PurePosixPath

HISTORICAL_ROOTS = frozenset({
    'FECHAMENTO-F0-20261201', 'INTEGRACAO-D14-20261202',
    'PREFLIGHT-PERSISTENCIA-20261201', 'VARREDURA-20261204',
})
NAMED_TESTS = frozenset({
    'scripts/tests/test_gitleaks_manifest_exceptions.py', 'scripts/tests/test_snapshots.py',
})
ALLOCATORS = frozenset({'tempfile.mkdtemp', 'tempfile.TemporaryDirectory'})


def coordinate_path(filename, prefix):
    path = PurePosixPath(filename).relative_to(prefix)
    if path.suffix != '.py' or '..' in path.parts:
        raise ValueError('unexpected finding path')
    if str(path) in NAMED_TESTS:
        return path
    if len(path.parts) >= 4 and path.parts[:2] == ('sdd', 'tasks') and path.parts[2] in HISTORICAL_ROOTS:
        return path
    raise ValueError('finding outside the positive scope')


def source_bytes(root, path):
    current = root
    for component in path.parts[:-1]:
        current = current / component
        if not stat.S_ISDIR(current.lstat().st_mode):
            raise ValueError(f'invalid source ancestor in {path}')
    current = current / path.name
    if not stat.S_ISREG(current.lstat().st_mode):
        raise ValueError(f'invalid source {path}')
    return current.read_bytes()


def findings(report, prefix):
    if report['errors']:
        raise ValueError('native analysis errors')
    entries = {}
    for issue in report['results']:
        path = coordinate_path(issue['filename'], prefix)
        key = (str(path), issue['test_id'], issue['issue_severity'], issue['issue_confidence'],
               issue['line_number'], issue['col_offset'], issue['end_col_offset'])
        if key in entries:
            raise ValueError('duplicate finding coordinate')
        entries[key] = issue
    return entries


def native_identity(issue):
    # Mirrors the equality fields of Bandit 1.9.4 Issue, excluding coordinates.
    return (issue['filename'], issue['test_id'], issue['test_name'], issue['issue_text'],
            issue['issue_severity'], issue['issue_confidence'], issue['issue_cwe']['id'])


def site(key, nodes):
    path, rule, _, _, line, column, _ = key
    if rule == 'B108':
        candidates = [node for node in nodes if isinstance(node, ast.Constant)
                      and (node.lineno, node.col_offset) == (line, column)]
        if not candidates:
            candidates = [node for node in nodes if isinstance(node, ast.JoinedStr)
                          and (node.lineno, node.col_offset) == (line, column)]
        if len(candidates) == 1:
            node = candidates[0]
            parent = nodes[node]
            if isinstance(parent, ast.keyword) and isinstance(nodes[parent], ast.Call):
                return f'{parent.arg} of {ast.unparse(nodes[parent].func)}', None
            if isinstance(parent, ast.Call):
                return f'argument of {ast.unparse(parent.func)}', None
            return type(parent).__name__, None
    elif rule == 'B603':
        candidates = [node for node in nodes if isinstance(node, ast.Call)
                      and node.col_offset == column and node.lineno <= line <= node.end_lineno
                      and isinstance(node.func, ast.Attribute) and isinstance(node.func.value, ast.Name)
                      and node.func.value.id == 'subprocess']
        if len(candidates) == 1:
            node = candidates[0]
            return ast.unparse(node.func), any(option.arg == 'env' for option in node.keywords)
    raise ValueError(f'unresolved coordinate {path}:{line}:{column} {rule}')


def write_json(path, value):
    with path.open('x', encoding='utf-8') as output:
        json.dump(value, output, indent=2, ensure_ascii=False)
        output.write('\n')


def analyze(root, run, old_report, old_prefix, output):
    report = json.loads((run / 'tool/stdout.log').read_bytes())
    assessment = json.loads((run / 'assessment.json').read_bytes())
    old = json.loads(gzip.decompress(old_report.read_bytes()))
    previous = findings(old, old_prefix)
    observed = findings(report, '/project')
    if previous.keys() != observed.keys() or len(observed) != assessment['finding_count']:
        raise ValueError('published native coordinates or count differ')

    baseline = json.loads((root / 'scripts/config/native/bandit/bandit-baseline.json').read_bytes())
    review = json.loads((root / 'scripts/config/automation.json').read_bytes())['reviews']['static']['sources']
    run_hashes = assessment['inputs']
    trees = {}
    rows = []
    by_class = Counter(native_identity(issue) for issue in observed.values())
    allocator_counts = Counter()
    allocator_rows = {}
    for key, issue in sorted(observed.items()):
        path = key[0]
        digest = run_hashes[path]
        if path not in trees:
            content = source_bytes(root, PurePosixPath(path))
            if hashlib.sha256(content).hexdigest() != digest:
                raise ValueError(f'current source differs from the run: {path}')
            tree = ast.parse(content, filename=path)
            trees[path] = {child: parent for parent in ast.walk(tree) for child in ast.iter_child_nodes(parent)}
        ast_kind, env_explicit = site(key, trees[path])
        classification = 'requires context'
        if ast_kind.startswith('dir of ') and ast_kind.removeprefix('dir of ') in ALLOCATORS:
            allocator_counts[native_identity(issue)] += 1
            allocator_rows[key] = issue
            classification = 'exclusive allocation candidate'
        rows.append([*key, digest, ast_kind, env_explicit, classification])

    baseline_classes = {native_identity(issue) for issue in baseline['results']}
    if baseline_classes.intersection(by_class):
        raise ValueError('current findings overlap the current native baseline')
    delta = []
    source_pins = {}
    mixed_classes = []
    for key, issue in allocator_rows.items():
        identity = native_identity(issue)
        path = key[0]
        if allocator_counts[identity] != by_class[identity]:
            mixed_classes.append([path, by_class[identity], allocator_counts[identity]])
            continue
        delta.append({**issue, 'code': ''})
        if review.get(path) != run_hashes[path]:
            source_pins[path] = run_hashes[path]

    write_json(output / 'coordinates.json', {
        'columns': ['path', 'rule', 'severity', 'confidence', 'line', 'column', 'end column',
                    'source sha256', 'AST context', 'env keyword present', 'triage'],
        'rows': rows,
    })
    write_json(output / 'allocator-candidate.json', {
        'status': 'candidate for independent contextual review',
        'results': delta,
        'source_pins_to_add': sorted(source_pins.items()),
        'mixed_classes_excluded': mixed_classes,
    })
    print(f'{len(observed)} current coordinates equal the retained report and bind {len(trees)} matching sources')
    print(f'{len(delta)} allocator candidate coordinates, {len(source_pins)} new pins, {len(mixed_classes)} mixed class excluded')
    print(f'{sum(row[9] is False for row in rows)} subprocess findings without an explicit env keyword')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, required=True)
    parser.add_argument('--run', type=Path, required=True)
    parser.add_argument('--old-report', type=Path, required=True)
    parser.add_argument('--old-prefix', required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    analyze(args.root, args.run, args.old_report, args.old_prefix, args.output)


if __name__ == '__main__':
    main()
