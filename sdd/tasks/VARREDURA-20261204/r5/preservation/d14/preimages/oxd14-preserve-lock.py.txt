import runpy
import tomllib
from pathlib import Path

builder_path = Path(__file__).absolute().with_name("oxd14-build.py")
if not builder_path.is_file() or builder_path.resolve() != builder_path:
    raise ValueError("Expected the regular versioned builder next to this script")
_build_namespace = runpy.run_path(str(builder_path), run_name="module")
globals().update(_build_namespace)
APP = _build_namespace["APP"]
FROZEN = _build_namespace["FROZEN"]
OUT = _build_namespace["OUT"]
difflib = _build_namespace["difflib"]
freeze_normal = _build_namespace["freeze_normal"]
json = _build_namespace["json"]
os = _build_namespace["os"]
run = _build_namespace["run"]
save = _build_namespace["save"]
sha = _build_namespace["sha"]
snapshot = _build_namespace["snapshot"]
stat = _build_namespace["stat"]


def preserve_initial_file(source, destination):
    info = source.lstat()
    if not stat.S_ISREG(info.st_mode):
        raise ValueError(f"Expected a regular initial artifact: {source}")
    before = sha(source)
    os.link(source, destination, follow_symlinks=False)
    archived_info = destination.lstat()
    current_info = source.lstat()
    if (
        not stat.S_ISREG(archived_info.st_mode)
        or (archived_info.st_dev, archived_info.st_ino) != (info.st_dev, info.st_ino)
        or (current_info.st_dev, current_info.st_ino) != (info.st_dev, info.st_ino)
        or sha(destination) != before
    ):
        raise RuntimeError(f"Initial artifact changed while preserving it: {source}")
    source.unlink()


new_outputs = [
    "build-resolver-lock.snapshot",
    "build-normal-initial-resolver-freeze.json",
    "build-lock-initial-resolver.diff",
    "build-normal-final-pre-inputs.json",
    "build-normal-final-post-inputs.json",
]
for name in ("dependencies-metadata-preserved", "build-normal-final"):
    new_outputs.extend(name + suffix for suffix in (".stdout", ".stderr", ".json"))
initial_frozen = FROZEN / "normal"
archived_frozen = FROZEN / "normal-initial-resolver"
for path in [OUT / name for name in new_outputs] + [archived_frozen]:
    if os.path.lexists(path):
        raise FileExistsError(f"Preserving existing phase output: {path}")
initial_binaries = [initial_frozen / name for name in ("ox", "local-task", "task-oracle", "held-task-oracle")]
if initial_frozen.resolve(strict=True) != initial_frozen or not initial_frozen.is_dir():
    raise ValueError("Expected the regular initial frozen directory")
for path in [OUT / "build-normal-freeze.json", OUT / "build-lock.diff", *initial_binaries]:
    if not stat.S_ISREG(path.lstat().st_mode):
        raise ValueError(f"Expected a regular initial artifact: {path}")
if set(initial_frozen.iterdir()) != set(initial_binaries):
    raise ValueError("Initial frozen directory contains unexpected entries")
initial_receipt = json.loads((OUT / "build-normal-freeze.json").read_text())
if initial_receipt["binaries"] != {str(path): sha(path) for path in initial_binaries}:
    raise ValueError("Initial frozen binaries differ from their receipt")
lock = APP / "Cargo.lock"
initial_lock = lock.read_bytes()
data = initial_lock.decode("utf-8")
base = (OUT.parent / "preflight/application__Cargo.lock").read_text()
entries = {
    (
        tomllib.loads("[[package]]" + s)["package"][0]["name"],
        tomllib.loads("[[package]]" + s)["package"][0]["version"],
    ): s
    for s in base.split("[[package]]")[1:]
}
parts = data.split("[[package]]")
changed = []
for i, s in enumerate(parts[1:], 1):
    p = tomllib.loads("[[package]]" + s)["package"][0]
    key = (p["name"], p["version"])
    if p["name"] not in ["iced_tiny_skia", "tiny-skia"] and key in entries and s != entries[key]:
        parts[i] = entries[key]
        changed.append(key)
if not (len(changed) == 3):
    raise AssertionError(changed)
# Preserve interrupted attempts. Retry from the archived initial inputs in a fresh
# output package, with a newly bound OUT, rather than replacing these outputs.
with (OUT / "build-resolver-lock.snapshot").open("xb") as output:
    output.write(initial_lock)
preserve_initial_file(
    OUT / "build-normal-freeze.json", OUT / "build-normal-initial-resolver-freeze.json"
)
preserve_initial_file(OUT / "build-lock.diff", OUT / "build-lock-initial-resolver.diff")
archived_frozen.mkdir(mode=0o700, exist_ok=False)
for path in initial_binaries:
    preserve_initial_file(path, archived_frozen / path.name)
initial_frozen.rmdir()
if lock.read_bytes() != initial_lock:
    raise RuntimeError("Cargo.lock changed before the preserved-lock phase")
lock.write_text("[[package]]".join(parts))
print(changed)
run(
    "dependencies-metadata-preserved",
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
save("build-normal-final-pre-inputs.json", snapshot())
log = run(
    "build-normal-final",
    ["cargo", "build", "--workspace", "--bins", "--locked", "--offline", "--message-format=json"],
)
freeze_normal(log)
save("build-normal-final-post-inputs.json", snapshot())
with (OUT / "build-lock.diff").open("x") as output:
    output.write("".join(
        difflib.unified_diff(
            base.splitlines(True),
            lock.read_text().splitlines(True),
            fromfile="before/Cargo.lock",
            tofile="after/Cargo.lock",
        )
    ))
