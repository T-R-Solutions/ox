"""Compare native F0 screenshots without masking differences."""

import argparse
import json
import os
import stat
from hashlib import file_digest
from pathlib import Path

from PIL import Image, ImageChops


def checked_input(root, path, *, directory=False):
    if ".." in path.parts:
        raise ValueError(f"Parent traversal is not permitted: {path}")
    path = path.absolute()
    if not path.is_relative_to(root):
        raise ValueError(f"Capture is outside the measurement root: {path}")
    components = [root]
    for part in path.relative_to(root).parts:
        components.append(components[-1] / part)
    for current in components:
        info = current.lstat()
        is_directory = current != path or directory
        valid_type = stat.S_ISDIR(info.st_mode) if is_directory else stat.S_ISREG(info.st_mode)
        if not valid_type or info.st_uid != os.getuid() or info.st_mode & 0o022:
            raise ValueError(f"Expected an owned capture protected from other writers: {current}")
    return path


def checked_root(path):
    if ".." in path.parts:
        raise ValueError("Capture root must not contain parent traversal")
    path = path.absolute()
    temporary_root = Path("/tmp")
    if (
        not path.is_relative_to(temporary_root)
        or len(path.parts) < 3
        or not path.parts[2].startswith("ox-f0-r3-gui-")
    ):
        raise ValueError("Expected an owned r3 capture directory under /tmp")
    info = temporary_root.lstat()
    if not stat.S_ISDIR(info.st_mode) or (info.st_mode & 0o022 and not info.st_mode & stat.S_ISVTX):
        raise ValueError("Expected an ordinary temporary root protected by the sticky bit")
    return checked_input(Path(*path.parts[:3]), path, directory=True)


def sha256(path):
    with path.open("rb") as source:
        return file_digest(source, "sha256").hexdigest()


def compare(first, second):
    identity = {
        "first": str(first),
        "second": str(second),
        "first_sha256": sha256(first),
        "second_sha256": sha256(second),
    }
    with Image.open(first) as left, Image.open(second) as right:
        if left.size != right.size:
            return {**identity, "first_size": left.size, "second_size": right.size}
        delta = ImageChops.difference(left.convert("RGB"), right.convert("RGB"))
        red, green, blue = delta.split()
        max_channel = ImageChops.lighter(ImageChops.lighter(red, green), blue)
        return {
            **identity,
            "size": left.size,
            "changed_rgb_pixels": sum(max_channel.histogram()[1:]),
            "max_channel_delta": max_channel.getextrema()[1],
            "changed_box": max_channel.getbbox(),
        }


def captures(root, variant, backend):
    folder = root / f"{variant}-{backend}-journey"
    if backend == "x11":
        folder /= "ppm"
    checked_input(root, folder, directory=True)
    extension = ".ppm" if backend == "x11" else ".png"
    paths = sorted(path for path in folder.iterdir() if path.suffix == extension)
    for path in paths:
        checked_input(root, path)
    return {path.name: path for path in paths}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    try:
        root = checked_root(parser.parse_args().root)
    except (OSError, ValueError) as error:
        parser.error(str(error))
    observations = {}
    for backend in ("x11", "wayland"):
        images = {variant: captures(root, variant, backend) for variant in ("A", "B", "C")}
        comparisons = {}
        for first, second in (("A", "B"), ("B", "C"), ("A", "C")):
            left, right = images[first], images[second]
            comparisons[f"{first}-{second}"] = {
                "pairs": {
                    name: compare(left[name], right[name])
                    for name in sorted(left.keys() & right.keys())
                },
                "only_first": sorted(left.keys() - right.keys()),
                "only_second": sorted(right.keys() - left.keys()),
            }
        if backend == "x11":
            identity = "keyboard_focus_activation_and_exit--"

            def filename(state, prefix=identity):
                return prefix + state + ".ppm"

            comparisons["focus_return"] = {
                variant: compare(
                    paths[filename("keyboard-before-focus")],
                    paths[filename("keyboard-file-focus-backward")],
                )
                for variant, paths in images.items()
            }
        observations[backend] = comparisons
    print(json.dumps(observations, indent=2))


if __name__ == "__main__":
    main()
