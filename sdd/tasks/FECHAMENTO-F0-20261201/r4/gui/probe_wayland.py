"""Exercise the limiting Wayland cell with the unchanged F0 collector."""

import argparse
import json
import os
import resource
import runpy
import stat
from pathlib import Path

TASK = Path(__file__).resolve().parents[2]


def protected_path(path, *, owned_root=None):
    if ".." in path.parts:
        raise ValueError("Path must not contain parent traversal")
    path = path.absolute()
    current = Path(path.anchor)
    for part in path.parent.parts[1:]:
        current = current / part
        info = current.lstat()
        trusted_tmp = current == Path("/tmp") and info.st_mode & stat.S_ISVTX
        owned = info.st_uid in (0, os.getuid()) or trusted_tmp
        if owned_root is not None and current.is_relative_to(owned_root):
            owned = info.st_uid == os.getuid()
        if (
            not stat.S_ISDIR(info.st_mode)
            or not owned
            or (info.st_mode & 0o022 and not trusted_tmp)
        ):
            raise ValueError(f"Expected a protected ordinary parent directory: {current}")
    return path


def create_output(path):
    if ".." in path.parts:
        raise ValueError("Output must not contain parent traversal")
    path = path.absolute()
    if (
        not path.is_relative_to("/tmp")
        or len(path.parts) < 3
        or not path.parts[2].startswith("ox-f0-r4-gui-")
    ):
        raise ValueError("Use an owned r4 GUI output under /tmp")
    path = protected_path(path, owned_root=Path(*path.parts[:3]))
    path.mkdir(mode=0o700)
    return path


def checked_artifact_file(path):
    path = protected_path(path)
    info = path.lstat()
    if not stat.S_ISREG(info.st_mode) or info.st_uid != os.getuid() or info.st_mode & 0o022:
        raise ValueError("Artifact must be a regular owned file protected from other writers")
    return path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("artifact", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    try:
        output = create_output(args.output)
        args.artifact = checked_artifact_file(args.artifact)
    except (OSError, ValueError) as error:
        parser.error(str(error))

    native = runpy.run_path(str(TASK / "r3/gui/run_native.py"))
    bus = runpy.run_path(str(native["PRIV_BUS"]))
    mutter = runpy.run_path(str(native["MUTTER"]))
    collector = runpy.run_path(str(TASK / "gui/ox-f0-wayland-matrix.py"))
    summarize = runpy.run_path(str(TASK / "gui/summarize-wayland.py"))["summarize_cell"]
    artifact = json.loads(args.artifact.read_bytes())
    binary = native["checked_artifact"](artifact, "app_binary")

    with (output / "launch.json").open("x") as destination:
        destination.write(
            json.dumps(
                {
                    "artifact_sha256": native["identity"](args.artifact),
                    "artifact_contents": artifact,
                    "diagnostic_cell": {"scale": 2.0, "logical_size": [900, 700]},
                },
                indent=2,
            )
            + "\n"
        )
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
    try:
        with mutter["runtime_directory"]() as runtime:
            with native["private_mutter"](runtime, output, native["RESOLUTION"], bus) as env:
                collector["matrix"](
                    runtime,
                    env,
                    binary,
                    output / "wayland-matrix",
                    mutter["configure_scale"],
                    bus["stop"],
                    [(2.0, (900, 700))],
                    False,
                    True,
                    False,
                )
    finally:
        native["checked_artifact"](artifact, "app_binary")
        budget = summarize(output / "wayland-matrix/wayland-200-900x700")
        with (output / "budget.json").open("x") as destination:
            destination.write(json.dumps(budget, indent=2) + "\n")
    return 0 if budget.get("meets_numeric_limits") else 1


if __name__ == "__main__":
    raise SystemExit(main())
