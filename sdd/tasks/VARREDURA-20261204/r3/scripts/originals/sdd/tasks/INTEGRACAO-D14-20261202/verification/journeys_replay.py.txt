"""Recompose final journey records and complete focus pixels from manifested raw paths."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import sys
import struct
import zlib

sys.dont_write_bytecode = True
ROOT = Path('/home/rodrigo/Projetos/ox')
BASE = ROOT / 'sdd/tasks/INTEGRACAO-D14-20261202'
CASES = ('local_task_rendered_flow', 'cancel_verification_observes_oracle_exit_in_ui',
         'keyboard_focus_activation_and_exit', 'explorer_replaces_the_active_document_heading',
         'real_window_toggle_and_exit_button', 'native_close_returns_success')


def read(path):
    assert path.is_file() and path.resolve(strict=True) == path, path
    return path.read_bytes()


def png_rgb(body):
    """Decode complete noninterlaced 8-bit RGB/RGBA PNG using only stdlib."""
    assert body[:8] == b'\x89PNG\r\n\x1a\n'
    offset = 8; compressed = []; header = None; ended = False
    while offset < len(body):
        size, = struct.unpack('>I', body[offset:offset + 4])
        kind = body[offset + 4:offset + 8]
        data = body[offset + 8:offset + 8 + size]
        crc, = struct.unpack('>I', body[offset + 8 + size:offset + 12 + size])
        assert zlib.crc32(kind + data) == crc
        offset += size + 12
        if kind == b'IHDR': header = struct.unpack('>IIBBBBB', data)
        elif kind == b'IDAT': compressed.append(data)
        elif kind == b'IEND': ended = True; break
    assert ended and offset == len(body)
    width, height, depth, color, method, filtering, interlace = header
    assert depth == 8 and color in (2, 6) and method == filtering == interlace == 0
    channels = 3 if color == 2 else 4
    stride = width * channels
    raw = zlib.decompress(b''.join(compressed))
    assert len(raw) == height * (stride + 1)
    prior = bytearray(stride); rgb = bytearray(); offset = 0
    for _ in range(height):
        mode = raw[offset]; offset += 1
        row = bytearray(raw[offset:offset + stride]); offset += stride
        assert mode in range(5)
        for n in range(stride):
            left = row[n - channels] if n >= channels else 0
            up = prior[n]; upper_left = prior[n - channels] if n >= channels else 0
            if mode == 1: predictor = left
            elif mode == 2: predictor = up
            elif mode == 3: predictor = (left + up) // 2
            elif mode == 4:
                value = left + up - upper_left
                distances = (abs(value - left), abs(value - up), abs(value - upper_left))
                predictor = (left, up, upper_left)[distances.index(min(distances))]
            else: predictor = 0
            row[n] = (row[n] + predictor) & 255
        if channels == 3: rgb.extend(row)
        else:
            assert all(row[n] == 255 for n in range(3, stride, 4))
            for n in range(0, stride, 4): rgb.extend(row[n:n + 3])
        prior = row
    return width, height, bytes(rgb)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('bundle', type=Path)
    parser.add_argument('--raw-root', type=Path, required=True)
    parser.add_argument('--artifact', type=Path, required=True)
    args = parser.parse_args()
    bundle = args.bundle.absolute(); assert bundle.is_relative_to(BASE / 'gui')
    raw_root = args.raw_root.absolute()
    assert raw_root.parent == Path('/tmp') and raw_root.name.startswith('oxd14-')
    artifact_path = args.artifact.absolute(); assert artifact_path.is_relative_to('/tmp')
    artifact_raw = read(artifact_path); artifact = json.loads(artifact_raw)
    manifest = json.loads(read(bundle / 'manifest.json')); material = {}; rows_by_name = {}
    for row in manifest:
        relative = Path(row['relative']); assert not relative.is_absolute() and '..' not in relative.parts
        raw = Path(row['raw_path']); assert raw == raw_root / relative and row['observed']
        body = read(raw)
        assert len(body) == row['bytes'] and hashlib.sha256(body).hexdigest() == row['sha256']
        if 'retained_as' in row:
            assert row['retained_as'] == str(relative) and read(bundle / relative) == body
        else:
            assert row.get('retention_limit') and len(body) > 1024 * 1024
        material[str(relative)] = body
        rows_by_name.setdefault(relative.name, []).append(str(relative))
    summary = json.loads(read(bundle / 'summary.json'))
    assert summary['artifact'] == str(artifact_path)
    assert summary['artifact_sha256'] == hashlib.sha256(artifact_raw).hexdigest()
    for path, expected in summary['executables'].items():
        path = Path(path); assert path.is_relative_to(artifact_path.parent)
        assert hashlib.sha256(read(path)).hexdigest() == expected
    launcher = ROOT / 'sdd/tasks/FECHAMENTO-F0-20261201/r3/gui/run_native.py'
    runner = BASE / 'gui/native-round.py'
    assert hashlib.sha256(read(launcher)).hexdigest() == summary['launcher_sha256']
    assert hashlib.sha256(read(runner)).hexdigest() == summary['runner_sha256']
    for backend in ('x11', 'wayland'):
        assert summary['runs'][backend]['exit'] == 0
        launch = json.loads(material[f'{backend}-journey/launch.json'])
        assert launch['artifact_contents'] == artifact and launch['artifact'] == str(artifact_path)
        assert launch['backend'] == backend and launch['mode'] == 'journey'
        assert launch['artifact_sha256'] == summary['artifact_sha256']
    assert tuple(summary['runs']['x11']['cases']) == CASES
    workspaces = []; points_count = 0
    for case in CASES:
        text = material['x11-journey/' + case + '.log'].decode()
        assert f'test {case} ...' in text and 'test result: ok. 1 passed; 0 failed; 0 ignored' in text
        assert 'FAILED' not in text
        owned = re.findall(r'Owned workspace ([^,\n]+), isolated XDG state ([^\n]+)', text)
        assert len(owned) == 1
        workspaces.extend(owned)
        points = re.findall(r'pointer target=\((\d+),(\d+)\), actual=\((\d+),(\d+)\), same_screen=(true|false)', text)
        if case in CASES[:3]: assert points
        assert all(x == actual_x and y == actual_y and same == 'true' for x, y, actual_x, actual_y, same in points)
        points_count += len(points)
    assert len({row[0] for row in workspaces}) == 6 and len({row[1] for row in workspaces}) == 6
    keyboard = material['x11-journey/keyboard_focus_activation_and_exit.log'].decode()
    for token in ('actual=SHIFT expected=SHIFT', 'actual=0', 'modifier=shift state=down acknowledged=true', 'modifier=shift state=up acknowledged=true'):
        assert token in keyboard
    failure = material['x11-journey/local_task_rendered_flow.log'].decode()
    assert 'request_identity=attempt2 result_absent=true owned_producers_absent=true expected_exit=17' in failure
    wayland = material['wayland-journey.log'].decode()
    assert 'Tab=True, Shift+Tab=True' in wayland and 'preserved its sentinel' in wayland
    assert 'task, evidence invalidation and cancellation:' in wayland
    assert re.search(r'attempt \.ox-task-\d+-\d+; reaped owned producer PIDs \[\d+(?:, \d+)*\]', wayland)
    prior_script = ROOT / 'sdd/tasks/FECHAMENTO-F0-20261201/r5/verification/journeys.py'
    spec = importlib.util.spec_from_file_location('reviewed_ppm_decoder', prior_script)
    decoder = importlib.util.module_from_spec(spec); spec.loader.exec_module(decoder)
    captures = []
    for name in ('keyboard-before-focus', 'keyboard-file-focus-backward'):
        filename = 'keyboard_focus_activation_and_exit--' + name + '.ppm'
        relative, = rows_by_name[filename]
        captures.append(decoder.ppm(material[relative]))
    (width, height, before), (other_width, other_height, after) = captures
    assert (width, height) == (other_width, other_height) == (1280, 820)
    changed = sum(before[n:n + 3] != after[n:n + 3] for n in range(0, len(before), 3))
    maximum = max(abs(a - b) for a, b in zip(before, after))
    assert changed == maximum == 0
    reported = summary['runs']['x11']['focus_return']
    assert reported['size'] == [width, height] and reported['changed_rgb_pixels'] == changed and reported['max_channel_delta'] == maximum
    for name, expected in zip(('keyboard-before-focus.png', 'keyboard-file-focus-backward.png'), captures):
        png = read(bundle / name)
        assert hashlib.sha256(png).hexdigest() == reported['images'][name]
        assert png_rgb(png) == expected
    result = {'status': 'FINAL_NATIVE_JOURNEYS_RECOMPOSED', 'manifested_raw_files_checked': len(manifest),
              'cases_x11': list(CASES), 'pointer_correlations_checked': points_count, 'owned_workspaces': workspaces,
              'focus_size': [width, height], 'focus_changed_rgb_pixels': changed, 'focus_max_channel_delta': maximum,
              'both_backends_exit0': True, 'artifact': str(artifact_path),
              'both_focus_pngs_all_rgb_equal_complete_ppm': True,
              'method': 'Read only complete manifested raw files under the delivered nominal root, compare retained copies and source/binary/driver bindings, inspect six exact X11 assertions and keyboard/pointer traces plus Wayland state/exit/reap assertions; decode and compare all RGB bytes of both full PPM focus captures.',
              'limits': 'No GUI operation by verifier. Wayland state assertions are inspected, not independently reconstructed from every image. Focus equality is not a renewed layout review or universal accessibility claim. Native fixture source/app binding is reviewed separately; predecessor with unknown held-app binding is not promoted.'}
    (BASE / 'verification/journeys-independent.json').write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
