"""Execute the current frozen renderer and compare complete exported buffers."""
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import time

ROOT = Path('/home/rodrigo/Projetos/ox')
BASE = ROOT / 'sdd/tasks/INTEGRACAO-D14-20261202'
OLD = ROOT / 'sdd/tasks/FECHAMENTO-F0-20261201'
OUT = Path('/tmp/oxd14-v-raster')


def read(path):
    assert path.is_file() and path.resolve(strict=True) == path, path
    return path.read_bytes()


def main():
    artifact = json.loads(read(BASE / 'implementation/raster-final-test-artifact.json'))
    binary = Path(artifact['renderer_test_binary'])
    assert binary == Path('/tmp/oxd14-final-frozen/renderer-test')
    before = read(binary)
    assert hashlib.sha256(before).hexdigest() == artifact['renderer_test_binary_sha256']
    OUT.mkdir(exist_ok=False)
    (OUT / 'raster').mkdir(); (OUT / 'svg').mkdir()
    overrides = dict(artifact['required_env'], OX_F0_OFFSCREEN_OUT=str(OUT / 'raster'), OX_F0_SVG_OUT=str(OUT / 'svg'))
    env = {k: v for k, v in os.environ.items() if not k.startswith('OX_F0_')}
    env.update({k: v for k, v in overrides.items() if v is not None})
    command = [str(binary), 'f0_', '--nocapture', '--test-threads=1']
    log = BASE / 'verification/renderer-replay.log'
    started = time.monotonic()
    with log.open('xb') as stream:
        child = subprocess.run(command, cwd=OUT, env=env, stdout=stream, stderr=subprocess.STDOUT, timeout=150)
    execution = {'command': command, 'cwd': str(OUT), 'environment_overrides': overrides,
                 'inherited_OX_F0_variables_removed': True, 'exit': child.returncode,
                 'elapsed_seconds': time.monotonic() - started}
    (BASE / 'verification/renderer-execution.json').write_text(json.dumps(execution, indent=2) + '\n')
    assert child.returncode == 0 and read(binary) == before
    text = read(log).decode()
    assert 'test result: ok. 21 passed; 0 failed; 0 ignored' in text
    raster = []
    for scale in (1, 1.25, 1.5, 2):
        buffers = {}
        for kind in ('previous', 'full', 'grouped', 'union', 'flattened'):
            name = f'{scale}-{kind}.rgba'
            output = read(OUT / 'raster' / name)
            assert len(output) == int(300 * scale) * int(200 * scale) * 4
            assert output == read(OLD / 'r4/optimization/D12-offscreen' / name)
            if kind in ('previous', 'full', 'flattened'):
                assert output == read(OLD / 'r4/equivalence/D2' / name)
            buffers[kind] = output
            raster.append(name)
        assert buffers['full'] == buffers['grouped'] == buffers['union'] == buffers['flattened']
    svg = []
    for asset in ('logo-branco', 'logo-escuro'):
        for scale in (100, 150, 200):
            for filtered in ('false', 'true'):
                name = f'{asset}-{scale}-{filtered}'
                output = read(OUT / 'svg' / (name + '.rgba'))
                assert output == read(BASE / 'implementation/raster-svg-control' / (name + '.rgba'))
                assert output == read(BASE / 'implementation/raster-svg-after' / (name + '.rgba'))
                assert len(output) == (128 * scale // 100) * (40 * scale // 100) * 4
                assert any(output[n] for n in range(3, len(output), 4))
                assert read(OUT / 'svg' / (name + '.meta')) == read(BASE / 'implementation/raster-svg-control' / (name + '.meta'))
                svg.append(name)
    metadata = re.findall(r'F0_TEXT_DAMAGE cached=(true|false) clip_only=(true|false) scale=([\d.]+) groups=(\d+) diff_pixels=(\d+)', text)
    assert len(metadata) == 16 and all(int(groups) > 0 and int(diff) == 0 for _, _, _, groups, diff in metadata)
    markers = [
        'F0_LAST_CLEAR real_cases=8 plus_fractional_order=2 fills_skipped=44 rgba_equal=true',
        'F0_REPAINT_AA_EDGE diff_pixels=0', 'F0_BINARY_SUPPORT exact_masks=133 full_bytes_equal=true',
        'F0_COMPOSED_ALPHA cases=48 original_D2_rgba_equal=true', 'F0_OUTPUT_BANDS count32_and33 exact=true',
        'F0_INTEGRAL_RECT_PIPELINE cases=19200 before_and_after_clear_exact=true tiling_cases=2',
        'F0_INTEGRAL_RECT_QUAD eligible=24 fallback=120 original_D2_rgba_equal=true guard_invalid_fallback=true',
        'F0_OPAQUE_MASK_PROOF trusted=true alien_bounds_holes_partial_exterior_reset_resize_fallback=true',
        'F0_OPAQUE_RECT_PIPELINE cases=2560 color_thresholds=2295 empty_fallback=1120 preclear_authorized_pixel_differences=167484 final_rgba_equal=true tiling_cases=2',
        'F0_OPAQUE_HQ_COUNTERFACTUAL differences=390 rejected_by_force_hq_guard=true real_engine_default_LP=true',
        'F0_OPAQUE_RECT_QUAD fast=4 fallback=36 original_D2_rgba_equal=true mutations_fallback=true inherited_D2_adversarial_different_cases=8',
        'F0_D13_D2_INHERITED_NEGATIVE diff_pixels=1 extra_exterior_mask_pixel=true alpha=0.37 D14_fallback_equal_D13=true opaque_branch_count=0']
    assert all(marker in text for marker in markers)
    future = re.search(r'F0_FUTURE_SPANS cases=7680 changed_before_later_clear=(\d+) final_rgba_equal=true tiler_fallback=true', text)
    assert future and int(future.group(1)) > 0
    result = {'status': 'FINAL_RENDERER_REPLAYED', **execution, 'tests': 21, 'retained_r5_raster_tests': 19,
              'raster_buffers_equal_D12': raster, 'twelve_controls_equal_D2': True,
              'metadata_cases_exact': 16, 'svg_buffers_equal_control_and_successor': svg,
              'svg_text_final_expected_transparent': True, 'binary_pre_post_equal': True,
              'method': 'Execute the exact current frozen test binary with explicit environment; compare all complete exported 20 RGBA and 12 SVG rasters/metadatas to retained independent controls, verify internal negative/fallback markers and 16 metadata assertions.',
              'limits': 'No independent rebuild or universal raster proof. Internal mask/span/metadata buffers are asserted by the frozen tests; GUI focus and timing are separate observations. All new buffers retained under /tmp/oxd14-v-raster and each below 1 MiB.'}
    (BASE / 'verification/renderer-independent.json').write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps({k: v for k, v in result.items() if k not in ('raster_buffers_equal_D12', 'svg_buffers_equal_control_and_successor')}, indent=2))


if __name__ == '__main__':
    main()
