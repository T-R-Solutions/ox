"""Exercise complete renderer validation with named synthetic byte controls."""

import argparse
import contextlib
import hashlib
import io
import json
import os
import subprocess
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

from test_metadata_preservation import TASKS, collision_cases, load, repeat_case

SOURCE = TASKS / "INTEGRACAO-D14-20261202/verification/renderer_replay.py"
MARKERS = (
    "F0_LAST_CLEAR real_cases=8 plus_fractional_order=2 fills_skipped=44 rgba_equal=true",
    "F0_REPAINT_AA_EDGE diff_pixels=0",
    "F0_BINARY_SUPPORT exact_masks=133 full_bytes_equal=true",
    "F0_COMPOSED_ALPHA cases=48 original_D2_rgba_equal=true",
    "F0_OUTPUT_BANDS count32_and33 exact=true",
    "F0_INTEGRAL_RECT_PIPELINE cases=19200 before_and_after_clear_exact=true tiling_cases=2",
    "F0_INTEGRAL_RECT_QUAD eligible=24 fallback=120 original_D2_rgba_equal=true guard_invalid_fallback=true",
    "F0_OPAQUE_MASK_PROOF trusted=true alien_bounds_holes_partial_exterior_reset_resize_fallback=true",
    "F0_OPAQUE_RECT_PIPELINE cases=2560 color_thresholds=2295 empty_fallback=1120 preclear_authorized_pixel_differences=167484 final_rgba_equal=true tiling_cases=2",
    "F0_OPAQUE_HQ_COUNTERFACTUAL differences=390 rejected_by_force_hq_guard=true real_engine_default_LP=true",
    "F0_OPAQUE_RECT_QUAD fast=4 fallback=36 original_D2_rgba_equal=true mutations_fallback=true inherited_D2_adversarial_different_cases=8",
    "F0_D13_D2_INHERITED_NEGATIVE diff_pixels=1 extra_exterior_mask_pixel=true alpha=0.37 D14_fallback_equal_D13=true opaque_branch_count=0",
)


@contextlib.contextmanager
def fixture(failure=None):
    with tempfile.TemporaryDirectory(prefix="ox-renderer-preserve-") as directory:
        root = Path(directory)
        base = root / "task"
        old = root / "old"
        verification = base / "verification"
        verification.mkdir(parents=True)
        out = root / "out"
        binary = Path("/tmp/oxd14-final-frozen/renderer-test")
        original_binary = b"controlled renderer bytes"
        artifact = {
            "renderer_test_binary": str(binary),
            "renderer_test_binary_sha256": hashlib.sha256(original_binary).hexdigest(),
            "required_env": {"OX_F0_FIXTURE": "required", "OX_F0_NULL": None},
        }
        virtual = {binary: original_binary,
                   base / "implementation/raster-final-test-artifact.json": json.dumps(artifact).encode()}
        rasters = {}
        svgs = {}
        for scale in (1, 1.25, 1.5, 2):
            data = bytes((17, 31, 63, 255)) * (int(300 * scale) * int(200 * scale))
            for kind in ("previous", "full", "grouped", "union", "flattened"):
                name = f"{scale}-{kind}.rgba"
                rasters[name] = data
                virtual[old / "r4/optimization/D12-offscreen" / name] = data
                if kind in ("previous", "full", "flattened"):
                    virtual[old / "r4/equivalence/D2" / name] = data
        for asset in ("logo-branco", "logo-escuro"):
            for scale in (100, 150, 200):
                data = bytes((63, 31, 17, 255)) * ((128 * scale // 100) * (40 * scale // 100))
                for filtered in ("false", "true"):
                    name = f"{asset}-{scale}-{filtered}"
                    svgs[name + ".rgba"] = data
                    svgs[name + ".meta"] = b"fixture metadata\x00\n"
                    for suffix in (".rgba", ".meta"):
                        for folder in ("raster-svg-control", "raster-svg-after"):
                            virtual[base / "implementation" / folder / (name + suffix)] = svgs[name + suffix]
        namespace = load(SOURCE, ROOT=root, BASE=base, OLD=old, OUT=out)
        outputs = [verification / name for name in (
            "renderer-replay.log", "renderer-execution.json", "renderer-independent.json")]
        state = SimpleNamespace(root=root, out=out, outputs=outputs, effects=[],
                                main=namespace["main"], calls=[], rasters=rasters, svgs=svgs)

        def read(path):
            state.effects.append(("read", path))
            if path in virtual:
                return virtual[path]
            if not path.is_relative_to(root):
                raise AssertionError(f"Non-fixture read: {path}")
            return path.read_bytes()

        def child(command, **kwargs):
            state.effects.append(("child", command))
            state.calls.append((command, kwargs))
            text = "test result: ok. 21 passed; 0 failed; 0 ignored\n"
            text += "\n".join(MARKERS) + "\n"
            text += "F0_FUTURE_SPANS cases=7680 changed_before_later_clear=1 final_rgba_equal=true tiler_fallback=true\n"
            text += "F0_TEXT_DAMAGE cached=true clip_only=false scale=1.25 groups=2 diff_pixels=0\n" * 16
            if failure == "marker":
                text = text.replace(MARKERS[-1], "missing marker")
            if failure == "metadata":
                text = text.replace("diff_pixels=0", "diff_pixels=1")
            kwargs["stdout"].write(text.encode())
            for name, data in rasters.items():
                if failure == "rgba" and name == "2-union.rgba":
                    data = b"!" + data[1:]
                (out / "raster" / name).write_bytes(data)
            for name, data in svgs.items():
                if failure == "svg-meta" and name.endswith(".meta"):
                    data += b"changed"
                (out / "svg" / name).write_bytes(data)
            if failure == "timeout":
                raise subprocess.TimeoutExpired(command, 150)
            return SimpleNamespace(returncode=7 if failure == "exit" else 0)

        with (
            mock.patch.dict(namespace["main"].__globals__, read=read),
            mock.patch.object(namespace["subprocess"], "run", side_effect=child),
            mock.patch.dict(os.environ, {"OX_F0_INHERITED": "must disappear"}),
            contextlib.redirect_stdout(io.StringIO()),
        ):
            yield state


class RendererTests(unittest.TestCase):
    def test_existing_destinations(self):
        collision_cases(self, fixture)

    def test_concurrent_destinations_including_last(self):
        collision_cases(self, fixture, concurrent=True)

    def test_repeat(self):
        repeat_case(self, fixture)

    def test_existing_out_kinds_prevent_reads_reservations_and_child(self):
        for kind in ("file", "directory", "live-link", "dangling-link"):
            with self.subTest(kind=kind), fixture() as state:
                if kind == "file":
                    state.out.write_bytes(b"retained")
                elif kind == "directory":
                    state.out.mkdir()
                else:
                    target = state.root / "target"
                    if kind == "live-link":
                        target.mkdir()
                    state.out.symlink_to(target)
                with self.assertRaises(FileExistsError):
                    state.main()
                self.assertEqual(state.effects, [])
                self.assertTrue(all(not path.exists() for path in state.outputs))

    def test_nominal_full_contract_and_timeout(self):
        with fixture() as state:
            state.main()
            result = json.loads(state.outputs[-1].read_bytes())
            execution = json.loads(state.outputs[1].read_bytes())
            self.assertEqual(result["status"], "FINAL_RENDERER_REPLAYED")
            self.assertEqual((result["tests"], result["retained_r5_raster_tests"], result["metadata_cases_exact"]), (21, 19, 16))
            self.assertEqual(result["raster_buffers_equal_D12"], list(state.rasters))
            self.assertEqual(len(result["svg_buffers_equal_control_and_successor"]), 12)
            self.assertTrue(result["twelve_controls_equal_D2"])
            self.assertTrue(result["binary_pre_post_equal"])
            self.assertTrue(result["svg_text_final_expected_transparent"])
            self.assertEqual(result["command"], execution["command"])
            command, kwargs = state.calls[0]
            self.assertEqual(command, ["/tmp/oxd14-final-frozen/renderer-test", "f0_", "--nocapture", "--test-threads=1"])
            self.assertEqual(kwargs["timeout"], 150)
            self.assertNotIn("OX_F0_INHERITED", kwargs["env"])
            self.assertNotIn("OX_F0_NULL", kwargs["env"])
            self.assertEqual(kwargs["env"]["OX_F0_FIXTURE"], "required")
            for name, data in state.rasters.items():
                self.assertEqual((state.out / "raster" / name).read_bytes(), data)

    def test_failures_retain_raw_and_never_publish_success(self):
        for failure in ("exit", "timeout", "rgba", "svg-meta", "marker", "metadata"):
            with self.subTest(failure=failure), fixture(failure) as state:
                with self.assertRaises((AssertionError, subprocess.TimeoutExpired)):
                    state.main()
                self.assertTrue(state.outputs[0].read_bytes().startswith(b"test result:"))
                self.assertEqual(state.outputs[-1].read_bytes(), b"")
                if failure != "timeout":
                    self.assertEqual(json.loads(state.outputs[1].read_bytes())["exit"], 7 if failure == "exit" else 0)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument("--source", type=Path, default=SOURCE)
    options, remaining = parser.parse_known_args()
    SOURCE = options.source
    unittest.main(argv=[__file__, *remaining])
