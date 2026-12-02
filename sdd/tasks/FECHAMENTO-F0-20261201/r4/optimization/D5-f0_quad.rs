//! Clone-only oracle: full original quad raster versus restricted solid fill.
use super::*;
use std::time::Instant;

fn rect(x: f32, y: f32, width: f32, height: f32) -> Rectangle {
    Rectangle {
        x,
        y,
        width,
        height,
    }
}

fn seed(width: u32, height: u32) -> tiny_skia::Pixmap {
    let mut p = tiny_skia::Pixmap::new(width, height).unwrap();
    for (i, px) in p.data_mut().chunks_exact_mut(4).enumerate() {
        let a = ((i * 37 + 41) % 256) as u8;
        px.copy_from_slice(&[a / 3, a / 2, a / 4, a]);
    }
    p
}

#[test]
fn f0_quad_restricted_fill_exact() {
    let bounds = [
        rect(-13.25, -5.5, 150.75, 110.25),
        rect(0.0, 0.0, 150.0, 110.0),
        rect(3.125, 7.75, 135.625, 98.25),
        rect(33.499, 29.501, 30.001, 25.999),
        rect(-50.0, -40.0, 240.0, 200.0),
        rect(130.25, 95.75, 29.5, 30.25),
        rect(3.499, 7.499, 0.125, 100.0),
        rect(-1.25, 21.499, 160.0, 0.125),
    ];
    let clips = [
        rect(0.0, 0.0, 160.0, 120.0),
        rect(31.25, 21.75, 17.5, 19.25),
        rect(-4.75, -5.5, 20.25, 30.75),
        rect(129.499, 94.501, 21.75, 25.125),
        rect(3.5, 7.5, 0.501, 0.501),
        rect(44.999, 35.001, 1.001, 17.999),
    ];
    let colors = [
        Color::from_rgba(0.17, 0.37, 0.73, 1.0),
        Color::from_rgba(0.18, 0.41, 0.63, 0.47),
        Color::from_rgba(1.0, 0.0, 0.33, 0.0039),
        Color::TRANSPARENT,
    ];
    let mut checked = 0;
    for scale in [1.0_f32, 1.25, 1.5, 2.0] {
        let t = Transformation::translate(0.125, -0.25) * Transformation::scale(scale);
        for bounds in bounds {
            for clip in clips {
                for color in colors {
                    for variant in 0..5 {
                        let mut quad = renderer::Quad {
                            bounds,
                            ..Default::default()
                        };
                        if variant == 1 {
                            quad.border.radius = 7.25.into();
                        }
                        if variant == 2 {
                            quad.border.width = 1.5;
                            quad.border.color = Color::from_rgba(0.7, 0.13, 0.41, 0.6);
                        }
                        if variant == 3 {
                            quad.border.radius = 0.25.into();
                            quad.border.width = 2.0;
                        }
                        if variant == 4 {
                            quad.shadow.color = Color::from_rgba(0.1, 0.2, 0.3, 0.2);
                            quad.shadow.blur_radius = 2.25;
                        }
                        let mut a = seed(320, 240);
                        let mut b = a.clone();
                        let mut ma = tiny_skia::Mask::new(320, 240).unwrap();
                        let mut mb = ma.clone();
                        let mut ea = engine::Engine::new();
                        let mut eb = engine::Engine::new();
                        ea.begin_clip_frame(&mut ma);
                        eb.begin_clip_frame(&mut mb);
                        for offset in [0.0, 1.25, 0.0] {
                            let clip = Rectangle {
                                x: clip.x + offset,
                                ..clip
                            };
                            ea.adjust_clip_mask(&mut ma, clip);
                            eb.adjust_clip_mask(&mut mb, clip);
                            ea.draw_quad_reference(
                                &quad,
                                &color.into(),
                                t,
                                &mut a.as_mut(),
                                &mut ma,
                                clip,
                            );
                            eb.draw_quad(&quad, &color.into(), t, &mut b.as_mut(), &mut mb, clip);
                        }
                        assert!(
                            a.data() == b.data(),
                            "scale={scale} bounds={bounds:?} clip={clip:?} color={color:?} variant={variant}"
                        );
                        checked += 1;
                    }
                }
            }
        }
    }
    eprintln!(
        "F0_QUAD_EXACT cases={checked} draws_per_case=3 total_draws={}",
        checked * 3
    );
}

#[test]
fn f0_quad_restricted_fill_cost() {
    let quad = renderer::Quad {
        bounds: rect(0.0, 0.0, 1800.0, 1400.0),
        ..Default::default()
    };
    let color = Background::Color(Color::from_rgb(0.17, 0.37, 0.73));
    let clip = rect(40.25, 80.75, 70.5, 40.25);
    let mut a = tiny_skia::Pixmap::new(1800, 1400).unwrap();
    let mut b = a.clone();
    let mut ma = tiny_skia::Mask::new(1800, 1400).unwrap();
    let mut mb = ma.clone();
    let mut ea = engine::Engine::new();
    let mut eb = engine::Engine::new();
    ea.begin_clip_frame(&mut ma);
    eb.begin_clip_frame(&mut mb);
    ea.adjust_clip_mask(&mut ma, clip);
    eb.adjust_clip_mask(&mut mb, clip);
    let start = Instant::now();
    for _ in 0..60 {
        ea.draw_quad_reference(
            &quad,
            &color,
            Transformation::IDENTITY,
            &mut a.as_mut(),
            &mut ma,
            clip,
        );
    }
    let before = start.elapsed();
    let start = Instant::now();
    for _ in 0..60 {
        eb.draw_quad(
            &quad,
            &color,
            Transformation::IDENTITY,
            &mut b.as_mut(),
            &mut mb,
            clip,
        );
    }
    let after = start.elapsed();
    assert!(a.data() == b.data());
    eprintln!(
        "F0_QUAD_COST draws=60 before_ns={} after_ns={} full_rgba_equal=true",
        before.as_nanos(),
        after.as_nanos()
    );
}

#[test]
fn f0_quad_gradient_fallback_exact() {
    let quad = renderer::Quad {
        bounds: rect(-10.25, -8.5, 170.0, 130.0),
        ..Default::default()
    };
    let background = Background::Gradient(core::Gradient::Linear(
        core::gradient::Linear::new(core::Radians(0.37))
            .add_stop(0.0, Color::from_rgba(0.17, 0.23, 0.91, 0.63))
            .add_stop(1.0, Color::from_rgba(0.71, 0.83, 0.11, 0.27)),
    ));
    for scale in [1.0_f32, 1.25, 1.5, 2.0] {
        let mut a = seed(320, 240);
        let mut b = a.clone();
        let mut ma = tiny_skia::Mask::new(320, 240).unwrap();
        let mut mb = ma.clone();
        let mut ea = engine::Engine::new();
        let mut eb = engine::Engine::new();
        ea.begin_clip_frame(&mut ma);
        eb.begin_clip_frame(&mut mb);
        let clip = rect(30.25, 20.75, 25.5, 30.25);
        ea.adjust_clip_mask(&mut ma, clip);
        eb.adjust_clip_mask(&mut mb, clip);
        ea.draw_quad_reference(
            &quad,
            &background,
            Transformation::scale(scale),
            &mut a.as_mut(),
            &mut ma,
            clip,
        );
        eb.draw_quad(
            &quad,
            &background,
            Transformation::scale(scale),
            &mut b.as_mut(),
            &mut mb,
            clip,
        );
        assert!(a.data() == b.data(), "gradient fallback scale={scale}");
    }
}

#[test]
fn f0_quad_extreme_rejections_exact() {
    for bounds in [
        rect(-1e38, -1e38, 2e38, 2e38),
        rect(-1e30, -1e30, 2e30, 2e30),
        rect(-1e8, -1e8, 2e8, 2e8),
    ] {
        let quad = renderer::Quad {
            bounds,
            ..Default::default()
        };
        let background = Background::Color(Color::from_rgba(0.17, 0.37, 0.73, 0.63));
        let mut a = seed(320, 240);
        let mut b = a.clone();
        let mut ma = tiny_skia::Mask::new(320, 240).unwrap();
        let mut mb = ma.clone();
        let mut ea = engine::Engine::new();
        let mut eb = engine::Engine::new();
        ea.begin_clip_frame(&mut ma);
        eb.begin_clip_frame(&mut mb);
        let clip = rect(30.25, 20.75, 25.5, 30.25);
        ea.adjust_clip_mask(&mut ma, clip);
        eb.adjust_clip_mask(&mut mb, clip);
        ea.draw_quad_reference(
            &quad,
            &background,
            Transformation::IDENTITY,
            &mut a.as_mut(),
            &mut ma,
            clip,
        );
        eb.draw_quad(
            &quad,
            &background,
            Transformation::IDENTITY,
            &mut b.as_mut(),
            &mut mb,
            clip,
        );
        assert!(a.data() == b.data(), "extreme bounds={bounds:?}");
    }
}

#[test]
fn f0_fill_mask_clip_pipeline_exact() {
    let mut checked = 0;
    for phase in 0..16 {
        for width in [1u32, 7, 8, 9, 15, 16, 17, 31, 32, 33] {
            for hq in [false, true] {
                for kind in 0..4 {
                    for aa in [false, true] {
                        for rule in [tiny_skia::FillRule::EvenOdd, tiny_skia::FillRule::Winding] {
                            let mut a = seed(128, 80);
                            let mut b = a.clone();
                            let mut mask = tiny_skia::Mask::new(128, 80).unwrap();
                            let clip = rect(33.25 + phase as f32, 18.75, width as f32, 25.5);
                            engine::adjust_clip_mask(&mut mask, clip);
                            let mut paint = tiny_skia::Paint::default();
                            paint.force_hq_pipeline = hq;
                            paint.anti_alias = aa;
                            paint.shader = tiny_skia::LinearGradient::new(
                                tiny_skia::Point::from_xy(1.25, 3.75),
                                tiny_skia::Point::from_xy(90.125, 73.25),
                                vec![
                                    tiny_skia::GradientStop::new(
                                        0.0,
                                        tiny_skia::Color::from_rgba8(31, 97, 213, 157),
                                    ),
                                    tiny_skia::GradientStop::new(
                                        1.0,
                                        tiny_skia::Color::from_rgba8(191, 137, 17, 91),
                                    ),
                                ],
                                tiny_skia::SpreadMode::Pad,
                                tiny_skia::Transform::identity(),
                            )
                            .unwrap();
                            let path = if kind == 0 {
                                tiny_skia::PathBuilder::from_rect(
                                    tiny_skia::Rect::from_xywh(
                                        phase as f32 + 0.125,
                                        7.25,
                                        100.5,
                                        64.25,
                                    )
                                    .unwrap(),
                                )
                            } else if kind == 1 {
                                tiny_skia::PathBuilder::from_circle(
                                    45.25 + phase as f32,
                                    33.75,
                                    31.125,
                                )
                                .unwrap()
                            } else if kind == 3 {
                                let mut p = tiny_skia::PathBuilder::new();
                                p.push_rect(
                                    tiny_skia::Rect::from_xywh(1.25, 3.75, 115.5, 72.125).unwrap(),
                                );
                                p.push_rect(
                                    tiny_skia::Rect::from_xywh(31.25, 21.125, 43.75, 35.5).unwrap(),
                                );
                                p.finish().unwrap()
                            } else {
                                let mut p = tiny_skia::PathBuilder::new();
                                p.move_to(0.25, 5.125);
                                p.cubic_to(118.5, 71.25, 1.125, 73.5, 105.75, 4.25);
                                p.line_to(5.25, 69.75);
                                p.line_to(99.5, 71.25);
                                p.close();
                                p.finish().unwrap()
                            };
                            let bound =
                                tiny_skia::IntRect::from_xywh(31 + phase, 16, width + 5, 31)
                                    .unwrap();
                            a.as_mut().fill_path(
                                &path,
                                &paint,
                                rule,
                                tiny_skia::Transform::identity(),
                                Some(&mask),
                            );
                            b.as_mut().fill_path_with_clip(
                                &path,
                                &paint,
                                rule,
                                tiny_skia::Transform::identity(),
                                Some(&mask),
                                bound,
                            );
                            assert!(
                                a.data() == b.data(),
                                "pipeline phase={phase} width={width} hq={hq} kind={kind}"
                            );
                            checked += 1;
                        }
                    }
                }
            }
        }
    }
    // The opt-in API keeps the original tiler route when one dimension is8192.
    let mut a = seed(8192, 8);
    let mut b = a.clone();
    let mut mask = tiny_skia::Mask::new(8192, 8).unwrap();
    engine::adjust_clip_mask(&mut mask, rect(8185.25, 1.25, 6.5, 4.5));
    let path = tiny_skia::PathBuilder::from_rect(
        tiny_skia::Rect::from_xywh(0.125, 0.25, 8191.5, 7.5).unwrap(),
    );
    let mut paint = tiny_skia::Paint::default();
    paint.set_color_rgba8(31, 97, 213, 157);
    a.as_mut().fill_path(
        &path,
        &paint,
        tiny_skia::FillRule::EvenOdd,
        tiny_skia::Transform::identity(),
        Some(&mask),
    );
    b.as_mut().fill_path_with_clip(
        &path,
        &paint,
        tiny_skia::FillRule::EvenOdd,
        tiny_skia::Transform::identity(),
        Some(&mask),
        tiny_skia::IntRect::from_xywh(8183, 0, 9, 8).unwrap(),
    );
    assert!(a.data() == b.data(), "tiler fallback");
    eprintln!("F0_FILL_CLIP_PIPELINE cases={checked} plus_tiler=1 exact=true");
}
