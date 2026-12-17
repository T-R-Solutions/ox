"""Candidate input cannot grant access beyond the fixed twelve-source envelope."""

import copy
import importlib.util
import json
import sys
import unittest
from pathlib import Path
from unittest import mock

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
SPEC = importlib.util.spec_from_file_location('bandit_scope_subject', HERE / 'qualify.py')
SUBJECT = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(SUBJECT)
# Only the nominated candidate is read as a fixture; historical sources are never loaded.
CANDIDATE_BYTES = (HERE.parent / 'allocator-candidate.json').read_bytes()
CANDIDATE = json.loads(CANDIDATE_BYTES)
REPO = Path('/synthetic/repository')
PACKET = Path('/synthetic/packet')
SOURCE = Path('/synthetic/output')


def altered_filename(value):
    candidate = copy.deepcopy(CANDIDATE)
    candidate['results'][0]['filename'] = value
    return candidate


class ScopeTests(unittest.TestCase):
    def reject_before_source_io(self, candidate):
        with mock.patch.object(SUBJECT, 'regular', side_effect=AssertionError('source read forbidden')) as read:
            with mock.patch.object(SUBJECT, 'copy_file', side_effect=AssertionError('source copy forbidden')) as copy_file:
                with self.assertRaises(ValueError):
                    SUBJECT.copy_candidate_sources(REPO, PACKET, SOURCE, candidate)
        read.assert_not_called()
        copy_file.assert_not_called()

    def test_valid_input_keeps_twelve_nominal_sources_and_thirteen_sites(self):
        names = SUBJECT.candidate_source_names(CANDIDATE)
        self.assertEqual(len(names), 12)
        self.assertEqual(len(SUBJECT.EXPECTED_SITES), 13)
        self.assertEqual(set(names), SUBJECT.EXPECTED_SOURCES)
        permitted = {base / name for base in (REPO, PACKET) for name in names}

        def read(path):
            self.assertIn(path, permitted)
            return b'synthetic equal source bytes'

        with mock.patch.object(SUBJECT, 'regular', side_effect=read) as reading:
            with mock.patch.object(SUBJECT, 'copy_file', return_value={'synthetic': True}) as copying:
                observed, rows = SUBJECT.copy_candidate_sources(REPO, PACKET, SOURCE, CANDIDATE)
        self.assertEqual(observed, names)
        self.assertEqual(len(rows), 12)
        self.assertEqual(reading.call_count, 24)
        self.assertEqual(copying.call_args_list, [mock.call(REPO / name, SOURCE / name) for name in names])

    def test_traversal_absolute_and_other_paths_never_reach_source_io(self):
        valid = CANDIDATE['results'][0]['filename']
        attacks = ('/project/../outside-fixture.py', '/synthetic/outside-fixture.py',
                   '../outside-fixture.py', '/project/synthetic/other.py',
                   valid.replace('/r10/', '/r10/../r10/'),
                   valid.replace('/project/', '/project//', 1),
                   valid.replace('/project/', '/project/./', 1),
                   valid.replace('/project/', '//project/', 1))
        for attack in attacks:
            with self.subTest(filename=attack):
                self.reject_before_source_io(altered_filename(attack))

    def test_unexpected_duplicate_coordinate_never_reaches_source_io(self):
        candidate = copy.deepcopy(CANDIDATE)
        candidate['results'][0] = copy.deepcopy(candidate['results'][1])
        self.reject_before_source_io(candidate)

    def test_changed_coordinates_and_boolean_position_are_rejected(self):
        for key, value in (('line_number', 1), ('col_offset', True), ('end_col_offset', '78')):
            with self.subTest(key=key):
                candidate = copy.deepcopy(CANDIDATE)
                candidate['results'][0][key] = value
                self.reject_before_source_io(candidate)

    def test_different_classification_is_rejected(self):
        for key, value in (('test_id', 'B603'), ('issue_severity', 'LOW'),
                           ('issue_confidence', 'HIGH'), ('test_name', 'synthetic'),
                           ('issue_text', 'synthetic changed finding'), ('issue_cwe', {'id': True})):
            with self.subTest(key=key):
                candidate = copy.deepcopy(CANDIDATE)
                candidate['results'][0][key] = value
                self.reject_before_source_io(candidate)

    def test_missing_added_or_malformed_results_are_rejected(self):
        candidates = [None, {}, {'results': {}}, {'results': [None] * 13}]
        for direction in (-1, 1):
            candidate = copy.deepcopy(CANDIDATE)
            if direction < 0:
                candidate['results'].pop()
            else:
                candidate['results'].append(copy.deepcopy(candidate['results'][0]))
            candidates.append(candidate)
        for candidate in candidates:
            with self.subTest(candidate_type=type(candidate).__name__):
                self.reject_before_source_io(candidate)

    def test_candidate_identity_is_fixed_and_changed_bytes_block(self):
        self.assertEqual(SUBJECT.digest(CANDIDATE_BYTES), SUBJECT.CANDIDATE_SHA256)
        with mock.patch.object(SUBJECT, 'regular', return_value=CANDIDATE_BYTES) as reading:
            self.assertEqual(SUBJECT.load_candidate(REPO), CANDIDATE)
        reading.assert_called_once_with(REPO / SUBJECT.CANDIDATE_PATH)
        with mock.patch.object(SUBJECT, 'regular', return_value=CANDIDATE_BYTES + b'\n') as reading:
            with self.assertRaisesRegex(ValueError, 'bytes changed'):
                SUBJECT.load_candidate(REPO)
        reading.assert_called_once_with(REPO / SUBJECT.CANDIDATE_PATH)

    def test_main_rejects_changed_input_before_runtime_or_fixture_access(self):
        invalid = json.dumps(altered_filename('/project/../outside-fixture.py')).encode()
        args = ['qualify.py', '--repo', str(REPO), '--packet', str(PACKET), '--output', str(SOURCE)]
        with mock.patch.object(sys, 'argv', args), mock.patch.object(SUBJECT, 'regular', return_value=invalid) as reading:
            with mock.patch.object(SUBJECT, 'files', side_effect=AssertionError('runtime discovery forbidden')) as files:
                with mock.patch.object(SUBJECT, 'copy_file', side_effect=AssertionError('copy forbidden')) as copying:
                    with mock.patch.object(SUBJECT.tempfile, 'mkdtemp', side_effect=AssertionError('fixture allocation forbidden')) as temporary:
                        with self.assertRaisesRegex(ValueError, 'bytes changed'):
                            SUBJECT.main()
        reading.assert_called_once_with(REPO / SUBJECT.CANDIDATE_PATH)
        files.assert_not_called()
        copying.assert_not_called()
        temporary.assert_not_called()


if __name__ == '__main__':
    unittest.main(verbosity=2)
