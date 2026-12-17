//! Clone-only oracle: previous-frame incremental reconstruction versus full repaint.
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
fn scene(state: bool, cache: Arc<[Primitive]>, flatten: bool) -> Renderer {
    let mut r = Renderer::new(Font::DEFAULT, Pixels(16.0));
    let (layer, _) = r.layers.current_mut();
    layer.bounds = rect(0.0, 0.0, 300.0, 200.0);
    // Widely separated changed objects leave an alpha-bearing static gap.
    let x = if state { 20.25 } else { 5.25 };
    layer.draw_quad(
        renderer::Quad {
            bounds: rect(x, 8.5, 20.0, 22.0),
            ..Default::default()
        },
        Color::from_rgba(0.8, 0.1, 0.1, 0.65).into(),
        Transformation::IDENTITY,
    );
    if !state {
        layer.draw_quad(
            renderer::Quad {
                bounds: rect(265.5, 170.25, 25.0, 20.0),
                ..Default::default()
            },
            Color::from_rgba(0.1, 0.3, 0.9, 0.7).into(),
            Transformation::IDENTITY,
        );
    }
    layer.draw_quad(
        renderer::Quad {
            bounds: rect(90.25, 70.5, 90.0, 55.0),
            ..Default::default()
        },
        Color::from_rgba(0.1, 0.7, 0.2, 0.4).into(),
        Transformation::IDENTITY,
    );
    let transform = Transformation::translate(93.25, 67.5) * Transformation::scale(1.125);
    if flatten {
        let primitives = cache
            .iter()
            .map(|p| match p {
                Primitive::Fill { path, paint, rule } => Primitive::Fill {
                    path: path
                        .clone()
                        .transform(tiny_skia::Transform::from_row(
                            1.125, 0.0, 0.0, 1.125, 93.25, 67.5,
                        ))
                        .unwrap(),
                    paint: paint.clone(),
                    rule: *rule,
                },
                _ => unreachable!(),
            })
            .collect::<Vec<_>>();
        layer.draw_primitive_cache(
            Arc::from(primitives),
            rect(93.8125, 67.78125, 62.15625, 41.34375),
            Transformation::IDENTITY,
        );
    } else {
        layer.draw_primitive_cache(cache, rect(0.5, 0.25, 55.25, 36.75), transform);
    }
    let text_transform = Transformation::translate(115.5, 110.25) * Transformation::scale(1.1);
    let text = graphics::text::Text::Cached {
        content: "Clip cache F0".into(),
        bounds: rect(0.0, 0.0, 100.0, 25.0),
        color: Color::from_rgba(0.2, 0.1, 0.7, 0.85),
        size: Pixels(15.0),
        line_height: Pixels(18.0),
        font: Font::DEFAULT,
        align_x: core::text::Alignment::Left,
        align_y: core::alignment::Vertical::Top,
        shaping: core::text::Shaping::Basic,
        clip_bounds: rect(0.25, 0.5, 70.5, 18.25),
    };
    let (text, clip, transform) = if flatten {
        let graphics::text::Text::Cached {
            content,
            bounds: _,
            color,
            size: _,
            line_height: _,
            font,
            align_x,
            align_y,
            shaping,
            clip_bounds: _,
        } = text
        else {
            unreachable!()
        };
        (
            graphics::text::Text::Cached {
                content,
                bounds: rect(115.5, 110.25, 110.0, 27.5),
                color,
                size: Pixels(16.5),
                line_height: Pixels(19.8),
                font,
                align_x,
                align_y,
                shaping,
                clip_bounds: rect(115.775, 110.8, 77.55, 20.075),
            },
            rect(115.775, 110.8, 77.55, 20.075),
            Transformation::IDENTITY,
        )
    } else {
        (text, rect(0.25, 0.5, 70.5, 18.25), text_transform)
    };
    layer.draw_text_cache(Arc::from(vec![text]), clip, transform);
    r
}

fn draw(
    r: &mut Renderer,
    pixels: &mut tiny_skia::Pixmap,
    viewport: &Viewport,
    damage: &[Rectangle],
) {
    let mut mask = tiny_skia::Mask::new(pixels.width(), pixels.height()).unwrap();
    r.draw(
        &mut pixels.as_mut(),
        &mut mask,
        viewport,
        damage,
        Color::from_rgb(0.9, 0.92, 0.95),
    );
}

#[test]
fn f0_offscreen_equivalence() {
    let out = std::path::PathBuf::from(
        std::env::var_os("OX_F0_OFFSCREEN_OUT").expect("explicit output directory"),
    );
    std::fs::create_dir_all(&out).unwrap();
    let font =
        std::fs::read(std::env::var_os("OX_F0_OFFSCREEN_FONT").expect("explicit fixture font"))
            .unwrap();
    graphics::text::font_system()
        .write()
        .unwrap()
        .load_font(std::borrow::Cow::Owned(font));
    let mut paint = tiny_skia::Paint::default();
    paint.set_color_rgba8(220, 90, 25, 140);
    let primitive = Primitive::Fill {
        path: tiny_skia::PathBuilder::from_rect(
            tiny_skia::Rect::from_xywh(0.25, 0.5, 65.75, 40.25).unwrap(),
        ),
        paint,
        rule: tiny_skia::FillRule::Winding,
    };
    let cache: Arc<[Primitive]> = Arc::from(vec![primitive]);
    let full = [rect(0.0, 0.0, 300.0, 200.0)];
    let mut failures = 0;
    for scale in [1.0_f32, 1.25, 1.5, 2.0] {
        let viewport = Viewport::with_physical_size(
            Size::new((300.0 * scale) as u32, (200.0 * scale) as u32),
            scale,
        );
        let mut previous = scene(false, cache.clone(), false);
        let old_layers = previous.layers().to_vec();
        let mut old =
            tiny_skia::Pixmap::new(viewport.physical_width(), viewport.physical_height()).unwrap();
        draw(&mut previous, &mut old, &viewport, &full);
        let mut current = scene(true, cache.clone(), false);
        let current_layers = current.layers().to_vec();
        let damage = graphics::damage::diff(
            &old_layers,
            &current_layers,
            |l| vec![l.bounds],
            Layer::damage,
        );
        let grouped = graphics::damage::group(damage, full[0]);
        assert!(grouped.len() >= 2, "fixture must retain disjoint groups");
        let union = vec![grouped.iter().copied().reduce(|a, b| a.union(&b)).unwrap()];
        let mut reference =
            tiny_skia::Pixmap::new(viewport.physical_width(), viewport.physical_height()).unwrap();
        draw(&mut current, &mut reference, &viewport, &full);
        let mut separate = old.clone();
        draw(
            &mut scene(true, cache.clone(), false),
            &mut separate,
            &viewport,
            &grouped,
        );
        let mut combined = old.clone();
        draw(
            &mut scene(true, cache.clone(), false),
            &mut combined,
            &viewport,
            &union,
        );
        let mut flattened =
            tiny_skia::Pixmap::new(viewport.physical_width(), viewport.physical_height()).unwrap();
        draw(
            &mut scene(true, cache.clone(), true),
            &mut flattened,
            &viewport,
            &full,
        );
        let grouped_diff = separate
            .data()
            .chunks_exact(4)
            .zip(reference.data().chunks_exact(4))
            .filter(|(a, b)| a != b)
            .count();
        let union_diff = combined
            .data()
            .chunks_exact(4)
            .zip(reference.data().chunks_exact(4))
            .filter(|(a, b)| a != b)
            .count();
        let flatten_diff = flattened
            .data()
            .chunks_exact(4)
            .zip(reference.data().chunks_exact(4))
            .filter(|(a, b)| a != b)
            .count();
        eprintln!(
            "F0_OFFSCREEN scale={scale} groups={} grouped_diff_pixels={grouped_diff} union_diff_pixels={union_diff} flattened_diff_pixels={flatten_diff}",
            grouped.len()
        );
        for (kind, pixels) in [
            ("previous", old),
            ("full", reference),
            ("grouped", separate),
            ("union", combined),
            ("flattened", flattened),
        ] {
            std::fs::write(out.join(format!("{scale}-{kind}.rgba")), pixels.data()).unwrap();
        }
        let strategy = std::env::var("OX_F0_OFFSCREEN_STRATEGY").expect("explicit actual strategy");
        assert!(strategy == "grouped" || strategy == "union");
        failures += usize::from(flatten_diff != 0);
        failures += usize::from(if strategy == "grouped" {
            grouped_diff != 0
        } else {
            union_diff != 0
        });
    }
    assert_eq!(
        failures, 0,
        "incremental pixels must equal full repaint of the current scene"
    );
}

#[test]
fn f0_changed_group_cache_damage() {
    let mut paint = tiny_skia::Paint::default();
    paint.set_color_rgba8(220, 90, 25, 140);
    let cache: Arc<[Primitive]> = Arc::from(vec![Primitive::Fill {
        path: tiny_skia::PathBuilder::from_rect(
            tiny_skia::Rect::from_xywh(-2.0, -3.0, 70.0, 50.0).unwrap(),
        ),
        paint,
        rule: tiny_skia::FillRule::Winding,
    }]);
    for cached in [false, true] {
        for scale in [1.0_f32, 1.25, 1.5, 2.0] {
            let make = |state: bool, flatten: bool| {
                let mut r = Renderer::new(Font::DEFAULT, Pixels(16.0));
                let (layer, _) = r.layers.current_mut();
                layer.bounds = rect(0.0, 0.0, 300.0, 200.0);
                let (x, y) = if state { (93.25, 67.5) } else { (5.25, 9.5) };
                let transform = Transformation::translate(x, y) * Transformation::scale(1.125);
                let (primitives, clip, transform) = if flatten {
                    let mut paint = tiny_skia::Paint::default();
                    paint.set_color_rgba8(220, 90, 25, 140);
                    (
                        Arc::from(vec![Primitive::Fill {
                            path: tiny_skia::PathBuilder::from_rect(
                                tiny_skia::Rect::from_xywh(x - 2.25, y - 3.375, 78.75, 56.25)
                                    .unwrap(),
                            ),
                            paint,
                            rule: tiny_skia::FillRule::Winding,
                        }]),
                        rect(x + 0.5625, y + 0.28125, 62.15625, 41.34375),
                        Transformation::IDENTITY,
                    )
                } else {
                    (cache.clone(), rect(0.5, 0.25, 55.25, 36.75), transform)
                };
                if cached {
                    layer.draw_primitive_cache(primitives, clip, transform);
                } else {
                    layer.draw_primitive_group(primitives.to_vec(), clip, transform);
                }
                r
            };
            let viewport = Viewport::with_physical_size(
                Size::new((300.0 * scale) as u32, (200.0 * scale) as u32),
                scale,
            );
            let full = [rect(0.0, 0.0, 300.0, 200.0)];
            let mut previous = make(false, false);
            let old_layers = previous.layers().to_vec();
            let mut old =
                tiny_skia::Pixmap::new(viewport.physical_width(), viewport.physical_height())
                    .unwrap();
            draw(&mut previous, &mut old, &viewport, &full);
            let mut current = make(true, false);
            let damage = graphics::damage::diff(
                &old_layers,
                current.layers(),
                |l| vec![l.bounds],
                Layer::damage,
            );
            let grouped = graphics::damage::group(damage, full[0]);
            draw(&mut current, &mut old, &viewport, &grouped);
            let mut expected =
                tiny_skia::Pixmap::new(viewport.physical_width(), viewport.physical_height())
                    .unwrap();
            draw(&mut make(true, true), &mut expected, &viewport, &full);
            assert_eq!(
                old.data(),
                expected.data(),
                "changed {cached} group/cache at {scale}"
            );
        }
    }
}

#[test]
fn f0_text_clip_then_primitive_reuse() {
    let viewport = Viewport::with_physical_size(Size::new(160, 100), 1.0);
    let mut engine = Engine::new();
    let mut mask = tiny_skia::Mask::new(160, 100).unwrap();
    engine.begin_clip_frame(&mut mask);
    let layer = rect(0.0, 0.0, 160.0, 100.0);
    let mut pixels = tiny_skia::Pixmap::new(160, 100).unwrap();
    for clip in [rect(2.5, 4.25, 14.5, 12.25), rect(70.5, 10.25, 18.5, 11.25)] {
        let text = graphics::text::Text::Cached {
            content: "Mask sequence F0".into(),
            bounds: rect(0.0, 0.0, 140.0, 30.0),
            color: Color::BLACK,
            size: Pixels(15.0),
            line_height: Pixels(18.0),
            font: Font::DEFAULT,
            align_x: core::text::Alignment::Left,
            align_y: core::alignment::Vertical::Top,
            shaping: core::text::Shaping::Basic,
            clip_bounds: clip,
        };
        engine.draw_text(
            &text,
            Transformation::IDENTITY,
            &mut pixels.as_mut(),
            &mut mask,
            layer,
        );
        let mut expected = tiny_skia::Mask::new(160, 100).unwrap();
        engine::adjust_clip_mask(&mut expected, clip);
        assert_eq!(mask.data(), expected.data());
    }
    engine.adjust_clip_mask(&mut mask, layer);
    let mut expected = tiny_skia::Mask::new(160, 100).unwrap();
    engine::adjust_clip_mask(&mut expected, layer);
    assert_eq!(mask.data(), expected.data());
    let mut r = Renderer::new(Font::DEFAULT, Pixels(16.0));
    let (l, _) = r.layers.current_mut();
    l.bounds = layer;
    l.draw_quad(
        renderer::Quad {
            bounds: rect(150.25, 90.25, 15.0, 15.0),
            ..Default::default()
        },
        Color::BLACK.into(),
        Transformation::IDENTITY,
    );
    // A subsequent draw must discard the caller's previous text clip completely.
    r.draw(
        &mut pixels.as_mut(),
        &mut mask,
        &viewport,
        &[layer],
        Color::WHITE,
    );
    assert_eq!(mask.data(), expected.data());
}
