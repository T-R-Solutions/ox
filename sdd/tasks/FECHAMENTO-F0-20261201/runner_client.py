#!/usr/bin/env python3
"""Prepare a bounded application-only clone and instrument its iced_winit copy."""

import difflib
import hashlib
import json
import os
import shutil
import stat
import subprocess
import sys
import tempfile
import time
import tomllib
from contextlib import ExitStack, contextmanager
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
APP = ROOT / "application"
OUT = Path(__file__).parent / "client"
REGISTRY = (
    ROOT / ".cache/ox/cargo-home/registry/src/index.crates.io-1949cf8c6b5b557f/iced_winit-0.14.1"
)
ENV = dict(os.environ, CARGO_HOME=str(ROOT / ".cache/ox/cargo-home"))


# These pins identify the qualified current successor, not historical binaries.
TOOLCHAIN_ROOT = Path("/home/rodrigo/.rustup/toolchains/1.99.1-x86_64-unknown-linux-gnu")
TOOLCHAIN_HASHES = {
    'cargo': 'a670e02cfa39ac2e53f77a2d911ca1fc9e2c479b0603ec956625be1daf24e3af',
    'rustc': 'b53b780f77f952062f8ca8a3b70aef2390b1e45ad91939be94afdc9543026853',
    'llvm-cov': 'ef43fb4517e5210ce5550eed061dd1364e6d7da477b6413bd6f6fd3b57c7570b',
    'llvm-profdata': 'a5a595c1a396827579c7e15ae74feddd22cabad6d0392b2ef44d8797e61efbb9',
}


def checked_toolchain_binary(name):
    if name not in TOOLCHAIN_HASHES:
        raise ValueError(f"Unknown qualified toolchain executable: {name}")
    relative = ("bin/" + name) if name in ("cargo", "rustc") else (
        "lib/rustlib/x86_64-unknown-linux-gnu/bin/" + name
    )
    path = TOOLCHAIN_ROOT / relative
    for directory in reversed(path.parents):
        info = directory.lstat()
        expected_uid = 0 if directory in (Path("/"), Path("/home")) else 1000
        if (
            not stat.S_ISDIR(info.st_mode) or info.st_uid != expected_uid
            or info.st_mode & (0o022 | stat.S_ISUID | stat.S_ISGID)
            or not info.st_mode & stat.S_IXUSR
        ):
            raise ValueError(f"Unqualified toolchain ancestor: {directory}")
    info = path.lstat()
    if (
        not stat.S_ISREG(info.st_mode) or info.st_uid != 1000
        or info.st_mode & (0o022 | stat.S_ISUID | stat.S_ISGID)
        or not info.st_mode & stat.S_IXUSR or not os.access(path, os.X_OK)
    ):
        raise ValueError(f"Unqualified toolchain executable: {path}")
    if hashlib.sha256(path.read_bytes()).hexdigest() != TOOLCHAIN_HASHES[name]:
        raise ValueError(f"Toolchain executable hash mismatch: {path}")
    return str(path)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def checked_files(source):
    """Reject links before reading/copying, including source's allowed parents."""
    current = source
    while current != ROOT:
        if current.is_symlink():
            raise RuntimeError(f"Symlink not allowed: {current}")
        current = current.parent
    paths = [source]
    if source.is_dir():
        for path in source.rglob("*"):
            if path.is_symlink():
                raise RuntimeError(f"Symlink not allowed: {path}")
            paths.append(path)
    return [path for path in paths if path.is_file()]


def copy_checked(source, destination, manifest):
    files = checked_files(source)
    for path in files:
        relative = path.relative_to(source) if source.is_dir() else Path(path.name)
        target = destination / relative if source.is_dir() else destination
        target.parent.mkdir(parents=True, exist_ok=True)
        before = sha(path)
        shutil.copy2(path, target)
        if before != sha(path) or before != sha(target):
            raise RuntimeError(f"Concurrent source change: {path}")
        manifest[str(path.relative_to(ROOT))] = before


def edit(path, old, new, label, *, evidence=None):
    before = path.read_text()
    if before.count(old) != 1:
        raise RuntimeError(f"Expected exactly one instrumentation anchor: {label}")
    after = before.replace(old, new, 1)
    if evidence is None:
        (OUT / f"{label}.before").write_text(before)
        (OUT / f"{label}.diff").write_text(
            "".join(
                difflib.unified_diff(
                    before.splitlines(True),
                    after.splitlines(True),
                    fromfile=label + ".before",
                    tofile=label + ".after",
                )
            )
        )
    else:
        evidence[f"{label}.before"].write(before.encode())
        evidence[f"{label}.diff"].write("".join(difflib.unified_diff(
            before.splitlines(True), after.splitlines(True),
            fromfile=label + ".before", tofile=label + ".after",
        )).encode())
    if path.read_text() != before:
        raise RuntimeError(f"Concurrent clone change: {path}")
    path.write_text(after)


SOURCE_PATCHES = {
    "cryoglyph": "vendor/cryoglyph-0.1.0",
    "png": "vendor/png-0.18.1",
    "iced_tiny_skia": "vendor/iced_tiny_skia-0.14.0",
    "tiny-skia": "vendor/tiny-skia-0.11.4",
    "usvg": "vendor/usvg-0.45.1",
}
SOURCE_ASSETS = (
    "vendor/cryoglyph-0.1.0/src/shader.wgsl",
    "crates/ox-ui/assets/fonts/IBMPlexMono-Regular.ttf",
    "crates/ox-ui/assets/fonts/IBMPlexSans-Regular.ttf",
    "crates/ox-ui/assets/fonts/IBMPlexSans-SemiBold.ttf",
    "crates/ox-ui/assets/identity/logo-branco.svg",
    "crates/ox-ui/assets/identity/logo-escuro.svg",
    "crates/ox-ui/assets/identity/logo-branco.png",
    "crates/ox-ui/assets/identity/logo-escuro.png",
    "crates/ox-ui/assets/identity/mascote-ox.png",
)


def require_source_path(path, directory=False):
    if not path.is_absolute() or ".." in path.parts:
        raise ValueError(f"Noncanonical source path: {path}")
    for parent in reversed(path.parents):
        if not stat.S_ISDIR(parent.lstat().st_mode):
            raise ValueError(f"Source ancestor must be a regular directory: {parent}")
    mode = path.lstat().st_mode
    if not (stat.S_ISDIR(mode) if directory else stat.S_ISREG(mode)):
        raise ValueError(f"Source has an unsupported type: {path}")


def source_layout():
    # Manifest coverage only: this is not a resolved Cargo graph assertion.
    require_source_path(APP, directory=True)
    headers = [APP / name for name in ("Cargo.toml", "Cargo.lock", "rust-toolchain.toml")]
    for path in headers:
        require_source_path(path)
    patches = tomllib.loads(headers[0].read_text()).get("patch", {})
    if not isinstance(patches, dict) or set(patches) != {"crates-io"}:
        raise ValueError("Unqualified patch registry selection")
    selected = patches["crates-io"]
    if not isinstance(selected, dict) or set(selected) != set(SOURCE_PATCHES):
        raise ValueError("Source coverage requires exactly the five qualified patches")
    if any(selected[name] != {"path": relative} for name, relative in SOURCE_PATCHES.items()):
        raise ValueError("Patch path differs from qualified source coverage")
    roots = [APP / "crates", *(APP / relative for relative in SOURCE_PATCHES.values())]
    for root in roots:
        require_source_path(root, directory=True)
    for root in roots[1:]:
        require_source_path(root / "Cargo.toml")
    assets = [APP / relative for relative in SOURCE_ASSETS]
    for path in assets:
        require_source_path(path)
    return headers, roots, assets


def bounded_source_files(source):
    mode = source.lstat().st_mode
    require_source_path(source, directory=stat.S_ISDIR(mode))
    if stat.S_ISREG(mode):
        return [source]
    files = []
    pending = [source]
    while pending:
        directory = pending.pop()
        require_source_path(directory, directory=True)
        for path in directory.iterdir():
            mode = path.lstat().st_mode
            if stat.S_ISDIR(mode):
                if path.suffix == ".rs" or path.name == "Cargo.toml":
                    raise ValueError(f"Source file replaced by a directory: {path}")
                pending.append(path)
            elif stat.S_ISREG(mode):
                files.append(path)
            else:
                raise ValueError(f"Unqualified source entry: {path}")
    return sorted(files)


@contextmanager
def reserve_evidence(paths):
    # Normalize lexical aliases without following links. Reservations can leave
    # own partial files; they are not a transaction against same-uid writers.
    identities = [os.path.abspath(path) for path in paths]
    if len(set(identities)) != len(identities):
        raise ValueError("Evidence destinations must be lexically distinct")
    for path in paths:
        if os.path.lexists(path):
            raise FileExistsError(f"Preserving existing runner output: {path}")
    with ExitStack() as stack:
        yield [stack.enter_context(path.open("xb")) for path in paths]


def run_streams(name, command, cwd, streams, started):
    output, receipt = streams
    result = subprocess.run(
        command, cwd=cwd, env=ENV, stdout=output, stderr=subprocess.STDOUT, check=False
    )
    record = dict(command=command, cwd=str(cwd), exit=result.returncode,
                  elapsed_seconds=time.monotonic() - started)
    receipt.write((json.dumps(record, indent=2) + "\n").encode())
    output.flush()
    receipt.flush()
    print(json.dumps(dict(name=name, **record)), flush=True)
    return result.returncode


def run(name, command, cwd):
    started = time.monotonic()
    paths = [OUT / f"{name}.log", OUT / f"{name}.json"]
    with reserve_evidence(paths) as streams:
        return run_streams(name, command, cwd, streams, started)


def copy_prepared(source, destination, files, manifest, directory):
    require_source_path(source, directory=directory)
    for path in files:
        require_source_path(path)
        relative = path.relative_to(source) if directory else Path(path.name)
        target = destination / relative if directory else destination
        target.parent.mkdir(parents=True, exist_ok=True)
        before = sha(path)
        shutil.copy2(path, target)
        if before != sha(path) or before != sha(target):
            raise RuntimeError(f"Concurrent source change: {path}")
        manifest[str(path.relative_to(ROOT))] = before


PREPARE_OUTPUTS = (
    "source-inputs.json", "clone.json", "clone.Cargo.lock", "clone-lock.diff", "artifact.json",
    "manifest.before", "manifest.diff", "desktop-geometry.before", "desktop-geometry.diff",
    "client-start.before", "client-start.diff", "client-present-result.before", "client-present-result.diff",
    "client-end.before", "client-end.diff", "client-build.log", "client-build.json",
)


def prepare():
    headers, roots, _assets = source_layout()
    if not REGISTRY.is_relative_to(ROOT):
        raise ValueError("Registry source outside the allowed root")
    require_source_path(REGISTRY, directory=True)
    require_source_path(REGISTRY / "Cargo.toml")
    require_source_path(REGISTRY / "src/lib.rs")
    selections = [(path, "application/" + str(path.relative_to(APP)), bounded_source_files(path), path in roots)
                  for path in headers + roots]
    selections.append((REGISTRY, "iced_winit-0.14.1", bounded_source_files(REGISTRY), True))
    with reserve_evidence([OUT / name for name in PREPARE_OUTPUTS]) as streams:
        evidence = dict(zip(PREPARE_OUTPUTS, streams, strict=True))
        prepare_reserved(selections, evidence)


def prepare_reserved(selections, evidence):
    clone = Path(tempfile.mkdtemp(prefix="ox-f0-client-20261201-"))
    application = clone / "application"
    manifest = {}
    for source, relative, files, directory in selections:
        copy_prepared(source, clone / relative, files, manifest, directory)
    iced = clone / "iced_winit-0.14.1"
    evidence["source-inputs.json"].write((json.dumps(manifest, indent=2) + "\n").encode())
    patch_anchor = 'png = { path = "vendor/png-0.18.1" }'
    edit(
        application / "Cargo.toml",
        patch_anchor,
        patch_anchor + '\niced_winit = { path = "../iced_winit-0.14.1" }',
        "manifest",
        evidence=evidence,
    )
    edit(
        application / "crates/ox-ui/src/desktop.rs",
        ".window_size((1280.0, 820.0))",
        """.window_size((
            std::env::var("OX_F0_WIDTH").ok().and_then(|s| s.parse::<f32>().ok()).filter(|v| v.is_finite() && *v > 0.0).unwrap_or(1280.0),
            std::env::var("OX_F0_HEIGHT").ok().and_then(|s| s.parse::<f32>().ok()).filter(|v| v.is_finite() && *v > 0.0).unwrap_or(820.0),
        ))""",
        "desktop-geometry",
        evidence=evidence,
    )
    lib = iced / "src/lib.rs"
    edit(
        lib,
        "                        let draw_span = debug::draw(id);",
        """                        let ox_f0_client_start =
                            (std::env::var_os("OX_F0_MEASURE").as_deref()
                                == Some(std::ffi::OsStr::new("1")))
                                .then(std::time::Instant::now);
                        let draw_span = debug::draw(id);""",
        "client-start",
        evidence=evidence,
    )
    edit(
        lib,
        "                        match current_compositor.present(\n",
        "                        let ox_f0_present_result = current_compositor.present(\n",
        "client-present-result",
        evidence=evidence,
    )
    anchor = """                            || window.raw.pre_present_notify(),
                        ) {
                            Ok(()) => {"""
    replacement = """                            || window.raw.pre_present_notify(),
                        );
                        if let Some(ox_f0_start) = ox_f0_client_start {
                            let elapsed_ms = ox_f0_start.elapsed().as_secs_f64() * 1000.0;
                            let unix_ns = std::time::SystemTime::now()
                                .duration_since(std::time::UNIX_EPOCH)
                                .unwrap_or_default()
                                .as_nanos();
                            let physical = window.state.physical_size();
                            let logical = window.state.logical_size();
                            eprintln!(
                                "OX_F0_CLIENT_FRAME pid={} window={:?} elapsed_ms={:.6} unix_ns={} success={} result={:?} physical_width={} physical_height={} logical_width={:.6} logical_height={:.6} scale={:.6}",
                                std::process::id(), id, elapsed_ms, unix_ns,
                                ox_f0_present_result.is_ok(), ox_f0_present_result,
                                physical.width, physical.height, logical.width, logical.height,
                                window.state.scale_factor()
                            );
                        }
                        match ox_f0_present_result {
                            Ok(()) => {"""
    edit(lib, anchor, replacement, "client-end", evidence=evidence)
    evidence["clone.json"].write((
        json.dumps(
            dict(
                root=str(clone),
                application=str(application),
                iced_winit=str(iced),
                binary=str(application / "target/debug/ox"),
                env={
                    key: ENV.get(key)
                    for key in ["CARGO_HOME", "CARGO_TARGET_DIR", "RUSTFLAGS", "RUSTC_WRAPPER"]
                },
            ),
            indent=2,
        )
        + "\n"
    ).encode())
    print(f"CLIENT_CLONE={clone}", flush=True)
    if run_streams("client-build", ["cargo", "build", "--workspace", "--bins", "--offline"], application,
                   [evidence["client-build.log"], evidence["client-build.json"]], time.monotonic()):
        sys.exit(1)
    evidence["clone.Cargo.lock"].write((application / "Cargo.lock").read_bytes())
    evidence["clone-lock.diff"].write((
        "".join(
            difflib.unified_diff(
                (APP / "Cargo.lock").read_text().splitlines(True),
                (application / "Cargo.lock").read_text().splitlines(True),
                fromfile="application/Cargo.lock",
                tofile="clone/Cargo.lock",
            )
        )
    ).encode())
    record = dict(
        binary=str(application / "target/debug/ox"),
        binary_sha256=sha(application / "target/debug/ox"),
        lock_sha256=sha(application / "Cargo.lock"),
        toolchain_sha256=sha(application / "rust-toolchain.toml"),
        manifest_sha256=sha(application / "Cargo.toml"),
        iced_winit_sha256=sha(lib),
        desktop_sha256=sha(application / "crates/ox-ui/src/desktop.rs"),
    )
    evidence["artifact.json"].write((json.dumps(record, indent=2) + "\n").encode())
    print(json.dumps(record), flush=True)


def check_native():
    commands = [
        ("desktop-fmt", ["cargo", "fmt", "--all", "--", "--check"]),
        (
            "desktop-clippy",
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
            "desktop-compile",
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
        (
            "desktop-test",
            ["cargo", "test", "-p", "ox-app", "--test", "desktop", "--locked", "--offline"],
        ),
    ]
    results = [run(name, cmd, APP) for name, cmd in commands]
    binaries = []
    for line in (OUT / "desktop-compile.log").read_text().splitlines():
        if line.startswith("{"):
            data = json.loads(line)
            if (
                data.get("reason") == "compiler-artifact"
                and data.get("executable")
                and data["target"]["name"] == "desktop"
            ):
                binaries.append(data["executable"])
    (OUT / "desktop-artifact.json").write_text(
        json.dumps(
            dict(executables=binaries, source_sha256=sha(APP / "crates/ox-app/tests/desktop.rs")),
            indent=2,
        )
        + "\n"
    )
    print(f"DESKTOP_TEST_BINARIES={binaries}", flush=True)
    sys.exit(any(results))


def finalize():
    clone = json.loads((OUT / "clone.json").read_text())
    application = Path(clone["application"])
    if run(
        "client-build-locked",
        ["cargo", "build", "--workspace", "--bins", "--locked", "--offline"],
        application,
    ):
        sys.exit(1)
    run("client-toolchain", ["rustc", "-Vv"], application)
    source_inputs = json.loads((OUT / "source-inputs.json").read_text())
    current = {}
    conflicts = []
    for name, expected in source_inputs.items():
        source = ROOT / name
        if checked_files(source) != [source]:
            raise RuntimeError(f"Invalid source identity: {source}")
        current[name] = sha(source)
        if current[name] != expected:
            conflicts.append(name)
    (OUT / "sources-current.json").write_text(json.dumps(current, indent=2) + "\n")
    earlier = json.loads((OUT.parent / "exec/sources-summary.json").read_text())
    changes = [name for name, digest in earlier.items() if current.get(name) != digest]
    final_clone = {}
    for name in source_inputs:
        if name.startswith("application/"):
            path = application / Path(name).relative_to("application")
        else:
            path = Path(clone["iced_winit"]) / Path(name).relative_to(REGISTRY.relative_to(ROOT))
        if path.is_symlink():
            raise RuntimeError(f"Unexpected clone symlink: {path}")
        final_clone[str(path)] = sha(path)
    (OUT / "clone-sources-current.json").write_text(json.dumps(final_clone, indent=2) + "\n")
    original = (REGISTRY / "src/lib.rs").read_text()
    modified = (Path(clone["iced_winit"]) / "src/lib.rs").read_text()
    (OUT / "iced_winit-complete.diff").write_text(
        "".join(
            difflib.unified_diff(
                original.splitlines(True),
                modified.splitlines(True),
                fromfile="registry/iced_winit/src/lib.rs",
                tofile="clone/iced_winit/src/lib.rs",
            )
        )
    )
    report = dict(
        source_conflicts=conflicts,
        changes_since_backend_observation=changes,
        current_original_desktop_sha256=sha(APP / "crates/ox-app/tests/desktop.rs"),
        clone_original_differences=[
            name
            for name in ["Cargo.toml", "Cargo.lock", "crates/ox-ui/src/desktop.rs"]
            if sha(APP / name) != sha(application / name)
        ],
    )
    (OUT / "binding-summary.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2), flush=True)
    if conflicts:
        sys.exit(1)


def prepare_segments():
    original = json.loads((OUT / "clone.json").read_text())
    prior = Path(original["root"])
    destination = Path(tempfile.mkdtemp(prefix="ox-f0-segments-20261201-"))
    application = destination / "application"
    manifests = {}

    def copy_tree(source, target, allowed):
        if not source.is_relative_to(allowed):
            raise RuntimeError("Diagnostic source outside explicit root")
        current = source
        while True:
            if current.is_symlink():
                raise RuntimeError(f"Diagnostic symlink refused: {current}")
            if current == allowed:
                break
            current = current.parent
        paths = list(source.rglob("*")) if source.is_dir() else [source]
        for path in paths:
            if path.is_symlink():
                raise RuntimeError(f"Diagnostic symlink refused: {path}")
            if path.is_file():
                output = target / path.relative_to(source) if source.is_dir() else target
                output.parent.mkdir(parents=True, exist_ok=True)
                expected = sha(path)
                shutil.copy2(path, output)
                if sha(path) != expected or sha(output) != expected:
                    raise RuntimeError(f"Diagnostic copy changed concurrently: {path}")
                manifests[str(path)] = expected

    for name in [
        "Cargo.toml",
        "Cargo.lock",
        "rust-toolchain.toml",
        "crates",
        "vendor/cryoglyph-0.1.0",
        "vendor/png-0.18.1",
    ]:
        copy_tree(prior / "application" / name, application / name, prior)
    iced_winit = destination / "iced_winit-0.14.1"
    copy_tree(prior / "iced_winit-0.14.1", iced_winit, prior)
    registry = (
        ROOT
        / ".cache/ox/cargo-home/registry/src/index.crates.io-1949cf8c6b5b557f/iced_tiny_skia-0.14.1"
    )
    tiny = destination / "iced_tiny_skia-0.14.1"
    copy_tree(registry, tiny, ROOT)
    (OUT / "segments-source-inputs.json").write_text(json.dumps(manifests, indent=2) + "\n")
    edit(
        application / "Cargo.toml",
        'iced_winit = { path = "../iced_winit-0.14.1" }',
        'iced_winit = { path = "../iced_winit-0.14.1" }\niced_tiny_skia = { path = "../iced_tiny_skia-0.14.1" }',
        "segments-root-manifest",
    )
    manifest = iced_winit / "Cargo.toml"
    edit(
        manifest,
        "[dependencies.iced_debug]",
        """[dependencies.iced_tiny_skia]
path = "../iced_tiny_skia-0.14.1"
default-features = false

[dependencies.iced_debug]""",
        "segments-winit-manifest",
    )
    lib = tiny / "src/lib.rs"
    before = lib.read_text()
    (OUT / "segments-tiny-lib.before").write_text(before)
    lib.write_text(
        before
        + """

/// Diagnostic-only storage drained after the outer client timer has stopped.
#[doc(hidden)]
#[allow(missing_docs)]
pub mod f0_measure {
    #![forbid(unsafe_code)]
    use std::{cell::RefCell, time::Duration};

    pub struct Segments {
        pub buffer: Duration,
        pub raster: Option<Duration>,
        pub present: Option<Duration>,
        pub buffer_ok: bool,
        pub success: bool,
    }

    std::thread_local! {
        static CURRENT: RefCell<Option<Segments>> = const { RefCell::new(None) };
    }

    pub fn record(value: Segments) {
        CURRENT.with(|slot| { *slot.borrow_mut() = Some(value); });
    }

    pub fn take() -> Option<Segments> {
        CURRENT.with(RefCell::take)
    }
}
"""
    )
    compositor = tiny / "src/window/compositor.rs"
    old = """    let mut buffer = surface
        .window
        .buffer_mut()
        .map_err(|_| compositor::SurfaceError::Lost)?;

    let last_layers = {"""
    new = """    let f0_enabled = std::env::var_os("OX_F0_MEASURE").as_deref()
        == Some(std::ffi::OsStr::new("1"));
    let f0_buffer_start = f0_enabled.then(std::time::Instant::now);
    let f0_buffer_result = surface.window.buffer_mut()
        .map_err(|_| compositor::SurfaceError::Lost);
    let f0_buffer_elapsed = f0_buffer_start.map(|start| start.elapsed());
    let mut buffer = match f0_buffer_result {
        Ok(buffer) => buffer,
        Err(error) => {
            if let Some(buffer) = f0_buffer_elapsed {
                crate::f0_measure::record(crate::f0_measure::Segments {
                    buffer, raster: None, present: None, buffer_ok: false, success: false,
                });
            }
            return Err(error);
        }
    };
    let f0_raster_start = f0_enabled.then(std::time::Instant::now);

    let last_layers = {"""
    edit(compositor, old, new, "segments-buffer-raster-start")
    edit(
        compositor,
        """    on_pre_present();
    buffer.present().map_err(|_| compositor::SurfaceError::Lost)
}""",
        """    on_pre_present();
    let f0_raster_elapsed = f0_raster_start.map(|start| start.elapsed());
    let f0_present_start = f0_enabled.then(std::time::Instant::now);
    let f0_present_result = buffer.present().map_err(|_| compositor::SurfaceError::Lost);
    let f0_present_elapsed = f0_present_start.map(|start| start.elapsed());
    if let Some(buffer) = f0_buffer_elapsed {
        crate::f0_measure::record(crate::f0_measure::Segments {
            buffer, raster: f0_raster_elapsed, present: f0_present_elapsed,
            buffer_ok: true, success: f0_present_result.is_ok(),
        });
    }
    f0_present_result
}""",
        "segments-raster-present-end",
    )
    winit = iced_winit / "src/lib.rs"
    edit(
        winit,
        """                            let elapsed_ms = ox_f0_start.elapsed().as_secs_f64() * 1000.0;
                            let unix_ns""",
        """                            let elapsed_ms = ox_f0_start.elapsed().as_secs_f64() * 1000.0;
                            let f0_segments = iced_tiny_skia::f0_measure::take();
                            let unix_ns""",
        "segments-total-drain",
    )
    anchor = """                                window.state.scale_factor()
                            );
                        }
                        match ox_f0_present_result {"""
    replacement = """                                window.state.scale_factor()
                            );
                            if let Some(parts) = f0_segments {
                                let raster_ms = parts.raster.map(|value| format!("{:.6}", value.as_secs_f64() * 1000.0)).unwrap_or_else(|| "unavailable".into());
                                let present_ms = parts.present.map(|value| format!("{:.6}", value.as_secs_f64() * 1000.0)).unwrap_or_else(|| "unavailable".into());
                                eprintln!(
                                    "OX_F0_CLIENT_SEGMENTS pid={} window={:?} unix_ns={} buffer_ms={:.6} raster_ms={} present_ms={} buffer_ok={} success={}",
                                    std::process::id(), id, unix_ns, parts.buffer.as_secs_f64() * 1000.0,
                                    raster_ms, present_ms, parts.buffer_ok, parts.success
                                );
                            }
                        }
                        match ox_f0_present_result {"""
    edit(winit, anchor, replacement, "segments-log-after-total")
    record = dict(
        root=str(destination),
        application=str(application),
        iced_winit=str(iced_winit),
        iced_tiny_skia=str(tiny),
        prior_application=original["application"],
        copied_sources_sha256=manifests,
        profile="unchanged dev; only tiny-skia opt-level=3",
    )
    (OUT / "segments-clone.json").write_text(json.dumps(record, indent=2) + "\n")
    print(
        json.dumps({key: value for key, value in record.items() if key != "copied_sources_sha256"}),
        flush=True,
    )


def build_segments():
    record = json.loads((OUT / "segments-clone.json").read_text())
    app = Path(record["application"])

    def metadata(name, cwd):
        destination = Path(record["root"]) / f"{name}.json"
        with destination.open("xb") as output, (OUT / f"{name}.log").open("xb") as error:
            result = subprocess.run(
                [checked_toolchain_binary("cargo"), "metadata", "--locked", "--offline", "--format-version=1"],
                cwd=cwd,
                env=ENV,
                stdout=output,
                stderr=error,
                check=False,
            )
        if result.returncode:
            raise RuntimeError(f"{name} failed: {result.returncode}")
        data = json.loads(destination.read_text())
        names = {
            package["id"]: f"{package['name']}@{package['version']}" for package in data["packages"]
        }
        nodes = {
            names[node["id"]]: dict(
                features=sorted(node["features"]),
                dependencies=sorted(names[value] for value in node["dependencies"]),
            )
            for node in data["resolve"]["nodes"]
        }
        (OUT / f"{name}-summary.json").write_text(
            json.dumps(
                dict(
                    raw_path=str(destination),
                    raw_sha256=sha(destination),
                    raw_bytes=destination.stat().st_size,
                    nodes=nodes,
                ),
                indent=2,
            )
            + "\n"
        )
        return nodes

    before = metadata("segments-metadata-before", Path(record["prior_application"]))
    if run("segments-build", ["cargo", "build", "--workspace", "--bins", "--offline"], app):
        sys.exit(1)
    after = metadata("segments-metadata-after", app)
    feature_changes = {
        name: dict(before=before.get(name), after=after.get(name))
        for name in before.keys() | after.keys()
        if before.get(name, {}).get("features") != after.get(name, {}).get("features")
    }
    package_changes = sorted(before.keys() ^ after.keys())
    edges = {
        name: dict(before=before[name]["dependencies"], after=after[name]["dependencies"])
        for name in before.keys() & after.keys()
        if before[name]["dependencies"] != after[name]["dependencies"]
    }
    (OUT / "segments-resolution-diff.json").write_text(
        json.dumps(
            dict(
                package_changes=package_changes, feature_changes=feature_changes, edge_changes=edges
            ),
            indent=2,
        )
        + "\n"
    )
    if package_changes or feature_changes or set(edges) != {"iced_winit@0.14.1"}:
        raise RuntimeError("Unexpected diagnostic graph change; do not measure")
    frozen = Path(record["root"]) / "frozen-segments"
    frozen.mkdir()
    binaries = {}
    for name in [
        "ox",
        "local-task",
        "task-oracle",
        "held-task-oracle",
        "local-agent",
        "local-oracle",
        "local-plugin",
    ]:
        source = app / "target/debug" / name
        shutil.copy2(source, frozen / name)
        binaries[name] = sha(frozen / name)
    baseline = json.loads((OUT / "x11-diagnostic-baseline-artifact.json").read_text())
    baseline.update(
        app_binary=str(frozen / "ox"),
        app_binary_sha256=binaries["ox"],
        clone_lock_sha256=sha(app / "Cargo.lock"),
        segment_source_root=record["root"],
        binary_sha256=binaries,
    )
    (OUT / "x11-segments-artifact.json").write_text(json.dumps(baseline, indent=2) + "\n")
    (OUT / "segments.Cargo.lock").write_bytes((app / "Cargo.lock").read_bytes())
    (OUT / "segments-lock.diff").write_text(
        "".join(
            difflib.unified_diff(
                (Path(record["prior_application"]) / "Cargo.lock").read_text().splitlines(True),
                (app / "Cargo.lock").read_text().splitlines(True),
                fromfile="baseline/Cargo.lock",
                tofile="segments/Cargo.lock",
            )
        )
    )
    print(
        json.dumps(
            dict(
                artifact=str(OUT / "x11-segments-artifact.json"),
                binary=str(frozen / "ox"),
                binary_sha256=binaries["ox"],
                graph_changes=edges,
            )
        ),
        flush=True,
    )


def build_candidate():
    prior = Path(json.loads((OUT / "clone.json").read_text())["root"])
    candidate = Path(tempfile.mkdtemp(prefix="ox-f0-candidate-20261201-"))
    app = candidate / "application"
    sources = {}
    selections = [
        "application/Cargo.toml",
        "application/Cargo.lock",
        "application/rust-toolchain.toml",
        "application/crates",
        "application/vendor/cryoglyph-0.1.0",
        "application/vendor/png-0.18.1",
        "iced_winit-0.14.1",
    ]
    for relative in selections:
        source = prior / relative
        current = source
        while True:
            if current.is_symlink():
                raise RuntimeError(f"Candidate source link refused: {current}")
            if current == prior:
                break
            current = current.parent
        paths = list(source.rglob("*")) if source.is_dir() else [source]
        for path in paths:
            if path.is_symlink():
                raise RuntimeError(f"Candidate source link refused: {path}")
            if path.is_file():
                target = candidate / path.relative_to(prior)
                target.parent.mkdir(parents=True, exist_ok=True)
                before = sha(path)
                shutil.copy2(path, target)
                if sha(path) != before or sha(target) != before:
                    raise RuntimeError(f"Concurrent candidate source mutation: {path}")
                sources[str(path)] = before
    manifest = app / "Cargo.toml"
    addition = "\n# Diagnostic candidate only; no original profile change.\n[profile.dev.package.iced_tiny_skia]\nopt-level = 3\n"
    original = manifest.read_text()
    manifest.write_text(original + addition)
    (OUT / "candidate-profile.diff").write_text(
        "".join(
            difflib.unified_diff(
                original.splitlines(True),
                manifest.read_text().splitlines(True),
                fromfile="baseline/Cargo.toml",
                tofile="candidate/Cargo.toml",
            )
        )
    )
    config = dict(
        root=str(candidate),
        application=str(app),
        prior_root=str(prior),
        source_inputs=sources,
        baseline_lock_sha256=sha(prior / "application/Cargo.lock"),
        manifest_sha256=sha(manifest),
        iced_winit_sha256=sha(candidate / "iced_winit-0.14.1/src/lib.rs"),
    )
    (OUT / "candidate-clone.json").write_text(json.dumps(config, indent=2) + "\n")
    print(f"CANDIDATE_CLONE={candidate}", flush=True)
    if run(
        "candidate-build", ["cargo", "build", "--workspace", "--bins", "--locked", "--offline"], app
    ):
        sys.exit(1)
    if sha(app / "Cargo.lock") != config["baseline_lock_sha256"]:
        raise RuntimeError("Candidate lock differs from baseline")
    raw = candidate / "metadata.json"
    with raw.open("xb") as output, (OUT / "candidate-metadata.log").open("xb") as error:
        result = subprocess.run(
            [checked_toolchain_binary("cargo"), "metadata", "--locked", "--offline", "--format-version=1"],
            cwd=app,
            env=ENV,
            stdout=output,
            stderr=error,
            check=False,
        )
    if result.returncode:
        raise RuntimeError("Candidate metadata failed")
    data = json.loads(raw.read_text())
    names = {
        package["id"]: f"{package['name']}@{package['version']}" for package in data["packages"]
    }
    nodes = {
        names[node["id"]]: dict(
            features=sorted(node["features"]),
            dependencies=sorted(names[value] for value in node["dependencies"]),
        )
        for node in data["resolve"]["nodes"]
    }
    baseline_nodes = json.loads((OUT / "segments-metadata-before-summary.json").read_text())[
        "nodes"
    ]
    changes = {
        name: dict(before=baseline_nodes.get(name), after=nodes.get(name))
        for name in nodes.keys() | baseline_nodes.keys()
        if nodes.get(name) != baseline_nodes.get(name)
    }
    (OUT / "candidate-resolution.json").write_text(
        json.dumps(
            dict(
                raw_path=str(raw),
                raw_sha256=sha(raw),
                raw_bytes=raw.stat().st_size,
                nodes=nodes,
                changes=changes,
                lock_identical=True,
            ),
            indent=2,
        )
        + "\n"
    )
    if changes:
        raise RuntimeError("Candidate package, feature or edge change")
    frozen = candidate / "frozen-candidate"
    frozen.mkdir()
    hashes = {}
    for name in [
        "ox",
        "local-task",
        "task-oracle",
        "held-task-oracle",
        "local-agent",
        "local-oracle",
        "local-plugin",
    ]:
        source = app / "target/debug" / name
        shutil.copy2(source, frozen / name)
        hashes[name] = sha(frozen / name)
    artifact = json.loads((OUT / "x11-diagnostic-baseline-artifact.json").read_text())
    artifact.update(
        app_binary=str(frozen / "ox"),
        app_binary_sha256=hashes["ox"],
        candidate_manifest_sha256=sha(manifest),
        clone_lock_sha256=sha(app / "Cargo.lock"),
        binary_sha256=hashes,
        candidate_root=str(candidate),
        change="profile.dev.package.iced_tiny_skia opt-level=3 only",
    )
    (OUT / "x11-candidate-artifact.json").write_text(json.dumps(artifact, indent=2) + "\n")
    (OUT / "candidate.Cargo.toml").write_bytes(manifest.read_bytes())
    (OUT / "candidate.Cargo.lock").write_bytes((app / "Cargo.lock").read_bytes())
    print(
        json.dumps(
            dict(
                artifact=str(OUT / "x11-candidate-artifact.json"),
                binary=str(frozen / "ox"),
                binary_sha256=hashes["ox"],
                metadata_changes=changes,
                lock_identical=True,
            )
        ),
        flush=True,
    )


def build_draw_diagnostic():
    prior = Path(json.loads((OUT / "segments-clone.json").read_text())["root"])
    clone = Path(tempfile.mkdtemp(prefix="ox-f0-draw-20261201-"))
    inputs = {}
    for relative in [
        "application/Cargo.toml",
        "application/Cargo.lock",
        "application/rust-toolchain.toml",
        "application/crates",
        "application/vendor/cryoglyph-0.1.0",
        "application/vendor/png-0.18.1",
        "iced_winit-0.14.1",
        "iced_tiny_skia-0.14.1",
    ]:
        source = prior / relative
        current = source
        while True:
            if current.is_symlink():
                raise RuntimeError(f"Draw diagnostic source link: {current}")
            if current == prior:
                break
            current = current.parent
        for path in list(source.rglob("*")) if source.is_dir() else [source]:
            if path.is_symlink():
                raise RuntimeError(f"Draw diagnostic link: {path}")
            if path.is_file():
                destination = clone / path.relative_to(prior)
                destination.parent.mkdir(parents=True, exist_ok=True)
                expected = sha(path)
                shutil.copy2(path, destination)
                if sha(path) != expected or sha(destination) != expected:
                    raise RuntimeError(f"Concurrent draw diagnostic input: {path}")
                inputs[str(path)] = expected
    app = clone / "application"
    tiny_lib = clone / "iced_tiny_skia-0.14.1/src/lib.rs"
    edit(
        tiny_lib,
        "    pub struct Segments {",
        """    #[derive(Default)]
    pub struct DrawBreakdown {
        pub total: Duration,
        pub setup: Duration,
        pub clear: Duration,
        pub clip: Duration,
        pub quads: Duration,
        pub primitives: Duration,
        pub images: Duration,
        pub text: Duration,
        pub trim: Duration,
        pub other: Duration,
        pub clear_calls: u64,
        pub clip_calls: u64,
        pub quad_calls: u64,
        pub primitive_calls: u64,
        pub image_calls: u64,
        pub text_calls: u64,
    }

    std::thread_local! {
        static DRAW: RefCell<Option<DrawBreakdown>> = const { RefCell::new(None) };
    }

    pub fn record_draw(value: DrawBreakdown) {
        DRAW.with(|slot| { *slot.borrow_mut() = Some(value); });
    }

    pub fn take_draw() -> Option<DrawBreakdown> {
        DRAW.with(RefCell::take)
    }

    pub struct Segments {
        pub draw: Option<DrawBreakdown>,
        pub hook: Option<Duration>,
        pub bookkeeping_other: Option<Duration>,""",
        "draw-storage",
    )
    text = tiny_lib.read_text()
    begin = text.index("    pub fn draw(\n")
    end = text.index("\n}\n\nimpl core::Renderer", begin)
    original_draw = text[begin:end]
    modified = original_draw.replace(
        """        let scale_factor = viewport.scale_factor();

        self.layers.flush();""",
        """        let f0_enabled = std::env::var_os("OX_F0_MEASURE").as_deref()
            == Some(std::ffi::OsStr::new("1"));
        let f0_started = f0_enabled.then(std::time::Instant::now);
        let mut f0_parts = f0_enabled.then(crate::f0_measure::DrawBreakdown::default);
        let scale_factor = viewport.scale_factor();

        self.layers.flush();
        if let (Some(parts), Some(start)) = (f0_parts.as_mut(), f0_started) {
            parts.setup = start.elapsed();
        }""",
        1,
    )
    modified = modified.replace(
        "            let path = tiny_skia::PathBuilder::from_rect(",
        "            let f0_clear_start = f0_enabled.then(std::time::Instant::now);\n            let path = tiny_skia::PathBuilder::from_rect(",
        1,
    )
    anchor = "\n            for layer in self.layers.iter() {"
    modified = modified.replace(
        anchor,
        """
            if let (Some(parts), Some(start)) = (f0_parts.as_mut(), f0_clear_start) {
                parts.clear += start.elapsed();
                parts.clear_calls += 1;
            }
"""
        + anchor,
        1,
    )
    for statement in [
        "engine::adjust_clip_mask(clip_mask, layer_bounds);",
        "engine::adjust_clip_mask(clip_mask, group_bounds);",
    ]:
        lines = modified.splitlines(True)
        output = []
        for line in lines:
            if line.strip() == statement:
                indent = line[: len(line) - len(line.lstrip())]
                output.append(indent + "let f0_mark = f0_enabled.then(std::time::Instant::now);\n")
                output.append(line)
                output.append(
                    indent + "if let (Some(parts), Some(start)) = (f0_parts.as_mut(), f0_mark) {\n"
                )
                output.append(indent + "    parts.clip += start.elapsed();\n")
                output.append(indent + "    parts.clip_calls += 1;\n")
                output.append(indent + "}\n")
            else:
                output.append(line)
        modified = "".join(output)
    for method, category in [
        ("draw_quad", "quads"),
        ("draw_primitive", "primitives"),
        ("draw_image", "images"),
        ("draw_text", "text"),
    ]:
        marker = f"self.engine.{method}("
        start = modified.index(marker)
        line_start = modified.rfind("\n", 0, start) + 1
        indent = modified[line_start:start]
        finish = modified.index(");", start) + 2
        call = modified[line_start:finish]
        counter = {"quads": "quad", "primitives": "primitive", "images": "image", "text": "text"}[
            category
        ]
        replacement = indent + "let f0_mark = f0_enabled.then(std::time::Instant::now);\n" + call
        replacement += (
            f"\n{indent}if let (Some(parts), Some(start)) = (f0_parts.as_mut(), f0_mark) {{\n"
        )
        replacement += f"{indent}    parts.{category} += start.elapsed();\n{indent}    parts.{counter}_calls += 1;\n{indent}}}"
        modified = modified[:line_start] + replacement + modified[finish:]
    modified = modified.replace(
        "        self.engine.trim();",
        """        let f0_trim_start = f0_enabled.then(std::time::Instant::now);
        self.engine.trim();
        if let (Some(mut parts), Some(start), Some(total)) = (f0_parts, f0_trim_start, f0_started) {
            parts.trim = start.elapsed();
            parts.total = total.elapsed();
            parts.other = parts.total.saturating_sub(parts.setup + parts.clear + parts.clip
                + parts.quads + parts.primitives + parts.images + parts.text + parts.trim);
            crate::f0_measure::record_draw(parts);
        }""",
        1,
    )
    if modified == original_draw:
        raise RuntimeError("Draw diagnostic insertion failed")
    (OUT / "draw-renderer.before").write_text(original_draw)
    (OUT / "draw-renderer.diff").write_text(
        "".join(difflib.unified_diff(original_draw.splitlines(True), modified.splitlines(True)))
    )
    tiny_lib.write_text(text[:begin] + modified + text[end:])
    compositor = clone / "iced_tiny_skia-0.14.1/src/window/compositor.rs"
    edit(
        compositor,
        "    let f0_buffer_start = f0_enabled.then(std::time::Instant::now);",
        """    if f0_enabled { let _ = crate::f0_measure::take_draw(); }
    let f0_buffer_start = f0_enabled.then(std::time::Instant::now);""",
        "draw-clear-stale-record",
    )
    edit(
        compositor,
        "                    buffer, raster: None, present: None, buffer_ok: false, success: false,",
        """                    buffer, raster: None, present: None, buffer_ok: false, success: false,
                    draw: None, hook: None, bookkeeping_other: None,""",
        "draw-buffer-error",
    )
    edit(
        compositor,
        "    on_pre_present();\n    let f0_raster_elapsed",
        """    let f0_hook_start = f0_enabled.then(std::time::Instant::now);
    on_pre_present();
    let f0_hook_elapsed = f0_hook_start.map(|start| start.elapsed());
    let f0_raster_elapsed""",
        "draw-hook",
    )
    edit(
        compositor,
        "    let f0_present_start = f0_enabled.then(std::time::Instant::now);",
        """    let f0_draw = if f0_enabled { crate::f0_measure::take_draw() } else { None };
    let f0_bookkeeping = f0_raster_elapsed.map(|raster| raster.saturating_sub(
        f0_draw.as_ref().map(|draw| draw.total).unwrap_or_default()
        + f0_hook_elapsed.unwrap_or_default()));
    let f0_present_start = f0_enabled.then(std::time::Instant::now);""",
        "draw-bookkeeping",
    )
    edit(
        compositor,
        "            buffer_ok: true, success: f0_present_result.is_ok(),",
        """            buffer_ok: true, success: f0_present_result.is_ok(),
            draw: f0_draw, hook: f0_hook_elapsed, bookkeeping_other: f0_bookkeeping,""",
        "draw-record",
    )
    winit = clone / "iced_winit-0.14.1/src/lib.rs"
    anchor = """                            if let Some(parts) = f0_segments {
                                let raster_ms"""
    new = """                            if let Some(parts) = f0_segments {
                                let hook_ms = parts.hook.map(|value| format!("{:.6}", value.as_secs_f64() * 1000.0)).unwrap_or_else(|| "unavailable".into());
                                let bookkeeping_ms = parts.bookkeeping_other.map(|value| format!("{:.6}", value.as_secs_f64() * 1000.0)).unwrap_or_else(|| "unavailable".into());
                                eprintln!("OX_F0_CLIENT_RASTER_PARENT pid={} window={:?} unix_ns={} hook_ms={} bookkeeping_other_ms={} draw_called={}", std::process::id(), id, unix_ns, hook_ms, bookkeeping_ms, parts.draw.is_some());
                                if let Some(draw) = parts.draw {
                                    eprintln!("OX_F0_CLIENT_DRAW pid={} window={:?} unix_ns={} total_ms={:.6} setup_ms={:.6} clear_ms={:.6} clip_ms={:.6} quads_ms={:.6} primitives_ms={:.6} images_ms={:.6} text_ms={:.6} trim_ms={:.6} other_ms={:.6} clear_calls={} clip_calls={} quad_calls={} primitive_calls={} image_calls={} text_calls={}",
                                        std::process::id(), id, unix_ns, draw.total.as_secs_f64()*1000.0,
                                        draw.setup.as_secs_f64()*1000.0, draw.clear.as_secs_f64()*1000.0,
                                        draw.clip.as_secs_f64()*1000.0, draw.quads.as_secs_f64()*1000.0,
                                        draw.primitives.as_secs_f64()*1000.0, draw.images.as_secs_f64()*1000.0,
                                        draw.text.as_secs_f64()*1000.0, draw.trim.as_secs_f64()*1000.0,
                                        draw.other.as_secs_f64()*1000.0, draw.clear_calls, draw.clip_calls,
                                        draw.quad_calls, draw.primitive_calls, draw.image_calls, draw.text_calls);
                                }
                                let raster_ms"""
    edit(winit, anchor, new, "draw-log-after-total")
    (OUT / "draw-clone.json").write_text(
        json.dumps(
            dict(root=str(clone), input_sha256=inputs, application=str(app), prior_root=str(prior)),
            indent=2,
        )
        + "\n"
    )
    print(f"DRAW_CLONE={clone}", flush=True)
    if run("draw-build", ["cargo", "build", "--workspace", "--bins", "--locked", "--offline"], app):
        sys.exit(1)
    if sha(app / "Cargo.lock") != sha(prior / "application/Cargo.lock"):
        raise RuntimeError("Draw diagnostic lock changed")
    frozen = clone / "frozen-draw"
    frozen.mkdir()
    hashes = {}
    for name in [
        "ox",
        "local-task",
        "task-oracle",
        "held-task-oracle",
        "local-agent",
        "local-oracle",
        "local-plugin",
    ]:
        shutil.copy2(app / "target/debug" / name, frozen / name)
        hashes[name] = sha(frozen / name)
    artifact = json.loads((OUT / "x11-diagnostic-baseline-artifact.json").read_text())
    artifact.update(
        app_binary=str(frozen / "ox"),
        app_binary_sha256=hashes["ox"],
        draw_source_root=str(clone),
        clone_lock_sha256=sha(app / "Cargo.lock"),
        binary_sha256=hashes,
    )
    (OUT / "x11-draw-artifact.json").write_text(json.dumps(artifact, indent=2) + "\n")
    print(
        json.dumps(
            dict(
                artifact=str(OUT / "x11-draw-artifact.json"),
                binary=str(frozen / "ox"),
                sha256=hashes["ox"],
            )
        ),
        flush=True,
    )


def build_union_candidate():
    prior = Path(json.loads((OUT / "clone.json").read_text())["root"])
    clone = Path(tempfile.mkdtemp(prefix="ox-f0-union-20261201-"))
    registry = (
        ROOT
        / ".cache/ox/cargo-home/registry/src/index.crates.io-1949cf8c6b5b557f/iced_tiny_skia-0.14.1"
    )
    inputs = {}
    selections = [
        (prior / name, clone / name, prior)
        for name in [
            "application/Cargo.toml",
            "application/Cargo.lock",
            "application/rust-toolchain.toml",
            "application/crates",
            "application/vendor/cryoglyph-0.1.0",
            "application/vendor/png-0.18.1",
            "iced_winit-0.14.1",
        ]
    ]
    selections.append((registry, clone / "iced_tiny_skia-0.14.1", ROOT))
    for source, destination, allowed in selections:
        current = source
        while True:
            if current.is_symlink():
                raise RuntimeError(f"Union source link: {current}")
            if current == allowed:
                break
            current = current.parent
        for path in list(source.rglob("*")) if source.is_dir() else [source]:
            if path.is_symlink():
                raise RuntimeError(f"Union source link: {path}")
            if path.is_file():
                target = destination / path.relative_to(source) if source.is_dir() else destination
                target.parent.mkdir(parents=True, exist_ok=True)
                expected = sha(path)
                shutil.copy2(path, target)
                if sha(path) != expected or sha(target) != expected:
                    raise RuntimeError(f"Concurrent union source mutation: {path}")
                inputs[str(path)] = expected
    app = clone / "application"
    edit(
        app / "Cargo.toml",
        'iced_winit = { path = "../iced_winit-0.14.1" }',
        'iced_winit = { path = "../iced_winit-0.14.1" }\niced_tiny_skia = { path = "../iced_tiny_skia-0.14.1" }',
        "union-manifest",
    )
    source = clone / "iced_tiny_skia-0.14.1/src/window/compositor.rs"
    original = source.read_text()
    grouped = """        let damage = damage::group(
            damage,
            Rectangle::with_size(viewport.logical_size()),
        );"""
    replacement = """        let damage = f0_union_grouped_damage(damage::group(
            damage,
            Rectangle::with_size(viewport.logical_size()),
        ));"""
    if original.count(grouped) != 1:
        raise RuntimeError("Expected one grouped damage site")
    helper = """
// Diagnostic only: group() has already clipped every region to the viewport.
// The bounding rectangle covers every region and may repaint gaps between them.
fn f0_union_grouped_damage(damage: Vec<Rectangle>) -> Vec<Rectangle> {
    if damage.len() > 1 {
        let bounds = damage.iter().skip(1).fold(damage[0], |bounds, region| bounds.union(region));
        vec![bounds]
    } else {
        damage
    }
}

#[cfg(test)]
mod f0_union_tests {
    use super::*;

    fn rect(x: f32, y: f32, width: f32, height: f32) -> Rectangle {
        Rectangle { x, y, width, height }
    }

    #[test]
    fn f0_union_damage_geometry() {
        assert!(f0_union_grouped_damage(Vec::new()).is_empty());
        let one = rect(10.0, 20.0, 30.0, 40.0);
        assert_eq!(f0_union_grouped_damage(vec![one]), vec![one]);
        let cases = [
            (vec![rect(0.0, 0.0, 10.0, 10.0), rect(800.0, 600.0, 10.0, 10.0)], rect(0.0, 0.0, 810.0, 610.0)),
            (vec![rect(10.0, 10.0, 20.0, 20.0), rect(20.0, 20.0, 20.0, 20.0)], rect(10.0, 10.0, 30.0, 30.0)),
        ];
        for (regions, expected) in cases {
            let result = f0_union_grouped_damage(regions.clone());
            assert_eq!(result, vec![expected]);
            for region in regions {
                assert_eq!(result[0].intersection(&region), Some(region));
            }
        }
        let viewport = rect(0.0, 0.0, 900.0, 700.0);
        let grouped = damage::group(vec![rect(-10.0, -20.0, 30.0, 40.0),
            rect(880.0, 680.0, 40.0, 40.0), rect(1000.0, 1000.0, 5.0, 5.0)], viewport);
        assert_eq!(grouped.len(), 2);
        let result = f0_union_grouped_damage(grouped.clone());
        assert_eq!(result.len(), 1);
        assert_eq!(result[0].intersection(&viewport), Some(result[0]));
        for region in grouped {
            assert_eq!(result[0].intersection(&region), Some(region));
        }
    }
}
"""
    source.write_text(original.replace(grouped, replacement, 1) + helper)
    (OUT / "union-compositor.diff").write_text(
        "".join(
            difflib.unified_diff(
                original.splitlines(True),
                source.read_text().splitlines(True),
                fromfile="registry/compositor.rs",
                tofile="union/compositor.rs",
            )
        )
    )
    (OUT / "union-clone.json").write_text(
        json.dumps(
            dict(
                root=str(clone),
                source_inputs=inputs,
                profile="baseline unchanged",
                compositor_sha256=sha(source),
            ),
            indent=2,
        )
        + "\n"
    )
    print(f"UNION_CLONE={clone}", flush=True)
    if run("union-build", ["cargo", "build", "--workspace", "--bins", "--offline"], app):
        sys.exit(1)
    frozen = clone / "frozen-union"
    frozen.mkdir()
    binaries = {}
    for name in [
        "ox",
        "local-task",
        "task-oracle",
        "held-task-oracle",
        "local-agent",
        "local-oracle",
        "local-plugin",
    ]:
        shutil.copy2(app / "target/debug" / name, frozen / name)
        binaries[name] = sha(frozen / name)
    raw = clone / "metadata.json"
    with raw.open("xb") as output, (OUT / "union-metadata.log").open("xb") as errors:
        result = subprocess.run(
            [checked_toolchain_binary("cargo"), "metadata", "--locked", "--offline", "--format-version=1"],
            cwd=app,
            env=ENV,
            stdout=output,
            stderr=errors,
            check=False,
        )
    if result.returncode:
        raise RuntimeError("Union metadata failed")
    data = json.loads(raw.read_text())
    names = {
        package["id"]: f"{package['name']}@{package['version']}" for package in data["packages"]
    }
    nodes = {
        names[node["id"]]: dict(
            features=sorted(node["features"]),
            dependencies=sorted(names[value] for value in node["dependencies"]),
        )
        for node in data["resolve"]["nodes"]
    }
    before = json.loads((OUT / "segments-metadata-before-summary.json").read_text())["nodes"]
    changes = {
        name: dict(before=before.get(name), after=nodes.get(name))
        for name in before.keys() | nodes.keys()
        if before.get(name) != nodes.get(name)
    }
    (OUT / "union-resolution.json").write_text(
        json.dumps(
            dict(
                raw_path=str(raw),
                raw_sha256=sha(raw),
                nodes=nodes,
                changes=changes,
                lock_sha256=sha(app / "Cargo.lock"),
            ),
            indent=2,
        )
        + "\n"
    )
    if changes:
        raise RuntimeError("Unexpected union graph/features change")
    artifact = json.loads((OUT / "x11-diagnostic-baseline-artifact.json").read_text())
    artifact.update(
        app_binary=str(frozen / "ox"),
        app_binary_sha256=binaries["ox"],
        binary_sha256=binaries,
        clone_lock_sha256=sha(app / "Cargo.lock"),
        union_compositor_sha256=sha(source),
        union_root=str(clone),
    )
    (OUT / "x11-union-artifact.json").write_text(json.dumps(artifact, indent=2) + "\n")
    (OUT / "union-lock.diff").write_text(
        "".join(
            difflib.unified_diff(
                (prior / "application/Cargo.lock").read_text().splitlines(True),
                (app / "Cargo.lock").read_text().splitlines(True),
            )
        )
    )
    print(
        json.dumps(
            dict(
                artifact=str(OUT / "x11-union-artifact.json"),
                binary=str(frozen / "ox"),
                sha256=binaries["ox"],
                graph_changes=changes,
            )
        ),
        flush=True,
    )
    sys.exit(
        run(
            "union-geometry-test",
            [
                "cargo",
                "test",
                "-p",
                "iced_tiny_skia",
                "--lib",
                "--locked",
                "--offline",
                "f0_union_damage_geometry",
                "--",
                "--nocapture",
            ],
            app,
        )
    )


if __name__ == "__main__":
    {
        "prepare": prepare,
        "check-native": check_native,
        "finalize": finalize,
        "prepare-segments": prepare_segments,
        "build-segments": build_segments,
        "build-candidate": build_candidate,
        "build-draw": build_draw_diagnostic,
        "build-union": build_union_candidate,
    }[sys.argv[1]]()
