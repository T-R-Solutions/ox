"""Verify current backend source/fixture scope and retained notices, no benchmark."""
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
IMPL = HERE.parent / 'implementation'
CURRENT = Path('/tmp/ox-f0-r5-candidate-D14')
BASE = Path('/tmp/ox-f0-r5-candidate-D13')
CONTROL = Path('/tmp/ox-f0-r4-candidate-D12')


def read(path):
    assert all(not p.is_symlink() for p in [path, *path.parents])
    return path.read_bytes()


def main():
    material = json.loads(read(IMPL / 'D14-backend-impact.json'))
    rows = material['source_inputs']
    assert len(rows) == 129
    differences_control = []
    for row in rows:
        path = Path(row['D14_path'])
        assert path.is_relative_to(CURRENT)
        relative = path.relative_to(CURRENT)
        assert str(relative) == row['relative']
        raw = read(path)
        assert hashlib.sha256(raw).hexdigest() == row['D14_sha256']
        assert raw == read(BASE / relative)
        if raw != read(CONTROL / relative):
            differences_control.append(str(relative))
    assert differences_control == ['application/Cargo.toml']
    fixtures = material['fixtures']
    assert len(fixtures) == 6
    for name, row in fixtures.items():
        path = Path(row['D14_path'])
        assert path == CURRENT / 'frozen' / name
        raw = read(path)
        assert hashlib.sha256(raw).hexdigest() == row['D14_sha256']
        assert raw == read(BASE / 'frozen' / name) == read(CONTROL / 'frozen' / name)
    notices = ['iced_tiny_skia-0.14.0/LICENSE', 'tiny-skia-0.11.4/LICENSE']
    assert all(read(CURRENT / path) == read(CONTROL / path) for path in notices)
    result = {'status': 'BACKEND_IMPACT_NOTICES_CHECKED', 'backend_source_rows': len(rows),
              'all_rows_byte_equal_D13': True, 'rows_different_from_D12': differences_control,
              'six_fixtures_byte_equal_D13_and_D12': sorted(fixtures), 'notices_byte_equal_qualified_D12': notices,
              'method': 'Current bytes for every explicitly listed backend source compared with D13/D12 and recorded manifest, six frozen fixture executables compared directly, renderer/tiny-skia LICENSE bytes compared to D12. Graph/reachability checked separately.',
              'limits': 'No fresh backend/history benchmark, online advisory review or independent legal opinion. Renderer profile differs from D12 as declared. No universal absence of linker effects claimed. Canonical 0.14.1 notice remains unresolved; licensed candidate source does not resolve it.'}
    (HERE / 'D14-impact-independent.json').write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
