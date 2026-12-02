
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
