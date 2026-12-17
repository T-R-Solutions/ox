import difflib
import hashlib
import json
import os
import shutil
import stat
import subprocess
import time
from pathlib import Path


def require_private_directory(path):
    """Refuse foreign, shared or symlinked scratch roots before reusing them."""
    info = path.lstat()
    if (
        not stat.S_ISDIR(info.st_mode)
        or info.st_uid != os.getuid()
        or stat.S_IMODE(info.st_mode) & 0o077
    ):
        raise ValueError(f"Scratch directory must be owned, private and regular: {path}")


R = Path("/home/rodrigo/Projetos/ox")
OUTPUT_DIR = R / "sdd/tasks/INTEGRACAO-D14-20261202/implementation"
SOURCE = Path("/tmp/oxd14-final-instrumental/application/crates/ox-app/tests/desktop.rs")
H = Path("/tmp/oxd14-native-cancel")
H.mkdir(mode=0o700, exist_ok=False)
F = Path("/tmp/oxd14-native-cancel-frozen")
F.mkdir(mode=0o700, exist_ok=False)


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


oldartifact = Path("/tmp/oxd14-final-frozen/artifact.json")
old = json.loads(oldartifact.read_text())
oldhash = sha(oldartifact)
original = {v: sha(Path(v)) for k, v in old.items() if k.endswith("_binary")}
before = SOURCE.read_bytes()
(OUTPUT_DIR / "native-cancel-desktop.before.rs").write_bytes(before)
s = before.decode()
needle = """    let built = std::path::Path::new(env!("CARGO_BIN_EXE_ox"))
        .parent()
        .ok_or("bin parent")?;
    for (source, target) in [
        ("ox", "ox"),"""
replacement = """    let selected_binary = std::env::var_os("OX_F0_BINARY")
        .map(std::path::PathBuf::from)
        .unwrap_or_else(|| std::path::PathBuf::from(env!("CARGO_BIN_EXE_ox")));
    let built = selected_binary.parent().ok_or("bin parent")?;
    std::fs::copy(&selected_binary, bins.join("ox"))?;
    for (source, target) in ["""
if not (s.count(needle) == 1):
    raise AssertionError
after = s.replace(needle, replacement)
(H / "desktop.rs").write_text(after)
(OUTPUT_DIR / "native-cancel-desktop.after.rs").write_text(after)
(OUTPUT_DIR / "native-cancel-picker.diff").write_text(
    "".join(
        difflib.unified_diff(
            s.splitlines(True),
            after.splitlines(True),
            fromfile="prior-native-copy/desktop.rs",
            tofile="new-native-copy/desktop.rs",
        )
    )
)
(H / "Cargo.toml").write_text("""[package]
name = "ox-native-cancel-harness"
version = "0.1.0"
edition = "2024"
rust-version = "1.99"
license = "GPL-3.0-only"
publish = false

[[test]]
name = "desktop"
path = "desktop.rs"

[dev-dependencies]
x11rb = { version = "=0.13.2", features = ["xtest"] }

[profile.dev]
debug = 0
""")
shutil.copyfile(R / "application/rust-toolchain.toml", H / "rust-toolchain.toml")
shutil.copyfile(R / "application/Cargo.lock", H / "Cargo.lock")
env = os.environ.copy()
env.update(
    CARGO_HOME="/tmp/oxd14-cargo-home",
    CARGO_TARGET_DIR=str(R / "application/target/ox-d14-native-cancel"),
    CARGO_BUILD_JOBS="2",
    TMPDIR="/tmp/oxd14-build",
    CARGO_BIN_EXE_ox=old["native_app_binary"],
)
require_private_directory(Path(env["CARGO_HOME"]))
require_private_directory(Path(env["TMPDIR"]))
for key in ["RUSTFLAGS", "CARGO_ENCODED_RUSTFLAGS", "RUSTC_WRAPPER", "RUSTC_WORKSPACE_WRAPPER"]:
    env.pop(key, None)


def run(name, args):
    start = time.monotonic()
    with (
        (OUTPUT_DIR / (name + ".stdout")).open("xb") as a,
        (OUTPUT_DIR / (name + ".stderr")).open("xb") as b,
    ):
        p = subprocess.run(args, cwd=H, env=env, stdout=a, stderr=b)
    (OUTPUT_DIR / (name + ".json")).write_text(
        json.dumps(
            {
                "command": args,
                "cwd": str(H),
                "exit": p.returncode,
                "seconds": time.monotonic() - start,
                "env": {
                    k: env.get(k)
                    for k in [
                        "CARGO_HOME",
                        "CARGO_TARGET_DIR",
                        "CARGO_BUILD_JOBS",
                        "TMPDIR",
                        "CARGO_BIN_EXE_ox",
                        "RUSTFLAGS",
                        "CARGO_ENCODED_RUSTFLAGS",
                        "RUSTC_WRAPPER",
                        "RUSTC_WORKSPACE_WRAPPER",
                    ]
                },
            },
            indent=2,
        )
        + "\n"
    )
    print(name, p.returncode, flush=True)
    if not (p.returncode == 0):
        raise AssertionError
    return (OUTPUT_DIR / (name + ".stdout")).read_text()


run(
    "native-cancel-metadata",
    [
        "cargo",
        "metadata",
        "--offline",
        "--format-version",
        "1",
        "--filter-platform",
        "x86_64-unknown-linux-gnu",
    ],
)
run("native-cancel-check", ["cargo", "check", "--test", "desktop", "--locked", "--offline"])
log = run(
    "native-cancel-build",
    [
        "cargo",
        "test",
        "--test",
        "desktop",
        "--no-run",
        "--locked",
        "--offline",
        "--message-format=json",
    ],
)
artifacts = []
for line in log.splitlines():
    if not line.lstrip().startswith("{"):
        continue
    a = json.loads(line)
    if a.get("reason") == "compiler-artifact":
        artifacts.append(a)
if not (all("ox-app" not in a["package_id"] and "iced_" not in a["package_id"] for a in artifacts)):
    raise AssertionError
test = next(a for a in artifacts if a.get("executable") and a["target"]["name"] == "desktop")
for parent in ["normal", "instrumental"]:
    (F / parent).mkdir()
for key in ["app_binary", "test_binary", "native_app_binary"]:
    src = Path(old[key])
    dest = F / src.relative_to("/tmp/oxd14-final-frozen")
    shutil.copy2(src, dest)
    if not (sha(src) == sha(dest)):
        raise AssertionError
for sub in ["normal", "instrumental"]:
    for helper in ["local-task", "task-oracle", "held-task-oracle"]:
        src = Path("/tmp/oxd14-final-frozen") / sub / helper
        dest = F / sub / helper
        shutil.copy2(src, dest)
        if not (sha(src) == sha(dest)):
            raise AssertionError
newtest = F / "normal/desktop"
shutil.copy2(test["executable"], newtest)
artifact = {
    k: str(F / Path(v).relative_to("/tmp/oxd14-final-frozen"))
    for k, v in old.items()
    if k.endswith("_binary")
}
for key, value in list(artifact.items()):
    artifact[key + "_sha256"] = sha(Path(value))
(F / "artifact.json").write_text(json.dumps(artifact, indent=2) + "\n")
if not (
    SOURCE.read_bytes() == before
    and sha(oldartifact) == oldhash
    and original == {p: sha(Path(p)) for p in original}
):
    raise AssertionError
report = {
    "source_before": {"path": str(SOURCE), "sha256": hashlib.sha256(before).hexdigest()},
    "source_after": {"path": str(H / "desktop.rs"), "sha256": sha(H / "desktop.rs")},
    "only_native_source_delta": "Held/cancel fixture resolves exact OX_F0_BINARY (fallback compile-time normal path) and sibling helpers. No canonical source changed.",
    "harness_manifest": {"path": str(H / "Cargo.toml"), "sha256": sha(H / "Cargo.toml")},
    "harness_lock": {"path": str(H / "Cargo.lock"), "sha256": sha(H / "Cargo.lock")},
    "harness_toolchain": {
        "path": str(H / "rust-toolchain.toml"),
        "sha256": sha(H / "rust-toolchain.toml"),
    },
    "compiler_artifacts": artifacts,
    "product_or_renderer_compiled": False,
    "artifact": {"path": str(F / "artifact.json"), "sha256": sha(F / "artifact.json")},
    "new_test": {"path": str(newtest), "sha256": sha(newtest)},
    "original_artifact_unchanged": {"path": str(oldartifact), "sha256": oldhash},
    "original_product_and_collector_binaries_unchanged": original,
    "copied_binary_bridge": {
        k: {"before": old[k], "after": artifact[k], "equal_sha256": artifact[k + "_sha256"]}
        for k in ["app_binary", "test_binary", "native_app_binary"]
    },
    "jornadas_reexecution": "Required by coordinator; no journey observed by this build script.",
}
(OUTPUT_DIR / "native-cancel-binding.json").write_text(json.dumps(report, indent=2) + "\n")
print("NATIVE HARNESS FROZEN", str(F / "artifact.json"), flush=True)
