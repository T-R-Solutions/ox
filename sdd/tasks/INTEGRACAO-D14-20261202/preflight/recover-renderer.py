"""Recover the verified 0.14.0 source tree from retained product inputs."""

import json
import subprocess
import sys
from hashlib import sha1, sha256
from pathlib import Path

ROOT = Path("/home/rodrigo/Projetos/ox")
PREVIOUS = ROOT / "sdd/tasks/FECHAMENTO-F0-20261201/r3"
CACHE = (
    ROOT
    / ".cache/ox/cargo-home/registry/src/index.crates.io-1949cf8c6b5b557f/iced_tiny_skia-0.14.1"
)
INPUTS = Path("dependencies/upstream-differences.json")
UPSTREAM = Path("origin/upstream-bindings.json")
RENDERER_FILES = {
    "Cargo.toml",
    "Cargo.toml.orig",
    ".cargo_vcs_info.json",
    "src/engine.rs",
    "src/geometry.rs",
    "src/layer.rs",
    "src/lib.rs",
    "src/primitive.rs",
    "src/raster.rs",
    "src/settings.rs",
    "src/text.rs",
    "src/vector.rs",
    "src/window.rs",
    "src/window/compositor.rs",
}


def digest(data):
    return sha256(data).hexdigest()


def read(path):
    if not path.is_file() or path.resolve(strict=True) != path:
        raise ValueError(f"Expected an exact regular input: {path}")
    return path.read_bytes()


def restore(destination):
    inputs = json.loads(read(PREVIOUS / INPUTS))
    upstream = json.loads(read(PREVIOUS / UPSTREAM))
    if {row["path"] for row in inputs} != RENDERER_FILES or len(inputs) != len(RENDERER_FILES):
        raise ValueError("Unexpected archived renderer file list")
    destination.mkdir(mode=0o700)
    checks = []
    for row in inputs:
        name = row["path"]
        original = CACHE / name
        data = read(original)
        if digest(data) != row["A_sha256"]:
            raise ValueError(f"Cached 0.14.1 bytes differ: {name}")
        patch = None
        if not row["equal"]:
            patch_path = PREVIOUS / "dependencies" / f"source-{name.replace('/', '_')}.diff"
            patch = read(patch_path)
            if name == ".cargo_vcs_info.json":
                old = json.loads(data)["git"]["sha1"].encode()
                new = upstream["commit"].encode()
                if (
                    data.count(old) != 1
                    or b'-    "sha1": "' + old + b'"' not in patch
                    or b'+    "sha1": "' + new + b'"' not in patch
                ):
                    raise ValueError("Cached VCS input differs from archived delta")
                data = data.replace(old, new)
            else:
                data = subprocess.run(
                    [
                        "/usr/bin/patch",
                        "--batch",
                        "--forward",
                        "--fuzz=0",
                        "--reject-file=-",
                        "--output=-",
                        str(original),
                    ],
                    input=patch,
                    cwd=destination,
                    stdout=subprocess.PIPE,
                    check=True,
                ).stdout
        if digest(data) != row["B_sha256"]:
            raise ValueError(f"Recovered 0.14.0 bytes differ: {name}")
        target = destination / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
        checks.append(
            {
                "file": name,
                "cached_sha256": row["A_sha256"],
                "delta_sha256": digest(patch) if patch is not None else None,
                "recovered_sha256": digest(data),
            }
        )
    cached_lock = read(CACHE / "Cargo.lock")
    version_row = b'name = "iced_tiny_skia"\nversion = "0.14.1"\n'
    lock = cached_lock.replace(version_row, version_row.replace(b"0.14.1", b"0.14.0"))
    expected_lock = "7a704444ec46f25945b7b5e1d66598c7b4b0d71edecb72cf0f2c775956b125a9"
    if cached_lock.count(version_row) != 1 or digest(lock) != expected_lock:
        raise ValueError("Recovered published standalone lock differs from the D12 source binding")
    (destination / "Cargo.lock").write_bytes(lock)
    checks.append(
        {
            "file": "Cargo.lock",
            "cached_sha256": digest(cached_lock),
            "delta": "only the root package version, verified against the D12 source binding",
            "recovered_sha256": digest(lock),
        }
    )
    notice = read(PREVIOUS / "origin/upstream-LICENSE")
    (destination / "LICENSE").write_bytes(notice)
    git_checks = []
    for blob in upstream["checked_blobs"]:
        path = blob["upstream_path"]
        if path == "Cargo.toml":
            data = read(PREVIOUS / "origin/upstream-workspace.toml")
        else:
            name = (
                "Cargo.toml.orig"
                if path == "tiny_skia/Cargo.toml"
                else path.removeprefix("tiny_skia/")
            )
            if name not in RENDERER_FILES | {"LICENSE"}:
                raise ValueError(f"Unexpected archived upstream path: {path}")
            data = read(destination / name)
        # Git object identity only; the independent SHA-256 binding below verifies bytes.
        git_identity = sha1(
            f"blob {len(data)}\0".encode() + data, usedforsecurity=False
        ).hexdigest()
        if (
            len(data) != blob["bytes"]
            or digest(data) != blob["sha256"]
            or git_identity != blob["git_blob_sha1"]
        ):
            raise ValueError(f"Recovered bytes do not match upstream: {path}")
        git_checks.append(
            {"upstream_path": path, "sha256": digest(data), "git_blob_sha1": git_identity}
        )
    return {
        "destination": str(destination),
        "cache": str(CACHE),
        "tree": upstream["tree"],
        "commit": upstream["commit"],
        "historical_publication_sha256": upstream["archive_sha256"],
        "published_source_files": checks,
        "upstream_blobs_verified": git_checks,
        "limits": [
            "Published archive container absent; the historical archive digest is from the prior observation.",
            "All 15 regular archive members are recovered from retained inputs. The consumer uses its own workspace lock.",
        ],
    }


if __name__ == "__main__":
    path = Path(sys.argv[1])
    if path.parent != Path("/tmp") or not path.name.startswith("oxd14-"):
        raise SystemExit("Destination must be an unused directory immediately under /tmp/oxd14-*")
    print(json.dumps(restore(path), indent=2))
