"""Selected AST only, private files, and simulated direct child streams."""

import argparse
import ast
import contextlib
import hashlib
import importlib.machinery
import importlib.util
import io
import json
import os
import platform
import subprocess
import tempfile
import time
import types
import unittest
from pathlib import Path
from unittest import mock

from memory_adapter import observe
from readonly_method import bind
from readonly_method import load as load_init

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parents[2] / 'FECHAMENTO-F0-20261201/runner_backend.py'
REGRESSION = HERE.parents[1] / 'r8/runner-final-outputs/test_final_outputs.py'
RAW = (b'toolchain\x00\xff\n', b'cargo-version\x00\xfe\n')


def namespace():
    return dict(
        Path=Path, json=json, os=os, subprocess=types.SimpleNamespace(
            STDOUT=subprocess.STDOUT,
        ), time=time, platform=platform,
        ExitStack=contextlib.ExitStack, contextmanager=contextlib.contextmanager,
    )


@contextlib.contextmanager
def fixture(outcomes):
    with tempfile.TemporaryDirectory(prefix='ox-init-propagation-') as directory:
        root = Path(directory)
        out = root / 'outputs'
        out.mkdir()
        ns = namespace()
        ns.update(OUT=out, APP=root / 'application', ENV={'RUSTFLAGS': 'controlled'})
        ns['platform'] = types.SimpleNamespace(
            platform=lambda: 'controlled Linux', machine=lambda: 'controlled machine',
        )
        state = types.SimpleNamespace(
            ns=ns, calls=[], streams=[], snapshot_events=[], out=out,
            snapshot_bytes=b'{"controlled/source.rs":"snapshot-digest"}\n',
        )

        def snapshot(name):
            state.snapshot_events.append((name, (out / 'environment.json').exists()))
            with (out / (name + '.json')).open('xb') as stream:
                stream.write(state.snapshot_bytes)

        def child(command, **kwargs):
            index = len(state.calls)
            state.calls.append((command, kwargs))
            state.streams.append(kwargs['stdout'])
            kwargs['stdout'].write(RAW[index])
            result = outcomes[index]
            if isinstance(result, BaseException):
                raise result
            return types.SimpleNamespace(returncode=result)

        ns['snapshot'] = snapshot
        ns['subprocess'].run = child
        ns = bind(SOURCE.read_bytes(), ns)
        state.ns = ns
        original_read = Path.read_text
        opener = Path.open

        def read(path, *args, **kwargs):
            if path == Path('/proc/cpuinfo'):
                return 'model name : controlled CPU\n'
            return original_read(path, *args, **kwargs)

        def open_stream(path, *args, **kwargs):
            stream = opener(path, *args, **kwargs)
            if args and args[0] == 'xb':
                state.streams.append(stream)
            return stream

        with mock.patch.object(Path, 'read_text', read), mock.patch.object(
            Path, 'open', open_stream,
        ), contextlib.redirect_stdout(io.StringIO()):
            yield state


class InitTests(unittest.TestCase):
    def check_files(self, state, codes):
        out = state.out
        expected = {'environment.json', 'sources-before.json'}
        self.assertEqual(state.snapshot_events, [('sources-before', True)])
        self.assertEqual((out / 'sources-before.json').read_bytes(), state.snapshot_bytes)
        environment = json.loads((out / 'environment.json').read_bytes())
        self.assertEqual(set(environment), {
            'platform', 'machine', 'cpu_model', 'environment', 'build_profile',
            'fixture_scope',
        })
        self.assertEqual(environment['platform'], 'controlled Linux')
        self.assertEqual(environment['machine'], 'controlled machine')
        self.assertEqual(environment['cpu_model'], 'model name : controlled CPU')
        self.assertEqual(environment['build_profile'], 'dev; debug=0; tiny-skia opt-level=3 (application/Cargo.toml)')
        self.assertEqual(environment['fixture_scope'], 'controlled local Linux direct children; no GUI')
        self.assertEqual(environment['environment'], {
            'CARGO_HOME': None, 'CARGO_TARGET_DIR': None, 'RUSTFLAGS': 'controlled',
            'RUSTDOCFLAGS': None, 'CARGO_BUILD_JOBS': None, 'CARGO_INCREMENTAL': None,
        })
        self.assertEqual((out / 'environment.json').read_bytes(), (json.dumps(environment, indent=2) + '\n').encode())
        commands = [['rustc', '-Vv'], ['cargo', '-V']][:len(codes)]
        self.assertEqual([command for command, _ in state.calls], commands)
        for index, code in enumerate(codes):
            name = ('toolchain', 'cargo-version')[index]
            expected.update((name + '.log', name + '.json'))
            self.assertEqual((out / (name + '.log')).read_bytes(), RAW[index])
            raw_receipt = (out / (name + '.json')).read_bytes()
            if isinstance(code, BaseException):
                self.assertEqual(raw_receipt, b'')
                continue
            receipt = json.loads(raw_receipt)
            self.assertEqual(set(receipt), {'command', 'cwd', 'exit', 'elapsed_seconds'})
            self.assertEqual(receipt['command'], commands[index])
            self.assertEqual(receipt['cwd'], str(state.ns['APP']))
            self.assertEqual(receipt['exit'], code)
            self.assertGreaterEqual(receipt['elapsed_seconds'], 0)
            self.assertEqual(raw_receipt, (json.dumps(receipt, indent=2) + '\n').encode())
        self.assertEqual({path.name for path in out.iterdir()}, expected)
        for command, kwargs in state.calls:
            self.assertIn(command, commands)
            self.assertEqual(kwargs['cwd'], state.ns['APP'])
            self.assertIs(kwargs['env'], state.ns['ENV'])
            self.assertEqual(kwargs['stderr'], subprocess.STDOUT)
            self.assertIs(kwargs['check'], False)
        self.assertTrue(state.streams)
        self.assertTrue(all(stream.closed for stream in state.streams))
        before = {path.name: path.read_bytes() for path in out.iterdir()}
        calls = len(state.calls)
        with self.assertRaises(FileExistsError):
            state.ns['init']()
        self.assertEqual(len(state.calls), calls)
        self.assertEqual(state.snapshot_events, [('sources-before', True)])
        self.assertEqual({path.name: path.read_bytes() for path in out.iterdir()}, before)

    def test_success_both_children(self):
        with fixture((0, 0)) as state:
            self.assertIsNone(state.ns['init']())
            self.check_files(state, (0, 0))

    def test_first_failure_propagates_without_second_child_or_destinations(self):
        with fixture((7, 0)) as state:
            with self.assertRaises(SystemExit) as failure:
                state.ns['init']()
            self.assertEqual(failure.exception.code, 7)
            self.check_files(state, (7,))

    def test_second_failure_propagates_after_both_receipts(self):
        with fixture((0, 7)) as state:
            with self.assertRaises(SystemExit) as failure:
                state.ns['init']()
            self.assertEqual(failure.exception.code, 7)
            self.check_files(state, (0, 7))

    def test_first_exception_propagates_without_second_child(self):
        error = OSError('controlled child exception')
        with fixture((error, 0)) as state:
            with self.assertRaises(OSError) as failure:
                state.ns['init']()
            self.assertIs(failure.exception, error)
            self.check_files(state, (error,))

    def test_second_exception_preserves_first_receipt_and_raw_second(self):
        error = OSError('controlled second exception')
        with fixture((0, error)) as state:
            with self.assertRaises(OSError) as failure:
                state.ns['init']()
            self.assertIs(failure.exception, error)
            self.check_files(state, (0, error))

    def test_only_init_changed_in_backend(self):
        before = ast.parse((HERE / 'runner_backend.preimage.py.txt').read_bytes())
        after = ast.parse(SOURCE.read_bytes())
        for tree in (before, after):
            main = next(node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == 'main')
            main.body[1].body = []
        self.assertEqual(ast.dump(before), ast.dump(after))

    def test_only_affected_method_changed_in_regression(self):
        before = ast.parse((HERE / 'test_final_outputs.preimage.py.txt').read_bytes())
        after = ast.parse(REGRESSION.read_bytes())
        for tree in (before, after):
            cls = next(node for node in tree.body if isinstance(node, ast.ClassDef) and node.name == 'FinalOutputTests')
            cls.body = [node for node in cls.body if node.name != 'test_init_fields_original_bytes_nonzero_and_repeat']
        self.assertEqual(ast.dump(before), ast.dump(after))

    def test_memory_transport_and_repeat(self):
        error = OSError('controlled memory exception')
        for responses, expected in (((0, 0), None), ((7, 0), 7), ((0, 7), 7), ((error, 0), error)):
            with self.subTest(responses=responses):
                state = observe(SOURCE.read_bytes(), responses)
                if expected is None:
                    self.assertIsNone(state.exception)
                elif isinstance(expected, BaseException):
                    self.assertIs(state.exception, expected)
                else:
                    self.assertIsInstance(state.exception, SystemExit)
                    self.assertEqual(state.exception.code, expected)
                count = 1 if responses[0] else 2
                self.assertEqual(len(state.calls), count)
                self.assertEqual(state.snapshots, [('sources-before', True)])
                self.assertTrue(all(stream.closed for stream in state.streams))
                self.assertEqual('/outputs/cargo-version.json' in state.files, count == 2)
                before = dict(state.files)
                with self.assertRaises(FileExistsError):
                    state.namespace['init']()
                self.assertEqual(state.files, before)
                self.assertEqual(len(state.calls), count)


def regression_suite():
    """Run existing tests with only selected backend definitions, never its module."""
    ns = dict(globals(), SOURCE=SOURCE, PAYLOAD=b'{"data":[{"files":[],"totals":{"lines":{"covered":7}}}]}\n')
    ns['contextlib'] = contextlib
    ns['SimpleNamespace'] = types.SimpleNamespace
    bindings = json.loads((HERE / 'regression-bindings.json').read_bytes())
    if hashlib.sha256(REGRESSION.read_bytes()).hexdigest() != bindings['source_sha256']:
        raise ValueError('Regression source differs from sealed binding')

    def load_sealed(filename, expected, globals_):
        if filename not in ('report-projection.py.txt', 'regression-projection.py.txt'):
            raise ValueError('Unqualified regression projection')
        path = HERE / filename
        raw = path.read_bytes()
        if raw != expected or hashlib.sha256(raw).hexdigest() != bindings['projections'][filename]:
            raise ValueError('Regression projection differs from source or hash')
        loader = importlib.machinery.SourceFileLoader('sealed_regression', str(path))
        module = importlib.util.module_from_spec(importlib.util.spec_from_loader(loader.name, loader))
        module.__dict__.update({key: value for key, value in globals_.items() if not key.startswith('__')})
        loader.exec_module(module)
        return module

    def load(path):
        if path != SOURCE:
            raise ValueError('Only the selected backend source can be projected')
        globals_ = namespace()
        globals_['subprocess'] = subprocess
        return load_init(path.read_bytes(), globals_)

    def project(source, root, module):
        main = next(node for node in ast.parse(source.read_bytes()).body if isinstance(node, ast.FunctionDef) and node.name == 'main')
        branch = main.body[1]
        while ast.literal_eval(branch.test.comparators[0]) != 'coverage':
            branch = branch.orelse[0]
        expected = ('def report():\n    return ' + ast.unparse(branch.body[-1].value.args[0]) + '\n').encode()
        projected = load_sealed('report-projection.py.txt', expected, module.__dict__)
        module.report = projected.report
        return module

    ns['load'] = load
    ns['project'] = project
    tree = ast.parse(REGRESSION.read_bytes())
    names = {'fixture', 'collide', 'FinalOutputTests'}
    selected = [node for node in tree.body if isinstance(node, (ast.FunctionDef, ast.ClassDef)) and node.name in names]
    expected = (ast.unparse(ast.Module(body=selected, type_ignores=[])) + '\n').encode()
    module = load_sealed('regression-projection.py.txt', expected, ns)
    return unittest.defaultTestLoader.loadTestsFromTestCase(module.FinalOutputTests)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--preimage', action='store_true')
    parser.add_argument('--regression', action='store_true')
    options, arguments = parser.parse_known_args()
    if options.preimage:
        SOURCE = HERE / 'runner_backend.preimage.py.txt'
    if options.regression:
        result = unittest.TextTestRunner(verbosity=2).run(regression_suite())
        raise SystemExit(not result.wasSuccessful())
    unittest.main(argv=[__file__, *arguments])
