#![forbid(unsafe_code)]
#![cfg(feature = "png-format")]
use tiny_skia::{Mask, Pixmap};
fn encode(color: png::ColorType, input: &[u8]) -> Vec<u8> {
    let mut bytes = Vec::new();
    {
        let mut encoder = png::Encoder::new(&mut bytes, 2, 2);
        encoder.set_color(color);
        encoder.set_depth(png::BitDepth::Eight);
        encoder.write_header().unwrap().write_image_data(input).unwrap();
    }
    bytes
}
fn premultiply(c: u8, a: u8) -> u8 {
    ((u32::from(c) * u32::from(a) + 127) / 255) as u8
}
#[test]
fn decoded_color_models_preserve_dimensions_and_premultiplied_rgba() {
    let gray = [0, 64, 128, 255];
    let ga = [0, 255, 64, 128, 128, 64, 255, 0];
    let rgb = [0, 64, 255, 64, 128, 192, 128, 64, 0, 255, 0, 128];
    let rgba = [0, 64, 255, 255, 64, 128, 192, 128, 128, 64, 0, 64, 255, 0, 128, 0];
    for (color, input, channels) in [
        (png::ColorType::Grayscale, gray.as_slice(), 1),
        (png::ColorType::GrayscaleAlpha, ga.as_slice(), 2),
        (png::ColorType::Rgb, rgb.as_slice(), 3),
        (png::ColorType::Rgba, rgba.as_slice(), 4),
    ] {
        let image = Pixmap::decode_png(&encode(color, input)).unwrap();
        assert_eq!((image.width(), image.height()), (2, 2));
        let mut expected = Vec::new();
        for p in input.chunks_exact(channels) {
            let (r,g,b,a) = match channels {
                1 => (p[0],p[0],p[0],255),
                2 => (p[0],p[0],p[0],p[1]),
                3 => (p[0],p[1],p[2],255),
                4 => (p[0],p[1],p[2],p[3]),
                _ => unreachable!(),
            };
            expected.extend([premultiply(r,a),premultiply(g,a),premultiply(b,a),a]);
        }
        assert_eq!(image.data(), expected, "{color:?}");
    }
}
#[test]
fn masks_accept_grayscale_and_reject_color() {
    let gray=[0,64,128,255];
    let mask=Mask::decode_png(&encode(png::ColorType::Grayscale,&gray)).unwrap();
    assert_eq!((mask.width(),mask.height()),(2,2));
    assert_eq!(mask.data(),gray);
    assert!(Mask::decode_png(&encode(png::ColorType::Rgb,&[127;12])).is_err());
    assert_eq!(Mask::decode_png(&mask.encode_png().unwrap()).unwrap().data(),gray);
}
#[test]
fn pixmap_roundtrip_and_invalid_inputs() {
    let bytes=encode(png::ColorType::Rgba,&[0,64,255,255,64,128,192,255,128,64,0,255,255,0,128,255]);
    let image=Pixmap::decode_png(&bytes).unwrap();
    assert_eq!(Pixmap::decode_png(&image.encode_png().unwrap()).unwrap(),image);
    for bad in [b"not a PNG".as_slice(),&bytes[..24],&bytes[..bytes.len()/2]] {
        assert!(Pixmap::decode_png(bad).is_err());
        assert!(Mask::decode_png(bad).is_err());
    }
}
