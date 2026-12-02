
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
