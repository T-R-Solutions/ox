#!/usr/bin/env python3
"""Local r4 fixes against pristine 0.14.0; no transplant from another release."""

import difflib
import json as json
import os
import stat
from pathlib import Path

ROOT = Path("/tmp/ox-f0-r4-candidate-D/iced_tiny_skia-0.14.0")
OUT = Path(__file__).resolve().parent


def edit(name, fn, originals, changes):
    p = ROOT / name
    before = originals[p].decode()
    after = fn(before)
    if not (after != before):
        raise AssertionError
    changes[p] = after.encode()
    difference = "".join(
        difflib.unified_diff(
            before.splitlines(True),
            after.splitlines(True),
            fromfile="pristine-0.14.0/" + name,
            tofile="r4/" + name,
        )
    )
    changes[OUT / (name.replace("/", "_") + ".diff")] = difference.encode()


def lib(s):
    s = s.replace(
        "        self.layers.flush();\n\n        for &damage_bounds",
        "        self.layers.flush();\n        self.engine.begin_clip_frame(clip_mask);\n\n        for &damage_bounds",
    )
    s = s.replace("engine::adjust_clip_mask(clip_mask,", "self.engine.adjust_clip_mask(clip_mask,")
    s = s.replace(
        "group.transformation()\n                                    * Transformation::scale(scale_factor)",
        "Transformation::scale(scale_factor)\n                                    * group.transformation()",
    )
    anchor = """                    for group in &layer.text {
                        for text in group.as_slice() {"""
    replacement = """                    for group in &layer.text {
                        let Some(group_bounds) = (group.clip_bounds()
                            * group.transformation() * scale_factor)
                            .intersection(&layer_bounds) else { continue; };
                        self.engine.adjust_clip_mask(clip_mask, group_bounds);
                        for text in group.as_slice() {"""
    if not (s.count(anchor) == 1):
        raise AssertionError
    s = s.replace(anchor, replacement)
    anchor = """                                clip_mask,
                                layer_bounds,
                            );
                        }
                    }

                    render_span.finish();"""
    if not (s.count(anchor) == 1):
        raise AssertionError
    s = s.replace(anchor, anchor.replace("layer_bounds,", "group_bounds,"))
    return s


def layer(s):
    s = s.replace(
        "            clip_bounds * transformation,\n            transformation,",
        "            clip_bounds,\n            transformation,",
    )
    s = s.replace(
        "bounds.intersection(group_bounds)",
        "bounds.intersection(&(*group_bounds * *transformation))",
    )
    return s


def engine(s):
    s = s.replace(
        "    text_pipeline: text::Pipeline,",
        "    text_pipeline: text::Pipeline,\n    clip_state: ClipState,",
    )
    s = s.replace(
        "            text_pipeline: text::Pipeline::new(),",
        "            text_pipeline: text::Pipeline::new(),\n            clip_state: ClipState::default(),",
    )
    s = s.replace(
        "                        adjust_clip_mask(clip_mask, clip_bounds);",
        "                        self.adjust_clip_mask(clip_mask, clip_bounds);",
    )
    s = s.replace(
        """                let physical_bounds = *local_clip_bounds * transformation;

                if !clip_bounds.intersects(&physical_bounds)""",
        """                let Some(clip_bounds) = clip_bounds.intersection(&(*local_clip_bounds * transformation)) else { return; };
                let physical_bounds = *bounds * transformation;

                if !clip_bounds.intersects(&physical_bounds)""",
    )
    # Raw text can follow text that installed a narrower mask.
    anchor = """                let clip_mask = (!physical_bounds.is_within(&clip_bounds))
                    .then_some(clip_mask as &_);

                self.text_pipeline.draw_raw("""
    if not (s.count(anchor) == 1):
        raise AssertionError
    s = s.replace(
        anchor,
        """                let clip_mask = if physical_bounds.is_within(&clip_bounds) { None } else {
                    self.adjust_clip_mask(clip_mask, clip_bounds);
                    Some(clip_mask as &_)
                };

                self.text_pipeline.draw_raw(""",
    )
    anchor = "    pub fn draw_quad("
    methods = """    // The caller owns the mask. Reset at every draw, including resize/reuse.
    pub fn begin_clip_frame(&mut self, mask: &mut tiny_skia::Mask) {
        mask.clear();
        self.clip_state = ClipState::default();
    }

    pub fn adjust_clip_mask(&mut self, mask: &mut tiny_skia::Mask, bounds: Rectangle) {
        self.clip_state.adjust(mask, bounds);
    }

"""
    s = s.replace(anchor, methods + anchor, 1)
    # Keep the original fill_path rasterizer; only preparation is cached.
    s += """

#[derive(Debug, Default)]
struct ClipState {
    bounds: Option<Rectangle>,
    support: Option<(usize, usize, usize, usize)>,
}

impl ClipState {
    fn adjust(&mut self, mask: &mut tiny_skia::Mask, bounds: Rectangle) {
        if self.bounds == Some(bounds) { return; }
        let width = mask.width() as usize;
        let height = mask.height() as usize;
        // fill_path cannot write beyond the rectangle's containing pixel box.
        // One pixel of conservative padding also covers rasterizer edge rounding.
        if let Some((left, top, right, bottom)) = self.support.take() {
            for y in top..bottom {
                mask.data_mut()[y * width + left..y * width + right].fill(0);
            }
        }
        self.bounds = Some(bounds);
        let Some(rect) = tiny_skia::Rect::from_xywh(bounds.x, bounds.y, bounds.width, bounds.height) else { return; };
        let left = (rect.left().floor() - 1.0).max(0.0).min(width as f32) as usize;
        let top = (rect.top().floor() - 1.0).max(0.0).min(height as f32) as usize;
        let right = (rect.right().ceil() + 1.0).max(0.0).min(width as f32) as usize;
        let bottom = (rect.bottom().ceil() + 1.0).max(0.0).min(height as f32) as usize;
        self.support = Some((left,top,right,bottom));
        let mut builder = tiny_skia::PathBuilder::new();
        builder.push_rect(rect);
        mask.fill_path(&builder.finish().unwrap(), tiny_skia::FillRule::EvenOdd, false, tiny_skia::Transform::default());
    }
}
"""
    return s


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
        ROOT / "src/lib.rs": ROOT,
        ROOT / "src/layer.rs": ROOT,
        ROOT / "src/engine.rs": ROOT,
    }
    destinations = {
        ROOT / "src/lib.rs": ROOT,
        ROOT / "src/layer.rs": ROOT,
        ROOT / "src/engine.rs": ROOT,
        OUT / "src_lib.rs.diff": OUT,
        OUT / "src_layer.rs.diff": OUT,
        OUT / "src_engine.rs.diff": OUT,
    }
    originals = prepare_changes(sources, destinations)
    changes = {}
    edit("src/lib.rs", lib, originals, changes)
    edit("src/layer.rs", layer, originals, changes)
    edit("src/engine.rs", engine, originals, changes)

    apply_changes(changes, originals, {**sources, **destinations})


if __name__ == "__main__":
    main()
