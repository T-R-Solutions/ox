"""Bind final named variants to explicit pre/post source and frozen manifests."""
import argparse
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
IMPL = HERE.parent / 'implementation'


def read(path):
    assert all(not p.is_symlink() for p in [path, *path.parents])
    return path.read_bytes()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('variant', choices=('D13', 'D14'))
    args = parser.parse_args()
    base = 'D12P' if args.variant == 'D13' else 'D13'
    prefix = '' if base == 'D12P' else base + '-'
    old_root = Path('/tmp/ox-f0-r5-candidate-' + base)
    root = Path('/tmp/ox-f0-r5-candidate-' + args.variant)
    old = json.loads(read(IMPL / (prefix + 'pre-build-inputs.json')))
    current = json.loads(read(IMPL / (args.variant + '-pre-build-inputs.json')))
    post = json.loads(read(IMPL / (args.variant + '-post-build-bindings.json')))
    assert len(old) == len(current) == 389 and post['source_inputs'] == current
    changed = []
    for name, digest in current.items():
        path = Path(name)
        assert path.is_relative_to(root)
        previous = old_root / path.relative_to(root)
        assert str(previous) in old
        before, after = read(previous), read(path)
        assert hashlib.sha256(before).hexdigest() == old[str(previous)]
        assert hashlib.sha256(after).hexdigest() == digest
        if before != after:
            changed.append(str(path.relative_to(root)))
    assert changed == ['iced_tiny_skia-0.14.0/src/engine.rs', 'iced_tiny_skia-0.14.0/src/f0_repaint.rs']
    artifacts = []
    for candidate, directory_prefix in ((old_root, prefix), (root, args.variant + '-')):
        artifact = json.loads(read(IMPL / (directory_prefix + 'artifact.json')))
        for key in ('app_binary', 'native_test_binary', 'renderer_test_binary'):
            path = Path(artifact[key])
            assert path.is_relative_to(candidate / 'frozen')
            assert hashlib.sha256(read(path)).hexdigest() == artifact[key + '_sha256']
        for name, digest in artifact['binary_sha256'].items():
            assert '/' not in name
            assert hashlib.sha256(read(candidate / 'frozen' / name)).hexdigest() == digest
        artifacts.append(artifact)
    fixture_names = [name for name in artifacts[0]['binary_sha256'] if name != 'ox']
    assert len(fixture_names) == 6
    assert all(read(old_root / 'frozen' / name) == read(root / 'frozen' / name) for name in fixture_names)
    assert artifacts[0]['test_binary'] == artifacts[1]['test_binary']
    assert artifacts[0]['test_binary_sha256'] == artifacts[1]['test_binary_sha256']
    old_engine = read(old_root / 'iced_tiny_skia-0.14.0/src/engine.rs').decode()
    engine = read(root / 'iced_tiny_skia-0.14.0/src/engine.rs').decode()
    def d2_reference(source):
        start = source.index('    pub(crate) fn draw_quad_reference(')
        return source[start:source.index('\n    pub fn draw_primitive', start)]
    assert d2_reference(old_engine) == d2_reference(engine)
    old_tests = read(old_root / 'iced_tiny_skia-0.14.0/src/f0_repaint.rs')
    assert read(root / 'iced_tiny_skia-0.14.0/src/f0_repaint.rs').startswith(old_tests)
    if args.variant == 'D14':
        start = old_engine.index('    pub fn draw_quad(')
        body = old_engine[start:old_engine.index('\n    #[cfg(test)]\n    pub(crate) fn draw_quad_reference', start)]
        start = engine.index('    pub(crate) fn draw_quad_d13_reference(')
        copied = engine[start:engine.index('\n    #[cfg(test)]\n    pub(crate) fn draw_quad_reference', start)]
        assert body.replace('    pub fn draw_quad(', '    pub(crate) fn draw_quad_d13_reference(', 1) == copied
    result = {'status': 'CURRENT_CANDIDATE_SOURCES_FROZEN_CHECKED', 'variant': args.variant,
              'base': base, 'current_sources_pre_post': 389, 'unchanged_source_paths': 387,
              'changed_paths': changed, 'base_tests_preserved_by_exact_prefix': True,
              'D2_draw_quad_reference_body_unchanged': True,
              'D13_draw_quad_literal_reference_exact': args.variant == 'D14',
              'frozen_app_native_renderer_current': True, 'fixtures_byte_identical': fixture_names,
              'collector_binding_equal': True,
              'method': 'Read only every explicit pre/post manifest path, hash current bytes, compare both variants and exact reference method bodies, test-source prefix, frozen executables and six fixture binaries.',
              'limits': 'No independent rebuild, no collector external-byte read by this script and no GUI claim. Oracle adequacy and runtime replay assessed separately.'}
    (HERE / (args.variant + '-bindings-independent.json')).write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
