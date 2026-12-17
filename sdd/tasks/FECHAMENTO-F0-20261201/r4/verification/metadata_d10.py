"""Replay Cargo metadata offline in the coordinated window; never build."""

import json
import os
import subprocess
from contextlib import ExitStack
from pathlib import Path

import d2

HERE = Path(__file__).resolve().parent
APP = Path("/tmp/ox-f0-r4-candidate-D10/application")


def main():
    output = HERE / "D10-metadata-replay.raw.json"
    stderr = HERE / "D10-metadata-replay.stderr"
    independent = HERE / "D10-metadata-independent.json"
    # Check every destination first; a prior collision must create no outputs.
    for destination in (output, stderr, independent):
        if destination.exists() or destination.is_symlink():
            raise FileExistsError(destination)
    # Reserve all three before reading operational inputs or starting Cargo.
    # A reservation race may leave our own empty files, never a truncated peer.
    with ExitStack() as reserved:
        stream = reserved.enter_context(output.open("xb"))
        error = reserved.enter_context(stderr.open("xb"))
        receipt = reserved.enter_context(independent.open("x", encoding="utf-8"))
        before = (APP / "Cargo.lock").read_bytes()
        command = [
            "cargo",
            "metadata",
            "--format-version",
            "1",
            "--filter-platform",
            "x86_64-unknown-linux-gnu",
            "--locked",
            "--offline",
        ]
        env = dict(os.environ)
        env.update(
            {
                "CARGO_HOME": "/home/rodrigo/Projetos/ox/.cache/ox/cargo-home",
                "CARGO_TARGET_DIR": "/tmp/ox-f0-union-20261201-0ghmbk1h/application/target",
            }
        )
        env.pop("RUSTFLAGS", None)
        env.pop("RUSTC_WRAPPER", None)
        result = subprocess.run(command, cwd=APP, env=env, stdout=stream, stderr=error, timeout=60)
        stream.flush()
        error.flush()
        if not ((APP / "Cargo.lock").read_bytes() == before):
            raise AssertionError
        if not (result.returncode == 0):
            raise AssertionError
        old_graph, old_license = d2.graph(HERE.parent / "candidate/D2-metadata.log")
        new_graph, new_license = d2.graph(output)
        if not (old_graph == new_graph and old_license == new_license):
            raise AssertionError
        metadata = json.loads(output.read_text())
        (tiny,) = [p for p in metadata["packages"] if p["name"] == "tiny-skia"]
        (renderer,) = [p for p in metadata["packages"] if p["name"] == "iced_tiny_skia"]
        if not (
            tiny["version"] == "0.11.4"
            and tiny["source"] == "registry+https://github.com/rust-lang/crates.io-index"
        ):
            raise AssertionError
        if not (
            renderer["version"] == "0.14.0"
            and renderer["manifest_path"]
            == "/tmp/ox-f0-r4-candidate-D10/iced_tiny_skia-0.14.0/Cargo.toml"
        ):
            raise AssertionError
        observation = {
            "status": "D10_METADATA_REPLAYED",
            "command": command,
            "cwd": str(APP),
            "exit": result.returncode,
            "active_linux_packages": len(new_graph),
            "graph_edges_features_equal_D2": True,
            "licenses_equal_D2": True,
            "lock_pre_post_bytes_equal": True,
            "tiny_skia_original_registry_active": True,
            "renderer_path_active": True,
            "method": "Independent Cargo metadata locked/offline replay and own graph reconstruction; only source/path identity normalized.",
            "limits": "Not an independent rebuild or fresh online advisory review; code changes and source provenance inspected separately.",
        }
        receipt.write(json.dumps(observation, indent=2) + "\n")
        print(json.dumps(observation, indent=2))


if __name__ == "__main__":
    main()
