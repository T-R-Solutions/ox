"""Bounded candidate identity and graph check from named artifacts, no Cargo."""

import difflib
import hashlib
import json
import os
import stat
import subprocess
import tarfile
import tomllib
from pathlib import Path

RUSTFMT = "/home/rodrigo/.rustup/toolchains/1.99.1-x86_64-unknown-linux-gnu/bin/rustfmt"
RUSTFMT_SHA256 = "68cb47a2a38daa8ff2ec6d623a2374b0a165d77ec74f1f654216665018c04598"


def checked_rustfmt(command):
    if command != RUSTFMT:
        raise ValueError("Expected the explicitly pinned current rustfmt successor")
    unsafe_mode = 0o022 | stat.S_ISUID | stat.S_ISGID
    ancestors = (
        ("/", 0),
        ("/home", 0),
        ("/home/rodrigo", 1000),
        ("/home/rodrigo/.rustup", 1000),
        ("/home/rodrigo/.rustup/toolchains", 1000),
        ("/home/rodrigo/.rustup/toolchains/1.99.1-x86_64-unknown-linux-gnu", 1000),
        ("/home/rodrigo/.rustup/toolchains/1.99.1-x86_64-unknown-linux-gnu/bin", 1000),
    )
    try:
        for name, uid in ancestors:
            directory = Path(name)
            info = directory.lstat()
            if (
                not stat.S_ISDIR(info.st_mode)
                or info.st_uid != uid
                or info.st_mode & unsafe_mode
                or not info.st_mode & 0o111
                or not os.access(directory, os.X_OK)
            ):
                raise ValueError(f"Expected a protected current-toolchain ancestor: {name}")
        binary = Path(command)
        info = binary.lstat()
        if (
            not stat.S_ISREG(info.st_mode)
            or info.st_uid != 1000
            or info.st_mode & unsafe_mode
            or not info.st_mode & 0o111
            or not os.access(binary, os.X_OK)
        ):
            raise ValueError("Expected the protected uid1000 current rustfmt executable")
        with binary.open("rb") as source:
            if hashlib.file_digest(source, "sha256").hexdigest() != RUSTFMT_SHA256:
                raise ValueError("Current rustfmt SHA-256 differs from the qualified successor")
    except OSError as error:
        raise ValueError("Cannot qualify the pinned current rustfmt successor") from error


HERE = Path(__file__).resolve().parent
CANDIDATE = HERE.parent / "candidate"
ROOT = Path("/tmp/ox-f0-r3-candidate-0v4c_8ho")
ARCHIVE = Path("/tmp/ox-f0-r3-origin-iN6qcGOQ/iced_tiny_skia-0.14.0.crate")
CANONICAL = Path("/home/rodrigo/Projetos/ox/application/crates/ox-app/tests/desktop.rs")


def raw(path):
    if not (all(not item.is_symlink() for item in [path, *path.parents])):
        raise AssertionError(path)
    if not (path.is_file()):
        raise AssertionError(path)
    return path.read_bytes()


def sha(path):
    return hashlib.sha256(raw(path)).hexdigest()


def normalized(identity, variant):
    return (
        identity.replace(f"/{variant}/", "/VARIANT/")
        .replace("iced_tiny_skia-0.14.1", "iced_tiny_skia-VERSION")
        .replace("iced_tiny_skia-0.14.0", "iced_tiny_skia-VERSION")
        .replace("#iced_tiny_skia@0.14.1", "#iced_tiny_skia@VERSION")
        .replace("#iced_tiny_skia@0.14.0", "#iced_tiny_skia@VERSION")
    )


def formatted(source):
    checked_rustfmt(RUSTFMT)
    result = subprocess.run(
        ["/home/rodrigo/.rustup/toolchains/1.99.1-x86_64-unknown-linux-gnu/bin/rustfmt", "--edition", "2024", "--emit", "stdout"],
        input=source,
        capture_output=True,
        check=True,
    )
    return result.stdout


def observe():
    graphs = {}
    locks = {}
    variants = {}
    canonical = raw(CANONICAL).decode()
    for variant in "ABC":
        base = ROOT / variant
        artifact = json.loads(raw(CANDIDATE / f"{variant}-artifact.json"))
        if not (Path(artifact["application"]) == base / "application"):
            raise AssertionError
        if not (artifact["native_env"] == {"OX_F0_BINARY": str(base / "frozen/ox")}):
            raise AssertionError
        for name, digest in artifact["binary_sha256"].items():
            if not ("/" not in name and name not in [".", ".."]):
                raise AssertionError
            if not (sha(base / "frozen" / name) == digest):
                raise AssertionError
        if not (sha(base / "frozen/native-desktop") == artifact["native_test_binary_sha256"]):
            raise AssertionError
        if not (sha(base / "application/Cargo.lock") == artifact["clone_lock_sha256"]):
            raise AssertionError
        if not (
            sha(base / "application/crates/ox-app/tests/desktop.rs")
            == artifact["native_source_sha256"]
        ):
            raise AssertionError
        native = raw(base / "application/crates/ox-app/tests/desktop.rs").decode()
        difference = "".join(
            difflib.unified_diff(
                canonical.splitlines(True),
                native.splitlines(True),
                fromfile="canonical/desktop.rs",
                tofile="clone/desktop.rs",
            )
        )
        if not (difference == raw(CANDIDATE / f"{variant}-native.diff").decode()):
            raise AssertionError
        if "launch_binary(&f0_native_binary())" not in native:
            raise AssertionError
        if 'let built = native_binary.parent().ok_or("bin parent")?;' not in native:
            raise AssertionError
        lock = tomllib.loads(raw(base / "application/Cargo.lock").decode())
        locks[variant] = [
            {**package, "version": "VERSION"} if package["name"] == "iced_tiny_skia" else package
            for package in lock["package"]
        ]
        metadata = json.loads(raw(CANDIDATE / f"{variant}-metadata.log"))
        if not (len(metadata["packages"]) == len(metadata["resolve"]["nodes"]) == 213):
            raise AssertionError
        graphs[variant] = {
            normalized(node["id"], variant): {
                "features": node["features"],
                "deps": sorted(
                    [{**edge, "pkg": normalized(edge["pkg"], variant)} for edge in node["deps"]],
                    key=lambda edge: (edge["name"], edge["pkg"]),
                ),
            }
            for node in metadata["resolve"]["nodes"]
        }
        tiny = next(
            package for package in metadata["packages"] if package["name"] == "iced_tiny_skia"
        )
        tiny_node = next(node for node in metadata["resolve"]["nodes"] if node["id"] == tiny["id"])
        if not (tiny_node["features"] == ["image", "wayland", "x11"]):
            raise AssertionError
        variants[variant] = {
            "frozen_hashes_match": True,
            "native_diff_recomputed_matches": True,
            "linux_packages": 213,
            "renderer_version": tiny["version"],
            "renderer_features": tiny_node["features"],
        }
    if not (graphs["A"] == graphs["B"] == graphs["C"]):
        raise AssertionError
    if not (locks["A"] == locks["B"] == locks["C"]):
        raise AssertionError
    different = []
    test_attachments = []
    archive_members = []
    with tarfile.open(ARCHIVE, "r:gz") as archive:
        for member in archive.getmembers():
            if not (member.isfile() and member.name.startswith("iced_tiny_skia-0.14.0/")):
                raise AssertionError
            relative = member.name.removeprefix("iced_tiny_skia-0.14.0/")
            if not (".." not in Path(relative).parts):
                raise AssertionError
            original = archive.extractfile(member).read()
            current_b = raw(ROOT / "B/iced_tiny_skia-0.14.0" / relative)
            if current_b != original:
                # After freezing the runtime binaries, the implementer attached
                # test-only modules/wrappers. Check production bytes separately.
                if relative == "src/lib.rs":
                    suffix = b"\n#[cfg(test)]\nmod f0_offscreen;\n"
                    if not (current_b.endswith(suffix)):
                        raise AssertionError
                    if not (current_b.removesuffix(suffix) == original):
                        raise AssertionError
                elif relative == "src/window/compositor.rs":
                    marker = b"\n#[cfg(test)]\npub(crate) fn f0_union_for_test"
                    if not (current_b.count(marker) == 1):
                        raise AssertionError
                    production, test = current_b.split(marker)
                    if not (
                        test.decode().strip()
                        == "(damage: Vec<Rectangle>) -> Vec<Rectangle> {\n    if damage.len() > 1 {\n        vec![damage.iter().skip(1).fold(damage[0], |b, r| b.union(r))]\n    } else {\n        damage\n    }\n}"
                    ):
                        raise AssertionError
                    if not (formatted(production + b"\n") == formatted(original)):
                        raise AssertionError
                else:
                    raise AssertionError(f"unexpected B source change: {relative}")
                test_attachments.append(relative)
            archive_members.append(relative)
            if raw(ROOT / "C/iced_tiny_skia-0.14.0" / relative) != original:
                different.append(relative)
    if not (different == ["src/lib.rs", "src/window/compositor.rs"]):
        raise AssertionError
    license_bytes = raw(HERE.parent / "origin/upstream-LICENSE")
    notice_binding = json.loads(raw(CANDIDATE / "notice-binding.json"))
    for variant in "BC":
        vendor = ROOT / variant / "iced_tiny_skia-0.14.0"
        if not (raw(vendor / "LICENSE") == license_bytes):
            raise AssertionError
        record = next(item for item in notice_binding["binding"] if item["variant"] == variant)
        if not (sha(vendor / "LICENSE") == record["license_sha256"]):
            raise AssertionError
        if not (sha(vendor / "OX-NOTICE.md") == record["notice_sha256"]):
            raise AssertionError
        if b"3997291f318a8bc06fa522f5579836fb3feb94df" not in raw(vendor / "OX-NOTICE.md"):
            raise AssertionError
    return {
        "status": "PASS",
        "variants": variants,
        "B_archive_members_checked": archive_members,
        "B_postfreeze_test_attachments": test_attachments,
        "C_archive_changed_members_including_test_attachments": different,
        "locks_equal_except_renderer_version": True,
        "linux_resolved_edges_kinds_features_equal_except_renderer_identity": True,
        "B_C_license_bytes_identical_to_exact_upstream": True,
        "method": "Recomputed native diffs, hashes, archive bytes, B production compositor normalized with the explicitly pinned current rustfmt successor (historical formatter identity not established) and graph normalization from archived Cargo metadata.",
        "limits": [
            "Cargo resolution not rerun by this command; graph is recomposed from archived metadata.",
            "No binary rebuild; frozen bytes checked against producer build bindings.",
            "Identity does not prove behavior, performance or adequate test assertions.",
        ],
    }


if __name__ == "__main__":
    print(json.dumps(observe(), indent=2))
