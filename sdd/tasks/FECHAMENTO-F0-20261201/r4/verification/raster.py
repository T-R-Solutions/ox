"""Recompose exact D raster comparisons from permitted RGBA inputs."""

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
BASE = HERE.parent / "equivalence" / "D"
CONTROL = HERE.parents[1] / "r3" / "equivalence"


def read(path, scale):
    if not (all(not part.is_symlink() for part in [path, *path.parents])):
        raise AssertionError
    raw = path.read_bytes()
    if not (len(raw) == int(300 * scale) * int(200 * scale) * 4):
        raise AssertionError
    return raw


def diff(first, second):
    if not (len(first) == len(second)):
        raise AssertionError
    return sum(first[i : i + 4] != second[i : i + 4] for i in range(0, len(first), 4))


def main():
    rows = []
    for scale in (1, 1.25, 1.5, 2):
        full = read(BASE / f"{scale}-full.rgba", scale)
        flattened = read(BASE / f"{scale}-flattened.rgba", scale)
        prior = read(CONTROL / "A" / f"{scale}-flattened.rgba", scale)
        changed = [i for i in range(0, len(prior), 4) if prior[i : i + 4] != flattened[i : i + 4]]
        width = int(300 * scale)
        rows.append(
            {
                "scale": scale,
                **{
                    f"{kind}_vs_full_px": diff(read(BASE / f"{scale}-{kind}.rgba", scale), full)
                    for kind in ("grouped", "union", "flattened")
                },
                "D_flattened_vs_r3_A_flattened_px": len(changed),
                "all_prior_changes_right_of_explicit_text_clip": all(
                    i // 4 % width >= (115.775 + 77.55) * scale for i in changed
                ),
                "all_candidate_changed_pixels_background": all(
                    flattened[i : i + 4] == flattened[:4] for i in changed
                ),
            }
        )
    result = {
        "status": "RAW_RASTER_RECOMPOSED",
        "rows": rows,
        "D_all_internal_exact": all(
            r[f"{k}_vs_full_px"] == 0 for r in rows for k in ("grouped", "union", "flattened")
        ),
        "method": "Independent whole-buffer RGBA pixel counts; no producer imports, mask or tolerance.",
        "limits": "Archived output only; does not execute renderer. Source review and selective replay remain separate. Internal exactness alone does not establish independent geometry.",
    }
    (HERE / "raster-independent.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
