use super::*;

fn rect(x: f32, y: f32, width: f32, height: f32) -> Rectangle {
    Rectangle {
        x,
        y,
        width,
        height,
    }
}

#[test]
fn f0_mask_sequences_entire_buffer() {
    let cases = [
        rect(0.0, 0.0, 64.0, 48.0),
        rect(0.0, 0.0, 64.0, 48.0),
        rect(12.25, 15.75, 0.5, 0.25),
        rect(60.5, 42.25, 9.0, 9.0),
        rect(-8.75, -6.5, 12.25, 9.25),
        rect(-100.0, -100.0, 8.0, 8.0),
        rect(66.5, 55.0, 10.0, 10.0),
        rect(0.5, 0.5, 63.0, 47.0),
        rect(0.0, 0.0, 0.0, 0.0),
        rect(63.5, 47.5, 1.0, 1.0),
        rect(-0.25, -0.25, 65.0, 49.0),
        rect(20.0, 20.0, 1.0, 1.0),
    ];
    let mut engine = Engine::new();
    for (width, height) in [(64, 48), (11, 9), (121, 67), (64, 48)] {
        let mut actual = tiny_skia::Mask::new(width, height).unwrap();
        actual.data_mut().fill(137); // Caller may reuse an unrelated previous frame.
        engine.begin_clip_frame(&mut actual);
        let mut expected = tiny_skia::Mask::new(width, height).unwrap();
        for _ in 0..3 {
            for bounds in cases {
                engine.adjust_clip_mask(&mut actual, bounds);
                expected.clear();
                if tiny_skia::Rect::from_xywh(bounds.x, bounds.y, bounds.width, bounds.height)
                    .is_some()
                {
                    engine::adjust_clip_mask(&mut expected, bounds);
                }
                assert_eq!(
                    actual.data(),
                    expected.data(),
                    "{width}x{height} {bounds:?}"
                );
            }
        }
    }
}

#[test]
fn f0_mask_cost_same_workload() {
    let mut original = tiny_skia::Mask::new(1800, 1400).unwrap();
    let mut actual = tiny_skia::Mask::new(1800, 1400).unwrap();
    let bounds = [
        rect(1.25, 1.5, 100.5, 40.25),
        rect(1.25, 1.5, 100.5, 40.25),
        rect(700.5, 600.25, 45.75, 50.5),
    ];
    let start = std::time::Instant::now();
    for n in 0..600 {
        engine::adjust_clip_mask(&mut original, bounds[n % 3]);
    }
    let old = start.elapsed();
    let mut engine = Engine::new();
    let start = std::time::Instant::now();
    engine.begin_clip_frame(&mut actual);
    for n in 0..600 {
        engine.adjust_clip_mask(&mut actual, bounds[n % 3]);
    }
    let new = start.elapsed();
    assert_eq!(actual.data(), original.data());
    eprintln!(
        "F0_MASK_COST width=1800 height=1400 adjustments=600 original_ns={} candidate_ns={}",
        old.as_nanos(),
        new.as_nanos()
    );
}
