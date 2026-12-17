"""Create D13 from D12P and test the single measured AA scanner hypothesis."""

import difflib
import hashlib
import json
from pathlib import Path

OUT = Path(__file__).resolve().parent
BASE = Path("/tmp/ox-f0-r5-candidate-D12P")
ROOT = Path("/tmp/ox-f0-r5-candidate-D13")


def sha(b):
    return hashlib.sha256(b).hexdigest()


def main():
    pre = json.loads((OUT / "pre-build-inputs.json").read_text())
    if not (len(pre) == 389):
        raise AssertionError
    for name, digest in pre.items():
        p = Path(name)
        if not (p.is_relative_to(BASE) and all(not q.is_symlink() for q in [p, *p.parents])):
            raise AssertionError
        if not (sha(p.read_bytes()) == digest):
            raise AssertionError
    ROOT.mkdir(exist_ok=False)
    copied = {}
    for name, digest in pre.items():
        src = Path(name)
        data = src.read_bytes()
        if not (sha(data) == digest):
            raise AssertionError
        dst = ROOT / src.relative_to(BASE)
        dst.parent.mkdir(parents=True, exist_ok=True)
        dst.write_bytes(data)
        if not (sha(src.read_bytes()) == sha(dst.read_bytes()) == digest):
            raise AssertionError
        copied[str(dst)] = digest
    (OUT / "D13-source-copy.json").write_text(json.dumps(copied, indent=2) + "\n")
    p = ROOT / "iced_tiny_skia-0.14.0/src/engine.rs"
    s = p.read_text()
    if not (s.count("    pub(crate) fills_skipped: usize,") == 1):
        raise AssertionError
    s = s.replace(
        "    pub(crate) fills_skipped: usize,",
        "    pub(crate) fills_skipped: usize,\n    #[cfg(test)]\n    pub(crate) integral_aa_fills: usize,",
    )
    s = s.replace(
        "            fills_skipped: 0,",
        "            fills_skipped: 0,\n            #[cfg(test)]\n            integral_aa_fills: 0,",
    )
    head, body = s.split("    pub fn draw_quad(", 1)
    body, tail = body.split("    #[cfg(test)]\n    pub(crate) fn draw_quad_reference(", 1)
    if not (body.count("        let paint = tiny_skia::Paint {") == 1):
        raise AssertionError
    body = body.replace(
        "        let paint = tiny_skia::Paint {", "        let mut paint = tiny_skia::Paint {"
    )
    needle = "        if !discarded {\n            let output_clip = clip_mask"
    if not (body.count(needle) == 1):
        raise AssertionError
    body = body.replace(
        needle,
        """        if !discarded {
            // Only a solid axis-aligned rectangle with exact physical integer
            // edges has full coverage on every output pixel. Keep the original
            // mask, shader, blend mode and future-output omission pipeline.
            if matches!(background, Background::Color(_))
                && fill_border_radius.into_iter().all(|r| r == 0.0)
                && clip_mask.is_some()
                && [physical_bounds.x, physical_bounds.y,
                    physical_bounds.x + physical_bounds.width,
                    physical_bounds.y + physical_bounds.height]
                    .into_iter().all(|v| v.is_finite() && v.fract() == 0.0)
                && quad_fill_has_integral_edges(&path, transform)
            {
                paint.anti_alias = false;
                #[cfg(test)]
                { self.integral_aa_fills += 1; }
            }
            let output_clip = clip_mask""",
    )
    s = (
        head
        + "    pub fn draw_quad("
        + body
        + "    #[cfg(test)]\n    pub(crate) fn draw_quad_reference("
        + tail
    )
    needle = "fn into_transform(transformation: Transformation) -> tiny_skia::Transform {"
    if not (s.count(needle) == 1):
        raise AssertionError
    s = s.replace(
        needle,
        """// Inspect the actual transformed path: Rectangle's scaled width can round
// differently from transforming (x + width). Any uncertain case retains AA.
pub(crate) fn quad_fill_has_integral_edges(path: &tiny_skia::Path, transform: tiny_skia::Transform) -> bool {
    if transform.kx != 0.0 || transform.ky != 0.0
        || transform.sx != transform.sy || transform.sx <= 0.0
        || ![transform.sx, transform.sy, transform.tx, transform.ty].into_iter().all(f32::is_finite)
    { return false; }
    let Some(physical) = path.clone().transform(transform) else { return false; };
    let bounds = physical.bounds();
    bounds.width() > 0.0 && bounds.height() > 0.0
        && [bounds.left(), bounds.top(), bounds.right(), bounds.bottom()]
            .into_iter().all(|v| v.is_finite() && v.fract() == 0.0)
}

"""
        + needle,
    )
    p.write_text(s)
    p = ROOT / "iced_tiny_skia-0.14.0/src/f0_repaint.rs"
    s = p.read_text() + (OUT / "D13-tests.rs").read_text()
    p.write_text(s)
    changed = []
    for name, digest in copied.items():
        p = Path(name)
        if sha(p.read_bytes()) != digest:
            rel = p.relative_to(ROOT)
            (OUT / ("D13-" + str(rel).replace("/", "_") + ".diff")).write_text(
                "".join(
                    difflib.unified_diff(
                        (BASE / rel).read_text().splitlines(True),
                        p.read_text().splitlines(True),
                        fromfile="D12P/" + str(rel),
                        tofile="D13/" + str(rel),
                    )
                )
            )
            changed.append(str(rel))
    if not (
        set(changed)
        == {"iced_tiny_skia-0.14.0/src/engine.rs", "iced_tiny_skia-0.14.0/src/f0_repaint.rs"}
    ):
        raise AssertionError
    current = {name: sha(Path(name).read_bytes()) for name in copied}
    (OUT / "D13-pre-build-inputs.json").write_text(json.dumps(current, indent=2) + "\n")
    print(
        "D13 prepared:", len(current), "inputs, runtime engine only plus regression corpus", changed
    )


if __name__ == "__main__":
    main()
