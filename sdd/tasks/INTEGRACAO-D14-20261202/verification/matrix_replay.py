"""Independently reduce current retained raw observations with the reviewed F0 parser."""

import argparse
import hashlib
import importlib.util
import json
import sys
from pathlib import Path

sys.dont_write_bytecode = True
ROOT = Path("/home/rodrigo/Projetos/ox")
BASE = ROOT / "sdd/tasks/INTEGRACAO-D14-20261202"


def read(path):
    if not (path.is_file() and path.resolve(strict=True) == path):
        raise AssertionError(path)
    return path.read_bytes()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("bundle", type=Path)
    parser.add_argument("--raw-root", type=Path, required=True)
    args = parser.parse_args()
    bundle = args.bundle.absolute()
    if not (bundle.is_relative_to(BASE / "gui")):
        raise AssertionError
    raw_root = args.raw_root.absolute()
    if not (raw_root.parent == Path("/tmp") and raw_root.name.startswith("oxd14-")):
        raise AssertionError
    spec = importlib.util.spec_from_file_location(
        "raw_f0_parser", ROOT / "sdd/tasks/FECHAMENTO-F0-20261201/r5/verification/reduce_gui.py"
    )
    reducer = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(reducer)
    reducer.GUI = BASE / "gui"
    manifest = json.loads(read(bundle / "manifest.json"))
    checked = []
    material = {}
    for row in manifest:
        relative = Path(row["relative"])
        if not (not relative.is_absolute() and ".." not in relative.parts):
            raise AssertionError
        raw = Path(row["raw_path"])
        if not (raw == raw_root / relative and row["observed"]):
            raise AssertionError
        body = read(raw)
        if not (len(body) == row["bytes"] and hashlib.sha256(body).hexdigest() == row["sha256"]):
            raise AssertionError
        if "retained_as" in row:
            if not (row["retained_as"] == str(relative)):
                raise AssertionError
            retained = bundle / relative
            if not (read(retained) == body):
                raise AssertionError
            material[str(retained)] = retained
        else:
            if not (row.get("retention_limit") and len(body) > 1024 * 1024):
                raise AssertionError
            material[str(bundle / relative)] = raw
        checked.append(str(relative))

    def read_material(path):
        if str(path) not in material:
            raise AssertionError(path)
        return read(material[str(path)])

    reducer.read = read_material
    summary = json.loads(read(bundle / "summary.json"))
    artifact_path = Path("/tmp/oxd14-final-frozen/artifact.json")
    if not (summary["artifact"] == str(artifact_path)):
        raise AssertionError
    artifact_bytes = read(artifact_path)
    artifact = json.loads(artifact_bytes)
    if not (hashlib.sha256(artifact_bytes).hexdigest() == summary["artifact_sha256"]):
        raise AssertionError
    if not (set(summary["executables"]) == {artifact["app_binary"], artifact["test_binary"]}):
        raise AssertionError
    launcher = ROOT / "sdd/tasks/FECHAMENTO-F0-20261201/r3/gui/run_native.py"
    if not (hashlib.sha256(read(launcher)).hexdigest() == summary["launcher_sha256"]):
        raise AssertionError
    execution = json.loads(read(BASE / "gui/matrix-execution.json"))
    if not (execution["working_directory"] == str(ROOT) and execution["exit"] == 0):
        raise AssertionError
    if not (execution["raw_output_directory"] == str(raw_root)):
        raise AssertionError
    if not (
        execution["argv"]
        == [
            "/usr/bin/python3",
            "-B",
            "sdd/tasks/INTEGRACAO-D14-20261202/gui/native-round.py",
            str(artifact_path),
            "matrix",
            "matrix",
        ]
    ):
        raise AssertionError
    if not (
        execution["wrapper_snapshot"] == "sdd/tasks/INTEGRACAO-D14-20261202/gui/matrix-runner.py"
    ):
        raise AssertionError
    if not (
        hashlib.sha256(read(ROOT / execution["wrapper_snapshot"])).hexdigest()
        == execution["wrapper_sha256"]
    ):
        raise AssertionError
    if not (ROOT / execution["launcher"] == launcher):
        raise AssertionError
    if not (execution["launcher_sha256"] == summary["launcher_sha256"]):
        raise AssertionError
    for name, expected in summary["executables"].items():
        path = Path(name)
        if not (path.is_relative_to(artifact_path.parent)):
            raise AssertionError
        if not (hashlib.sha256(read(path)).hexdigest() == expected):
            raise AssertionError
    rows = []
    for backend in ("x11", "wayland"):
        if not (summary["runs"][backend]["exit"] == 0):
            raise AssertionError
        run = bundle / (backend + "-matrix")
        launch = json.loads(read_material(run / "launch.json"))
        if not (
            launch["artifact_contents"] == artifact and launch["artifact"] == str(artifact_path)
        ):
            raise AssertionError
        if not (launch["backend"] == backend and launch["mode"] == "matrix"):
            raise AssertionError
        if not (launch["artifact_sha256"] == summary["artifact_sha256"]):
            raise AssertionError
        if not (launch["launcher_sha256"] == summary["launcher_sha256"]):
            raise AssertionError
        cells = run / (backend + "-matrix")
        if backend == "x11":
            if not (json.loads(read_material(cells / "inputs.json"))["artifact"] == artifact):
                raise AssertionError
        for scale in (1, 1.5, 2):
            for width, height in ((640, 480), (900, 700)):
                name = (
                    f"x11-{scale:g}-{width}x{height}"
                    if backend == "x11"
                    else f"wayland-{int(scale * 100)}-{width}x{height}"
                )
                row = getattr(reducer, backend)(cells / name, scale, width, height)
                row["backend"] = backend
                (reported,) = [r for r in summary["runs"][backend]["cells"] if r["cell"] == name]
                for field, observed in [
                    ("response_ms", row["maximum_response_ms"]),
                    ("frame_ms", row["maximum_frame_ms"]),
                    ("rss_kib", row["maximum_rss_kib"]),
                ]:
                    if not (reported[field] == observed):
                        raise AssertionError
                if not (reported["idle_cpu_percent"] == row["cpu_percent_each"]):
                    raise AssertionError
                if backend == "wayland":
                    data = json.loads(read_material(cells / name / "samples.json"))
                    if not (
                        data["binary"] == artifact["app_binary"]
                        and data["binary_sha256"] == artifact["app_binary_sha256"]
                    ):
                        raise AssertionError
                    if not (data["scale"] == scale and data["logical_size"] == [width, height]):
                        raise AssertionError
                    if not (
                        data["physical_client_size"] == [int(width * scale), int(height * scale)]
                    ):
                        raise AssertionError
                    if not (data["client_timer_active"]):
                        raise AssertionError
                rows.append(row)
    result = {
        "status": "FINAL_TWELVE_CELLS_RECOMPOSED",
        "cells": rows,
        "retained_files_checked": len(checked),
        "passed_cells": sum(r["passed"] for r in rows),
        "measured_responses": sum(r["responses"] for r in rows),
        "warmups": sum(r["warmups"] for r in rows),
        "idle_windows": sum(len(r["cpu_percent_each"]) for r in rows),
        "raw_root": str(raw_root),
        "outer_wrapper_execution_bound_separately": True,
        "method": "Run reviewed independent raw F0 parsers against complete current observations; read only exact raw paths manifested under the explicitly delivered nominal root, compare complete retained copies and identities, recompute monotonic response maxima, correlated PID/geometry/client-return frames, sampled RSS and ticks/Hz/wall idle CPU before comparing collector summaries. Bind launcher/artifact/frozen bytes.",
        "limits": "No GUI operation by verifier. Existing X11 +2 ms frame-correlation allowance retained. Nested observation overhead, sampled RSS and client return do not prove physical scanout or universal support. Warmups remain separate from the 240 measured samples; all valid measured samples retained.",
    }
    (BASE / "verification/matrix-independent.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({k: v for k, v in result.items() if k != "cells"}, indent=2))
    print(
        json.dumps([{k: v for k, v in r.items() if k != "decomposition"} for r in rows], indent=2)
    )


if __name__ == "__main__":
    main()
