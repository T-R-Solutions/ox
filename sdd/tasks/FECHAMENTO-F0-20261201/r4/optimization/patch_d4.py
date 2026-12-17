import os
import stat
from pathlib import Path

OUT = Path(__file__).resolve().parent
ROOT = Path("/tmp/ox-f0-r4-candidate-D4")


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
        ROOT / "tiny-skia-0.11.4/src/painter.rs": ROOT,
        OUT / "D2-engine.rs": OUT,
    }
    destinations = {
        ROOT / "tiny-skia-0.11.4/src/painter.rs": ROOT,
        ROOT / "iced_tiny_skia-0.14.0/src/engine.rs": ROOT,
    }
    originals = prepare_changes(sources, destinations)
    changes = {}
    p = ROOT / "tiny-skia-0.11.4/src/painter.rs"
    s = originals[p].decode()
    start = s.index("    /// Draws a filled path onto the pixmap.", s.index("impl PixmapMut<'_>"))
    end = s.index("    /// Strokes a path.", start)
    original = s[start:end]
    wrapper = """    /// Draws a filled path onto the pixmap.
    pub fn fill_path(
        &mut self,
        path: &Path,
        paint: &Paint,
        fill_rule: FillRule,
        transform: Transform,
        mask: Option<&Mask>,
    ) {
        self.fill_path_impl(path, paint, fill_rule, transform, mask, None);
    }

    /// Draws a path with an additional conservative device-space scan clip.
    ///
    /// The caller must include every pixel it wants to retain. The path, shader,
    /// destination and mask coordinates are unchanged. Tiled destinations use
    /// the normal full scan to preserve the original overflow/AA decisions.
    pub fn fill_path_with_clip(
        &mut self,
        path: &Path,
        paint: &Paint,
        fill_rule: FillRule,
        transform: Transform,
        mask: Option<&Mask>,
        clip: IntRect,
    ) {
        if DrawTiler::required(self.width(), self.height()) {
            self.fill_path(path, paint, fill_rule, transform, mask);
            return;
        }
        let full = self.size().to_screen_int_rect(0, 0);
        let clip = match full.to_int_rect().intersect(&clip)
            .and_then(|rect| crate::geom::IntRectExt::to_screen_int_rect(&rect))
        {
            Some(clip) => clip,
            None => return,
        };
        self.fill_path_impl(path, paint, fill_rule, transform, mask, Some(clip));
    }

"""
    body = original.replace("    pub fn fill_path(", "    fn fill_path_impl(", 1).replace(
        "        mask: Option<&Mask>,\n    ) {",
        "        mask: Option<&Mask>,\n        raster_clip: Option<ScreenIntRect>,\n    ) {",
        1,
    )
    needle = "                let clip_rect = self.size().to_screen_int_rect(0, 0);"
    if not (body.count(needle) == 1):
        raise AssertionError
    body = body.replace(
        needle,
        "                let clip_rect = raster_clip.unwrap_or_else(|| self.size().to_screen_int_rect(0, 0));",
    )
    body = body.replace(
        "self.fill_path(&path, &paint, fill_rule, Transform::identity(), mask)",
        "self.fill_path_impl(&path, &paint, fill_rule, Transform::identity(), mask, raster_clip)",
    )
    s = s[:start] + wrapper + body + s[end:]
    changes[p] = s.encode()
    base = originals[OUT / "D2-engine.rs"].decode()
    s = base
    start = s.index("        pixels.fill_path(\n            &path,")
    end = s.index("        if border_width > 0.0 {", start)
    block = s[start:end]
    paint_start = block.index("            &tiny_skia::Paint {")
    paint_end = block.index("            tiny_skia::FillRule::EvenOdd,")
    paint = (
        block[paint_start:paint_end]
        .replace("            &tiny_skia::Paint {", "        let paint = tiny_skia::Paint {", 1)
        .rstrip()
    )
    if not (paint.endswith("},")):
        raise AssertionError
    paint = paint[:-1] + ";\n"
    replacement = (
        paint
        + """        if let Some(scan_clip) = clip_mask.and_then(|_| conservative_scan_clip(clip_bounds, pixels.width(), pixels.height())) {
            pixels.fill_path_with_clip(&path, &paint, tiny_skia::FillRule::EvenOdd, transform, clip_mask, scan_clip);
        } else {
            pixels.fill_path(&path, &paint, tiny_skia::FillRule::EvenOdd, transform, clip_mask);
        }

"""
    )
    s = s[:start] + replacement + s[end:]
    a = base.index("    pub fn draw_quad(")
    b = base.index("    pub fn draw_text(", a)
    reference = base[a:b].replace("pub fn draw_quad(", "pub(crate) fn draw_quad_reference(", 1)
    s = s.replace(
        "    pub fn draw_text(", "    #[cfg(test)]\n" + reference + "    pub fn draw_text(", 1
    )
    s += """
// ClipState rasterizes a binary rectangle. Keep two complete device pixels
// beyond its containing box, clamping finite values before integer conversion.
fn conservative_scan_clip(clip: Rectangle, width: u32, height: u32) -> Option<tiny_skia::IntRect> {
    let right = clip.x + clip.width;
    let bottom = clip.y + clip.height;
    if ![clip.x, clip.y, clip.width, clip.height, right, bottom].into_iter().all(f32::is_finite)
        || clip.width <= 0.0 || clip.height <= 0.0 {
        return None;
    }
    let left = (clip.x.floor() - 2.0).max(0.0).min(width as f32) as u32;
    let top = (clip.y.floor() - 2.0).max(0.0).min(height as f32) as u32;
    let right = (right.ceil() + 2.0).max(0.0).min(width as f32) as u32;
    let bottom = (bottom.ceil() + 2.0).max(0.0).min(height as f32) as u32;
    tiny_skia::IntRect::from_xywh(i32::try_from(left).ok()?, i32::try_from(top).ok()?, right.checked_sub(left)?, bottom.checked_sub(top)?)
}
"""
    changes[ROOT / "iced_tiny_skia-0.14.0/src/engine.rs"] = s.encode()

    apply_changes(changes, originals, {**sources, **destinations})
    print("D4 opt-in scanner clip patched; D3 restricted geometry absent")


if __name__ == "__main__":
    main()
