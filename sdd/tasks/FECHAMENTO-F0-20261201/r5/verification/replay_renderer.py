"""Independent frozen renderer replay, with all new outputs owned here."""

import argparse
import hashlib
import json
import os
import re
import subprocess
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
IMPL = HERE.parent / "implementation"
CONTROL = HERE.parents[1] / "r4/optimization/D12-offscreen"


def read(path):
    if not (all(not part.is_symlink() for part in [path, *path.parents])):
        raise AssertionError
    return path.read_bytes()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--variant", choices=("D12P", "D13", "D14"), default="D12P")
    parser.add_argument(
        "--retry-home",
        action="store_true",
        help="Preserve failed tmp export and use the owned verification filesystem",
    )
    args = parser.parse_args()
    prefix = args.variant + "-" if args.variant != "D12P" else ""
    root = Path("/tmp/ox-f0-r5-candidate-" + args.variant)
    artifact = json.loads(read(IMPL / (prefix + "artifact.json")))
    binary = Path(artifact["renderer_test_binary"])
    if not (binary == root / "frozen/renderer-test"):
        raise AssertionError
    before = hashlib.sha256(read(binary)).hexdigest()
    if not (before == artifact["renderer_test_binary_sha256"]):
        raise AssertionError
    replay_root = (
        HERE / (prefix + "rendered-home")
        if args.retry_home
        else Path("/tmp/ox-f0-r5-verify-" + args.variant)
    )
    replay_root.mkdir(exist_ok=False)
    output = replay_root / "rendered"
    output.mkdir(exist_ok=False)
    overrides = dict(artifact["renderer_test_env"], OX_F0_OFFSCREEN_OUT=str(output))
    font = Path(overrides["OX_F0_OFFSCREEN_FONT"])
    if not (font == root / "application/vendor/cryoglyph-0.1.0/examples/Inter-Bold.ttf"):
        raise AssertionError
    font_before = read(font)
    if not (overrides["OX_F0_OFFSCREEN_STRATEGY"] == "grouped"):
        raise AssertionError
    command = [str(binary), "f0_", "--nocapture", "--test-threads=1"]
    start = time.monotonic()
    log_name = prefix + ("renderer-replay-home.log" if args.retry_home else "renderer-replay.log")
    with (HERE / log_name).open("xb") as stream:
        proc = subprocess.run(
            command,
            cwd=HERE,
            env=dict(os.environ, **overrides),
            stdout=stream,
            stderr=subprocess.STDOUT,
            timeout=150,
        )
    elapsed = time.monotonic() - start
    if not (
        proc.returncode == 0
        and hashlib.sha256(read(binary)).hexdigest() == before
        and (read(font) == font_before)
    ):
        raise AssertionError
    log = read(HERE / log_name).decode()
    names = []
    for scale in (1, 1.25, 1.5, 2):
        buffers = {}
        for kind in ("previous", "full", "grouped", "union", "flattened"):
            name = f"{scale}-{kind}.rgba"
            current, prior = read(output / name), read(CONTROL / name)
            if not (len(current) == int(300 * scale) * int(200 * scale) * 4):
                raise AssertionError
            if not (current == prior):
                raise AssertionError
            if kind in ("previous", "full", "flattened"):
                if not (current == read(HERE.parents[1] / "r4/equivalence/D2" / name)):
                    raise AssertionError
            names.append(name)
            buffers[kind] = current
        if not (buffers["full"] == buffers["grouped"] == buffers["union"] == buffers["flattened"]):
            raise AssertionError
    count = {"D12P": 13, "D13": 15, "D14": 19}[args.variant]
    if f"test result: ok. {count} passed; 0 failed; 0 ignored" not in log:
        raise AssertionError
    if args.variant in ("D13", "D14"):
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
    if args.variant == "D14":
        if (
            "F0_OPAQUE_MASK_PROOF trusted=true alien_bounds_holes_partial_exterior_reset_resize_fallback=true"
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
            "F0_OPAQUE_RECT_QUAD fast=4 fallback=36 original_D2_rgba_equal=true mutations_fallback=true inherited_D2_adversarial_different_cases=8"
            not in log
        ):
            raise AssertionError
        if (
            "F0_D13_D2_INHERITED_NEGATIVE diff_pixels=1 extra_exterior_mask_pixel=true alpha=0.37 D14_fallback_equal_D13=true opaque_branch_count=0"
            not in log
        ):
            raise AssertionError
    text = re.findall(
        r"F0_TEXT_DAMAGE cached=(true|false) clip_only=(true|false) scale=([\d.]+) groups=(\d+) diff_pixels=(\d+)",
        log,
    )
    if not (len(text) == 16 and all((int(g) > 0 and int(p) == 0 for _, _, _, g, p in text))):
        raise AssertionError
    for marker in (
        "F0_LAST_CLEAR real_cases=8 plus_fractional_order=2 fills_skipped=44 rgba_equal=true",
        "F0_REPAINT_AA_EDGE diff_pixels=0",
        "F0_BINARY_SUPPORT exact_masks=133 full_bytes_equal=true",
        "F0_COMPOSED_ALPHA cases=48 original_D2_rgba_equal=true",
        "F0_OUTPUT_BANDS count32_and33 exact=true",
    ):
        if marker not in log:
            raise AssertionError
    future = re.search(
        r"F0_FUTURE_SPANS cases=7680 changed_before_later_clear=(\d+) final_rgba_equal=true tiler_fallback=true",
        log,
    )
    if not (future and int(future.group(1)) > 0):
        raise AssertionError
    result = {
        "status": "FROZEN_RENDERER_REPLAYED",
        "command": command,
        "cwd": str(HERE),
        "environment_overrides": overrides,
        "exit": proc.returncode,
        "elapsed_seconds": elapsed,
        "log": str(HERE / log_name),
        "retry_home_after_tmp_quota_failure": args.retry_home,
        "variant": args.variant,
        "tests_passed": count,
        "exported_RGBA_equal_D12": names,
        "twelve_RGBA_previous_full_flattened_equal_D2": True,
        "metadata_cases_exact": 16,
        "binary_support_masks_exact": 133,
        "future_spans_exact": 7680,
        "future_spans_sensitive": int(future.group(1)),
        "composed_alpha_cases": 48,
        "capacity32_33_exact": True,
        "frozen_binary_and_font_pre_post_equal": True,
        "integral_pipeline_cases_exact": 19200 if args.variant != "D12P" else None,
        "integral_quad_D2_eligible_fallback": [24, 120] if args.variant != "D12P" else None,
        "opaque_pipeline_cases_and_thresholds": [2560, 2295] if args.variant == "D14" else None,
        "opaque_future_clears_intermediate_differing_pixels_authorized": 167484
        if args.variant == "D14"
        else None,
        "opaque_HQ_counterfactual_negative_cases": 390 if args.variant == "D14" else None,
        "opaque_quad_fast_fallback": [4, 36] if args.variant == "D14" else None,
        "D13_inherited_exterior_negative_preserved_and_fallback_exact": args.variant == "D14",
        "method": "Direct independent replay of exact frozen renderer test executable; compare whole twenty exported RGBA against archived D12 and internal expected equalities; inspect required test markers.",
        "retention": "Twenty replay RGBA retained at explicit independent output path; each below 1 MiB. Canonical D12/D2 references and replay manifest/log remain in the task. Prior quota-failed export remains preserved when retry-home is selected.",
        "limits": "No independent rebuild or universal raster proof. Metadata/mask/future-span assertions run in the frozen test and do not export every internal framebuffer. Native focus and GUI are separate observations.",
    }
    (HERE / (prefix + "renderer-independent.json")).write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
