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

fn real_scene() -> Renderer {
    let mut r = Renderer::new(Font::DEFAULT, Pixels(16.0));
    let (l, _) = r.layers.current_mut();
    l.bounds = rect(0.0, 0.0, 900.0, 700.0);
    for (i, bounds) in [
        rect(0.0, 0.0, 900.0, 700.0),
        rect(16.0, 47.0, 244.5, 630.0),
        rect(52.0, 47.0, 848.0, 630.0),
        rect(300.25, 90.5, 590.0, 550.0),
        rect(100.25, 150.5, 150.0, 180.0),
        rect(16.0, 680.2, 54.144, 15.599975),
    ]
    .into_iter()
    .enumerate()
    {
        let mut q = renderer::Quad {
            bounds,
            ..Default::default()
        };
        q.border.radius = if i % 2 == 0 { 4.25.into() } else { 0.0.into() };
        q.border.width = if i == 3 { 1.25 } else { 0.0 };
        q.border.color = Color::from_rgba(0.13, 0.71, 0.37, 0.61);
        l.draw_quad(
            q,
            Color::from_rgba(0.13 + i as f32 * 0.1, 0.37, 0.73, 0.31 + i as f32 * 0.07).into(),
            Transformation::IDENTITY,
        );
    }
    r
}
fn nonuniform(width: u32, height: u32) -> tiny_skia::Pixmap {
    let mut p = tiny_skia::Pixmap::new(width, height).unwrap();
    let mut row = vec![0u8; width as usize * 4];
    for (i, x) in row.chunks_exact_mut(4).enumerate() {
        let a = ((i * 37 + 41) % 256) as u8;
        x.copy_from_slice(&[a / 3, a / 2, a / 4, a]);
    }
    for r in p.data_mut().chunks_exact_mut(row.len()) {
        r.copy_from_slice(&row);
    }
    p
}
#[test]
fn f0_last_clear_real_topology_and_order_exact() {
    let real = [
        rect(0.0, 94.0, 677.542, 78.0),
        rect(0.0, 94.0, 521.0, 1260.0),
        rect(104.0, 94.0, 1696.0, 1260.0),
        rect(32.0, 1360.4, 108.287994, 31.199951),
        rect(522.0, 161.8, 1278.0, 1192.2),
        rect(0.0, 1348.0, 1800.0, 52.0),
    ];
    let mut skipped = 0;
    for scale in [1.0f32, 1.25, 1.5, 2.0] {
        for reverse in [false, true] {
            let mut damage: Vec<_> = real.iter().map(|r| *r * 0.5).collect();
            if reverse {
                damage.reverse();
            }
            let v = Viewport::with_physical_size(
                Size::new((900.0 * scale) as u32, (700.0 * scale) as u32),
                scale,
            );
            let mut a = nonuniform(v.physical_width(), v.physical_height());
            let mut b = a.clone();
            let mut ma = tiny_skia::Mask::new(a.width(), a.height()).unwrap();
            let mut mb = ma.clone();
            let mut old = real_scene();
            let mut new = real_scene();
            old.draw_grouped(
                &mut a.as_mut(),
                &mut ma,
                &v,
                &damage,
                Color::from_rgb(0.91, 0.92, 0.93),
            );
            new.draw(
                &mut b.as_mut(),
                &mut mb,
                &v,
                &damage,
                Color::from_rgb(0.91, 0.92, 0.93),
            );
            let diff = a
                .data()
                .chunks_exact(4)
                .zip(b.data().chunks_exact(4))
                .filter(|(x, y)| x != y)
                .count();
            assert!(
                a.data() == b.data(),
                "real topology scale={scale} reverse={reverse} diff={diff}"
            );
            skipped += new.engine.fills_skipped;
        }
    }
    assert!(skipped > 0, "real topology must exercise the optimization");
    // The last fractional clear does not erase the first pass's AA fringe.
    for reverse in [false, true] {
        let mut damage = vec![rect(0.0, 0.0, 80.0, 60.0), rect(5.75, 5.75, 20.0, 20.0)];
        if reverse {
            damage.reverse();
        }
        let v = Viewport::with_physical_size(Size::new(80, 60), 1.0);
        let mut a = nonuniform(80, 60);
        let mut b = a.clone();
        let mut ma = tiny_skia::Mask::new(80, 60).unwrap();
        let mut mb = ma.clone();
        scene().draw_grouped(&mut a.as_mut(), &mut ma, &v, &damage, Color::WHITE);
        scene().draw(&mut b.as_mut(), &mut mb, &v, &damage, Color::WHITE);
        assert!(
            a.data() == b.data(),
            "fractional last clear reverse={reverse}"
        );
    }
    eprintln!(
        "F0_LAST_CLEAR real_cases=8 plus_fractional_order=2 fills_skipped={skipped} rgba_equal=true"
    );
}
#[test]
fn f0_binary_support_matches_every_mask_byte() {
    let mut checked = 0;
    for scale in [1.0f32, 1.25, 1.5, 2.0] {
        for x in [
            -4.5001f32, -0.5, 0.4999, 0.5, 0.5001, 3.4999, 3.5, 3.5001, 55.125,
        ] {
            for size in [2.0f32, 3.5, 20.25, 83.5] {
                let bounds = rect(x, x + 0.25, size, size + 1.75) * scale;
                let mut mask = tiny_skia::Mask::new(177, 137).unwrap();
                engine::adjust_clip_mask(&mut mask, bounds);
                if let Some(s) = engine::binary_rect_support(&mask, bounds) {
                    for y in 0..137 {
                        for x in 0..177 {
                            let expected = (x as f32) >= s.x
                                && (x as f32) < s.x + s.width
                                && (y as f32) >= s.y
                                && (y as f32) < s.y + s.height;
                            assert_eq!(
                                mask.data()[y * 177 + x],
                                if expected { 255 } else { 0 },
                                "support scale={scale} bounds={bounds:?}"
                            );
                        }
                    }
                    checked += 1;
                }
            }
        }
    }
    assert!(checked > 0);
    eprintln!("F0_BINARY_SUPPORT exact_masks={checked} full_bytes_equal=true");
}
#[test]
fn f0_last_clear_keeps_color_validation() {
    for original in [false, true] {
        let result = std::panic::catch_unwind(std::panic::AssertUnwindSafe(|| {
            let mut r = Renderer::new(Font::DEFAULT, Pixels(16.0));
            let (l, _) = r.layers.current_mut();
            l.bounds = rect(0.0, 0.0, 80.0, 60.0);
            l.draw_quad(
                renderer::Quad {
                    bounds: rect(10.0, 10.0, 10.0, 10.0),
                    ..Default::default()
                },
                Color {
                    r: f32::NAN,
                    g: 0.3,
                    b: 0.7,
                    a: 0.0,
                }
                .into(),
                Transformation::IDENTITY,
            );
            let mut p = nonuniform(80, 60);
            let mut m = tiny_skia::Mask::new(80, 60).unwrap();
            let v = Viewport::with_physical_size(Size::new(80, 60), 1.0);
            let d = [rect(0.0, 0.0, 40.0, 40.0), rect(0.0, 0.0, 80.0, 60.0)];
            if original {
                r.draw_grouped(&mut p.as_mut(), &mut m, &v, &d, Color::WHITE)
            } else {
                r.draw(&mut p.as_mut(), &mut m, &v, &d, Color::WHITE)
            }
        }));
        assert!(
            result.is_err(),
            "invalid color must remain rejected original={original}"
        );
    }
}

#[test]
fn f0_future_output_spans_pipeline_exact() {
    let mut checked = 0;
    let mut omitted = 0;
    for phase in 0u32..16 {
        for width in [1u32, 7, 8, 9, 15, 16, 17, 31, 32, 33] {
            for hq in [false, true] {
                for aa in [false, true] {
                    for rule in [tiny_skia::FillRule::EvenOdd, tiny_skia::FillRule::Winding] {
                        for kind in 0..3 {
                            for masked in [false, true] {
                                let mut a = nonuniform(128, 80);
                                let mut b = a.clone();
                                let mut mask = tiny_skia::Mask::new(128, 80).unwrap();
                                engine::adjust_clip_mask(
                                    &mut mask,
                                    rect(17.25, 11.75, 65.5, 44.25),
                                );
                                let mut paint = tiny_skia::Paint::default();
                                paint.force_hq_pipeline = hq;
                                paint.anti_alias = aa;
                                paint.shader = match kind {
                                    0 => tiny_skia::Shader::SolidColor(
                                        tiny_skia::Color::from_rgba8(31, 97, 213, 255),
                                    ),
                                    1 => tiny_skia::Shader::SolidColor(
                                        tiny_skia::Color::from_rgba8(31, 97, 213, 157),
                                    ),
                                    _ => tiny_skia::LinearGradient::new(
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
                                    .unwrap(),
                                };
                                let path = match phase % 4 {
                                    0 => tiny_skia::PathBuilder::from_rect(
                                        tiny_skia::Rect::from_xywh(
                                            phase as f32 + 0.125,
                                            7.25,
                                            100.5,
                                            64.25,
                                        )
                                        .unwrap(),
                                    ),
                                    1 => tiny_skia::PathBuilder::from_circle(
                                        45.25 + phase as f32,
                                        33.75,
                                        31.125,
                                    )
                                    .unwrap(),
                                    2 => {
                                        let mut p = tiny_skia::PathBuilder::new();
                                        p.push_rect(
                                            tiny_skia::Rect::from_xywh(
                                                phase as f32 + 0.25,
                                                3.75,
                                                100.5,
                                                72.125,
                                            )
                                            .unwrap(),
                                        );
                                        p.push_rect(
                                            tiny_skia::Rect::from_xywh(31.25, 21.125, 43.75, 35.5)
                                                .unwrap(),
                                        );
                                        p.finish().unwrap()
                                    }
                                    _ => {
                                        let mut p = tiny_skia::PathBuilder::new();
                                        p.move_to(phase as f32 + 0.25, 5.125);
                                        p.cubic_to(118.5, 71.25, 1.125, 73.5, 105.75, 4.25);
                                        p.line_to(5.25, 69.75);
                                        p.line_to(99.5, 71.25);
                                        p.close();
                                        p.finish().unwrap()
                                    }
                                };
                                let excluded = [
                                    tiny_skia::IntRect::from_xywh(
                                        (23 + phase) as i32,
                                        16,
                                        width,
                                        31,
                                    )
                                    .unwrap(),
                                    tiny_skia::IntRect::from_xywh((47 + phase) as i32, 37, 37, 17)
                                        .unwrap(),
                                ];
                                let mask = if masked { Some(&mask) } else { None };
                                a.as_mut().fill_path(
                                    &path,
                                    &paint,
                                    rule,
                                    tiny_skia::Transform::identity(),
                                    mask,
                                );
                                b.as_mut().fill_path_clipped_omitting(
                                    &path,
                                    &paint,
                                    rule,
                                    tiny_skia::Transform::identity(),
                                    mask,
                                    &excluded,
                                    if masked {
                                        Some(tiny_skia::IntRect::from_xywh(15, 9, 70, 49).unwrap())
                                    } else {
                                        None
                                    },
                                );
                                omitted += usize::from(a.data() != b.data());
                                let mut clear = tiny_skia::Paint::default();
                                clear.set_color_rgba8(83, 37, 211, 91);
                                clear.blend_mode = tiny_skia::BlendMode::Source;
                                clear.anti_alias = false;
                                for e in excluded {
                                    let path = tiny_skia::PathBuilder::from_rect(
                                        tiny_skia::Rect::from_xywh(
                                            e.x() as f32,
                                            e.y() as f32,
                                            e.width() as f32,
                                            e.height() as f32,
                                        )
                                        .unwrap(),
                                    );
                                    a.as_mut().fill_path(
                                        &path,
                                        &clear,
                                        tiny_skia::FillRule::Winding,
                                        tiny_skia::Transform::identity(),
                                        None,
                                    );
                                    b.as_mut().fill_path(
                                        &path,
                                        &clear,
                                        tiny_skia::FillRule::Winding,
                                        tiny_skia::Transform::identity(),
                                        None,
                                    );
                                }
                                assert!(
                                    a.data() == b.data(),
                                    "future spans phase={phase} width={width} hq={hq} aa={aa} rule={rule:?} kind={kind} masked={masked}"
                                );
                                checked += 1;
                            }
                        }
                    }
                }
            }
        }
    }
    assert!(omitted > 0, "oracle must exercise omitted output");
    let mut a = nonuniform(8192, 8);
    let mut b = a.clone();
    let mut paint = tiny_skia::Paint::default();
    paint.set_color_rgba8(31, 97, 213, 157);
    let path = tiny_skia::PathBuilder::from_rect(
        tiny_skia::Rect::from_xywh(0.125, 0.25, 8191.5, 7.5).unwrap(),
    );
    a.as_mut().fill_path(
        &path,
        &paint,
        tiny_skia::FillRule::EvenOdd,
        tiny_skia::Transform::identity(),
        None,
    );
    b.as_mut().fill_path_omitting(
        &path,
        &paint,
        tiny_skia::FillRule::EvenOdd,
        tiny_skia::Transform::identity(),
        None,
        &[tiny_skia::IntRect::from_xywh(100, 1, 40, 3).unwrap()],
    );
    assert!(a.data() == b.data(), "tiler fallback keeps original output");
    eprintln!(
        "F0_FUTURE_SPANS cases={checked} changed_before_later_clear={omitted} final_rgba_equal=true tiler_fallback=true"
    );
}

#[test]
fn f0_composed_alpha_border_shadow_matches_original_quad() {
    let mut cases = 0;
    for scale in [1.0f32, 1.25, 1.5, 2.0] {
        for alpha in [0.0f32, -0.0, 0.0039] {
            for masked in [false, true] {
                for shadow in [false, true] {
                    let mut a = nonuniform(160, 120);
                    let mut b = a.clone();
                    let mut ma = tiny_skia::Mask::new(160, 120).unwrap();
                    let mut mb = ma.clone();
                    let mut ea = engine::Engine::new();
                    let mut eb = engine::Engine::new();
                    ea.begin_clip_frame(&mut ma);
                    eb.begin_clip_frame(&mut mb);
                    let clip = if masked {
                        rect(20.25, 15.75, 21.5, 20.25)
                    } else {
                        rect(0.0, 0.0, 160.0, 120.0)
                    };
                    ea.adjust_clip_mask(&mut ma, clip);
                    eb.adjust_clip_mask(&mut mb, clip);
                    let mut quad = renderer::Quad {
                        bounds: rect(0.25, 0.5, 74.5, 54.0),
                        ..Default::default()
                    };
                    quad.border.radius = 4.25.into();
                    quad.border.width = 1.25;
                    quad.border.color = Color::from_rgba(0.13, 0.71, 0.37, 0.61);
                    if shadow {
                        quad.shadow.color = Color::from_rgba(0.13, 0.21, 0.31, 0.37);
                        quad.shadow.blur_radius = 2.5;
                    }
                    let color = Background::Color(Color::from_rgba(0.17, 0.37, 0.73, alpha));
                    ea.draw_quad_reference(
                        &quad,
                        &color,
                        Transformation::scale(scale),
                        &mut a.as_mut(),
                        &mut ma,
                        clip,
                    );
                    eb.draw_quad(
                        &quad,
                        &color,
                        Transformation::scale(scale),
                        &mut b.as_mut(),
                        &mut mb,
                        clip,
                    );
                    assert!(
                        a.data() == b.data(),
                        "alpha original scale={scale} alpha={alpha} masked={masked} shadow={shadow}"
                    );
                    cases += 1;
                }
            }
        }
    }
    eprintln!("F0_COMPOSED_ALPHA cases={cases} original_D2_rgba_equal=true");
}
#[test]
fn f0_output_band_capacity_32_and_33_fallback() {
    for count in [32usize, 33] {
        let mut a = nonuniform(128, 80);
        let mut b = a.clone();
        let mut paint = tiny_skia::Paint::default();
        paint.set_color_rgba8(31, 97, 213, 157);
        let path = tiny_skia::PathBuilder::from_rect(
            tiny_skia::Rect::from_xywh(0.125, 0.25, 127.5, 79.5).unwrap(),
        );
        let excluded: Vec<_> = (0..count)
            .map(|i| {
                tiny_skia::IntRect::from_xywh(
                    24 + (i % 2) as i32 * 16,
                    (i % 32 + 1) as i32,
                    32,
                    (78 - 2 * (i % 32)) as u32,
                )
                .unwrap()
            })
            .collect();
        a.as_mut().fill_path(
            &path,
            &paint,
            tiny_skia::FillRule::EvenOdd,
            tiny_skia::Transform::identity(),
            None,
        );
        b.as_mut().fill_path_clipped_omitting(
            &path,
            &paint,
            tiny_skia::FillRule::EvenOdd,
            tiny_skia::Transform::identity(),
            None,
            &excluded,
            None,
        );
        if count == 33 {
            assert!(
                a.data() == b.data(),
                "33 exclusions must retain original pre-clear output"
            );
        }
        let mut clear = tiny_skia::Paint::default();
        clear.set_color_rgba8(83, 37, 211, 91);
        clear.blend_mode = tiny_skia::BlendMode::Source;
        clear.anti_alias = false;
        for e in excluded {
            let path = tiny_skia::PathBuilder::from_rect(
                tiny_skia::Rect::from_xywh(
                    e.x() as f32,
                    e.y() as f32,
                    e.width() as f32,
                    e.height() as f32,
                )
                .unwrap(),
            );
            a.as_mut().fill_path(
                &path,
                &clear,
                tiny_skia::FillRule::Winding,
                tiny_skia::Transform::identity(),
                None,
            );
            b.as_mut().fill_path(
                &path,
                &clear,
                tiny_skia::FillRule::Winding,
                tiny_skia::Transform::identity(),
                None,
            );
        }
        assert!(a.data() == b.data(), "capacity after clear count={count}");
    }
    eprintln!("F0_OUTPUT_BANDS count32_and33 exact=true");
}

#[test]
fn f0_integral_rectangle_pipeline_exact() {
    let mut cases = 0;
    for phase in 0u32..16 {
        for width in [1u32, 7, 8, 9, 15, 16, 17, 31, 32, 33] {
            for alpha in [0.0, -0.0, 0.0039, 0.37, 1.0] {
                for mask_kind in 0..3 {
                    for count in [0usize, 1, 2, 33] {
                        for hq in [false, true] {
                            let mut a = nonuniform(96, 64);
                            let mut b = a.clone();
                            let path = tiny_skia::PathBuilder::from_rect(
                                tiny_skia::Rect::from_xywh(phase as f32 + 3.0, 5.0, width as f32, 41.0).unwrap());
                            let mut mask = tiny_skia::Mask::new(96, 64).unwrap();
                            if mask_kind == 0 {
                                engine::adjust_clip_mask(&mut mask, rect(8.0, 9.0, 39.0, 36.0));
                            } else if mask_kind == 1 {
                                let clip = tiny_skia::PathBuilder::from_rect(tiny_skia::Rect::from_xywh(8.25, 9.75, 39.5, 36.25).unwrap());
                                mask.fill_path(&clip, tiny_skia::FillRule::Winding, true, tiny_skia::Transform::identity());
                            } else {
                                for (i, byte) in mask.data_mut().iter_mut().enumerate() {
                                    *byte = if i % 96 >= 8 && i % 96 < 49 && i / 96 >= 9 && i / 96 < 48 { ((i * 73 + 31) % 256) as u8 } else { 0 };
                                }
                            }
                            let excluded: Vec<_> = (0..count).map(|i| tiny_skia::IntRect::from_xywh(19 + (i % 3) as i32, 15 + (i % 19) as i32, width, 7).unwrap()).collect();
                            let output_clip = tiny_skia::IntRect::from_xywh(6, 7, 46, 43);
                            let mut paint = tiny_skia::Paint::default();
                            paint.force_hq_pipeline = hq;
                            paint.set_color(tiny_skia::Color::from_rgba(0.173, 0.371, 0.739, alpha).unwrap());
                            paint.anti_alias = true;
                            a.as_mut().fill_path_clipped_omitting(&path, &paint, tiny_skia::FillRule::EvenOdd, tiny_skia::Transform::identity(), Some(&mask), &excluded, output_clip);
                            paint.anti_alias = false;
                            b.as_mut().fill_path_clipped_omitting(&path, &paint, tiny_skia::FillRule::EvenOdd, tiny_skia::Transform::identity(), Some(&mask), &excluded, output_clip);
                            assert!(a.data() == b.data(), "AA integral pre-clear phase={phase} width={width} alpha={alpha} mask={mask_kind} count={count} hq={hq}");
                            let mut clear = tiny_skia::Paint::default();
                            clear.set_color_rgba8(83, 37, 211, 91);
                            clear.blend_mode = tiny_skia::BlendMode::Source;
                            clear.anti_alias = false;
                            for e in &excluded {
                                let path = tiny_skia::PathBuilder::from_rect(tiny_skia::Rect::from_xywh(e.x() as f32, e.y() as f32, e.width() as f32, e.height() as f32).unwrap());
                                a.as_mut().fill_path(&path, &clear, tiny_skia::FillRule::Winding, tiny_skia::Transform::identity(), None);
                                b.as_mut().fill_path(&path, &clear, tiny_skia::FillRule::Winding, tiny_skia::Transform::identity(), None);
                            }
                            assert!(a.data() == b.data(), "AA integral post-clear");
                            cases += 1;
                        }
                    }
                }
            }
        }
    }
    for width in [8192u32, 8208] {
        let mut a = nonuniform(width, 8);
        let mut b = a.clone();
        let mut mask = tiny_skia::Mask::new(width, 8).unwrap();
        for (i, byte) in mask.data_mut().iter_mut().enumerate() { *byte = ((i * 73 + 31) % 256) as u8; }
        let path = tiny_skia::PathBuilder::from_rect(tiny_skia::Rect::from_xywh(-16.0, 0.0, width as f32 + 32.0, 8.0).unwrap());
        let mut paint = tiny_skia::Paint::default();
        paint.set_color(tiny_skia::Color::from_rgba(0.173, 0.371, 0.739, 0.37).unwrap());
        paint.anti_alias = true;
        a.as_mut().fill_path_clipped_omitting(&path, &paint, tiny_skia::FillRule::EvenOdd, tiny_skia::Transform::identity(), Some(&mask), &[], None);
        paint.anti_alias = false;
        b.as_mut().fill_path_clipped_omitting(&path, &paint, tiny_skia::FillRule::EvenOdd, tiny_skia::Transform::identity(), Some(&mask), &[], None);
        assert!(a.data() == b.data(), "integral tiling width={width}");
    }
    eprintln!("F0_INTEGRAL_RECT_PIPELINE cases={cases} before_and_after_clear_exact=true tiling_cases=2");
}

#[test]
fn f0_integral_rectangle_guard_and_original_quad_exact() {
    let mut eligible = 0;
    let mut fallback = 0;
    for scale in [1.0f32, 1.25, 1.5, 2.0] {
        for alpha in [0.0039, 0.37, 1.0] {
            for variant in 0..6 {
                for shadow in [false, true] {
                    let mut a = nonuniform(160, 120);
                    let mut b = a.clone();
                    let mut ma = tiny_skia::Mask::new(160, 120).unwrap();
                    let mut mb = ma.clone();
                    let mut ea = engine::Engine::new();
                    let mut eb = engine::Engine::new();
                    ea.begin_clip_frame(&mut ma);
                    eb.begin_clip_frame(&mut mb);
                    let clip = if variant == 2 { rect(0.0, 0.0, 160.0, 120.0) } else { rect(20.25, 15.75, 21.5, 20.25) };
                    ea.adjust_clip_mask(&mut ma, clip);
                    eb.adjust_clip_mask(&mut mb, clip);
                    let mut quad = renderer::Quad { bounds: rect(0.0, 0.0, 80.0, 60.0), ..Default::default() };
                    if variant == 1 { quad.bounds.x = 0.125; }
                    if variant == 3 { quad.border.radius = 4.25.into(); }
                    quad.border.width = 1.25;
                    quad.border.color = Color::from_rgba(0.13, 0.71, 0.37, 0.61);
                    if shadow { quad.shadow.color = Color::from_rgba(0.13, 0.21, 0.31, 0.37); quad.shadow.blur_radius = 2.5; }
                    let color = if variant == 4 {
                        Background::Gradient(core::Gradient::Linear(core::gradient::Linear::new(core::Radians(0.37)).add_stop(0.0, Color::from_rgba(0.17, 0.37, 0.73, alpha)).add_stop(1.0, Color::from_rgba(0.61, 0.29, 0.11, alpha))))
                    } else { Background::Color(Color::from_rgba(0.173, 0.371, 0.739, alpha)) };
                    let transform = if variant == 5 { Transformation::translate(0.25, 0.5) * Transformation::scale(scale) } else { Transformation::scale(scale) };
                    ea.draw_quad_reference(&quad, &color, transform, &mut a.as_mut(), &mut ma, clip);
                    eb.draw_quad(&quad, &color, transform, &mut b.as_mut(), &mut mb, clip);
                    assert!(a.data() == b.data(), "AA quad D2 scale={scale} alpha={alpha} variant={variant} shadow={shadow}");
                    if variant == 0 { assert_eq!(eb.integral_aa_fills, 1); eligible += 1; }
                    else { assert_eq!(eb.integral_aa_fills, 0); fallback += 1; }
                }
            }
        }
    }
    let path = tiny_skia::PathBuilder::from_rect(tiny_skia::Rect::from_xywh(0.0, 0.0, 80.0, 60.0).unwrap());
    assert!(engine::quad_fill_has_integral_edges(&path, tiny_skia::Transform::from_scale(1.25, 1.25)));
    assert!(engine::quad_fill_has_integral_edges(&path, tiny_skia::Transform::from_translate(3.0, 4.0)));
    for transform in [tiny_skia::Transform::from_translate(0.25, 0.0), tiny_skia::Transform::from_scale(-1.0, -1.0), tiny_skia::Transform::from_scale(1.0, 2.0), tiny_skia::Transform::from_row(1.0, 0.25, 0.0, 1.0, 0.0, 0.0), tiny_skia::Transform::from_scale(f32::NAN, f32::NAN)] {
        assert!(!engine::quad_fill_has_integral_edges(&path, transform));
    }
    eprintln!("F0_INTEGRAL_RECT_QUAD eligible={eligible} fallback={fallback} original_D2_rgba_equal=true guard_invalid_fallback=true");
}

#[test]
fn f0_opaque_mask_provenance_and_full_bytes() {
    let path = tiny_skia::PathBuilder::from_rect(tiny_skia::Rect::from_xywh(0.0, 0.0, 80.0, 60.0).unwrap());
    let clip = rect(8.25, 9.75, 39.5, 36.25);
    let mut e = engine::Engine::new();
    let mut m = tiny_skia::Mask::new(96, 64).unwrap();
    e.begin_clip_frame(&mut m);
    e.adjust_clip_mask(&mut m, clip);
    let ts = tiny_skia::Transform::identity();
    let mut paint = tiny_skia::Paint::default();
    paint.anti_alias = false;
    paint.set_color(tiny_skia::Color::from_rgba(0.5 / 255.0, 0.371, 0.739, 1.0).unwrap());
    let mut hq = paint.clone();
    hq.force_hq_pipeline = true;
    assert!(e.opaque_quad_path(&path, &hq, ts, &m, clip).is_none());
    let mut reference = nonuniform(96, 64);
    let mut fallback = reference.clone();
    reference.as_mut().fill_path(&path, &hq, tiny_skia::FillRule::EvenOdd, ts, Some(&m));
    if let Some(clipped) = e.opaque_quad_path(&path, &hq, ts, &m, clip) {
        fallback.as_mut().fill_path(&clipped, &hq, tiny_skia::FillRule::EvenOdd, ts, None);
    } else {
        fallback.as_mut().fill_path(&path, &hq, tiny_skia::FillRule::EvenOdd, ts, Some(&m));
    }
    assert!(reference.data() == fallback.data(), "forced HQ must retain masked original pipeline");
    assert!(e.opaque_quad_path(&path, &paint, ts, &m, clip).is_some());
    let original = m.data().to_vec();
    let alien = m.clone();
    assert!(e.opaque_quad_path(&path, &paint, ts, &alien, clip).is_none(), "same bytes different mask identity");
    assert!(e.opaque_quad_path(&path, &paint, ts, &m, rect(8.0, 9.0, 40.0, 37.0)).is_none(), "bounds mismatch");
    let inside = 20 * 96 + 20;
    for byte in [0, 137, 254] {
        m.data_mut()[inside] = byte;
        assert!(e.opaque_quad_path(&path, &paint, ts, &m, clip).is_none(), "interior hole/partial {byte}");
        m.data_mut().copy_from_slice(&original);
    }
    m.data_mut()[0] = 255;
    assert!(e.opaque_quad_path(&path, &paint, ts, &m, clip).is_none(), "nonzero exterior");
    m.data_mut().copy_from_slice(&original);
    e.begin_clip_frame(&mut m);
    m.data_mut().copy_from_slice(&original);
    assert!(e.opaque_quad_path(&path, &paint, ts, &m, clip).is_none(), "generation reset");
    let mut resized = tiny_skia::Mask::new(48, 32).unwrap();
    e.begin_clip_frame(&mut resized);
    e.adjust_clip_mask(&mut resized, clip);
    assert!(e.opaque_quad_path(&path, &paint, ts, &m, clip).is_none(), "dimensions/address changed");
    eprintln!("F0_OPAQUE_MASK_PROOF trusted=true alien_bounds_holes_partial_exterior_reset_resize_fallback=true");
}

#[test]
fn f0_opaque_rectangle_pipeline_and_colors() {
    fn compare(phase: usize, width: u32, count: usize, rgb: [f32; 3]) -> (usize, bool) {
        let mut a = nonuniform(96, 64);
        let mut b = a.clone();
        let mut e = engine::Engine::new();
        let mut mask = tiny_skia::Mask::new(96, 64).unwrap();
        let clip = rect(phase as f32 + 8.25, 9.75, 39.5, 36.25);
        e.begin_clip_frame(&mut mask);
        e.adjust_clip_mask(&mut mask, clip);
        let path = tiny_skia::PathBuilder::from_rect(tiny_skia::Rect::from_xywh(3.0, 5.0, width as f32, 41.0).unwrap());
        let ts = tiny_skia::Transform::identity();
        let mut paint = tiny_skia::Paint::default();
        paint.set_color(tiny_skia::Color::from_rgba(rgb[0], rgb[1], rgb[2], 1.0).unwrap());
        paint.anti_alias = false;
        let Some(clipped) = e.opaque_quad_path(&path, &paint, ts, &mask, clip) else { return (0, false); };
        let excluded: Vec<_> = (0..count).map(|i| tiny_skia::IntRect::from_xywh(19 + (i % 3) as i32, 15 + (i % 19) as i32, 23, 7).unwrap()).collect();
        a.as_mut().fill_path_clipped_omitting(&path, &paint, tiny_skia::FillRule::EvenOdd, ts, Some(&mask), &excluded, tiny_skia::IntRect::from_xywh(phase as i32 + 6, 7, 45, 43));
        b.as_mut().fill_path_clipped_omitting(&clipped, &paint, tiny_skia::FillRule::EvenOdd, ts, None, &excluded, None);
        let mut future_union = tiny_skia::Mask::new(96, 64).unwrap();
        for r in &excluded {
            let p = tiny_skia::PathBuilder::from_rect(tiny_skia::Rect::from_xywh(r.x() as f32, r.y() as f32, r.width() as f32, r.height() as f32).unwrap());
            future_union.fill_path(&p, tiny_skia::FillRule::Winding, false, ts);
        }
        let outside_equal = |a: &tiny_skia::Pixmap, b: &tiny_skia::Pixmap| a.data().chunks_exact(4).zip(b.data().chunks_exact(4)).enumerate().all(|(i, (x, y))| x == y || future_union.data()[i] == 255);
        assert!(outside_equal(&a, &b));
        let mut negative = b.clone();
        assert_eq!(future_union.data()[0], 0);
        negative.data_mut()[0] ^= 1;
        assert!(!outside_equal(&a, &negative), "outside-future oracle must reject deliberate pixel corruption");
        let mut differences = 0;
        for (i, (x, y)) in a.data().chunks_exact(4).zip(b.data().chunks_exact(4)).enumerate() {
            if x != y {
                differences += 1;
                let px = (i % 96) as i32;
                let py = (i / 96) as i32;
                assert!(future_union.data()[i] == 255, "opaque difference outside future clears phase={phase} width={width} count={count} RGB={rgb:?} pixel={px},{py}");
            }
        }
        if count == 0 || count == 33 { assert_eq!(differences, 0, "unpruned opaque rectangle must already be whole-buffer identical"); }
        let mut clear = tiny_skia::Paint::default();
        clear.set_color_rgba8(83, 37, 211, 91);
        clear.blend_mode = tiny_skia::BlendMode::Source;
        clear.anti_alias = false;
        for r in excluded {
            let p = tiny_skia::PathBuilder::from_rect(tiny_skia::Rect::from_xywh(r.x() as f32, r.y() as f32, r.width() as f32, r.height() as f32).unwrap());
            a.as_mut().fill_path(&p, &clear, tiny_skia::FillRule::Winding, ts, None);
            b.as_mut().fill_path(&p, &clear, tiny_skia::FillRule::Winding, ts, None);
        }
        assert!(a.data() == b.data(), "opaque final buffer phase={phase} width={width} count={count} RGB={rgb:?}");
        (differences, true)
    }
    let mut cases = 0;
    let mut omission_differences = 0;
    let mut empty_fallback = 0;
    for phase in 0..16 {
        for width in [1u32, 7, 8, 9, 15, 16, 17, 31, 32, 33] {
            for count in [0usize, 1, 2, 33] {
                for rgb in [[0.173, 0.371, 0.739], [0.0, 1.0, 0.5], [0.13, 0.71, 0.37], [0.499, 0.001, 0.999]] {
                    let (diff, rendered) = compare(phase, width, count, rgb);
                    omission_differences += diff;
                    empty_fallback += usize::from(!rendered);
                    cases += 1;
                }
            }
        }
    }
    let mut thresholds = 0;
    let mut hq_counterfactual = 0;
    for channel in 0..3 {
        for n in 0..255 {
            let middle = (n as f32 + 0.5) / 255.0;
            for value in [f32::from_bits(middle.to_bits() - 1), middle, f32::from_bits(middle.to_bits() + 1)] {
                let mut rgb = [0.173, 0.371, 0.739];
                rgb[channel] = value;
                let (diff, rendered) = compare(n % 16, 77, n % 4, rgb);
                assert!(rendered);
                omission_differences += diff;
                thresholds += 1;
                // Counterfactual only: the real Engine always creates default LP
                // paint, and its new branch explicitly rejects force_hq_pipeline.
                let mut old = nonuniform(33, 3);
                let mut new = old.clone();
                let mut mask = tiny_skia::Mask::new(33, 3).unwrap();
                mask.data_mut().fill(255);
                let p = tiny_skia::PathBuilder::from_rect(tiny_skia::Rect::from_xywh(0.0, 0.0, 33.0, 3.0).unwrap());
                let mut paint = tiny_skia::Paint::default();
                paint.force_hq_pipeline = true;
                paint.anti_alias = false;
                paint.set_color(tiny_skia::Color::from_rgba(rgb[0], rgb[1], rgb[2], 1.0).unwrap());
                old.as_mut().fill_path(&p, &paint, tiny_skia::FillRule::EvenOdd, tiny_skia::Transform::identity(), Some(&mask));
                new.as_mut().fill_path(&p, &paint, tiny_skia::FillRule::EvenOdd, tiny_skia::Transform::identity(), None);
                hq_counterfactual += usize::from(old.data() != new.data());
            }
        }
    }
    assert!(hq_counterfactual > 0, "threshold corpus must expose unsupported HQ generalization");
    for width in [8192u32, 8208] {
        let mut a = nonuniform(width, 8);
        let mut b = a.clone();
        let mut e = engine::Engine::new();
        let mut mask = tiny_skia::Mask::new(width, 8).unwrap();
        let clip = rect(9.25, 0.0, width as f32 - 20.5, 8.0);
        e.begin_clip_frame(&mut mask);
        e.adjust_clip_mask(&mut mask, clip);
        let path = tiny_skia::PathBuilder::from_rect(tiny_skia::Rect::from_xywh(0.0, 0.0, width as f32, 8.0).unwrap());
        let mut paint = tiny_skia::Paint::default();
        paint.anti_alias = false;
        paint.set_color(tiny_skia::Color::from_rgba(0.173, 0.371, 0.739, 1.0).unwrap());
        let clipped = e.opaque_quad_path(&path, &paint, tiny_skia::Transform::identity(), &mask, clip).unwrap();
        a.as_mut().fill_path_clipped_omitting(&path, &paint, tiny_skia::FillRule::EvenOdd, tiny_skia::Transform::identity(), Some(&mask), &[], None);
        b.as_mut().fill_path_clipped_omitting(&clipped, &paint, tiny_skia::FillRule::EvenOdd, tiny_skia::Transform::identity(), None, &[], None);
        assert!(a.data() == b.data(), "opaque tiling {width}");
    }
    eprintln!("F0_OPAQUE_RECT_PIPELINE cases={cases} color_thresholds={thresholds} empty_fallback={empty_fallback} preclear_authorized_pixel_differences={omission_differences} final_rgba_equal=true tiling_cases=2");
    eprintln!("F0_OPAQUE_HQ_COUNTERFACTUAL differences={hq_counterfactual} rejected_by_force_hq_guard=true real_engine_default_LP=true");
}

#[test]
fn f0_opaque_rectangle_real_quad_and_mutated_fallback() {
    let mut fast = 0;
    let mut fallback = 0;
    let mut inherited_d2_differences = 0;
    for scale in [1.0f32, 1.25, 1.5, 2.0] {
        for mutation in 0..5 {
            for alpha in [0.37, 1.0] {
                let mut a = nonuniform(160, 120);
                let mut b = a.clone();
                let mut prior = a.clone();
                let mut mask = tiny_skia::Mask::new(160, 120).unwrap();
                let mut actual = engine::Engine::new();
                let mut original = engine::Engine::new();
                let mut original_d13 = engine::Engine::new();
                let clip = rect(20.25, 15.75, 21.5, 20.25);
                actual.begin_clip_frame(&mut mask);
                actual.adjust_clip_mask(&mut mask, clip);
                if mutation == 1 { mask.data_mut()[20 * 160 + 25] = 137; }
                if mutation == 2 { mask.data_mut()[20 * 160 + 25] = 0; }
                if mutation == 3 { mask.data_mut()[0] = 255; }
                let mask = if mutation == 4 { mask.clone() } else { mask };
                let mut reference_mask = mask.clone();
                let mut prior_mask = mask.clone();
                let mut actual_mask = mask;
                let mut q = renderer::Quad { bounds: rect(0.0, 0.0, 80.0, 60.0), ..Default::default() };
                q.border.width = 1.25;
                q.border.color = Color::from_rgba(0.13, 0.71, 0.37, 0.61);
                q.shadow.color = Color::from_rgba(0.13, 0.21, 0.31, 0.37);
                q.shadow.blur_radius = 2.5;
                let color = Background::Color(Color::from_rgba(0.173, 0.371, 0.739, alpha));
                original.draw_quad_reference(&q, &color, Transformation::scale(scale), &mut a.as_mut(), &mut reference_mask, clip);
                actual.draw_quad(&q, &color, Transformation::scale(scale), &mut b.as_mut(), &mut actual_mask, clip);
                original_d13.draw_quad_d13_reference(&q, &color, Transformation::scale(scale), &mut prior.as_mut(), &mut prior_mask, clip);
                assert!(prior.data() == b.data(), "opaque D13 fallback scale={scale} mutation={mutation} alpha={alpha}");
                if mutation == 0 {
                    assert!(a.data() == b.data(), "opaque valid generated mask D2 scale={scale} alpha={alpha}");
                } else { inherited_d2_differences += usize::from(a.data() != prior.data()); }
                let expected = usize::from(mutation == 0 && alpha == 1.0);
                assert_eq!(actual.opaque_rect_fills, expected);
                fast += expected;
                fallback += usize::from(expected == 0);
            }
        }
    }
    eprintln!("F0_OPAQUE_RECT_QUAD fast={fast} fallback={fallback} original_D2_rgba_equal=true mutations_fallback=true inherited_D2_adversarial_different_cases={inherited_d2_differences}");
}

#[test]
fn f0_opaque_inherited_exterior_mask_negative() {
    let mut d2 = engine::Engine::new();
    let mut d13 = engine::Engine::new();
    let mut d14 = engine::Engine::new();
    let mut mask = tiny_skia::Mask::new(160, 120).unwrap();
    let clip = rect(20.25, 15.75, 21.5, 20.25);
    d14.begin_clip_frame(&mut mask);
    d14.adjust_clip_mask(&mut mask, clip);
    mask.data_mut()[0] = 255;
    let mut ma = mask.clone();
    let mut mb = mask.clone();
    let mut mc = mask;
    let mut a = nonuniform(160, 120);
    let mut b = a.clone();
    let mut c = a.clone();
    let q = renderer::Quad { bounds: rect(0.0, 0.0, 80.0, 60.0), ..Default::default() };
    let color = Background::Color(Color::from_rgba(0.173, 0.371, 0.739, 0.37));
    d2.draw_quad_reference(&q, &color, Transformation::IDENTITY, &mut a.as_mut(), &mut ma, clip);
    d13.draw_quad_d13_reference(&q, &color, Transformation::IDENTITY, &mut b.as_mut(), &mut mb, clip);
    d14.draw_quad(&q, &color, Transformation::IDENTITY, &mut c.as_mut(), &mut mc, clip);
    let difference = a.data().chunks_exact(4).zip(b.data().chunks_exact(4)).filter(|(x,y)| x != y).count();
    assert_eq!(difference, 1);
    assert!(a.data()[..4] != b.data()[..4]);
    assert!(b.data() == c.data());
    assert_eq!(d14.opaque_rect_fills, 0);
    eprintln!("F0_D13_D2_INHERITED_NEGATIVE diff_pixels={difference} extra_exterior_mask_pixel=true alpha=0.37 D14_fallback_equal_D13=true opaque_branch_count=0");
}
