"""Independent pixel recomposition from named raw RGBA test outputs; no display."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
EQUIVALENCE = HERE.parent / "equivalence"


def pixels(variant, scale, kind):
    assert variant in "ABC" and scale in [1, 1.25, 1.5, 2]
    data = (EQUIVALENCE / variant / f"{scale}-{kind}.rgba").read_bytes()
    assert len(data) == int(300 * scale) * int(200 * scale) * 4
    return data


def difference(first, second, width):
    assert len(first) == len(second)
    if first == second:
        return {"different_pixels": 0, "bbox_inclusive": None}
    indices = [index // 4 for index in range(0, len(first), 4) if first[index:index + 4] != second[index:index + 4]]
    return {"different_pixels": len(indices),
            "bbox_inclusive": [min(index % width for index in indices), min(index // width for index in indices),
                               max(index % width for index in indices), max(index // width for index in indices)]}


def observe():
    rows = []
    for scale in [1, 1.25, 1.5, 2]:
        width = int(300 * scale)
        for variant in "ABC":
            reference = pixels(variant, scale, "full")
            rows.append({"variant": variant, "scale": scale,
                         **{kind: difference(pixels(variant, scale, kind), reference, width)
                            for kind in ["grouped", "union", "flattened"]}})
        assert pixels("B", scale, "full") == pixels("C", scale, "full")
        assert pixels("A", scale, "flattened") == pixels("B", scale, "flattened") == pixels("C", scale, "flattened")
        assert pixels("A", scale, "full") == pixels("A", scale, "flattened")
    assert [row["flattened"]["different_pixels"] for row in rows if row["variant"] == "C"] == [2542, 5096, 7207, 13130]
    assert all(row["union"]["different_pixels"] == 0 for row in rows)
    assert [row["grouped"]["different_pixels"] for row in rows if row["variant"] == "B"] == [0, 108, 0, 0]
    return {"status": "OBSERVED_REGRESSION", "rows": rows,
            "B_C_full_bytes_equal": True, "A_B_C_flattened_bytes_equal": True,
            "A_full_matches_flattened_every_scale": True,
            "method": "Raw file length checks and independent exact pixel comparison with local bounding boxes; no threshold or mask.",
            "limits": ["Rendering command not rerun; this recomposes metrics from archived raw outputs.",
                       "Synthetic offscreen renderer fixture; not a renewed layout review or native presentation timing.",
                       "Source/formula review and runtime test logs are separate evidence required to interpret the oracle."]}


if __name__ == "__main__":
    print(json.dumps(observe(), indent=2))
