"""Coverage contracts through sealed AST and private FD-backed child doubles."""

import argparse
import contextlib
import io
import json
import os
import subprocess
import sys
import tempfile
import time
import types
import unittest
from pathlib import Path
from unittest import mock

from controller import observe
from method import load

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parents[2] / 'FECHAMENTO-F0-20261201/runner_backend.py'
FILENAME = 'controlled.rs'
COVERAGE = b'{"data":[{"totals":{"unknown":"preserved","lines":{"covered":7}}}]}\n'
CHANGED = b'{"data":[{"files":[{"filename":"controlled.rs","summary":{"unknown":"preserved"}}]}]}\n'
DIAGNOSTICS = b'diagnostics\x00\xfe\n'


@contextlib.contextmanager
def fixture(payload=COVERAGE, code=0, error=None):
    with tempfile.TemporaryDirectory(prefix='ox-coverage-contract-') as directory:
        root = Path(directory)
        out = root / 'out'
        out.mkdir()
        state = types.SimpleNamespace(root=root, out=out, destination=out / 'data.json', calls=[], streams=[], modes=[], block_reads=False)

        def child(command, **kwargs):
            index = len(state.calls)
            state.calls.append((command, kwargs))
            kwargs['stdout'].write(payload[index] if isinstance(payload, tuple) else payload)
            if kwargs['stderr'] != subprocess.STDOUT:
                kwargs['stderr'].write(DIAGNOSTICS)
            if error is not None:
                raise error
            return types.SimpleNamespace(returncode=code[index] if isinstance(code, tuple) else code)

        ns = dict(
            OUT=out, APP=root / 'app', ENV={'LLVM_COV': '/controlled/llvm-cov'},
            Path=Path, os=os, json=json, time=time,
            subprocess=types.SimpleNamespace(run=child, STDOUT=subprocess.STDOUT),
            ExitStack=contextlib.ExitStack, contextmanager=contextlib.contextmanager,
            sys=sys, filename=FILENAME, target=root / 'target', snapshot=lambda name: None,
            platform=types.SimpleNamespace(platform=lambda: 'controlled', machine=lambda: 'controlled'),
        )
        state.module = load(SOURCE.read_bytes(), ns)
        opener, reader = Path.open, Path.read_text

        def open_stream(path, mode='r', *args, **kwargs):
            if state.block_reads and path == state.destination and mode in ('r', 'rb'):
                raise AssertionError('Destination path was reopened for validation')
            stream = opener(path, mode, *args, **kwargs)
            if mode in ('xb', 'x+b'):
                state.streams.append(stream)
                state.modes.append((path, mode))
            return stream

        def read_text(path, *args, **kwargs):
            return 'model name : controlled CPU\n' if path == Path('/proc/cpuinfo') else reader(path, *args, **kwargs)

        with mock.patch.object(Path, 'open', open_stream), mock.patch.object(Path, 'read_text', read_text), contextlib.redirect_stdout(io.StringIO()):
            yield state


def collect(state, profile='coverage'):
    parameters = state.module.run.__code__.co_varnames[:state.module.run.__code__.co_argcount]
    options = dict(json_profile=profile, filename=FILENAME) if 'json_profile' in parameters else {}
    return state.module.run('collection', ['controlled'], state.destination, **options)


class CoverageTests(unittest.TestCase):
    def assert_preserved(self, state, raw, code=0):
        self.assertEqual(state.destination.read_bytes(), raw)
        self.assertEqual((state.out / 'collection.log').read_bytes(), DIAGNOSTICS)
        receipt = json.loads((state.out / 'collection.json').read_bytes())
        self.assertEqual(set(receipt), {'command', 'cwd', 'exit', 'elapsed_seconds'})
        self.assertEqual(receipt['exit'], code)
        self.assertEqual(receipt['command'], ['controlled'])
        self.assertEqual(receipt['cwd'], str(state.module.APP))
        self.assertEqual((state.out / 'collection.json').read_bytes(), (json.dumps(receipt, indent=2) + '\n').encode())
        self.assertTrue(all(stream.closed for stream in state.streams))

    def test_both_profiles_preserve_fields_modes_bytes_receipts_and_repeat(self):
        for profile, raw in (('coverage', COVERAGE), ('changed', CHANGED)):
            with self.subTest(profile=profile), fixture(raw) as state:
                self.assertEqual(collect(state, profile), 0)
                self.assert_preserved(state, raw)
                self.assertEqual(state.modes, [(state.out / 'collection.log', 'xb'), (state.out / 'collection.json', 'xb'), (state.destination, 'x+b')])
                before = {path.name: path.read_bytes() for path in state.out.iterdir()}
                with self.assertRaises(FileExistsError):
                    collect(state, profile)
                self.assertEqual(len(state.calls), 1)
                self.assertEqual({path.name: path.read_bytes() for path in state.out.iterdir()}, before)

    def test_invalid_general_payloads_fail_preserving_native_zero(self):
        cases = [b'\xff', b'{', b'null', b'[]', b'{}', b'{"data":null}', b'{"data":{}}', b'{"data":[]}', b'{"data":[0]}', b'{"data":[{}]}', b'{"data":[{"totals":[]}]}']
        cases.extend(b'{"data":[{"totals":{"value":' + token + b'}}]}' for token in (b'NaN', b'Infinity', b'-Infinity'))
        for raw in cases:
            with self.subTest(raw=raw), fixture(raw) as state:
                with self.assertRaisesRegex(ValueError, 'Invalid coverage JSON'):
                    collect(state)
                self.assert_preserved(state, raw)

    def test_invalid_changed_payloads_fail_preserving_native_zero(self):
        cases = [b'\xff', b'{', b'null', b'{"data":[]}', b'{"data":[{}]}', b'{"data":[{"files":{}}]}', b'{"data":[{"files":[0]}]}', b'{"data":[{"files":[{}]}]}', b'{"data":[{"files":[{"filename":null}]}]}', b'{"data":[{"files":[{"filename":" "}]}]}', b'{"data":[{"files":[]}]}', b'{"data":[{"files":[{"filename":"other.rs","summary":{}}]}]}', b'{"data":[{"files":[{"filename":"controlled.rs"}]}]}', b'{"data":[{"files":[{"filename":"controlled.rs","summary":[]}]}]}']
        cases.extend(b'{"data":[{"files":[{"filename":"controlled.rs","summary":{"value":' + token + b'}}]}]}' for token in (b'NaN', b'Infinity', b'-Infinity'))
        for raw in cases:
            with self.subTest(raw=raw), fixture(raw) as state:
                with self.assertRaisesRegex(ValueError, 'Invalid changed JSON'):
                    collect(state, 'changed')
                self.assert_preserved(state, raw)

    def test_child_seven_keeps_partial_bytes_and_skips_parser(self):
        with fixture(b'\xffpartial', code=7) as state:
            state.module.parse_coverage_json = mock.Mock(side_effect=AssertionError('parser must not run'))
            self.assertEqual(collect(state), 7)
            self.assert_preserved(state, b'\xffpartial', 7)
            state.module.parse_coverage_json.assert_not_called()

    def test_exception_keeps_partial_bytes_empty_receipt_and_closed_streams(self):
        error = OSError('controlled child failure')
        with fixture(b'\x00\xffpartial', error=error) as state:
            with self.assertRaises(OSError) as caught:
                collect(state)
            self.assertIs(caught.exception, error)
            self.assertEqual(state.destination.read_bytes(), b'\x00\xffpartial')
            self.assertEqual((state.out / 'collection.json').read_bytes(), b'')
            self.assertEqual((state.out / 'collection.log').read_bytes(), DIAGNOSTICS)
            self.assertTrue(all(stream.closed for stream in state.streams))

    def test_receipt_flushed_before_parser_and_destination_not_reopened(self):
        with fixture() as state:
            original = state.module.parse_coverage_json

            def parser(raw, profile, filename):
                self.assertEqual(json.loads((state.out / 'collection.json').read_bytes())['exit'], 0)
                self.assertEqual(raw, COVERAGE)
                return original(raw, profile, filename)

            state.module.parse_coverage_json = parser
            state.block_reads = True
            self.assertEqual(collect(state), 0)
            state.block_reads = False
            self.assert_preserved(state, COVERAGE)

    def test_destination_replacement_does_not_change_fd_verdict(self):
        for raw, replacement, rejected in ((COVERAGE, b'invalid replacement', False), (b'invalid original', COVERAGE, True)):
            with self.subTest(rejected=rejected), fixture(raw) as state:
                child = state.module.subprocess.run
                displaced = state.out / 'displaced-original'

                def replace(command, child=child, displaced=displaced, replacement=replacement, **kwargs):
                    result = child(command, **kwargs)
                    state.destination.rename(displaced)
                    state.destination.write_bytes(replacement)
                    return result

                state.module.subprocess.run = replace
                state.block_reads = True
                if rejected:
                    with self.assertRaises(ValueError):
                        collect(state)
                else:
                    self.assertEqual(collect(state), 0)
                state.block_reads = False
                self.assertEqual(displaced.read_bytes(), raw)
                self.assertEqual(state.destination.read_bytes(), replacement)
                self.assertEqual(json.loads((state.out / 'collection.json').read_bytes())['exit'], 0)
                self.assertTrue(all(stream.closed for stream in state.streams))

    def test_each_destination_collision_kind_blocks_child(self):
        for name in ('collection.log', 'collection.json', 'data.json'):
            for kind in ('file', 'directory', 'live-link', 'dangling-link'):
                with self.subTest(name=name, kind=kind), fixture() as state:
                    path = state.out / name
                    if kind == 'file':
                        path.write_bytes(b'kept\x00\xff')
                    elif kind == 'directory':
                        path.mkdir()
                    else:
                        target = state.root / 'peer'
                        if kind == 'live-link':
                            target.write_bytes(b'peer\x00\xfe')
                        path.symlink_to(target)
                    with self.assertRaises(FileExistsError):
                        collect(state)
                    self.assertEqual(state.calls, [])
                    self.assertEqual(set(state.out.iterdir()), {path})
                    if kind == 'file':
                        self.assertEqual(path.read_bytes(), b'kept\x00\xff')
                    if kind == 'live-link':
                        self.assertEqual(path.read_bytes(), b'peer\x00\xfe')

    def test_reservation_race_each_destination_preserves_peer_and_closes_owned(self):
        for index, name in enumerate(('collection.log', 'collection.json', 'data.json')):
            with self.subTest(name=name), fixture() as state:
                target = state.out / name
                opener = Path.open

                def race(path, mode='r', *args, target=target, opener=opener, **kwargs):
                    if path == target and mode.startswith('x'):
                        with open(path, 'xb') as peer:
                            peer.write(b'peer race\x00\xff')
                    return opener(path, mode, *args, **kwargs)

                with mock.patch.object(Path, 'open', race), self.assertRaises(FileExistsError):
                    collect(state)
                self.assertEqual(state.calls, [])
                self.assertEqual(target.read_bytes(), b'peer race\x00\xff')
                self.assertEqual(len(state.streams), index)
                self.assertTrue(all(stream.closed for stream in state.streams))

    def test_unvalidated_destination_and_no_destination_keep_xb(self):
        with fixture(b'\xffnot json') as state:
            self.assertEqual(state.module.run('collection', ['controlled'], state.destination), 0)
            self.assertTrue(all(mode == 'xb' for _, mode in state.modes))
        with fixture(b'generic\x00\xff') as state:
            self.assertEqual(state.module.run('collection', ['controlled']), 0)
            self.assertTrue(all(mode == 'xb' for _, mode in state.modes))
            self.assertEqual((state.out / 'collection.log').read_bytes(), b'generic\x00\xff')

    def test_actual_report_expression_validates_and_preserves_argv(self):
        with fixture(b'invalid') as state:
            with self.assertRaises(ValueError):
                state.module.report()
            self.assertEqual(state.calls[0][0], ['cargo', 'llvm-cov', 'report', '--locked', '--offline', '--json', '--skip-functions'])
            self.assertEqual(json.loads((state.out / 'coverage-report.json').read_bytes())['exit'], 0)

    def test_actual_exports_validates_changed_json_and_keeps_lcov_separate(self):
        with fixture((CHANGED, b'SF:controlled.rs\nDA:1,1\nend_of_record\n\xff')) as state:
            self.assertIsNone(state.module.exports())
            self.assertEqual(len(state.calls), 2)
            self.assertIn('-format=text', state.calls[0][0])
            self.assertIn('-format=lcov', state.calls[1][0])
            self.assertEqual([mode for path, mode in state.modes if path.suffix in ('.json', '.lcov') and path.name.startswith('coverage-changed.')], ['x+b', 'xb'])
        with fixture(b'invalid changed') as state:
            with self.assertRaises(ValueError):
                state.module.exports()
            self.assertEqual(len(state.calls), 1)
        with fixture(b'partial', code=7) as state:
            with self.assertRaises(SystemExit) as caught:
                state.module.exports()
            self.assertEqual(caught.exception.code, 1)
            self.assertEqual(json.loads((state.out / 'coverage-changed-text.json').read_bytes())['exit'], 7)
            self.assertEqual(len(state.calls), 1)

    def test_shared_consumer_parser_retains_fields_and_rejects_old_bad_payload(self):
        with fixture() as state:
            (state.out / 'coverage.json').write_bytes(COVERAGE)
            (state.out / 'coverage-changed.json').write_bytes(CHANGED)
            self.assertEqual(state.module.consume(), ({'unknown': 'preserved', 'lines': {'covered': 7}}, {'unknown': 'preserved'}))
            (state.out / 'coverage.json').write_bytes(b'{"data":[{}]}')
            with self.assertRaisesRegex(ValueError, 'totals'):
                state.module.consume()
            (state.out / 'coverage.json').write_bytes(COVERAGE)
            (state.out / 'coverage-changed.json').write_bytes(b'{"data":[{"files":[]}]}')
            with self.assertRaisesRegex(ValueError, 'summary'):
                state.module.consume()

    def test_real_format_is_inert_and_accepted_for_both_profiles(self):
        raw = (HERE / 'coverage-format.json.txt').read_bytes()
        filename = json.loads(raw)['data'][0]['files'][0]['filename']
        with fixture(raw) as state:
            self.assertEqual(state.module.parse_coverage_json(raw, 'coverage')['totals']['lines']['covered'], 7)
            self.assertEqual(state.module.parse_coverage_json(raw, 'changed', filename)['files'][0]['filename'], filename)

    def test_string_constants_and_duplicate_semantics_follow_existing_consumer(self):
        with fixture() as state:
            coverage = b'{"data":[{"totals":[],"totals":{"value":"NaN"}}]}'
            changed = b'{"data":[{"files":[{"filename":"controlled.rs","summary":{"chosen":"Infinity"}},{"filename":"controlled.rs","summary":{"chosen":"-Infinity"}}]}]}'
            (state.out / 'coverage.json').write_bytes(coverage)
            (state.out / 'coverage-changed.json').write_bytes(changed)
            self.assertEqual(state.module.consume(), ({'value': 'NaN'}, {'chosen': 'Infinity'}))
            first_invalid = b'{"data":[{"files":[{"filename":"controlled.rs","summary":[]},{"filename":"controlled.rs","summary":{}}]}]}'
            with self.assertRaisesRegex(ValueError, 'summary'):
                state.module.parse_coverage_json(first_invalid, 'changed', FILENAME)

    def test_profile_configuration_rejected_before_child(self):
        with fixture() as state:
            with self.assertRaises(ValueError):
                state.module.run('collection', ['controlled'], json_profile='coverage')
            with self.assertRaises(ValueError):
                state.module.run('collection', ['controlled'], state.destination, json_profile='unknown')
            self.assertEqual(state.calls, [])
            self.assertEqual(list(state.out.iterdir()), [])

    def test_init_retains_first_failure_and_success_order(self):
        for codes, expected, count in (((0, 0), None, 2), ((7, 0), 7, 1), ((0, 7), 7, 2)):
            with self.subTest(codes=codes), fixture(b'ordinary bytes', code=codes) as state:
                if expected is None:
                    state.module.init()
                else:
                    with self.assertRaises(SystemExit) as caught:
                        state.module.init()
                    self.assertEqual(caught.exception.code, expected)
                self.assertEqual(len(state.calls), count)
                self.assertEqual([call[0] for call in state.calls], [['rustc', '-Vv'], ['cargo', '-V']][:count])
                self.assertTrue(all(mode == 'xb' for _, mode in state.modes))

    def test_memory_controller_checks_same_fd_and_raw_exit(self):
        source = SOURCE.read_bytes()
        for raw, code, replacement, rejected in ((COVERAGE, 0, b'invalid replacement', False), (b'invalid', 0, COVERAGE, True), (b'partial\xff', 7, None, False)):
            with self.subTest(code=code, rejected=rejected):
                state = observe(source, raw, code=code, replace_with=replacement)
                self.assertEqual(isinstance(state.exception, ValueError), rejected)
                self.assertTrue(all(stream.closed for stream in state.streams))
                self.assertEqual(json.loads(state.files['/outputs/collection.json']['bytes'])['exit'], code)
                original = state.displaced[0] if replacement is not None else state.files['/outputs/data.json']
                self.assertEqual(original['bytes'], raw)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--preimage', action='store_true')
    options, arguments = parser.parse_known_args()
    if options.preimage:
        SOURCE = HERE / 'backend.preimage.py.txt'
        arguments = ['CoverageTests.test_invalid_general_payloads_fail_preserving_native_zero', 'CoverageTests.test_invalid_changed_payloads_fail_preserving_native_zero', *arguments]
    unittest.main(argv=[__file__, *arguments])
