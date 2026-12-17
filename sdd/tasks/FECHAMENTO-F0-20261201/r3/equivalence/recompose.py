#!/usr/bin/env python3
"""Recompose named raw RGBA corpus; no image toolkit or source discovery."""

import hashlib
import json
from pathlib import Path

OUT = Path(__file__).resolve().parent


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def load(v, scale, kind):
    p = OUT / v / f"{scale}-{kind}.rgba"
    if not (p.is_file() and (not p.is_symlink())):
        raise AssertionError
    raw = p.read_bytes()
    return raw, dict(path=str(p), bytes=len(raw), sha256=sha(raw))


def compare(a, b, width):
    if not (len(a) == len(b) and len(a) % 4 == 0):
        raise AssertionError
    positions = [i // 4 for i in range(0, len(a), 4) if a[i : i + 4] != b[i : i + 4]]
    return dict(
        different_pixels=len(positions),
        bbox_physical=None
        if not positions
        else [
            min(x % width for x in positions),
            min(x // width for x in positions),
            max(x % width for x in positions),
            max(x // width for x in positions),
        ],
    )


def main():
    inputs = []
    rows = []
    for s in ["1", "1.25", "1.5", "2"]:
        width = int(300 * float(s))
        pixels = {}
        for v in "ABC":
            for kind in ["previous", "full", "grouped", "union", "flattened"]:
                value, identity = load(v, s, kind)
                pixels[v, kind] = value
                inputs.append(identity)
        row = dict(scale=float(s), physical_width=width, physical_height=int(200 * float(s)))
        for v in "ABC":
            row[v] = {
                kind: compare(pixels[v, kind], pixels[v, "full"], width)
                for kind in ["grouped", "union", "flattened"]
            }
        row["A_vs_B_full"] = compare(pixels["A", "full"], pixels["B", "full"], width)
        row["B_vs_C_full"] = compare(pixels["B", "full"], pixels["C", "full"], width)
        row["A_vs_B_flattened"] = compare(pixels["A", "flattened"], pixels["B", "flattened"], width)
        rows.append(row)
    result = dict(
        method="exact premultiplied RGBA, no tolerance or masks; bbox inclusive; scene300x200logical",
        source_sha256=sha((OUT / "offscreen.rs").read_bytes()),
        inputs=inputs,
        results=rows,
        union_preserves_current_C=all(r["C"]["union"]["different_pixels"] == 0 for r in rows),
        A_satisfies_flattened_oracle=all(
            r["A"]["flattened"]["different_pixels"] == 0 for r in rows
        ),
        C_satisfies_flattened_oracle=all(
            r["C"]["flattened"]["different_pixels"] == 0 for r in rows
        ),
        limits="Small deterministic renderer corpus; not complete UI or real compositor. Raw font loaded from identified application fixture. Flattened oracle applies affine transform to logical path/text/clip before identity-group viewport scaling; no damage strategy used by this oracle.",
    )
    (OUT / "result.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({k: v for k, v in result.items() if k not in ["inputs", "results"]}))


if __name__ == "__main__":
    main()
