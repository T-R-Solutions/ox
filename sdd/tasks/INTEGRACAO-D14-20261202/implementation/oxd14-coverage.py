import runpy
import shlex
from pathlib import Path

builder_path = Path(__file__).absolute().with_name("oxd14-build.py")
if not builder_path.is_file() or builder_path.resolve() != builder_path:
    raise ValueError("Expected the regular versioned builder next to this script")
_build_namespace = runpy.run_path(str(builder_path), run_name="module")
globals().update(_build_namespace)
APP = _build_namespace["APP"]
ENV = _build_namespace["ENV"]
OUT = _build_namespace["OUT"]
run = _build_namespace["run"]
save = _build_namespace["save"]
env = ENV.copy()
target = APP / "target/ox-d14-coverage"
env.update(
    CARGO_TARGET_DIR=str(target),
    CARGO_LLVM_COV_TARGET_DIR=str(target),
    CARGO_BUILD_JOBS="2",
    LLVM_COV="/home/rodrigo/.rustup/toolchains/1.99.1-x86_64-unknown-linux-gnu/lib/rustlib/x86_64-unknown-linux-gnu/bin/llvm-cov",
    LLVM_PROFDATA="/home/rodrigo/.rustup/toolchains/1.99.1-x86_64-unknown-linux-gnu/lib/rustlib/x86_64-unknown-linux-gnu/bin/llvm-profdata",
    OX_F0_OFFSCREEN_OUT=str(OUT / "coverage-rendered"),
    OX_F0_OFFSCREEN_FONT=str(APP / "vendor/cryoglyph-0.1.0/examples/Inter-Bold.ttf"),
    OX_F0_OFFSCREEN_STRATEGY="grouped",
    OX_F0_SVG_ASSETS=str(APP / "crates/ox-ui/assets/identity"),
    OX_F0_SVG_OUT=str(OUT / "coverage-svg"),
    OX_F0_SVG_CONTROL=str(OUT / "raster-svg-control"),
)
env.pop("OX_F0_SVG_TEXT_SUPPORTED", None)
allowed = {
    "RUSTFLAGS",
    "RUSTDOCFLAGS",
    "LLVM_PROFILE_FILE",
    "CARGO_INCREMENTAL",
    "CARGO_LLVM_COV",
    "CARGO_LLVM_COV_SHOW_ENV",
    "CARGO_LLVM_COV_TARGET_DIR",
    "CARGO_TARGET_DIR",
    "RUSTC_WRAPPER",
    "CARGO_LLVM_COV_BUILD_DIR",
    "__CARGO_LLVM_COV_RUSTC_WRAPPER",
    "__CARGO_LLVM_COV_RUSTC_WRAPPER_RUSTFLAGS",
    "__CARGO_LLVM_COV_RUSTC_WRAPPER_CRATE_NAMES",
}
text = run(
    "coverage-show-env",
    [
        "cargo",
        "llvm-cov",
        "show-env",
        "--export-prefix",
        "--dep-coverage",
        "iced_tiny_skia,tiny-skia",
    ],
    env=env,
)
for line in text.splitlines():
    words = shlex.split(line)
    if not (len(words) == 2 and words[0] == "export"):
        raise AssertionError(line)
    key, value = words[1].split("=", 1)
    if key not in allowed:
        raise AssertionError(key)
    env[key] = value
save(
    "coverage-instrument-environment.json",
    {
        k: v
        for k, v in env.items()
        if k in allowed
        or k.startswith("OX_F0_")
        or k in ["LLVM_COV", "LLVM_PROFDATA", "CARGO_HOME", "CARGO_BUILD_JOBS", "TMPDIR"]
    },
)
run(
    "coverage-build-bins",
    ["cargo", "build", "--workspace", "--bins", "--locked", "--offline"],
    env=env,
)
# The show-env instruments child helper binaries; llvm-cov manages its own wrapper/flags for tests.
managed = ENV.copy()
for k in [
    "CARGO_TARGET_DIR",
    "CARGO_LLVM_COV_TARGET_DIR",
    "CARGO_BUILD_JOBS",
    "LLVM_COV",
    "LLVM_PROFDATA",
    "OX_F0_OFFSCREEN_OUT",
    "OX_F0_OFFSCREEN_FONT",
    "OX_F0_OFFSCREEN_STRATEGY",
    "OX_F0_SVG_ASSETS",
    "OX_F0_SVG_OUT",
    "OX_F0_SVG_CONTROL",
]:
    managed[k] = env[k]
run(
    "coverage-workspace-tests",
    [
        "cargo",
        "llvm-cov",
        "--workspace",
        "--all-targets",
        "--locked",
        "--offline",
        "--no-report",
        "--dep-coverage",
        "iced_tiny_skia,tiny-skia",
    ],
    env=managed,
)
run(
    "coverage-renderer-tests",
    [
        "cargo",
        "llvm-cov",
        "test",
        "-p",
        "ox-ui",
        "-p",
        "iced_tiny_skia",
        "--lib",
        "--locked",
        "--offline",
        "--no-report",
        "--dep-coverage",
        "iced_tiny_skia,tiny-skia",
        "--",
        "f0_",
        "--nocapture",
        "--test-threads=1",
    ],
    env=managed,
)
run(
    "coverage-own-report",
    [
        "cargo",
        "llvm-cov",
        "report",
        "--locked",
        "--offline",
        "--json",
        "--skip-functions",
        "--output-path",
        str(OUT / "coverage-own.json"),
    ],
    env=managed,
)
run(
    "coverage-own-lcov",
    [
        "cargo",
        "llvm-cov",
        "report",
        "--locked",
        "--offline",
        "--lcov",
        "--output-path",
        str(OUT / "coverage-own.lcov"),
    ],
    env=managed,
)
run(
    "coverage-vendor-report",
    [
        "cargo",
        "llvm-cov",
        "report",
        "--locked",
        "--offline",
        "--dep-coverage",
        "iced_tiny_skia,tiny-skia",
        "--lcov",
        "--output-path",
        str(OUT / "coverage-vendor.lcov"),
    ],
    env=managed,
)
run(
    "coverage-vendor-json",
    [
        "cargo",
        "llvm-cov",
        "report",
        "--locked",
        "--offline",
        "--dep-coverage",
        "iced_tiny_skia,tiny-skia",
        "--json",
        "--skip-functions",
        "--output-path",
        str(OUT / "coverage-vendor.json"),
    ],
    env=managed,
)
print("COVERAGE COMPLETE", flush=True)
