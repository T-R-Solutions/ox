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
        Color::from_rgba(0.17, 0.37, 0.73, -0.0),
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
fn f0_quad_transparent_fill_cost() {
    let quad = renderer::Quad {
        bounds: rect(0.0, 0.0, 1800.0, 1400.0),
        ..Default::default()
    };
    let color = Background::Color(Color::from_rgba(0.17, 0.37, 0.73, 0.0));
    let clip = rect(0.0, 0.0, 1800.0, 1400.0);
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
        "F0_TRANSPARENT_QUAD_COST draws=60 before_ns={} after_ns={} full_rgba_equal=true",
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
