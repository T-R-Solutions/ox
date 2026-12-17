"""Independent locked/offline Cargo metadata replay of exactly three clones."""

import hashlib
import json
import os
import subprocess
import tempfile
from contextlib import ExitStack
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = Path("/tmp/ox-f0-r3-candidate-0v4c_8ho")
REPO = Path("/home/rodrigo/Projetos/ox")


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def replay(stderr_outputs, receipt):
    output = Path(tempfile.mkdtemp(prefix="ox-f0-r3-verify-metadata-"))
    environment = dict(
        os.environ,
        CARGO_HOME=str(REPO / ".cache/ox/cargo-home"),
        CARGO_TARGET_DIR="/tmp/ox-f0-union-20261201-0ghmbk1h/application/target",
    )
    for key in ["RUSTFLAGS", "RUSTC_WRAPPER", "RUSTC_WORKSPACE_WRAPPER"]:
        if not (not environment.get(key)):
            raise AssertionError(key)
    records = []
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
    for variant in "ABC":
        application = ROOT / variant / "application"
        if not (all(not path.is_symlink() for path in [application, *application.parents])):
            raise AssertionError
        before = digest(application / "Cargo.lock")
        with (
            (output / f"{variant}.json").open("wb") as stdout,
            stderr_outputs[variant] as stderr,
        ):
            result = subprocess.run(
                command, cwd=application, env=environment, stdout=stdout, stderr=stderr
            )
        if not (result.returncode == 0):
            raise AssertionError
        if not (digest(application / "Cargo.lock") == before):
            raise AssertionError
        replayed = output / f"{variant}.json"
        archived = HERE.parent / "candidate" / f"{variant}-metadata.log"
        if not (json.loads(replayed.read_bytes()) == json.loads(archived.read_bytes())):
            raise AssertionError
        records.append(
            {
                "variant": variant,
                "command": command,
                "cwd": str(application),
                "exit": result.returncode,
                "stdout": str(replayed),
                "sha256": digest(replayed),
                "matches_archived_bytes": replayed.read_bytes() == archived.read_bytes(),
                "matches_archived_json": True,
                "lock_unchanged": True,
            }
        )
    record = {
        "status": "PASS_METADATA_REPLAY",
        "output_directory": str(output),
        "records": records,
        "environment": {
            key: environment.get(key)
            for key in [
                "CARGO_HOME",
                "CARGO_TARGET_DIR",
                "RUSTFLAGS",
                "RUSTC_WRAPPER",
                "RUSTC_WORKSPACE_WRAPPER",
            ]
        },
        "limits": [
            "Cargo metadata replay without build or network; existing registry/toolchain caches retained.",
            "Resolution is reobserved, but this does not independently rebuild frozen application artifacts.",
        ],
    }
    receipt.write(json.dumps(record, indent=2) + "\n")
    print(
        json.dumps(
            {
                "status": record["status"],
                "directory": str(output),
                "byte_equal": [item["matches_archived_bytes"] for item in records],
            }
        )
    )


def main():
    paths = {variant: HERE / f"metadata-{variant}-independent.stderr" for variant in "ABC"}
    receipt_path = HERE / "metadata-replay-independent.json"
    for path in [*paths.values(), receipt_path]:
        if os.path.lexists(path):
            raise FileExistsError(f"Preserving existing metadata output: {path}")
    # Partial own reservations remain on failure; this is not a transaction.
    with ExitStack() as outputs:
        stderr_outputs = {
            variant: outputs.enter_context(path.open("xb")) for variant, path in paths.items()
        }
        receipt = outputs.enter_context(receipt_path.open("x"))
        replay(stderr_outputs, receipt)


if __name__ == "__main__":
    main()
