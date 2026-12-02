use super::*;
fn rect(x: f32, y: f32, width: f32, height: f32) -> Rectangle {
    Rectangle {
        x,
        y,
        width,
        height,
    }
}
fn scene() -> Renderer {
    let mut r = Renderer::new(Font::DEFAULT, Pixels(16.0));
    let (layer, _) = r.layers.current_mut();
    layer.bounds = rect(0.0, 0.0, 80.0, 60.0);
    layer.draw_quad(
        renderer::Quad {
            bounds: rect(5.75, 5.75, 20.0, 20.0),
            ..Default::default()
        },
        Color::from_rgba(0.7, 0.13, 0.43, 0.67).into(),
        Transformation::IDENTITY,
    );
    r
}
#[test]
fn f0_bounding_restoration_matches_original_aa_edge() {
    let mut a = tiny_skia::Pixmap::new(80, 60).unwrap();
    a.fill(tiny_skia::Color::from_rgba8(17, 37, 73, 181));
    let mut b = a.clone();
    let mut ma = tiny_skia::Mask::new(80, 60).unwrap();
    let mut mb = ma.clone();
    let v = Viewport::with_physical_size(Size::new(80, 60), 1.0);
    let damage = [rect(5.75, 5.75, 20.0, 20.0), rect(65.25, 45.25, 5.0, 5.0)];
    let bg = Color::from_rgb(0.91, 0.92, 0.93);
    scene().draw_grouped(&mut a.as_mut(), &mut ma, &v, &damage, bg);
    scene().draw(&mut b.as_mut(), &mut mb, &v, &damage, bg);
    let diff = a
        .data()
        .chunks_exact(4)
        .zip(b.data().chunks_exact(4))
        .filter(|(x, y)| x != y)
        .count();
    eprintln!("F0_REPAINT_AA_EDGE diff_pixels={diff}");
    assert!(
        a.data() == b.data(),
        "full buffer differs at AA edge pixels={diff}"
    );
}

fn complex_scene(shadow: bool) -> Renderer {
    let mut r = Renderer::new(Font::DEFAULT, Pixels(16.0));
    let (l, _) = r.layers.current_mut();
    l.bounds = rect(0.0, 0.0, 80.0, 60.0);
    for (i, bounds) in [
        rect(0.25, 0.5, 79.5, 59.0),
        rect(5.75, 5.75, 20.0, 20.0),
        rect(27.125, 8.25, 43.5, 41.75),
    ]
    .into_iter()
    .enumerate()
    {
        let mut q = renderer::Quad {
            bounds,
            ..Default::default()
        };
        q.border.radius = (i as f32 * 4.25).into();
        q.border.width = if i == 2 { 1.25 } else { 0.0 };
        q.border.color = Color::from_rgba(0.13, 0.71, 0.37, 0.67);
        if shadow && i == 1 {
            q.shadow.color = Color::from_rgba(0.13, 0.21, 0.31, 0.37);
            q.shadow.blur_radius = 2.5;
        }
        l.draw_quad(
            q,
            Color::from_rgba(0.17 + i as f32 * 0.21, 0.37, 0.73, 0.43).into(),
            Transformation::IDENTITY,
        );
    }
    let mut paint = tiny_skia::Paint::default();
    paint.set_color_rgba8(31, 97, 213, 157);
    let prim = Primitive::Fill {
        path: tiny_skia::PathBuilder::from_circle(30.5, 25.75, 22.125).unwrap(),
        paint,
        rule: tiny_skia::FillRule::EvenOdd,
    };
    l.draw_primitive_cache(
        std::sync::Arc::from(vec![prim]),
        rect(0.25, 0.25, 77.75, 58.5),
        Transformation::translate(0.125, -0.25),
    );
    let text = graphics::text::Text::Cached {
        content: "fgj_clip".into(),
        bounds: rect(12.25, 8.5, 64.0, 24.0),
        color: Color::from_rgba(0.23, 0.17, 0.71, 0.73),
        size: Pixels(11.0),
        line_height: Pixels(14.0),
        font: Font::DEFAULT,
        align_x: core::text::Alignment::Left,
        align_y: core::alignment::Vertical::Top,
        shaping: core::text::Shaping::Basic,
        clip_bounds: rect(7.5, 7.25, 65.0, 29.5),
    };
    l.draw_text_cache(
        std::sync::Arc::from(vec![text]),
        rect(4.125, 5.25, 70.0, 39.5),
        Transformation::translate(0.25, 0.125),
    );
    r.layers.push_clip(rect(3.25, 2.75, 72.0, 52.0));
    let (l, _) = r.layers.current_mut();
    let mut q = renderer::Quad {
        bounds: rect(4.25, 4.5, 69.5, 48.5),
        ..Default::default()
    };
    q.border.radius = 7.25.into();
    q.border.width = 1.5;
    q.border.color = Color::from_rgba(0.31, 0.17, 0.71, 0.53);
    l.draw_quad(
        q,
        Color::from_rgba(0.77, 0.31, 0.17, 0.29).into(),
        Transformation::IDENTITY,
    );
    r.layers.pop_clip();
    r
}

#[test]
fn f0_damage_batch_exact_and_reduces_traversal() {
    let font = std::fs::read(std::env::var_os("OX_F0_OFFSCREEN_FONT").unwrap()).unwrap();
    graphics::text::font_system()
        .write()
        .unwrap()
        .load_font(std::borrow::Cow::Owned(font));
    let cases = [
        vec![rect(5.75, 5.75, 20.0, 20.0), rect(65.25, 45.25, 5.0, 5.0)],
        vec![
            rect(0.125, 0.25, 29.5, 19.75),
            rect(43.25, 33.75, 24.5, 20.25),
        ],
        vec![
            rect(-5.25, -3.75, 19.5, 25.5),
            rect(57.125, 38.75, 28.5, 26.25),
        ],
        vec![rect(5.75, 5.75, 30.0, 30.0), rect(20.25, 10.5, 40.0, 40.0)],
        vec![rect(5.75, 5.75, 20.0, 20.0), rect(26.0, 5.75, 20.0, 20.0)],
        vec![
            rect(3.499, 7.499, 0.501, 23.125),
            rect(60.25, 37.499, 13.125, 0.501),
        ],
    ];
    let mut original_calls = 0;
    let mut batch_calls = 0;
    let mut checked = 0;
    for scale in [1.0f32, 1.25, 1.5, 2.0] {
        for damage in &cases {
            for shadow in [false, true] {
                let v = Viewport::with_physical_size(
                    Size::new((80.0 * scale) as u32, (60.0 * scale) as u32),
                    scale,
                );
                let mut a =
                    tiny_skia::Pixmap::new(v.physical_width(), v.physical_height()).unwrap();
                for (i, p) in a.data_mut().chunks_exact_mut(4).enumerate() {
                    let x = ((i * 37 + 41) % 256) as u8;
                    p.copy_from_slice(&[x / 3, x / 2, x / 4, x]);
                }
                let mut b = a.clone();
                let mut ma = tiny_skia::Mask::new(a.width(), a.height()).unwrap();
                let mut mb = ma.clone();
                let mut old = complex_scene(shadow);
                let mut new = complex_scene(shadow);
                let bg = Color::from_rgb(0.91, 0.92, 0.93);
                old.draw_grouped(&mut a.as_mut(), &mut ma, &v, damage, bg);
                new.draw(&mut b.as_mut(), &mut mb, &v, damage, bg);
                let diff = a
                    .data()
                    .chunks_exact(4)
                    .zip(b.data().chunks_exact(4))
                    .filter(|(x, y)| x != y)
                    .count();
                assert!(
                    a.data() == b.data(),
                    "scale={scale} shadow={shadow} damage={damage:?} diff={diff}"
                );
                let physical: Vec<_> = damage.iter().map(|r| *r * scale).collect();
                if !shadow && disjoint_damage_support(&physical) {
                    assert!(new.quad_draw_calls < old.quad_draw_calls);
                    original_calls += old.quad_draw_calls;
                    batch_calls += new.quad_draw_calls;
                } else {
                    assert_eq!(new.quad_draw_calls, old.quad_draw_calls);
                }
                checked += 1;
            }
        }
    }
    eprintln!(
        "F0_DAMAGE_BATCH cases={checked} original_quad_calls={original_calls} batched_quad_calls={batch_calls} rgba_equal=true"
    );
}

fn special_paint_scene(mode: tiny_skia::BlendMode, stroke: bool) -> Renderer {
    let mut r = Renderer::new(Font::DEFAULT, Pixels(16.0));
    let (l, _) = r.layers.current_mut();
    l.bounds = rect(0.0, 0.0, 80.0, 60.0);
    l.draw_quad(
        renderer::Quad {
            bounds: rect(0.0, 0.0, 80.0, 60.0),
            ..Default::default()
        },
        Color::from_rgba(0.17, 0.37, 0.73, 0.47).into(),
        Transformation::IDENTITY,
    );
    let mut paint = tiny_skia::Paint::default();
    paint.set_color_rgba8(31, 97, 213, 157);
    paint.blend_mode = mode;
    let p = if stroke {
        let mut path = tiny_skia::PathBuilder::new();
        path.move_to(3.5, 30.25);
        path.line_to(38.5, 3.25);
        path.line_to(40.25, 44.5);
        Primitive::Stroke {
            path: path.finish().unwrap(),
            paint,
            stroke: tiny_skia::Stroke {
                width: 4.5,
                line_cap: tiny_skia::LineCap::Square,
                line_join: tiny_skia::LineJoin::Miter,
                miter_limit: 12.0,
                ..Default::default()
            },
        }
    } else {
        Primitive::Fill {
            path: tiny_skia::PathBuilder::from_rect(
                tiny_skia::Rect::from_xywh(0.0, 0.0, 80.0, 60.0).unwrap(),
            ),
            paint,
            rule: tiny_skia::FillRule::EvenOdd,
        }
    };
    l.draw_primitive_cache(
        std::sync::Arc::from(vec![p]),
        rect(0.0, 0.0, 80.0, 60.0),
        Transformation::IDENTITY,
    );
    r
}
#[test]
fn f0_damage_batch_preserves_source_clear_stroke_fallback() {
    let damage = [rect(5.75, 5.75, 20.0, 20.0), rect(65.25, 45.25, 5.0, 5.0)];
    for mode in [
        tiny_skia::BlendMode::Source,
        tiny_skia::BlendMode::Clear,
        tiny_skia::BlendMode::SourceOver,
    ] {
        let stroke = mode == tiny_skia::BlendMode::SourceOver;
        let mut a = tiny_skia::Pixmap::new(80, 60).unwrap();
        a.fill(tiny_skia::Color::from_rgba8(17, 37, 73, 181));
        let mut b = a.clone();
        let mut ma = tiny_skia::Mask::new(80, 60).unwrap();
        let mut mb = ma.clone();
        let v = Viewport::with_physical_size(Size::new(80, 60), 1.0);
        let mut old = special_paint_scene(mode, stroke);
        let mut new = special_paint_scene(mode, stroke);
        old.draw_grouped(&mut a.as_mut(), &mut ma, &v, &damage, Color::WHITE);
        new.draw(&mut b.as_mut(), &mut mb, &v, &damage, Color::WHITE);
        let diff = a
            .data()
            .chunks_exact(4)
            .zip(b.data().chunks_exact(4))
            .filter(|(x, y)| x != y)
            .count();
        eprintln!("F0_DAMAGE_SPECIAL mode={mode:?} stroke={stroke} diff_pixels={diff}");
        assert!(
            a.data() == b.data(),
            "mode={mode:?} stroke={stroke} diff={diff}"
        );
        assert_eq!(
            new.quad_draw_calls, old.quad_draw_calls,
            "special paint must retain original traversal"
        );
    }
}

#[test]
fn f0_damage_union_mask_full_bytes() {
    let regions = [
        rect(-4.25, -3.5, 23.75, 22.25),
        rect(55.125, 39.75, 27.5, 25.125),
    ];
    let clips = [
        rect(0.0, 0.0, 80.0, 60.0),
        rect(3.499, 7.501, 69.001, 44.999),
        rect(6.75, 8.25, 3.5, 2.75),
        rect(30.25, 25.75, 3.5, 2.5),
    ];
    for scale in [1.0f32, 1.25, 1.5, 2.0] {
        for (width, height) in [(160u32, 120u32), (177u32, 137u32)] {
            let mut engine = engine::Engine::new();
            engine.set_damage_regions(Some(regions.iter().map(|r| *r * scale).collect()));
            let mut actual = tiny_skia::Mask::new(width, height).unwrap();
            engine.begin_clip_frame(&mut actual);
            for clip in clips.into_iter().chain(clips.into_iter().rev()) {
                let clip = clip * scale;
                engine.adjust_clip_mask(&mut actual, clip);
                let mut expected = tiny_skia::Mask::new(width, height).unwrap();
                for region in regions {
                    if let Some(bounds) = clip.intersection(&(region * scale)) {
                        let mut one = tiny_skia::Mask::new(width, height).unwrap();
                        engine::adjust_clip_mask(&mut one, bounds);
                        for (a, b) in expected.data_mut().iter_mut().zip(one.data()) {
                            *a = (*a).max(*b);
                        }
                    }
                }
                assert!(
                    actual.data() == expected.data(),
                    "union mask bytes scale={scale} size={width}x{height} clip={clip:?}"
                );
            }
            engine.begin_clip_frame(&mut actual);
            assert!(actual.data().iter().all(|x| *x == 0));
        }
    }
    eprintln!("F0_DAMAGE_UNION_MASK scales=4 sizes=2 transitions=8 full_bytes_equal=true");
}
