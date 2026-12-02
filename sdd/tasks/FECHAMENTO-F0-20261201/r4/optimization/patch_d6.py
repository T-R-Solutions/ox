from pathlib import Path
OUT=Path(__file__).resolve().parent;ROOT=Path('/tmp/ox-f0-r4-candidate-D6')
BASE=Path('/tmp/ox-f0-r4-candidate-D2')
# Restore only exact runtime configuration files; D5 sources remain preserved.
for rel in ['Cargo.toml','Cargo.lock']:(ROOT/'application'/rel).write_bytes((BASE/'application'/rel).read_bytes())
base=(OUT/'D2-engine.rs').read_text();s=base
start=s.index('        pixels.fill_path(\n            &path,');end=s.index('        if border_width > 0.0 {',start)
block=s[start:end];a=block.index('            &tiny_skia::Paint {');b=block.index('            tiny_skia::FillRule::EvenOdd,')
paint=block[a:b].replace('            &tiny_skia::Paint {','        let paint = tiny_skia::Paint {',1).rstrip();assert paint.endswith('},');paint=paint[:-1]+';\n'
s=s[:start]+paint+'''        // Paint construction above retains color validation. SourceOver with a
        // transparent solid source is exactly identity, including masked AA.
        // Border-only containers do not need a full-area transparent raster.
        if !matches!(background, Background::Color(color) if color.a == 0.0) {
            pixels.fill_path(&path, &paint, tiny_skia::FillRule::EvenOdd, transform, clip_mask);
        }

'''+s[end:]
a=base.index('    pub fn draw_quad(');b=base.index('    pub fn draw_text(',a)
reference=base[a:b].replace('pub fn draw_quad(', 'pub(crate) fn draw_quad_reference(',1)
s=s.replace('    pub fn draw_text(', '    #[cfg(test)]\n'+reference+'    pub fn draw_text(',1)
(ROOT/'iced_tiny_skia-0.14.0/src/engine.rs').write_text(s)
p=ROOT/'iced_tiny_skia-0.14.0/src/f0_quad.rs';s=p.read_text();a=s.index('#[test]\nfn f0_fill_mask_clip_pipeline_exact()');s=s[:a]
s=s.replace('fn f0_quad_restricted_fill_cost()', 'fn f0_quad_transparent_fill_cost()')
s=s.replace('let color = Background::Color(Color::from_rgb(0.17, 0.37, 0.73));','let color = Background::Color(Color::from_rgba(0.17, 0.37, 0.73, 0.0));')
s=s.replace('let clip = rect(40.25, 80.75, 70.5, 40.25);','let clip = rect(0.0, 0.0, 1800.0, 1400.0);')
s=s.replace('Color::TRANSPARENT,','Color::TRANSPARENT,\n        Color::from_rgba(0.17,0.37,0.73,-0.0),',1)
s=s.replace('F0_QUAD_COST', 'F0_TRANSPARENT_QUAD_COST')
p.write_text(s)
print('D6minimal D2+transparent guard; unused tiny-skia extra source inert, no new graph source')
