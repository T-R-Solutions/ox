"""Capture only explicit focal commands with three exclusive output reservations."""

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


def capture(name, argv, env=None):
    if not re.fullmatch('[a-z0-9-]+', name):
        raise ValueError('Invalid observation name')
    for directory in [*reversed(HERE.parents), HERE]:
        if not stat.S_ISDIR(directory.lstat().st_mode):
            raise ValueError('Non-directory observation ancestor')
    paths = [HERE / (name + suffix) for suffix in ('.stdout', '.stderr', '.json')]
    for path in paths:
        if os.path.lexists(path):
            raise FileExistsError(path)
    with ExitStack() as stack:
        stdout, stderr, receipt = [stack.enter_context(path.open('xb')) for path in paths]
        result = subprocess.run(argv, cwd=ROOT, env=env, stdout=stdout, stderr=stderr, check=False)
        receipt.write((json.dumps({'argv': argv, 'exit': result.returncode}, indent=2) + '\n').encode())
    print(name, result.returncode, flush=True)
    return result.returncode


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--label', required=True)
    parser.add_argument('--scanners', action='store_true')
    options = parser.parse_args()
    names = ('method.py', 'controller.py', 'prepare.py', 'test_contract.py', 'checks.py')
    files = [str(HERE / name) for name in names]
    files.append(str(ROOT / 'sdd/tasks/FECHAMENTO-F0-20261201/runner_backend.py'))
    if not options.scanners:
        capture(options.label + '-tests', [sys.executable, '-B', str(HERE / 'test_contract.py'), '-v'])
        capture(options.label + '-preimage', [sys.executable, '-B', str(HERE / 'test_contract.py'), '--preimage', '-v'])
        capture(options.label + '-ruff', [str(RUNTIME / 'ruff'), 'check', '--config', 'scripts/config/native/ruff/ruff.toml', '--ignore-noqa', '--no-fix', '--no-cache', '--output-format', 'json', *files])
        return
    tools = json.loads((ROOT / 'sdd/tasks/VARREDURA-20261204/r9/validation/tools.json').read_bytes())
    capture(options.label + '-bandit', ['/usr/bin/python3', '-B', '-m', 'bandit', '--quiet', '--configfile', 'scripts/config/native/bandit/bandit.yaml', '--ini', 'scripts/config/native/bandit/bandit.ini', '--ignore-nosec', '-f', 'json', *files], dict(os.environ, **tools['bandit']['env']))
    capture(options.label + '-opengrep', [str(RUNTIME / 'opengrep'), '--config', 'scripts/rules/opengrep/ox.yml', '--config', 'scripts/rules/opengrep/rust.yml', '--disable-version-check', '--no-git-ignore', '--json', *files], dict(os.environ, **tools['opengrep']['env']))


if __name__ == '__main__':
    main()
