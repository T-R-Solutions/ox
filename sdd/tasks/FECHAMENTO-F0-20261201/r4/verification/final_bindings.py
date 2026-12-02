"""Read-only D12 source/frozen/impact checks against exact nominal manifests."""
import hashlib
import json
from pathlib import Path
import tomllib
import d2

HERE = Path(__file__).resolve().parent
OPT = HERE.parent / "optimization"
ROOT = Path("/tmp/ox-f0-r4-candidate-D12")


def read(path):
    assert all(not p.is_symlink() for p in [path, *path.parents])
    return path.read_bytes()


def main():
    before = json.loads(read(OPT / "D12-pre-build-inputs.json"))
    after = json.loads(read(OPT / "D12-post-build-bindings.json"))
    assert before == after["source_inputs"]
    assert len(before) == 389
    assert all(Path(p).is_relative_to(ROOT) for p in before)
    assert all(hashlib.sha256(read(Path(p))).hexdigest() == digest for p, digest in before.items())
    artifact = json.loads(read(OPT / "D12-artifact.json"))
    binaries = []
    for name, digest in artifact["binary_sha256"].items():
        path = ROOT / "frozen" / name
        assert hashlib.sha256(read(path)).hexdigest() == digest
        binaries.append(name)
    for key in ("app_binary", "native_test_binary", "renderer_test_binary", "test_binary"):
        assert hashlib.sha256(read(Path(artifact[key]))).hexdigest() == artifact[key + "_sha256"]
    source = json.loads(read(OPT / "D12-backend-impact.json"))
    differences = []
    for row in source["source_inputs"]:
        left, right = Path(row["D2_path"]), Path(row["D12_path"])
        assert left.is_relative_to("/tmp/ox-f0-r4-candidate-D2") and right.is_relative_to(ROOT)
        first, second = read(left), read(right)
        assert hashlib.sha256(first).hexdigest() == row["D2_sha256"]
        assert hashlib.sha256(second).hexdigest() == row["D12_sha256"]
        if first != second:
            differences.append(row["relative"])
    assert sorted(differences) == sorted(["application/Cargo.toml", "application/Cargo.lock", "application/crates/ox-ui/src/desktop.rs"])
    old_manifest = tomllib.loads(read(Path("/tmp/ox-f0-r4-candidate-D2/application/Cargo.toml")).decode())
    new_manifest = tomllib.loads(read(ROOT / "application/Cargo.toml").decode())
    assert new_manifest["patch"]["crates-io"].pop("tiny-skia") == {"path": "../tiny-skia-0.11.4"}
    assert old_manifest == new_manifest
    old_lock = tomllib.loads(read(Path("/tmp/ox-f0-r4-candidate-D2/application/Cargo.lock")).decode())
    new_lock = tomllib.loads(read(ROOT / "application/Cargo.lock").decode())
    old_tiny, = [p for p in old_lock["package"] if p["name"] == "tiny-skia" and p["version"] == "0.11.4"]
    old_tiny.pop("source")
    old_tiny.pop("checksum")
    assert old_lock == new_lock
    fixture_names = list(source["fixture_binaries"])
    for name in fixture_names:
        assert read(ROOT / "frozen" / name) == read(Path("/tmp/ox-f0-r4-candidate-D/frozen") / name)
    graph, _ = d2.graph(HERE / "D12-metadata-replay.raw.json")
    starts = [key for key in graph if key[0] == "ox-verification"]
    assert len(starts) == 1
    seen, pending = set(), starts[:]
    while pending:
        node = pending.pop()
        if node not in seen:
            seen.add(node)
            pending.extend(edge[1] for edge in graph[node]["edges"])
    assert not any(name in ("tiny-skia", "iced_tiny_skia") for name, _ in seen)
    mit = read(ROOT / "iced_tiny_skia-0.14.0/LICENSE")
    assert mit == read(HERE.parents[1] / "r3/origin/upstream-LICENSE")
    result = {"status": "D12_BINDINGS_AND_IMPACT_RECOMPOSED", "source_inputs_pre_post_current": 389,
              "frozen_binary_names_verified": binaries, "app_native_renderer_collector_verified": True,
              "backend_source_rows_checked": len(source["source_inputs"]), "backend_changed_rows": differences,
              "cargo_manifest_delta": "Only add local same-version tiny-skia patch",
              "cargo_lock_delta": "Only remove registry source/checksum from tiny-skia 0.11.4",
              "desktop_change": "Scoped source diff inspected: formatting of existing width/height environment expressions only",
              "six_fixtures_byte_equal_D_baseline": fixture_names,
              "history_reachable_packages": sorted(name + "@" + version for name, version in seen),
              "history_reaches_renderer": False, "renderer_MIT_notice_exact_qualified_upstream": True,
              "method": "Current bytes against exact pre/post manifest; exact frozen binaries, parsed manifest/lock delta, 129 source pairs and six fixture byte comparisons; own reachability on replayed Linux graph.",
              "limits": "No independent GUI rebuild or backend/history benchmark. f0_measure call boundary inspected in actual unchanged source; package ox-ui reaches renderer dependencies, so no renderer-free package claim. Build/linker effects unmeasured. Advisory snapshot retained rather than refreshed."}
    (HERE / "D12-bindings-impact-independent.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
