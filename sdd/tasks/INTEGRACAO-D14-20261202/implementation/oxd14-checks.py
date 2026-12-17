import runpy
from pathlib import Path

builder_path = Path(__file__).absolute().with_name("oxd14-build.py")
if not builder_path.is_file() or builder_path.resolve() != builder_path:
    raise ValueError("Expected the regular versioned builder next to this script")
b = runpy.run_path(str(builder_path), run_name="module")
globals().update(b)
ENV = b["ENV"]
run = b["run"]
save = b["save"]
snapshot = b["snapshot"]
env = ENV.copy()
env["CARGO_BUILD_JOBS"] = "2"
failures = []
commands = [
    ("checks-fmt", ["cargo", "fmt", "--all", "--", "--check"]),
    ("checks-check", ["cargo", "check", "--workspace", "--all-targets", "--locked", "--offline"]),
    (
        "checks-clippy",
        [
            "cargo",
            "clippy",
            "--workspace",
            "--all-targets",
            "--locked",
            "--offline",
            "--",
            "-D",
            "warnings",
        ],
    ),
    (
        "checks-tests",
        ["cargo", "test", "--workspace", "--locked", "--offline", "--message-format=json"],
    ),
    (
        "checks-renderer-clippy",
        [
            "cargo",
            "clippy",
            "-p",
            "ox-ui",
            "-p",
            "iced_tiny_skia",
            "--lib",
            "--locked",
            "--offline",
            "--",
            "-D",
            "warnings",
        ],
    ),
    ("checks-tiny-skia", ["cargo", "test", "-p", "tiny-skia", "--lib", "--locked", "--offline"]),
    (
        "checks-examples-build",
        [
            "cargo",
            "build",
            "--locked",
            "--offline",
            "-p",
            "ox-ui",
            "--example",
            "f0_measure",
            "-p",
            "ox-verification",
            "--example",
            "history_measure",
            "--message-format=json",
        ],
    ),
]
for name, args in commands:
    try:
        run(name, args, env=env)
    except SystemExit as e:
        failures.append({"check": name, "exit": e.code})
save(
    "checks-summary.json",
    {"failures": failures, "CARGO_BUILD_JOBS": "2", "source_inputs_after": snapshot()},
)
print("CHECKS COMPLETE; failures", failures, flush=True)
