"""Own PPM focus reduction and inspection of explicitly archived journey logs."""

import json
from pathlib import Path

import d_gui

HERE = Path(__file__).resolve().parent


def observe(variant, folder):
    base = HERE.parent / "gui" / folder
    manifest = json.loads((base / "manifest.json").read_text())
    pairs = 0
    for entry in manifest:
        source = Path(entry["path"])
        if not (source.is_relative_to(d_gui.EXTERNAL)):
            raise AssertionError
        if not (source.relative_to(d_gui.EXTERNAL).parts[0].startswith(variant + "-")):
            raise AssertionError
        if not (all(not p.is_symlink() for p in [source, *source.parents])):
            raise AssertionError
        if "retained_as" in entry:
            relative = Path(entry["retained_as"])
            if not (not relative.is_absolute() and ".." not in relative.parts):
                raise AssertionError
            target = base / relative
            if not (all(not p.is_symlink() for p in [target, *target.parents])):
                raise AssertionError
            if not (source.read_bytes() == target.read_bytes()):
                raise AssertionError
            pairs += 1
    captures = d_gui.EXTERNAL / (variant + "-x11-journey/ppm")
    w, h, before = d_gui.ppm(
        captures / "keyboard_focus_activation_and_exit--keyboard-before-focus.ppm"
    )
    w2, h2, after = d_gui.ppm(
        captures / "keyboard_focus_activation_and_exit--keyboard-file-focus-backward.ppm"
    )
    if not ((w, h) == (w2, h2)):
        raise AssertionError
    changed = sum(before[i : i + 3] != after[i : i + 3] for i in range(0, len(before), 3))
    delta = max(abs(a - b) for a, b in zip(before, after, strict=False))
    for case in (
        "local_task_rendered_flow",
        "cancel_verification_observes_oracle_exit_in_ui",
        "keyboard_focus_activation_and_exit",
    ):
        log = (base / (variant + "-x11-journey") / (case + ".log")).read_text()
        if not (
            f"test {case} ..." in log and "test result: ok. 1 passed; 0 failed; 0 ignored" in log
        ):
            raise AssertionError
    keyboard = (
        base / (variant + "-x11-journey/keyboard_focus_activation_and_exit.log")
    ).read_text()
    if not ("actual=SHIFT expected=SHIFT" in keyboard and "actual=0" in keyboard):
        raise AssertionError
    wayland = (base / (variant + "-wayland-journey.launch.log")).read_text()
    if "Tab=True, Shift+Tab=True" not in wayland:
        raise AssertionError
    if not (
        "preserved its sentinel" in wayland
        and "task, evidence invalidation and cancellation:" in wayland
    ):
        raise AssertionError
    if not ((base / (variant + "-x11-journey.exit")).read_text().strip() == "0"):
        raise AssertionError
    if not ((base / (variant + "-wayland-journey.exit")).read_text().strip() == "0"):
        raise AssertionError
    return {
        "variant": variant,
        "status": "NATIVE_JOURNEY_OBSERVATIONS_REDUCED",
        "archived_pairs_exact": pairs,
        "focus_size": [w, h],
        "focus_different_rgb_pixels": changed,
        "focus_max_channel_delta": delta,
        "x11_test_logs_passed": 3,
        "physical_shift_confirmed": True,
        "wayland_launcher_assertions_inspected": True,
        "method": "Read and compare named archive bytes; decode whole PPM RGB and compute differences; inspect native assertion results and physical modifier trace.",
        "limits": "No GUI replay; Wayland image effects observed through launcher assertions, not independent image recomposition. Frozen variant only; no transfer to a successor.",
    }


if __name__ == "__main__":
    result = observe("D5", "D5-journeys")
    (HERE / "D5-journeys-independent.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))
