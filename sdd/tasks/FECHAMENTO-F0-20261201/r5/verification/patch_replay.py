"""Apply only named delivery diffs in memory and compare exact candidate bytes."""

import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
IMPL = HERE.parent / "implementation"
ROOTS = {
    "D12": Path("/tmp/ox-f0-r4-candidate-D12"),
    **{name: Path("/tmp/ox-f0-r5-candidate-" + name) for name in ("D12P", "D13", "D14")},
}


def read(path):
    if not (all(not p.is_symlink() for p in [path, *path.parents])):
        raise AssertionError
    return path.read_bytes()


def apply(original, patch):
    source = original.splitlines(keepends=True)
    lines = patch.splitlines(keepends=True)
    if not (lines[0].startswith(b"--- ") and lines[1].startswith(b"+++ ")):
        raise AssertionError
    result, position, cursor, hunks = [], 0, 2, 0
    while cursor < len(lines):
        match = re.fullmatch(rb"@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@[^\n]*\n", lines[cursor])
        if not (match):
            raise AssertionError((cursor, lines[cursor]))
        old_start, old_count, new_start, new_count = (
            int(x) if x is not None else 1 for x in match.groups()
        )
        old_index = old_start - 1 if old_start else 0
        if not (old_index >= position):
            raise AssertionError
        result += source[position:old_index]
        position = old_index
        if not (len(result) == (new_start - 1 if new_start else 0)):
            raise AssertionError
        used_old, used_new = 0, 0
        cursor += 1
        while used_old < old_count or used_new < new_count:
            line = lines[cursor]
            tag, content = line[:1], line[1:]
            if tag not in (b" ", b"-", b"+"):
                raise AssertionError
            if tag in (b" ", b"-"):
                if not (source[position] == content):
                    raise AssertionError((hunks, position))
                position += 1
                used_old += 1
            if tag in (b" ", b"+"):
                result.append(content)
                used_new += 1
            cursor += 1
        if not (used_old == old_count and used_new == new_count):
            raise AssertionError
        hunks += 1
    result += source[position:]
    return b"".join(result), hunks


def main():
    stages = [
        ("D12", "D12P", "application/Cargo.toml", "profile.diff"),
        (
            "D12P",
            "D13",
            "iced_tiny_skia-0.14.0/src/engine.rs",
            "D13-iced_tiny_skia-0.14.0_src_engine.rs.diff",
        ),
        (
            "D12P",
            "D13",
            "iced_tiny_skia-0.14.0/src/f0_repaint.rs",
            "D13-iced_tiny_skia-0.14.0_src_f0_repaint.rs.diff",
        ),
        (
            "D13",
            "D14",
            "iced_tiny_skia-0.14.0/src/engine.rs",
            "D14-iced_tiny_skia-0.14.0_src_engine.rs.diff",
        ),
        (
            "D13",
            "D14",
            "iced_tiny_skia-0.14.0/src/f0_repaint.rs",
            "D14-iced_tiny_skia-0.14.0_src_f0_repaint.rs.diff",
        ),
        ("D12", "D14", "application/Cargo.toml", "D14-consolidated-application_Cargo.toml.diff"),
        (
            "D12",
            "D14",
            "iced_tiny_skia-0.14.0/src/engine.rs",
            "D14-consolidated-iced_tiny_skia-0.14.0_src_engine.rs.diff",
        ),
        (
            "D12",
            "D14",
            "iced_tiny_skia-0.14.0/src/f0_repaint.rs",
            "D14-consolidated-iced_tiny_skia-0.14.0_src_f0_repaint.rs.diff",
        ),
    ]
    rows = []
    for before, after, relative, filename in stages:
        output, hunks = apply(read(ROOTS[before] / relative), read(IMPL / filename))
        if not (output == read(ROOTS[after] / relative)):
            raise AssertionError(filename)
        rows.append(
            {
                "from": before,
                "to": after,
                "relative": relative,
                "patch": filename,
                "hunks_applied": hunks,
                "result_bytes": len(output),
                "current_target_exact": True,
            }
        )
    if not (
        read(IMPL / "D14-final-engine.rs")
        == read(ROOTS["D14"] / "iced_tiny_skia-0.14.0/src/engine.rs")
    ):
        raise AssertionError
    if not (
        read(IMPL / "D14-final-f0_repaint.rs")
        == read(ROOTS["D14"] / "iced_tiny_skia-0.14.0/src/f0_repaint.rs")
    ):
        raise AssertionError
    result = {
        "status": "DELIVERED_PATCH_CHAIN_APPLIED_EXACTLY",
        "rows": rows,
        "direct_D12_to_D14_three_patches_exact": True,
        "final_source_snapshots_current": True,
        "method": "Own strict unified-hunk application in memory against current frozen-source allowlist paths; check every context/deletion byte, old/new line counts and resulting complete bytes against each successor. Includes runtime, cfg(test) D13 literal oracle and all appended tests.",
        "limits": "No Git, filesystem patch mutation or independent rebuild. Pristine-to-D12 patches retain their earlier independent observations; this replay covers only the new D12-to-D14 experimental chain.",
    }
    (HERE / "D14-patches-independent.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
