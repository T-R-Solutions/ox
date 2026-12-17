"""Check the local check executor with private files and a stub child."""

import argparse
import contextlib
import importlib.machinery
import importlib.util
import io
import json
import tempfile
import types
import unittest
from pathlib import Path
from unittest import mock

HERE = Path(__file__).resolve().parent
SOURCE = HERE / 'run_checks.py'


@contextlib.contextmanager
def fixture():
    loader = importlib.machinery.SourceFileLoader('local_check_executor', str(SOURCE))
    module = importlib.util.module_from_spec(importlib.util.spec_from_loader(loader.name, loader))
    loader.exec_module(module)
    with tempfile.TemporaryDirectory(prefix='ox-capture-') as directory:
        root = Path(directory)
        module.HERE = module.ROOT = root
        streams = []

        def child(command, **kwargs):
            streams.extend((kwargs['stdout'], kwargs['stderr']))
            kwargs['stdout'].write(b'out\x00\n')
            kwargs['stderr'].write(b'err\x00\n')
            return types.SimpleNamespace(returncode=7)

        with mock.patch.object(module.subprocess, 'run', side_effect=child) as run, contextlib.redirect_stdout(io.StringIO()):
            yield types.SimpleNamespace(module=module, root=root, run=run, streams=streams)


class CaptureTests(unittest.TestCase):
    def test_symlink_and_nondirectory_ancestor_block_before_outputs(self):
        for kind in ('symlink', 'file'):
            with self.subTest(kind=kind), fixture() as state:
                ancestor = state.root / 'ancestor'
                target = state.root / 'target'
                target.mkdir()
                (target / 'out').mkdir()
                if kind == 'symlink':
                    ancestor.symlink_to(target, target_is_directory=True)
                else:
                    ancestor.write_bytes(b'kept ancestor\x00\xff')
                state.module.HERE = ancestor / 'out'
                with self.assertRaises((ValueError, NotADirectoryError)):
                    state.module.capture('case', ['controlled'])
                state.run.assert_not_called()
                self.assertEqual(list((target / 'out').iterdir()), [])
                if kind == 'file':
                    self.assertEqual(ancestor.read_bytes(), b'kept ancestor\x00\xff')
                else:
                    self.assertEqual(ancestor.readlink(), target)

    def test_each_initial_destination_blocks_child_and_preserves_only_prior_file(self):
        for suffix in ('.stdout', '.stderr', '.json'):
            with self.subTest(suffix=suffix), fixture() as state:
                path = state.root / ('case' + suffix)
                path.write_bytes(b'previous\x00\xff')
                with self.assertRaises(FileExistsError):
                    state.module.capture('case', ['controlled'])
                state.run.assert_not_called()
                self.assertEqual(path.read_bytes(), b'previous\x00\xff')
                self.assertEqual(set(state.root.iterdir()), {path})

    def test_success_receipt_bytes_streams_and_return_record(self):
        with fixture() as state:
            state.module.capture('case', ['controlled'])
            self.assertEqual((state.root / 'case.stdout').read_bytes(), b'out\x00\n')
            self.assertEqual((state.root / 'case.stderr').read_bytes(), b'err\x00\n')
            self.assertEqual((state.root / 'case.json').read_bytes(), (json.dumps({'argv': ['controlled'], 'exit': 7}, indent=2) + '\n').encode())
            self.assertTrue(all(stream.closed for stream in state.streams))

    def test_last_receipt_reservation_race_keeps_peer_and_closes_own_streams(self):
        with fixture() as state:
            target = state.root / 'case.json'
            opener = Path.open
            own_streams = []

            def raced(path, mode='r', *args, **kwargs):
                if path == target and mode.startswith('x'):
                    with opener(path, 'xb') as peer:
                        peer.write(b'peer receipt\x00\xff')
                stream = opener(path, mode, *args, **kwargs)
                if mode == 'xb':
                    own_streams.append(stream)
                return stream

            with mock.patch.object(Path, 'open', raced), self.assertRaises(FileExistsError):
                state.module.capture('case', ['controlled'])
            state.run.assert_not_called()
            self.assertEqual(target.read_bytes(), b'peer receipt\x00\xff')
            self.assertEqual(len(own_streams), 2)
            self.assertTrue(all(stream.closed for stream in own_streams))
            self.assertEqual((state.root / 'case.stdout').read_bytes(), b'')
            self.assertEqual((state.root / 'case.stderr').read_bytes(), b'')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--preimage', action='store_true')
    options, arguments = parser.parse_known_args()
    if options.preimage:
        SOURCE = HERE / 'run_checks.pre-reservation.py.txt'
    unittest.main(argv=[__file__, *arguments])
