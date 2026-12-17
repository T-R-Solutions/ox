"""Instrument a new nominal D12P copy; preserve the acceptance candidate."""

import difflib
import hashlib
import json
from pathlib import Path

OUT = Path(__file__).resolve().parent
BASE = Path("/tmp/ox-f0-r5-candidate-D12P")
ROOT = Path("/tmp/ox-f0-r5-diagnostic-B")


def sha(b):
    return hashlib.sha256(b).hexdigest()


def save(name, value):
    (OUT / name).write_text(json.dumps(value, indent=2) + "\n")


def replace(text, before, after, count=1):
    if not (text.count(before) == count):
        raise AssertionError((before, text.count(before), count))
    return text.replace(before, after)


def main():
    pre = json.loads((OUT / "pre-build-inputs.json").read_text())
    if not (len(pre) == 389):
        raise AssertionError
    for name, h in pre.items():
        p = Path(name)
        if not (p.is_relative_to(BASE) and all(not q.is_symlink() for q in [p, *p.parents])):
            raise AssertionError
        if not (sha(p.read_bytes()) == h):
            raise AssertionError
    ROOT.mkdir(exist_ok=False)
    copied = {}
    for name, h in pre.items():
        src = Path(name)
        b = src.read_bytes()
        if not (sha(b) == h):
            raise AssertionError
        dst = ROOT / src.relative_to(BASE)
        dst.parent.mkdir(parents=True, exist_ok=True)
        dst.write_bytes(b)
        if not (sha(src.read_bytes()) == sha(dst.read_bytes()) == h):
            raise AssertionError
        copied[str(dst)] = h
    save("diagnostic-source-copy.json", copied)
    rel = "iced_tiny_skia-0.14.0/src/lib.rs"
    path = ROOT / rel
    before = path.read_text()
    s = replace(before, "mod engine;", "mod diagnostic;\nmod engine;")
    head, tail = s.split("    #[cfg(test)]\n    fn draw_grouped(", 1)
    head = replace(
        head,
        "        self.layers.flush();\n        self.engine.begin_clip_frame",
        "        let ox_support = std::time::Instant::now();\n        self.layers.flush();\n        self.engine.begin_clip_frame",
    )
    head = replace(
        head,
        "        for (index, &damage_bounds)",
        "        diagnostic::record(5, ox_support);\n        for (index, &damage_bounds)",
    )
    head = replace(
        head,
        "            pixels.fill_path(",
        "            let ox_background = std::time::Instant::now();\n            pixels.fill_path(",
    )
    head = replace(
        head,
        "            for layer in self.layers.iter()",
        "            diagnostic::record(6, ox_background);\n            for layer in self.layers.iter()",
    )
    for condition, stage in [("quads", 7), ("primitives", 8), ("images", 9), ("text", 10)]:
        head = replace(
            head,
            f"                if !layer.{condition}.is_empty() {{",
            f"                if !layer.{condition}.is_empty() {{\n                    let ox_group_{condition} = std::time::Instant::now();",
        )
        # Each branch has exactly one finish and no later nested finish.
        start = head.index(f"                if !layer.{condition}.is_empty() {{")
        end = head.index("                    render_span.finish();", start)
        head = (
            head[:end]
            + f"                    diagnostic::record({stage}, ox_group_{condition});\n"
            + head[end:]
        )
    head = replace(
        head,
        "        self.engine.trim();",
        "        let ox_trim = std::time::Instant::now();\n        self.engine.trim();\n        diagnostic::record(23, ox_trim);",
    )
    path.write_text(head + "    #[cfg(test)]\n    fn draw_grouped(" + tail)
    rel = "iced_tiny_skia-0.14.0/src/engine.rs"
    path = ROOT / rel
    s = path.read_text()
    s = replace(
        s,
        "        mask.clear();\n        self.clip_state",
        "        let ox_begin = std::time::Instant::now();\n        mask.clear();\n        self.clip_state",
    )
    s = replace(
        s,
        "        self.clip_state = ClipState::default();",
        "        self.clip_state = ClipState::default();\n        crate::diagnostic::record(13, ox_begin);",
    )
    s = replace(
        s,
        "        self.clip_state.adjust(mask, bounds);",
        "        let ox_adjust = std::time::Instant::now();\n        self.clip_state.adjust(mask, bounds);\n        crate::diagnostic::record(12, ox_adjust);",
    )
    s = replace(
        s,
        "        self.future_output_exclusions = clears",
        "        let ox_future = std::time::Instant::now();\n        self.future_output_exclusions = clears",
    )
    s = replace(
        s,
        "        self.future_clears = clears;",
        "        self.future_clears = clears;\n        crate::diagnostic::record(22, ox_future);",
    )
    prefix, body = s.split("    pub fn draw_quad(", 1)
    body, suffix = body.split("    #[cfg(test)]\n    pub(crate) fn draw_quad_reference(", 1)
    body = replace(
        body,
        "        let physical_bounds =",
        "        let ox_setup = std::time::Instant::now();\n        let physical_bounds =",
    )
    body = replace(
        body,
        "        let shadow = quad.shadow;",
        "        crate::diagnostic::record(14, ox_setup);\n        let ox_shadow = std::time::Instant::now();\n        let shadow = quad.shadow;",
    )
    body = replace(
        body,
        "        let paint = tiny_skia::Paint {",
        "        crate::diagnostic::record(15, ox_shadow);\n        let ox_paint = std::time::Instant::now();\n        let paint = tiny_skia::Paint {",
    )
    body = replace(
        body,
        "        // Preserve path/paint validation",
        "        crate::diagnostic::record(16, ox_paint);\n        let ox_class = usize::from(matches!(background, Background::Color(_)))\n            | (usize::from(fill_border_radius.into_iter().all(|r| r == 0.0)) << 1)\n            | (usize::from([physical_bounds.x, physical_bounds.y, physical_bounds.x + physical_bounds.width, physical_bounds.y + physical_bounds.height].into_iter().all(|v| v.is_finite() && v.fract() == 0.0)) << 2)\n            | (usize::from(clip_mask.is_some()) << 3);\n        let ox_discard = std::time::Instant::now();\n        // Preserve path/paint validation",
    )
    body = replace(
        body,
        "        #[cfg(test)]\n        if discarded {",
        "        crate::diagnostic::record(17, ox_discard);\n        crate::diagnostic::attempt(ox_class, discarded);\n        #[cfg(test)]\n        if discarded {",
    )
    body = replace(
        body,
        "            let output_clip = clip_mask",
        "            let ox_output = std::time::Instant::now();\n            let output_clip = clip_mask",
    )
    body = replace(
        body,
        "            pixels.fill_path_clipped_omitting(",
        "            crate::diagnostic::record(18, ox_output);\n            let ox_fill = std::time::Instant::now();\n            pixels.fill_path_clipped_omitting(",
    )
    body = replace(
        body,
        "                output_clip,\n            );",
        "                output_clip,\n            );\n            crate::diagnostic::fill(ox_class, ox_fill);",
    )
    body = replace(
        body,
        "        if border_width > 0.0 {",
        "        let ox_border = std::time::Instant::now();\n        if border_width > 0.0 {",
    )
    end = body.rfind("    }\n\n")
    if not (end > 0):
        raise AssertionError
    body = body[:end] + "        crate::diagnostic::record(20, ox_border);\n" + body[end:]
    path.write_text(
        prefix
        + "    pub fn draw_quad("
        + body
        + "    #[cfg(test)]\n    pub(crate) fn draw_quad_reference("
        + suffix
    )
    rel = "iced_tiny_skia-0.14.0/src/window/compositor.rs"
    path = ROOT / rel
    s = path.read_text()
    prefix, body = s.split("pub fn present(\n", 1)
    body, suffix = body.split("pub fn screenshot(\n", 1)
    body = replace(
        body,
        "    let physical_size = viewport.physical_size();",
        "    crate::diagnostic::reset();\n    let ox_total = std::time::Instant::now();\n    let ox_buffer = std::time::Instant::now();\n    let physical_size = viewport.physical_size();",
    )
    body = replace(
        body,
        "    let last_layers = {",
        "    crate::diagnostic::record(0, ox_buffer);\n    let ox_damage = std::time::Instant::now();\n    let last_layers = {",
    )
    body = replace(
        body,
        "        renderer.draw(",
        "        crate::diagnostic::record(1, ox_damage);\n        let ox_draw = std::time::Instant::now();\n        renderer.draw(",
    )
    body = replace(
        body,
        "            background_color,\n        );",
        "            background_color,\n        );\n        crate::diagnostic::record(2, ox_draw);",
    )
    body = replace(
        body,
        "        if let Some(last_layers) = last_layers {\n            surface.layer_stack.push_front(last_layers.clone());\n        }",
        "        if let Some(last_layers) = last_layers {\n            surface.layer_stack.push_front(last_layers.clone());\n        }\n        crate::diagnostic::record(1, ox_damage);",
    )
    body = replace(
        body,
        "    on_pre_present();\n    buffer.present().map_err(|_| compositor::SurfaceError::Lost)",
        "    let ox_pre = std::time::Instant::now();\n    on_pre_present();\n    crate::diagnostic::record(3, ox_pre);\n    let ox_present = std::time::Instant::now();\n    let result = buffer.present().map_err(|_| compositor::SurfaceError::Lost);\n    crate::diagnostic::record(4, ox_present);\n    crate::diagnostic::finish(ox_total, physical_size.width, physical_size.height, result.is_ok());\n    result",
    )
    path.write_text(prefix + "pub fn present(\n" + body + "pub fn screenshot(\n" + suffix)
    diag = ROOT / "iced_tiny_skia-0.14.0/src/diagnostic.rs"
    diag.write_text("""//! Diagnostic-only wall-clock stage aggregation; never acceptance instrumentation.
use std::cell::RefCell;
use std::time::Instant;

#[derive(Default)]
struct Frame {
    sequence: u64,
    ns: [u64; 24],
    calls: [u64; 24],
    attempts: [u64; 16],
    skipped: [u64; 16],
    fills: [u64; 16],
    fill_ns: [u64; 16],
}
thread_local! { static FRAME: RefCell<Frame> = RefCell::new(Frame::default()); }
pub(crate) fn reset() {
    FRAME.with_borrow_mut(|f| { let sequence = f.sequence + 1; *f = Frame { sequence, ..Frame::default() }; });
}
pub(crate) fn record(stage: usize, start: Instant) {
    let elapsed = start.elapsed().as_nanos() as u64;
    FRAME.with_borrow_mut(|f| { f.ns[stage] += elapsed; f.calls[stage] += 1; });
}
pub(crate) fn attempt(class: usize, skipped: bool) {
    FRAME.with_borrow_mut(|f| { f.attempts[class] += 1; f.skipped[class] += u64::from(skipped); });
}
pub(crate) fn fill(class: usize, start: Instant) {
    let elapsed = start.elapsed().as_nanos() as u64;
    FRAME.with_borrow_mut(|f| { f.fills[class] += 1; f.fill_ns[class] += elapsed; f.ns[19] += elapsed; f.calls[19] += 1; });
}
pub(crate) fn finish(start: Instant, width: u32, height: u32, success: bool) {
    let total_ns = start.elapsed().as_nanos();
    if std::env::var_os("OX_F0_MEASURE").as_deref() != Some(std::ffi::OsStr::new("1")) { return; }
    let unix_ns = std::time::SystemTime::now().duration_since(std::time::UNIX_EPOCH).unwrap_or_default().as_nanos();
    FRAME.with_borrow(|f| eprintln!("OX_F0_DIAGNOSTIC_B pid={} sequence={} unix_ns={} total_ns={} width={} height={} success={} stage_ns={:?} stage_calls={:?} class_attempts={:?} class_skipped={:?} class_fills={:?} class_fill_ns={:?}", std::process::id(), f.sequence, unix_ns, total_ns, width, height, success, f.ns, f.calls, f.attempts, f.skipped, f.fills, f.fill_ns));
}
""")
    changed = []
    for name, h in copied.items():
        p = Path(name)
        if sha(p.read_bytes()) != h:
            rel = p.relative_to(ROOT)
            original = (BASE / rel).read_text()
            (OUT / ("diagnostic-" + str(rel).replace("/", "_") + ".diff")).write_text(
                "".join(
                    difflib.unified_diff(
                        original.splitlines(True),
                        p.read_text().splitlines(True),
                        fromfile="D12P/" + str(rel),
                        tofile="diagnostic-B/" + str(rel),
                    )
                )
            )
            changed.append(str(rel))
    manifest = {name: sha(Path(name).read_bytes()) for name in copied}
    manifest[str(diag)] = sha(diag.read_bytes())
    save("diagnostic-pre-build-inputs.json", manifest)
    save(
        "diagnostic-plan.json",
        {
            "base": str(BASE),
            "root": str(ROOT),
            "changed": changed,
            "added": str(diag),
            "target": str(BASE / "target"),
            "profile": "same D12P experimental dev, renderer opt3",
            "stages": [
                "buffer_acquire",
                "damage_and_state",
                "renderer_draw_total",
                "on_pre_present",
                "buffer_present",
                "clear_support_preparation",
                "background_clear",
                "quad_group_total",
                "primitives_total",
                "images_total",
                "text_total",
                "unused11",
                "adjust_clip_mask",
                "begin_clip_frame",
                "quad_setup_and_path",
                "quad_shadow",
                "quad_paint",
                "quad_discard",
                "quad_output_support",
                "quad_fill_path",
                "quad_border",
                "unused21",
                "set_future_clears",
                "trim",
            ],
            "class_bits": {
                "1": "Background::Color",
                "2": "all normalized fill radii zero",
                "4": "four physical bounds edges finite and integral",
                "8": "clip mask Some",
            },
            "units": "integer nanoseconds from Instant wall-clock; fixed arrays reset for every compositor present, one extra log per frame only with OX_F0_MEASURE=1",
            "interpretation": "Top compositor stages0..4 are disjoint. Renderer/group/engine stages nest: never sum parent and child. Fill classes partition actual non-discarded fills; attempts-skipped==fills. Subspans include timer/aggregation overhead and are not CPU-exclusive. Diagnostic stdout/stderr work perturbs frame and is not acceptance evidence.",
            "hypotheses": "Separate software fill time, conservative-mask/discard support, background, text/images, damage and present costs. Classify fills before deciding whether integral solid zero-radius quads warrant an AA intervention. No algorithm change is implemented.",
        },
    )
    if not (all((sha(Path(name).read_bytes()) == h for name, h in pre.items()))):
        raise AssertionError
    print("Diagnostic B prepared", len(manifest), "inputs", changed)


if __name__ == "__main__":
    main()
