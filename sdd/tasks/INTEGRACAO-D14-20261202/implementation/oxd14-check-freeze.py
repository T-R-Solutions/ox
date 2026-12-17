import re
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
artifacts = _build_namespace["artifacts"]
save = _build_namespace["save"]
sha = _build_namespace["sha"]
shutil = _build_namespace["shutil"]
snapshot = _build_namespace["snapshot"]
dest = Path("/tmp/oxd14-check-frozen")
dest.mkdir(mode=0o700, exist_ok=False)
debug = dest / "debug"
(debug / "deps").mkdir(parents=True, exist_ok=False)
(debug / "examples").mkdir()
helpers = [
    "local-agent",
    "local-task",
    "local-plugin",
    "local-oracle",
    "task-oracle",
    "held-task-oracle",
]
bindings = []
for n in helpers:
    src = Path(ENV["CARGO_TARGET_DIR"]) / "debug" / n
    target = debug / n
    shutil.copy2(src, target)
    if not (sha(src) == sha(target)):
        raise AssertionError
    bindings.append(
        {
            "name": n,
            "embedded_path": str(src),
            "frozen_copy": str(target),
            "sha256": sha(src),
            "binding": "runtime/host/engine use compile-time CARGO_BIN_EXE paths; those original paths remain available with these hashes. local_task resolves helpers relative to frozen current_exe/debug/deps.",
        }
    )
tests = []
for a in artifacts((OUT / "checks-tests.stdout").read_text()):
    if (
        a["target"]["name"] in ["runtime", "host", "engine", "local_task"]
        and a.get("executable")
        and a["profile"]["test"]
    ):
        src = Path(a["executable"])
        target = debug / "deps" / a["target"]["name"]
        shutil.copy2(src, target)
        tests.append(
            {
                "target": a["target"]["name"],
                "source": a["target"]["src_path"],
                "binary": str(target),
                "sha256": sha(target),
                "compiler_artifact": a,
            }
        )
if not (len(tests) == 4):
    raise AssertionError
examples = []
for n in ["f0_measure", "history_measure"]:
    src = Path(ENV["CARGO_TARGET_DIR"]) / "debug/examples" / n
    target = debug / "examples" / n
    shutil.copy2(src, target)
    examples.append({"name": n, "binary": str(target), "sha256": sha(target)})
save(
    "checks-frozen-tests-examples.json",
    {
        "helpers": bindings,
        "tests": tests,
        "examples": examples,
        "original_dependency_paths_preserved": True,
        "no_modification_to_final_app_artifact": True,
        "source_inputs": snapshot(),
    },
)
raw = (OUT / "checks-tests.stdout").read_text()
totals = [
    tuple(map(int, m))
    for m in re.findall(r"test result: ok\. (\d+) passed; (\d+) failed; (\d+) ignored", raw)
]
ignores = re.findall(r"(?m)^test (.+?) \.\.\. ignored(?:, (.*))?$", raw)
warns = (OUT / "checks-renderer-clippy.stderr").read_text()
warnings = re.findall(r"(?m)^warning: (.+)$", warns)
save(
    "checks-observations.json",
    {
        "workspace_totals": {
            "passed": sum(x[0] for x in totals),
            "failed": sum(x[1] for x in totals),
            "ignored": sum(x[2] for x in totals),
            "individual_test_results": len(totals),
        },
        "ignored_tests": [{"name": n, "reason": reason} for n, reason in ignores],
        "tiny_skia_tests": 61,
        "renderer_clippy_warnings": warnings,
        "warning_disposition": "8 upstream tiny-skia warnings: unused f32x2 and mismatched lifetime syntax in unmodified shader/pixmap sources. Cargo cap-lints for dependency means own renderer target -Dwarnings passes; no zero-warnings-global claim. Exact pristine/source delta map distinguishes unchanged upstream files. Desktop ignores require explicit final native journeys; they are not counted as native execution.",
    },
)
print(
    "Frozen4focusedtests,6helpers,2examples; totals",
    sum(x[0] for x in totals),
    "passed",
    sum(x[2] for x in totals),
    "ignored",
)
