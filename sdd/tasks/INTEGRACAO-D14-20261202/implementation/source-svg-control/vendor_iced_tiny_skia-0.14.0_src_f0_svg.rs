use super::*;
use std::path::PathBuf;

#[test]
fn f0_svg_embedded_branding_integral_rgba() {
    let assets = PathBuf::from(std::env::var_os("OX_F0_SVG_ASSETS").unwrap());
    let out = PathBuf::from(std::env::var_os("OX_F0_SVG_OUT").unwrap());
    std::fs::create_dir_all(&out).unwrap();
    for asset in ["logo-branco", "logo-escuro"] {
        let handle = Handle::from_memory(std::fs::read(assets.join(format!("{asset}.svg"))).unwrap());
        for scale in [1.0, 1.5, 2.0] {
            for filtered in [false, true] {
                let size = Size::new((128.0 * scale) as u32, (40.0 * scale) as u32);
                let color = filtered.then(|| Color::from_rgba8(17, 127, 231, 1.0));
                let mut cache = Cache::default();
                let viewport = cache.viewport_dimensions(&handle).unwrap();
                let raster = cache.draw(&handle, color, size).unwrap();
                assert_eq!((raster.width(), raster.height()), (size.width, size.height));
                assert!(raster.data().chunks_exact(4).any(|p| p[3] != 0));
                let mut rgba = raster.data().to_vec();
                for pixel in rgba.chunks_exact_mut(4) {
                    pixel.swap(0, 2);
                }
                let name = format!("{asset}-{}-{}", (scale * 100.0) as u32, filtered);
                let metadata = format!("{} {} {} {} {}\n", size.width, size.height, viewport.width, viewport.height, rgba.len());
                std::fs::write(out.join(format!("{name}.rgba")), &rgba).unwrap();
                std::fs::write(out.join(format!("{name}.meta")), &metadata).unwrap();
                if let Some(control) = std::env::var_os("OX_F0_SVG_CONTROL") {
                    let control = PathBuf::from(control);
                    assert_eq!(rgba, std::fs::read(control.join(format!("{name}.rgba"))).unwrap(), "{name}");
                    assert_eq!(metadata, std::fs::read_to_string(control.join(format!("{name}.meta"))).unwrap(), "{name}");
                }
            }
        }
    }
}

#[test]
fn f0_svg_text_feature_boundary() {
    let handle = Handle::from_memory(br#"<svg xmlns="http://www.w3.org/2000/svg" width="128" height="40"><text x="1" y="30" font-family="Inter" font-weight="700" font-size="24">Ox</text></svg>"#.as_slice());
    let mut cache = Cache::default();
    // Control-only setup: use the retained font fixture instead of host fonts.
    let mut fontdb = usvg::fontdb::Database::new();
    fontdb.load_font_data(std::fs::read(std::env::var_os("OX_F0_OFFSCREEN_FONT").unwrap()).unwrap());
    cache.fontdb = Some(Arc::new(fontdb));
    let raster = cache.draw(&handle, None, Size::new(128, 40)).unwrap();
    let has_pixels = raster.data().chunks_exact(4).any(|pixel| pixel[3] != 0);
    let text_supported = std::env::var("OX_F0_SVG_TEXT_SUPPORTED").ok().as_deref() == Some("1");
    assert_eq!(has_pixels, text_supported, "SVG text feature contract");
}
