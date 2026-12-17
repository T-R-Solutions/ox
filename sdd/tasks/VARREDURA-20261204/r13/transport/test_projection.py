"""Pinned source bytes and negative projection/reuse contracts; no legacy execution."""
import ast
import copy
import hashlib
import json
import unittest
from pathlib import Path
from unittest import mock

import projection

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

class ProjectionTests(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.catalog = json.loads((HERE / 'projection-bindings.json').read_bytes())
        projection.validate_catalog(cls.catalog)
        cls.records = cls.catalog['records']
        cls.sources = {r['path']: (ROOT / r['path']).read_bytes() for r in cls.records}

    def test_all_eleven_match_bound_bytes_and_only_twelve_qualified_lines(self):
        self.assertEqual(len(self.records), 11)
        self.assertEqual(sum(len(r['edits']) for r in self.records), 12)
        for record in self.records:
            with self.subTest(path=record['path']):
                raw = self.sources[record['path']]
                snapshot = copy.deepcopy(record)
                delivered = projection.project_python(raw, record)
                self.assertEqual(sha(raw), record['source_sha256'])
                self.assertEqual(sha(delivered), record['delivered_sha256'])
                before, after = (raw.splitlines(keepends=True), delivered.splitlines(keepends=True))
                self.assertEqual(len(before), len(after))
                self.assertEqual([i + 1 for i, pair in enumerate(zip(before, after, strict=True)) if pair[0] != pair[1]], [e['line'] for e in record['edits']])
                self.assertEqual(record, snapshot)

    def test_independent_coordinate_normalization_preserves_remaining_ast(self):
        for record in self.records:
            raw = self.sources[record['path']]
            before, after = (ast.parse(raw), ast.parse(projection.project_python(raw, record)))
            for tree, prefix in ((before, 'before'), (after, 'delivered')):
                for change in record['ast_changes']:
                    line, column, *_ = change[prefix + '_position']
                    matches = [n for n in ast.walk(tree) if isinstance(n, ast.Constant) and (n.lineno, n.col_offset) == (line, column)]
                    self.assertEqual(len(matches), 1)
                    matches[0].value = '[test-normalized scalar]'
            self.assertEqual(ast.dump(before), ast.dump(after), record['path'])

    def test_catalog_contains_no_original_scalar_values(self):
        serialized = json.dumps(self.catalog, ensure_ascii=False)
        for record in self.records:
            tree = ast.parse(self.sources[record['path']])
            for change in record['ast_changes']:
                original = projection._at(tree, change['route']).value
                self.assertNotIn(original, serialized)
        self.assertEqual(len(self.catalog['counter_labels']), 2)

    def test_counter_labels_share_exact_description_hash_map(self):
        record = self.records[-1]
        tree = ast.parse(self.sources[record['path']])
        for change in record['ast_changes']:
            original = projection._at(tree, change['route']).value
            self.assertEqual(projection.project_label(original), change['context']['delivered_label'])
            self.assertEqual(self.catalog['counter_labels'][sha(original.encode())], projection.project_label(original))
        self.assertEqual(projection.project_label('unregistered label'), 'unregistered label')

    def test_catalog_count_identity_and_label_mutations_rejected(self):
        mutations = []
        removed = copy.deepcopy(self.catalog)
        removed['records'].pop()
        mutations.append(removed)
        compensated = copy.deepcopy(self.catalog)
        compensated['records'][-1] = copy.deepcopy(compensated['records'][0])
        mutations.append(compensated)
        extra = copy.deepcopy(self.catalog)
        extra['records'].append(copy.deepcopy(extra['records'][0]))
        mutations.append(extra)
        labels = copy.deepcopy(self.catalog)
        labels['counter_labels'][next(iter(labels['counter_labels']))] = 'wrong'
        mutations.append(labels)
        for catalog in mutations:
            with self.assertRaises(ValueError):
                projection.validate_catalog(catalog)

    def test_record_pin_rejects_path_hash_line_route_kind_and_field_changes(self):
        for record in self.records:
            for field in ('path', 'source_sha256', 'delivered_sha256'):
                forged = copy.deepcopy(record)
                forged[field] += 'changed'
                with self.assertRaisesRegex(ValueError, 'immutable pin'):
                    projection.project_python(self.sources[record['path']], forged)
            for mutation in ('line', 'before_sha256', 'delivered_line', 'duplicate_edit'):
                forged = copy.deepcopy(record)
                if mutation == 'line':
                    forged['edits'][0]['line'] += 1
                elif mutation == 'before_sha256':
                    forged['edits'][0]['before_sha256'] = '0' * 64
                elif mutation == 'delivered_line':
                    forged['edits'][0]['delivered_line'] += 'operation()\n'
                else:
                    forged['edits'].append(copy.deepcopy(forged['edits'][0]))
                with self.assertRaisesRegex(ValueError, 'immutable pin'):
                    projection.project_python(self.sources[record['path']], forged)
            if record['ast_changes']:
                for mutation in ('route', 'kind', 'position', 'field'):
                    forged = copy.deepcopy(record)
                    change = forged['ast_changes'][0]
                    if mutation == 'route':
                        change['route'][0][1] += 1
                    elif mutation == 'kind':
                        change['kind'] = 'operational_argument'
                    elif mutation == 'position':
                        change['before_position'][1] += 1
                    else:
                        change['context']['field_key'] = 'argv'
                    with self.assertRaisesRegex(ValueError, 'immutable pin'):
                        projection.project_python(self.sources[record['path']], forged)

    def test_original_operational_change_rehashed_locally_still_fails_record_pin(self):
        for record in self.records:
            raw = self.sources[record['path']] + b'\noperation_changed()\n'
            with self.assertRaisesRegex(ValueError, 'Original source'):
                projection.project_python(raw, record)
            forged = copy.deepcopy(record)
            forged['source_sha256'] = sha(raw)
            lines = raw.splitlines(keepends=True)
            for edit in forged['edits']:
                lines[edit['line'] - 1] = edit['delivered_line'].encode()
            forged['delivered_sha256'] = sha(b''.join(lines))
            with self.assertRaisesRegex(ValueError, 'immutable pin'):
                projection.project_python(raw, forged)

    def test_layer_checks_reject_line_hash_duplicate_coordinate_and_delivered_digest(self):
        record = self.records[0]
        raw = self.sources[record['path']]
        mutations = []
        line = copy.deepcopy(record)
        line['edits'][0]['before_sha256'] = '0' * 64
        mutations.append(line)
        duplicate = copy.deepcopy(record)
        duplicate['edits'].append(copy.deepcopy(duplicate['edits'][0]))
        mutations.append(duplicate)
        position = copy.deepcopy(record)
        position['ast_changes'][0]['delivered_position'][0] += 1
        mutations.append(position)
        digest = copy.deepcopy(record)
        digest['delivered_sha256'] = '0' * 64
        mutations.append(digest)
        for forged in mutations:
            with self.assertRaises(ValueError):
                projection._project_checked(raw, forged)

    def test_ast_layer_rejects_operational_key_keyword_counter_and_comment_edits(self):
        value = next(r for r in self.records if any(c['kind'] == 'dict_value' and c['context']['field_key'] == 'execution' for c in r['ast_changes']))
        keyword = next(r for r in self.records if any(c['kind'] == 'configuration_keyword' for c in r['ast_changes']))
        counter = self.records[-1]
        comment = next(r for r in self.records if 'comment' in r)
        for record, before, after in ((value, 'execution', 'operation'), (keyword, 'authorization', 'operation_arg'), (counter, ': 20', ': 21'), (comment, None, 'operational_call()\n')):
            forged = copy.deepcopy(record)
            line = forged['edits'][0]['delivered_line']
            forged['edits'][0]['delivered_line'] = line.replace(before, after) if before else after
            self.assertNotEqual(line, forged['edits'][0]['delivered_line'])
            raw = self.sources[record['path']]
            lines = raw.splitlines(keepends=True)
            for edit in forged['edits']:
                lines[edit['line'] - 1] = edit['delivered_line'].encode()
            forged['delivered_sha256'] = sha(b''.join(lines))
            with self.assertRaises((ValueError, SyntaxError)):
                projection._project_checked(raw, forged)

    def test_projection_has_no_file_effects_with_preloaded_sources(self):
        with mock.patch('builtins.open', side_effect=AssertionError('file access')), mock.patch.object(Path, 'open', side_effect=AssertionError('file access')):
            projection.validate_catalog(self.catalog)
            for record in self.records:
                self.assertEqual(sha(projection.project_python(self.sources[record['path']], record)), record['delivered_sha256'])

class ReuseTests(unittest.TestCase):

    def setUp(self):
        self.source = b'value = 1\n'
        self.delivered = b'value = 2\n'
        self.row = dict(path='source/module.py', role='material', source_sha256=sha(self.source), sha256=sha(self.delivered), bytes=len(self.delivered), projection='declared', changed_lines=[1], line_counts=[1, 1], line_mapping_limit='line metadata')

    def reuse(self, row=None, path=None, source=None, delivered=None, role='oracle', expected=None):
        return projection.qualify_reuse(self.row if row is None else row, self.row['path'] if path is None else path, self.source if source is None else source, self.delivered if delivered is None else delivered, role, expected)

    def test_additional_roles_preserve_primary_metadata_bytes_and_input(self):
        snapshot = copy.deepcopy(self.row)
        result = self.reuse(expected=sha(self.source))
        self.assertEqual(result['role'], 'material')
        self.assertEqual(result['roles'], ['material', 'oracle'])
        self.assertEqual({k: v for k, v in result.items() if k != 'roles'}, self.row)
        result['changed_lines'].append(2)
        self.assertEqual(self.row, snapshot)
        merged = self.reuse(row=self.reuse())
        self.assertEqual(merged['roles'], ['material', 'oracle'])

    def test_source_delivered_identity_digest_size_and_expected_source_conflicts(self):
        for field, value in (('path', 'other.py'), ('source_sha256', '0' * 64), ('sha256', '0' * 64), ('bytes', len(self.delivered) + 1), ('bytes', True)):
            row = copy.deepcopy(self.row)
            row[field] = value
            with self.assertRaises(ValueError):
                self.reuse(row=row)
        for options in ({'path': 'other.py'}, {'source': b'value = 3\n'}, {'delivered': b'value = 3\n'}, {'expected': '0' * 64}):
            with self.assertRaises(ValueError):
                self.reuse(**options)
        forged = copy.deepcopy(self.row)
        forged['source_sha256'] = sha(b'value = 3\n')
        with self.assertRaises(ValueError):
            self.reuse(row=forged, source=b'value = 3\n', expected=sha(self.source))

    def test_roles_schema_and_relative_member_conflicts_fail_closed(self):
        for path in ('', '.', '/source/module.py', '../source.py', 'source/../module.py', 'source//module.py', 'source\\module.py'):
            with self.assertRaises(ValueError):
                self.reuse(path=path)
        for role in ('unknown-role', '', [], None):
            with self.assertRaises(ValueError):
                self.reuse(role=role)
        for roles in ([], ['oracle'], ['material', 'material'], ['material', 'unknown-role']):
            row = copy.deepcopy(self.row)
            row['roles'] = roles
            with self.assertRaises(ValueError):
                self.reuse(row=row)
        row = copy.deepcopy(self.row)
        row['unqualified'] = True
        with self.assertRaises(ValueError):
            self.reuse(row=row)

    def test_unprojected_source_digest_fallback_only_for_identical_bytes(self):
        row = {key: value for key, value in self.row.items() if key != 'source_sha256'}
        with self.assertRaises(ValueError):
            self.reuse(row=row)
        result = self.reuse(row=row, source=self.delivered)
        self.assertEqual(result['sha256'], sha(self.delivered))
if __name__ == '__main__':
    unittest.main()
