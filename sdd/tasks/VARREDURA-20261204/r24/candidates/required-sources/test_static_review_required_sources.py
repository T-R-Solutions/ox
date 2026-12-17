"""Observe required review membership with finite copies and a preflight sentinel."""

import copy
import hashlib
import importlib.util
import json
import stat
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[5]
PACKET = Path('/tmp/ox-r24-allocator-review-vlf69afq')
COHORT = {
    'sdd/tasks/VARREDURA-20261204/r10/r5-preservation/prepare_readonly.py': 'f06142601a0cba626190f3f882d4fb7d74cd5c20f8cf11982f1002e5078cac27',
    'sdd/tasks/VARREDURA-20261204/r10/r5-preservation/test_preservation.py': '4f9f49868c7530031c9c2bcf9feb4927d8c57d716b7132854ee1cc35d02d7125',
    'sdd/tasks/VARREDURA-20261204/r6/gitleaks/prepare_readonly_corpus.py': '9ba425b7b740273361cc68cd0b79bf4794e8c7117f56780f32ae6ba2074cf483',
    'sdd/tasks/VARREDURA-20261204/r6/test-loader/check_loader_scanners.py': 'edfa926892f6508a09b7c9f0feab61b1c8c9c6e8626932339917b6ed29d0ebcc',
    'sdd/tasks/VARREDURA-20261204/r6/wayland-helpers/prepare_readonly_helpers.py': '23fc62241f0230a75f468e60a6f43c7d4f8e2c31d1e7b72cd1d5498b1fc7c00e',
    'sdd/tasks/VARREDURA-20261204/r7/desktop-commands/prepare_readonly_oracle.py': 'cb5553af2b8ea2263a4484db5ac4f3832506d6d9871cb7ed6290866aaea17d9f',
    'sdd/tasks/VARREDURA-20261204/r7/desktop-commands/test_desktop_commands.py': '5f28482817830a46dfc594e3b9fe3cdab8baf20f198e0bf6677e3f42248ff7c2',
    'sdd/tasks/VARREDURA-20261204/r8/run-preservation/test_runs.py': '52ca43daf5c49af8b66c8bbde9c8ce56133953e427b26834163610807c09940b',
    'sdd/tasks/VARREDURA-20261204/r8/rustfmt/prepare_readonly.py': '143585485f47cc89e9e5884c6a852732404459744c7eea2da46205900697cba5',
    'sdd/tasks/VARREDURA-20261204/r8/rustfmt/test_rustfmt.py': 'e539a8a4fc7e8b084d7e8b37c52d0f20e6b80892f47b2285f457eec17300a5f0',
    'sdd/tasks/VARREDURA-20261204/r9/runtime-comparison/prepare_readonly.py': 'e3cb182239fc3a94be5d2b442248f0ad2afc0bc7a953d65fb7ef5ce1552ebd74',
    'sdd/tasks/VARREDURA-20261204/r9/runtime-comparison/test_comparison.py': 'c139d4308d8b65530a9565f3b08519de50daec47b9371559f72479de6f343359',
}
BASELINE = 'scripts/config/native/bandit/bandit-baseline.json'
ORIGINAL_BASELINE_SHA = 'aee670e6aee3ba70498aaa010df81d8c8ddca1cb586e1f36d484b6909546250a'
PROPOSED_BASELINE_SHA = '2fde0cff8e6f95200b9f88dbd36e7e529f3643c977e1ffbdebb3a12e09964e22'
SHELL = '''source "$1/scripts/lib/common.sh"
source "$1/scripts/lib/registry.sh"
source "$1/scripts/lib/backends.sh"
ROOT=$1
CONFIG='' RULE=''
fail_check() { REASON_CODE=$1; shift; REASON=$*; exit 1; }
trap 'rc=$?; printf "%s|%s|%s\\n" "$rc" "${REASON_CODE:-}" "${REASON:-}" >&2' EXIT
native_command() { printf 'PREFLIGHT_PASSED\\n'; exit 73; }
if [[ $2 == schema ]]; then catalog_load; printf 'SCHEMA_ACCEPTED\\n'; exit 73; fi
run_toolbox "$2" "$1" "$1/out" /unused /unused
'''


def digest(data):
    return hashlib.sha256(data).hexdigest()


def regular(path):
    for ancestor in reversed(path.absolute().parents):
        if not stat.S_ISDIR(ancestor.lstat().st_mode):
            raise ValueError('Nonphysical input ancestor')
    if not stat.S_ISREG(path.lstat().st_mode):
        raise ValueError('Nonregular input')
    return path.read_bytes()


def load_support():
    path = ROOT / 'scripts/tests/support.py'
    data = regular(path)
    if digest(data) != '4da516cedc3c116eb84b18eb18ff84804e9b1b2d06523892074c7b86f96c114b':
        raise ValueError('Support bytes changed')
    spec = importlib.util.spec_from_file_location('required_sources_support', path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


SUPPORT = load_support()


class RequiredSourcesTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory(prefix='ox-required-sources-')
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.copy_fixture(self.root)

    def copy_fixture(self, root):
        # Every copy is nominated; no directory copier, discovery or history is used.
        selected = {
            'scripts/lib/common.sh': ROOT / 'scripts/lib/common.sh',
            'scripts/lib/backends.sh': HERE / 'backends.sh',
            'scripts/lib/registry.sh': HERE / 'registry.sh',
            'scripts/config/automation.json': HERE / 'automation.json',
            BASELINE: ROOT / BASELINE,
            'scripts/config/native/bandit/bandit.ini': ROOT / 'scripts/config/native/bandit/bandit.ini',
            'scripts/config/native/bandit/bandit.yaml': ROOT / 'scripts/config/native/bandit/bandit.yaml',
        }
        for name, origin in selected.items():
            data = regular(origin)
            target = root / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(data)
        if digest(regular(root / BASELINE)) != ORIGINAL_BASELINE_SHA:
            raise ValueError('Current baseline changed')
        for name, expected in COHORT.items():
            data = regular(PACKET / name)
            if digest(data) != expected:
                raise ValueError('Nominated source bytes changed')
            target = root / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(data)
        catalog = root / 'scripts/config/automation.json'
        data = json.loads(regular(catalog))
        # Deliberate fixture projection: only the named Bandit baseline policy is
        # present. Source pins remain unchanged, including all optional entries.
        data['reviews']['static']['policy_files'] = {BASELINE: ORIGINAL_BASELINE_SHA}
        catalog.write_text(json.dumps(data))

    def catalog(self):
        return json.loads((self.root / 'scripts/config/automation.json').read_bytes())

    def save(self, data):
        (self.root / 'scripts/config/automation.json').write_text(json.dumps(data))

    def observe(self, mode='bandit', root=None):
        root = self.root if root is None else root
        return subprocess.run(['/bin/bash', '-c', SHELL, '_', str(root), mode],
                              env=SUPPORT.environment(HOME=str(root), TMPDIR=str(root)),
                              cwd=root, capture_output=True, timeout=30, check=False)

    def assert_passes(self, mode='bandit', root=None):
        result = self.observe(mode, root)
        self.assertEqual(result.returncode, 73, result.stderr)
        self.assertIn(b'SCHEMA_ACCEPTED' if mode == 'schema' else b'PREFLIGHT_PASSED', result.stdout)

    def assert_blocked(self, reason, mode='bandit'):
        result = self.observe(mode)
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn(reason.encode(), result.stderr)
        self.assertNotIn(b'PREFLIGHT_PASSED', result.stdout)

    def test_catalog_delta_is_only_required_names_reviewed_pins_and_fixture_binding(self):
        original = json.loads(regular(HERE / 'automation.json.original.txt'))
        candidate = json.loads(regular(HERE / 'automation.json'))
        review = candidate['reviews']['static']
        self.assertEqual(review['required_sources'], {'bandit': list(COHORT)})
        for name, expected in COHORT.items():
            self.assertEqual(review['sources'][name], expected)
        new_names = set(review['sources']) - set(original['reviews']['static']['sources'])
        self.assertEqual(len(new_names), 7)
        for name in new_names:
            self.assertIn(name, COHORT)
            del review['sources'][name]
        fixture = 'scripts/tests/test_backends.py'
        self.assertEqual(review['sources'][fixture], digest(regular(HERE / 'test_backends.py')))
        self.assertEqual(original['reviews']['static']['sources'][fixture],
                         digest(regular(HERE / 'test_backends.py.original.txt')))
        review['sources'][fixture] = original['reviews']['static']['sources'][fixture]
        del review['required_sources']
        self.assertEqual(candidate, original)
        self.assertEqual(review['policy_files'][BASELINE], ORIGINAL_BASELINE_SHA)

    def test_valid_current_and_proposed_baseline_preflights(self):
        self.assert_passes('schema')
        self.assert_passes()
        proposed = regular(PACKET / 'proposed-bandit-baseline.json')
        self.assertEqual(digest(proposed), PROPOSED_BASELINE_SHA)
        (self.root / BASELINE).write_bytes(proposed)
        catalog = self.catalog()
        catalog['reviews']['static']['policy_files'][BASELINE] = PROPOSED_BASELINE_SHA
        self.save(catalog)
        self.assert_passes()

    def test_each_of_twelve_absent_sources_blocks_before_native(self):
        for name in COHORT:
            with self.subTest(path=name):
                path = self.root / name
                data = path.read_bytes()
                path.unlink()
                self.assert_blocked('INPUT_INVALID')
                path.write_bytes(data)

    def test_each_of_twelve_changed_sources_blocks_before_native(self):
        for name in COHORT:
            with self.subTest(path=name):
                path = self.root / name
                data = path.read_bytes()
                path.write_bytes(data + b'\n# unreviewed fixture mutation\n')
                self.assert_blocked('INPUT_INVALID')
                path.write_bytes(data)

    def test_new_same_class_call_is_blocked_before_continuation(self):
        path = self.root / next(iter(COHORT))
        path.write_bytes(path.read_bytes() + b'\nimport tempfile\nUNREVIEWED = tempfile.mkdtemp(dir="/tmp")\n')
        self.assert_blocked('INPUT_INVALID')

    def test_optional_absence_and_ruff_missing_cohort_preserve_continuation(self):
        data = self.catalog()
        data['reviews']['static']['sources']['scripts/optional-fixture.py'] = digest(b'optional bytes')
        self.save(data)
        self.assert_passes()
        optional = self.root / 'scripts/optional-fixture.py'
        peer = self.root / 'optional-peer.py'
        peer.write_bytes(b'optional bytes')
        optional.symlink_to(peer)
        self.assert_passes()
        self.assert_passes('ruff')
        (self.root / next(iter(COHORT))).unlink()
        self.assert_passes('ruff')
        self.assert_blocked('INPUT_INVALID')

    def test_invalid_required_lists_are_refused_by_catalog_and_snapshot(self):
        original = self.catalog()
        first = next(iter(COHORT))
        lists = (None, [], {}, [first, first], ['../outside.py'], ['/synthetic/outside.py'],
                 ['scripts/./a.py'], ['scripts//a.py'], ['scripts/a.txt'], ['scripts/a\\b.py'],
                 ['scripts/a\nb.py'], ['scripts/a\x7f.py'], [1], ['scripts/unpinned.py'])
        for required in lists:
            with self.subTest(required=required):
                data = copy.deepcopy(original)
                data['reviews']['static']['required_sources'] = {'bandit': required}
                self.save(data)
                self.assert_blocked('POLICY_INVALID')
                result = self.observe('schema')
                self.assertEqual(result.returncode, 2, result.stderr)
                self.assertNotIn(b'SCHEMA_ACCEPTED', result.stdout)
        self.save(original)

    def test_missing_extra_selector_or_pin_and_bad_digest_are_refused(self):
        original = self.catalog()
        cases = []
        data = copy.deepcopy(original)
        del data['reviews']['static']['required_sources']
        cases.append(data)
        data = copy.deepcopy(original)
        data['reviews']['static']['required_sources']['ruff'] = [next(iter(COHORT))]
        cases.append(data)
        data = copy.deepcopy(original)
        del data['reviews']['static']['sources'][next(iter(COHORT))]
        cases.append(data)
        data = copy.deepcopy(original)
        data['reviews']['static']['sources'][next(iter(COHORT))] = 'invalid'
        cases.append(data)
        for data in cases:
            with self.subTest(review=data['reviews']['static']):
                self.save(data)
                self.assert_blocked('POLICY_INVALID')
                self.assertEqual(self.observe('schema').returncode, 2)
        self.save(original)

    def test_required_source_pin_cannot_be_shadowed_by_a_policy_entry(self):
        name = next(iter(COHORT))
        path = self.root / name
        changed = path.read_bytes() + b'\n# unreviewed replacement\n'
        path.write_bytes(changed)
        data = self.catalog()
        data['reviews']['static']['policy_files'][name] = digest(changed)
        self.save(data)
        self.assert_blocked('INPUT_INVALID')

    def test_duplicate_json_members_are_rejected_before_source_preflight(self):
        catalog = self.root / 'scripts/config/automation.json'
        data = self.catalog()
        raw = json.dumps(data)
        self.assertEqual(raw.count('"required_sources":'), 1)
        duplicate = raw.replace('"required_sources":', '"required_sources": {}, "required_sources":', 1)
        catalog.write_text(duplicate)
        self.assert_blocked('POLICY_INVALID')
        self.assertEqual(self.observe('schema').returncode, 2)

    def test_policy_missing_modified_and_required_symlink_remain_blocked(self):
        policy = self.root / BASELINE
        saved = policy.read_bytes()
        policy.write_bytes(saved + b'\n')
        self.assert_blocked('INPUT_INVALID')
        policy.unlink()
        self.assert_blocked('POLICY_INVALID')
        policy.write_bytes(saved)
        required = self.root / next(iter(COHORT))
        saved = required.read_bytes()
        peer = self.root / 'peer.py'
        peer.write_bytes(saved)
        required.unlink()
        required.symlink_to(peer)
        self.assert_blocked('INPUT_INVALID')
        required.unlink()
        required.write_bytes(saved)
        parent = required.parent
        peer_directory = parent.with_name(parent.name + '-peer')
        parent.rename(peer_directory)
        parent.symlink_to(peer_directory, target_is_directory=True)
        self.assert_blocked('INPUT_INVALID')

    def test_backend_fixture_uses_explicit_synthetic_required_list(self):
        spec = importlib.util.spec_from_file_location('required_backend_fixture', HERE / 'test_backends.py')
        module = importlib.util.module_from_spec(spec)
        with mock.patch.dict(sys.modules, {'support': SUPPORT}):
            spec.loader.exec_module(module)
        fixture = module.Backends('test_all_aliases_native_exits_and_measurements')
        try:
            with mock.patch.object(SUPPORT, 'copy_scripts_fixture', side_effect=self.copy_fixture) as copy_fixture:
                fixture.setUp()
            copy_fixture.assert_called_once_with(fixture.root)
            catalog = json.loads((fixture.root / 'scripts/config/automation.json').read_bytes())
            self.assertEqual(catalog['reviews']['static']['required_sources'], {'bandit': ['scripts/probe.py']})
            self.assertEqual(catalog['reviews']['static']['sources']['scripts/probe.py'],
                             digest((fixture.root / 'scripts/probe.py').read_bytes()))
            self.assert_passes(root=fixture.root)
        finally:
            fixture.doCleanups()


if __name__ == '__main__':
    unittest.main(verbosity=2)
