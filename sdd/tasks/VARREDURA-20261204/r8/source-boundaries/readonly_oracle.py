"""Read-only source observations; physical inputs and simulated output effects."""

import argparse
import contextlib
import importlib.machinery
import importlib.util
import io
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

HERE = Path(__file__).resolve().parent
PAYLOAD = b'{"data":[{"files":[],"totals":{"lines":{"covered":7}}}]}\n'
NAMES = ('source-inputs.json', 'clone.json', 'clone.Cargo.lock', 'clone-lock.diff', 'artifact.json',
         'manifest.before', 'manifest.diff', 'desktop-geometry.before', 'desktop-geometry.diff',
         'client-start.before', 'client-start.diff', 'client-present-result.before', 'client-present-result.diff',
         'client-end.before', 'client-end.diff', 'client-build.log', 'client-build.json')


def load(path):
    loader = importlib.machinery.SourceFileLoader('observed_runner', str(path))
    module = importlib.util.module_from_spec(importlib.util.spec_from_loader(loader.name, loader))
    with mock.patch.object(sys, 'dont_write_bytecode', True):
        loader.exec_module(module)
    return module


class VirtualOutputs:
    """Only output opens are simulated. Source opens remain physical reads."""

    def __init__(self, directory, existing=None, race=None):
        self.directory = directory
        self.values = {} if existing is None else {existing: b'competing\x00\xff'}
        self.race = race
        self.events = []
        self.original_open = Path.open
        self.original_lexists = os.path.lexists

    def contains(self, path):
        return Path(path).is_relative_to(self.directory)

    def lexists(self, path):
        return str(path) in self.values if self.contains(path) else self.original_lexists(path)

    def open(self, path, mode='r', *args, **kwargs):
        if not self.contains(path):
            if any(flag in mode for flag in 'wax+'):
                raise PermissionError('Physical writes are disabled')
            return self.original_open(path, mode, *args, **kwargs)
        key = str(path)
        self.events.append([key, mode])
        if 'x' in mode and key == self.race:
            self.values[key] = b'competing\x00\xff'
        if 'x' in mode and key in self.values:
            raise FileExistsError(key)
        if any(flag in mode for flag in 'wx'):
            self.values[key] = b''
        elif key not in self.values:
            raise FileNotFoundError(key)
        binary = 'b' in mode
        stream = io.BytesIO(self.values[key]) if binary else io.StringIO(self.values[key].decode())
        original_close = stream.close

        def close():
            if not stream.closed:
                data = stream.getvalue()
                self.values[key] = data if binary else data.encode()
            original_close()

        stream.close = close
        return stream

    @contextlib.contextmanager
    def active(self):
        def opener(path, mode='r', *args, **kwargs):
            return self.open(path, mode, *args, **kwargs)

        with mock.patch.object(Path, 'open', opener), mock.patch.object(os.path, 'lexists', self.lexists):
            yield self


def blocked(*_args, **_kwargs):
    raise RuntimeError('Native process or physical temporary creation is blocked')


def observe(options):
    client = options.mode == 'prepare'
    kind = 'client' if client else 'backend'
    version = options.version
    filename = f'{kind}.py' if version == 'final' else f'{kind}-{version}.py.txt'
    module = load(HERE / 'sources' / filename)
    root = HERE / 'fixtures' / options.fixture
    module.ROOT, module.APP, module.OUT = root, root / 'application', Path('/memory-evidence')
    module.REGISTRY = root / 'registry/iced_winit-0.14.1'
    module.ENV = {'CARGO_HOME': 'controlled', 'RUSTFLAGS': 'controlled'}
    module.platform = SimpleNamespace(platform=lambda: 'controlled Linux', machine=lambda: 'controlled architecture')
    if options.mode == 'prepare':
        names = NAMES
    elif options.mode == 'init':
        names = ('environment.json', 'toolchain.log', 'toolchain.json', 'cargo-version.log', 'cargo-version.json')
    elif options.mode == 'report':
        names = ('coverage-report.log', 'coverage-report.json', 'coverage.json')
    else:
        names = ('observation.json',)
    selected = str(module.OUT / names[options.index % len(names)])
    memory = VirtualOutputs(module.OUT, selected if options.effect == 'existing' else None,
                            selected if options.effect == 'race' else None)
    observations = {'mode': options.mode, 'version': version, 'fixture': options.fixture,
                    'physical_source_reads': True, 'output_storage': 'memory', 'events': [], 'native_processes': 0}

    def child(command, **kwargs):
        observations['events'].append({'child_stub': command, 'reserved': sorted(memory.values)})
        raw = b'invalid\x00\xff' if options.invalid_json else PAYLOAD
        if '--output-path' in command:
            Path(command[command.index('--output-path') + 1]).write_bytes(raw)
        else:
            kwargs['stdout'].write(raw)
        if kwargs['stderr'] != subprocess.STDOUT:
            kwargs['stderr'].write(b'diagnostics\x00\xfe')
        if options.child_error:
            raise OSError('controlled child exception')
        return SimpleNamespace(returncode=options.child_exit)

    def prepared(_selections, _streams):
        observations['events'].append({'prepared_effect_stub': True, 'reserved': sorted(memory.values)})

    def clone(**_kwargs):
        observations['events'].append({'clone_requested': True, 'reserved': sorted(memory.values)})
        raise RuntimeError('Physical clone creation is disabled')

    def snapshot(name):
        observations['events'].append({'snapshot_stub': name, 'reserved': sorted(memory.values)})

    original_read = Path.read_text

    def read(path, *args, **kwargs):
        return 'model name : controlled CPU\n' if path == Path('/proc/cpuinfo') else original_read(path, *args, **kwargs)

    module.prepare_reserved = prepared
    projection = None
    if options.mode in ('init', 'report'):
        projection = load(HERE / 'projections' / f'{version}.py')
        projection.__dict__.update({key: value for key, value in vars(module).items() if not key.startswith('__')})
        projection.snapshot = snapshot
    with mock.patch.object(subprocess, 'Popen', side_effect=blocked), mock.patch.object(subprocess, 'check_output', side_effect=blocked), mock.patch.object(subprocess, 'run', side_effect=child), mock.patch.object(tempfile, 'mkdtemp', side_effect=clone), mock.patch.object(Path, 'read_text', read), memory.active(), contextlib.redirect_stdout(io.StringIO()):
        try:
            if options.mode == 'snapshot':
                module.snapshot('observation')
            elif options.mode == 'prepare':
                module.prepare()
            else:
                observations['exit'] = getattr(projection, options.mode)()
        except (ValueError, OSError, RuntimeError) as error:
            observations['error'] = {'type': type(error).__name__, 'message': str(error)}
    observations['outputs'] = {key: value.hex() for key, value in memory.values.items()}
    observations['output_opens'] = memory.events
    if options.mode == 'snapshot' and str(module.OUT / 'observation.json') in memory.values:
        observations['inventory'] = json.loads(memory.values[str(module.OUT / 'observation.json')])
    return observations


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--mode', choices=('snapshot', 'prepare', 'init', 'report'), default='snapshot')
    parser.add_argument('--version', choices=('final', 'before-sources', 'before-outputs'), default='final')
    parser.add_argument('--fixture', choices=('positive', 'usvg-source', 'usvg-manifest', 'usvg-build', 'asset', 'docs-target', 'missing-root', 'linked-root', 'unknown-patch'), default='positive')
    parser.add_argument('--effect', choices=('success', 'existing', 'race'), default='success')
    parser.add_argument('--index', type=int, default=0)
    parser.add_argument('--child-exit', type=int, choices=(0, 7), default=0)
    parser.add_argument('--child-error', action='store_true')
    parser.add_argument('--invalid-json', action='store_true')
    print(json.dumps(observe(parser.parse_args()), indent=2, sort_keys=True))
