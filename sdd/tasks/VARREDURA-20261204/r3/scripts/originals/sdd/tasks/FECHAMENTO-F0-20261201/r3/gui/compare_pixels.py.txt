"""Compare native F0 screenshots without masking differences."""

import argparse
from hashlib import file_digest
import json
from pathlib import Path

from PIL import Image, ImageChops


def sha256(path):
    with path.open("rb") as source:
        return file_digest(source, "sha256").hexdigest()


def compare(first, second):
    identity = {
        "first": str(first), "second": str(second),
        "first_sha256": sha256(first), "second_sha256": sha256(second),
    }
    with Image.open(first) as left, Image.open(second) as right:
        if left.size != right.size:
            return {**identity, "first_size": left.size, "second_size": right.size}
        delta = ImageChops.difference(left.convert("RGB"), right.convert("RGB"))
        red, green, blue = delta.split()
        max_channel = ImageChops.lighter(ImageChops.lighter(red, green), blue)
        return {
            **identity, "size": left.size, "changed_rgb_pixels": sum(max_channel.histogram()[1:]),
            "max_channel_delta": max_channel.getextrema()[1], "changed_box": max_channel.getbbox(),
        }


def captures(root, variant, backend):
    folder = root / f"{variant}-{backend}-journey"
    if backend == "x11":
        folder /= "ppm"
    extension = ".ppm" if backend == "x11" else ".png"
    paths = sorted(path for path in folder.iterdir() if path.suffix == extension)
    if any(not path.is_file() or path.is_symlink() for path in paths):
        raise ValueError(f"Expected an ordinary capture in {folder}")
    return {path.name: path for path in paths}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    root = parser.parse_args().root.resolve(strict=True)
    if not root.is_relative_to("/tmp") or not root.parts[2].startswith("ox-f0-r3-gui-"):
        parser.error("root must be an owned r3 capture directory")
    observations = {}
    for backend in ("x11", "wayland"):
        images = {variant: captures(root, variant, backend) for variant in ("A", "B", "C")}
        comparisons = {}
        for first, second in (("A", "B"), ("B", "C"), ("A", "C")):
            left, right = images[first], images[second]
            comparisons[f"{first}-{second}"] = {
                "pairs": {name: compare(left[name], right[name]) for name in sorted(left.keys() & right.keys())},
                "only_first": sorted(left.keys() - right.keys()),
                "only_second": sorted(right.keys() - left.keys()),
            }
        if backend == "x11":
            identity = "keyboard_focus_activation_and_exit--"
            filename = lambda state: identity + state + ".ppm"
            comparisons["focus_return"] = {
                variant: compare(paths[filename("keyboard-before-focus")], paths[filename("keyboard-file-focus-backward")])
                for variant, paths in images.items()
            }
        observations[backend] = comparisons
    print(json.dumps(observations, indent=2))


if __name__ == "__main__":
    main()
