//! Diagnostic-only wall-clock stage aggregation; never acceptance instrumentation.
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
