"""Create a conservative opaque-only D14 experiment from frozen D13 sources."""

import difflib
import hashlib
import json
from pathlib import Path

OUT = Path(__file__).resolve().parent
BASE = Path("/tmp/ox-f0-r5-candidate-D13")
ROOT = Path("/tmp/ox-f0-r5-candidate-D14")


def sha(b):
    return hashlib.sha256(b).hexdigest()


def main():
    pre = json.loads((OUT / "D13-pre-build-inputs.json").read_text())
    if not (len(pre) == 389):
        raise AssertionError
    for name, h in pre.items():
        p = Path(name)
        if not (p.is_relative_to(BASE) and all(not q.is_symlink() for q in [p, *p.parents])):
            raise AssertionError
        if not (sha(p.read_bytes()) == h):
            raise AssertionError
    ROOT.mkdir(exist_ok=False)
    copied = {}
    for name, h in pre.items():
        src = Path(name)
        data = src.read_bytes()
        if not (sha(data) == h):
            raise AssertionError
        dst = ROOT / src.relative_to(BASE)
        dst.parent.mkdir(parents=True, exist_ok=True)
        dst.write_bytes(data)
        if not (sha(src.read_bytes()) == sha(dst.read_bytes()) == h):
            raise AssertionError
        copied[str(dst)] = h
    (OUT / "D14-source-copy.json").write_text(json.dumps(copied, indent=2) + "\n")
    p = ROOT / "iced_tiny_skia-0.14.0/src/engine.rs"
    s = p.read_text()
    s = s.replace(
        "    pub(crate) integral_aa_fills: usize,",
        "    pub(crate) integral_aa_fills: usize,\n    #[cfg(test)]\n    pub(crate) opaque_rect_fills: usize,",
    )
    s = s.replace(
        "            integral_aa_fills: 0,",
        "            integral_aa_fills: 0,\n            #[cfg(test)]\n            opaque_rect_fills: 0,",
    )
    needle = """            pixels.fill_path_clipped_omitting(
                &path,
                &paint,
                tiny_skia::FillRule::EvenOdd,
                transform,
                clip_mask,
                &self.future_output_exclusions,
                output_clip,
            );"""
    if not (s.count(needle) == 1):
        raise AssertionError
    s = s.replace(
        needle,
        """            // An opaque constant LP source is independent of the destination.
            // Only replace a mask proven to be the current engine-generated
            // binary rectangle, including a full byte check at this use site.
            let opaque_path = if !paint.anti_alias
                && !paint.force_hq_pipeline
                && matches!(background, Background::Color(color) if color.a == 1.0)
            {
                clip_mask.and_then(|mask| self.opaque_quad_path(&path, transform, mask, clip_bounds))
            } else { None };
            if let Some(opaque_path) = opaque_path {
                pixels.fill_path_clipped_omitting(
                    &opaque_path, &paint, tiny_skia::FillRule::EvenOdd,
                    tiny_skia::Transform::identity(), None,
                    &self.future_output_exclusions, None,
                );
                #[cfg(test)]
                { self.opaque_rect_fills += 1; }
            } else {
                pixels.fill_path_clipped_omitting(
                    &path, &paint, tiny_skia::FillRule::EvenOdd,
                    transform, clip_mask, &self.future_output_exclusions, output_clip,
                );
            }""",
    )
    needle = "    #[cfg(test)]\n    pub(crate) fn draw_quad_reference("
    if not (s.count(needle) == 1):
        raise AssertionError
    s = s.replace(
        needle,
        """    // The caller additionally proves solid Color alpha=1 and default LP paint.
    // Identity/provenance alone does not prove bytes after mutable access: scan
    // the entire mask on every use, including its zero exterior.
    pub(crate) fn opaque_quad_path(
        &self, path: &tiny_skia::Path, transform: tiny_skia::Transform,
        mask: &tiny_skia::Mask, clip: Rectangle,
    ) -> Option<tiny_skia::Path> {
        if self.clip_state.bounds != Some(clip)
            || self.clip_state.mask_identity != Some((mask.data().as_ptr() as usize, mask.width(), mask.height()))
            || !quad_fill_has_integral_edges(path, transform)
        { return None; }
        let support = binary_rect_support(mask, clip)?;
        let left = support.x as usize;
        let top = support.y as usize;
        let right = (support.x + support.width) as usize;
        let bottom = (support.y + support.height) as usize;
        let width = mask.width() as usize;
        if right > width || bottom > mask.height() as usize { return None; }
        for (y, row) in mask.data().chunks_exact(width).enumerate() {
            if y >= top && y < bottom {
                if !row[..left].iter().all(|v| *v == 0)
                    || !row[left..right].iter().all(|v| *v == 255)
                    || !row[right..].iter().all(|v| *v == 0)
                { return None; }
            } else if !row.iter().all(|v| *v == 0) { return None; }
        }
        let physical = path.clone().transform(transform)?;
        let b = physical.bounds();
        let shape = Rectangle { x: b.left(), y: b.top(), width: b.width(), height: b.height() };
        let clipped = shape.intersection(&support)?;
        let rect = tiny_skia::Rect::from_xywh(clipped.x, clipped.y, clipped.width, clipped.height)?;
        Some(tiny_skia::PathBuilder::from_rect(rect))
    }

"""
        + needle,
    )
    needle = "struct ClipState {\n    bounds: Option<Rectangle>,"
    if not (s.count(needle) == 1):
        raise AssertionError
    s = s.replace(needle, needle + "\n    mask_identity: Option<(usize, u32, u32)>,")
    needle = "        self.bounds = Some(bounds);"
    if not (s.count(needle) == 1):
        raise AssertionError
    s = s.replace(
        needle,
        needle
        + "\n        self.mask_identity = Some((mask.data().as_ptr() as usize, mask.width(), mask.height()));",
    )
    p.write_text(s)
    p = ROOT / "iced_tiny_skia-0.14.0/src/f0_repaint.rs"
    p.write_text(p.read_text() + (OUT / "D14-tests.rs").read_text())
    changed = []
    for name, h in copied.items():
        p = Path(name)
        if sha(p.read_bytes()) != h:
            rel = p.relative_to(ROOT)
            (OUT / ("D14-" + str(rel).replace("/", "_") + ".diff")).write_text(
                "".join(
                    difflib.unified_diff(
                        (BASE / rel).read_text().splitlines(True),
                        p.read_text().splitlines(True),
                        fromfile="D13/" + str(rel),
                        tofile="D14/" + str(rel),
                    )
                )
            )
            changed.append(str(rel))
    if not (
        set(changed)
        == {"iced_tiny_skia-0.14.0/src/engine.rs", "iced_tiny_skia-0.14.0/src/f0_repaint.rs"}
    ):
        raise AssertionError
    (OUT / "D14-pre-build-inputs.json").write_text(
        json.dumps({p: sha(Path(p).read_bytes()) for p in copied}, indent=2) + "\n"
    )
    print("D14 prepared:", len(copied), "inputs, runtime engine and tests", changed)


if __name__ == "__main__":
    main()
