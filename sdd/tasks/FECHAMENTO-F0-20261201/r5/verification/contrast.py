"""Recompose explicitly archived A/B contrast; keep both valid failures."""

import hashlib
import importlib
import json
import statistics
import sys
from pathlib import Path

sys.dont_write_bytecode = True
reduce_gui = importlib.import_module("reduce_gui")

HERE = Path(__file__).resolve().parent


def main():
    base = HERE.parent / "gui/profile-contrast"
    manifest = json.loads(reduce_gui.read(base / "manifest.json"))
    checked = 0
    for row in manifest:
        if "retained_as" in row:
            relative = Path(row["retained_as"])
            if not (not relative.is_absolute() and ".." not in relative.parts):
                raise AssertionError
            data = reduce_gui.read(base / relative)
            if not (
                len(data) == row["bytes"] and hashlib.sha256(data).hexdigest() == row["sha256"]
            ):
                raise AssertionError
            checked += 1
    rows = []
    for label, artifact in [
        ("A", HERE.parents[1] / "r4/optimization/D12-artifact.json"),
        ("B", HERE.parent / "implementation/artifact.json"),
    ]:
        cell = base / (label + "-x11-diagnostic/x11-diagnostic/x11-2-900x700")
        result = reduce_gui.x11(cell, 2, 900, 700)
        bindings = json.loads(reduce_gui.read(cell.parent / "inputs.json"))
        if not (bindings["artifact"] == json.loads(artifact.read_bytes())):
            raise AssertionError
        summary = json.loads(reduce_gui.read(cell.parent / "summary.json"))
        (observed,) = summary["cells"]
        if not (observed["maximum_response_ms"] == result["maximum_response_ms"]):
            raise AssertionError
        if not (observed["maximum_client_frame_ms"] == result["maximum_frame_ms"]):
            raise AssertionError
        if not (observed["peak_rss_kib"] == result["maximum_rss_kib"]):
            raise AssertionError
        if not (observed["exit"] == 0 and (not observed["timeout"])):
            raise AssertionError
        result["variant"] = label
        result["median_response_ms"] = statistics.median(
            r["response_ms"] for r in result["decomposition"]
        )
        result["median_heaviest_frame_ms"] = statistics.median(
            max(r["frame_ms"]) for r in result["decomposition"]
        )
        result["median_post_last_frame_ms"] = statistics.median(
            r["post_last_return_ms"] for r in result["decomposition"]
        )
        rows.append(result)
    result = {
        "status": "PROFILE_CONTRAST_RECOMPOSED",
        "archived_files_checked": checked,
        "rows": rows,
        "method": "Own parsers applied to archived raw response/frame/RSS/CPU logs; recompute reported monotonic maxima, epoch frame correlation and ticks/Hz/wall; compare summaries only after reduction; bind inputs artifact to frozen variants.",
        "limits": "Sequential A/B on one cell, no randomized/interleaved confidence claim, not the twelve-cell matrix. Wall-clock frame reductions do not identify CPU instruction cost. Both valid failures retained. Archive bytes compared to manifest; external originals not reread.",
    }
    (HERE / "profile-contrast-independent.json").write_text(json.dumps(result, indent=2) + "\n")
    print(
        json.dumps(
            {
                "status": result["status"],
                "archived_files_checked": checked,
                "rows": [{k: x for k, x in r.items() if k != "decomposition"} for r in rows],
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
