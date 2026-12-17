"""Run the exact frozen D12 renderer executable in the coordinated CPU window."""

import hashlib
import json
import os
import re
import subprocess
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
OPT = HERE.parent / "optimization"
OUT = Path("/tmp/ox-f0-r4-verify-D12/rendered")


def read(path):
    if not (all(not p.is_symlink() for p in [path, *path.parents])):
        raise AssertionError
    return path.read_bytes()


def main():
    artifact = json.loads(read(OPT / "D12-artifact.json"))
    if not (artifact["variant"] == "D12"):
        raise AssertionError
    binary = Path(artifact["renderer_test_binary"])
    if not (binary == Path("/tmp/ox-f0-r4-candidate-D12/frozen/renderer-test")):
        raise AssertionError
    before = hashlib.sha256(read(binary)).hexdigest()
    if not (before == artifact["renderer_test_binary_sha256"]):
        raise AssertionError
    env = dict(artifact["renderer_test_env"])
    if not (env["OX_F0_OFFSCREEN_STRATEGY"] == "grouped"):
        raise AssertionError
    font = Path(env["OX_F0_OFFSCREEN_FONT"])
    font_before = hashlib.sha256(read(font)).hexdigest()
    env["OX_F0_OFFSCREEN_OUT"] = str(OUT)
    OUT.mkdir(parents=True, exist_ok=False)
    command = [str(binary), "f0_", "--nocapture", "--test-threads=1"]
    started = time.monotonic()
    with (HERE / "D12-renderer-replay.log").open("xb") as stream:
        result = subprocess.run(
            command,
            cwd=OUT.parent,
            env={**os.environ, **env},
            stdout=stream,
            stderr=subprocess.STDOUT,
            timeout=150,
        )
    elapsed = time.monotonic() - started
    after = hashlib.sha256(read(binary)).hexdigest()
    if not (before == after and font_before == hashlib.sha256(read(font)).hexdigest()):
        raise AssertionError
    log = (HERE / "D12-renderer-replay.log").read_text()
    exported = []
    for scale in (1, 1.25, 1.5, 2):
        buffers = {}
        for kind in ("previous", "full", "grouped", "union", "flattened"):
            name = f"{scale}-{kind}.rgba"
            actual = read(OUT / name)
            if not (len(actual) == int(300 * scale) * int(200 * scale) * 4):
                raise AssertionError
            prior = read(OPT / "D12-offscreen" / name)
            if not (actual == prior):
                raise AssertionError
            if kind in ("full", "flattened", "previous"):
                if not (actual == read(HERE.parent / "equivalence/D2" / name)):
                    raise AssertionError
            exported.append(name)
            buffers[kind] = actual
        if not (buffers["full"] == buffers["grouped"] == buffers["flattened"] == buffers["union"]):
            raise AssertionError
    text_cases = re.findall(
        r"F0_TEXT_DAMAGE cached=(true|false) clip_only=(true|false) scale=([\d.]+) groups=(\d+) diff_pixels=(\d+)",
        log,
    )
    if not (
        len(text_cases) == 16 and all((int(g) > 0 and int(p) == 0 for _, _, _, g, p in text_cases))
    ):
        raise AssertionError
    if (
        "F0_LAST_CLEAR real_cases=8 plus_fractional_order=2 fills_skipped=44 rgba_equal=true"
        not in log
    ):
        raise AssertionError
    if "F0_REPAINT_AA_EDGE diff_pixels=0" not in log:
        raise AssertionError
    if "F0_BINARY_SUPPORT exact_masks=133 full_bytes_equal=true" not in log:
        raise AssertionError
    future = re.search(
        r"F0_FUTURE_SPANS cases=7680 changed_before_later_clear=(\d+) final_rgba_equal=true tiler_fallback=true",
        log,
    )
    if not (future is not None and int(future.group(1)) > 0):
        raise AssertionError
    if "F0_COMPOSED_ALPHA cases=48 original_D2_rgba_equal=true" not in log:
        raise AssertionError
    if "F0_OUTPUT_BANDS count32_and33 exact=true" not in log:
        raise AssertionError
    if "test result: ok. 13 passed; 0 failed; 0 ignored" not in log:
        raise AssertionError
    manifest = {
        "status": "D12_RENDERER_REPLAYED",
        "command": command,
        "cwd": str(OUT.parent),
        "environment_overrides": env,
        "exit": result.returncode,
        "elapsed_seconds": elapsed,
        "binary_input": {
            "path": str(binary),
            "bytes": binary.stat().st_size,
            "pre_sha256": before,
            "post_sha256": after,
            "pre_post_equal": True,
        },
        "font_input": str(font),
        "exported_buffers": str(OUT),
        "exported_buffers_equal_archived": len(exported),
        "tests_passed": 13,
        "metadata_text_cases_exact": 16,
        "last_clear_real_topology_cases_exact": 8,
        "aa_order_cases_exact": 2,
        "binary_support_masks_exact": 133,
        "future_spans_cases_exact": 7680,
        "future_spans_sensitive": True,
        "composed_alpha_cases_exact": 48,
        "capacity_32_33_fallback_exact": True,
        "method": "Direct independent execution of frozen test binary, explicit font/strategy/output; whole exported RGBA compared with archive and internal repaint/oracle relationships.",
        "retention": "Binary above 1 MiB remains at exact external path; twenty replay RGBA files retained externally, manifest/log stored in verification.",
        "limits": "No independent rebuild and no GUI or performance-matrix claim. Metadata, last-clear/mask and future-span tests assert buffers internally rather than exporting every case.",
    }
    (HERE / "D12-renderer-replay.json").write_text(json.dumps(manifest, indent=2) + "\n")
    print(
        json.dumps(
            {
                k: v
                for k, v in manifest.items()
                if k not in ("binary_input", "environment_overrides")
            },
            indent=2,
        )
    )
    if not (result.returncode == 0):
        raise AssertionError


if __name__ == "__main__":
    main()
