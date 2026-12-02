from pathlib import Path
OUT=Path(__file__).resolve().parent
ROOT=Path('/tmp/ox-f0-r4-candidate-D3/iced_tiny_skia-0.14.0')
base=(OUT/'D2-engine.rs').read_text()
s=base
needle='        pixels.fill_path(\n            &path,'
insert='''        // A binary clip cannot observe edges at least two pixels outside its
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
            fill_path,'''
assert s.count(needle)==1;s=s.replace(needle,insert)
needle='''            tiny_skia::FillRule::EvenOdd,
            transform,
            clip_mask,
        );

        if border_width > 0.0 {'''
assert s.count(needle)==1;s=s.replace(needle,needle.replace('            transform,','            fill_transform,'))
start=base.index('    pub fn draw_quad(');end=base.index('    pub fn draw_text(',start)
reference=base[start:end].replace('pub fn draw_quad(', 'pub(crate) fn draw_quad_reference(',1)
s=s.replace('    pub fn draw_text(', '    #[cfg(test)]\n'+reference+'    pub fn draw_text(',1)
s+='''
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
'''
(ROOT/'src/engine.rs').write_text(s)
lib=ROOT/'src/lib.rs';s=Path('/tmp/ox-f0-r4-candidate-D2/iced_tiny_skia-0.14.0/src/lib.rs').read_text();s+='\n#[cfg(test)]\nmod f0_quad;\n';lib.write_text(s)
print('restricted fill installed; reference cfg(test) preserved')
