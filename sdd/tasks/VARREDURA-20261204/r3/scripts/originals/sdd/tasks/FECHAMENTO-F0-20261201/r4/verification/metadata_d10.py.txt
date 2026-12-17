"""Replay Cargo metadata offline in the coordinated window; never build."""
import json
import os
from pathlib import Path
import subprocess
import d2

HERE = Path(__file__).resolve().parent
APP = Path("/tmp/ox-f0-r4-candidate-D10/application")


def main():
    before = (APP / "Cargo.lock").read_bytes()
    command = ["cargo", "metadata", "--format-version", "1", "--filter-platform", "x86_64-unknown-linux-gnu", "--locked", "--offline"]
    env = dict(os.environ)
    env.update({"CARGO_HOME": "/home/rodrigo/Projetos/ox/.cache/ox/cargo-home",
                "CARGO_TARGET_DIR": "/tmp/ox-f0-union-20261201-0ghmbk1h/application/target"})
    env.pop("RUSTFLAGS", None)
    env.pop("RUSTC_WRAPPER", None)
    output = HERE / "D10-metadata-replay.raw.json"
    with output.open("xb") as stream, (HERE / "D10-metadata-replay.stderr").open("xb") as error:
        result = subprocess.run(command, cwd=APP, env=env, stdout=stream, stderr=error, timeout=60)
    assert (APP / "Cargo.lock").read_bytes() == before
    assert result.returncode == 0
    old_graph, old_license = d2.graph(HERE.parent / "candidate/D2-metadata.log")
    new_graph, new_license = d2.graph(output)
    assert old_graph == new_graph and old_license == new_license
    metadata = json.loads(output.read_text())
    tiny, = [p for p in metadata["packages"] if p["name"] == "tiny-skia"]
    renderer, = [p for p in metadata["packages"] if p["name"] == "iced_tiny_skia"]
    assert tiny["version"] == "0.11.4" and tiny["source"] == "registry+https://github.com/rust-lang/crates.io-index"
    assert renderer["version"] == "0.14.0" and renderer["manifest_path"] == "/tmp/ox-f0-r4-candidate-D10/iced_tiny_skia-0.14.0/Cargo.toml"
    observation = {"status": "D10_METADATA_REPLAYED", "command": command, "cwd": str(APP), "exit": result.returncode,
                   "active_linux_packages": len(new_graph), "graph_edges_features_equal_D2": True,
                   "licenses_equal_D2": True, "lock_pre_post_bytes_equal": True,
                   "tiny_skia_original_registry_active": True, "renderer_path_active": True,
                   "method": "Independent Cargo metadata locked/offline replay and own graph reconstruction; only source/path identity normalized.",
                   "limits": "Not an independent rebuild or fresh online advisory review; code changes and source provenance inspected separately."}
    (HERE / "D10-metadata-independent.json").write_text(json.dumps(observation, indent=2) + "\n")
    print(json.dumps(observation, indent=2))


if __name__ == "__main__":
    main()
