import difflib
import hashlib
import json
import shutil
import subprocess
import tarfile
import tomllib as tomllib
from pathlib import Path

ROOT = Path("/home/rodrigo/Projetos/ox")
OUT = ROOT / "sdd/tasks/INTEGRACAO-D14-20261202/implementation"
OLD = ROOT / "sdd/tasks/FECHAMENTO-F0-20261201"
OUT.mkdir(exist_ok=False)


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def save(n, v):
    (OUT / n).write_text(json.dumps(v, indent=2) + "\n")


for b in json.loads((OUT.parent / "preflight/bases.json").read_text())[:3]:
    if not (sha(ROOT / b["path"]) == b["sha256"]):
        raise AssertionError(b)
renderer = ROOT / "application/vendor/iced_tiny_skia-0.14.0"
tiny = ROOT / "application/vendor/tiny-skia-0.11.4"
if not (not renderer.exists() and not tiny.exists()):
    raise AssertionError
shutil.copytree("/tmp/oxd14-pristine", renderer)
archive = (
    ROOT
    / ".cache/ox/cargo-home/registry/cache/index.crates.io-1949cf8c6b5b557f/tiny-skia-0.11.4.crate"
)
if not (sha(archive) == "83d13394d44dae3207b52a326c0c85a8bf87f1541f23b0d143811088497b09ab"):
    raise AssertionError
with tarfile.open(archive) as t:
    for m in t.getmembers():
        p = Path(m.name)
        if not (
            p.parts[0] == "tiny-skia-0.11.4" and ".." not in p.parts and (m.isfile() or m.isdir())
        ):
            raise AssertionError
    t.extractall(ROOT / "application/vendor", filter="data")
pristine = {
    str(p.relative_to(ROOT)): sha(p) for d in [renderer, tiny] for p in d.rglob("*") if p.is_file()
}
chain = json.loads((OLD / "r4/optimization/D12-rebuild.json").read_text())
steps = []
for item in chain["consolidated_patches"]:
    patch = ROOT / item["file"]
    if not (sha(patch) == item["sha256"]):
        raise AssertionError
    dest = renderer if "renderer" in patch.name else tiny
    rel = item["target"].split(dest.name + "/")[1]
    result = subprocess.run(
        ["/usr/bin/patch", "--batch", "--fuzz=0", str(dest / rel), str(patch)],
        capture_output=True,
        text=True,
    )
    if not (result.returncode == 0):
        raise AssertionError(result.stdout + result.stderr)
    if not (sha(dest / rel) == item["target_sha256"]):
        raise AssertionError
    steps.append(
        {
            "patch": str(patch.relative_to(ROOT)),
            "patch_sha256": sha(patch),
            "destination": str((dest / rel).relative_to(ROOT)),
            "sha256": sha(dest / rel),
            "stdout": result.stdout,
        }
    )
for name in ["offscreen", "mask", "text_damage"]:
    shutil.copyfile(OLD / f"r4/equivalence/D2-f0_{name}.rs", renderer / f"src/f0_{name}.rs")
shutil.copyfile(OLD / "r4/optimization/D12-f0_repaint.rs", renderer / "src/f0_repaint.rs")
for rel, source in [
    ("src/engine.rs", "D14-final-engine.rs"),
    ("src/f0_repaint.rs", "D14-final-f0_repaint.rs"),
]:
    patch = OLD / (
        "r5/implementation/D14-consolidated-iced_tiny_skia-0.14.0_"
        + rel.replace("/", "_")
        + ".diff"
    )
    result = subprocess.run(
        ["/usr/bin/patch", "--batch", "--fuzz=0", str(renderer / rel), str(patch)],
        capture_output=True,
        text=True,
    )
    if not (result.returncode == 0):
        raise AssertionError(result.stdout + result.stderr)
    if not ((renderer / rel).read_bytes() == (OLD / "r5/implementation" / source).read_bytes()):
        raise AssertionError
    steps.append(
        {
            "patch": str(patch.relative_to(ROOT)),
            "patch_sha256": sha(patch),
            "destination": str((renderer / rel).relative_to(ROOT)),
            "sha256": sha(renderer / rel),
            "stdout": result.stdout,
        }
    )
for d, notice in [
    (
        renderer,
        """# Ox local fork notice

Upstream: iced_tiny_skia 0.14.0, Iced commit 3997291f318a8bc06fa522f5579836fb3feb94df, subdirectory tiny_skia.
Published archive historical SHA-256: fe0acf8b75a3bc914aff5f2329fdffc1b36eeaea29dda0e4bd232f1c62e9cc3d.
The archive container is absent; all 15 published files were recovered offline and matched to retained official bindings. LICENSE is the exact MIT notice of that revision.
Ox changes: D12 affine clipping, text metadata damage, grouped damage composition and future-clear support; D14 validated opaque LP rectangle fill. Four cfg(test) F0 oracle modules are added.
Local delta and source hashes are recorded in sdd/tasks/INTEGRACAO-D14-20261202/implementation/source-integration.json. Version denotes upstream identity; this directory is an Ox fork, not an unchanged upstream publication.
Maintenance: Ox maintainer; monthly and pre-release review, and review after source/toolchain/features/workload/platform/advisory/regression changes, per docs/decisions/integracao-d14-f0-20261202.md.
""",
    ),
    (
        tiny,
        """# Ox local fork notice

Upstream: tiny-skia 0.11.4, revision ce3fe9bab0659fb928d6c22c03b74e009a8a2b77.
Published archive SHA-256: 83d13394d44dae3207b52a326c0c85a8bf87f1541f23b0d143811088497b09ab.
LICENSE preserves the upstream BSD-3-Clause notice verbatim.
Ox changes: D12 src/painter.rs and src/pipeline/blitter.rs add clipped fills and exact future-clear omission, with fallback to the original paths.
Local delta and source hashes are recorded in sdd/tasks/INTEGRACAO-D14-20261202/implementation/source-integration.json. Version denotes upstream identity; this directory is an Ox fork.
Maintenance: Ox maintainer; monthly and pre-release review and the triggers in docs/decisions/integracao-d14-f0-20261202.md.
""",
    ),
]:
    (d / "OX-NOTICE.md").write_text(notice)
manifest = ROOT / "application/Cargo.toml"
before = manifest.read_text()
after = before.replace(
    '"vendor/png-0.18.1"]',
    '"vendor/png-0.18.1", "vendor/iced_tiny_skia-0.14.0", "vendor/tiny-skia-0.11.4"]',
)
after = after.replace(
    "[profile.dev.package.tiny-skia]\nopt-level = 3",
    "[profile.dev.package.tiny-skia]\nopt-level = 3\n\n[profile.dev.package.iced_tiny_skia]\nopt-level = 3",
)
after += '\n# Qualified local D14 forks; see docs/decisions/integracao-d14-f0-20261202.md.\niced_tiny_skia = { path = "vendor/iced_tiny_skia-0.14.0" }\ntiny-skia = { path = "vendor/tiny-skia-0.11.4" }\n'
if not (
    sha(manifest) == json.loads((OUT.parent / "preflight/bases.json").read_text())[0]["sha256"]
):
    raise AssertionError
manifest.write_text(after)
(OUT / "source-manifest.diff").write_text(
    "".join(
        difflib.unified_diff(
            before.splitlines(True),
            after.splitlines(True),
            fromfile="before/application/Cargo.toml",
            tofile="after/application/Cargo.toml",
        )
    )
)
save(
    "source-integration.json",
    {
        "pristine": pristine,
        "steps": steps,
        "post": {
            str(p.relative_to(ROOT)): sha(p)
            for d in [renderer, tiny]
            for p in d.rglob("*")
            if p.is_file()
        },
        "renderer_archive_absent": True,
        "omitted_published_files": [],
    },
)
print("Integrated both vendors with exact patch replay and notices.")
