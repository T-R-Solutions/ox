#!/usr/bin/env python3
import difflib
import os
import stat
from pathlib import Path

OUT = Path(__file__).resolve().parent
P = Path("/tmp/ox-f0-r4-candidate-D2/iced_tiny_skia-0.14.0/src/layer.rs")


def checked_path(path, root, *, optional=False, directory=False):
    if ".." in path.parts or ".." in root.parts:
        raise ValueError(f"Parent traversal is not permitted: {path}")
    path = path.absolute()
    root = root.absolute()
    if not path.is_relative_to(root):
        raise ValueError(f"Path is outside the declared root: {path}")
    components = [*reversed(path.parents), path]
    for current in components[1:]:
        try:
            info = current.lstat()
        except FileNotFoundError:
            if optional and current == path:
                return None
            raise
        is_directory = current != path or directory
        valid_type = stat.S_ISDIR(info.st_mode) if is_directory else stat.S_ISREG(info.st_mode)
        system_tmp = current == Path("/tmp")
        trusted_tmp = system_tmp and info.st_mode & stat.S_ISVTX
        owned = info.st_uid in (0, os.getuid()) or trusted_tmp
        if current.is_relative_to(root):
            owned = info.st_uid == os.getuid()
        if (
            not valid_type
            or not owned
            or (info.st_mode & 0o022 and not trusted_tmp)
        ):
            raise ValueError(
                f"Expected an owned ordinary path protected from other writers: {current}"
            )
    return path


def prepare_changes(sources, destinations):
    originals = {}
    for path, root in {**sources, **destinations}.items():
        present = checked_path(path, root, optional=path not in sources)
        originals[path] = path.read_bytes() if present is not None else None
    return originals


def apply_changes(changes, originals, roots):
    for path, original in originals.items():
        present = checked_path(path, roots[path], optional=original is None)
        current = path.read_bytes() if present is not None else None
        if current != original:
            raise RuntimeError(f"Input or destination changed before applying candidate patch: {path}")
    for path, content in changes.items():
        path.write_bytes(content)


def main():
    sources = {
        P: P.parent.parent,
    }
    destinations = {
        P: P.parent.parent,
        OUT / "D2-text-damage.diff": OUT,
    }
    originals = prepare_changes(sources, destinations)
    changes = {}
    before = originals[P].decode()
    start = before.index("        let text = damage::diff(")
    end = before.index("\n        let primitives = damage::list(", start)
    replacement = """        // Item bounds are local to their own transform. Metadata-only changes
        // must invalidate both placements even when the cached Text is equal.
        let text_bounds = |item: &Item<Text>| {
            let clip = item.clip_bounds() * item.transformation();
            item.as_slice().iter().filter_map(Text::visible_bounds)
                .map(|bounds| bounds * item.transformation())
                .filter_map(|bounds| bounds.intersection(&clip))
                .collect::<Vec<_>>()
        };
        let text = damage::diff(
            &previous.text,
            &current.text,
            text_bounds,
            |text_a, text_b| {
                if text_a.transformation() != text_b.transformation()
                    || text_a.clip_bounds() != text_b.clip_bounds() {
                    return text_bounds(text_a).into_iter().chain(text_bounds(text_b)).collect();
                }
                let clip = text_a.clip_bounds() * text_a.transformation();
                damage::list(
                    text_a.as_slice(),
                    text_b.as_slice(),
                    |text| {
                        text.visible_bounds().into_iter()
                            .map(|bounds| bounds * text_a.transformation())
                            .filter_map(|bounds| bounds.intersection(&clip))
                            .collect()
                    },
                    |text_a, text_b| text_a == text_b,
                )
            },
        );
"""
    after = before[:start] + replacement + before[end:]
    changes[P] = after.encode()
    difference = "".join(
        difflib.unified_diff(
            before.splitlines(True),
            after.splitlines(True),
            fromfile="D/layer.rs",
            tofile="D2/layer.rs",
        )
    )
    changes[OUT / "D2-text-damage.diff"] = difference.encode()

    apply_changes(changes, originals, {**sources, **destinations})
    print(P)


if __name__ == "__main__":
    main()
