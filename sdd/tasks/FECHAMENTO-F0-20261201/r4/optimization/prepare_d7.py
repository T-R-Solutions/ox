import hashlib
import json
from pathlib import Path

OUT = Path(__file__).resolve().parent
BASE = Path("/tmp/ox-f0-r4-candidate-D2")
ROOT = Path("/tmp/ox-f0-r4-candidate-D7")
ROOT.mkdir(exist_ok=False)
(OUT / "D7-location.json").write_text(
    json.dumps(
        {
            "root": str(ROOT),
            "base": str(BASE),
            "scope": "T24 bounding repaint with exact original binary clear mask and gap snapshot; negative oracle mandatory",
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
(OUT / "D7-source-copy.json").write_text(json.dumps(copied, indent=2) + "\n")
p = ROOT / "iced_tiny_skia-0.14.0/src/lib.rs"
s = p.read_text()
start = s.index("    pub fn draw(")
s = s[:start] + s[start:].replace("    pub fn draw(", "    fn draw_grouped(", 1)
wrapper = """    pub fn draw(
        &mut self,
        pixels: &mut tiny_skia::PixmapMut<'_>,
        clip_mask: &mut tiny_skia::Mask,
        viewport: &Viewport,
        damage: &[Rectangle],
        background_color: Color,
    ) {
        self.layers.flush();
        let shadows = self.layers.iter().any(|layer| layer.quads.iter().any(|(quad, _)| quad.shadow.color.a > 0.0));
        if damage.len() < 2 || shadows {
            self.draw_grouped(pixels, clip_mask, viewport, damage, background_color);
            return;
        }
        let union = damage.iter().copied().reduce(|a,b| a.union(&b)).unwrap();
        let physical = union * viewport.scale_factor();
        if ![physical.x, physical.y, physical.width, physical.height, physical.x+physical.width, physical.y+physical.height].into_iter().all(f32::is_finite) {
            self.draw_grouped(pixels, clip_mask, viewport, damage, background_color); return;
        }
        self.engine.begin_clip_frame(clip_mask);
        for region in damage {
            let region = *region * viewport.scale_factor();
            let path = tiny_skia::PathBuilder::from_rect(tiny_skia::Rect::from_xywh(region.x,region.y,region.width,region.height).expect("Create original damage rectangle"));
            clip_mask.fill_path(&path,tiny_skia::FillRule::EvenOdd,false,tiny_skia::Transform::identity());
        }
        let width=pixels.width() as usize;let height=pixels.height() as usize;
        let left=(physical.x.floor()-2.0).max(0.0).min(width as f32) as usize;
        let top=(physical.y.floor()-2.0).max(0.0).min(height as f32) as usize;
        let right=((physical.x+physical.width).ceil()+2.0).max(0.0).min(width as f32) as usize;
        let bottom=((physical.y+physical.height).ceil()+2.0).max(0.0).min(height as f32) as usize;
        let mut ranges: Vec<(usize,usize)> = Vec::new();
        for y in top..bottom {
            let row=&clip_mask.data()[y*width+left..y*width+right];
            for (block,chunk) in row.chunks(256).enumerate() {
                let origin=y*width+left+block*256;
                if chunk == &[0u8;256][..chunk.len()] { push_gap(&mut ranges,origin,chunk.len()); }
                else if chunk != &[255u8;256][..chunk.len()] {
                    let mut x=0;
                    while x<chunk.len() {
                        if chunk[x]!=0 {x+=1;continue;}
                        let start=x;while x<chunk.len() && chunk[x]==0 {x+=1;}
                        push_gap(&mut ranges,origin+start,x-start);
                    }
                }
            }
        }
        let total=ranges.iter().map(|(_,len)|len*4).sum();let mut snapshot=Vec::with_capacity(total);
        for &(start,len) in &ranges {snapshot.extend_from_slice(&pixels.data()[start*4..(start+len)*4]);}
        self.draw_grouped(pixels,clip_mask,viewport,&[union],background_color);
        let mut cursor=0;
        for (start,len) in ranges {let count=len*4;pixels.data_mut()[start*4..(start+len)*4].copy_from_slice(&snapshot[cursor..cursor+count]);cursor+=count;}
    }

"""
s = s.replace("    fn draw_grouped(", wrapper + "    fn draw_grouped(", 1)
s += """
fn push_gap(ranges: &mut Vec<(usize,usize)>,start:usize,len:usize) {
    if let Some((last,n))=ranges.last_mut() {if *last+*n==start {*n+=len;return;}}
    ranges.push((start,len));
}

#[cfg(test)]
mod f0_repaint;
"""
p.write_text(s)
s = (
    (OUT / "run_d3.py")
    .read_text()
    .replace("candidate-D3'", "candidate-D7'")
    .replace("label='D3-'", "label='D7-'")
    .replace("D3-native-compile", "D7-native-compile")
    .replace("variant='D3'", "variant='D7'")
    .replace("D3-artifact.json", "D7-artifact.json")
    .replace("save('artifact.json',d)", "save('D7-artifact.json',d)")
    .replace("OUT/'offscreen'", "OUT/'D7-offscreen'")
)
(OUT / "run_d7.py").write_text(s)
print("D7snapshot candidate prepared")
