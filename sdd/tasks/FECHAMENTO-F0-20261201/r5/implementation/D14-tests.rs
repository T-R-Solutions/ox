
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
