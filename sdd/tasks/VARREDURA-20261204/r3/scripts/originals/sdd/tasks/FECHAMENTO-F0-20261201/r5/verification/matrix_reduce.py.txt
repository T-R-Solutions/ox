"""Independent twelve-cell reduction from a named archived bundle."""
import argparse
import hashlib
import json
from pathlib import Path
import sys

sys.dont_write_bytecode = True
import reduce_gui

HERE = Path(__file__).resolve().parent


def bundle_bytes(base):
    checked = []
    for row in json.loads(reduce_gui.read(base / 'manifest.json')):
        if 'retained_as' not in row:
            continue
        relative = Path(row['retained_as'])
        assert not relative.is_absolute() and '..' not in relative.parts
        raw = reduce_gui.read(base / relative)
        assert len(raw) == row['bytes'] and hashlib.sha256(raw).hexdigest() == row['sha256']
        checked.append(str(relative))
    return checked


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('bundle', type=Path)
    parser.add_argument('--label', default='D', choices=('D', 'D14'))
    args = parser.parse_args()
    base = args.bundle.absolute()
    assert base.is_relative_to(HERE.parent / 'gui')
    checked = bundle_bytes(base)
    artifact = json.loads((HERE.parent / 'implementation/D14-artifact.json').read_bytes())
    rows = []
    for backend in ('x11', 'wayland'):
        name = args.label + '-' + backend + '-matrix'
        assert reduce_gui.read(base / (name + '.exit')).strip() == b'0'
        launcher = json.loads(reduce_gui.read(base / name / 'launch.json'))
        assert launcher['artifact_contents'] == artifact
        root = base / name / (backend + '-matrix')
        if backend == 'x11':
            inputs = json.loads(reduce_gui.read(root / 'inputs.json'))
            assert inputs['artifact'] == artifact
            summary = json.loads(reduce_gui.read(root / 'summary.json'))
            assert len(summary['cells']) == 6
        for scale in (1, 1.5, 2):
            for width, height in ((640, 480), (900, 700)):
                cell = root / (f'x11-{scale:g}-{width}x{height}' if backend == 'x11' else f'wayland-{int(scale * 100)}-{width}x{height}')
                row = getattr(reduce_gui, backend)(cell, scale, width, height)
                if backend == 'x11':
                    material, = [r for r in summary['cells'] if r['cell'] == cell.name]
                    assert material['exit'] == 0 and not material['timeout']
                    assert material['maximum_response_ms'] == row['maximum_response_ms']
                    assert material['maximum_client_frame_ms'] == row['maximum_frame_ms']
                    assert material['peak_rss_kib'] == row['maximum_rss_kib']
                else:
                    material = json.loads(reduce_gui.read(cell / 'samples.json'))
                    assert material['binary'] == artifact['app_binary']
                    assert material['binary_sha256'] == artifact['app_binary_sha256']
                    assert material['scale'] == scale and material['logical_size'] == [width, height]
                    assert material['physical_client_size'] == [int(width * scale), int(height * scale)]
                    assert material['client_timer_active']
                rows.append(dict(row, backend=backend))
    result = {'status': 'D14_TWELVE_CELLS_RECOMPOSED', 'archived_files_checked': len(checked),
              'cells': len(rows), 'passed_cells': sum(r['passed'] for r in rows),
              'measured_responses': sum(r['responses'] for r in rows),
              'warmups': sum(r['warmups'] for r in rows),
              'idle_windows': sum(len(r['cpu_percent_each']) for r in rows), 'rows': rows,
              'method': 'Own archived raw response/frame/RSS/CPU parsers; twenty PID/geometry/time correlations per cell, stopwatch maxima, sampled RSS and ticks/Hz/wall recomposed before cross-checking collector summaries; exact current artifact bindings and archive bytes checked.',
              'limits': 'No GUI replay by verifier. Archive compared to manifest, external originals not reread. X11 existing +2ms frame correlation allowance retained. Nested capture/input overhead, sampled RSS and client return do not establish physical scanout or universal support.'}
    (HERE / 'D14-matrix-independent.json').write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps({k: v for k, v in result.items() if k != 'rows'}, indent=2))
    print(json.dumps([{k: v for k, v in r.items() if k != 'decomposition'} for r in rows], indent=2))


if __name__ == '__main__':
    main()
