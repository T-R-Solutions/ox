"""Local replay of the frozen optimized renderer against retained D12/D2 oracles."""

import hashlib
import itertools
import json
import os
import re
import subprocess
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
CONTROL = HERE.parents[1] / "r4/optimization"
OUTPUT = Path("/tmp/ox-f0-r5-candidate-D14/rendered")


def read(path):
    if not (all(not p.is_symlink() for p in [path, *path.parents])):
        raise AssertionError
    return path.read_bytes()


def digest(path):
    return hashlib.sha256(read(path)).hexdigest()


def main():
    artifact = json.loads(read(HERE / "D14-artifact.json"))
    binary = Path(artifact["renderer_test_binary"])
    if not (binary == Path("/tmp/ox-f0-r5-candidate-D14/frozen/renderer-test")):
        raise AssertionError
    if not (digest(binary) == artifact["renderer_test_binary_sha256"]):
        raise AssertionError
    env = artifact["renderer_test_env"]
    if not (env["OX_F0_OFFSCREEN_OUT"] == str(OUTPUT)):
        raise AssertionError
    font = Path(env["OX_F0_OFFSCREEN_FONT"])
    font_before = digest(font)
    OUTPUT.mkdir(exist_ok=False)
    command = [str(binary), "f0_", "--nocapture", "--test-threads=1"]
    start = time.monotonic()
    with (HERE / "D14-renderer-replay.log").open("xb") as stream:
        result = subprocess.run(
            command,
            cwd=OUTPUT.parent,
            env={**os.environ, **env},
            stdout=stream,
            stderr=subprocess.STDOUT,
            timeout=150,
        )
    if not (result.returncode == 0):
        raise AssertionError
    if not (
        digest(binary) == artifact["renderer_test_binary_sha256"] and digest(font) == font_before
    ):
        raise AssertionError
    log = (HERE / "D14-renderer-replay.log").read_text()
    if "test result: ok. 19 passed; 0 failed; 0 ignored" not in log:
        raise AssertionError
    exports = []
    for scale in (1, 1.25, 1.5, 2):
        buffers = {}
        for kind in ("previous", "full", "grouped", "union", "flattened"):
            name = f"{scale}-{kind}.rgba"
            path = OUTPUT / name
            actual = read(path)
            if not (len(actual) == int(300 * scale) * int(200 * scale) * 4):
                raise AssertionError
            oracle = CONTROL / "D12-offscreen" / name
            if not (actual == read(oracle)):
                raise AssertionError
            d2 = None
            if kind in ("previous", "full", "flattened"):
                d2 = HERE.parents[1] / "r4/equivalence/D2" / name
                if not (actual == read(d2)):
                    raise AssertionError
            exports.append(
                {
                    "path": str(path),
                    "sha256": digest(path),
                    "bytes": len(actual),
                    "D12_oracle": str(oracle),
                    "D12_sha256": digest(oracle),
                    "D2_oracle": str(d2) if d2 else None,
                    "exact": True,
                }
            )
            buffers[kind] = actual
        if not (buffers["full"] == buffers["grouped"] == buffers["union"] == buffers["flattened"]):
            raise AssertionError
    cases = re.findall(
        r"F0_TEXT_DAMAGE cached=(true|false) clip_only=(true|false) scale=([\d.]+) groups=(\d+) diff_pixels=(\d+)",
        log,
    )
    if not (len(cases) == 16 and all((int(g) > 0 and int(p) == 0 for _, _, _, g, p in cases))):
        raise AssertionError
    if not (
        {(c, t, float(s)) for c, t, s, _, _ in cases}
        == set(itertools.product(("true", "false"), ("true", "false"), (1, 1.25, 1.5, 2)))
    ):
        raise AssertionError
    for expected in (
        "F0_LAST_CLEAR real_cases=8 plus_fractional_order=2 fills_skipped=44 rgba_equal=true",
        "F0_REPAINT_AA_EDGE diff_pixels=0",
        "F0_BINARY_SUPPORT exact_masks=133 full_bytes_equal=true",
        "F0_COMPOSED_ALPHA cases=48 original_D2_rgba_equal=true",
        "F0_OUTPUT_BANDS count32_and33 exact=true",
    ):
        if expected not in log:
            raise AssertionError(expected)
    future = re.search(
        r"F0_FUTURE_SPANS cases=7680 changed_before_later_clear=(\d+) final_rgba_equal=true tiler_fallback=true",
        log,
    )
    if not (future is not None and int(future.group(1)) > 0):
        raise AssertionError
    if (
        "F0_INTEGRAL_RECT_PIPELINE cases=19200 before_and_after_clear_exact=true tiling_cases=2"
        not in log
    ):
        raise AssertionError
    if (
        "F0_INTEGRAL_RECT_QUAD eligible=24 fallback=120 original_D2_rgba_equal=true guard_invalid_fallback=true"
        not in log
    ):
        raise AssertionError
    if (
        "F0_OPAQUE_RECT_PIPELINE cases=2560 color_thresholds=2295 empty_fallback=1120 preclear_authorized_pixel_differences=167484 final_rgba_equal=true tiling_cases=2"
        not in log
    ):
        raise AssertionError
    if (
        "F0_OPAQUE_HQ_COUNTERFACTUAL differences=390 rejected_by_force_hq_guard=true real_engine_default_LP=true"
        not in log
    ):
        raise AssertionError
    if (
        "F0_D13_D2_INHERITED_NEGATIVE diff_pixels=1 extra_exterior_mask_pixel=true alpha=0.37 D14_fallback_equal_D13=true opaque_branch_count=0"
        not in log
    ):
        raise AssertionError
    if (
        "F0_OPAQUE_RECT_QUAD fast=4 fallback=36 original_D2_rgba_equal=true mutations_fallback=true"
        not in log
    ):
        raise AssertionError
    data = {
        "command": command,
        "cwd": str(OUTPUT.parent),
        "env": env,
        "exit": result.returncode,
        "elapsed_seconds": time.monotonic() - start,
        "renderer_binary_sha256": digest(binary),
        "font_sha256": font_before,
        "tests_passed": 19,
        "exported_rgba_exact": exports,
        "metadata_cases_exact": 16,
        "binary_support_masks_exact": 133,
        "future_span_cases_exact": 7680,
        "future_sensitive": int(future.group(1)),
        "composed_alpha_cases_exact": 48,
        "capacity_32_33_exact": True,
        "test_compile_profile": artifact["test_compile_profiles"]["renderer-test"],
        "limits": "Implementer replay, not independent verification; no GUI, focus or budget claim. Internal assertion cases are retained in raw log, twenty exported RGBA files stay in nominal candidate root.",
    }
    (HERE / "D14-renderer-replay.json").write_text(json.dumps(data, indent=2) + "\n")
    print(
        json.dumps(
            {k: v for k, v in data.items() if k not in ("exported_rgba_exact", "env")}, indent=2
        )
    )


if __name__ == "__main__":
    main()
