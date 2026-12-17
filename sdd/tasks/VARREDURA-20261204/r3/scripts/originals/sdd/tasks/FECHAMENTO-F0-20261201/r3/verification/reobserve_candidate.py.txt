"""Bounded candidate identity and graph check from named artifacts, no Cargo."""
import difflib
import hashlib
import json
from pathlib import Path
import subprocess
import tarfile
import tomllib

HERE = Path(__file__).resolve().parent
CANDIDATE = HERE.parent / "candidate"
ROOT = Path("/tmp/ox-f0-r3-candidate-0v4c_8ho")
ARCHIVE = Path("/tmp/ox-f0-r3-origin-iN6qcGOQ/iced_tiny_skia-0.14.0.crate")
CANONICAL = Path("/home/rodrigo/Projetos/ox/application/crates/ox-app/tests/desktop.rs")


def raw(path):
    assert all(not item.is_symlink() for item in [path, *path.parents]), path
    assert path.is_file(), path
    return path.read_bytes()


def sha(path):
    return hashlib.sha256(raw(path)).hexdigest()


def normalized(identity, variant):
    return (identity.replace(f"/{variant}/", "/VARIANT/")
            .replace("iced_tiny_skia-0.14.1", "iced_tiny_skia-VERSION")
            .replace("iced_tiny_skia-0.14.0", "iced_tiny_skia-VERSION")
            .replace("#iced_tiny_skia@0.14.1", "#iced_tiny_skia@VERSION")
            .replace("#iced_tiny_skia@0.14.0", "#iced_tiny_skia@VERSION"))


def formatted(source):
    result = subprocess.run(["rustfmt", "--edition", "2024", "--emit", "stdout"],
                            input=source, capture_output=True, check=True)
    return result.stdout


def observe():
    graphs = {}
    locks = {}
    variants = {}
    canonical = raw(CANONICAL).decode()
    for variant in "ABC":
        base = ROOT / variant
        artifact = json.loads(raw(CANDIDATE / f"{variant}-artifact.json"))
        assert Path(artifact["application"]) == base / "application"
        assert artifact["native_env"] == {"OX_F0_BINARY": str(base / "frozen/ox")}
        for name, digest in artifact["binary_sha256"].items():
            assert "/" not in name and name not in [".", ".."]
            assert sha(base / "frozen" / name) == digest
        assert sha(base / "frozen/native-desktop") == artifact["native_test_binary_sha256"]
        assert sha(base / "application/Cargo.lock") == artifact["clone_lock_sha256"]
        assert sha(base / "application/crates/ox-app/tests/desktop.rs") == artifact["native_source_sha256"]
        native = raw(base / "application/crates/ox-app/tests/desktop.rs").decode()
        difference = "".join(difflib.unified_diff(canonical.splitlines(True), native.splitlines(True),
                                                fromfile="canonical/desktop.rs", tofile="clone/desktop.rs"))
        assert difference == raw(CANDIDATE / f"{variant}-native.diff").decode()
        assert 'launch_binary(&f0_native_binary())' in native
        assert 'let built = native_binary.parent().ok_or("bin parent")?;' in native
        lock = tomllib.loads(raw(base / "application/Cargo.lock").decode())
        locks[variant] = [{**package, "version": "VERSION"} if package["name"] == "iced_tiny_skia" else package
                          for package in lock["package"]]
        metadata = json.loads(raw(CANDIDATE / f"{variant}-metadata.log"))
        assert len(metadata["packages"]) == len(metadata["resolve"]["nodes"]) == 213
        graphs[variant] = {normalized(node["id"], variant):
                              {"features": node["features"],
                               "deps": sorted([{**edge, "pkg": normalized(edge["pkg"], variant)}
                                               for edge in node["deps"]], key=lambda edge: (edge["name"], edge["pkg"]))}
                          for node in metadata["resolve"]["nodes"]}
        tiny = next(package for package in metadata["packages"] if package["name"] == "iced_tiny_skia")
        tiny_node = next(node for node in metadata["resolve"]["nodes"] if node["id"] == tiny["id"])
        assert tiny_node["features"] == ["image", "wayland", "x11"]
        variants[variant] = {"frozen_hashes_match": True, "native_diff_recomputed_matches": True,
                             "linux_packages": 213, "renderer_version": tiny["version"],
                             "renderer_features": tiny_node["features"]}
    assert graphs["A"] == graphs["B"] == graphs["C"]
    assert locks["A"] == locks["B"] == locks["C"]
    different = []
    test_attachments = []
    archive_members = []
    with tarfile.open(ARCHIVE, "r:gz") as archive:
        for member in archive.getmembers():
            assert member.isfile() and member.name.startswith("iced_tiny_skia-0.14.0/")
            relative = member.name.removeprefix("iced_tiny_skia-0.14.0/")
            assert ".." not in Path(relative).parts
            original = archive.extractfile(member).read()
            current_b = raw(ROOT / "B/iced_tiny_skia-0.14.0" / relative)
            if current_b != original:
                # After freezing the runtime binaries, the implementer attached
                # test-only modules/wrappers. Check production bytes separately.
                if relative == "src/lib.rs":
                    suffix = b"\n#[cfg(test)]\nmod f0_offscreen;\n"
                    assert current_b.endswith(suffix)
                    assert current_b.removesuffix(suffix) == original
                elif relative == "src/window/compositor.rs":
                    marker = b"\n#[cfg(test)]\npub(crate) fn f0_union_for_test"
                    assert current_b.count(marker) == 1
                    production, test = current_b.split(marker)
                    assert test.decode().strip() == '''(damage: Vec<Rectangle>) -> Vec<Rectangle> {
    if damage.len() > 1 {
        vec![damage.iter().skip(1).fold(damage[0], |b, r| b.union(r))]
    } else {
        damage
    }
}'''
                    assert formatted(production + b"\n") == formatted(original)
                else:
                    raise AssertionError(f"unexpected B source change: {relative}")
                test_attachments.append(relative)
            archive_members.append(relative)
            if raw(ROOT / "C/iced_tiny_skia-0.14.0" / relative) != original:
                different.append(relative)
    assert different == ["src/lib.rs", "src/window/compositor.rs"]
    license_bytes = raw(HERE.parent / "origin/upstream-LICENSE")
    notice_binding = json.loads(raw(CANDIDATE / "notice-binding.json"))
    for variant in "BC":
        vendor = ROOT / variant / "iced_tiny_skia-0.14.0"
        assert raw(vendor / "LICENSE") == license_bytes
        record = next(item for item in notice_binding["binding"] if item["variant"] == variant)
        assert sha(vendor / "LICENSE") == record["license_sha256"]
        assert sha(vendor / "OX-NOTICE.md") == record["notice_sha256"]
        assert b"3997291f318a8bc06fa522f5579836fb3feb94df" in raw(vendor / "OX-NOTICE.md")
    return {"status": "PASS", "variants": variants, "B_archive_members_checked": archive_members,
            "B_postfreeze_test_attachments": test_attachments,
            "C_archive_changed_members_including_test_attachments": different, "locks_equal_except_renderer_version": True,
            "linux_resolved_edges_kinds_features_equal_except_renderer_identity": True,
            "B_C_license_bytes_identical_to_exact_upstream": True,
            "method": "Recomputed native diffs, hashes, archive bytes, rustfmt-normalized B production compositor and graph normalization from archived Cargo metadata.",
            "limits": ["Cargo resolution not rerun by this command; graph is recomposed from archived metadata.",
                       "No binary rebuild; frozen bytes checked against producer build bindings.",
                       "Identity does not prove behavior, performance or adequate test assertions."]}


if __name__ == "__main__":
    print(json.dumps(observe(), indent=2))
