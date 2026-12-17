"""Exact init/report AST projections and private byte streams; no legacy main."""

import argparse
import ast
import contextlib
import importlib.machinery
import importlib.util
import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parents[2] / 'FECHAMENTO-F0-20261201/runner_backend.py'
PAYLOAD = b'{"data":[{"files":[],"totals":{"lines":{"covered":7}}}]}\n'


def load(path):
    loader = importlib.machinery.SourceFileLoader('isolated_outputs', str(path))
    module = importlib.util.module_from_spec(importlib.util.spec_from_loader(loader.name, loader))
    with mock.patch.object(sys, 'dont_write_bytecode', True):
        loader.exec_module(module)
    return module


def project(source, root, module):
    tree = ast.parse(source.read_text())
    main = next(node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == 'main')
    branch = main.body[1]
    init = branch.body
    while ast.literal_eval(branch.test.comparators[0]) != 'coverage':
        branch = branch.orelse[0]
    report = branch.body[-1].value.args[0]
    text = 'def init():\n' + '\n'.join('    ' + line for statement in init for line in ast.unparse(statement).splitlines())
    text += '\n\ndef report():\n    return ' + ast.unparse(report) + '\n'
    path = root / 'projection.py'
    path.write_text(text)
    projected = load(path)
    projected.__dict__.update({name: value for name, value in vars(module).items() if not name.startswith('__')})
    return projected


@contextlib.contextmanager
def fixture(code=0, error=False, invalid=False):
    module = load(SOURCE)
    with tempfile.TemporaryDirectory(prefix='ox-final-outputs-') as directory:
        root = Path(directory)
        out = root / 'outputs'
        app = root / 'application'
        out.mkdir()
        app.mkdir()
        module.ROOT, module.OUT, module.APP = root, out, app
        module.ENV = {'CARGO_HOME': str(root / 'cargo'), 'RUSTFLAGS': 'controlled'}
        module.platform = SimpleNamespace(platform=lambda: 'controlled Linux', machine=lambda: 'controlled architecture')
        projection = project(SOURCE, root, module)
        state = SimpleNamespace(root=root, out=out, module=module, projection=projection, calls=[], snapshots=[])
        original_read = Path.read_text

        def read(path, *args, **kwargs):
            return 'model name : controlled CPU\n' if path == Path('/proc/cpuinfo') else original_read(path, *args, **kwargs)

        def snapshot(name):
            state.snapshots.append((name, os.path.lexists(out / 'environment.json')))

        def child(command, **kwargs):
            state.calls.append((command, kwargs))
            raw = b'not json\x00\xff' if invalid else PAYLOAD
            if '--output-path' in command:
                Path(command[command.index('--output-path') + 1]).write_bytes(raw)
            else:
                kwargs['stdout'].write(raw)
            if kwargs['stderr'] != subprocess.STDOUT:
                kwargs['stderr'].write(b'diagnostics\x00\xfe\n')
            if error:
                raise OSError('controlled child exception')
            return SimpleNamespace(returncode=code)

        projection.snapshot = snapshot
        with mock.patch.object(Path, 'read_text', read), mock.patch.object(subprocess, 'run', side_effect=child), contextlib.redirect_stdout(io.StringIO()):
            yield state


def collide(path, kind, root):
    if kind == 'file':
        path.write_bytes(b'kept\x00\xff')
    elif kind == 'directory':
        path.mkdir()
    else:
        target = root / 'private-target'
        if kind == 'live-link':
            target.write_bytes(b'external kept\x00\xfe')
        path.symlink_to(target)


class FinalOutputTests(unittest.TestCase):
    def test_init_existing_environment_all_kinds_blocks_snapshot_and_children(self):
        for kind in ('file', 'directory', 'live-link', 'dangling-link'):
            with self.subTest(kind=kind), fixture() as state:
                path = state.out / 'environment.json'
                collide(path, kind, state.root)
                original = os.readlink(path) if path.is_symlink() else path.read_bytes() if path.is_file() else None
                with self.assertRaises(FileExistsError):
                    state.projection.init()
                self.assertEqual(state.snapshots, [])
                self.assertEqual(state.calls, [])
                self.assertEqual(os.readlink(path) if path.is_symlink() else path.read_bytes() if path.is_file() else None, original)
                self.assertEqual(set(state.out.iterdir()), {path})

    def test_init_reservation_race_preserves_competing_bytes_before_snapshot(self):
        with fixture() as state:
            target = state.out / 'environment.json'
            opener = Path.open

            def race(path, mode='r', *args, **kwargs):
                if path == target and mode.startswith(('x', 'w')):
                    with opener(path, 'xb') as stream:
                        stream.write(b'concurrent\x00\xff')
                return opener(path, mode, *args, **kwargs)

            with mock.patch.object(Path, 'open', race), self.assertRaises(FileExistsError):
                state.projection.init()
            self.assertEqual(state.calls, [])
            self.assertEqual(state.snapshots, [])
            self.assertEqual(target.read_bytes(), b'concurrent\x00\xff')

    def test_init_fields_original_bytes_nonzero_and_repeat(self):
        for code in (0, 7):
            with self.subTest(code=code), fixture(code=code) as state:
                if code:
                    with self.assertRaises(SystemExit) as failure:
                        state.projection.init()
                    self.assertEqual(failure.exception.code, code)
                else:
                    state.projection.init()
                self.assertEqual(state.snapshots, [('sources-before', True)])
                record = json.loads((state.out / 'environment.json').read_bytes())
                self.assertEqual(set(record), {'platform', 'machine', 'cpu_model', 'environment', 'build_profile', 'fixture_scope'})
                self.assertEqual(record['cpu_model'], 'model name : controlled CPU')
                self.assertEqual(record['platform'], 'controlled Linux')
                self.assertEqual(record['machine'], 'controlled architecture')
                self.assertEqual(record['build_profile'], 'dev; debug=0; tiny-skia opt-level=3 (application/Cargo.toml)')
                self.assertEqual(record['fixture_scope'], 'controlled local Linux direct children; no GUI')
                self.assertEqual((state.out / 'environment.json').read_text(), json.dumps(record, indent=2) + '\n')
                self.assertEqual(set(record['environment']), {'CARGO_HOME', 'CARGO_TARGET_DIR', 'RUSTFLAGS', 'RUSTDOCFLAGS', 'CARGO_BUILD_JOBS', 'CARGO_INCREMENTAL'})
                self.assertEqual([call[0] for call in state.calls], [['rustc', '-Vv']] if code else [['rustc', '-Vv'], ['cargo', '-V']])
                self.assertEqual(json.loads((state.out / 'toolchain.json').read_bytes())['exit'], code)
                before = {path.name: path.read_bytes() for path in state.out.iterdir()}
                with self.assertRaises(FileExistsError):
                    state.projection.init()
                self.assertEqual({path.name: path.read_bytes() for path in state.out.iterdir()}, before)

    def test_init_snapshot_or_child_exception_keeps_own_reservations(self):
        with fixture() as state:
            state.projection.snapshot = mock.Mock(side_effect=OSError('snapshot failed'))
            with self.assertRaises(OSError):
                state.projection.init()
            self.assertEqual((state.out / 'environment.json').read_bytes(), b'')
            self.assertEqual(state.calls, [])
        with fixture(error=True) as state:
            with self.assertRaises(OSError):
                state.projection.init()
            self.assertTrue(json.loads((state.out / 'environment.json').read_bytes()))
            self.assertEqual((state.out / 'toolchain.log').read_bytes(), PAYLOAD)
            self.assertEqual((state.out / 'toolchain.json').read_bytes(), b'')

    def test_report_every_destination_and_kind_blocks_child(self):
        for name in ('coverage-report.log', 'coverage-report.json', 'coverage.json'):
            for kind in ('file', 'directory', 'live-link', 'dangling-link'):
                with self.subTest(name=name, kind=kind), fixture() as state:
                    path = state.out / name
                    collide(path, kind, state.root)
                    with self.assertRaises(FileExistsError):
                        state.projection.report()
                    self.assertEqual(state.calls, [])
                    self.assertEqual(set(state.out.iterdir()), {path})
                    if kind == 'file':
                        self.assertEqual(path.read_bytes(), b'kept\x00\xff')
                    if kind == 'live-link':
                        self.assertEqual(path.read_bytes(), b'external kept\x00\xfe')

    def test_report_race_each_destination_before_child(self):
        names = ('coverage-report.log', 'coverage-report.json', 'coverage.json')
        for index, name in enumerate(names):
            with self.subTest(name=name), fixture() as state:
                target = state.out / name
                opener = Path.open

                def race(path, mode='r', *args, target=target, opener=opener, **kwargs):
                    if path == target and mode.startswith(('x', 'w')):
                        with opener(path, 'xb') as stream:
                            stream.write(b'concurrent report\x00\xff')
                    return opener(path, mode, *args, **kwargs)

                with mock.patch.object(Path, 'open', race), self.assertRaises(FileExistsError):
                    state.projection.report()
                self.assertEqual(state.calls, [])
                self.assertEqual(target.read_bytes(), b'concurrent report\x00\xff')
                for earlier in names[:index]:
                    self.assertEqual((state.out / earlier).read_bytes(), b'')

    def test_report_payload_fields_exit_streams_and_repeat(self):
        for code in (0, 7):
            with self.subTest(code=code), fixture(code=code) as state:
                self.assertEqual(state.projection.report(), code)
                command, kwargs = state.calls[0]
                self.assertEqual(command, ['cargo', 'llvm-cov', 'report', '--locked', '--offline', '--json', '--skip-functions'])
                self.assertEqual((state.out / 'coverage.json').read_bytes(), PAYLOAD)
                self.assertEqual(json.loads((state.out / 'coverage.json').read_bytes())['data'][0]['totals']['lines']['covered'], 7)
                self.assertEqual((state.out / 'coverage-report.log').read_bytes(), b'diagnostics\x00\xfe\n')
                record = json.loads((state.out / 'coverage-report.json').read_bytes())
                self.assertEqual(set(record), {'command', 'cwd', 'exit', 'elapsed_seconds'})
                self.assertEqual(record['exit'], code)
                self.assertIs(kwargs['env'], state.module.ENV)
                self.assertEqual(kwargs['cwd'], state.module.APP)
                with self.assertRaises(FileExistsError):
                    state.projection.report()
                self.assertEqual(len(state.calls), 1)

    def test_report_exception_or_invalid_json_keeps_raw_bytes(self):
        with fixture(error=True) as state:
            with self.assertRaises(OSError):
                state.projection.report()
            self.assertEqual((state.out / 'coverage.json').read_bytes(), PAYLOAD)
            self.assertEqual((state.out / 'coverage-report.json').read_bytes(), b'')
        with fixture(invalid=True) as state:
            self.assertEqual(state.projection.report(), 0)
            self.assertEqual((state.out / 'coverage.json').read_bytes(), b'not json\x00\xff')
            with self.assertRaises((UnicodeDecodeError, json.JSONDecodeError)):
                json.loads((state.out / 'coverage.json').read_bytes())['data'][0]


if __name__ == '__main__':
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument('--preimage', type=Path)
    options, remaining = parser.parse_known_args()
    if options.preimage:
        SOURCE = options.preimage
    unittest.main(argv=[__file__, *remaining])
