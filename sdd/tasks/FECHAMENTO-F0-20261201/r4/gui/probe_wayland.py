"""Exercise the limiting Wayland cell with the unchanged F0 collector."""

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
    collector = runpy.run_path(str(TASK / "gui/ox-f0-wayland-matrix.py"))
    summarize = runpy.run_path(str(TASK / "gui/summarize-wayland.py"))["summarize_cell"]
    artifact = json.loads(args.artifact.read_bytes())
    binary = native["checked_artifact"](artifact, "app_binary")

    output.mkdir()
    (output / "launch.json").write_text(json.dumps({
        "artifact_sha256": native["identity"](args.artifact),
        "artifact_contents": artifact,
        "diagnostic_cell": {"scale": 2.0, "logical_size": [900, 700]},
    }, indent=2) + "\n")
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
    try:
        with mutter["runtime_directory"]() as runtime:
            with native["private_mutter"](runtime, output, native["RESOLUTION"], bus) as env:
                collector["matrix"](
                    runtime, env, binary, output / "wayland-matrix", mutter["configure_scale"],
                    bus["stop"], [(2.0, (900, 700))], False, True, False,
                )
    finally:
        native["checked_artifact"](artifact, "app_binary")
        budget = summarize(output / "wayland-matrix/wayland-200-900x700")
        (output / "budget.json").write_text(json.dumps(budget, indent=2) + "\n")
    return 0 if budget.get("meets_numeric_limits") else 1


if __name__ == "__main__":
    raise SystemExit(main())
