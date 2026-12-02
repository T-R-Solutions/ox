#!/usr/bin/env python3
"""Local r4 fixes against pristine 0.14.0; no transplant from another release."""
from pathlib import Path
import difflib,json
ROOT=Path('/tmp/ox-f0-r4-candidate-D/iced_tiny_skia-0.14.0')
OUT=Path(__file__).resolve().parent
def edit(name,fn):
    p=ROOT/name; before=p.read_text(); after=fn(before)
    assert after!=before; p.write_text(after)
    (OUT/(name.replace('/','_')+'.diff')).write_text(''.join(difflib.unified_diff(before.splitlines(True),after.splitlines(True),fromfile='pristine-0.14.0/'+name,tofile='r4/'+name)))
def lib(s):
    s=s.replace('        self.layers.flush();\n\n        for &damage_bounds','        self.layers.flush();\n        self.engine.begin_clip_frame(clip_mask);\n\n        for &damage_bounds')
    s=s.replace('engine::adjust_clip_mask(clip_mask,','self.engine.adjust_clip_mask(clip_mask,')
    s=s.replace('group.transformation()\n                                    * Transformation::scale(scale_factor)','Transformation::scale(scale_factor)\n                                    * group.transformation()')
    anchor='''                    for group in &layer.text {
                        for text in group.as_slice() {'''
    replacement='''                    for group in &layer.text {
                        let Some(group_bounds) = (group.clip_bounds()
                            * group.transformation() * scale_factor)
                            .intersection(&layer_bounds) else { continue; };
                        self.engine.adjust_clip_mask(clip_mask, group_bounds);
                        for text in group.as_slice() {'''
    assert s.count(anchor)==1; s=s.replace(anchor,replacement)
    anchor='''                                clip_mask,
                                layer_bounds,
                            );
                        }
                    }

                    render_span.finish();'''
    assert s.count(anchor)==1; s=s.replace(anchor,anchor.replace('layer_bounds,','group_bounds,'))
    return s
def layer(s):
    s=s.replace('            clip_bounds * transformation,\n            transformation,','            clip_bounds,\n            transformation,')
    s=s.replace('bounds.intersection(group_bounds)','bounds.intersection(&(*group_bounds * *transformation))')
    return s
def engine(s):
    s=s.replace('    text_pipeline: text::Pipeline,','    text_pipeline: text::Pipeline,\n    clip_state: ClipState,')
    s=s.replace('            text_pipeline: text::Pipeline::new(),','            text_pipeline: text::Pipeline::new(),\n            clip_state: ClipState::default(),')
    s=s.replace('                        adjust_clip_mask(clip_mask, clip_bounds);','                        self.adjust_clip_mask(clip_mask, clip_bounds);')
    s=s.replace('''                let physical_bounds = *local_clip_bounds * transformation;

                if !clip_bounds.intersects(&physical_bounds)''','''                let Some(clip_bounds) = clip_bounds.intersection(&(*local_clip_bounds * transformation)) else { return; };
                let physical_bounds = *bounds * transformation;

                if !clip_bounds.intersects(&physical_bounds)''')
    # Raw text can follow text that installed a narrower mask.
    anchor='''                let clip_mask = (!physical_bounds.is_within(&clip_bounds))
                    .then_some(clip_mask as &_);

                self.text_pipeline.draw_raw('''
    assert s.count(anchor)==1
    s=s.replace(anchor,'''                let clip_mask = if physical_bounds.is_within(&clip_bounds) { None } else {
                    self.adjust_clip_mask(clip_mask, clip_bounds);
                    Some(clip_mask as &_)
                };

                self.text_pipeline.draw_raw(''')
    anchor='    pub fn draw_quad('
    methods='''    // The caller owns the mask. Reset at every draw, including resize/reuse.
    pub fn begin_clip_frame(&mut self, mask: &mut tiny_skia::Mask) {
        mask.clear();
        self.clip_state = ClipState::default();
    }

    pub fn adjust_clip_mask(&mut self, mask: &mut tiny_skia::Mask, bounds: Rectangle) {
        self.clip_state.adjust(mask, bounds);
    }

'''
    s=s.replace(anchor,methods+anchor,1)
    # Keep the original fill_path rasterizer; only preparation is cached.
    s+='''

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
'''
    return s
edit('src/lib.rs',lib)
edit('src/layer.rs',layer)
edit('src/engine.rs',engine)
