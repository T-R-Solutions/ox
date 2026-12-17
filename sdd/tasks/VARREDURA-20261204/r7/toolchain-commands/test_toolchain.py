"""Exercise exact call-site AST blocks with virtual native toolchain metadata."""

import argparse
import ast
import contextlib
import copy
import hashlib
import importlib.machinery
import importlib.util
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
PINNED_ROOT = Path('/home/rodrigo/.rustup/toolchains/1.99.1-x86_64-unknown-linux-gnu')
RELATIVE = {'cargo': 'bin/cargo', 'rustc': 'bin/rustc', 'llvm-cov': 'lib/rustlib/x86_64-unknown-linux-gnu/bin/llvm-cov', 'llvm-profdata': 'lib/rustlib/x86_64-unknown-linux-gnu/bin/llvm-profdata'}

def load(path, namespace=None):
    loader = importlib.machinery.SourceFileLoader('toolchain_fixture', str(path))
    module = importlib.util.module_from_spec(importlib.util.spec_from_loader(loader.name, loader))
    module.__dict__.update(namespace or {})
    with mock.patch.object(sys, 'dont_write_bytecode', True):
        loader.exec_module(module)
    return module

def metadata_blocks(source):
    result = []
    for node in ast.walk(ast.parse(source.read_bytes())):
        if isinstance(node, ast.With) and any(isinstance(call, ast.Call) and isinstance(call.func, ast.Attribute) and (call.func.attr == 'run') and call.args and isinstance(call.args[0], ast.List) and (len(call.args[0].elts) > 1) and isinstance(call.args[0].elts[1], ast.Constant) and (call.args[0].elts[1].value == 'metadata') for call in ast.walk(node)):
            result.append(node)
    return sorted(result, key=lambda node: node.lineno)

def coverage_prefix(source):
    for node in ast.walk(ast.parse(source.read_bytes())):
        if isinstance(node, ast.If) and isinstance(node.test, ast.Compare) and any(isinstance(value, ast.Constant) and value.value == 'coverage' for value in node.test.comparators):
            result = []
            for statement in node.body:
                if isinstance(statement, ast.Assign) and any(isinstance(target, ast.Name) and target.id == 'command' for target in statement.targets):
                    return result
                result.append(statement)
    raise AssertionError('Coverage branch not found')

@contextlib.contextmanager
def fixture(source_name='client', site=0, fault=None, target_name=None, path_value='hostile', query_root=None):
    production = load(SOURCES[source_name])
    with tempfile.TemporaryDirectory(prefix='ox-toolchain-entry-') as directory:
        root = Path(directory)
        app = root / 'application'
        out = root / 'records'
        app.mkdir()
        out.mkdir()
        environment = {'CARGO_HOME': str(root / 'cargo-home'), 'RUSTC': 'inherited-unbound', 'RUSTC_WRAPPER': 'inherited-unbound'}
        if path_value is not None:
            environment['PATH'] = path_value
        production.APP = app
        production.OUT = out
        production.ENV = environment
        binaries = {PINNED_ROOT / relative: name.encode() for name, relative in RELATIVE.items()}
        hashes = {name: hashlib.sha256(name.encode()).hexdigest() for name in RELATIVE}
        if hasattr(production, 'TOOLCHAIN_HASHES'):
            production.TOOLCHAIN_HASHES = hashes
        metadata = {}
        for path in binaries:
            for parent in path.parents:
                metadata[parent] = SimpleNamespace(st_mode=stat.S_IFDIR | (365 if parent == Path('/home') else 448 if parent == Path('/home/rodrigo') else 493), st_uid=0 if parent in (Path('/'), Path('/home')) else 1000)
            metadata[path] = SimpleNamespace(st_mode=stat.S_IFREG | 493, st_uid=1000)
        selected = PINNED_ROOT / RELATIVE[target_name or ('cargo' if source_name == 'client' else 'rustc')]
        target = selected.parent if fault and fault.startswith('ancestor-') else selected
        if fault:
            kind = fault.removeprefix('ancestor-')
            if kind == 'missing':
                metadata.pop(target)
            elif kind == 'uid':
                metadata[target] = SimpleNamespace(st_mode=metadata[target].st_mode, st_uid=65534)
            elif kind in ('group-write', 'other-write', 'suid', 'sgid', 'no-exec', 'symlink', 'directory', 'fifo'):
                mode = metadata[target].st_mode
                if kind == 'group-write':
                    mode |= 16
                elif kind == 'other-write':
                    mode |= 2
                elif kind == 'suid':
                    mode |= stat.S_ISUID
                elif kind == 'sgid':
                    mode |= stat.S_ISGID
                elif kind == 'no-exec':
                    mode &= ~stat.S_IXUSR
                else:
                    mode = {'symlink': stat.S_IFLNK, 'directory': stat.S_IFDIR, 'fifo': stat.S_IFIFO}[kind] | 493
                metadata[target] = SimpleNamespace(st_mode=mode, st_uid=metadata[target].st_uid)
        raw = root / 'metadata.json'
        namespace = dict(production.__dict__)
        namespace.update(OUT=out, APP=app, ENV=environment, app=app, cwd=app, raw=raw, destination=raw, record={'root': str(root)}, name='sample')
        statements = [metadata_blocks(SOURCES['client'])[site]] if source_name == 'client' else coverage_prefix(SOURCES['backend'])
        tree = ast.Module(body=[ast.FunctionDef(name='entry', args=ast.arguments(posonlyargs=[], args=[], kwonlyargs=[], kw_defaults=[], defaults=[]), body=copy.deepcopy(statements), decorator_list=[])], type_ignores=[])
        fragment = root / 'entry.py'
        fragment.write_text(ast.unparse(ast.fix_missing_locations(tree)) + '\n')
        entry = load(fragment, namespace).entry
        state = SimpleNamespace(root=root, app=app, out=out, environment=environment, entry=entry, calls=[], reads=[], production=production, metadata=metadata)
        original_lstat = Path.lstat
        original_read = Path.read_bytes
        original_access = os.access
        original_is_file = Path.is_file

        def lstat(path, *args, **kwargs):
            if path in metadata:
                return metadata[path]
            if path in binaries or path in selected.parents:
                raise FileNotFoundError(path)
            return original_lstat(path, *args, **kwargs)

        def read(path):
            if path in binaries:
                state.reads.append(path)
                return binaries[path] + (b'changed' if fault == 'hash' and path == selected else b'')
            return original_read(path)

        def accessible(path, mode):
            if Path(path) in binaries:
                return not (fault == 'access' and Path(path) == selected)
            return original_access(path, mode)

        def is_file(path):
            if path in binaries:
                return path in metadata and stat.S_ISREG(metadata[path].st_mode)
            return original_is_file(path)

        def child(command, **kwargs):
            state.calls.append((command, {**kwargs, 'env': dict(kwargs['env'])}))
            kwargs['stdout'].write(b'metadata raw\x00\xff\n')
            kwargs['stderr'].write(b'metadata errors\x00\xfe\n')
            return SimpleNamespace(returncode=0)

        def query(command, **kwargs):
            state.calls.append((command, {**kwargs, 'env': dict(kwargs['env'])}))
            return str(query_root or PINNED_ROOT) + '\n'
        with mock.patch.object(Path, 'lstat', lstat), mock.patch.object(Path, 'read_bytes', read), mock.patch.object(Path, 'is_file', is_file), mock.patch.object(os, 'access', accessible), mock.patch.object(subprocess, 'run', side_effect=child), mock.patch.object(subprocess, 'check_output', side_effect=query):
            yield state

class ToolchainTests(unittest.TestCase):

    def test_every_directory_component_rejects_unqualified_uid_type_or_mode(self):
        with fixture('backend') as state:
            for name, relative in RELATIVE.items():
                path = PINNED_ROOT / relative
                for parent in path.parents:
                    original = state.metadata[parent]
                    for kind in ('uid', 'type', 'mode'):
                        with self.subTest(name=name, parent=str(parent), kind=kind):
                            state.metadata[parent] = SimpleNamespace(st_uid=65534 if kind == 'uid' else original.st_uid, st_mode=stat.S_IFREG | 493 if kind == 'type' else original.st_mode | (18 if kind == 'mode' else 0))
                            with self.assertRaises(ValueError):
                                state.production.checked_toolchain_binary(name)
                            self.assertEqual(state.reads, [])
                            state.metadata[parent] = original

    def test_current_pins_are_exact_successor_material(self):
        material = json.loads((TASKS.parent.parent / '.local/tasks/VARREDURA-20261204/recovery-r4/toolchain-analysis-r7-phs7j8l4/current-material.json').read_bytes())
        for source in SOURCES.values():
            module = load(source)
            self.assertEqual(str(module.TOOLCHAIN_ROOT), material['sysroot'])
            self.assertEqual(module.TOOLCHAIN_HASHES, {name: material['current_executables'][name]['sha256'] for name in RELATIVE})

    def test_three_metadata_entries_preserve_argv_kwargs_and_streams_with_hostile_or_missing_path(self):
        for site in range(3):
            for path in ('/hostile', '', None):
                with self.subTest(site=site, path=path), fixture(site=site, path_value=path) as state:
                    state.entry()
                    command, kwargs = state.calls[0]
                    self.assertEqual(command, [str(PINNED_ROOT / RELATIVE['cargo']), 'metadata', '--locked', '--offline', '--format-version=1'])
                    self.assertEqual(kwargs['cwd'], state.app)
                    self.assertEqual(kwargs['env'], state.environment)
                    self.assertFalse(kwargs['check'])
                    self.assertEqual((state.root / 'metadata.json').read_bytes(), b'metadata raw\x00\xff\n')
                    self.assertTrue(any(p.read_bytes() == b'metadata errors\x00\xfe\n' for p in state.out.iterdir()))

    def test_all_entry_metadata_boundaries_reject_before_child_and_hash_read(self):
        faults = ('missing', 'uid', 'group-write', 'other-write', 'suid', 'sgid', 'no-exec', 'access', 'symlink', 'directory', 'fifo', 'hash', 'ancestor-uid', 'ancestor-group-write', 'ancestor-other-write', 'ancestor-suid', 'ancestor-sgid', 'ancestor-no-exec', 'ancestor-symlink', 'ancestor-missing')
        for source_name, sites, names in (('client', range(3), ('cargo',)), ('backend', range(1), ('rustc', 'llvm-cov', 'llvm-profdata'))):
            for site in sites:
                for name in names:
                    for fault in faults:
                        with self.subTest(source=source_name, site=site, name=name, fault=fault), fixture(source_name, site, fault, name) as state:
                            before = dict(state.environment)
                            with self.assertRaises((ValueError, FileNotFoundError)):
                                state.entry()
                            self.assertEqual(state.calls, [])
                            self.assertEqual(state.environment, before)
                            if fault != 'hash':
                                self.assertNotIn(PINNED_ROOT / RELATIVE[name], state.reads)

    def test_coverage_qualified_sysroot_and_five_fields(self):
        with fixture('backend') as state:
            state.entry()
            command, kwargs = state.calls[0]
            self.assertEqual(command, [str(PINNED_ROOT / RELATIVE['rustc']), '--print', 'sysroot'])
            self.assertEqual(kwargs['cwd'], state.app)
            self.assertTrue(kwargs['text'])
            record = json.loads((state.out / 'coverage-environment-retry.json').read_bytes())
            self.assertEqual(set(record), {'CARGO_HOME', 'CARGO_TARGET_DIR', 'CARGO_LLVM_COV_TARGET_DIR', 'LLVM_COV', 'LLVM_PROFDATA'})
            self.assertEqual(record['LLVM_COV'], str(PINNED_ROOT / RELATIVE['llvm-cov']))
            self.assertEqual(record['LLVM_PROFDATA'], str(PINNED_ROOT / RELATIVE['llvm-profdata']))
            self.assertEqual(kwargs['env']['RUSTC_WRAPPER'], 'inherited-unbound')

    def test_sysroot_outside_relative_or_other_is_rejected_without_llvm_env_or_receipt(self):
        for answer in ('/outside', 'relative', str(PINNED_ROOT.parent)):
            with self.subTest(answer=answer), fixture('backend', query_root=answer) as state:
                with self.assertRaises(RuntimeError):
                    state.entry()
                self.assertNotIn('LLVM_COV', state.environment)
                receipt = state.out / 'coverage-environment-retry.json'
                if hasattr(state.production, 'reserve_evidence'):
                    self.assertEqual(receipt.read_bytes(), b'')
                else:
                    self.assertFalse(receipt.exists())
if __name__ == '__main__':
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument('--preimages', type=Path)
    options, remaining = parser.parse_known_args()
    if options.preimages:
        SOURCES = {name: options.preimages / f'runner_{name}.py.txt' for name in SOURCES}
    unittest.main(argv=[__file__, *remaining])
