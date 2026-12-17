"""Private runner evidence fixtures and exact coverage-prefix AST projection."""

import argparse
import contextlib
import importlib.machinery
import importlib.util
import io
import json
import os
import stat
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

HERE = Path(__file__).resolve().parent
TASKS = HERE.parents[2]
SOURCES = {name: TASKS / 'FECHAMENTO-F0-20261201' / f'runner_{name}.py' for name in ('backend', 'client')}

def load(path):
    loader = importlib.machinery.SourceFileLoader('runner_fixture', str(path))
    module = importlib.util.module_from_spec(importlib.util.spec_from_loader(loader.name, loader))
    with mock.patch.object(sys, 'dont_write_bytecode', True):
        loader.exec_module(module)
    return module
TOOLCHAIN_TESTS = load(HERE.parent / 'toolchain-commands/test_toolchain.py')

def contents(root):
    result = {}
    pending = [root]
    while pending:
        for path in pending.pop().iterdir():
            info = path.lstat()
            relative = str(path.relative_to(root))
            if stat.S_ISLNK(info.st_mode):
                result[relative] = ('link', os.readlink(path))
            elif stat.S_ISDIR(info.st_mode):
                result[relative] = 'directory'
                pending.append(path)
            else:
                result[relative] = path.read_bytes()
    return result

@contextlib.contextmanager
def fixture(kind='backend', separate=False, code=0, error=False):
    module = load(SOURCES[kind])
    with tempfile.TemporaryDirectory(prefix='ox-runner-evidence-') as directory:
        root = Path(directory)
        app = root / 'application'
        out = root / 'evidence'
        app.mkdir()
        out.mkdir()
        module.APP = app
        module.OUT = out
        module.ENV = {'CARGO_HOME': str(root / 'cargo-home'), 'PATH': 'unbound'}
        destination = root / 'report.json' if separate else None
        paths = [out / 'sample.log', out / 'sample.json'] + ([destination] if separate else [])
        state = SimpleNamespace(root=root, app=app, out=out, paths=paths, module=module, calls=[], during=[], destination=destination)

        def child(command, **kwargs):
            state.calls.append((command, kwargs))
            state.during.append([path.exists() for path in paths])
            kwargs['stdout'].write(b'stdout\x00\xff\n')
            if kwargs['stderr'] == subprocess.STDOUT:
                kwargs['stdout'].write(b'stderr\x00\xfe\n')
            else:
                kwargs['stderr'].write(b'stderr\x00\xfe\n')
            if error:
                raise OSError('controlled child exception')
            return SimpleNamespace(returncode=code)

        def call(override=None):
            if kind == 'backend':
                return module.run('sample', ['controlled', '--argument'], destination if override is None else override)
            return module.run('sample', ['controlled', '--argument'], app)
        state.call = call
        with mock.patch.object(subprocess, 'run', side_effect=child), contextlib.redirect_stdout(io.StringIO()):
            yield state

def collide(path, kind, root):
    if kind == 'file':
        path.write_bytes(b'retained evidence\x00\xff')
    elif kind == 'directory':
        path.mkdir()
    else:
        target = root / 'retained-target'
        if kind == 'live-link':
            target.write_bytes(b'retained target\x00\xfe')
        path.symlink_to(target)

class RunnerPreservationTests(unittest.TestCase):

    def test_each_existing_output_kind_prevents_child_and_new_outputs(self):
        for kind, separate in (('backend', False), ('backend', True), ('client', False)):
            for index in range(3 if separate else 2):
                for entry_kind in ('file', 'directory', 'live-link', 'dangling-link'):
                    with self.subTest(kind=kind, separate=separate, index=index, type=entry_kind), fixture(kind, separate) as state:
                        collide(state.paths[index], entry_kind, state.root)
                        before = contents(state.root)
                        with self.assertRaises(FileExistsError):
                            state.call()
                        self.assertEqual(state.calls, [])
                        self.assertEqual(contents(state.root), before)

    def test_creation_race_at_every_output_keeps_competing_bytes_without_child(self):
        for kind, separate in (('backend', False), ('backend', True), ('client', False)):
            for index in range(3 if separate else 2):
                with self.subTest(kind=kind, separate=separate, index=index), fixture(kind, separate) as state:
                    selected = state.paths[index]
                    original_open = Path.open

                    def race(path, mode='r', *args, target=selected, opener=original_open, **kwargs):
                        if path == target and mode.startswith(('x', 'w')):
                            with opener(path, 'xb') as output:
                                output.write(b'concurrent evidence\x00\xff')
                        return opener(path, mode, *args, **kwargs)
                    with mock.patch.object(Path, 'open', race), self.assertRaises(FileExistsError):
                        state.call()
                    self.assertEqual(state.calls, [])
                    self.assertEqual(selected.read_bytes(), b'concurrent evidence\x00\xff')
                    for earlier in state.paths[:index]:
                        self.assertEqual(earlier.read_bytes(), b'')

    def test_positive_failed_exit_fields_streams_and_repeat(self):
        for kind, separate in (('backend', False), ('backend', True), ('client', False)):
            for code in (0, 7):
                with self.subTest(kind=kind, separate=separate, code=code), fixture(kind, separate, code) as state:
                    self.assertEqual(state.call(), code)
                    self.assertEqual(state.during, [[True] * len(state.paths)])
                    record = json.loads(state.paths[1].read_bytes())
                    self.assertEqual(set(record), {'command', 'cwd', 'exit', 'elapsed_seconds'})
                    self.assertEqual(record['exit'], code)
                    self.assertEqual(record['cwd'], str(state.app))
                    self.assertEqual(record['command'], ['controlled', '--argument'])
                    self.assertGreaterEqual(record['elapsed_seconds'], 0)
                    kwargs = state.calls[0][1]
                    self.assertFalse(kwargs['check'])
                    self.assertIs(kwargs['env'], state.module.ENV)
                    self.assertEqual(kwargs['cwd'], state.app)
                    if separate:
                        self.assertEqual(state.paths[0].read_bytes(), b'stderr\x00\xfe\n')
                        self.assertEqual(state.destination.read_bytes(), b'stdout\x00\xff\n')
                    else:
                        self.assertEqual(state.paths[0].read_bytes(), b'stdout\x00\xff\nstderr\x00\xfe\n')
                    before = contents(state.root)
                    with self.assertRaises(FileExistsError):
                        state.call()
                    self.assertEqual(len(state.calls), 1)
                    self.assertEqual(contents(state.root), before)

    def test_child_exception_keeps_raw_and_empty_reserved_receipt(self):
        for kind, separate in (('backend', False), ('backend', True), ('client', False)):
            with self.subTest(kind=kind, separate=separate), fixture(kind, separate, error=True) as state:
                with self.assertRaises(OSError):
                    state.call()
                self.assertEqual(state.paths[1].read_bytes(), b'')
                self.assertTrue(state.paths[0].read_bytes())
                self.assertTrue(all((kwargs['stdout'].closed for _, kwargs in state.calls)))

    def test_backend_lexical_aliases_reject_before_any_reservation(self):
        with fixture('backend') as state:
            for target in (state.paths[0], state.paths[1], state.out / 'alias/../sample.log', Path(os.path.relpath(state.paths[1]))):
                with self.subTest(target=str(target)), self.assertRaises(ValueError):
                    state.call(target)
                self.assertEqual(state.calls, [])
                self.assertFalse(any(path.exists() for path in state.paths))

    def test_coverage_existing_receipt_all_types_blocks_query_and_env_change_with_fresh_target(self):
        for entry_kind in ('file', 'directory', 'live-link', 'dangling-link'):
            with self.subTest(type=entry_kind), TOOLCHAIN_TESTS.fixture('backend') as state:
                path = state.out / 'coverage-environment-retry.json'
                collide(path, entry_kind, state.root)
                before = contents(state.root)
                environment = dict(state.environment)
                with self.assertRaises(FileExistsError):
                    state.entry()
                self.assertEqual(state.calls, [])
                self.assertEqual(state.environment, environment)
                self.assertEqual(contents(state.root), before)

    def test_coverage_reservation_race_keeps_competitor_without_query(self):
        with TOOLCHAIN_TESTS.fixture('backend') as state:
            target = state.out / 'coverage-environment-retry.json'
            original_open = Path.open

            def race(path, mode='r', *args, **kwargs):
                if path == target and mode.startswith(('x', 'w')):
                    with original_open(path, 'xb') as out:
                        out.write(b'concurrent environment')
                return original_open(path, mode, *args, **kwargs)
            before = dict(state.environment)
            with mock.patch.object(Path, 'open', race), self.assertRaises(FileExistsError):
                state.entry()
            self.assertEqual(state.calls, [])
            self.assertEqual(state.environment, before)
            self.assertEqual(target.read_bytes(), b'concurrent environment')

    def test_coverage_positive_query_exception_fields_and_repeat(self):
        with TOOLCHAIN_TESTS.fixture('backend') as state:
            state.entry()
            target = state.out / 'coverage-environment-retry.json'
            record = json.loads(target.read_bytes())
            self.assertEqual(set(record), {'CARGO_HOME', 'CARGO_TARGET_DIR', 'CARGO_LLVM_COV_TARGET_DIR', 'LLVM_COV', 'LLVM_PROFDATA'})
            self.assertEqual(len(state.calls), 1)
            before = target.read_bytes()
            with self.assertRaises(FileExistsError):
                state.entry()
            self.assertEqual(len(state.calls), 1)
            self.assertEqual(target.read_bytes(), before)
        with TOOLCHAIN_TESTS.fixture('backend') as state:
            with mock.patch.object(subprocess, 'check_output', side_effect=OSError('controlled query')), self.assertRaises(OSError):
                state.entry()
            self.assertEqual((state.out / 'coverage-environment-retry.json').read_bytes(), b'')
if __name__ == '__main__':
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument('--preimages', type=Path)
    options, remaining = parser.parse_known_args()
    if options.preimages:
        SOURCES = {name: options.preimages / f'runner_{name}.py.txt' for name in SOURCES}
    TOOLCHAIN_TESTS.SOURCES = SOURCES
    unittest.main(argv=[__file__, *remaining])
