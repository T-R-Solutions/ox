import os
import stat
from pathlib import Path

OUT = Path(__file__).resolve().parent
ROOT = Path("/tmp/ox-f0-r4-candidate-D3/iced_tiny_skia-0.14.0")
BASE = Path("/tmp/ox-f0-r4-candidate-D2/iced_tiny_skia-0.14.0")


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
        OUT / "D2-engine.rs": OUT,
        BASE / "src/lib.rs": BASE,
    }
    destinations = {
        ROOT / "src/engine.rs": ROOT,
        ROOT / "src/lib.rs": ROOT,
    }
    originals = prepare_changes(sources, destinations)
    changes = {}
    base = originals[OUT / "D2-engine.rs"].decode()
    s = base
    needle = "        pixels.fill_path(\n            &path,"
    insert = """        // A binary clip cannot observe edges at least two pixels outside its
        // bounds. Keep the same fill_path rasterizer and coverage pipeline, but
        // avoid shading the invisible interior of large rectangular quads for
        // every damage region. Rounded shapes and gradients retain their path.
        let restricted = if clip_mask.is_some()
            && fill_border_radius == [0.0; 4]
            && matches!(background, Background::Color(_))
        {
            restricted_rectangle(&path, transform, clip_bounds)
        } else {
            None
        };
        let (fill_path, fill_transform) = match restricted.as_ref() {
            Some(path) => (path, tiny_skia::Transform::identity()),
            None => (&path, transform),
        };

        pixels.fill_path(
            fill_path,"""
    if not (s.count(needle) == 1):
        raise AssertionError
    s = s.replace(needle, insert)
    needle = """            tiny_skia::FillRule::EvenOdd,
            transform,
            clip_mask,
        );

        if border_width > 0.0 {"""
    if not (s.count(needle) == 1):
        raise AssertionError
    s = s.replace(needle, needle.replace("            transform,", "            fill_transform,"))
    start = base.index("    pub fn draw_quad(")
    end = base.index("    pub fn draw_text(", start)
    reference = base[start:end].replace("pub fn draw_quad(", "pub(crate) fn draw_quad_reference(", 1)
    s = s.replace(
        "    pub fn draw_text(", "    #[cfg(test)]\n" + reference + "    pub fn draw_text(", 1
    )
    s += """
// The physical path is computed by tiny-skia exactly as in fill_path. Only
// edges outside a conservative containing box of the binary clip are changed.
fn restricted_rectangle(
    path: &tiny_skia::Path,
    transform: tiny_skia::Transform,
    clip: Rectangle,
) -> Option<tiny_skia::Path> {
    let physical = path.clone().transform(transform)?;
    let bounds = physical.bounds();
    let left = bounds.left().max(clip.x.floor() - 2.0);
    let top = bounds.top().max(clip.y.floor() - 2.0);
    let right = bounds.right().min((clip.x + clip.width).ceil() + 2.0);
    let bottom = bounds.bottom().min((clip.y + clip.height).ceil() + 2.0);
    if left == bounds.left() && top == bounds.top()
        && right == bounds.right() && bottom == bounds.bottom()
    {
        return None;
    }
    Some(tiny_skia::PathBuilder::from_rect(tiny_skia::Rect::from_ltrb(
        left, top, right, bottom,
    )?))
}
"""
    changes[ROOT / "src/engine.rs"] = s.encode()
    lib = ROOT / "src/lib.rs"
    s = originals[BASE / "src/lib.rs"].decode()
    s += "\n#[cfg(test)]\nmod f0_quad;\n"
    changes[lib] = s.encode()

    apply_changes(changes, originals, {**sources, **destinations})
    print("restricted fill installed; reference cfg(test) preserved")


if __name__ == "__main__":
    main()
