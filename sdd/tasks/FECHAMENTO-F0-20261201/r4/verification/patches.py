"""Strict in-memory application of consolidated diffs to qualified archives."""

import hashlib
import json
import re
import tarfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
OPT = HERE.parent / "optimization"
ROOT = Path("/tmp/ox-f0-r4-candidate-D12")


def read(path):
    if not (all(not p.is_symlink() for p in [path, *path.parents])):
        raise AssertionError
    return path.read_bytes()


def apply(original, delta):
    source = original.decode().splitlines(keepends=True)
    patch = delta.decode().splitlines(keepends=True)
    if not (patch[0].startswith("--- ") and patch[1].startswith("+++ ")):
        raise AssertionError
    output, cursor, i = [], 0, 2
    while i < len(patch):
        match = re.fullmatch(r"@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@[^\n]*\n?", patch[i])
        if not (match is not None):
            raise AssertionError(patch[i])
        start = max(0, int(match[1]) - 1)
        old_count = int(match[2]) if match[2] is not None else 1
        new_count = int(match[4]) if match[4] is not None else 1
        if not (start >= cursor):
            raise AssertionError
        output.extend(source[cursor:start])
        cursor, old_used, new_used = start, 0, 0
        i += 1
        while i < len(patch) and not patch[i].startswith("@@ "):
            line = patch[i]
            if line[:1] not in (" ", "+", "-"):
                raise AssertionError
            if line[0] in " -":
                if not (cursor < len(source) and source[cursor] == line[1:]):
                    raise AssertionError
                cursor += 1
                old_used += 1
            if line[0] in " +":
                output.append(line[1:])
                new_used += 1
            i += 1
        if not (old_used == old_count and new_used == new_count):
            raise AssertionError
    output.extend(source[cursor:])
    return "".join(output).encode()


def archive_files(path, prefix):
    with tarfile.open(path) as tf:
        members = tf.getmembers()
        if not (
            all(
                m.isfile() and m.name.startswith(prefix + "/") and (".." not in Path(m.name).parts)
                for m in members
            )
        ):
            raise AssertionError
        return {m.name[len(prefix) + 1 :]: tf.extractfile(m).read() for m in members}


def main():
    delivery = json.loads(read(OPT / "D12-delivery.json"))
    for entry in delivery["files"]:
        path = Path(entry["path"])
        if not (".." not in path.parts):
            raise AssertionError
        if not path.is_absolute():
            path = HERE.parents[4] / path
        if not (path.is_relative_to(OPT)):
            raise AssertionError
        raw = read(path)
        if not (len(raw) == entry["bytes"] and hashlib.sha256(raw).hexdigest() == entry["sha256"]):
            raise AssertionError
    renderer = archive_files(
        Path("/tmp/ox-f0-r3-origin-iN6qcGOQ/iced_tiny_skia-0.14.0.crate"), "iced_tiny_skia-0.14.0"
    )
    tiny = archive_files(
        Path(
            "/home/rodrigo/Projetos/ox/.cache/ox/cargo-home/registry/cache/index.crates.io-1949cf8c6b5b557f/tiny-skia-0.11.4.crate"
        ),
        "tiny-skia-0.11.4",
    )
    records = []
    for name in ("lib.rs", "layer.rs", "engine.rs"):
        patch = OPT / ("D12-pristine-renderer-src_" + name + ".diff")
        target = ROOT / "iced_tiny_skia-0.14.0/src" / name
        if not (apply(renderer["src/" + name], read(patch)) == read(target)):
            raise AssertionError
        records.append(
            {"archive": "iced_tiny_skia-0.14.0", "source": "src/" + name, "diff": patch.name}
        )
    for name in ("painter.rs", "pipeline/blitter.rs"):
        patch = OPT / ("D12-tiny-skia-src_" + name.replace("/", "_") + ".diff")
        target = ROOT / "tiny-skia-0.11.4/src" / name
        if not (apply(tiny["src/" + name], read(patch)) == read(target)):
            raise AssertionError
        records.append({"archive": "tiny-skia-0.11.4", "source": "src/" + name, "diff": patch.name})
    result = {
        "status": "D12_PATCHES_RECOMPOSED",
        "delivery_entries_current": len(delivery["files"]),
        "consolidated_patches_exact": records,
        "method": "Own strict unified-diff parser verifies old context and hunk counts, applies changes in memory to exact qualified archive bytes and compares complete results with frozen source inputs.",
        "limits": "No source mutation, package extraction or build performed. External source inputs/cache/toolchain remain required for a complete rebuild.",
    }
    (HERE / "D12-patches-independent.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
