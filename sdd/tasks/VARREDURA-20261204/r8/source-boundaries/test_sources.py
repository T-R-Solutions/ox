"""Private source-selection and prepare-output boundary fixtures; no native child."""

import argparse
import ast
import contextlib
import hashlib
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
SOURCES = {kind: TASKS / 'FECHAMENTO-F0-20261201' / f'runner_{kind}.py' for kind in ('backend', 'client')}
PATCHES = {'cryoglyph': 'cryoglyph-0.1.0', 'png': 'png-0.18.1', 'iced_tiny_skia': 'iced_tiny_skia-0.14.0',
           'tiny-skia': 'tiny-skia-0.11.4', 'usvg': 'usvg-0.45.1'}
ASSETS = ('vendor/cryoglyph-0.1.0/src/shader.wgsl',
          'crates/ox-ui/assets/fonts/IBMPlexMono-Regular.ttf', 'crates/ox-ui/assets/fonts/IBMPlexSans-Regular.ttf',
          'crates/ox-ui/assets/fonts/IBMPlexSans-SemiBold.ttf', 'crates/ox-ui/assets/identity/logo-branco.svg',
          'crates/ox-ui/assets/identity/logo-escuro.svg', 'crates/ox-ui/assets/identity/logo-branco.png',
          'crates/ox-ui/assets/identity/logo-escuro.png', 'crates/ox-ui/assets/identity/mascote-ox.png')
OUTPUTS = ('source-inputs.json', 'clone.json', 'clone.Cargo.lock', 'clone-lock.diff', 'artifact.json',
           'manifest.before', 'manifest.diff', 'desktop-geometry.before', 'desktop-geometry.diff',
           'client-start.before', 'client-start.diff', 'client-present-result.before', 'client-present-result.diff',
           'client-end.before', 'client-end.diff', 'client-build.log', 'client-build.json')


def load(path):
    loader = importlib.machinery.SourceFileLoader('private_runner', str(path))
    module = importlib.util.module_from_spec(importlib.util.spec_from_loader(loader.name, loader))
    with mock.patch.object(sys, 'dont_write_bytecode', True):
        loader.exec_module(module)
    return module


def write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data if isinstance(data, bytes) else data.encode())


def inventory(root):
    values = {}
    pending = [root]
    while pending:
        for path in pending.pop().iterdir():
            mode = path.lstat().st_mode
            key = str(path.relative_to(root))
            if stat.S_ISDIR(mode):
                values[key] = 'directory'
                pending.append(path)
            elif stat.S_ISLNK(mode):
                values[key] = ('link', os.readlink(path))
            elif stat.S_ISREG(mode):
                values[key] = path.read_bytes()
            else:
                values[key] = ('special', mode)
    return values


def collision(path, kind, root):
    if kind == 'file':
        path.write_bytes(b'kept\x00\xff')
    elif kind == 'directory':
        path.mkdir()
    else:
        target = root / 'private-external'
        if kind == 'live-link':
            target.write_bytes(b'private external\x00\xff')
        path.symlink_to(target)


@contextlib.contextmanager
def fixture(kind='client', code=0, error=False):
    module = load(SOURCES[kind])
    with tempfile.TemporaryDirectory(prefix='ox-source-boundary-') as temporary:
        root = Path(temporary)
        app = root / 'application'
        out = root / 'outputs'
        registry = root / 'registry/iced_winit-0.14.1'
        out.mkdir()
        manifest = '[workspace]\nmembers=[]\n[patch.crates-io]\n' + ''.join(
            f'{name} = {{ path = "vendor/{relative}" }}\n' for name, relative in PATCHES.items())
        write(app / 'Cargo.toml', manifest)
        write(app / 'Cargo.lock', 'lock fixture\n')
        write(app / 'rust-toolchain.toml', '[toolchain]\nchannel="controlled"\n')
        for name, relative in PATCHES.items():
            write(app / 'vendor' / relative / 'Cargo.toml', f'[package]\nname="{name}"\n')
            write(app / 'vendor' / relative / 'src/lib.rs', f'// {name}\n')
            write(app / 'vendor' / relative / 'build.rs', '// build fixture\n')
        for relative in ASSETS:
            write(app / relative, b'asset\x00' + relative.encode())
        write(app / 'crates/ox-ui/Cargo.toml', '[package]\nname="ox-ui"\n')
        write(app / 'crates/ox-ui/src/desktop.rs', '.window_size((1280.0, 820.0))\n')
        write(registry / 'Cargo.toml', '[package]\nname="iced_winit"\n')
        tree = ast.parse((HERE / 'runner_client.py.txt').read_text())
        prepare = next(node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == 'prepare')
        start = next(node.args[1].value for node in ast.walk(prepare) if isinstance(node, ast.Call)
                     and isinstance(node.func, ast.Name) and node.func.id == 'edit'
                     and isinstance(node.args[3], ast.Constant) and node.args[3].value == 'client-start')
        anchor = next(node.value.value for node in ast.walk(prepare) if isinstance(node, ast.Assign)
                      and any(isinstance(target, ast.Name) and target.id == 'anchor' for target in node.targets))
        write(registry / 'src/lib.rs', start + '\n                        match current_compositor.present(\n' + anchor)
        module.ROOT, module.APP, module.OUT = root, app, out
        module.REGISTRY = registry
        module.ENV = {'CARGO_HOME': str(root / 'cargo-home')}
        state = SimpleNamespace(root=root, app=app, out=out, registry=registry, module=module, clones=[], calls=[], code=code)

        def clone(**_kwargs):
            path = root / f'clone-{len(state.clones)}'
            path.mkdir()
            state.clones.append(path)
            state.reserved_at_clone = [os.path.lexists(out / name) for name in OUTPUTS]
            return str(path)

        def child(command, **kwargs):
            state.calls.append((command, kwargs))
            kwargs['stdout'].write(b'build stdout\x00\xff\nstderr\x00\xfe\n')
            if error:
                raise OSError('controlled child failure')
            write(kwargs['cwd'] / 'target/debug/ox', b'private binary')
            return SimpleNamespace(returncode=code)

        with mock.patch.object(tempfile, 'mkdtemp', side_effect=clone), mock.patch.object(subprocess, 'run', side_effect=child), contextlib.redirect_stdout(io.StringIO()):
            yield state


class SourceBoundaryTests(unittest.TestCase):
    def test_backend_inventory_all_forks_assets_and_mutations(self):
        with fixture('backend') as state:
            state.module.snapshot('before')
            before = json.loads((state.out / 'before.json').read_bytes())
            paths = [f'vendor/{relative}/{name}' for relative in PATCHES.values() for name in ('src/lib.rs', 'Cargo.toml', 'build.rs')] + list(ASSETS)
            for index, relative in enumerate(paths):
                with self.subTest(path=relative):
                    path = state.app / relative
                    original = path.read_bytes()
                    path.write_bytes(original + b'changed')
                    state.module.snapshot(f'mutation-{index}')
                    changed = json.loads((state.out / f'mutation-{index}.json').read_bytes())
                    self.assertEqual([key for key in before.keys() | changed.keys() if before.get(key) != changed.get(key)], ['application/' + relative])
                    path.write_bytes(original)
            self.assertEqual(list(before), sorted(before))
            self.assertEqual(before['application/Cargo.lock'], hashlib.sha256((state.app / 'Cargo.lock').read_bytes()).hexdigest())

    def test_external_docs_targets_and_nonnominal_samples_excluded(self):
        with fixture('backend') as state:
            state.module.snapshot('before')
            before = (state.out / 'before.json').read_bytes()
            for relative in ('docs/notes.rs', 'target/generated.rs', 'vendor/usvg-0.45.1/README.md', 'vendor/usvg-0.45.1/samples/unused.ttf'):
                write(state.app / relative, 'outside consumed selection')
            state.module.snapshot('after')
            self.assertEqual((state.out / 'after.json').read_bytes(), before)

    def test_patch_missing_unknown_escape_and_extra_attributes_before_enumeration(self):
        for kind in ('backend', 'client'):
            for replacement in ('', 'extra = { path="vendor/extra" }\n', 'usvg = { path="../private-external" }\n', 'usvg = { path="vendor/usvg-0.45.1", version="1" }\n'):
                with self.subTest(kind=kind, patch=replacement), fixture(kind) as state:
                    manifest = state.app / 'Cargo.toml'
                    text = manifest.read_text()
                    line = 'usvg = { path = "vendor/usvg-0.45.1" }\n'
                    manifest.write_text(text.replace(line, replacement) if not replacement.startswith('extra') else text + replacement)
                    with mock.patch.object(Path, 'iterdir', side_effect=AssertionError('enumeration before qualification')):
                        with self.assertRaises((ValueError, FileNotFoundError)):
                            state.module.snapshot('bad') if kind == 'backend' else state.module.prepare()
                    self.assertEqual(state.clones, [])
                    self.assertEqual(state.calls, [])
                    self.assertEqual(list(state.out.iterdir()), [])

    def test_each_missing_root_and_asset_before_enumeration(self):
        for kind in ('backend', 'client'):
            for relative in [f'vendor/{value}' for value in PATCHES.values()] + list(ASSETS):
                with self.subTest(kind=kind, path=relative), fixture(kind) as state:
                    path = state.app / relative
                    path.rename(path.with_name(path.name + '.held'))
                    with mock.patch.object(Path, 'iterdir', side_effect=AssertionError('premature enumeration')):
                        with self.assertRaises((ValueError, FileNotFoundError)):
                            state.module.snapshot('bad') if kind == 'backend' else state.module.prepare()
                    self.assertEqual(state.clones, [])
                    self.assertEqual(state.calls, [])

    def test_source_links_types_and_ancestors_never_read_external(self):
        for kind in ('backend', 'client'):
            for relative in ('vendor/usvg-0.45.1', 'vendor', 'vendor/usvg-0.45.1/src/lib.rs', ASSETS[-1], 'Cargo.toml'):
                for entry in ('file', 'directory', 'live-link', 'dangling-link', 'fifo'):
                    with self.subTest(kind=kind, path=relative, entry=entry), fixture(kind) as state:
                        path = state.app / relative
                        path.rename(path.with_name(path.name + '.held'))
                        if entry == 'fifo':
                            os.mkfifo(path)
                        else:
                            collision(path, entry, state.root)
                        # A file replacing a file is a valid source; a directory replacing a directory is valid.
                        if (entry == 'file' and relative in ('vendor/usvg-0.45.1/src/lib.rs', ASSETS[-1])) or (entry == 'directory' and relative == 'vendor/usvg-0.45.1'):
                            continue
                        with self.assertRaises((ValueError, FileNotFoundError, NotADirectoryError)):
                            state.module.snapshot('bad') if kind == 'backend' else state.module.prepare()
                        self.assertEqual(state.calls, [])
                        self.assertEqual(state.clones, [])

    def test_registry_outside_or_link_refused_before_clone(self):
        for entry in ('outside', 'live-link', 'dangling-link', 'fifo'):
            with self.subTest(entry=entry), fixture() as state:
                if entry == 'outside':
                    state.module.REGISTRY = state.root.parent / 'not-authorized'
                else:
                    held = state.registry.with_name('held')
                    state.registry.rename(held)
                    if entry == 'fifo':
                        os.mkfifo(state.registry)
                    else:
                        collision(state.registry, entry, state.root)
                with self.assertRaises((ValueError, FileNotFoundError)):
                    state.module.prepare()
                self.assertEqual(state.clones, [])
                self.assertEqual(list(state.out.iterdir()), [])

    def test_every_existing_destination_kind_preserved_before_clone(self):
        for name in OUTPUTS:
            for entry in ('file', 'directory', 'live-link', 'dangling-link'):
                with self.subTest(output=name, entry=entry), fixture() as state:
                    collision(state.out / name, entry, state.root)
                    before = inventory(state.root)
                    with self.assertRaises(FileExistsError):
                        state.module.prepare()
                    self.assertEqual(state.clones, [])
                    self.assertEqual(state.calls, [])
                    self.assertEqual(inventory(state.root), before)

    def test_race_every_reservation_including_last_keeps_competitor(self):
        for index, name in enumerate(OUTPUTS):
            with self.subTest(output=name), fixture() as state:
                target = state.out / name
                opener = Path.open

                def race(path, mode='r', *args, target=target, opener=opener, **kwargs):
                    if path == target and mode.startswith(('w', 'x')):
                        with opener(path, 'xb') as output:
                            output.write(b'concurrent\x00\xff')
                    return opener(path, mode, *args, **kwargs)

                with mock.patch.object(Path, 'open', race), self.assertRaises(FileExistsError):
                    state.module.prepare()
                self.assertEqual(target.read_bytes(), b'concurrent\x00\xff')
                self.assertEqual(state.clones, [])
                self.assertEqual(state.calls, [])
                for earlier in OUTPUTS[:index]:
                    self.assertEqual((state.out / earlier).read_bytes(), b'')

    def test_positive_clone_all_forks_assets_fields_patches_and_repeat(self):
        with fixture() as state:
            state.module.prepare()
            self.assertEqual(len(state.calls), 1)
            self.assertEqual(state.reserved_at_clone, [True] * 17)
            self.assertEqual(set(path.name for path in state.out.iterdir()), set(OUTPUTS))
            clone = state.clones[0] / 'application'
            inputs = json.loads((state.out / 'source-inputs.json').read_bytes())
            for relative in [f'vendor/{value}/src/lib.rs' for value in PATCHES.values()] + list(ASSETS):
                self.assertEqual((clone / relative).read_bytes(), (state.app / relative).read_bytes())
                self.assertEqual(inputs['application/' + relative], hashlib.sha256((state.app / relative).read_bytes()).hexdigest())
            self.assertEqual(set(json.loads((state.out / 'clone.json').read_bytes())), {'root', 'application', 'iced_winit', 'binary', 'env'})
            self.assertEqual(set(json.loads((state.out / 'artifact.json').read_bytes())), {'binary', 'binary_sha256', 'lock_sha256', 'toolchain_sha256', 'manifest_sha256', 'iced_winit_sha256', 'desktop_sha256'})
            for label in ('manifest', 'desktop-geometry', 'client-start', 'client-present-result', 'client-end'):
                self.assertTrue((state.out / f'{label}.diff').read_bytes().startswith(b'--- '))
            record = json.loads((state.out / 'client-build.json').read_bytes())
            self.assertEqual(set(record), {'command', 'cwd', 'exit', 'elapsed_seconds'})
            self.assertEqual(record['command'], ['cargo', 'build', '--workspace', '--bins', '--offline'])
            self.assertEqual(record['exit'], 0)
            self.assertEqual((state.out / 'client-build.log').read_bytes(), b'build stdout\x00\xff\nstderr\x00\xfe\n')
            self.assertEqual((state.out / 'clone.Cargo.lock').read_bytes(), (state.app / 'Cargo.lock').read_bytes())
            self.assertEqual((state.out / 'clone-lock.diff').read_bytes(), b'')
            before = inventory(state.root)
            with self.assertRaises(FileExistsError):
                state.module.prepare()
            self.assertEqual(inventory(state.root), before)

    def test_instrumentation_diffs_and_artifact_fields_match_original(self):
        observed = []
        for original in (False, True):
            mapping = {'client': HERE / 'runner_client.py.txt'} if original else {}
            with mock.patch.dict(SOURCES, mapping), fixture() as state:
                state.module.prepare()
                observed.append({name: (state.out / name).read_bytes() for name in OUTPUTS
                                 if name.endswith(('.before', '.diff')) or name == 'clone.Cargo.lock'})
        self.assertEqual(observed[0], observed[1])

    def test_nonzero_or_exception_retains_raw_without_success_artifact(self):
        for error in (False, True):
            with self.subTest(exception=error), fixture(code=7, error=error) as state:
                with self.assertRaises(OSError if error else SystemExit):
                    state.module.prepare()
                self.assertTrue((state.out / 'client-build.log').read_bytes())
                self.assertEqual((state.out / 'artifact.json').read_bytes(), b'')
                if error:
                    self.assertEqual((state.out / 'client-build.json').read_bytes(), b'')
                else:
                    self.assertEqual(json.loads((state.out / 'client-build.json').read_bytes())['exit'], 7)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument('--preimages', type=Path)
    options, remaining = parser.parse_known_args()
    if options.preimages:
        SOURCES = {kind: options.preimages / f'runner_{kind}.py.txt' for kind in SOURCES}
    unittest.main(argv=[__file__, *remaining])
