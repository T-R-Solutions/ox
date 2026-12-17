#!/usr/bin/env python3
"""Bounded offline F0 checks; reads application sources and task-owned outputs only."""

import csv
import hashlib
import json
import os
import platform
import re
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
OUT = Path(__file__).parent / "exec"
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
def reserve_evidence(paths, readable=None):
    # Normalize lexical aliases without following links. Reservations can leave
    # own partial files; they are not a transaction against same-uid writers.
    identities = [os.path.abspath(path) for path in paths]
    if len(set(identities)) != len(identities):
        raise ValueError("Evidence destinations must be lexically distinct")
    for path in paths:
        if os.path.lexists(path):
            raise FileExistsError(f"Preserving existing runner output: {path}")
    with ExitStack() as stack:
        yield [stack.enter_context(path.open("x+b" if path == readable else "xb")) for path in paths]


def parse_coverage_json(raw, profile, filename=None):
    if profile not in ("coverage", "changed"):
        raise ValueError(f"Unknown coverage JSON profile: {profile}")
    def reject_constant(value):
        raise ValueError(f"Invalid {profile} JSON: non-JSON constant {value}")

    try:
        document = json.loads(raw.decode("utf-8"), parse_constant=reject_constant)
    except (UnicodeDecodeError, json.JSONDecodeError) as error:
        raise ValueError(f"Invalid {profile} JSON encoding or syntax: {error}") from error
    if not isinstance(document, dict):
        raise ValueError(f"Invalid {profile} JSON: root must be an object")
    data = document.get("data")
    if not isinstance(data, list) or not data or not isinstance(data[0], dict):
        raise ValueError(f"Invalid {profile} JSON: data must begin with an object")
    coverage = data[0]
    if profile == "coverage":
        if not isinstance(coverage.get("totals"), dict):
            raise ValueError("Invalid coverage JSON: totals must be an object")
    else:
        if not isinstance(filename, str) or not filename.strip():
            raise ValueError("Invalid changed JSON: requested filename must be identifiable")
        files = coverage.get("files")
        if not isinstance(files, list) or any(
            not isinstance(item, dict)
            or not isinstance(item.get("filename"), str)
            or not item["filename"].strip()
            for item in files
        ):
            raise ValueError("Invalid changed JSON: files must contain named objects")
        selected = next((item for item in files if item["filename"] == filename), None)
        if selected is None or not isinstance(selected.get("summary"), dict):
            raise ValueError("Invalid changed JSON: requested file needs a summary object")
    return coverage


def run(name, command, destination=None, json_profile=None, filename=None):
    if json_profile not in (None, "coverage", "changed"):
        raise ValueError(f"Unknown coverage JSON profile: {json_profile}")
    if json_profile is not None and destination is None:
        raise ValueError("A validated coverage JSON profile requires a destination")
    start = time.monotonic()
    paths = [OUT / f"{name}.log", OUT / f"{name}.json"]
    if destination is not None:
        paths.append(destination)
    with reserve_evidence(paths, readable=destination if json_profile is not None else None) as streams:
        output, receipt = streams[:2]
        if destination is None:
            result = subprocess.run(
                command, cwd=APP, env=ENV, stdout=output, stderr=subprocess.STDOUT, check=False
            )
        else:
            result = subprocess.run(
                command, cwd=APP, env=ENV, stdout=streams[2], stderr=output, check=False
            )
        record = dict(
            command=command,
            cwd=str(APP),
            exit=result.returncode,
            elapsed_seconds=time.monotonic() - start,
        )
        receipt.write((json.dumps(record, indent=2) + "\n").encode())
        receipt.flush()
        if result.returncode == 0 and json_profile is not None:
            streams[2].flush()
            streams[2].seek(0)
            parse_coverage_json(streams[2].read(), json_profile, filename)
    print(json.dumps(dict(name=name, **record)), flush=True)
    return result.returncode

def snapshot(name):
    headers, roots, assets = source_layout()
    paths = set(headers + assets)
    for directory in roots:
        paths.update(path for path in bounded_source_files(directory)
                     if path.suffix == ".rs" or path.name == "Cargo.toml")
    values = {}
    for path in sorted(paths):
        require_source_path(path)
        values[str(path.relative_to(ROOT))] = hashlib.sha256(path.read_bytes()).hexdigest()
    with (OUT / f"{name}.json").open("x") as output:
        json.dump(values, output, indent=2)
        output.write("\n")


def main():
    action = sys.argv[1]
    if action == "init":
        with reserve_evidence([OUT / "environment.json"]) as environment_outputs:
            snapshot("sources-before")
            data = dict(
                platform=platform.platform(),
                machine=platform.machine(),
                cpu_model=next(
                    line.strip()
                    for line in Path("/proc/cpuinfo").read_text().splitlines()
                    if line.startswith("model name")
                ),
                environment={
                    key: ENV.get(key)
                    for key in [
                        "CARGO_HOME",
                        "CARGO_TARGET_DIR",
                        "RUSTFLAGS",
                        "RUSTDOCFLAGS",
                        "CARGO_BUILD_JOBS",
                        "CARGO_INCREMENTAL",
                    ]
                },
                build_profile="dev; debug=0; tiny-skia opt-level=3 (application/Cargo.toml)",
                fixture_scope="controlled local Linux direct children; no GUI",
            )
            environment_outputs[0].write((json.dumps(data, indent=2) + "\n").encode())
            code = run("toolchain", ["rustc", "-Vv"])
            if code:
                raise SystemExit(code)
            code = run("cargo-version", ["cargo", "-V"])
            if code:
                raise SystemExit(code)
    elif action == "checks":
        commands = [
            ("fmt", ["cargo", "fmt", "--all", "--", "--check"]),
            ("check", ["cargo", "check", "--workspace", "--all-targets", "--locked", "--offline"]),
            (
                "clippy",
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
            ("test", ["cargo", "test", "--workspace", "--locked", "--offline"]),
        ]
        failures = [run(name, cmd) for name, cmd in commands]
        snapshot("sources-after-checks")
        sys.exit(any(failures))
    elif action == "measure":
        if run(
            "build-examples",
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
            ],
        ):
            sys.exit(1)
        corpus = Path(tempfile.mkdtemp(prefix="ox-f0-current-20261201-"))
        (OUT / "corpus.json").write_text(
            json.dumps(
                dict(
                    root=str(corpus),
                    warmups=3,
                    backend_measured_samples=20,
                    history_runs=3,
                    history_input_count=2,
                    history_input_bytes_each=15 * 1024 * 1024,
                    cache="no cache drop; ordinary host state",
                ),
                indent=2,
            )
            + "\n"
        )
        command = [
            "/usr/bin/time",
            "-v",
            "-o",
            str(OUT / "backend-time.log"),
            str(APP / "target/debug/examples/f0_measure"),
            str(APP / "target/debug"),
            str(corpus / "backend"),
        ]
        failures = [run("backend-measure", command)]
        for number in range(3):
            command = [
                "/usr/bin/time",
                "-v",
                "-o",
                str(OUT / f"history-{number}-time.log"),
                str(APP / "target/debug/examples/history_measure"),
                str(corpus / f"history-{number}"),
                str(APP / "target/debug/local-oracle"),
            ]
            failures.append(run(f"history-{number}", command))
        sys.exit(any(failures))
    elif action == "coverage":
        target = APP / "target/f0-coverage-20261201"
        if target.exists():
            raise RuntimeError("Coverage target must be fresh; preserve previous results")
        with reserve_evidence([OUT / "coverage-environment-retry.json"]) as environment_outputs:
            environment_record = environment_outputs[0]
            rustc = checked_toolchain_binary("rustc")
            llvm_cov = checked_toolchain_binary("llvm-cov")
            llvm_profdata = checked_toolchain_binary("llvm-profdata")
            ENV["CARGO_TARGET_DIR"] = str(target)
            ENV["CARGO_LLVM_COV_TARGET_DIR"] = str(target)
            sysroot = subprocess.check_output(
                [rustc, "--print", "sysroot"], cwd=APP, env=ENV, text=True
            ).strip()
            if sysroot != str(TOOLCHAIN_ROOT):
                raise RuntimeError("Queried sysroot differs from the qualified toolchain root")
            ENV["LLVM_COV"] = llvm_cov
            ENV["LLVM_PROFDATA"] = llvm_profdata
            environment_record.write((json.dumps(
                {key: ENV[key] for key in (
                    "CARGO_HOME", "CARGO_TARGET_DIR", "CARGO_LLVM_COV_TARGET_DIR", "LLVM_COV", "LLVM_PROFDATA"
                )}, indent=2
            ) + "\n").encode())
        command = [
            "cargo",
            "llvm-cov",
            "--workspace",
            "--all-targets",
            "--locked",
            "--offline",
            "--no-report",
        ]
        if run("coverage-tests-retry", command):
            sys.exit(1)
        corpus = Path(tempfile.mkdtemp(prefix="ox-f0-coverage-20261201-"))
        command = [
            "cargo",
            "llvm-cov",
            "run",
            "--locked",
            "--offline",
            "--no-report",
            "-p",
            "ox-ui",
            "--example",
            "f0_measure",
            "--",
            str(target / "debug"),
            str(corpus / "backend"),
        ]
        if run("coverage-harness", command):
            sys.exit(1)
        snapshot("sources-coverage")
        sys.exit(
            run(
                "coverage-report",
                [
                    "cargo",
                    "llvm-cov",
                    "report",
                    "--locked",
                    "--offline",
                    "--json",
                    "--skip-functions",
                ],
                destination=OUT / "coverage.json",
                json_profile="coverage",
            )
        )
    elif action == "summarize":
        summarize()
    else:
        raise ValueError(action)


def summarize():
    destinations = [OUT / "f0_measure.after.diff", OUT / "backend-summary.json"]
    with reserve_evidence(destinations) as outputs:
        data = _summarize(*outputs)
    print(json.dumps(data, indent=2))


def _summarize(diff_output, summary_output):
    coverage_env = json.loads((OUT / "coverage-environment-retry.json").read_text())
    ENV.update(coverage_env)
    target = Path(ENV["CARGO_LLVM_COV_TARGET_DIR"])
    changed_file = "crates/ox-ui/examples/f0_measure.rs"
    filename = str(APP / changed_file)
    for mode, output in [("text", "coverage-changed.json"), ("lcov", "coverage-changed.lcov")]:
        command = [
            ENV["LLVM_COV"],
            "export",
            f"-format={mode}",
            f"-instr-profile={target / 'application.profdata'}",
            "-object",
            str(target / "debug/examples/f0_measure"),
            "-skip-functions",
            "--sources",
            filename,
        ]
        if run(
            f"coverage-changed-{mode}", command, OUT / output,
            json_profile="changed" if mode == "text" else None,
            filename=filename if mode == "text" else None,
        ):
            sys.exit(1)
    snapshot("sources-summary")
    before = json.loads((OUT / "sources-before.json").read_text())
    after = json.loads((OUT / "sources-summary.json").read_text())
    changes = [
        path
        for path in sorted(before.keys() | after.keys())
        if before.get(path) != after.get(path)
    ]
    rows = list(csv.DictReader((OUT / "backend-measure.log").open()))

    def rss(name):
        raw = (OUT / name).read_text()
        return int(re.search(r"Maximum resident set size \(kbytes\): (\d+)", raw)[1])

    coverage = parse_coverage_json((OUT / "coverage.json").read_bytes(), "coverage")
    changed_coverage = parse_coverage_json(
        (OUT / "coverage-changed.json").read_bytes(), "changed", filename
    )
    per_file = next(
        file["summary"] for file in changed_coverage["files"] if file["filename"] == filename
    )
    diff = subprocess.check_output(
        ["/usr/bin/git", "diff", "--unified=0", "--", "application/" + changed_file],
        cwd=ROOT,
        text=True,
    )
    diff_output.write(diff.encode("utf-8"))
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
        for binary in [
            "local-agent",
            "local-task",
            "local-plugin",
            "local-oracle",
            "task-oracle",
            "examples/f0_measure",
            "examples/history_measure",
        ]:
            path = directory / binary
            if path.is_file() and not path.is_symlink():
                binaries[str(path.relative_to(ROOT))] = hashlib.sha256(
                    path.read_bytes()
                ).hexdigest()
    data = dict(
        source_changes=changes,
        binary_sha256=binaries,
        before_failure=dict(
            command=[
                "cargo",
                "run",
                "--locked",
                "--offline",
                "-p",
                "ox-ui",
                "--example",
                "f0_measure",
                "--",
                str(APP / "target/debug"),
                "/tmp/ox-f0-before-20261201",
            ],
            exit=101,
            log="f0-before.log",
        ),
        samples=len(rows),
        maxima_ms={
            key: max(float(row[key]) for row in rows) for key in rows[0] if key != "iteration"
        },
        backend_peak_rss_kib=rss("backend-time.log"),
        history_peak_rss_kib=[rss(f"history-{i}-time.log") for i in range(3)],
        coverage_totals=coverage["totals"],
        changed_file_coverage=per_file,
        added_lines=dict(
            total=len(added),
            executable=len(executable_added),
            covered=len(covered_added),
            uncovered=[line for line in executable_added if counts[line] == 0],
            not_mapped=[line for line in added if line not in counts],
        ),
        coverage_report=dict(
            bytes=(OUT / "coverage.json").stat().st_size,
            sha256=hashlib.sha256((OUT / "coverage.json").read_bytes()).hexdigest(),
        ),
    )
    summary_output.write((json.dumps(data, indent=2) + "\n").encode("utf-8"))
    return data


if __name__ == "__main__":
    main()
