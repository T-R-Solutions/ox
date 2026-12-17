#!/usr/bin/env python3
"""Offline variant builds; shared Cargo target only, immutable frozen outputs."""

import difflib
import hashlib
import json
import os
import shutil
import stat
import subprocess
import sys
import time
from contextlib import ExitStack, contextmanager
from pathlib import Path

OUT = Path(__file__).resolve().parent
TASK = OUT.parents[1]
REPO = TASK.parents[2]
ROOT = Path(json.loads((OUT / "location.json").read_text())["root"])
TARGET = Path("/tmp/ox-f0-union-20261201-0ghmbk1h/application/target")
ENV = dict(os.environ, CARGO_HOME=str(REPO / ".cache/ox/cargo-home"), CARGO_TARGET_DIR=str(TARGET))
for key in ["RUSTFLAGS", "RUSTC_WRAPPER", "RUSTC_WORKSPACE_WRAPPER"]:
    if not (not ENV.get(key)):
        raise AssertionError(key)

# Own partial reservations remain visible on failure; this is not a transaction.
_reserved_outputs = {}
_written_outputs = set()
_reserved_directories = set()


@contextmanager
def reserve_outputs(paths, directories=()):
    paths = list(dict.fromkeys(paths))
    directories = list(dict.fromkeys(directories))
    for path in [*directories, *paths]:
        owned = path in _reserved_outputs or path in _reserved_directories
        if not owned and os.path.lexists(path):
            raise FileExistsError(f"Preserving existing producer output: {path}")
    with ExitStack() as stack:
        for directory in directories:
            if directory not in _reserved_directories:
                directory.mkdir(mode=0o700, exist_ok=False)
                _reserved_directories.add(directory)
                stack.callback(_reserved_directories.discard, directory)
        for path in paths:
            if path not in _reserved_outputs:
                _reserved_outputs[path] = stack.enter_context(path.open("x+b"))
                stack.callback(_reserved_outputs.pop, path)
                stack.callback(_written_outputs.discard, path)
        yield


def claim_output(path):
    if path in _written_outputs:
        raise FileExistsError(f"Producer output already written in this attempt: {path}")
    _written_outputs.add(path)
    return _reserved_outputs[path]


def write_output(path, data):
    with reserve_outputs([path]):
        stream = claim_output(path)
        stream.write(data.encode() if isinstance(data, str) else data)
        stream.flush()


def copy_output(source, destination):
    with reserve_outputs([destination]):
        stream = claim_output(destination)
        with source.open("rb") as original:
            info = os.fstat(original.fileno())
            shutil.copyfileobj(original, stream)
        stream.flush()
        os.fchmod(stream.fileno(), stat.S_IMODE(info.st_mode))
        os.utime(stream.fileno(), ns=(info.st_atime_ns, info.st_mtime_ns))


def digest(path):
    if not (not path.is_symlink() and path.is_file()):
        raise AssertionError(path)
    return hashlib.sha256(path.read_bytes()).hexdigest()


def save(path, value):
    write_output(path, json.dumps(value, indent=2) + "\n")


def run(variant, label, args, required=True):
    app = ROOT / variant / "application"
    start = time.monotonic()
    log_path = OUT / f"{variant}-{label}.log"
    receipt = OUT / f"{variant}-{label}.json"
    with reserve_outputs([log_path, receipt]):
        log = claim_output(log_path)
        p = subprocess.run(args, cwd=app, env=ENV, stdout=log, stderr=subprocess.STDOUT)
        log.flush()
        record = dict(
            command=args,
            cwd=str(app),
            env={
                k: ENV.get(k) for k in ["CARGO_HOME", "CARGO_TARGET_DIR", "RUSTFLAGS", "RUSTC_WRAPPER"]
            },
            exit=p.returncode,
            elapsed_seconds=time.monotonic() - start,
        )
        save(receipt, record)
    print(json.dumps(record), flush=True)
    if required and p.returncode:
        raise RuntimeError(label + " failed")
    return p.returncode


def instrument_native_body(variant):
    path = ROOT / variant / "application/crates/ox-app/tests/desktop.rs"
    before = path.read_text()
    anchor = "fn launch() -> Result<(App, RustConnection, Window)> {"
    helper = 'fn f0_native_binary() -> std::path::PathBuf {\n    std::env::var_os("OX_F0_BINARY")\n        .map(std::path::PathBuf::from)\n        .unwrap_or_else(|| std::path::PathBuf::from(env!("CARGO_BIN_EXE_ox")))\n}\n'
    if not (before.count(anchor) == 1):
        raise AssertionError
    after = before.replace(anchor, helper + anchor).replace(
        'launch_binary(std::path::Path::new(env!("CARGO_BIN_EXE_ox")))',
        "launch_binary(&f0_native_binary())",
    )
    old = 'let built = std::path::Path::new(env!("CARGO_BIN_EXE_ox"))\n        .parent()'
    new = (
        "let native_binary = f0_native_binary();\n    let built = native_binary\n        .parent()"
    )
    if not (after.count(old) == 1):
        raise AssertionError
    after = after.replace(old, new)
    path.write_text(after)
    run(variant, "native-format", ["rustfmt", "--edition", "2024", str(path)])
    write_output(OUT / f"{variant}-native.diff",
        "".join(
            difflib.unified_diff(
                before.splitlines(True),
                path.read_text().splitlines(True),
                fromfile="canonical/desktop.rs",
                tofile="clone/desktop.rs",
            )
        )
    )


def patch_union_body():
    path = ROOT / "C/iced_tiny_skia-0.14.0/src/window/compositor.rs"
    before = path.read_text()
    anchor = """        let damage = damage::group(
            damage,
            Rectangle::with_size(viewport.logical_size()),
        );"""
    if not (before.count(anchor) == 1):
        raise AssertionError
    after = before.replace(
        anchor,
        anchor.replace("damage::group(", "f0_union_grouped_damage(damage::group(").replace(
            "        );", "        ));"
        ),
    )
    after += """
// group() has already clipped each region; repaint the gaps in one draw.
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
    fn rect(x:f32,y:f32,width:f32,height:f32)->Rectangle { Rectangle{x,y,width,height} }
    #[test]
    fn f0_union_damage_geometry() {
        assert!(f0_union_grouped_damage(Vec::new()).is_empty());
        let one=rect(10.0,20.0,30.0,40.0);
        assert_eq!(f0_union_grouped_damage(vec![one]),vec![one]);
        for (regions,expected) in [
            (vec![rect(0.0,0.0,10.0,10.0),rect(800.0,600.0,10.0,10.0)],rect(0.0,0.0,810.0,610.0)),
            (vec![rect(10.0,10.0,20.0,20.0),rect(20.0,20.0,20.0,20.0)],rect(10.0,10.0,30.0,30.0)),
            (vec![rect(0.25,0.5,10.5,12.25),rect(70.75,60.25,29.25,39.75)],rect(0.25,0.5,99.75,99.5)),
        ] {
            let result=f0_union_grouped_damage(regions.clone());
            assert_eq!(result,vec![expected]);
            for region in regions { assert_eq!(result[0].intersection(&region),Some(region)); }
        }
        for viewport in [rect(0.0,0.0,900.0,700.0),rect(0.0,0.0,100.25,80.5)] {
            let grouped=damage::group(vec![rect(-10.0,-20.0,30.0,40.0),
                rect(viewport.width-10.25,viewport.height-10.5,40.0,40.0),
                rect(1000.0,1000.0,5.0,5.0)],viewport);
            assert_eq!(grouped.len(),2);
            let result=f0_union_grouped_damage(grouped.clone());
            assert_eq!(result,vec![viewport]);
            for region in grouped { assert_eq!(result[0].intersection(&region),Some(region)); }
        }
        assert!(f0_union_grouped_damage(damage::group(vec![rect(200.0,200.0,5.0,5.0)],rect(0.0,0.0,100.0,100.0))).is_empty());
    }
}
"""
    path.write_text(after)
    run("C", "union-format", ["rustfmt", "--edition", "2024", str(path)])
    write_output(OUT / "union-compositor.diff",
        "".join(
            difflib.unified_diff(
                before.splitlines(True),
                path.read_text().splitlines(True),
                fromfile="upstream-0.14.0/compositor.rs",
                tofile="candidate/compositor.rs",
            )
        )
    )


def build_body(variant):
    app = ROOT / variant / "application"
    lock_before = (app / "Cargo.lock").read_text()
    run(variant, "resolve", ["cargo", "update", "-p", "iced_tiny_skia", "--offline"])
    write_output(OUT / f"{variant}-lock.diff",
        "".join(
            difflib.unified_diff(
                lock_before.splitlines(True), (app / "Cargo.lock").read_text().splitlines(True)
            )
        )
    )
    run(
        variant,
        "metadata",
        [
            "cargo",
            "metadata",
            "--format-version",
            "1",
            "--filter-platform",
            "x86_64-unknown-linux-gnu",
            "--locked",
            "--offline",
        ],
    )
    run(variant, "build", ["cargo", "build", "--workspace", "--bins", "--locked", "--offline"])
    frozen = ROOT / variant / "frozen"
    names = [
        "ox",
        "local-task",
        "task-oracle",
        "held-task-oracle",
        "local-agent",
        "local-oracle",
        "local-plugin",
    ]
    hashes = {}
    for name in names:
        source = TARGET / "debug" / name
        original = digest(source)
        copy_output(source, frozen / name)
        if not (original == digest(frozen / name) == digest(source)):
            raise AssertionError
        hashes[name] = original
    instrument_native(variant)
    run(
        variant,
        "native-compile",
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
    )
    rows = [
        json.loads(x)
        for x in (OUT / f"{variant}-native-compile.log").read_text().splitlines()
        if x.startswith("{")
    ]
    binary = next(
        Path(x["executable"])
        for x in rows
        if x.get("reason") == "compiler-artifact"
        and x.get("executable")
        and x["target"]["name"] == "desktop"
    )
    copy_output(binary, frozen / "native-desktop")
    collector = TASK / "client/x11-union-artifact.json"
    old = json.loads(collector.read_text())
    if not (digest(Path(old["test_binary"])) == old["test_binary_sha256"]):
        raise AssertionError
    artifact = dict(
        variant=variant,
        application=str(app),
        app_binary=str(frozen / "ox"),
        app_binary_sha256=hashes["ox"],
        native_app_binary=str(frozen / "ox"),
        native_app_binary_sha256=hashes["ox"],
        native_test_binary=str(frozen / "native-desktop"),
        native_test_binary_sha256=digest(frozen / "native-desktop"),
        native_env={"OX_F0_BINARY": str(frozen / "ox")},
        test_binary=old["test_binary"],
        test_binary_sha256=old["test_binary_sha256"],
        binary_sha256=hashes,
        wayland_helpers={
            name: {"path": str(frozen / name), "sha256": hashes[name]}
            for name in ("local-task", "task-oracle", "held-task-oracle")
        },
        clone_lock_sha256=digest(app / "Cargo.lock"),
        native_source_sha256=digest(app / "crates/ox-app/tests/desktop.rs"),
        profile="unchanged baseline dev; tiny-skia opt-level=3; no optimized dependency profile",
        instrument="same iced_winit total timer, app geometry; baseline collector reused; native binary selection only",
    )
    save(OUT / f"{variant}-artifact.json", artifact)
    print("FROZEN " + str(OUT / f"{variant}-artifact.json"), flush=True)


def native_outputs(variant):
    return [OUT / f"{variant}-{name}" for name in (
        "native-format.log", "native-format.json", "native.diff"
    )]


def build_outputs(variant):
    records = [OUT / f"{variant}-{label}.{suffix}" for label in (
        "resolve", "metadata", "build", "native-compile"
    ) for suffix in ("log", "json")]
    records += [OUT / f"{variant}-lock.diff", *native_outputs(variant), OUT / f"{variant}-artifact.json"]
    records += [ROOT / variant / "frozen" / name for name in (
        "ox", "local-task", "task-oracle", "held-task-oracle", "local-agent", "local-oracle",
        "local-plugin", "native-desktop"
    )]
    return records


def instrument_native(variant):
    with reserve_outputs(native_outputs(variant)):
        instrument_native_body(variant)


def patch_union():
    with reserve_outputs([OUT / name for name in (
        "C-union-format.log", "C-union-format.json", "union-compositor.diff"
    )]):
        patch_union_body()


def build(variant):
    with reserve_outputs(build_outputs(variant), [ROOT / variant / "frozen"]):
        build_body(variant)


if __name__ == "__main__":
    if sys.argv[1:] == ["patch"]:
        patch_union()
    else:
        variants = sys.argv[1:]
        if len(set(variants)) != len(variants) or any(variant not in "ABC" or len(variant) != 1 for variant in variants):
            raise ValueError("Expected distinct A/B/C variants")
        with reserve_outputs(
            [path for variant in variants for path in build_outputs(variant)],
            [ROOT / variant / "frozen" for variant in variants],
        ):
            for variant in variants:
                build(variant)
