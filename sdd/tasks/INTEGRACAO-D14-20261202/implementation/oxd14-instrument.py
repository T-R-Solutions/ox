import os
import runpy
import stat
import tarfile
import time
import tomllib
from contextlib import ExitStack, contextmanager
from pathlib import Path

builder_path = Path(__file__).absolute().with_name("oxd14-build.py")
if not builder_path.is_file() or builder_path.resolve() != builder_path:
    raise ValueError("Expected the regular versioned builder next to this script")
_build_namespace = runpy.run_path(str(builder_path), run_name="module")
globals().update(_build_namespace)
APP = _build_namespace["APP"]
ENV = _build_namespace["ENV"]
FROZEN = _build_namespace["FROZEN"]
OUT = _build_namespace["OUT"]
Path = _build_namespace["Path"]
ROOT = _build_namespace["ROOT"]
artifacts = _build_namespace["artifacts"]
difflib = _build_namespace["difflib"]
json = _build_namespace["json"]
sha = _build_namespace["sha"]
shutil = _build_namespace["shutil"]
snapshot = _build_namespace["snapshot"]
subprocess = _build_namespace["subprocess"]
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


def save(name, value):
    write_output(OUT / name, json.dumps(value, indent=2) + "\n")


def run(name, arguments, cwd=APP, env=None):
    environment = env or ENV
    paths = [OUT / (name + suffix) for suffix in (".stdout", ".stderr", ".json")]
    with reserve_outputs(paths):
        stdout = claim_output(paths[0])
        stderr = claim_output(paths[1])
        started = time.monotonic()
        child = subprocess.run(arguments, cwd=cwd, env=environment, stdout=stdout, stderr=stderr)
        stdout.flush()
        stderr.flush()
        save(name + ".json", {
            "command": arguments, "cwd": str(cwd), "exit": child.returncode,
            "seconds": time.monotonic() - started,
            "env": {key: environment.get(key) for key in (
                "CARGO_HOME", "CARGO_TARGET_DIR", "TMPDIR", "RUSTFLAGS", "RUSTC_WRAPPER",
                "RUSTC_WORKSPACE_WRAPPER", "CARGO_ENCODED_RUSTFLAGS", "OX_F0_BINARY"
            )},
        })
    print(name, child.returncode, flush=True)
    if child.returncode:
        raise SystemExit(child.returncode)
    return paths[0].read_text()


CLONE = Path("/tmp/oxd14-instrumental")

output_paths = [OUT / name for name in (
    "build-instrumental-geometry.diff", "build-instrumental-pre-inputs.json",
    "build-instrumental-freeze.json", "build-native-artifacts.json", "build-artifact.json",
    "build-instrumental-post-inputs.json"
)]
output_paths += [OUT / (name + suffix) for name in (
    "build-instrumental-update", "build-instrumental-metadata", "build-instrumental", "build-native-tests"
) for suffix in (".stdout", ".stderr", ".json")]
output_paths += [FROZEN / "instrumental" / name for name in (
    "ox", "local-task", "task-oracle", "held-task-oracle", "f0_collector"
)]
output_paths += [FROZEN / "normal/desktop", FROZEN / "artifact.json"]
with reserve_outputs(output_paths, [CLONE, FROZEN / "instrumental"]):
    before = snapshot()
    for name, digest in before.items():
        p = Path(name)
        if not (sha(p) == digest):
            raise AssertionError
        dest = CLONE / p.relative_to(ROOT)
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(p, dest)
    inst = CLONE / "application"
    winit = CLONE / "iced_winit-0.14.1"
    archive = Path(
        "/tmp/oxd14-cargo-home/registry/cache/index.crates.io-1949cf8c6b5b557f/iced_winit-0.14.1.crate"
    )
    if not (sha(archive) == "7589888c8e951899cc688247a69933bb7a0511f0b4b2e122ac3fcd5dacb37f72"):
        raise AssertionError
    with tarfile.open(archive) as t:
        if not (
            all(
                m.name.startswith("iced_winit-0.14.1/")
                and ".." not in Path(m.name).parts
                and (m.isfile() or m.isdir())
                for m in t.getmembers()
            )
        ):
            raise AssertionError
        t.extractall(CLONE, filter="data")
    old = ROOT / "sdd/tasks/FECHAMENTO-F0-20261201/client"
    patch = old / "iced_winit-complete.diff"
    p = subprocess.run(
        ["/usr/bin/patch", "--batch", "--fuzz=0", str(winit / "src/lib.rs"), str(patch)],
        capture_output=True,
        text=True,
    )
    if not (p.returncode == 0):
        raise AssertionError(p.stdout + p.stderr)
    (inst / "Cargo.toml").write_text(
        (inst / "Cargo.toml").read_text() + 'iced_winit = { path = "../iced_winit-0.14.1" }\n'
    )
    p = inst / "crates/ox-ui/src/desktop.rs"
    b = p.read_text()
    needle = ".window_size((1280.0, 820.0))"
    if not (b.count(needle) == 1):
        raise AssertionError
    a = b.replace(
        needle,
        """.window_size((
                std::env::var("OX_F0_WIDTH").ok().and_then(|s| s.parse::<f32>().ok()).filter(|v| v.is_finite() && *v > 0.0).unwrap_or(1280.0),
                std::env::var("OX_F0_HEIGHT").ok().and_then(|s| s.parse::<f32>().ok()).filter(|v| v.is_finite() && *v > 0.0).unwrap_or(820.0),
            ))""",
    )
    p.write_text(a)
    write_output(OUT / "build-instrumental-geometry.diff",
        "".join(difflib.unified_diff(b.splitlines(True), a.splitlines(True)))
    )
    env = ENV.copy()
    env["CARGO_TARGET_DIR"] = str(APP / "target/ox-d14-instrumental")
    run(
        "build-instrumental-update",
        ["cargo", "update", "-p", "iced_winit", "--precise", "0.14.1", "--offline"],
        inst,
        env,
    )
    # Keep every unchanged package block byte-identical to the canonical lock.

    canonical = (APP / "Cargo.lock").read_text()
    entries = {
        (
            tomllib.loads("[[package]]" + s)["package"][0]["name"],
            tomllib.loads("[[package]]" + s)["package"][0]["version"],
        ): s
        for s in canonical.split("[[package]]")[1:]
    }
    parts = (inst / "Cargo.lock").read_text().split("[[package]]")
    for i, s in enumerate(parts[1:], 1):
        pkg = tomllib.loads("[[package]]" + s)["package"][0]
        key = (pkg["name"], pkg["version"])
        if pkg["name"] != "iced_winit" and key in entries:
            parts[i] = entries[key]
    (inst / "Cargo.lock").write_text("[[package]]".join(parts))
    run(
        "build-instrumental-metadata",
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
        inst,
        env,
    )
    save(
        "build-instrumental-pre-inputs.json", {str(p): sha(p) for p in CLONE.rglob("*") if p.is_file()}
    )
    log = run(
        "build-instrumental",
        ["cargo", "build", "--workspace", "--bins", "--locked", "--offline", "--message-format=json"],
        inst,
        env,
    )
    dest = FROZEN / "instrumental"
    for n in ["ox", "local-task", "task-oracle", "held-task-oracle"]:
        copy_output(Path(env["CARGO_TARGET_DIR"]) / "debug" / n, dest / n)
    save(
        "build-instrumental-freeze.json",
        {
            "binaries": {
                str(dest / name): sha(dest / name)
                for name in ("ox", "local-task", "task-oracle", "held-task-oracle")
            },
            "artifacts": artifacts(log),
            "frozen_before_native_or_test": True,
        },
    )
    print("INSTRUMENTAL FROZEN", flush=True)
    # Compile tests only after both app freezes. Runtime override preserves frozen app binding.
    for p in [inst / "crates/ox-app/tests/desktop.rs"]:
        b = p.read_text()
        needle = 'launch_binary(std::path::Path::new(env!("CARGO_BIN_EXE_ox")))'
        if not (b.count(needle) == 1):
            raise AssertionError
        p.write_text(
            b.replace(
                needle,
                'launch_binary(&std::env::var_os("OX_F0_BINARY").map(std::path::PathBuf::from).unwrap_or_else(|| std::path::PathBuf::from(env!("CARGO_BIN_EXE_ox"))))',
            )
        )
    collector = inst / "crates/ox-app/tests/f0_collector.rs"
    shutil.copyfile(old / "x11-sampler-collector.after.rs", collector)
    env["OX_F0_BINARY"] = str(FROZEN / "normal/ox")
    log = run(
        "build-native-tests",
        [
            "cargo",
            "test",
            "-p",
            "ox-app",
            "--test",
            "desktop",
            "--test",
            "f0_collector",
            "--no-run",
            "--locked",
            "--offline",
            "--message-format=json",
        ],
        inst,
        env,
    )
    test_paths = {
        a["target"]["name"]: Path(a["executable"])
        for a in artifacts(log)
        if a.get("executable") and a["profile"]["test"]
    }
    if not (set(test_paths) == {"desktop", "f0_collector"}):
        raise AssertionError(test_paths)
    copy_output(test_paths["desktop"], FROZEN / "normal/desktop")
    copy_output(test_paths["f0_collector"], FROZEN / "instrumental/f0_collector")
    save(
        "build-native-artifacts.json",
        {
            "artifacts": artifacts(log),
            "tests": {
                str(p): sha(p)
                for p in [FROZEN / "normal/desktop", FROZEN / "instrumental/f0_collector"]
            },
        },
    )
    artifact = {
        "app_binary": str(FROZEN / "instrumental/ox"),
        "test_binary": str(FROZEN / "instrumental/f0_collector"),
        "native_app_binary": str(FROZEN / "normal/ox"),
        "native_test_binary": str(FROZEN / "normal/desktop"),
    }
    for key, value in list(artifact.items()):
        artifact[key + "_sha256"] = sha(Path(value))
    artifact["wayland_helpers"] = {
        name: {"path": str(FROZEN / "normal" / name), "sha256": sha(FROZEN / "normal" / name)}
        for name in ("local-task", "task-oracle", "held-task-oracle")
    }
    write_output(FROZEN / "artifact.json", json.dumps(artifact, indent=2) + "\n")
    save("build-artifact.json", artifact)
    save(
        "build-instrumental-post-inputs.json", {str(p): sha(p) for p in CLONE.rglob("*") if p.is_file()}
    )
    if not (snapshot() == before):
        raise AssertionError
    print(str(FROZEN / "artifact.json"), flush=True)
