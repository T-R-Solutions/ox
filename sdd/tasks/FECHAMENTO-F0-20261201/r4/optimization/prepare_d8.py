import hashlib
import json
from pathlib import Path

OUT = Path(__file__).resolve().parent
BASE = Path("/tmp/ox-f0-r4-candidate-D2")
ROOT = Path("/tmp/ox-f0-r4-candidate-D8")
ROOT.mkdir(exist_ok=False)
(OUT / "D8-location.json").write_text(
    json.dumps(
        {
            "root": str(ROOT),
            "base": str(BASE),
            "scope": "T24 disjoint physical damage batching with exact union masks and original None decisions; no tiny-skia patch",
        },
        indent=2,
    )
    + "\n"
)
d = json.loads((OUT.parent / "candidate/D2-source-inputs.json").read_text())["inputs"]
copied = {}
for p, h in d.items():
    src = Path(p)
    b = src.read_bytes()
    if not (hashlib.sha256(b).hexdigest() == h):
        raise AssertionError
    dst = ROOT / src.relative_to(BASE)
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_bytes(b)
    if not (hashlib.sha256(src.read_bytes()).hexdigest() == h):
        raise AssertionError
    copied[str(dst)] = h
(OUT / "D8-source-copy.json").write_text(json.dumps(copied, indent=2) + "\n")
p = ROOT / "iced_tiny_skia-0.14.0/src/engine.rs"
s = p.read_text()
s = s.replace(
    "    clip_state: ClipState,",
    "    clip_state: ClipState,\n    damage_regions: Option<Vec<Rectangle>>,",
).replace(
    "            clip_state: ClipState::default(),",
    "            clip_state: ClipState::default(),\n            damage_regions: None,",
)
s = s.replace(
    "        self.clip_state.adjust(mask, bounds);",
    """        match self.damage_regions.as_deref() {
            Some(regions) => self.clip_state.adjust_regions(mask, bounds, regions),
            None => self.clip_state.adjust(mask, bounds),
        }""",
    1,
)
needle = "    pub fn draw_quad("
helper = """    pub fn set_damage_regions(&mut self, regions: Option<Vec<Rectangle>>) {
        self.damage_regions = regions;
    }

    pub fn damage_regions(&self) -> Option<&[Rectangle]> {
        self.damage_regions.as_deref()
    }

    fn is_within_clip(&self, physical: Rectangle, clip: Rectangle) -> bool {
        physical.is_within(&clip) && self.damage_regions.as_ref().is_none_or(|regions| {
            regions.iter().any(|region| physical.is_within(region))
        })
    }

"""
s = s.replace(needle, helper + needle, 1)
s = s.replace(
    "physical_bounds.is_within(&clip_bounds)", "self.is_within_clip(physical_bounds, clip_bounds)"
).replace(
    "physical_bounds.is_within(&_clip_bounds)", "self.is_within_clip(physical_bounds, _clip_bounds)"
)
needle = "impl ClipState {\n"
method = """    fn adjust_regions(&mut self, mask: &mut tiny_skia::Mask, bounds: Rectangle, regions: &[Rectangle]) {
        if self.bounds == Some(bounds) { return; }
        let width=mask.width() as usize;let height=mask.height() as usize;
        if let Some((left,top,right,bottom))=self.support.take() {
            for y in top..bottom {mask.data_mut()[y*width+left..y*width+right].fill(0);}
        }
        self.bounds=Some(bounds);
        for region in regions {
            let Some(rect)=bounds.intersection(region) else { continue; };
            let Some(path_rect)=tiny_skia::Rect::from_xywh(rect.x,rect.y,rect.width,rect.height) else {continue;};
            let left=(path_rect.left().floor()-1.0).max(0.0).min(width as f32) as usize;
            let top=(path_rect.top().floor()-1.0).max(0.0).min(height as f32) as usize;
            let right=(path_rect.right().ceil()+1.0).max(0.0).min(width as f32) as usize;
            let bottom=(path_rect.bottom().ceil()+1.0).max(0.0).min(height as f32) as usize;
            self.support=Some(match self.support {
                Some((l,t,r,b))=>(l.min(left),t.min(top),r.max(right),b.max(bottom)),
                None=>(left,top,right,bottom),
            });
            let path=tiny_skia::PathBuilder::from_rect(path_rect);
            mask.fill_path(&path,tiny_skia::FillRule::EvenOdd,false,tiny_skia::Transform::identity());
        }
    }

"""
s = s.replace(needle, needle + method, 1)
p.write_text(s)
p = ROOT / "iced_tiny_skia-0.14.0/src/lib.rs"
s = p.read_text()
a = s.index("    pub fn draw(")
s = s[:a] + s[a:].replace("    pub fn draw(", "    fn draw_grouped(", 1)
wrapper = """    pub fn draw(
        &mut self,
        pixels: &mut tiny_skia::PixmapMut<'_>,
        clip_mask: &mut tiny_skia::Mask,
        viewport: &Viewport,
        damage: &[Rectangle],
        background_color: Color,
    ) {
        self.layers.flush();
        let regions: Vec<_> = damage.iter().map(|region| *region * viewport.scale_factor()).collect();
        let shadows = self.layers.iter().any(|layer| layer.quads.iter().any(|(quad, _)| quad.shadow.color.a > 0.0));
        if damage.len() < 2 || shadows || !disjoint_damage_support(&regions) {
            self.engine.set_damage_regions(None);
            self.draw_grouped(pixels,clip_mask,viewport,damage,background_color);
            return;
        }
        let union=damage.iter().copied().reduce(|a,b|a.union(&b)).unwrap();
        self.engine.set_damage_regions(Some(regions));
        self.draw_grouped(pixels,clip_mask,viewport,&[union],background_color);
        self.engine.set_damage_regions(None);
    }

"""
s = s.replace("    fn draw_grouped(", wrapper + "    fn draw_grouped(", 1)
a = s.index(
    "            let path = tiny_skia::PathBuilder::from_rect(", s.index("    fn draw_grouped(")
)
b = s.index("            for layer in self.layers.iter()", a)
block = s[a:b]
block = (
    """            let clear_regions = self.engine.damage_regions().unwrap_or(std::slice::from_ref(&damage_bounds));
            for &damage_bounds in clear_regions {
"""
    + block
    + "            }\n\n"
)
s = s[:a] + block + s[b:]
s += """
// Batching is only used when conservative physical supports are disjoint.
// Overlaps, adjacent AA supports, invalid coordinates and shadows keep the
// original per-region traversal. No backend or scale selects the algorithm.
fn disjoint_damage_support(regions: &[Rectangle]) -> bool {
    let mut supports=Vec::with_capacity(regions.len());
    for region in regions {
        let right=region.x+region.width;let bottom=region.y+region.height;
        if ![region.x,region.y,region.width,region.height,right,bottom].into_iter().all(f32::is_finite) || region.width<=0.0 || region.height<=0.0 {return false;}
        let support=(region.x.floor()-2.0,region.y.floor()-2.0,right.ceil()+2.0,bottom.ceil()+2.0);
        for &(l,t,r,b) in &supports {
            if support.0<r && support.2>l && support.1<b && support.3>t {return false;}
        }
        supports.push(support);
    }
    true
}

#[cfg(test)]
mod f0_repaint;
"""
p.write_text(s)
# The AA edge oracle that rejected D7 must pass unchanged in D8.
(ROOT / "iced_tiny_skia-0.14.0/src/f0_repaint.rs").write_bytes(
    Path("/tmp/ox-f0-r4-candidate-D7/iced_tiny_skia-0.14.0/src/f0_repaint.rs").read_bytes()
)
s = (
    (OUT / "run_d6.py")
    .read_text()
    .replace("candidate-D6'", "candidate-D8'")
    .replace("label='D6-'", "label='D8-'")
    .replace("D6-native-compile", "D8-native-compile")
    .replace("D6-renderer-compile", "D8-renderer-compile")
    .replace("variant='D6'", "variant='D8'")
    .replace("D6-artifact.json", "D8-artifact.json")
    .replace("OUT/'D6-offscreen'", "OUT/'D8-offscreen'")
    .replace("OUT/'D6-independent-output'", "OUT/'D8-independent-output'")
)
(OUT / "run_d8.py").write_text(s)
print("D8 exact union mask candidate prepared")
