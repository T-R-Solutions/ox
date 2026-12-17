import hashlib
import json
from pathlib import Path

OUT = Path(__file__).resolve().parent
BASE = Path("/tmp/ox-f0-r4-candidate-D2")
ROOT = Path("/tmp/ox-f0-r4-candidate-D10")
ROOT.mkdir(exist_ok=False)
(OUT / "D10-location.json").write_text(
    json.dumps(
        {
            "root": str(ROOT),
            "base": str(BASE),
            "scope": "T24 prune only whole quad fills entirely overwritten by later original Source clears; no region/order/mask/API changes",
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
(OUT / "D10-source-copy.json").write_text(json.dumps(copied, indent=2) + "\n")
p = ROOT / "iced_tiny_skia-0.14.0/src/engine.rs"
base = p.read_text()
s = base.replace(
    "    clip_state: ClipState,",
    "    clip_state: ClipState,\n    future_clears: Vec<Rectangle>,\n    #[cfg(test)]\n    pub(crate) fills_skipped: usize,",
).replace(
    "            clip_state: ClipState::default(),",
    "            clip_state: ClipState::default(),\n            future_clears: Vec::new(),\n            #[cfg(test)]\n            fills_skipped: 0,",
)
start = s.index("        pixels.fill_path(\n            &path,")
end = s.index("        if border_width > 0.0 {", start)
block = s[start:end]
a = block.index("            &tiny_skia::Paint {")
b = block.index("            tiny_skia::FillRule::EvenOdd,")
paint = (
    block[a:b]
    .replace("            &tiny_skia::Paint {", "        let paint = tiny_skia::Paint {", 1)
    .rstrip()
)
if not (paint.endswith("},")):
    raise AssertionError
paint = paint[:-1] + ";\n"
s = (
    s[:start]
    + paint
    + """        // Preserve path/paint validation and the original mask pipeline. Only
        // omit a whole fill whose every possible output pixel will be replaced
        // by an original later Source clear. Border and shadow stay unchanged.
        let discarded = self.fill_is_discarded(&path, transform, clip_mask, clip_bounds, pixels.width(), pixels.height());
        #[cfg(test)]
        if discarded { self.fills_skipped += 1; }
        if !discarded {
            pixels.fill_path(&path,&paint,tiny_skia::FillRule::EvenOdd,transform,clip_mask);
        }

"""
    + s[end:]
)
needle = "    pub fn draw_quad("
helper = """    pub fn set_future_clears(&mut self, clears: Vec<Rectangle>) { self.future_clears = clears; }

    fn fill_is_discarded(&self, path: &tiny_skia::Path, transform: tiny_skia::Transform, mask: Option<&tiny_skia::Mask>, clip: Rectangle, width:u32,height:u32) -> bool {
        if self.future_clears.is_empty() { return false; }
        let masked = match mask {
            Some(mask) => match binary_rect_support(mask,clip) {
                Some(support) => { if covered_by(&[support],&self.future_clears) {return true;} Some(support) },
                None => return false,
            },
            None => None,
        };
        let Some(physical)=path.clone().transform(transform) else {return false;};
        let bounds=physical.bounds();
        let left=(bounds.left().floor()-2.0).max(0.0).min(width as f32);
        let top=(bounds.top().floor()-2.0).max(0.0).min(height as f32);
        let right=(bounds.right().ceil()+2.0).max(0.0).min(width as f32);
        let bottom=(bounds.bottom().ceil()+2.0).max(0.0).min(height as f32);
        if ![left,top,right,bottom].into_iter().all(f32::is_finite) || left>=right || top>=bottom {return false;}
        let mut footprint=Rectangle{x:left,y:top,width:right-left,height:bottom-top};
        if let Some(masked)=masked {let Some(intersection)=footprint.intersection(&masked) else{return false;};footprint=intersection;}
        covered_by(&[footprint],&self.future_clears)
    }

"""
s = s.replace(needle, helper + needle, 1)
s += """
// A non-AA axis-aligned rectangle has a rectangular 0/255 support. Probe its
// rasterized edge neighborhoods rather than reimplement fixed-point rounding.
// Small/empty/clipped slivers fall back. The byte oracle checks the whole mask.
pub(crate) fn binary_rect_support(mask:&tiny_skia::Mask,bounds:Rectangle)->Option<Rectangle> {
    let w=mask.width() as usize;let h=mask.height() as usize;
    let right=bounds.x+bounds.width;let bottom=bounds.y+bounds.height;
    if ![bounds.x,bounds.y,right,bottom].into_iter().all(f32::is_finite) {return None;}
    let l=bounds.x.max(0.0).min(w as f32);let t=bounds.y.max(0.0).min(h as f32);
    let r=right.max(0.0).min(w as f32);let b=bottom.max(0.0).min(h as f32);
    if r-l<2.0 || b-t<2.0 {return None;}
    let mx=((l+r)/2.0).floor().min((w-1)as f32)as usize;let my=((t+b)/2.0).floor().min((h-1)as f32)as usize;
    let data=mask.data();if data[my*w+mx]!=255{return None;}
    let lx=(l.floor()-2.0).max(0.0)as usize;let rx=(r.ceil()+2.0).min(w as f32)as usize;
    let ty=(t.floor()-2.0).max(0.0)as usize;let by=(b.ceil()+2.0).min(h as f32)as usize;
    let left=(lx..(lx+6).min(mx+1)).find(|x|data[my*w+*x]==255)?;
    let right=((rx.saturating_sub(6)).max(mx)..rx).rfind(|x|data[my*w+*x]==255)?+1;
    let top=(ty..(ty+6).min(my+1)).find(|y|data[*y*w+mx]==255)?;
    let bottom=((by.saturating_sub(6)).max(my)..by).rfind(|y|data[*y*w+mx]==255)?+1;
    Some(Rectangle{x:left as f32,y:top as f32,width:(right-left)as f32,height:(bottom-top)as f32})
}

fn covered_by(footprints:&[Rectangle],clears:&[Rectangle])->bool {
    let mut remaining=footprints.to_vec();
    for clear in clears {
        let mut next=Vec::new();
        for r in remaining {
            let Some(i)=r.intersection(clear) else {next.push(r);continue;};
            for part in [
                Rectangle{x:r.x,y:r.y,width:r.width,height:i.y-r.y},
                Rectangle{x:r.x,y:i.y+i.height,width:r.width,height:r.y+r.height-i.y-i.height},
                Rectangle{x:r.x,y:i.y,width:i.x-r.x,height:i.height},
                Rectangle{x:i.x+i.width,y:i.y,width:r.x+r.width-i.x-i.width,height:i.height},
            ] {if part.width>0.0 && part.height>0.0 {next.push(part);}}
        }
        remaining=next;if remaining.is_empty(){return true;}
    }
    false
}
"""
p.write_text(s)
p = ROOT / "iced_tiny_skia-0.14.0/src/lib.rs"
base = p.read_text()
start = base.index("    pub fn draw(")
end = base.index("\n}\n\nimpl core::Renderer", start)
reference = base[start:end].replace("    pub fn draw(", "    fn draw_grouped(", 1)
s = base
needle = """        self.engine.begin_clip_frame(clip_mask);

        for &damage_bounds in damage {"""
if needle not in s:
    raise AssertionError
s = s.replace(
    needle,
    """        self.engine.begin_clip_frame(clip_mask);
        let mut clear_supports=Vec::new();
        if damage.len()>1 {
            for region in damage {
                let physical=*region*scale_factor;
                self.engine.adjust_clip_mask(clip_mask,physical);
                clear_supports.push(engine::binary_rect_support(clip_mask,physical));
            }
            self.engine.begin_clip_frame(clip_mask);
        }
        for (index,&damage_bounds) in damage.iter().enumerate() {
            self.engine.set_future_clears(if clear_supports.is_empty(){Vec::new()}else{clear_supports[index+1..].iter().copied().flatten().collect()});""",
    1,
)
s = s.replace(
    """        self.engine.trim();
    }
}""",
    """        self.engine.set_future_clears(Vec::new());
        self.engine.trim();
    }

    #[cfg(test)]
"""
    + reference
    + """
}""",
    1,
)
s += "\n#[cfg(test)]\nmod f0_repaint;\n"
p.write_text(s)
# Reuse the exact AA-edge negative that rejected snapshot D7.
(ROOT / "iced_tiny_skia-0.14.0/src/f0_repaint.rs").write_bytes(
    Path("/tmp/ox-f0-r4-candidate-D7/iced_tiny_skia-0.14.0/src/f0_repaint.rs").read_bytes()
)
s = (
    (OUT / "run_d8.py")
    .read_text()
    .replace("candidate-D8'", "candidate-D10'")
    .replace("label='D8-'", "label='D10-'")
    .replace("D8-native-compile", "D10-native-compile")
    .replace("D8-renderer-compile", "D10-renderer-compile")
    .replace("variant='D8'", "variant='D10'")
    .replace("D8-artifact.json", "D10-artifact.json")
    .replace("OUT/'D8-offscreen'", "OUT/'D10-offscreen'")
    .replace("OUT/'D8-independent-output'", "OUT/'D10-independent-output'")
)
(OUT / "run_d10.py").write_text(s)
print("D10whole-fill last-clear pruning prepared")
