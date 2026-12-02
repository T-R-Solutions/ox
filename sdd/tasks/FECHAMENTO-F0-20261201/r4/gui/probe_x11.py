"""Run just the limiting X11 cell for profiling, using the unchanged collector."""

import argparse
import json
from pathlib import Path
import resource
import runpy


TASK = Path(__file__).resolve().parents[2]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("artifact", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    output = args.output.resolve()
    if not output.is_relative_to("/tmp") or not output.parts[2].startswith("ox-f0-r4-gui-"):
        parser.error("use an owned r4 GUI output under /tmp")

    native = runpy.run_path(str(TASK / "r3/gui/run_native.py"))
    bus = runpy.run_path(str(native["PRIV_BUS"]))
    mutter = runpy.run_path(str(native["MUTTER"]))
    artifact = json.loads(args.artifact.read_bytes())
    native["checked_artifact"](artifact, "app_binary")
    native["checked_artifact"](artifact, "test_binary")
    output.mkdir()
    (output / "launch.json").write_text(json.dumps({
        "artifact_sha256": native["identity"](args.artifact),
        "artifact_contents": artifact,
        "diagnostic_cell": {"scale": 2.0, "logical_size": [900, 700]},
    }, indent=2) + "\n")
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
    with mutter["runtime_directory"]() as runtime:
        with native["private_mutter"](runtime, output, native["RESOLUTION"], bus) as env:
            with native["private_xwayland"](runtime, env, output, bus["stop"]) as x11:
                native["x11_matrix"](output, x11, args.artifact, [(2.0, 900, 700)], True)
    native["checked_artifact"](artifact, "app_binary")
    native["checked_artifact"](artifact, "test_binary")


if __name__ == "__main__":
    main()
