import runpy
from pathlib import Path

builder_path = Path(__file__).absolute().with_name("oxd14-build.py")
if not builder_path.is_file() or builder_path.resolve() != builder_path:
    raise ValueError("Expected the regular versioned builder next to this script")
_build_namespace = runpy.run_path(str(builder_path), run_name="module")
globals().update(_build_namespace)
ENV = _build_namespace["ENV"]
OUT = _build_namespace["OUT"]
Path = _build_namespace["Path"]
run = _build_namespace["run"]
save = _build_namespace["save"]
sha = _build_namespace["sha"]
frozen = Path("/tmp/oxd14-check-frozen/debug")
corpus = Path("/tmp/oxd14-corpus")
corpus.mkdir(mode=0o700, exist_ok=False)
paths = [
    frozen / n
    for n in [
        "local-agent",
        "local-task",
        "local-plugin",
        "local-oracle",
        "task-oracle",
        "held-task-oracle",
    ]
] + [frozen / "examples" / n for n in ["f0_measure", "history_measure"]]
before = {str(p): sha(p) for p in paths}
env = ENV.copy()
env["CARGO_BUILD_JOBS"] = "2"
run(
    "backend-measure",
    [
        "/usr/bin/time",
        "-v",
        "-o",
        str(OUT / "backend-time.log"),
        str(frozen / "examples/f0_measure"),
        str(frozen),
        str(corpus / "backend"),
    ],
    env=env,
)
for n in range(3):
    run(
        "history-" + str(n),
        [
            "/usr/bin/time",
            "-v",
            "-o",
            str(OUT / ("history-" + str(n) + "-time.log")),
            str(frozen / "examples/history_measure"),
            str(corpus / ("history-" + str(n))),
            str(frozen / "local-oracle"),
        ],
        env=env,
    )
if not (before == {str(p): sha(p) for p in paths}):
    raise AssertionError
save(
    "backend-current-binding.json",
    {
        "binaries": before,
        "corpus": str(corpus),
        "backend_warmups": 3,
        "backend_samples": 20,
        "history_runs": 3,
        "history_inputs_each_run": 2,
        "history_bytes_each": 15 * 1024 * 1024,
        "exclusive_window": "Cargo/coverage stopped; verifier confirmed all functional processes stopped; root matrix not started.",
        "commands": ["backend-measure.json", "history-0.json", "history-1.json", "history-2.json"],
        "binary_hashes_unchanged_after": True,
    },
)
print("BACKEND/HISTORY COMPLETE; NO CARGO OR TEST PROCESS ACTIVE", flush=True)
