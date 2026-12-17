"""Local replay of the frozen optimized renderer against retained D12/D2 oracles."""
import hashlib
import itertools
import json
import os
from pathlib import Path
import re
import subprocess
import time

HERE = Path(__file__).resolve().parent
CONTROL = HERE.parents[1] / 'r4/optimization'
OUTPUT = Path('/tmp/ox-f0-r5-candidate-D14/rendered')

def read(path):
    assert all(not p.is_symlink() for p in [path, *path.parents])
    return path.read_bytes()

def digest(path):
    return hashlib.sha256(read(path)).hexdigest()

def main():
    artifact = json.loads(read(HERE / 'D14-artifact.json'))
    binary = Path(artifact['renderer_test_binary'])
    assert binary == Path('/tmp/ox-f0-r5-candidate-D14/frozen/renderer-test')
    assert digest(binary) == artifact['renderer_test_binary_sha256']
    env = artifact['renderer_test_env']
    assert env['OX_F0_OFFSCREEN_OUT'] == str(OUTPUT)
    font = Path(env['OX_F0_OFFSCREEN_FONT'])
    font_before = digest(font)
    OUTPUT.mkdir(exist_ok=False)
    command = [str(binary), 'f0_', '--nocapture', '--test-threads=1']
    start = time.monotonic()
    with (HERE / 'D14-renderer-replay.log').open('xb') as stream:
        result = subprocess.run(command, cwd=OUTPUT.parent, env={**os.environ, **env}, stdout=stream, stderr=subprocess.STDOUT, timeout=150)
    assert result.returncode == 0
    assert digest(binary) == artifact['renderer_test_binary_sha256'] and digest(font) == font_before
    log = (HERE / 'D14-renderer-replay.log').read_text()
    assert 'test result: ok. 19 passed; 0 failed; 0 ignored' in log
    exports = []
    for scale in (1, 1.25, 1.5, 2):
        buffers = {}
        for kind in ('previous', 'full', 'grouped', 'union', 'flattened'):
            name = f'{scale}-{kind}.rgba'
            path = OUTPUT / name
            actual = read(path)
            assert len(actual) == int(300 * scale) * int(200 * scale) * 4
            oracle = CONTROL / 'D12-offscreen' / name
            assert actual == read(oracle)
            d2 = None
            if kind in ('previous', 'full', 'flattened'):
                d2 = HERE.parents[1] / 'r4/equivalence/D2' / name
                assert actual == read(d2)
            exports.append({'path': str(path), 'sha256': digest(path), 'bytes': len(actual), 'D12_oracle': str(oracle), 'D12_sha256': digest(oracle), 'D2_oracle': str(d2) if d2 else None, 'exact': True})
            buffers[kind] = actual
        assert buffers['full'] == buffers['grouped'] == buffers['union'] == buffers['flattened']
    cases = re.findall(r'F0_TEXT_DAMAGE cached=(true|false) clip_only=(true|false) scale=([\d.]+) groups=(\d+) diff_pixels=(\d+)', log)
    assert len(cases) == 16 and all(int(g) > 0 and int(p) == 0 for _, _, _, g, p in cases)
    assert {(c, t, float(s)) for c, t, s, _, _ in cases} == set(itertools.product(('true', 'false'), ('true', 'false'), (1, 1.25, 1.5, 2)))
    for expected in ('F0_LAST_CLEAR real_cases=8 plus_fractional_order=2 fills_skipped=44 rgba_equal=true', 'F0_REPAINT_AA_EDGE diff_pixels=0', 'F0_BINARY_SUPPORT exact_masks=133 full_bytes_equal=true', 'F0_COMPOSED_ALPHA cases=48 original_D2_rgba_equal=true', 'F0_OUTPUT_BANDS count32_and33 exact=true'):
        assert expected in log, expected
    future = re.search(r'F0_FUTURE_SPANS cases=7680 changed_before_later_clear=(\d+) final_rgba_equal=true tiler_fallback=true', log)
    assert future is not None and int(future.group(1)) > 0
    assert 'F0_INTEGRAL_RECT_PIPELINE cases=19200 before_and_after_clear_exact=true tiling_cases=2' in log
    assert 'F0_INTEGRAL_RECT_QUAD eligible=24 fallback=120 original_D2_rgba_equal=true guard_invalid_fallback=true' in log
    assert 'F0_OPAQUE_RECT_PIPELINE cases=2560 color_thresholds=2295 empty_fallback=1120 preclear_authorized_pixel_differences=167484 final_rgba_equal=true tiling_cases=2' in log
    assert 'F0_OPAQUE_HQ_COUNTERFACTUAL differences=390 rejected_by_force_hq_guard=true real_engine_default_LP=true' in log
    assert 'F0_D13_D2_INHERITED_NEGATIVE diff_pixels=1 extra_exterior_mask_pixel=true alpha=0.37 D14_fallback_equal_D13=true opaque_branch_count=0' in log
    assert 'F0_OPAQUE_RECT_QUAD fast=4 fallback=36 original_D2_rgba_equal=true mutations_fallback=true' in log
    data = {'command': command, 'cwd': str(OUTPUT.parent), 'env': env, 'exit': result.returncode, 'elapsed_seconds': time.monotonic() - start, 'renderer_binary_sha256': digest(binary), 'font_sha256': font_before, 'tests_passed': 19, 'exported_rgba_exact': exports, 'metadata_cases_exact': 16, 'binary_support_masks_exact': 133, 'future_span_cases_exact': 7680, 'future_sensitive': int(future.group(1)), 'composed_alpha_cases_exact': 48, 'capacity_32_33_exact': True, 'test_compile_profile': artifact['test_compile_profiles']['renderer-test'], 'limits': 'Implementer replay, not independent verification; no GUI, focus or budget claim. Internal assertion cases are retained in raw log, twenty exported RGBA files stay in nominal candidate root.'}
    (HERE / 'D14-renderer-replay.json').write_text(json.dumps(data, indent=2) + '\n')
    print(json.dumps({k: v for k, v in data.items() if k not in ('exported_rgba_exact', 'env')}, indent=2))

if __name__ == '__main__':
    main()
