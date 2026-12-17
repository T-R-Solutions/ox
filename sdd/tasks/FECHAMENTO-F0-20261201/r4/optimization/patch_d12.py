import os
import stat
from pathlib import Path

ROOT = Path("/tmp/ox-f0-r4-candidate-D12")
OUT = Path(__file__).resolve().parent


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
        ROOT / "tiny-skia-0.11.4/src/pipeline/blitter.rs": ROOT,
        ROOT / "iced_tiny_skia-0.14.0/src/engine.rs": ROOT,
        ROOT / "iced_tiny_skia-0.14.0/src/f0_repaint.rs": ROOT,
        OUT / "D2-engine.rs": OUT,
    }
    destinations = {
        ROOT / "tiny-skia-0.11.4/src/painter.rs": ROOT,
        ROOT / "tiny-skia-0.11.4/src/pipeline/blitter.rs": ROOT,
        ROOT / "iced_tiny_skia-0.14.0/src/engine.rs": ROOT,
        ROOT / "iced_tiny_skia-0.14.0/src/f0_repaint.rs": ROOT,
    }
    originals = prepare_changes(sources, destinations)
    changes = {}
    p = ROOT / "tiny-skia-0.11.4/src/painter.rs"
    s = originals[p].decode()
    s = s.replace(
        "self.fill_path_impl(path, paint, fill_rule, transform, mask, None);",
        "self.fill_path_impl(path, paint, fill_rule, transform, mask, None, None);",
    )
    s = s.replace(
        "self.fill_path_impl(path, paint, fill_rule, transform, mask, Some(excluded));",
        "self.fill_path_impl(path, paint, fill_rule, transform, mask, Some(excluded), None);",
    )
    needle = """    /// Draws a filled path onto the pixmap.
    fn fill_path_impl("""
    if needle not in s:
        raise AssertionError
    method = """    /// Omits future-overwritten output and current SourceOver mask-zero output.
    /// The conservative current clip must contain every nonzero mask pixel.
    /// Coverage and original pipeline batch origins remain unchanged.
    pub fn fill_path_clipped_omitting(&mut self,path:&Path,paint:&Paint,fill_rule:FillRule,transform:Transform,mask:Option<&Mask>,excluded:&[IntRect],output_clip:Option<IntRect>) {
        if DrawTiler::required(self.width(),self.height()) {self.fill_path(path,paint,fill_rule,transform,mask);return;}
        let output_clip=if mask.is_some() && paint.blend_mode==BlendMode::SourceOver {
            output_clip.and_then(|clip|self.size().to_screen_int_rect(0,0).to_int_rect().intersect(&clip)).and_then(|clip|crate::geom::IntRectExt::to_screen_int_rect(&clip))
        } else {None};
        self.fill_path_impl(path,paint,fill_rule,transform,mask,Some(excluded),output_clip);
    }

"""
    s = s.replace(needle, method + needle, 1)
    s = s.replace(
        """        excluded: Option<&[IntRect]>,
    ) {""",
        """        excluded: Option<&[IntRect]>,
        output_clip: Option<ScreenIntRect>,
    ) {""",
        1,
    )
    s = s.replace(
        "                blitter.set_output_exclusions(excluded);",
        "                blitter.set_output_exclusions(excluded);\n                blitter.set_output_clip(output_clip);",
        1,
    )
    s = s.replace(
        """                excluded,
            )""",
        """                excluded,
                output_clip,
            )""",
        1,
    )
    changes[p] = s.encode()
    p = ROOT / "tiny-skia-0.11.4/src/pipeline/blitter.rs"
    s = (
        originals[p].decode()
        .replace(
            "    output_exclusions: Option<&'a [IntRect]>,",
            "    output_exclusions: Option<&'a [IntRect]>,\n    output_clip: Option<ScreenIntRect>,",
        )
        .replace(
            "            output_exclusions: None,",
            "            output_exclusions: None,\n            output_clip: None,",
        )
    )
    needle = "    pub(crate) fn set_output_exclusions(&mut self, excluded: Option<&'a [IntRect]>) {"
    if needle not in s:
        raise AssertionError
    s = s.replace(
        needle,
        "    pub(crate) fn set_output_clip(&mut self, clip:Option<ScreenIntRect>) {self.output_clip=clip;}\n\n"
        + needle,
        1,
    )
    s = (
        s.replace(
            "surviving_spans(excluded, *rect,", "surviving_spans(excluded, self.output_clip, *rect,"
        )
        .replace("surviving_spans(excluded, rect,", "surviving_spans(excluded, self.output_clip, rect,")
        .replace(
            "surviving_spans(excluded, *clip,", "surviving_spans(excluded, self.output_clip, *clip,"
        )
    )
    needle = """    excluded: Option<&[IntRect]>,
    rect: ScreenIntRect,
    mut draw: impl FnMut(ScreenIntRect),
) {"""
    if needle not in s:
        raise AssertionError
    s = s.replace(
        needle,
        """    excluded: Option<&[IntRect]>,
    output_clip: Option<ScreenIntRect>,
    rect: ScreenIntRect,
    mut draw: impl FnMut(ScreenIntRect),
) {
    // Keep original 16-lane origins and the original tail when restricting to
    // a conservative current mask support. This also preserves HQ's 8 lanes.
    let rect=if let Some(clip)=output_clip {
        let left=rect.left().max(clip.left());let right=rect.right().min(clip.right());
        let top=rect.top().max(clip.top());let bottom=rect.bottom().min(clip.bottom());
        if left>=right || top>=bottom {return;}
        let left=rect.left()+(left-rect.left())/16*16;
        let right=(rect.left()+(right-rect.left()).div_ceil(16)*16).min(rect.right());
        ScreenIntRect::from_xywh(left,top,right-left,bottom-top).unwrap()
    } else {rect};""",
        1,
    )
    needle = """    if !excluded.iter().any(|r| r.intersect(&full).is_some()) {"""
    if needle not in s:
        raise AssertionError
    s = s.replace(
        needle,
        """    if rect.width()<16 || !excluded.iter().any(|r| r.intersect(&full).is_some()) {""",
        1,
    )
    changes[p] = s.encode()
    p = ROOT / "iced_tiny_skia-0.14.0/src/engine.rs"
    s = originals[p].decode()
    s = s.replace(
        """        let discarded = self.fill_is_discarded(""",
        """        let discarded = matches!(background,Background::Color(color) if color.a==0.0) || self.fill_is_discarded(""",
        1,
    )
    s = s.replace(
        """            pixels.fill_path_omitting(
""",
        """            let output_clip=clip_mask.and_then(|mask|binary_rect_support(mask,clip_bounds)).and_then(|s| {
                let left=(s.x-2.0).max(0.0);let top=(s.y-2.0).max(0.0);
                tiny_skia::IntRect::from_xywh(left as i32,top as i32,(s.x+s.width+2.0-left)as u32,(s.y+s.height+2.0-top)as u32)
            });
            pixels.fill_path_clipped_omitting(
""",
        1,
    )
    needle = """                &self.future_output_exclusions,
            );"""
    if needle not in s:
        raise AssertionError
    s = s.replace(
        needle,
        """                &self.future_output_exclusions,
                output_clip,
            );""",
        1,
    )
    # Independent original D2 quad body protects the composed alpha/border/shadow rule.
    base = originals[OUT / "D2-engine.rs"].decode()
    a = base.index("    pub fn draw_quad(")
    b = base.index("    pub fn draw_text(", a)
    reference = base[a:b].replace("pub fn draw_quad(", "pub(crate) fn draw_quad_reference(", 1)
    s = s.replace(
        "    pub fn draw_text(", "    #[cfg(test)]\n" + reference + "    pub fn draw_text(", 1
    )
    changes[p] = s.encode()
    p = ROOT / "iced_tiny_skia-0.14.0/src/f0_repaint.rs"
    s = originals[p].decode()
    needle = """                b.as_mut().fill_path_omitting("""
    # Formatting indentation varies; target method name in the first (pipeline) call only.
    a = s.index("fn f0_future_output_spans_pipeline_exact()")
    b = s.index("    assert!(omitted", a)
    body = s[a:b]
    body = body.replace(".fill_path_omitting(", ".fill_path_clipped_omitting(", 1)
    needle = """                                &excluded,
                            );"""
    if needle not in body:
        needle = """                                    &excluded,
                                );"""
    if needle not in body:
        raise AssertionError
    body = body.replace(
        needle,
        needle.replace(
            "&excluded,",
            "&excluded,\n                                    if masked {Some(tiny_skia::IntRect::from_xywh(0,0,115,76).unwrap())} else {None},",
        ),
        1,
    )
    s = s[:a] + body + s[b:]
    changes[p] = s.encode()

    apply_changes(changes, originals, {**sources, **destinations})
    print("D12clip+future+validatedalpha composition patched")


if __name__ == "__main__":
    main()
