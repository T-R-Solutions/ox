import os
import stat
from pathlib import Path

OUT = Path(__file__).resolve().parent
ROOT = Path("/tmp/ox-f0-r4-candidate-D6")
BASE = Path("/tmp/ox-f0-r4-candidate-D2")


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
        BASE / "application/Cargo.toml": BASE,
        BASE / "application/Cargo.lock": BASE,
        OUT / "D2-engine.rs": OUT,
        ROOT / "iced_tiny_skia-0.14.0/src/f0_quad.rs": ROOT,
    }
    destinations = {
        ROOT / "application/Cargo.toml": ROOT,
        ROOT / "application/Cargo.lock": ROOT,
        ROOT / "iced_tiny_skia-0.14.0/src/engine.rs": ROOT,
        ROOT / "iced_tiny_skia-0.14.0/src/f0_quad.rs": ROOT,
    }
    originals = prepare_changes(sources, destinations)
    changes = {}
    # Restore only exact runtime configuration files; D5 sources remain preserved.
    for rel in ["Cargo.toml", "Cargo.lock"]:
        changes[ROOT / "application" / rel] = originals[BASE / "application" / rel]
    base = originals[OUT / "D2-engine.rs"].decode()
    s = base
    start = s.index("        pixels.fill_path(\n            &path,")
    end = s.index("        if border_width > 0.0 {", start)
    block = s[start:end]
    a = block.index("            &tiny_skia::Paint {")
    b = block.index("            tiny_skia::FillRule::EvenOdd,")
    paint = (
        block[a:b]
        .replace("            &tiny_skia::Paint {", "        let paint = tiny_skia::Paint {", 1)
        .rstrip()
    )
    if not (paint.endswith("},")):
        raise AssertionError
    paint = paint[:-1] + ";\n"
    s = (
        s[:start]
        + paint
        + """        // Paint construction above retains color validation. SourceOver with a
        // transparent solid source is exactly identity, including masked AA.
        // Border-only containers do not need a full-area transparent raster.
        if !matches!(background, Background::Color(color) if color.a == 0.0) {
            pixels.fill_path(&path, &paint, tiny_skia::FillRule::EvenOdd, transform, clip_mask);
        }

"""
        + s[end:]
    )
    a = base.index("    pub fn draw_quad(")
    b = base.index("    pub fn draw_text(", a)
    reference = base[a:b].replace("pub fn draw_quad(", "pub(crate) fn draw_quad_reference(", 1)
    s = s.replace(
        "    pub fn draw_text(", "    #[cfg(test)]\n" + reference + "    pub fn draw_text(", 1
    )
    changes[ROOT / "iced_tiny_skia-0.14.0/src/engine.rs"] = s.encode()
    p = ROOT / "iced_tiny_skia-0.14.0/src/f0_quad.rs"
    s = originals[p].decode()
    a = s.index("#[test]\nfn f0_fill_mask_clip_pipeline_exact()")
    s = s[:a]
    s = s.replace("fn f0_quad_restricted_fill_cost()", "fn f0_quad_transparent_fill_cost()")
    s = s.replace(
        "let color = Background::Color(Color::from_rgb(0.17, 0.37, 0.73));",
        "let color = Background::Color(Color::from_rgba(0.17, 0.37, 0.73, 0.0));",
    )
    s = s.replace(
        "let clip = rect(40.25, 80.75, 70.5, 40.25);", "let clip = rect(0.0, 0.0, 1800.0, 1400.0);"
    )
    s = s.replace(
        "Color::TRANSPARENT,", "Color::TRANSPARENT,\n        Color::from_rgba(0.17,0.37,0.73,-0.0),", 1
    )
    s = s.replace("F0_QUAD_COST", "F0_TRANSPARENT_QUAD_COST")
    changes[p] = s.encode()

    apply_changes(changes, originals, {**sources, **destinations})
    print("D6minimal D2+transparent guard; unused tiny-skia extra source inert, no new graph source")


if __name__ == "__main__":
    main()
