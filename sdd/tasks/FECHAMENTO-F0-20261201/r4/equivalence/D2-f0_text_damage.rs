use super::*;
use std::sync::Arc;

fn rect(x: f32, y: f32, width: f32, height: f32) -> Rectangle {
    Rectangle {
        x,
        y,
        width,
        height,
    }
}

fn scene(cached: bool, state: bool, change_clip: bool, flatten: bool) -> Renderer {
    let mut r = Renderer::new(Font::DEFAULT, Pixels(16.0));
    let (layer, _) = r.layers.current_mut();
    layer.bounds = rect(0.0, 0.0, 300.0, 200.0);
    let (x, y) = if state && !change_clip {
        (150.25, 100.5)
    } else {
        (20.25, 15.5)
    };
    let clip = if state && change_clip {
        rect(10.5, 3.25, 25.25, 12.5)
    } else {
        rect(0.5, 0.25, 90.25, 20.5)
    };
    // Expected geometry is explicit arithmetic, independent of Transformation multiplication.
    let (bounds, local_clip, size, line, group_clip, transform) = if flatten {
        (
            rect(x, y, 157.5, 33.75),
            rect(x, y, 135.0, 27.0),
            Pixels(16.875),
            Pixels(20.25),
            rect(
                x + clip.x * 1.125,
                y + clip.y * 1.125,
                clip.width * 1.125,
                clip.height * 1.125,
            ),
            Transformation::IDENTITY,
        )
    } else {
        (
            rect(0.0, 0.0, 140.0, 30.0),
            rect(0.0, 0.0, 120.0, 24.0),
            Pixels(15.0),
            Pixels(18.0),
            clip,
            Transformation::translate(x, y) * Transformation::scale(1.125),
        )
    };
    let text = graphics::text::Text::Cached {
        content: "Changed clip and transform F0".into(),
        bounds,
        color: Color::from_rgba(0.1, 0.2, 0.7, 0.7),
        size,
        line_height: line,
        font: Font::DEFAULT,
        align_x: core::text::Alignment::Left,
        align_y: core::alignment::Vertical::Top,
        shaping: core::text::Shaping::Basic,
        clip_bounds: local_clip,
    };
    if cached {
        layer.draw_text_cache(Arc::from(vec![text]), group_clip, transform);
    } else {
        layer.draw_text_group(vec![text], group_clip, transform);
    }
    r
}

fn draw(r: &mut Renderer, p: &mut tiny_skia::Pixmap, v: &Viewport, d: &[Rectangle]) {
    let mut mask = tiny_skia::Mask::new(p.width(), p.height()).unwrap();
    r.draw(&mut p.as_mut(), &mut mask, v, d, Color::WHITE);
}

#[test]
fn f0_text_group_cache_metadata_damage() {
    let font = std::fs::read(std::env::var_os("OX_F0_OFFSCREEN_FONT").unwrap()).unwrap();
    graphics::text::font_system()
        .write()
        .unwrap()
        .load_font(std::borrow::Cow::Owned(font));
    let mut failures = 0;
    for cached in [false, true] {
        for change_clip in [false, true] {
            for scale in [1.0_f32, 1.25, 1.5, 2.0] {
                let viewport = Viewport::with_physical_size(
                    Size::new((300.0 * scale) as u32, (200.0 * scale) as u32),
                    scale,
                );
                let full = [rect(0.0, 0.0, 300.0, 200.0)];
                let mut previous = scene(cached, false, change_clip, false);
                let old_layers = previous.layers().to_vec();
                let mut actual =
                    tiny_skia::Pixmap::new(viewport.physical_width(), viewport.physical_height())
                        .unwrap();
                draw(&mut previous, &mut actual, &viewport, &full);
                let mut current = scene(cached, true, change_clip, false);
                let damage = graphics::damage::diff(
                    &old_layers,
                    current.layers(),
                    |l| vec![l.bounds],
                    Layer::damage,
                );
                let grouped = graphics::damage::group(damage, full[0]);
                draw(&mut current, &mut actual, &viewport, &grouped);
                let mut expected =
                    tiny_skia::Pixmap::new(viewport.physical_width(), viewport.physical_height())
                        .unwrap();
                draw(
                    &mut scene(cached, true, change_clip, true),
                    &mut expected,
                    &viewport,
                    &full,
                );
                let different = actual
                    .data()
                    .chunks_exact(4)
                    .zip(expected.data().chunks_exact(4))
                    .filter(|(a, b)| a != b)
                    .count();
                eprintln!(
                    "F0_TEXT_DAMAGE cached={cached} clip_only={change_clip} scale={scale} groups={} diff_pixels={different}",
                    grouped.len()
                );
                failures += usize::from(different != 0 || grouped.is_empty());
            }
        }
    }
    assert_eq!(failures, 0);
}
