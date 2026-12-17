import hashlib
import io
import json
import os
import stat
import tarfile
import tomllib
from pathlib import Path

OUT = Path(__file__).resolve().parent
ROOT = Path("/tmp/ox-f0-r4-candidate-D4")
BASE = Path("/tmp/ox-f0-r4-candidate-D3")
SKIA = Path(
    "/home/rodrigo/Projetos/ox/.cache/ox/cargo-home/registry/src/index.crates.io-1949cf8c6b5b557f/tiny-skia-0.11.4"
)


def sha(b):
    return hashlib.sha256(b).hexdigest()


def checked_path(path, root, *, optional=False, directory=False):
    if ".." in path.parts or ".." in root.parts:
        raise ValueError(f"Parent traversal is not permitted: {path}")
    path = path.absolute()
    root = root.absolute()
    if not path.is_relative_to(root):
        raise ValueError(f"Path is outside the declared root: {path}")
    components = [*reversed(path.parents), path]
    for current in components[1:]:
        try:
            info = current.lstat()
        except FileNotFoundError:
            if optional and current == path:
                return None
            raise
        is_directory = current != path or directory
        valid_type = stat.S_ISDIR(info.st_mode) if is_directory else stat.S_ISREG(info.st_mode)
        system_tmp = current == Path("/tmp")
        trusted_tmp = system_tmp and info.st_mode & stat.S_ISVTX
        owned = info.st_uid in (0, os.getuid()) or trusted_tmp
        if current.is_relative_to(root):
            owned = info.st_uid == os.getuid()
        if (
            not valid_type
            or not owned
            or (info.st_mode & 0o022 and not trusted_tmp)
        ):
            raise ValueError(
                f"Expected an owned ordinary path protected from other writers: {current}"
            )
    return path


def main():
    if checked_path(ROOT, ROOT, optional=True, directory=True) is not None:
        raise FileExistsError(f"Candidate root already exists: {ROOT}")
    receipt_paths = (OUT / "D4-location.json", OUT / "D4-source-copy.json")
    for path in receipt_paths:
        if checked_path(path, OUT, optional=True) is not None:
            raise FileExistsError(f"Candidate receipt already exists: {path}")
    originals = {}
    roots = {}

    def snapshot(path, root):
        checked_path(path, root)
        content = path.read_bytes()
        if path in originals and originals[path] != content:
            raise RuntimeError(f"Source changed while preparing candidate: {path}")
        originals[path] = content
        roots[path] = root
        return content

    manifest = OUT / "pre-build-inputs.json"
    inputs = json.loads(snapshot(manifest, OUT))
    changes = {}
    record = {}
    for name, expected in inputs.items():
        path = Path(name)
        content = snapshot(path, BASE)
        if sha(content) != expected:
            raise AssertionError(name)
        destination = ROOT / path.relative_to(BASE)
        changes[destination] = content
        record[str(destination)] = expected
    archive = SKIA.parents[2] / "cache/index.crates.io-1949cf8c6b5b557f/tiny-skia-0.11.4.crate"
    lock = tomllib.loads(snapshot(BASE / "application/Cargo.lock", BASE).decode())
    expected = next(
        item["checksum"]
        for item in lock["package"]
        if item["name"] == "tiny-skia" and item["version"] == "0.11.4"
    )
    package = snapshot(archive, SKIA.parents[2])
    if sha(package) != expected:
        raise AssertionError("Package checksum does not match the frozen lock")
    with tarfile.open(fileobj=io.BytesIO(package)) as archive_file:
        for member in archive_file.getmembers():
            if not member.name.startswith("tiny-skia-0.11.4/") or ".." in Path(member.name).parts:
                raise AssertionError(member.name)
            if member.isdir():
                continue
            if not member.isfile():
                raise AssertionError(member.name)
            destination = ROOT / member.name
            if destination in changes:
                raise ValueError(f"Duplicate candidate destination: {member.name}")
            with archive_file.extractfile(member) as stream:
                content = stream.read()
            changes[destination] = content
            record[str(destination)] = sha(content)
    manifest_destination = ROOT / "application/Cargo.toml"
    changes[manifest_destination] += b'\ntiny-skia = { path = "../tiny-skia-0.11.4" }\n'
    location = {
        "root": str(ROOT),
        "base": str(BASE),
        "extra_source": str(SKIA),
        "scope": "T24 opt-in scanner clip; exact manifests; original D3 retained",
    }
    copy_record = {
        "base_inputs": len(inputs),
        "tiny_skia_package_checksum": expected,
        "extra_archive": str(archive),
        "inputs": record,
    }
    for path, original in originals.items():
        checked_path(path, roots[path])
        if path.read_bytes() != original:
            raise RuntimeError(f"Source changed before creating candidate: {path}")
    if checked_path(ROOT, ROOT, optional=True, directory=True) is not None:
        raise FileExistsError(f"Candidate root appeared while preparing inputs: {ROOT}")
    for path in receipt_paths:
        if checked_path(path, OUT, optional=True) is not None:
            raise FileExistsError(f"Candidate receipt appeared while preparing inputs: {path}")
    ROOT.mkdir(mode=0o700)
    for destination, content in changes.items():
        destination.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
        with destination.open("xb") as stream:
            stream.write(content)
    for path, value in zip(receipt_paths, (location, copy_record), strict=True):
        with path.open("x") as stream:
            json.dump(value, stream, indent=2)
            stream.write("\n")
    print("copied", len(record), "inputs; added only local same-version source patch")


if __name__ == "__main__":
    main()
