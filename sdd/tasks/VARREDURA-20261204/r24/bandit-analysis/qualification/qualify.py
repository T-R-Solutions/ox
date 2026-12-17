"""Native Bandit and preflight characterization over explicit disposable copies."""

import argparse
import gzip
import hashlib
import json
import stat
import subprocess
import tempfile
from collections import Counter
from pathlib import Path, PurePosixPath

PACKAGES = (
    'bandit', 'yaml', 'stevedore', 'rich', 'markdown_it', 'mdurl', 'pygments',
    'bandit-1.9.4.dist-info', 'pyyaml-6.0.3.dist-info', 'stevedore-5.10.0.dist-info',
    'rich-15.0.0.dist-info', 'markdown_it_py-4.3.0.dist-info',
    'mdurl-0.1.2.dist-info', 'pygments-2.21.0.dist-info',
)
POLICIES = ('scripts/config/native/bandit/bandit.yaml',
            'scripts/config/native/bandit/bandit.ini',
            'scripts/config/native/bandit/bandit-baseline.json')
MIXED = 'sdd/tasks/VARREDURA-20261204/r6/metadata-preservation/test_metadata_preservation.py'

CANDIDATE_PATH = 'sdd/tasks/VARREDURA-20261204/r24/bandit-analysis/allocator-candidate.json'
# Fixed precondition of this qualification, never recomputed from changed input.
CANDIDATE_SHA256 = '0fb02c37373d1c1362ca9f4bbbe2bb5355860572324044042f0181f3b07059b4'
EXPECTED_SITES = frozenset({
    ('sdd/tasks/VARREDURA-20261204/r10/r5-preservation/prepare_readonly.py', 236, 72, 78),
    ('sdd/tasks/VARREDURA-20261204/r10/r5-preservation/test_preservation.py', 39, 82, 88),
    ('sdd/tasks/VARREDURA-20261204/r6/gitleaks/prepare_readonly_corpus.py', 21, 72, 78),
    ('sdd/tasks/VARREDURA-20261204/r6/test-loader/check_loader_scanners.py', 43, 71, 77),
    ('sdd/tasks/VARREDURA-20261204/r6/wayland-helpers/prepare_readonly_helpers.py', 21, 70, 76),
    ('sdd/tasks/VARREDURA-20261204/r7/desktop-commands/prepare_readonly_oracle.py', 122, 71, 77),
    ('sdd/tasks/VARREDURA-20261204/r7/desktop-commands/test_desktop_commands.py', 124, 87, 93),
    ('sdd/tasks/VARREDURA-20261204/r7/desktop-commands/test_desktop_commands.py', 168, 79, 85),
    ('sdd/tasks/VARREDURA-20261204/r8/run-preservation/test_runs.py', 26, 83, 89),
    ('sdd/tasks/VARREDURA-20261204/r8/rustfmt/prepare_readonly.py', 248, 68, 74),
    ('sdd/tasks/VARREDURA-20261204/r8/rustfmt/test_rustfmt.py', 35, 82, 88),
    ('sdd/tasks/VARREDURA-20261204/r9/runtime-comparison/prepare_readonly.py', 123, 76, 82),
    ('sdd/tasks/VARREDURA-20261204/r9/runtime-comparison/test_comparison.py', 35, 82, 88),
})
EXPECTED_SOURCES = frozenset(site[0] for site in EXPECTED_SITES)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def regular(path):
    path = Path(path).absolute()
    for ancestor in reversed(path.parents):
        if not stat.S_ISDIR(ancestor.lstat().st_mode):
            raise ValueError('nonphysical ancestor')
    if not stat.S_ISREG(path.lstat().st_mode):
        raise ValueError('not a regular file')
    return path.read_bytes()


def write_json(path, value):
    with path.open('x', encoding='utf-8') as stream:
        json.dump(value, stream, indent=2, ensure_ascii=False)
        stream.write('\n')


def files(root):
    if not stat.S_ISDIR(root.lstat().st_mode):
        raise ValueError('nonphysical tree root')
    for entry in sorted(root.iterdir()):
        mode = entry.lstat().st_mode
        if stat.S_ISDIR(mode):
            if entry.name != '__pycache__':
                yield from files(entry)
        elif stat.S_ISREG(mode):
            if entry.suffix != '.pyc':
                yield entry
        else:
            raise ValueError('nonregular runtime or material entry')


def copy_file(source, target):
    data = regular(source)
    target.parent.mkdir(parents=True, exist_ok=True)
    with target.open('xb') as stream:
        stream.write(data)
    if regular(target) != data:
        raise ValueError('copy mismatch')
    return {'path': str(source), 'bytes': len(data), 'sha256': digest(data)}


def coordinate(issue, source):
    name = str(Path(issue['filename']).relative_to(source))
    return (name, issue['test_id'], issue['line_number'], issue['col_offset'],
            issue['end_col_offset'], issue['issue_severity'], issue['issue_confidence'],
            issue['test_name'], issue['issue_text'], issue['issue_cwe']['id'])



def candidate_source_names(candidate):
    """Validate the independently fixed envelope before source paths reach I/O."""
    if not isinstance(candidate, dict) or not isinstance(candidate.get('results'), list):
        raise ValueError('invalid candidate structure')
    results = candidate['results']
    if len(results) != len(EXPECTED_SITES):
        raise ValueError('unexpected candidate cardinality')
    sites = set()
    for issue in results:
        if not isinstance(issue, dict) or not isinstance(issue.get('filename'), str):
            raise ValueError('invalid candidate filename')
        filename = issue['filename']
        path = PurePosixPath(filename)
        if not filename.startswith('/project/') or '..' in path.parts:
            raise ValueError('candidate path outside the nominal envelope')
        relative = path.relative_to('/project')
        name = str(relative)
        if filename != '/project/' + name or name not in EXPECTED_SOURCES:
            raise ValueError('candidate path outside the nominal envelope')
        position = tuple(issue.get(key) for key in ('line_number', 'col_offset', 'end_col_offset'))
        if any(type(value) is not int for value in position):
            raise ValueError('invalid candidate coordinates')
        site = (name, *position)
        if site not in EXPECTED_SITES or site in sites:
            raise ValueError('unexpected or duplicate candidate coordinate')
        if (issue.get('test_id') != 'B108' or issue.get('test_name') != 'hardcoded_tmp_directory'
                or issue.get('issue_severity') != 'MEDIUM' or issue.get('issue_confidence') != 'MEDIUM'
                or issue.get('issue_text') != 'Probable insecure usage of temp file/directory.'
                or not isinstance(issue.get('issue_cwe'), dict)
                or type(issue['issue_cwe'].get('id')) is not int or issue['issue_cwe']['id'] != 377):
            raise ValueError('unexpected candidate classification')
        sites.add(site)
    if sites != EXPECTED_SITES:
        raise ValueError('candidate nominal sites differ')
    return sorted(EXPECTED_SOURCES)


def load_candidate(repo):
    data = regular(repo / CANDIDATE_PATH)
    if digest(data) != CANDIDATE_SHA256:
        raise ValueError('candidate bytes changed; review required')
    candidate = json.loads(data)
    candidate_source_names(candidate)
    return candidate


def copy_candidate_sources(repo, packet, source, candidate):
    names = candidate_source_names(candidate)
    selected_rows = []
    for name in names:
        original = regular(repo / name)
        if original != regular(packet / name):
            raise ValueError('candidate source drift')
        selected_rows.append(copy_file(repo / name, source / name))
    return names, selected_rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repo', type=Path, required=True)
    parser.add_argument('--packet', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    repo, packet, output = args.repo.absolute(), args.packet.absolute(), args.output.absolute()
    candidate = load_candidate(repo)
    output.mkdir()
    work = Path(tempfile.mkdtemp(prefix='ox-r24-bandit-native-'))
    runtime = work / 'runtime'
    runtime.mkdir()
    runtime_origin = repo / '.local/tasks/VARREDURA-20261204/recovery-r4/scanner-runtime/bandit'
    runtime_rows = []
    for package in PACKAGES:
        origin = runtime_origin / package
        for source_file in files(origin):
            target = runtime / source_file.relative_to(runtime_origin)
            row = copy_file(source_file, target)
            row['path'] = str(source_file.relative_to(runtime_origin))
            runtime_rows.append(row)
    write_json(output / 'runtime-inputs.json', runtime_rows)
    source = work / 'source'
    source.mkdir()
    names, selected_rows = copy_candidate_sources(repo, packet, source, candidate)
    for name in POLICIES:
        if regular(repo / name) != regular(packet / name):
            raise ValueError('policy drift')
        selected_rows.append(copy_file(repo / name, source / name))
    copy_file(repo / MIXED, source / MIXED)
    for name in ('scripts/lib/common.sh', 'scripts/lib/backends.sh', 'scripts/checks/run.sh'):
        selected_rows.append(copy_file(repo / name, source / name))
    write_json(output / 'material-inputs.json', selected_rows)
    before = {name: digest(regular(repo / name)) for name in names + list(POLICIES)
              + [MIXED, 'scripts/lib/common.sh', 'scripts/lib/backends.sh', 'scripts/checks/run.sh']}
    environment = {'PATH': '/usr/bin:/bin', 'LANG': 'C.UTF-8', 'LC_ALL': 'C.UTF-8',
                   'PYTHONDONTWRITEBYTECODE': '1', 'PYTHONPATH': str(runtime),
                   'HOME': str(work / 'home'), 'TMPDIR': str(work / 'tmp'),
                   'XDG_CACHE_HOME': str(work / 'cache')}
    for name in ('home', 'tmp', 'cache'):
        (work / name).mkdir()
    observations = []

    def run(label, command, expected=None):
        result = subprocess.run(command, cwd=work, env=environment, capture_output=True,
                                timeout=60, check=False)
        row = {'label': label, 'argv': command, 'cwd': str(work), 'exit': result.returncode,
               'stdout_sha256': digest(result.stdout), 'stderr_sha256': digest(result.stderr)}
        for stream, data in (('stdout', result.stdout), ('stderr', result.stderr)):
            target = output / f'{label}.{stream}'
            if len(data) > 1024 * 1024:
                target = target.with_suffix(target.suffix + '.gz')
                data = gzip.compress(data, mtime=0)
            with target.open('xb') as saved:
                saved.write(data)
            row[stream + '_artifact'] = target.name
        observations.append(row)
        if expected is not None and result.returncode != expected:
            raise AssertionError(f'{label}: exit {result.returncode}, expected {expected}')
        return result

    run('version', ['/usr/bin/python3', '-B', '-S', '-m', 'bandit', '--version'], 0)
    config = source / POLICIES[0]
    ini = source / POLICIES[1]
    original = json.loads(regular(source / POLICIES[2]))
    proposed = json.loads(regular(packet / 'proposed-bandit-baseline.json'))

    def projection(value, destination):
        value = json.loads(json.dumps(value))
        for issue in value['results']:
            issue['filename'] = str(source / Path(issue['filename']).relative_to('/project'))
            for nested in issue.get('candidates', []):
                nested['filename'] = str(source / Path(nested['filename']).relative_to('/project'))
        write_json(destination, value)
        return destination

    old_policy = projection(original, work / 'original-baseline.json')
    new_policy = projection(proposed, work / 'proposed-baseline.json')

    def scan(label, targets, baseline):
        command = ['/usr/bin/python3', '-B', '-S', '-m', 'bandit', '--quiet', '--configfile',
                   str(config), '--ini', str(ini), '--ignore-nosec', '--baseline', str(baseline),
                   '-f', 'json', *map(str, targets)]
        result = run(label, command)
        report = json.loads(result.stdout)
        if report['errors'] or result.returncode != (1 if report['results'] else 0):
            raise AssertionError('invalid native report or exit')
        return report

    targets = [source / name for name in names]
    previous = scan('original-baseline', targets, old_policy)
    revised = scan('proposed-baseline', targets, new_policy)
    old_counts = Counter(coordinate(issue, source) for issue in previous['results'])
    new_counts = Counter(coordinate(issue, source) for issue in revised['results'])
    expected = Counter(coordinate({**issue, 'filename': str(source / Path(issue['filename']).relative_to('/project'))}, source)
                       for issue in candidate['results'])
    if old_counts - new_counts != expected or new_counts - old_counts:
        raise AssertionError('candidate removes unexpected coordinates')
    changed = source / names[0]
    saved = regular(changed)
    added = b'\nimport tempfile\nNEW_UNREVIEWED = tempfile.mkdtemp(dir="/tmp")\n'
    changed.write_bytes(saved + added)
    mutated_original = scan('new-call-original-baseline', [changed], old_policy)
    mutated_proposed = scan('new-call-proposed-baseline', [changed], new_policy)
    added_line = len(saved.splitlines()) + 3
    if not any(issue['test_id'] == 'B108' and issue['line_number'] == added_line
               for issue in mutated_original['results']):
        raise AssertionError('new same-class B108 not detected before proposed baseline')
    if any(issue['test_id'] == 'B108' for issue in mutated_proposed['results']):
        raise AssertionError('native class baseline unexpectedly distinguishes new call')
    changed.write_bytes(saved)
    other = source / 'synthetic-homonym' / changed.name
    other.parent.mkdir()
    other.write_bytes(added)
    homonym = scan('homonym', [other], new_policy)
    if not any(issue['test_id'] == 'B108' for issue in homonym['results']):
        raise AssertionError('different path incorrectly suppressed')
    mixed_old = scan('mixed-original', [source / MIXED], old_policy)
    mixed_new = scan('mixed-proposed', [source / MIXED], new_policy)
    if Counter(coordinate(i, source) for i in mixed_old['results']) != Counter(coordinate(i, source) for i in mixed_new['results']):
        raise AssertionError('mixed class changed')
    if sum(i['test_id'] == 'B108' for i in mixed_new['results']) != 4:
        raise AssertionError('mixed B108 count differs')

    # Exercise actual preflight. Only its continuation is replaced with an exit
    # sentinel; all pin checks, fail_check, hashing and NUL capture remain real.
    fail_line = next(line for line in regular(source / 'scripts/checks/run.sh').decode().splitlines()
                     if line.startswith('fail_check() '))
    if fail_line != 'fail_check() { REASON_CODE=$1; shift; REASON=$*; exit 1; }':
        raise ValueError('fail_check source contract changed')
    bindings = json.loads(regular(packet / 'static-bindings.json'))
    registry = {'reviews': {'static': {'sources': {}, 'policy_files': {}}}}
    for name in names:
        expected_sha = bindings['reviews']['static']['sources'].get(name, bindings['proposed_source_pins'].get(name))
        if expected_sha != digest(regular(source / name)):
            raise ValueError('source pin differs')
        registry['reviews']['static']['sources'][name] = expected_sha
    baseline_rel = POLICIES[2]
    registry['reviews']['static']['policy_files'][baseline_rel] = digest(regular(source / baseline_rel))
    catalog = source / 'scripts/config/automation.json'
    write_json(catalog, registry)
    shell = '''source "$1/scripts/lib/common.sh"
source "$1/scripts/lib/backends.sh"
ROOT=$1
CONFIG='' RULE=''
''' + fail_line + '''
trap 'rc=$?; printf "%s|%s|%s\\n" "$rc" "${REASON_CODE:-}" "${REASON:-}" >&2' EXIT
native_command() { printf 'PREFLIGHT_PASSED\\n'; exit 73; }
run_toolbox bandit "$1" "$2" /unused /unused
'''

    def guard(label, expected_exit, expected_reason=''):
        result = run(label, ['/bin/bash', '-c', shell, '_', str(source), str(work / 'out')], expected_exit)
        if expected_reason and expected_reason.encode() not in result.stderr:
            raise AssertionError('guard reason missing')
        if expected_exit != 73 and b'PREFLIGHT_PASSED' in result.stdout:
            raise AssertionError('guard reached continuation after drift')
        return result

    guard('guard-current', 73)
    changed.write_bytes(saved + added)
    guard('guard-new-call', 1, 'INPUT_INVALID')
    changed.write_bytes(saved + b'\n# altered source\n')
    guard('guard-comment-drift', 1, 'INPUT_INVALID')
    changed.write_bytes(saved)
    policy_saved = regular(source / baseline_rel)
    (source / baseline_rel).write_bytes(policy_saved + b'\n')
    guard('guard-baseline-drift', 1, 'INPUT_INVALID')
    (source / baseline_rel).write_bytes(policy_saved)
    changed.rename(changed.with_suffix('.saved'))
    guard('guard-source-absent', 73)
    changed.with_suffix('.saved').rename(changed)
    (source / baseline_rel).rename((source / baseline_rel).with_suffix('.saved'))
    guard('guard-policy-absent', 1, 'POLICY_INVALID')
    (source / baseline_rel).with_suffix('.saved').rename(source / baseline_rel)

    # Scan bytes only for newly retained Python within the positively scoped r24.
    r24 = repo / 'sdd/tasks/VARREDURA-20261204/r24'
    new_root = work / 'r24-python'
    new_rows, new_targets = [], []
    for origin in files(r24):
        if origin.suffix == '.py':
            relative = origin.relative_to(repo)
            target = new_root / relative
            new_rows.append(copy_file(origin, target))
            new_targets.append(target)
    write_json(output / 'new-python-inputs.json', new_rows)
    new_report = scan('new-r24-python', new_targets, old_policy)
    after = {name: digest(regular(repo / name)) for name in before}
    if before != after:
        raise ValueError('repository input drift')
    summary = {'work': str(work), 'runtime': str(runtime), 'runtime_files': len(runtime_rows),
               'environment': environment, 'inputs_before': before, 'inputs_after': after,
               'inputs_unchanged': True, 'observations': observations,
               'original_findings': len(previous['results']), 'proposed_findings': len(revised['results']),
               'removed_coordinates': [list(key) for key in sorted(expected)],
               'mixed_B108_conserved': 4, 'new_python_files': len(new_rows),
               'new_python_findings': len(new_report['results']),
               'new_python_rules': dict(Counter(i['test_id'] for i in new_report['results'])),
               'limits': ['Absolute source paths and baseline filename fields projected to disposable source root.',
                          'Native Bandit class matching suppresses a newly added same-class call; real preflight rejects source drift before continuation.',
                          'Preflight continuation uses native_command sentinel; no Toolbox, snapshot, or integrated adapter execution.',
                          'Missing reviewed source is tolerated by preflight; missing policy blocks. No policy change or promotion.',
                          'New-r24 scan covers only Python selected during this execution; later retained files require a new observation.']}
    write_json(output / 'execution.json', summary)
    print(json.dumps({'work': str(work), 'runtime': str(runtime), 'original': len(previous['results']),
                      'proposed': len(revised['results']), 'removed': len(expected),
                      'new_python': len(new_rows), 'new_findings': len(new_report['results'])}))


if __name__ == '__main__':
    main()
