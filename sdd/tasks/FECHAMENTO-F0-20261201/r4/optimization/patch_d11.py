import os
import stat
from pathlib import Path

ROOT = Path("/tmp/ox-f0-r4-candidate-D11")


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
    }
    destinations = {
        ROOT / "tiny-skia-0.11.4/src/painter.rs": ROOT,
        ROOT / "tiny-skia-0.11.4/src/pipeline/blitter.rs": ROOT,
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
    pub fn fill_path(&mut self,path:&Path,paint:&Paint,fill_rule:FillRule,transform:Transform,mask:Option<&Mask>) {
        self.fill_path_impl(path,paint,fill_rule,transform,mask,None);
    }

    /// Draws a path while omitting output guaranteed to be overwritten later.
    ///
    /// The caller guarantees complete replacement of every excluded pixel.
    /// Paths, coverage, shaders, mask mode and surviving pipeline batch origins
    /// are unchanged. Tiled destinations retain the normal full output.
    pub fn fill_path_omitting(&mut self,path:&Path,paint:&Paint,fill_rule:FillRule,transform:Transform,mask:Option<&Mask>,excluded:&[IntRect]) {
        if DrawTiler::required(self.width(),self.height()) || excluded.is_empty() {
            self.fill_path(path,paint,fill_rule,transform,mask);
            return;
        }
        self.fill_path_impl(path,paint,fill_rule,transform,mask,Some(excluded));
    }

"""
    body = original.replace("    pub fn fill_path(", "    fn fill_path_impl(", 1).replace(
        "        mask: Option<&Mask>,\n    ) {",
        "        mask: Option<&Mask>,\n        excluded: Option<&[IntRect]>,\n    ) {",
        1,
    )
    needle = """                if paint.anti_alias {
                    scan::path_aa::fill_path(path, fill_rule, &clip_rect, &mut blitter);"""
    if not (body.count(needle) == 1):
        raise AssertionError
    body = body.replace(needle, "                blitter.set_output_exclusions(excluded);\n\n" + needle)
    body = body.replace(
        "self.fill_path(&path, &paint, fill_rule, Transform::identity(), mask)",
        "self.fill_path_impl(&path, &paint, fill_rule, Transform::identity(), mask, excluded)",
    )
    s = s[:start] + wrapper + body + s[end:]
    changes[p] = s.encode()
    p = ROOT / "tiny-skia-0.11.4/src/pipeline/blitter.rs"
    s = originals[p].decode().replace(
        "use crate::{BlendMode, Color, LengthU32, Paint, PixmapRef, PremultipliedColorU8, Shader};",
        "use crate::{BlendMode, Color, IntRect, LengthU32, Paint, PixmapRef, PremultipliedColorU8, Shader};",
    )
    s = (
        s.replace(
            "    is_mask: bool,", "    is_mask: bool,\n    output_exclusions: Option<&'a [IntRect]>,"
        )
        .replace(
            "            is_mask: false,",
            "            is_mask: false,\n            output_exclusions: None,",
        )
        .replace(
            "            is_mask: true,",
            "            is_mask: true,\n            output_exclusions: None,",
        )
    )
    a = s.index("    fn blit_rect(&mut self, rect: &ScreenIntRect) {")
    b = s.index("    fn blit_mask(", a)
    rect_body = s[a:b].replace("    fn blit_rect(", "    fn blit_rect_unpruned(", 1)
    s = (
        s[:a]
        + """    fn blit_rect(&mut self, rect: &ScreenIntRect) {
        let excluded=self.output_exclusions;
        surviving_spans(excluded,*rect,|rect| self.blit_rect_unpruned(&rect));
    }

"""
        + s[b:]
    )
    needle = "    pub fn new_mask(pixmap: &'a mut SubPixmapMut<'b>) -> Option<Self> {"
    s = s.replace(
        needle,
        "    pub(crate) fn set_output_exclusions(&mut self, excluded: Option<&'a [IntRect]>) {self.output_exclusions=excluded;}\n\n"
        + rect_body
        + needle,
        1,
    )
    needle = """                    self.blit_anti_h_rp.run(
                        &rect,
                        pipeline::AAMaskCtx::default(),
                        mask_ctx,
                        self.pixmap_src,
                        self.pixmap,
                    );"""
    if not (s.count(needle) == 1):
        raise AssertionError
    s = s.replace(
        needle,
        """                    let excluded=self.output_exclusions;
                    surviving_spans(excluded,rect,|rect| {
"""
        + needle
        + """                    });""",
    )
    needle = """        self.blit_mask_rp
            .run(clip, aa_mask_ctx, mask_ctx, self.pixmap_src, self.pixmap);"""
    if not (s.count(needle) == 1):
        raise AssertionError
    s = s.replace(
        needle,
        """        let excluded=self.output_exclusions;
        surviving_spans(excluded,*clip,|rect| {
            self.blit_mask_rp.run(&rect,aa_mask_ctx,mask_ctx,self.pixmap_src,self.pixmap);
        });""",
    )
    s += """
// HQ uses 8 lanes and LP uses 16. Only complete 16-pixel blocks relative
// to the ORIGINAL run origin are omitted; surviving tail placement is intact.
fn surviving_spans(excluded: Option<&[IntRect]>,rect:ScreenIntRect,mut draw:impl FnMut(ScreenIntRect)) {
    let Some(excluded)=excluded else {draw(rect);return;};
    let full=rect.to_int_rect();
    if excluded.iter().any(|r|r.left()<=full.left() && r.top()<=full.top() && r.right()>=full.right() && r.bottom()>=full.bottom()) {return;}
    if !excluded.iter().any(|r|r.intersect(&full).is_some()) {draw(rect);return;}
    const LANES:u32=16;
    for y in rect.top()..rect.bottom() {
        let mut live=rect.left();let mut x=rect.left();
        while x<rect.right() {
            let end=(x+LANES).min(rect.right());
            let omitted=end-x==LANES && excluded.iter().any(|r|r.left()<=x as i32 && r.right()>=end as i32 && r.top()<=y as i32 && r.bottom()>y as i32);
            if omitted {
                if live<x {draw(ScreenIntRect::from_xywh(live,y,x-live,1).unwrap());}
                live=end;
            }
            x=end;
        }
        if live<rect.right() {draw(ScreenIntRect::from_xywh(live,y,rect.right()-live,1).unwrap());}
    }
}
"""
    changes[p] = s.encode()
    p = ROOT / "iced_tiny_skia-0.14.0/src/engine.rs"
    s = (
        originals[p].decode()
        .replace(
            "    future_clears: Vec<Rectangle>,",
            "    future_clears: Vec<Rectangle>,\n    future_output_exclusions: Vec<tiny_skia::IntRect>,",
        )
        .replace(
            "            future_clears: Vec::new(),",
            "            future_clears: Vec::new(),\n            future_output_exclusions: Vec::new(),",
        )
    )
    needle = """        self.future_clears = clears;"""
    if needle not in s:
        raise AssertionError
    s = s.replace(
        needle,
        """        self.future_output_exclusions=clears.iter().filter_map(|r| {
            tiny_skia::IntRect::from_xywh(r.x as i32,r.y as i32,r.width as u32,r.height as u32)
        }).collect();
"""
        + needle,
        1,
    )
    needle = """            pixels.fill_path(
                &path,
                &paint,
                tiny_skia::FillRule::EvenOdd,
                transform,
                clip_mask,
            );"""
    if not (s.count(needle) == 1):
        raise AssertionError
    s = s.replace(
        needle,
        """            pixels.fill_path_omitting(
                &path,&paint,tiny_skia::FillRule::EvenOdd,transform,clip_mask,&self.future_output_exclusions,
            );""",
    )
    changes[p] = s.encode()

    apply_changes(changes, originals, {**sources, **destinations})
    print("D11output spans patched, default scan/coverage/paint and memset unchanged")


if __name__ == "__main__":
    main()
