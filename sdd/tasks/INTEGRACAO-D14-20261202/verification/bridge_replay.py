"""Check final compiler units, source deltas and frozen binary bindings."""

import hashlib
import importlib.util
import json
import sys
import tarfile
import tomllib
from pathlib import Path

sys.dont_write_bytecode = True
ROOT = Path("/home/rodrigo/Projetos/ox")
BASE = ROOT / "sdd/tasks/INTEGRACAO-D14-20261202"
IMPL = BASE / "implementation/final"
CLONE = Path("/tmp/oxd14-final-instrumental")
FROZEN = Path("/tmp/oxd14-final-frozen")


def read(path):
    if not (path.is_file() and path.resolve(strict=True) == path):
        raise AssertionError(path)
    return path.read_bytes()


def digest(path):
    return hashlib.sha256(read(path)).hexdigest()


def units(path, metadata):
    names = {p["id"]: p["name"] + "@" + p["version"] for p in metadata["packages"]}
    result = {}
    for line in read(path).splitlines():
        if not line.startswith(b"{"):
            continue
        row = json.loads(line)
        if row.get("reason") != "compiler-artifact":
            continue
        if row["profile"]["test"] is not False:
            raise AssertionError
        key = (names[row["package_id"]], row["target"]["name"], tuple(row["target"]["kind"]))
        value = {"features": sorted(row["features"]), "profile": row["profile"]}
        if not (key not in result or result[key] == value):
            raise AssertionError
        result[key] = value
    return result


def main():
    spec = importlib.util.spec_from_file_location(
        "strict_patches", BASE / "verification/patches_replay.py"
    )
    patches = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(patches)
    normal_metadata = json.loads(read(IMPL / "dependencies-metadata-final.stdout"))
    instrumental_metadata = json.loads(read(IMPL / "build-instrumental-metadata.stdout"))
    normal = units(IMPL / "build-normal.stdout", normal_metadata)
    instrumental = units(IMPL / "build-instrumental.stdout", instrumental_metadata)
    if not (normal == instrumental):
        raise AssertionError
    if not (not any(key[0].startswith(("rustybuzz@", "iced_wgpu@")) for key in normal)):
        raise AssertionError
    special = {}
    for target in ("ox", "iced_tiny_skia", "tiny_skia", "usvg", "resvg", "x11rb"):
        (row,) = [value for key, value in normal.items() if key[1] == target]
        profile = row["profile"]
        if not (
            profile["opt_level"] == ("3" if target in ("iced_tiny_skia", "tiny_skia") else "0")
        ):
            raise AssertionError
        if not (
            profile["debuginfo"] == 0 and profile["debug_assertions"] and profile["overflow_checks"]
        ):
            raise AssertionError
        special[target] = row
    if not (special["usvg"]["features"] == []):
        raise AssertionError
    if not (special["resvg"]["features"] == ["gif", "image-webp", "raster-images"]):
        raise AssertionError
    if not ("xtest" not in special["x11rb"]["features"]):
        raise AssertionError
    npre, npost = [
        json.loads(read(IMPL / name))
        for name in ("build-normal-pre-inputs.json", "build-normal-post-inputs.json")
    ]
    if not (npre == npost):
        raise AssertionError
    for name, expected in npre.items():
        path = Path(name)
        if not (path.is_relative_to(ROOT / "application")):
            raise AssertionError
        if not (digest(path) == expected):
            raise AssertionError
    ipre, ipost = [
        json.loads(read(IMPL / name))
        for name in ("build-instrumental-pre-inputs.json", "build-instrumental-post-inputs.json")
    ]
    for name, expected in ipost.items():
        path = Path(name)
        if not (
            path.is_relative_to(CLONE / "application")
            or path.is_relative_to(CLONE / "iced_winit-0.14.1")
        ):
            raise AssertionError
        if not (digest(path) == expected):
            raise AssertionError
    if not (
        set(ipost) - set(ipre) == {str(CLONE / "application/crates/ox-app/tests/f0_collector.rs")}
    ):
        raise AssertionError
    changed_post = {name for name in ipre.keys() & ipost.keys() if ipre[name] != ipost[name]}
    if not (changed_post == {str(CLONE / "application/crates/ox-app/tests/desktop.rs")}):
        raise AssertionError
    source_deltas = []
    for name in npre:
        relative = Path(name).relative_to(ROOT)
        other = CLONE / relative
        if str(other) not in ipre:
            raise AssertionError
        if npre[name] != ipre[str(other)]:
            source_deltas.append(relative.as_posix())
    if not (
        sorted(source_deltas)
        == [
            "application/Cargo.lock",
            "application/Cargo.toml",
            "application/crates/ox-ui/src/desktop.rs",
        ]
    ):
        raise AssertionError
    expected_manifest = (
        read(ROOT / "application/Cargo.toml") + b'iced_winit = { path = "../iced_winit-0.14.1" }\n'
    )
    if not (read(CLONE / "application/Cargo.toml") == expected_manifest):
        raise AssertionError
    before = tomllib.loads(read(ROOT / "application/Cargo.lock").decode())
    after = tomllib.loads(read(CLONE / "application/Cargo.lock").decode())
    before = {(p["name"], p["version"]): p for p in before["package"]}
    after = {(p["name"], p["version"]): p for p in after["package"]}
    if not (before.keys() == after.keys()):
        raise AssertionError
    if not ([key for key in before if before[key] != after[key]] == [("iced_winit", "0.14.1")]):
        raise AssertionError
    expected = dict(before[("iced_winit", "0.14.1")])
    expected.pop("source")
    expected.pop("checksum")
    if not (expected == after[("iced_winit", "0.14.1")]):
        raise AssertionError
    geometry, _ = patches.apply(
        read(ROOT / "application/crates/ox-ui/src/desktop.rs"),
        read(IMPL / "build-instrumental-geometry.diff"),
    )
    if not (geometry == read(CLONE / "application/crates/ox-ui/src/desktop.rs")):
        raise AssertionError
    archive = Path(
        "/tmp/oxd14-cargo-home/registry/cache/index.crates.io-1949cf8c6b5b557f/iced_winit-0.14.1.crate"
    )
    if not (digest(archive) == before[("iced_winit", "0.14.1")]["checksum"]):
        raise AssertionError
    winit_files = []
    with tarfile.open(archive) as bundle:
        for name in ipre:
            path = Path(name)
            if not path.is_relative_to(CLONE / "iced_winit-0.14.1"):
                continue
            relative = path.relative_to(CLONE).as_posix()
            expected = bundle.extractfile(relative).read()
            if path == CLONE / "iced_winit-0.14.1/src/lib.rs":
                expected, _ = patches.apply(
                    expected,
                    read(ROOT / "sdd/tasks/FECHAMENTO-F0-20261201/client/iced_winit-complete.diff"),
                )
            if not (read(path) == expected):
                raise AssertionError
            winit_files.append(relative)
    artifact = json.loads(read(FROZEN / "artifact.json"))
    if not (artifact == json.loads(read(IMPL / "build-artifact.json"))):
        raise AssertionError
    for key in ("app_binary", "test_binary", "native_app_binary", "native_test_binary"):
        path = Path(artifact[key])
        if not (path.is_relative_to(FROZEN)):
            raise AssertionError
        if not (digest(path) == artifact[key + "_sha256"]):
            raise AssertionError
    for name in ("build-normal-freeze.json", "build-instrumental-freeze.json"):
        record = json.loads(read(IMPL / name))
        if not (record["frozen_before_native_or_test"]):
            raise AssertionError
        for path, expected in record["binaries"].items():
            path = Path(path)
            if not (path.is_relative_to(FROZEN)):
                raise AssertionError
            if not (digest(path) == expected):
                raise AssertionError
    result = {
        "status": "FINAL_NORMAL_INSTRUMENTAL_BRIDGE_RECOMPOSED",
        "compiler_units_equal": len(normal),
        "compiled_packages": len({key[0] for key in normal}),
        "profiles_and_features": special,
        "normal_sources_current": len(npre),
        "instrumental_sources_current": len(ipost),
        "prebuild_source_deltas": source_deltas,
        "winit_archive_files_and_exact_timer_patch_checked": winit_files,
        "native_after_freeze_changes": sorted(changed_post | (set(ipost) - set(ipre))),
        "frozen_bindings_current": True,
        "rustybuzz_and_wgpu_absent_from_compiler_units": True,
        "method": "Independently normalize both raw compiler-artifact streams by metadata identities; compare profiles/features, read and bind all named real sources and frozen executables, reconstruct geometry and exact upstream timer patch, compare lock/manifests semantically.",
        "limits": "No independent compilation or binary reproducibility claim. Build-before-test ordering is documented by producing sequence and freeze records; native test features are separate from both accepted app freezes.",
    }
    (BASE / "verification/bridge-independent.json").write_text(json.dumps(result, indent=2) + "\n")
    print(
        json.dumps(
            {
                k: v
                for k, v in result.items()
                if k
                not in (
                    "profiles_and_features",
                    "winit_archive_files_and_exact_timer_patch_checked",
                )
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
