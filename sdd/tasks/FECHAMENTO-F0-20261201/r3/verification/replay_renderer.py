"""Verifier's direct replay of identified compiled test executables; no build."""

import hashlib
import json
import os
import shutil
import subprocess
import tempfile
from contextlib import ExitStack
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = Path("/tmp/ox-f0-r3-candidate-0v4c_8ho")
TARGET = Path("/tmp/ox-f0-union-20261201-0ghmbk1h/application/target/debug/deps")
BINARIES = {
    "A": "iced_tiny_skia-e6bd7c3ebf9fcfb5",
    "B": "iced_tiny_skia-b98b5a2b4b0d68e6",
    "C": "iced_tiny_skia-7d45fdd024ff8210",
}


def sha(path):
    if not (all(not item.is_symlink() for item in [path, *path.parents])):
        raise AssertionError
    return hashlib.sha256(path.read_bytes()).hexdigest()


def replay(logs, receipt):
    destination = Path(tempfile.mkdtemp(prefix="ox-f0-r3-verify-render-"))
    records = []
    source = HERE.parent / "equivalence/offscreen.rs"
    for variant in "ABC":
        compiled = TARGET / BINARIES[variant]
        binary = destination / f"renderer-{variant}"
        original = sha(compiled)
        shutil.copy2(compiled, binary)
        if not (sha(compiled) == sha(binary) == original):
            raise AssertionError
        font = ROOT / variant / "application/crates/ox-ui/assets/fonts/IBMPlexSans-Regular.ttf"
        vendor = ROOT / variant / f"iced_tiny_skia-0.14.{1 if variant == 'A' else 0}"
        if not (sha(vendor / "src/f0_offscreen.rs") == sha(source)):
            raise AssertionError
        output = destination / variant
        strategy = "union" if variant == "C" else "grouped"
        environment = dict(
            os.environ,
            OX_F0_OFFSCREEN_OUT=str(output),
            OX_F0_OFFSCREEN_FONT=str(font),
            OX_F0_OFFSCREEN_STRATEGY=strategy,
        )
        command = [str(binary), "--exact", "f0_offscreen::f0_offscreen_equivalence", "--nocapture"]
        with logs[variant] as log:
            result = subprocess.run(
                command, cwd=destination, env=environment, stdout=log, stderr=subprocess.STDOUT
            )
        if not (result.returncode == (101 if variant == "B" else 0)):
            raise AssertionError
        comparisons = []
        for scale in ["1", "1.25", "1.5", "2"]:
            for kind in ["previous", "full", "grouped", "union", "flattened"]:
                name = f"{scale}-{kind}.rgba"
                expected = HERE.parent / "equivalence" / variant / name
                actual = output / name
                if not (actual.read_bytes() == expected.read_bytes()):
                    raise AssertionError((variant, name))
                comparisons.append(
                    {"name": name, "matches_archived_bytes": True, "sha256": sha(actual)}
                )
        records.append(
            {
                "variant": variant,
                "command": command,
                "exit": result.returncode,
                "compiled_binary_sha256": original,
                "fixture_source_sha256": sha(source),
                "font_sha256": sha(font),
                "environment": {
                    key: environment[key]
                    for key in [
                        "OX_F0_OFFSCREEN_OUT",
                        "OX_F0_OFFSCREEN_FONT",
                        "OX_F0_OFFSCREEN_STRATEGY",
                    ]
                },
                "compared_outputs": comparisons,
            }
        )
    record = {
        "status": "REPLAY_MATCHES_ARCHIVED_RESULTS",
        "directory": str(destination),
        "records": records,
        "limits": [
            "Reexecuted existing compiled test artifacts; no independent rebuild or hermetic-build claim.",
            "B exit101 is preserved as failure of its grouped strategy; expected failure is not equivalence approval.",
            "Flattened oracle differences are explicit in raster-independent.json; C test success alone does not approve AC-12.",
        ],
    }
    receipt.write(json.dumps(record, indent=2) + "\n")
    print(
        json.dumps(
            {
                "status": record["status"],
                "directory": str(destination),
                "exits": {record["variant"]: record["exit"] for record in records},
            }
        )
    )


def main():
    paths = {variant: HERE / f"renderer-{variant}-independent.log" for variant in "ABC"}
    receipt_path = HERE / "renderer-replay-independent.json"
    for path in [*paths.values(), receipt_path]:
        if os.path.lexists(path):
            raise FileExistsError(f"Preserving existing replay output: {path}")
    # Reserve every destination before scratch creation, copies or children. A
    # partial reservation stays visible on failure; this is not a transaction.
    with ExitStack() as outputs:
        logs = {variant: outputs.enter_context(path.open("xb")) for variant, path in paths.items()}
        receipt = outputs.enter_context(receipt_path.open("x"))
        replay(logs, receipt)


if __name__ == "__main__":
    main()
