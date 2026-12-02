"""Verifier's direct replay of identified compiled test executables; no build."""
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

HERE = Path(__file__).resolve().parent
ROOT = Path("/tmp/ox-f0-r3-candidate-0v4c_8ho")
TARGET = Path("/tmp/ox-f0-union-20261201-0ghmbk1h/application/target/debug/deps")
BINARIES = {"A": "iced_tiny_skia-e6bd7c3ebf9fcfb5", "B": "iced_tiny_skia-b98b5a2b4b0d68e6",
            "C": "iced_tiny_skia-7d45fdd024ff8210"}


def sha(path):
    assert all(not item.is_symlink() for item in [path, *path.parents])
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    destination = Path(tempfile.mkdtemp(prefix="ox-f0-r3-verify-render-"))
    records = []
    source = HERE.parent / "equivalence/offscreen.rs"
    for variant in "ABC":
        compiled = TARGET / BINARIES[variant]
        binary = destination / f"renderer-{variant}"
        original = sha(compiled)
        shutil.copy2(compiled, binary)
        assert sha(compiled) == sha(binary) == original
        font = ROOT / variant / "application/crates/ox-ui/assets/fonts/IBMPlexSans-Regular.ttf"
        vendor = ROOT / variant / f"iced_tiny_skia-0.14.{1 if variant == 'A' else 0}"
        assert sha(vendor / "src/f0_offscreen.rs") == sha(source)
        output = destination / variant
        strategy = "union" if variant == "C" else "grouped"
        environment = dict(os.environ, OX_F0_OFFSCREEN_OUT=str(output), OX_F0_OFFSCREEN_FONT=str(font),
                           OX_F0_OFFSCREEN_STRATEGY=strategy)
        command = [str(binary), "--exact", "f0_offscreen::f0_offscreen_equivalence", "--nocapture"]
        with (HERE / f"renderer-{variant}-independent.log").open("wb") as log:
            result = subprocess.run(command, cwd=destination, env=environment, stdout=log, stderr=subprocess.STDOUT)
        assert result.returncode == (101 if variant == "B" else 0)
        comparisons = []
        for scale in ["1", "1.25", "1.5", "2"]:
            for kind in ["previous", "full", "grouped", "union", "flattened"]:
                name = f"{scale}-{kind}.rgba"
                expected = HERE.parent / "equivalence" / variant / name
                actual = output / name
                assert actual.read_bytes() == expected.read_bytes(), (variant, name)
                comparisons.append({"name": name, "matches_archived_bytes": True, "sha256": sha(actual)})
        records.append({"variant": variant, "command": command, "exit": result.returncode,
                        "compiled_binary_sha256": original, "fixture_source_sha256": sha(source),
                        "font_sha256": sha(font), "environment": {key: environment[key] for key in
                            ["OX_F0_OFFSCREEN_OUT", "OX_F0_OFFSCREEN_FONT", "OX_F0_OFFSCREEN_STRATEGY"]},
                        "compared_outputs": comparisons})
    record = {"status": "REPLAY_MATCHES_ARCHIVED_RESULTS", "directory": str(destination), "records": records,
              "limits": ["Reexecuted existing compiled test artifacts; no independent rebuild or hermetic-build claim.",
                         "B exit101 is preserved as failure of its grouped strategy; expected failure is not equivalence approval.",
                         "Flattened oracle differences are explicit in raster-independent.json; C test success alone does not approve AC-12."]}
    (HERE / "renderer-replay-independent.json").write_text(json.dumps(record, indent=2) + "\n")
    print(json.dumps({"status": record["status"], "directory": str(destination),
                      "exits": {record["variant"]: record["exit"] for record in records}}))


if __name__ == "__main__":
    main()
