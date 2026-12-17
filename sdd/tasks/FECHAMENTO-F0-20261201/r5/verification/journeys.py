"""Recompose focus pixels and inspect named native journey assertions."""

import hashlib
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
BASE = HERE.parent / "gui/final-journeys"
EXTERNAL = Path("/tmp/ox-f0-r4-gui-r5-bZtYQ0vL")


def read(path):
    if not (path.is_relative_to(BASE) or path.is_relative_to(EXTERNAL)):
        raise AssertionError
    if not (all(not p.is_symlink() for p in [path, *path.parents])):
        raise AssertionError
    return path.read_bytes()


def ppm(raw):
    position, tokens = 0, []
    while len(tokens) < 4:
        while raw[position : position + 1].isspace():
            position += 1
        if raw[position : position + 1] == b"#":
            position = raw.index(b"\n", position) + 1
            continue
        end = position
        while not raw[end : end + 1].isspace():
            end += 1
        tokens.append(raw[position:end])
        position = end
    if not (tokens[0] == b"P6" and tokens[3] == b"255"):
        raise AssertionError
    if raw[position : position + 2] == b"\r\n":
        position += 2
    else:
        if not (raw[position : position + 1].isspace()):
            raise AssertionError
        position += 1
    width, height = map(int, tokens[1:3])
    pixels = raw[position:]
    if not (len(pixels) == width * height * 3):
        raise AssertionError
    return width, height, pixels


def main():
    manifest = json.loads(read(BASE / "manifest.json"))
    archived = 0
    for row in manifest:
        if "retained_as" in row:
            relative = Path(row["retained_as"])
            if not (not relative.is_absolute() and ".." not in relative.parts):
                raise AssertionError
            raw = read(BASE / relative)
            if not (len(raw) == row["bytes"] and hashlib.sha256(raw).hexdigest() == row["sha256"]):
                raise AssertionError
            archived += 1
    names = [
        "keyboard_focus_activation_and_exit--keyboard-before-focus.ppm",
        "keyboard_focus_activation_and_exit--keyboard-file-focus-backward.ppm",
    ]
    captures = []
    for name in names:
        path = EXTERNAL / "D1-x11-journey/ppm" / name
        (entry,) = [r for r in manifest if r["path"] == str(path)]
        raw = read(path)
        if not (len(raw) == entry["bytes"] and hashlib.sha256(raw).hexdigest() == entry["sha256"]):
            raise AssertionError
        captures.append(ppm(raw))
    (width, height, before), (other_width, other_height, after) = captures
    if not ((width, height) == (other_width, other_height) == (1280, 820)):
        raise AssertionError
    changed = (
        0
        if before == after
        else sum(before[i : i + 3] != after[i : i + 3] for i in range(0, len(before), 3))
    )
    maximum = 0 if before == after else max(abs(a - b) for a, b in zip(before, after, strict=False))
    if not (changed == maximum == 0):
        raise AssertionError
    artifact = json.loads((HERE.parent / "implementation/D14-artifact.json").read_bytes())
    for backend in ("x11", "wayland"):
        folder = "D1-" + backend + "-journey"
        launch = json.loads(read(BASE / folder / "launch.json"))
        if not (launch["artifact_contents"] == artifact):
            raise AssertionError
        if not (read(BASE / (folder + ".exit")).strip() == b"0"):
            raise AssertionError
    cases = (
        "local_task_rendered_flow",
        "cancel_verification_observes_oracle_exit_in_ui",
        "keyboard_focus_activation_and_exit",
    )
    workspaces = []
    for case in cases:
        log = read(BASE / "D1-x11-journey" / (case + ".log")).decode()
        if not (
            f"test {case} ..." in log and "test result: ok. 1 passed; 0 failed; 0 ignored" in log
        ):
            raise AssertionError
        workspaces += re.findall(r"Owned workspace ([^,\n]+), isolated XDG state ([^\n]+)", log)
        points = re.findall(
            r"pointer target=\((\d+),(\d+)\), actual=\((\d+),(\d+)\), same_screen=(true|false)", log
        )
        if not (
            points
            and all((x == ax and y == ay and (same == "true") for x, y, ax, ay, same in points))
        ):
            raise AssertionError
    if not (len(workspaces) == 3 and len({w[0] for w in workspaces}) == 3):
        raise AssertionError
    keyboard = read(BASE / "D1-x11-journey/keyboard_focus_activation_and_exit.log").decode()
    if not ("actual=SHIFT expected=SHIFT" in keyboard and "actual=0" in keyboard):
        raise AssertionError
    if "modifier=shift state=down acknowledged=true" not in keyboard:
        raise AssertionError
    if "modifier=shift state=up acknowledged=true" not in keyboard:
        raise AssertionError
    failure = read(BASE / "D1-x11-journey/local_task_rendered_flow.log").decode()
    if (
        "request_identity=attempt2 result_absent=true owned_producers_absent=true expected_exit=17"
        not in failure
    ):
        raise AssertionError
    wayland = read(BASE / "D1-wayland-journey.launch.log").decode()
    if "Tab=True, Shift+Tab=True" not in wayland:
        raise AssertionError
    if not (
        "preserved its sentinel" in wayland
        and "task, evidence invalidation and cancellation:" in wayland
    ):
        raise AssertionError
    if not (
        re.search(
            "attempt \\.ox-task-\\d+-\\d+; reaped owned producer PIDs \\[\\d+(?:, \\d+)*\\]",
            wayland,
        )
    ):
        raise AssertionError
    result = {
        "status": "D14_NATIVE_JOURNEYS_RECOMPOSED",
        "archived_files_checked": archived,
        "focus_external_files_checked": [
            str(EXTERNAL / "D1-x11-journey/ppm" / name) for name in names
        ],
        "focus_size": [width, height],
        "focus_changed_RGB_pixels": changed,
        "focus_max_channel_delta": maximum,
        "x11_native_test_logs_passed": 3,
        "x11_owned_workspaces_XDG": workspaces,
        "physical_shift_held_and_released": True,
        "wayland_keyboard_task_stale_cancel_assertions": True,
        "both_launchers_exit0": True,
        "both_launch_artifacts_equal_current_D14": True,
        "method": "Verify archived bytes against manifest, bind both launcher records to current frozen D14 artifact, decode the two whole external PPM RGB payloads and compare every pixel/channel; inspect native test assertions, XTEST pointer/Shift traces and owned workspace/attempt/reap records.",
        "limits": "Verifier did not operate GUI. Native behavior observed through launcher/test assertions; Wayland image transitions not independently pixel-recomposed. PPM above 1 MiB retained externally at exact manifest paths. Focus equality does not renew layout review or prove all accessibility.",
    }
    (HERE / "D14-journeys-independent.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
