#!/usr/bin/env python3
"""Bounded offline F0 checks; reads application sources and task-owned outputs only."""
import hashlib
import csv
import json
import os
from pathlib import Path
import platform
import re
import subprocess
import sys
import tempfile
import time

ROOT = Path(__file__).resolve().parents[3]
APP = ROOT / "application"
OUT = Path(__file__).parent / "exec"
ENV = dict(os.environ, CARGO_HOME=str(ROOT / ".cache/ox/cargo-home"))


def run(name, command, destination=None):
    start = time.monotonic()
    with (OUT / f"{name}.log").open("xb") as output:
        if destination is None:
            result = subprocess.run(command, cwd=APP, env=ENV, stdout=output,
                                    stderr=subprocess.STDOUT, check=False)
        else:
            with destination.open("xb") as report:
                result = subprocess.run(command, cwd=APP, env=ENV, stdout=report,
                                        stderr=output, check=False)
    record = dict(command=command, cwd=str(APP), exit=result.returncode,
                  elapsed_seconds=time.monotonic() - start)
    (OUT / f"{name}.json").write_text(json.dumps(record, indent=2) + "\n")
    print(json.dumps(dict(name=name, **record)), flush=True)
    return result.returncode


def snapshot(name):
    paths = [APP / "Cargo.toml", APP / "Cargo.lock", APP / "rust-toolchain.toml"]
    for directory in [APP / "crates", APP / "vendor/cryoglyph-0.1.0", APP / "vendor/png-0.18.1"]:
        if directory.is_symlink():
            raise RuntimeError(f"Symlink outside snapshot contract: {directory}")
        for path in directory.rglob("*"):
            if path.is_symlink():
                raise RuntimeError(f"Symlink outside snapshot contract: {path}")
            if path.is_file() and (path.suffix == ".rs" or path.name == "Cargo.toml"):
                paths.append(path)
    for path in paths:
        if path.is_symlink():
            raise RuntimeError(f"Symlink outside snapshot contract: {path}")
    values = {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest()
              for p in sorted(paths)}
    with (OUT / f"{name}.json").open("x") as output:
        json.dump(values, output, indent=2)
        output.write("\n")


def main():
    action = sys.argv[1]
    if action == "init":
        snapshot("sources-before")
        data = dict(platform=platform.platform(), machine=platform.machine(),
                    cpu_model=next(line.strip() for line in Path("/proc/cpuinfo").read_text().splitlines()
                                   if line.startswith("model name")),
                    environment={key: ENV.get(key) for key in
                                 ["CARGO_HOME", "CARGO_TARGET_DIR", "RUSTFLAGS", "RUSTDOCFLAGS",
                                  "CARGO_BUILD_JOBS", "CARGO_INCREMENTAL"]},
                    build_profile="dev; debug=0; tiny-skia opt-level=3 (application/Cargo.toml)",
                    fixture_scope="controlled local Linux direct children; no GUI")
        (OUT / "environment.json").write_text(json.dumps(data, indent=2) + "\n")
        run("toolchain", ["rustc", "-Vv"])
        run("cargo-version", ["cargo", "-V"])
    elif action == "checks":
        commands = [
            ("fmt", ["cargo", "fmt", "--all", "--", "--check"]),
            ("check", ["cargo", "check", "--workspace", "--all-targets", "--locked", "--offline"]),
            ("clippy", ["cargo", "clippy", "--workspace", "--all-targets", "--locked", "--offline", "--", "-D", "warnings"]),
            ("test", ["cargo", "test", "--workspace", "--locked", "--offline"]),
        ]
        failures = [run(name, cmd) for name, cmd in commands]
        snapshot("sources-after-checks")
        sys.exit(any(failures))
    elif action == "measure":
        if run("build-examples", ["cargo", "build", "--locked", "--offline", "-p", "ox-ui", "--example", "f0_measure", "-p", "ox-verification", "--example", "history_measure"]):
            sys.exit(1)
        corpus = Path(tempfile.mkdtemp(prefix="ox-f0-current-20261201-"))
        (OUT / "corpus.json").write_text(json.dumps(dict(root=str(corpus), warmups=3,
            backend_measured_samples=20, history_runs=3, history_input_count=2,
            history_input_bytes_each=15 * 1024 * 1024, cache="no cache drop; ordinary host state"), indent=2) + "\n")
        command = ["/usr/bin/time", "-v", "-o", str(OUT / "backend-time.log"),
                   str(APP / "target/debug/examples/f0_measure"), str(APP / "target/debug"), str(corpus / "backend")]
        failures = [run("backend-measure", command)]
        for number in range(3):
            command = ["/usr/bin/time", "-v", "-o", str(OUT / f"history-{number}-time.log"),
                       str(APP / "target/debug/examples/history_measure"), str(corpus / f"history-{number}"),
                       str(APP / "target/debug/local-oracle")]
            failures.append(run(f"history-{number}", command))
        sys.exit(any(failures))
    elif action == "coverage":
        target = APP / "target/f0-coverage-20261201"
        if target.exists():
            raise RuntimeError("Coverage target must be fresh; preserve previous results")
        ENV["CARGO_TARGET_DIR"] = str(target)
        ENV["CARGO_LLVM_COV_TARGET_DIR"] = str(target)
        sysroot = subprocess.check_output(["rustc", "--print", "sysroot"], cwd=APP, env=ENV, text=True).strip()
        llvm = Path(sysroot) / "lib/rustlib/x86_64-unknown-linux-gnu/bin"
        for key, binary in [("LLVM_COV", "llvm-cov"), ("LLVM_PROFDATA", "llvm-profdata")]:
            path = llvm / binary
            if not path.is_file():
                raise RuntimeError(f"Local LLVM tool missing: {path}")
            ENV[key] = str(path)
        (OUT / "coverage-environment-retry.json").write_text(json.dumps({
            key: ENV[key] for key in ["CARGO_HOME", "CARGO_TARGET_DIR", "CARGO_LLVM_COV_TARGET_DIR",
                                     "LLVM_COV", "LLVM_PROFDATA"]}, indent=2) + "\n")
        command = ["cargo", "llvm-cov", "--workspace", "--all-targets", "--locked", "--offline",
                   "--no-report"]
        if run("coverage-tests-retry", command):
            sys.exit(1)
        corpus = Path(tempfile.mkdtemp(prefix="ox-f0-coverage-20261201-"))
        command = ["cargo", "llvm-cov", "run", "--locked", "--offline", "--no-report",
                   "-p", "ox-ui", "--example", "f0_measure", "--", str(target / "debug"), str(corpus / "backend")]
        if run("coverage-harness", command):
            sys.exit(1)
        snapshot("sources-coverage")
        sys.exit(run("coverage-report", ["cargo", "llvm-cov", "report", "--locked", "--offline",
                 "--json", "--skip-functions", "--output-path", str(OUT / "coverage.json")]))
    elif action == "summarize":
        coverage_env = json.loads((OUT / "coverage-environment-retry.json").read_text())
        ENV.update(coverage_env)
        target = Path(ENV["CARGO_LLVM_COV_TARGET_DIR"])
        changed_file = "crates/ox-ui/examples/f0_measure.rs"
        filename = str(APP / changed_file)
        for mode, output in [("text", "coverage-changed.json"), ("lcov", "coverage-changed.lcov")]:
            command = [ENV["LLVM_COV"], "export", f"-format={mode}",
                       f"-instr-profile={target / 'application.profdata'}",
                       "-object", str(target / "debug/examples/f0_measure"), "-skip-functions",
                       "--sources", filename]
            if run(f"coverage-changed-{mode}", command, OUT / output):
                sys.exit(1)
        snapshot("sources-summary")
        before = json.loads((OUT / "sources-before.json").read_text())
        after = json.loads((OUT / "sources-summary.json").read_text())
        changes = [path for path in sorted(before.keys() | after.keys()) if before.get(path) != after.get(path)]
        rows = list(csv.DictReader((OUT / "backend-measure.log").open()))
        def rss(name):
            raw = (OUT / name).read_text()
            return int(re.search(r"Maximum resident set size \(kbytes\): (\d+)", raw)[1])
        coverage = json.loads((OUT / "coverage.json").read_text())["data"][0]
        changed_coverage = json.loads((OUT / "coverage-changed.json").read_text())["data"][0]
        per_file = next(file["summary"] for file in changed_coverage["files"] if file["filename"] == filename)
        diff = subprocess.check_output(["git", "diff", "--unified=0", "--", "application/" + changed_file], cwd=ROOT, text=True)
        (OUT / "f0_measure.after.diff").write_text(diff)
        added = []
        line = None
        for text in diff.splitlines():
            if text.startswith("@@"):
                line = int(re.search(r"\+(\d+)", text)[1])
            elif line is not None and text.startswith("+"):
                added.append(line)
                line += 1
            elif line is not None and not text.startswith(("-", "\\")):
                line += 1
        counts = {}
        active = False
        for text in (OUT / "coverage-changed.lcov").read_text().splitlines():
            if text.startswith("SF:"):
                active = text[3:] == filename
            elif active and text.startswith("DA:"):
                number, count, *_ = text[3:].split(",")
                counts[int(number)] = int(count)
        executable_added = [line for line in added if line in counts]
        covered_added = [line for line in executable_added if counts[line] > 0]
        binaries = {}
        for directory in [APP / "target/debug", APP / "target/f0-coverage-20261201/debug"]:
            for binary in ["local-agent", "local-task", "local-plugin", "local-oracle", "task-oracle",
                           "examples/f0_measure", "examples/history_measure"]:
                path = directory / binary
                if path.is_file() and not path.is_symlink():
                    binaries[str(path.relative_to(ROOT))] = hashlib.sha256(path.read_bytes()).hexdigest()
        data = dict(source_changes=changes, binary_sha256=binaries,
            before_failure=dict(command=["cargo", "run", "--locked", "--offline", "-p", "ox-ui", "--example", "f0_measure", "--",
                str(APP / "target/debug"), "/tmp/ox-f0-before-20261201"], exit=101, log="f0-before.log"),
            samples=len(rows), maxima_ms={key: max(float(row[key]) for row in rows) for key in rows[0] if key != "iteration"},
            backend_peak_rss_kib=rss("backend-time.log"),
            history_peak_rss_kib=[rss(f"history-{i}-time.log") for i in range(3)],
            coverage_totals=coverage["totals"], changed_file_coverage=per_file,
            added_lines=dict(total=len(added), executable=len(executable_added), covered=len(covered_added),
                uncovered=[line for line in executable_added if counts[line] == 0],
                not_mapped=[line for line in added if line not in counts]),
            coverage_report=dict(bytes=(OUT / "coverage.json").stat().st_size,
                sha256=hashlib.sha256((OUT / "coverage.json").read_bytes()).hexdigest()))
        (OUT / "backend-summary.json").write_text(json.dumps(data, indent=2) + "\n")
        print(json.dumps(data, indent=2))
    else:
        raise ValueError(action)


if __name__ == "__main__":
    main()
