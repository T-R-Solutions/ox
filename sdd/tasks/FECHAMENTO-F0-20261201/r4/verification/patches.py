"""Strict in-memory application of consolidated diffs to qualified archives."""
import hashlib
import json
from pathlib import Path
import re
import tarfile

HERE = Path(__file__).resolve().parent
OPT = HERE.parent / "optimization"
ROOT = Path("/tmp/ox-f0-r4-candidate-D12")


def read(path):
    assert all(not p.is_symlink() for p in [path, *path.parents])
    return path.read_bytes()


def apply(original, delta):
    source = original.decode().splitlines(keepends=True)
    patch = delta.decode().splitlines(keepends=True)
    assert patch[0].startswith("--- ") and patch[1].startswith("+++ ")
    output, cursor, i = [], 0, 2
    while i < len(patch):
        match = re.fullmatch(r"@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@[^\n]*\n?", patch[i])
        assert match is not None, patch[i]
        start = max(0, int(match[1]) - 1)
        old_count = int(match[2]) if match[2] is not None else 1
        new_count = int(match[4]) if match[4] is not None else 1
        assert start >= cursor
        output.extend(source[cursor:start])
        cursor, old_used, new_used = start, 0, 0
        i += 1
        while i < len(patch) and not patch[i].startswith("@@ "):
            line = patch[i]
            assert line[:1] in (" ", "+", "-")
            if line[0] in " -":
                assert cursor < len(source) and source[cursor] == line[1:]
                cursor += 1
                old_used += 1
            if line[0] in " +":
                output.append(line[1:])
                new_used += 1
            i += 1
        assert old_used == old_count and new_used == new_count
    output.extend(source[cursor:])
    return "".join(output).encode()


def archive_files(path, prefix):
    with tarfile.open(path) as tf:
        members = tf.getmembers()
        assert all(m.isfile() and m.name.startswith(prefix + "/") and ".." not in Path(m.name).parts for m in members)
        return {m.name[len(prefix) + 1:]: tf.extractfile(m).read() for m in members}


def main():
    delivery = json.loads(read(OPT / "D12-delivery.json"))
    for entry in delivery["files"]:
        path = Path(entry["path"])
        assert ".." not in path.parts
        if not path.is_absolute():
            path = HERE.parents[4] / path
        assert path.is_relative_to(OPT)
        raw = read(path)
        assert len(raw) == entry["bytes"] and hashlib.sha256(raw).hexdigest() == entry["sha256"]
    renderer = archive_files(Path("/tmp/ox-f0-r3-origin-iN6qcGOQ/iced_tiny_skia-0.14.0.crate"), "iced_tiny_skia-0.14.0")
    tiny = archive_files(Path("/home/rodrigo/Projetos/ox/.cache/ox/cargo-home/registry/cache/index.crates.io-1949cf8c6b5b557f/tiny-skia-0.11.4.crate"), "tiny-skia-0.11.4")
    records = []
    for name in ("lib.rs", "layer.rs", "engine.rs"):
        patch = OPT / ("D12-pristine-renderer-src_" + name + ".diff")
        target = ROOT / "iced_tiny_skia-0.14.0/src" / name
        assert apply(renderer["src/" + name], read(patch)) == read(target)
        records.append({"archive": "iced_tiny_skia-0.14.0", "source": "src/" + name, "diff": patch.name})
    for name in ("painter.rs", "pipeline/blitter.rs"):
        patch = OPT / ("D12-tiny-skia-src_" + name.replace("/", "_") + ".diff")
        target = ROOT / "tiny-skia-0.11.4/src" / name
        assert apply(tiny["src/" + name], read(patch)) == read(target)
        records.append({"archive": "tiny-skia-0.11.4", "source": "src/" + name, "diff": patch.name})
    result = {"status": "D12_PATCHES_RECOMPOSED", "delivery_entries_current": len(delivery["files"]),
              "consolidated_patches_exact": records,
              "method": "Own strict unified-diff parser verifies old context and hunk counts, applies changes in memory to exact qualified archive bytes and compares complete results with frozen source inputs.",
              "limits": "No source mutation, package extraction or build performed. External source inputs/cache/toolchain remain required for a complete rebuild."}
    (HERE / "D12-patches-independent.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
