from pathlib import Path
OUT=Path(__file__).resolve().parent;ROOT=Path('/tmp/ox-f0-r4-candidate-D5')
p=ROOT/'tiny-skia-0.11.4/src/painter.rs';s=p.read_text();s=s.replace('''                let clip_rect =
                    raster_clip.unwrap_or_else(|| self.size().to_screen_int_rect(0, 0));''','''                let clip_rect = self.size().to_screen_int_rect(0, 0);''')
# Keep EdgeBuilder, SuperBlitter, scan bounds and AA overflow decisions original.
needle='''                if paint.anti_alias {
                    scan::path_aa::fill_path(path, fill_rule, &clip_rect, &mut blitter);'''
assert s.count(needle)==1;s=s.replace(needle,'''                blitter.set_device_clip(raster_clip);

'''+needle)
s=s.replace('additional conservative device-space scan clip','additional conservative device-space output clip').replace('normal full scan to preserve','normal full output to preserve')
p.write_text(s)
p=ROOT/'tiny-skia-0.11.4/src/pipeline/blitter.rs';s=p.read_text().replace('    is_mask: bool,','    is_mask: bool,\n    device_clip: Option<ScreenIntRect>,')
s=s.replace('            is_mask: false,','            is_mask: false,\n            device_clip: None,').replace('            is_mask: true,','            is_mask: true,\n            device_clip: None,')
needle="    pub fn new_mask(pixmap: &'a mut SubPixmapMut<'b>) -> Option<Self> {"
helper='''    pub(crate) fn set_device_clip(&mut self, clip: Option<ScreenIntRect>) {
        self.device_clip = clip;
    }

    // Coverage has already been generated against the original full scan clip.
    // Keep the original 8/16-lane batch origins and tail location. Only batches
    // wholly outside the conservative device clip may be omitted.
    fn clipped_rect(&self, rect: ScreenIntRect) -> Option<ScreenIntRect> {
        let Some(clip) = self.device_clip else { return Some(rect); };
        let left = rect.left().max(clip.left());
        let right = rect.right().min(clip.right());
        let top = rect.top().max(clip.top());
        let bottom = rect.bottom().min(clip.bottom());
        if left >= right || top >= bottom { return None; }
        const LANES: u32 = 16;
        let left = rect.left() + (left - rect.left()) / LANES * LANES;
        let right = (rect.left() + (right - rect.left()).div_ceil(LANES) * LANES).min(rect.right());
        ScreenIntRect::from_xywh(left, top, right - left, bottom - top)
    }

'''
assert needle in s;s=s.replace(needle,helper+needle)
needle='''                    let rect = ScreenIntRect::from_xywh_safe(x, y, width, LENGTH_U32_ONE);
                    self.blit_anti_h_rp.run('''
s=s.replace(needle,'''                    let rect = ScreenIntRect::from_xywh_safe(x, y, width, LENGTH_U32_ONE);
                    if let Some(rect) = self.clipped_rect(rect) {
                    self.blit_anti_h_rp.run(''')
needle='''                        self.pixmap,
                    );
                }
            }

            x += width.get();'''
assert s.count(needle)==1;s=s.replace(needle,needle.replace('                    );','                    );\n                    }'))
s=s.replace('''    fn blit_rect(&mut self, rect: &ScreenIntRect) {
''','''    fn blit_rect(&mut self, rect: &ScreenIntRect) {
        let Some(rect) = self.clipped_rect(*rect) else { return; };
        let rect = &rect;
''')
s=s.replace('''    fn blit_mask(&mut self, mask: &Mask, clip: &ScreenIntRect) {
''','''    fn blit_mask(&mut self, mask: &Mask, clip: &ScreenIntRect) {
        let Some(clip) = self.clipped_rect(*clip) else { return; };
        let clip = &clip;
''')
p.write_text(s)
# New runner writes only D5 nominal artifacts.
s=(OUT/'run_d4.py').read_text().replace("candidate-D4'","candidate-D5'").replace("label='D4-'","label='D5-'").replace('D4-native-compile','D5-native-compile').replace("variant='D4'","variant='D5'").replace('D4-artifact.json','D5-artifact.json').replace("OUT/'D4-offscreen'","OUT/'D5-offscreen'")
(OUT/'run_d5.py').write_text(s)
print('D5 blitter clipped only after original AA coverage, aligned16pixel batches')
