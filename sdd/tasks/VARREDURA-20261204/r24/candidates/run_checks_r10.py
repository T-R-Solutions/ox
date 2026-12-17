"""Capture explicit local checks for the fixed init projection transport."""

import argparse
import json
import os
import re
import stat
import subprocess
import sys
from contextlib import ExitStack
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
RUNTIME = ROOT / '.local/tasks/VARREDURA-20261204/recovery-r4/scanner-runtime'


def capture(name, command, env=None):
    if type(name) is not str or not re.fullmatch('[a-z0-9-]+', name):
        raise ValueError('Invalid observation name')
    for directory in [*reversed(HERE.parents), HERE]:
        if not stat.S_ISDIR(directory.lstat().st_mode):
            raise ValueError(f'Output ancestor is not a regular directory: {directory}')
    paths = [HERE / (name + suffix) for suffix in ('.stdout', '.stderr', '.json')]
    for path in paths:
        if os.path.lexists(path):
            raise FileExistsError(path)
    with ExitStack() as stack:
        stdout, stderr, receipt = [stack.enter_context(path.open('xb')) for path in paths]
        result = subprocess.run(command, cwd=ROOT, env=env, stdout=stdout, stderr=stderr, check=False)
        receipt.write((json.dumps({'argv': command, 'exit': result.returncode}, indent=2) + '\n').encode())
    print(name, result.returncode, flush=True)
    print((HERE / (name + '.stdout')).read_text(), flush=True)
    print((HERE / (name + '.stderr')).read_text(), flush=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--attempt', required=True)
    parser.add_argument('--scanners', action='store_true')
    parser.add_argument('--tests-only', action='store_true')
    options = parser.parse_args()
    if not re.fullmatch('[a-z0-9-]+', options.attempt):
        raise ValueError('Use a plain attempt name')
    prefix = options.attempt
    methods = [str(HERE / name) for name in (
        'readonly_method.py', 'memory_adapter.py', 'test_init.py', 'run_checks.py',
        'prepare_readonly.py',
        'test_capture.py',
    )]
    if not options.scanners:
        capture(prefix + '-current', [sys.executable, '-B', str(HERE / 'test_init.py'), '-v'])
        capture(prefix + '-regression', [sys.executable, '-B', str(HERE / 'test_init.py'), '--regression'])
        capture(prefix + '-preimage', [sys.executable, '-B', str(HERE / 'test_init.py'), '--preimage', '-v'])
        if options.tests_only:
            return
        capture(prefix + '-ruff', [str(RUNTIME / 'ruff'), 'check', '--config', 'scripts/config/native/ruff/ruff.toml', '--ignore-noqa', '--no-fix', '--no-cache', '--output-format', 'json', *methods])
        return
    tools = json.loads((ROOT / 'sdd/tasks/VARREDURA-20261204/r9/validation/tools.json').read_bytes())
    env = dict(os.environ, **tools['bandit']['env'])
    capture(prefix + '-bandit', ['/usr/bin/python3', '-B', '-m', 'bandit', '--quiet', '--configfile', 'scripts/config/native/bandit/bandit.yaml', '--ini', 'scripts/config/native/bandit/bandit.ini', '--ignore-nosec', '-f', 'json', *methods], env)
    env = dict(os.environ, **tools['opengrep']['env'])
    capture(prefix + '-opengrep', [str(RUNTIME / 'opengrep'), '--config', 'scripts/rules/opengrep/ox.yml', '--config', 'scripts/rules/opengrep/rust.yml', '--disable-version-check', '--no-git-ignore', '--json', *methods], env)


if __name__ == '__main__':
    main()
