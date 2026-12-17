#!/usr/bin/env python3
import hashlib
import json
from pathlib import Path

OUT = Path(__file__).resolve().parent
GUI = OUT.parent / "gui/measurements"


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    archive = json.loads((GUI / "manifest.json").read_text())
    bindings = []
    for row in archive:
        relative = Path(row["retained_as"])
        if not (not relative.is_absolute() and ".." not in relative.parts):
            raise AssertionError
        p = GUI / relative
        for ancestor in [p, *p.parents]:
            if not (not ancestor.is_symlink()):
                raise AssertionError(ancestor)
        if not (p.stat().st_size == row["bytes"] and sha(p) == row["sha256"]):
            raise AssertionError
        bindings.append(dict(path=str(p), sha256=row["sha256"]))
    data = {
        name: json.loads((OUT / f"{name}-summary.json").read_text())
        for name in ["A-x11", "B-x11", "C-x11", "C-wayland"]
    }
    cells = data["C-x11"]["cells"] + data["C-wayland"]["cells"]
    if not (len(cells) == 12 and sum(c["samples"] for c in cells) == 240):
        raise AssertionError
    result = dict(
        inputs=[
            dict(path=str(OUT / f"{name}-summary.json"), sha256=sha(OUT / f"{name}-summary.json"))
            for name in data
        ],
        archive_manifest=dict(
            path=str(GUI / "manifest.json"),
            sha256=sha(GUI / "manifest.json"),
            entries_verified=len(bindings),
        ),
        C=dict(
            cells=12,
            measured_samples=sum(c["samples"] for c in cells),
            warmups=sum(c["warmups"] for c in cells),
            cpu_windows=sum(c["cpu_windows"] for c in cells),
            passed_cells=sum(c["passed"] for c in cells),
            failed_cells=[c for c in cells if not c["passed"]],
            numeric_limits_pass=all(c["passed"] for c in cells),
        ),
        controls={name: data[name]["cells"] for name in ["A-x11", "B-x11"]},
        conclusion="C improves observed X11 critical-cell timing, but full GUI budget fails Wayland 200%900x700 response120.925719ms>120. Functional/affine failures independently prevent equivalence. Experimental candidate is not apt; no product promotion.",
        limits="Single sequential contemporaneous corpus per variant/cell with declared repetitions; no confidence interval or universal speedup claim. Backend/history source/dependency impact disposition is separate. No new collection performed here.",
    )
    (OUT / "final-summary.json").write_text(json.dumps(result, indent=2) + "\n")
    print(
        json.dumps(
            dict(
                entries_verified=len(bindings),
                C_passed_cells=result["C"]["passed_cells"],
                C_samples=result["C"]["measured_samples"],
                numeric_limits_pass=result["C"]["numeric_limits_pass"],
            )
        )
    )


if __name__ == "__main__":
    main()
