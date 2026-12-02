"""Independent raw reduction. Read only the explicitly supplied archived cell."""
import argparse
import json
import math
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
GUI = HERE.parent / 'gui'
R4GUI = HERE.parents[1] / 'r4' / 'gui'


def read(path):
    assert path.is_relative_to(GUI) or path.is_relative_to(R4GUI)
    assert all(not part.is_symlink() for part in [path, *path.parents])
    return path.read_bytes()


def records(raw, marker, required):
    good, bad = [], []
    for line, text in enumerate(raw.splitlines(), 1):
        if marker not in text:
            continue
        body = re.split(r'\bOX_[A-Z0-9_]+\b', text.split(marker, 1)[1], maxsplit=1)[0]
        fields = dict(re.findall(r'([a-z_]+)=([^\s]+)', body))
        if set(required) <= fields.keys():
            good.append(dict(fields, line=line))
        else:
            bad.append(line)
    return good, bad


def number(value):
    value = float(value)
    assert math.isfinite(value)
    return value


def frame_identity(frame):
    return tuple(number(frame[k]) for k in ('logical_width', 'logical_height', 'scale', 'physical_width', 'physical_height'))


def x11(path, scale, width, height):
    raw = read(path / 'raw.log').decode()
    stderr = read(path / 'app-stderr.log').decode()
    groups, errors = {}, []
    for kind, keys in {
        'RESPONSE': 'pid sample phase elapsed_ms action_unix_ns changed_unix_ns',
        'CPU': 'pid before_ticks after_ticks clock_ticks_per_second wall_seconds cpu_percent_one_core',
        'RSS': 'pid unix_ns rss_kib',
        'CELL': 'pid logical_width logical_height scale physical_width physical_height',
        'INPUT': 'target_x target_y actual_x actual_y',
    }.items():
        groups[kind], malformed = records(raw, 'OX_F0_X11_' + kind, keys.split())
        errors += [(kind, value) for value in malformed]
    frames, malformed = records(stderr, 'OX_F0_CLIENT_FRAME', 'pid unix_ns elapsed_ms success logical_width logical_height scale physical_width physical_height'.split())
    assert not malformed and not errors and 'OX_F0_X11_RSS_ERROR' not in raw
    measured = [r for r in groups['RESPONSE'] if r['phase'] == 'measured']
    warm = [r for r in groups['RESPONSE'] if r['phase'] == 'warmup']
    assert len(measured) == 20 and len(warm) == 3 and len(groups['RESPONSE']) == 23
    assert sorted(int(r['sample']) for r in groups['RESPONSE']) == list(range(23))
    assert len({r['pid'] for k in ('RESPONSE', 'RSS', 'CPU', 'CELL') for r in groups[k]}) == 1
    expected = (width, height, scale, width * scale, height * scale)
    assert len(groups['CELL']) == 1 and frame_identity(groups['CELL'][0]) == expected
    point, = groups['INPUT']
    assert point['target_x'] == point['actual_x'] and point['target_y'] == point['actual_y']
    correlated, decomposition = [], []
    for response in measured:
        action, pixel = (int(response[k]) for k in ('action_unix_ns', 'changed_unix_ns'))
        timestamp_elapsed = (pixel - action) / 1e6
        assert timestamp_elapsed >= 0
        # The reported elapsed value uses a monotonic timer. Epoch stamps are
        # sampled separately and serve correlation, not a substitute stopwatch.
        elapsed = number(response['elapsed_ms'])
        matches = sorted([f for f in frames if f['pid'] == response['pid'] and action <= int(f['unix_ns']) <= pixel + 2_000_000], key=lambda f: int(f['unix_ns']))
        assert matches and all(f['success'] == 'true' and frame_identity(f) == expected for f in matches)
        correlated += matches
        decomposition.append({'sample': response['sample'], 'response_ms': elapsed,
                              'epoch_elapsed_ms': timestamp_elapsed,
                              'frame_ms': [number(f['elapsed_ms']) for f in matches],
                              'post_last_return_ms': (pixel - int(matches[-1]['unix_ns'])) / 1e6})
    assert all(f['success'] == 'true' for f in frames)
    cpu = []
    for w in groups['CPU']:
        ticks = int(w['after_ticks']) - int(w['before_ticks'])
        wall, hz = number(w['wall_seconds']), number(w['clock_ticks_per_second'])
        assert ticks >= 0 and wall >= 10 and hz > 0
        value = 100 * ticks / hz / wall
        assert abs(value - number(w['cpu_percent_one_core'])) < 1e-6
        cpu.append(value)
    assert len(cpu) == 3 and groups['RSS']
    return result(path, measured, warm, correlated, max(int(r['rss_kib']) for r in groups['RSS']), cpu, decomposition)


def result(path, responses, warmups, frames, rss, cpu, decomposition=None):
    response = max(number(r.get('elapsed_ms', r.get('response_ms'))) for r in responses)
    frame = max(number(f['elapsed_ms']) for f in frames)
    return {'cell': path.name, 'responses': len(responses), 'warmups': len(warmups),
            'maximum_response_ms': response, 'maximum_frame_ms': frame,
            'maximum_rss_kib': rss, 'cpu_percent_each': cpu,
            'passed': response <= 120 and frame <= 125 and rss <= 65536 and max(cpu) <= 5,
            'decomposition': decomposition}


def wayland(path, scale, width, height):
    material = json.loads(read(path / 'samples.json'))
    frames, malformed = records(read(path / 'client.log').decode(), 'OX_F0_CLIENT_FRAME', 'pid unix_ns elapsed_ms success logical_width logical_height scale physical_width physical_height'.split())
    first = material['warmups'][0]['start_unix_ns']
    assert all(any(f['line'] > line and int(f['unix_ns']) < first for f in frames) for line in malformed)
    assert len(material['warmups']) == 3 and len(material['response']) == 20 and material['outcome'] == 'observed'
    correlated = []
    for r in material['response']:
        assert r['observed_ns'] >= r['start_ns']
        assert r['response_ms'] == (r['observed_ns'] - r['start_ns']) / 1e6
        matches = [f for f in frames if r['start_unix_ns'] <= int(f['unix_ns']) <= r['observed_unix_ns']]
        assert matches and all(int(f['pid']) == material['pid'] and f['success'] == 'true' and frame_identity(f) == (width, height, scale, width * scale, height * scale) for f in matches)
        correlated += matches
    cpu = []
    for w in material['idle_cpu']:
        assert w['wall_s'] >= 10 and w['ticks'] >= 0 and w['clock_hz'] > 0
        value = 100 * w['ticks'] / w['clock_hz'] / w['wall_s']
        assert abs(value - w['percent_of_one_core']) < 1e-12
        cpu.append(value)
    assert len(cpu) == 3
    rss = max(row[1] for row in material['rss_samples_kib'])
    assert rss == material['max_rss_kib']
    return result(path, material['response'], material['warmups'], correlated, rss, cpu)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('backend', choices=('x11', 'wayland'))
    parser.add_argument('path', type=Path)
    parser.add_argument('scale', type=float)
    parser.add_argument('width', type=int)
    parser.add_argument('height', type=int)
    args = parser.parse_args()
    print(json.dumps(globals()[args.backend](args.path.absolute(), args.scale, args.width, args.height), indent=2))
