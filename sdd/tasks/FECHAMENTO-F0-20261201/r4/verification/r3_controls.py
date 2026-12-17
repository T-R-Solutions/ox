"""Independent exact comparisons of preserved, explicitly allowed r3 RGBA."""

import json
from pathlib import Path

BASE = Path(__file__).resolve().parents[2] / "r3" / "equivalence"
OUT = Path(__file__).resolve().parent / "r3-controls-independent.json"


def read(variant, scale, kind):
    path = BASE / variant / f"{scale}-{kind}.rgba"
    if not (all(not part.is_symlink() for part in [path, *path.parents])):
        raise AssertionError
    raw = path.read_bytes()
    if not (len(raw) == int(300 * scale) * int(200 * scale) * 4):
        raise AssertionError
    return raw


def compare(left, right):
    if not (len(left) == len(right)):
        raise AssertionError
    return sum(left[i : i + 4] != right[i : i + 4] for i in range(0, len(left), 4))


def main():
    rows = []
    for scale in (1, 1.25, 1.5, 2):
        explicit = read("A", scale, "flattened")
        for variant in "ABC":
            full = read(variant, scale, "full")
            rows.append(
                {
                    "variant": variant,
                    "scale": scale,
                    "full_vs_explicit_px": compare(full, explicit),
                    "grouped_vs_full_px": compare(read(variant, scale, "grouped"), full),
                    "union_vs_full_px": compare(read(variant, scale, "union"), full),
                    "flattened_equal_A": read(variant, scale, "flattened") == explicit,
                }
            )
        if not (read("B", scale, "full") == read("C", scale, "full")):
            raise AssertionError
    if not (
        [r["full_vs_explicit_px"] for r in rows if r["variant"] == "C"] == [2542, 5096, 7207, 13130]
    ):
        raise AssertionError
    if not ([r["grouped_vs_full_px"] for r in rows if r["variant"] == "B"] == [0, 108, 0, 0]):
        raise AssertionError
    if not (all(r["union_vs_full_px"] == 0 and r["flattened_equal_A"] for r in rows)):
        raise AssertionError
    if not (all(r["full_vs_explicit_px"] == 0 for r in rows if r["variant"] == "A")):
        raise AssertionError
    output = {
        "status": "PRESERVED_NEGATIVES_RECOMPOSED",
        "rows": rows,
        "method": "Exact whole RGBA byte comparisons and pixel counts; no producer imports, masks or tolerance.",
        "limits": "Archived r3 output recomposed; rendering command not rerun. Oracle source inspected separately. No r4 acceptance inferred.",
    }
    OUT.write_text(json.dumps(output, indent=2) + "\n")
    print(json.dumps(output, indent=2))


if __name__ == "__main__":
    main()
