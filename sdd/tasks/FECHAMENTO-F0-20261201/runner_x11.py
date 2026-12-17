#!/usr/bin/env python3
"""Clone-only X11 collector; compositor and scheduling belong to the caller."""

import difflib
import hashlib
import json
import math
import os
import re
import shutil
import signal
import struct
import subprocess
import sys
import tempfile
import time
import zlib
from itertools import pairwise
from pathlib import Path

TASK = Path(__file__).resolve().parent
ROOT = TASK.parents[2]
CLIENT = TASK / "client"

RUST = r"""

// F0 collection exists only in the isolated instrumentation clone.
fn f0_client_stderr() -> Result<std::process::Stdio> {
    Ok(match std::env::var_os("OX_F0_X11_CLIENT_LOG") {
        Some(path) => std::process::Stdio::from(std::fs::File::create(path)?),
        None => std::process::Stdio::inherit(),
    })
}

fn f0_unix_ns() -> Result<u128> {
    Ok(std::time::SystemTime::now()
        .duration_since(std::time::UNIX_EPOCH)?
        .as_nanos())
}

fn f0_process_ticks(pid: u32) -> Result<u64> {
    let raw = std::fs::read_to_string(format!("/proc/{pid}/stat"))?;
    let (_, fields) = raw.rsplit_once(')').ok_or("missing process comm")?;
    let fields: Vec<_> = fields.split_whitespace().collect();
    let user = fields.get(11).ok_or("missing utime")?.parse::<u64>()?;
    let system = fields.get(12).ok_or("missing stime")?.parse::<u64>()?;
    Ok(user.checked_add(system).ok_or("process ticks overflow")?)
}

struct F0RssSampler {
    stop: std::sync::Arc<std::sync::atomic::AtomicBool>,
    worker: Option<thread::JoinHandle<std::io::Result<()>>>,
}

impl F0RssSampler {
    fn start(pid: u32) -> Self {
        use std::sync::{Arc, atomic::{AtomicBool, Ordering}};
        let stop = Arc::new(AtomicBool::new(false));
        let flag = Arc::clone(&stop);
        let worker = thread::spawn(move || {
            while !flag.load(Ordering::Relaxed) {
                let status = match std::fs::read_to_string(format!("/proc/{pid}/status")) {
                    Ok(status) => status,
                    Err(error) if error.kind() == std::io::ErrorKind::NotFound => {
                        eprintln!("OX_F0_X11_RSS_END pid={pid} reason=process-exit");
                        return Ok(());
                    }
                    Err(error) => return Err(error),
                };
                let rss = status.lines().find(|line| line.starts_with("VmRSS:"))
                    .and_then(|line| line.split_whitespace().nth(1))
                    .ok_or_else(|| std::io::Error::other("missing VmRSS"))?
                    .parse::<u64>().map_err(std::io::Error::other)?;
                let stamp = std::time::SystemTime::now()
                    .duration_since(std::time::UNIX_EPOCH).map_err(std::io::Error::other)?
                    .as_nanos();
                eprintln!("OX_F0_X11_RSS pid={pid} unix_ns={stamp} rss_kib={rss}");
                thread::sleep(Duration::from_millis(50));
            }
            Ok(())
        });
        Self { stop, worker: Some(worker) }
    }

    fn finish(&mut self) -> Result {
        self.stop.store(true, std::sync::atomic::Ordering::Relaxed);
        if let Some(worker) = self.worker.take() {
            worker.join().map_err(|_| std::io::Error::other("RSS sampler panicked"))??;
        }
        Ok(())
    }
}

impl Drop for F0RssSampler {
    fn drop(&mut self) {
        if let Err(error) = self.finish() {
            eprintln!("OX_F0_X11_RSS_ERROR error={error}");
        }
    }
}

#[test]
#[ignore = "clone-only measurement; caller provides dedicated private X11 and exclusive host scheduling"]
fn f0_x11_measurement_cell() -> Result {
    use x11rb::protocol::xtest::ConnectionExt as _;
    let scale: f32 = std::env::var("WINIT_X11_SCALE_FACTOR")?.parse()?;
    let logical_width: u16 = std::env::var("OX_F0_WIDTH")?.parse()?;
    let logical_height: u16 = std::env::var("OX_F0_HEIGHT")?.parse()?;
    let expected_width = scaled_dimension(logical_width, scale)?;
    let expected_height = scaled_dimension(logical_height, scale)?;
    let clock = Command::new("getconf").arg("CLK_TCK").output()?;
    if !clock.status.success() {
        return Err("getconf CLK_TCK failed".into());
    }
    let ticks_per_second: f64 = std::str::from_utf8(&clock.stdout)?.trim().parse()?;
    if !ticks_per_second.is_finite() || ticks_per_second <= 0.0 {
        return Err("invalid CLK_TCK".into());
    }
    let binary = std::path::PathBuf::from(std::env::var("OX_F0_BINARY")?);
    let (mut app, conn, window) = launch_binary(&binary)?;
    let pid = app.0.id();
    let mut sampler = F0RssSampler::start(pid);
    open_fixture_project(&app, &conn, window)?;
    wait_until(|| {
        let size = conn.get_geometry(window)?.reply()?;
        Ok(size.width == expected_width && size.height == expected_height)
    })?;
    let geometry = conn.get_geometry(window)?.reply()?;
    assert_eq!(geometry.width, expected_width);
    assert_eq!(geometry.height, expected_height);
    let root_geometry = conn.get_geometry(geometry.root)?.reply()?;
    eprintln!(
        "OX_F0_X11_CELL pid={pid} window={window} logical_width={logical_width} logical_height={logical_height} scale={scale} physical_width={} physical_height={} root_width={} root_height={} poll_ms=2 rss_period_ms=50 clock_ticks_per_second={ticks_per_second}",
        geometry.width, geometry.height, root_geometry.width, root_geometry.height
    );
    // Arm and settle the actual sidebar toggle before timing. The oracle ROI
    // spans lateral and central content, excluding the button, chrome and hints.
    let local_x = i16::try_from(scaled_dimension(28, scale)?)?;
    let local_y = i16::try_from(scaled_dimension(24, scale)?)?;
    let target = conn.translate_coordinates(window, geometry.root, local_x, local_y)?.reply()?;
    conn.xtest_fake_input(MOTION_NOTIFY_EVENT, 0, 0, geometry.root, target.dst_x, target.dst_y, 0)?.check()?;
    conn.flush()?;
    wait_until(|| {
        let pointer = conn.query_pointer(window)?.reply()?;
        Ok(pointer.win_x == local_x && pointer.win_y == local_y)
    })?;
    let roi_top = scaled_dimension(160, scale)?;
    let roi_bottom = geometry.height.checked_sub(scaled_dimension(80, scale)?).ok_or("ROI bottom")?;
    let roi_height = roi_bottom.checked_sub(roi_top).ok_or("ROI height")?;
    let content_pixels = || -> Result<Vec<u8>> {
        Ok(conn.get_image(ImageFormat::Z_PIXMAP, window, 0, i16::try_from(roi_top)?,
            geometry.width, roi_height, u32::MAX)?.reply()?.data)
    };
    let small_roi = std::env::var_os("OX_F0_SMALL_ROI").as_deref()
        == Some(std::ffi::OsStr::new("1"));
    let small_x = scaled_dimension(100, scale)?;
    let small_y = scaled_dimension(200, scale)?;
    let small_width = scaled_dimension(16, scale)?;
    let small_height = scaled_dimension(16, scale)?;
    assert!(u32::from(small_x) + u32::from(small_width) <= u32::from(geometry.width));
    assert!(u32::from(small_y) + u32::from(small_height) <= u32::from(geometry.height));
    let timed_pixels = || -> Result<Vec<u8>> {
        if small_roi {
            Ok(conn.get_image(ImageFormat::Z_PIXMAP, window,
                i16::try_from(small_x)?, i16::try_from(small_y)?, small_width, small_height,
                u32::MAX)?.reply()?.data)
        } else {
            content_pixels()
        }
    };
    thread::sleep(Duration::from_millis(300));
    let pointer = conn.query_pointer(window)?.reply()?;
    eprintln!(
        "OX_F0_X11_INPUT input=xtest_mouse_sidebar_toggle target_x={local_x} target_y={local_y} actual_x={} actual_y={} root_x={} root_y={} roi_top={roi_top} roi_bottom={roi_bottom} small_roi={small_roi} small_x={small_x} small_y={small_y} small_width={small_width} small_height={small_height}",
        pointer.win_x, pointer.win_y, target.dst_x, target.dst_y
    );
    let baseline = capture(&conn, window, "f0-x11-baseline")?;
    for sample in 0..23 {
        let pointer = conn.query_pointer(window)?.reply()?;
        assert!(pointer.win_x == local_x && pointer.win_y == local_y, "sidebar target moved before sample");
        let before_stable = content_pixels()?;
        let before = if small_roi { timed_pixels()? } else { before_stable.clone() };
        let action_unix_ns = f0_unix_ns()?;
        let started = Instant::now();
        conn.xtest_fake_input(BUTTON_PRESS_EVENT, 1, 0, x11rb::NONE, 0, 0, 0)?.check()?;
        let released = conn.xtest_fake_input(BUTTON_RELEASE_EVENT, 1, 0, x11rb::NONE, 0, 0, 0)?.check();
        conn.flush()?;
        released?;
        loop {
            if timed_pixels()? != before {
                break;
            }
            if started.elapsed() > Duration::from_secs(2) {
                return Err("sidebar click produced no observed content ROI change".into());
            }
            thread::sleep(Duration::from_millis(2));
        }
        let elapsed_ms = started.elapsed().as_secs_f64() * 1000.0;
        let changed_unix_ns = f0_unix_ns()?;
        let phase = if sample < 3 { "warmup" } else { "measured" };
        eprintln!(
            "OX_F0_X11_RESPONSE pid={pid} sample={sample} phase={phase} input=xtest_mouse_sidebar_toggle elapsed_ms={elapsed_ms:.6} action_unix_ns={action_unix_ns} changed_unix_ns={changed_unix_ns} poll_ms=2"
        );
        thread::sleep(Duration::from_millis(120));
        assert!(content_pixels()? != before_stable, "sidebar content change must remain after settling");
    }
    let final_pixels = capture(&conn, window, "f0-x11-final")?;
    assert!(baseline != final_pixels, "23 actual sidebar toggles must change the final rendering");
    // Three separate idle windows after the measured input corpus has settled.
    thread::sleep(Duration::from_millis(500));
    for sample in 0..3 {
        let start_unix_ns = f0_unix_ns()?;
        let before_ticks = f0_process_ticks(pid)?;
        let started = Instant::now();
        thread::sleep(Duration::from_secs(10));
        let after_ticks = f0_process_ticks(pid)?;
        let wall_seconds = started.elapsed().as_secs_f64();
        let end_unix_ns = f0_unix_ns()?;
        let delta = after_ticks.checked_sub(before_ticks).ok_or("process CPU tick counter decreased")?;
        #[expect(clippy::cast_precision_loss, reason = "CPU ticks are measured bounded counters, converted for the ratio")]
        let cpu_percent_one_core = (delta as f64 / ticks_per_second) / wall_seconds * 100.0;
        eprintln!(
            "OX_F0_X11_CPU pid={pid} sample={sample} start_unix_ns={start_unix_ns} end_unix_ns={end_unix_ns} before_ticks={before_ticks} after_ticks={after_ticks} wall_seconds={wall_seconds:.9} clock_ticks_per_second={ticks_per_second} cpu_percent_one_core={cpu_percent_one_core:.6}"
        );
    }
    assert_eq!(std::fs::read(app.1.join("sentinel"))?, b"user content");
    sampler.finish()?;
    capture_scrolled_details(&conn, window, "f0-x11-cell-details")?;
    native_close(&conn, window)?;
    successful_exit(&mut app)?;
    Ok(())
}
"""

VISUAL_RUST = r"""

#[test]
#[ignore = "clone-only standalone visual evidence in caller-owned private X11"]
fn f0_x11_visual_cell() -> Result {
    use x11rb::protocol::xtest::ConnectionExt as _;
    let scale: f32 = std::env::var("WINIT_X11_SCALE_FACTOR")?.parse()?;
    let width: u16 = std::env::var("OX_F0_WIDTH")?.parse()?;
    let height: u16 = std::env::var("OX_F0_HEIGHT")?.parse()?;
    let binary = std::path::PathBuf::from(std::env::var("OX_F0_BINARY")?);
    let (mut app, conn, window) = launch_binary(&binary)?;
    open_fixture_project(&app, &conn, window)?;
    let expected_width = scaled_dimension(width, scale)?;
    let expected_height = scaled_dimension(height, scale)?;
    wait_until(|| {
        let geometry = conn.get_geometry(window)?.reply()?;
        Ok(geometry.width == expected_width && geometry.height == expected_height)
    })?;
    let geometry = conn.get_geometry(window)?.reply()?;
    let root = conn.get_geometry(geometry.root)?.reply()?;
    conn.xtest_fake_input(MOTION_NOTIFY_EVENT, 0, 0, geometry.root,
        i16::try_from(root.width - 2)?, i16::try_from(root.height - 2)?, 0)?.check()?;
    conn.flush()?;
    thread::sleep(Duration::from_millis(200));
    let mut before = scroll_to_observed_top(&conn, window)?;
    capture(&conn, window, "visual-initial-top")?;
    eprintln!("OX_F0_X11_VISUAL_CELL pid={} logical_width={width} logical_height={height} scale={scale} physical_width={} physical_height={}", app.0.id(), geometry.width, geometry.height);
    let mut observed_movement = false;
    for page in 1..=3 {
        key(&conn, 0xff56)?;
        thread::sleep(Duration::from_millis(150));
        let current = stable_content_pixels(&conn, window)?;
        let changed = current != before;
        observed_movement |= changed;
        eprintln!("OX_F0_X11_VISUAL_SCROLL page={page} content_changed={changed}");
        capture(&conn, window, &format!("visual-page-down-{page}"))?;
        before = current;
    }
    assert_eq!(std::fs::read(app.1.join("sentinel"))?, b"user content");
    // No restoration is needed: this standalone journey ends at native close.
    native_close(&conn, window)?;
    successful_exit(&mut app)?;
    assert!(observed_movement, "PageDown must move actual content in the visual corpus");
    Ok(())
}
"""


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def prepare(revision="initial"):
    clone = json.loads((CLIENT / "clone.json").read_text())
    app = Path(clone["application"])
    source = app / "crates/ox-app/tests/desktop.rs"
    if revision == "sampler":
        expected = json.loads((CLIENT / "x11-mouse-final-artifact.json").read_text())[
            "source_sha256"
        ]
    elif revision == "mouse":
        expected = json.loads((CLIENT / "x11-modifier-desktop-artifact.json").read_text())[
            "source_sha256"
        ]
    elif revision == "modifier":
        expected = json.loads((CLIENT / "x11-desktop-artifact.json").read_text())["source_sha256"]
    else:
        expected = json.loads((CLIENT / "clone-sources-current.json").read_text())[str(source)]
    if source.is_symlink() or digest(source) != expected:
        raise RuntimeError("Clone desktop source differs from the observed base")
    before = source.read_text()
    after = (ROOT / "application/crates/ox-app/tests/desktop.rs").read_text() + RUST
    anchor = "            .current_dir(std::env::temp_dir())\n            .spawn()?"
    if after.count(anchor) != 1:
        raise RuntimeError("Expected exactly one clone client stderr insertion point")
    after = after.replace(
        anchor,
        "            .current_dir(std::env::temp_dir())\n            .stderr(f0_client_stderr()?)\n            .spawn()?",
        1,
    )
    prefix = "x11" if revision == "initial" else f"x11-{revision}"
    (CLIENT / f"{prefix}-collector.before.rs").write_text(before)
    (CLIENT / f"{prefix}-collector.diff").write_text(
        "".join(
            difflib.unified_diff(
                before.splitlines(True),
                after.splitlines(True),
                fromfile="clone/desktop.before.rs",
                tofile="clone/desktop.after.rs",
            )
        )
    )
    if digest(source) != expected:
        raise RuntimeError("Concurrent clone desktop edit")
    source.write_text(after)
    env = dict(os.environ, CARGO_HOME=str(ROOT / ".cache/ox/cargo-home"))
    commands = [
        (f"{prefix}-format", ["rustfmt", "--edition", "2024", str(source)]),
        (
            f"{prefix}-clippy",
            [
                "cargo",
                "clippy",
                "-p",
                "ox-app",
                "--test",
                "desktop",
                "--locked",
                "--offline",
                "--",
                "-D",
                "warnings",
            ],
        ),
        (
            f"{prefix}-compile",
            [
                "cargo",
                "test",
                "-p",
                "ox-app",
                "--test",
                "desktop",
                "--locked",
                "--offline",
                "--no-run",
                "--message-format=json",
            ],
        ),
    ]
    for name, command in commands:
        started = time.monotonic()
        with (CLIENT / f"{name}.log").open("xb") as output:
            result = subprocess.run(
                command, cwd=app, env=env, stdout=output, stderr=subprocess.STDOUT, check=False
            )
        record = dict(
            command=command,
            cwd=str(app),
            exit=result.returncode,
            elapsed_seconds=time.monotonic() - started,
        )
        (CLIENT / f"{name}.json").write_text(json.dumps(record, indent=2) + "\n")
        print(json.dumps(record), flush=True)
        if result.returncode:
            raise RuntimeError(f"{name} failed; raw log preserved")
    artifacts = [
        json.loads(line)
        for line in (CLIENT / f"{prefix}-compile.log").read_text().splitlines()
        if line.startswith("{")
    ]
    test = next(
        item["executable"]
        for item in artifacts
        if item.get("reason") == "compiler-artifact"
        and item.get("executable")
        and item["target"]["name"] == "desktop"
    )
    frozen = Path(clone["root"]) / "frozen-596420/ox"
    record = dict(
        test_binary=test,
        test_binary_sha256=digest(Path(test)),
        source=str(source),
        source_sha256=digest(source),
        app_binary=str(frozen),
        app_binary_sha256=digest(frozen),
        clone_lock_sha256=digest(app / "Cargo.lock"),
        runner_sha256=digest(Path(__file__)),
    )
    (CLIENT / f"{prefix}-collector.after.rs").write_text(source.read_text())
    (CLIENT / f"{prefix}-desktop-artifact.json").write_text(json.dumps(record, indent=2) + "\n")
    print(json.dumps(record, indent=2), flush=True)


def markers(raw, marker, rejected=None):
    required = {
        "OX_F0_X11_RSS": {"pid": int, "unix_ns": int, "rss_kib": int},
        "OX_F0_CLIENT_FRAME": {
            "pid": int,
            "unix_ns": int,
            "elapsed_ms": float,
            "scale": float,
            "physical_width": int,
            "physical_height": int,
            "logical_width": float,
            "logical_height": float,
            "success": str,
        },
        "OX_F0_X11_RESPONSE": {
            "pid": int,
            "sample": int,
            "phase": str,
            "elapsed_ms": float,
            "action_unix_ns": int,
            "changed_unix_ns": int,
        },
        "OX_F0_X11_CPU": {
            "pid": int,
            "sample": int,
            "wall_seconds": float,
            "cpu_percent_one_core": float,
        },
        "OX_F0_X11_CELL": {"pid": int, "physical_width": int, "physical_height": int},
        "OX_F0_X11_INPUT": {"target_x": int, "target_y": int, "actual_x": int, "actual_y": int},
    }
    records = []
    for line in raw.splitlines():
        match = re.search(r"(?<![A-Z0-9_])" + re.escape(marker) + r"(?=\s|$)", line)
        if match is None:
            continue
        payload = re.split(r"\bOX_[A-Z0-9_]+\b", line[match.end() :], maxsplit=1)[0]
        record = dict(re.findall(r"([a-z_]+)=([^\s]+)", payload))
        try:
            for key, conversion in required.get(marker, {}).items():
                value = conversion(record[key])
                if conversion is float and not math.isfinite(value):
                    raise ValueError(f"nonfinite {key}")
            if marker == "OX_F0_CLIENT_FRAME" and record["success"] not in ["true", "false"]:
                raise ValueError("invalid success field")
        except (KeyError, ValueError) as error:
            if rejected is not None:
                rejected.append(dict(marker=marker, reason=str(error), line=line))
            continue
        records.append(record)
    return records


def prepare_small_roi(visual=False):
    validation = json.loads((CLIENT / "small-roi-validation.json").read_text())
    if len(validation["cells"]) != 6 or not all(
        item["changed_pixels"] == item["total_pixels"] for item in validation["cells"]
    ):
        raise RuntimeError("Small ROI lacks consistent prior-image evidence")
    prior = Path(json.loads((CLIENT / "clone.json").read_text())["root"])
    prefix = "visual" if visual else "small-roi"
    clone = Path(tempfile.mkdtemp(prefix=f"ox-f0-{prefix}-20261201-"))
    inputs = {}
    for relative in [
        "application/Cargo.toml",
        "application/Cargo.lock",
        "application/rust-toolchain.toml",
        "application/crates",
        "application/vendor/cryoglyph-0.1.0",
        "application/vendor/png-0.18.1",
        "iced_winit-0.14.1",
    ]:
        source = prior / relative
        current = source
        while True:
            if current.is_symlink():
                raise RuntimeError(f"Small ROI source link refused: {current}")
            if current == prior:
                break
            current = current.parent
        for path in list(source.rglob("*")) if source.is_dir() else [source]:
            if path.is_symlink():
                raise RuntimeError(f"Small ROI source link refused: {path}")
            if path.is_file():
                target = clone / path.relative_to(prior)
                target.parent.mkdir(parents=True, exist_ok=True)
                expected = digest(path)
                shutil.copy2(path, target)
                if digest(path) != expected or digest(target) != expected:
                    raise RuntimeError(f"Concurrent small ROI input change: {path}")
                inputs[str(path)] = expected
    app = clone / "application"
    source = app / "crates/ox-app/tests/desktop.rs"
    before = source.read_text()
    after = (
        (ROOT / "application/crates/ox-app/tests/desktop.rs").read_text()
        + RUST
        + (VISUAL_RUST if visual else "")
    )
    anchor = "            .current_dir(std::env::temp_dir())\n            .spawn()?"
    if after.count(anchor) != 1:
        raise RuntimeError("Missing explicit client stderr insertion point")
    source.write_text(
        after.replace(
            anchor,
            "            .current_dir(std::env::temp_dir())\n            .stderr(f0_client_stderr()?)\n            .spawn()?",
            1,
        )
    )
    (CLIENT / f"{prefix}-clone.json").write_text(
        json.dumps(
            dict(
                root=str(clone),
                source_inputs=inputs,
                original_test_source_sha256=digest(
                    ROOT / "application/crates/ox-app/tests/desktop.rs"
                ),
            ),
            indent=2,
        )
        + "\n"
    )
    env = dict(os.environ, CARGO_HOME=str(ROOT / ".cache/ox/cargo-home"))
    commands = [
        ("fmt", ["rustfmt", "--edition", "2024", str(source)]),
        (
            "clippy",
            [
                "cargo",
                "clippy",
                "-p",
                "ox-app",
                "--test",
                "desktop",
                "--locked",
                "--offline",
                "--",
                "-D",
                "warnings",
            ],
        ),
        (
            "compile",
            [
                "cargo",
                "test",
                "-p",
                "ox-app",
                "--test",
                "desktop",
                "--locked",
                "--offline",
                "--no-run",
                "--message-format=json",
            ],
        ),
    ]
    for name, command in commands:
        started = time.monotonic()
        with (CLIENT / f"{prefix}-{name}.log").open("xb") as output:
            result = subprocess.run(
                command, cwd=app, env=env, stdout=output, stderr=subprocess.STDOUT, check=False
            )
        record = dict(
            command=command,
            cwd=str(app),
            exit=result.returncode,
            elapsed_seconds=time.monotonic() - started,
        )
        (CLIENT / f"{prefix}-{name}.json").write_text(json.dumps(record, indent=2) + "\n")
        print(json.dumps(record), flush=True)
        if result.returncode:
            raise RuntimeError(f"small ROI {name} failed")
    values = [
        json.loads(line)
        for line in (CLIENT / f"{prefix}-compile.log").read_text().splitlines()
        if line.startswith("{")
    ]
    test = next(
        Path(value["executable"])
        for value in values
        if value.get("reason") == "compiler-artifact"
        and value.get("executable")
        and value["target"]["name"] == "desktop"
    )
    frozen = clone / f"frozen-{prefix}"
    frozen.mkdir()
    shutil.copy2(test, frozen / "desktop")
    artifact = json.loads((CLIENT / "x11-diagnostic-baseline-artifact.json").read_text())
    artifact.update(
        test_binary=str(frozen / "desktop"),
        test_binary_sha256=digest(frozen / "desktop"),
        source=str(source),
        source_sha256=digest(source),
        extra_env={"OX_F0_SMALL_ROI": "1"},
        roi_logical=[100, 200, 16, 16],
        roi_validation_sha256=digest(CLIENT / "small-roi-validation.json"),
        runner_sha256=digest(Path(__file__)),
    )
    if visual:
        artifact["extra_env"] = {"OX_F0_SMALL_ROI": "0"}
        artifact["test_filter"] = "f0_x11_visual_cell"
        (CLIENT / "x11-visual-artifact.json").write_text(json.dumps(artifact, indent=2) + "\n")
        print(json.dumps(artifact, indent=2), flush=True)
        return
    (CLIENT / "x11-small-roi-artifact.json").write_text(json.dumps(artifact, indent=2) + "\n")
    artifact["extra_env"] = {"OX_F0_SMALL_ROI": "0"}
    (CLIENT / "x11-scroll-artifact.json").write_text(json.dumps(artifact, indent=2) + "\n")
    (CLIENT / "small-roi-source.diff").write_text(
        "".join(
            difflib.unified_diff(
                before.splitlines(True),
                source.read_text().splitlines(True),
                fromfile="clone/prior-desktop.rs",
                tofile="clone/small-roi-desktop.rs",
            )
        )
    )
    print(
        json.dumps(
            dict(
                artifact=str(CLIENT / "x11-small-roi-artifact.json"),
                test=str(frozen / "desktop"),
                test_sha256=artifact["test_binary_sha256"],
                app=artifact["app_binary"],
            )
        ),
        flush=True,
    )


def ppm_png(source, target):
    raw = source.read_bytes()
    magic, dimensions, maximum, pixels = raw.split(b"\n", 3)
    width, height = map(int, dimensions.split())
    if magic != b"P6" or maximum != b"255" or len(pixels) != width * height * 3:
        raise ValueError(f"Unsupported PPM: {source}")

    def chunk(kind, payload):
        return (
            struct.pack(">I", len(payload))
            + kind
            + payload
            + struct.pack(">I", zlib.crc32(kind + payload))
        )

    scanlines = b"".join(
        b"\0" + pixels[row * width * 3 : (row + 1) * width * 3] for row in range(height)
    )
    compressed = zlib.compress(scanlines, 6)
    if zlib.decompress(compressed) != scanlines:
        raise RuntimeError("Lossless PNG verification failed")
    png = b"\x89PNG\r\n\x1a\n" + chunk(
        b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)
    )
    png += chunk(b"IDAT", compressed) + chunk(b"IEND", b"")
    target.write_bytes(png)
    return dict(
        raw_path=str(source),
        raw_bytes=len(raw),
        raw_sha256=hashlib.sha256(raw).hexdigest(),
        png=str(target),
        png_sha256=hashlib.sha256(png).hexdigest(),
        width=width,
        height=height,
        conversion="lossless RGB; filter 0; raw retained in /tmp",
    )


def _run_cells(directory, x11_env, resolution, selection, artifact_path, measure, diagnostic):
    """Called only after the owner creates private Xwayland and grants the host slot."""
    directory = Path(directory) / ("x11-diagnostic" if diagnostic else "x11-matrix")
    directory.mkdir(parents=True, exist_ok=False)
    artifact = json.loads(Path(artifact_path).read_text())
    test = Path(artifact["test_binary"])
    if (
        digest(test) != artifact["test_binary_sha256"]
        or digest(Path(artifact["app_binary"])) != artifact["app_binary_sha256"]
    ):
        raise RuntimeError("Collector binary binding changed")
    (directory / "inputs.json").write_text(
        json.dumps(
            dict(
                artifact=artifact,
                requested_resolution=resolution,
                runner_sha256=digest(Path(__file__)),
                measure=measure,
                diagnostic=diagnostic,
                selected_cells=selection,
                x11_env={
                    key: x11_env.get(key) for key in ["DISPLAY", "XAUTHORITY", "XDG_RUNTIME_DIR"]
                },
                limits=dict(
                    response_ms=120, client_frame_ms=125, rss_kib=65536, cpu_percent_one_core=5
                ),
                sampling=dict(
                    warmups=3,
                    measured=20,
                    poll_sleep_ms=2,
                    rss_period_ms=50,
                    cpu_windows=3,
                    cpu_window_seconds=10,
                ),
                scheduling="caller grants exclusive host slot after Wayland matrix",
            ),
            indent=2,
        )
        + "\n"
    )
    cells = []
    for scale in [1.0, 1.5, 2.0]:
        for width, height in [(640, 480), (900, 700)]:
            if (scale, width, height) not in selection:
                continue
            name = f"x11-{scale:g}-{width}x{height}"
            cell = directory / name
            cell.mkdir()
            captures = Path(tempfile.mkdtemp(prefix="ox-f0-x11-ppm-"))
            env = dict(os.environ, **x11_env)
            env.pop("WAYLAND_DISPLAY", None)
            env.update(
                WINIT_X11_SCALE_FACTOR=f"{scale:g}",
                OX_F0_WIDTH=str(width),
                OX_F0_HEIGHT=str(height),
                OX_F0_MEASURE="1" if measure else "0",
                OX_F0_BINARY=artifact["app_binary"],
                OX_DESKTOP_CAPTURE_DIR=str(captures),
                OX_F0_X11_CLIENT_LOG=str(cell / "app-stderr.log"),
            )
            env.update(artifact.get("extra_env", {}))
            command = [
                str(test),
                "f0_x11_measurement_cell",
                "--exact",
                "--ignored",
                "--nocapture",
                "--test-threads=1",
            ]
            started = time.monotonic()
            timeout = False
            with (cell / "raw.log").open("xb") as output:
                process = subprocess.Popen(
                    command,
                    cwd=ROOT / "application",
                    env=env,
                    stdout=output,
                    stderr=subprocess.STDOUT,
                    start_new_session=True,
                )
                try:
                    exit_code = process.wait(timeout=150)
                except subprocess.TimeoutExpired:
                    timeout = True
                    os.killpg(process.pid, signal.SIGTERM)
                    try:
                        exit_code = process.wait(timeout=5)
                    except subprocess.TimeoutExpired:
                        os.killpg(process.pid, signal.SIGKILL)
                        exit_code = process.wait()
            raw = (cell / "raw.log").read_text()
            app_raw = (
                (cell / "app-stderr.log").read_text() if (cell / "app-stderr.log").exists() else ""
            )
            parser_rejections = []
            response_all = markers(raw, "OX_F0_X11_RESPONSE", parser_rejections)
            responses = [item for item in response_all if item["phase"] == "measured"]
            frames = markers(app_raw, "OX_F0_CLIENT_FRAME", parser_rejections)
            rss = markers(raw, "OX_F0_X11_RSS", parser_rejections)
            cpu = markers(raw, "OX_F0_X11_CPU", parser_rejections)
            geometry = markers(raw, "OX_F0_X11_CELL", parser_rejections)
            input_method = markers(raw, "OX_F0_X11_INPUT", parser_rejections)
            correlations = []
            for response in responses:
                candidates = [
                    frame
                    for frame in frames
                    if frame["pid"] == response["pid"]
                    and int(response["action_unix_ns"])
                    <= int(frame["unix_ns"])
                    <= int(response["changed_unix_ns"]) + 2_000_000
                ]
                correlations.append(
                    dict(
                        response=response,
                        frames=candidates,
                        maximum_frame_ms=max(
                            (float(frame["elapsed_ms"]) for frame in candidates), default=None
                        ),
                    )
                )
            peak_rss = max((int(item["rss_kib"]) for item in rss), default=None)
            maximum_response = max((float(item["elapsed_ms"]) for item in responses), default=None)
            maximum_frame = max(
                (
                    item["maximum_frame_ms"]
                    for item in correlations
                    if item["maximum_frame_ms"] is not None
                ),
                default=None,
            )
            gaps = [(int(b["unix_ns"]) - int(a["unix_ns"])) / 1e6 for a, b in pairwise(rss)]
            screenshots = [
                ppm_png(source, cell / (source.stem + ".png"))
                for source in sorted(captures.glob("*.ppm"))
            ]
            checks = dict(
                command=exit_code == 0 and not timeout,
                samples=len(response_all) == 23 and len(responses) == 20,
                response=maximum_response is not None and maximum_response <= 120,
                frames=len(correlations) == 20
                and all(item["frames"] for item in correlations)
                and maximum_frame is not None
                and maximum_frame <= 125
                and all(frame["success"] == "true" for frame in frames),
                rss=peak_rss is not None and peak_rss <= 65536,
                cpu=len(cpu) == 3
                and all(
                    float(item["wall_seconds"]) >= 10 and float(item["cpu_percent_one_core"]) <= 5
                    for item in cpu
                ),
                geometry=len(geometry) == 1
                and int(geometry[0]["physical_width"]) == int(width * scale)
                and int(geometry[0]["physical_height"]) == int(height * scale),
                input=len(input_method) == 1
                and input_method[0]["target_x"] == input_method[0]["actual_x"]
                and input_method[0]["target_y"] == input_method[0]["actual_y"],
                raw_complete=(cell / "raw.log").stat().st_size <= 1048576
                and "OX_F0_X11_RSS_ERROR" not in raw
                and (cell / "app-stderr.log").is_file()
                and (cell / "app-stderr.log").stat().st_size <= 1048576
                and not parser_rejections,
                binary_bindings=digest(test) == artifact["test_binary_sha256"]
                and digest(Path(artifact["app_binary"])) == artifact["app_binary_sha256"],
            )
            if not measure:
                checks["frames"] = None
            result = dict(
                cell=name,
                scale=scale,
                logical_width=width,
                logical_height=height,
                command=command,
                exit=exit_code,
                timeout=timeout,
                elapsed_seconds=time.monotonic() - started,
                geometry=geometry,
                input_method=input_method,
                responses=response_all,
                cpu_windows=cpu,
                rss_samples=len(rss),
                peak_rss_kib=peak_rss,
                rss_maximum_sampling_gap_ms=max(gaps, default=None),
                frames_total=len(frames),
                frame_correlations=correlations,
                frame_correlation_tolerance_ms=2,
                maximum_response_ms=maximum_response,
                maximum_client_frame_ms=maximum_frame,
                screenshots=screenshots,
                raw_log_sha256=digest(cell / "raw.log"),
                raw_log_bytes=(cell / "raw.log").stat().st_size,
                app_stderr_sha256=hashlib.sha256(app_raw.encode()).hexdigest(),
                app_stderr_bytes=len(app_raw.encode()),
                parser_rejections=parser_rejections,
                checks=checks,
                measure=measure,
                diagnostic=diagnostic,
                frame_status="measured" if measure else "UNVERIFIED: instrumentation disabled",
                passed=None if diagnostic else all(checks.values()),
            )
            (cell / "summary.json").write_text(json.dumps(result, indent=2) + "\n")
            cells.append(result)
            print(
                f"OX_F0_X11_CELL_FINISHED cell={name} exit={exit_code} checks={json.dumps(checks)}",
                flush=True,
            )
    summary = dict(
        backend="X11 via private Xwayland; caller-owned nested compositor",
        cells=cells,
        passed=None if diagnostic else len(cells) == 6 and all(cell["passed"] for cell in cells),
        source_bindings=str(artifact_path),
        diagnostic=diagnostic,
        measure=measure,
        limits="sampled process RSS; client return is not physical scanout; helper/input/capture overhead is included in response",
    )
    (directory / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    return summary


def run_matrix(directory, x11_env, resolution):
    """Official callback: six adopted cells, original pinned instrumented app."""
    selection = [
        (scale, width, height)
        for scale in [1.0, 1.5, 2.0]
        for width, height in [(640, 480), (900, 700)]
    ]
    return _run_cells(
        directory,
        x11_env,
        resolution,
        selection,
        CLIENT / "x11-sampler-desktop-artifact.json",
        True,
        False,
    )


def run_diagnostic_cells(directory, x11_env, resolution, *, artifact_path=None, measure=False):
    """Explicit two-cell diagnostic; disabled timing never approves client frames."""
    return _run_cells(
        directory,
        x11_env,
        resolution,
        [(1.5, 900, 700), (2.0, 900, 700)],
        artifact_path or CLIENT / "x11-diagnostic-baseline-artifact.json",
        measure,
        True,
    )


def run_render_breakdown(directory, x11_env, resolution):
    """One 200%/900x700 diagnostic; identical baseline collector and profile."""
    return _run_cells(
        directory,
        x11_env,
        resolution,
        [(2.0, 900, 700)],
        CLIENT / "x11-draw-artifact.json",
        True,
        True,
    )


def run_union_diagnostic(directory, x11_env, resolution):
    """One 200%/900x700 damage-union candidate; no acceptance decision."""
    return _run_cells(
        directory,
        x11_env,
        resolution,
        [(2.0, 900, 700)],
        CLIENT / "x11-union-artifact.json",
        True,
        True,
    )


def run_supplementary_matrix(directory, x11_env, resolution):
    """Six visual supplements with the large ROI; no acceptance decision."""
    selection = [
        (scale, width, height)
        for scale in [1.0, 1.5, 2.0]
        for width, height in [(640, 480), (900, 700)]
    ]
    return _run_cells(
        directory, x11_env, resolution, selection, CLIENT / "x11-scroll-artifact.json", True, True
    )


def run_visual_matrix(directory, x11_env, resolution):
    """Six short visual-only journeys; no performance measurements or acceptance."""
    directory = Path(directory) / "x11-visual"
    directory.mkdir(parents=True, exist_ok=False)
    artifact = json.loads((CLIENT / "x11-visual-artifact.json").read_text())
    if (
        digest(Path(artifact["test_binary"])) != artifact["test_binary_sha256"]
        or digest(Path(artifact["app_binary"])) != artifact["app_binary_sha256"]
    ):
        raise RuntimeError("Visual binary binding changed")
    results = []
    for scale in [1.0, 1.5, 2.0]:
        for width, height in [(640, 480), (900, 700)]:
            cell = directory / f"x11-{scale:g}-{width}x{height}"
            cell.mkdir()
            captures = Path(tempfile.mkdtemp(prefix="ox-f0-visual-ppm-"))
            env = dict(os.environ, **x11_env)
            env.pop("WAYLAND_DISPLAY", None)
            env.update(
                WINIT_X11_SCALE_FACTOR=f"{scale:g}",
                OX_F0_WIDTH=str(width),
                OX_F0_HEIGHT=str(height),
                OX_F0_MEASURE="0",
                OX_F0_BINARY=artifact["app_binary"],
                OX_DESKTOP_CAPTURE_DIR=str(captures),
                OX_F0_X11_CLIENT_LOG=str(cell / "app-stderr.log"),
            )
            command = [
                artifact["test_binary"],
                "f0_x11_visual_cell",
                "--exact",
                "--ignored",
                "--nocapture",
                "--test-threads=1",
            ]
            with (cell / "raw.log").open("xb") as output:
                result = subprocess.run(
                    command,
                    cwd=ROOT / "application",
                    env=env,
                    stdout=output,
                    stderr=subprocess.STDOUT,
                    check=False,
                    timeout=90,
                )
            raw = (cell / "raw.log").read_text()
            screenshots = [
                ppm_png(source, cell / (source.stem + ".png"))
                for source in sorted(captures.glob("*.ppm"))
            ]
            entry = dict(
                cell=cell.name,
                command=command,
                exit=result.returncode,
                geometry=markers(raw, "OX_F0_X11_VISUAL_CELL"),
                scroll=markers(raw, "OX_F0_X11_VISUAL_SCROLL"),
                screenshots=screenshots,
                raw_sha256=digest(cell / "raw.log"),
                test_sha256=digest(Path(artifact["test_binary"])),
                app_sha256=digest(Path(artifact["app_binary"])),
                performance="NOT MEASURED",
                visual_verdict="UNVERIFIED; independent review required",
            )
            (cell / "summary.json").write_text(json.dumps(entry, indent=2) + "\n")
            results.append(entry)
            print(
                f"OX_F0_X11_VISUAL_FINISHED cell={cell.name} exit={result.returncode}", flush=True
            )
    summary = dict(
        artifact=artifact,
        requested_resolution=resolution,
        cells=results,
        visual_verdict="UNVERIFIED; independent review required",
        performance="NOT MEASURED",
    )
    (directory / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    return summary


if __name__ == "__main__":
    if sys.argv[1:] == ["prepare-visual"]:
        prepare_small_roi(visual=True)
        raise SystemExit(0)
    if sys.argv[1:] == ["prepare-small-roi"]:
        prepare_small_roi()
        raise SystemExit(0)
    revisions = {
        "prepare": "initial",
        "revise-modifier": "modifier",
        "revise-mouse": "mouse",
        "revise-sampler": "sampler",
    }
    if len(sys.argv) != 2 or sys.argv[1] not in revisions:
        raise SystemExit(
            "Use prepare/revise-modifier/revise-mouse; compositor owner imports run_matrix(directory, x11_env, resolution)"
        )
    prepare(revision=revisions[sys.argv[1]])
