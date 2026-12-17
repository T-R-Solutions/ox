"""Independent D GUI raw reduction; no GUI or producer modules executed."""
import json
from pathlib import Path
import re
import x11_metrics

HERE = Path(__file__).resolve().parent
BASE = HERE.parent / "gui/D-observations"
EXTERNAL = Path("/tmp/ox-f0-r4-gui-ncSJzZ52")


def read(path):
    assert path.is_relative_to(BASE) or path.is_relative_to(EXTERNAL)
    assert all(not part.is_symlink() for part in [path, *path.parents])
    return path.read_bytes()


def ppm(path):
    raw = read(path)
    match = re.match(rb"P6\s+(\d+)\s+(\d+)\s+255\s", raw)
    assert match is not None
    width, height = map(int, match.groups())
    rgb = raw[match.end():]
    assert len(rgb) == width * height * 3
    return width, height, rgb


def main():
    manifest = json.loads(read(BASE / "manifest.json"))
    archived = []
    for entry in manifest:
        path = Path(entry["path"])
        assert path.is_relative_to(EXTERNAL)
        assert path.relative_to(EXTERNAL).parts[0].startswith("D-")
        if "retained_as" in entry:
            target = BASE / entry["retained_as"]
            assert target.is_relative_to(BASE) and ".." not in Path(entry["retained_as"]).parts
            assert read(path) == read(target)
            archived.append(entry["retained_as"])
    before = EXTERNAL / "D-x11-journey/ppm/keyboard_focus_activation_and_exit--keyboard-before-focus.ppm"
    after = EXTERNAL / "D-x11-journey/ppm/keyboard_focus_activation_and_exit--keyboard-file-focus-backward.ppm"
    w, h, a = ppm(before)
    w2, h2, b = ppm(after)
    assert (w, h) == (w2, h2) == (1280, 820)
    focus_diffs = sum(a[i:i + 3] != b[i:i + 3] for i in range(0, len(a), 3))
    focus_max = max(abs(x - y) for x, y in zip(a, b))
    journeys = []
    for case in ("local_task_rendered_flow", "cancel_verification_observes_oracle_exit_in_ui", "keyboard_focus_activation_and_exit"):
        raw = read(BASE / "D-x11-journey" / (case + ".log")).decode()
        assert f"test {case} ..." in raw and "test result: ok. 1 passed; 0 failed; 0 ignored" in raw
        journeys.append({"case": case, "passed_in_collected_log": True})
    keyboard = read(BASE / "D-x11-journey/keyboard_focus_activation_and_exit.log").decode()
    assert "OX_NATIVE_MODIFIER_HELD keysym=0xffe1 actual=SHIFT expected=SHIFT" in keyboard
    assert "OX_NATIVE_MODIFIER_RELEASED keysym=0xffe1 actual=0" in keyboard
    wayland_log = read(BASE / "D-wayland-journey.launch.log").decode()
    wayland_journey_markers = [marker for marker in (
        "Wayland visible transitions: Tab=True, Shift+Tab=True",
        "Wayland selected the fixture project and preserved its sentinel",
        "Wayland task, evidence invalidation and cancellation:") if marker in wayland_log]
    assert len(wayland_journey_markers) == 3
    for case in ("D-x11-journey", "D-wayland-journey"):
        assert read(BASE / (case + ".exit")).strip() == b"0"
    x11_metrics.ROOT = BASE / "D-x11-diagnostic/x11-diagnostic"
    x11 = [x11_metrics.observe(scale, 900, 700) for scale in (1.5, 2)]
    cell = BASE / "D-wayland-diagnostic/wayland-matrix/wayland-200-900x700"
    samples = json.loads(read(cell / "samples.json"))
    frames, malformed = x11_metrics.records(read(cell / "client.log").decode(), "OX_F0_CLIENT_FRAME", ("pid", "unix_ns", "elapsed_ms", "success", "logical_width", "logical_height", "physical_width", "physical_height", "scale"))
    first = samples["warmups"][0]["start_unix_ns"]
    startup_disposed = all(any(f["line"] > line and int(f["unix_ns"]) < first for f in frames) for line in malformed)
    correlated = []
    for trial in samples["response"]:
        assert trial["observed_ns"] >= trial["start_ns"]
        assert trial["response_ms"] == (trial["observed_ns"] - trial["start_ns"]) / 1e6
        group = [f for f in frames if trial["start_unix_ns"] <= int(f["unix_ns"]) <= trial["observed_unix_ns"]]
        assert group
        assert all((int(f["pid"]), int(f["physical_width"]), int(f["physical_height"]), float(f["logical_width"]), float(f["logical_height"]), float(f["scale"]), f["success"]) == (samples["pid"], 1800, 1400, 900, 700, 2, "true") for f in group)
        correlated.append(group)
    cpu = []
    for window in samples["idle_cpu"]:
        assert window["wall_s"] >= 10 and window["ticks"] >= 0 and window["clock_hz"] > 0
        percent = window["ticks"] / window["clock_hz"] / window["wall_s"] * 100
        assert percent == window["percent_of_one_core"]
        cpu.append(percent)
    response = max(r["response_ms"] for r in samples["response"])
    frame = max(float(f["elapsed_ms"]) for group in correlated for f in group)
    rss = max(r[1] for r in samples["rss_samples_kib"])
    assert rss == samples["max_rss_kib"]
    assert len(samples["response"]) == len(correlated) == 20 and len(samples["warmups"]) == len(cpu) == 3
    assert startup_disposed
    wayland = {"cell": "wayland-200-900x700", "maximum_response_ms": response,
               "maximum_frame_ms": frame, "maximum_rss_kib": rss, "cpu_percent_each": cpu,
               "warmups": 3, "measured": 20, "matched_trials": len(correlated),
               "malformed_startup_lines_disposed": len(malformed),
               "passed": response <= 120 and frame <= 125 and rss <= 65536 and max(cpu) <= 5}
    result = {"status": "D_GUI_RECOMPOSED", "archived_pairs_exact": len(archived),
              "focus": {"width": w, "height": h, "different_rgb_pixels": focus_diffs, "max_channel_delta": focus_max},
              "x11_journeys": journeys, "x11_shift_state_confirmed": True,
              "wayland_journey_markers_inspected": wayland_journey_markers,
              "x11_diagnostic": x11, "wayland_diagnostic": wayland,
              "method": "Own raw parser for diagnostics; PPM RGB decoded and compared, named archive bytes compared, native assertion logs inspected.",
              "limits": "No GUI replay. Wayland journey assertions inspected in launcher log rather than independently recomposed from its captured images. Three diagnostic cells do not replace twelve-cell matrix. Observations belong to frozen D, not D2/D3."}
    (HERE / "D-gui-independent.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({k: v for k, v in result.items() if k not in ("x11_diagnostic", "wayland_journey_markers_inspected")}, indent=2))


if __name__ == "__main__":
    main()
