"""Recompute exact RGB focus-return comparison from six archived native PNGs."""

import json
from pathlib import Path

from PIL import Image, ImageChops

HERE = Path(__file__).resolve().parent
FOCUS = HERE.parent / "gui/focus"


def observe():
    rows = {}
    for variant in "ABC":
        with Image.open(FOCUS / f"{variant}-before-focus.png") as first_image:
            first = first_image.convert("RGB")
        with Image.open(FOCUS / f"{variant}-file-focus-backward.png") as second_image:
            second = second_image.convert("RGB")
        if not (first.size == second.size == (1280, 820)):
            raise AssertionError
        channels = ImageChops.difference(first, second).split()
        maximum = ImageChops.lighter(ImageChops.lighter(channels[0], channels[1]), channels[2])
        changed = first.width * first.height - maximum.histogram()[0]
        rows[variant] = {
            "different_rgb_pixels": changed,
            "max_channel_delta": maximum.getextrema()[1],
            "bbox_exclusive": maximum.getbbox(),
            "size": first.size,
        }
    if not ([rows[variant]["different_rgb_pixels"] for variant in "ABC"] == [0, 0, 490]):
        raise AssertionError
    if not (rows["C"]["max_channel_delta"] == 1):
        raise AssertionError
    return {
        "status": "OBSERVED_EXACT_ORACLE_FAILURE_C",
        "variants": rows,
        "method": "Decoded native PNGs and recomputed RGB deltas with no mask or tolerance; no display access.",
        "limits": [
            "Native interaction was not rerun by verifier; raw archived captures and journey logs support the observed attempt.",
            "A one-level RGB difference fails the current exact oracle but alone does not prove lost keyboard focus or user-visible severity.",
            "This is technical raster comparison, not a renewed visual layout opinion.",
        ],
    }


if __name__ == "__main__":
    print(json.dumps(observe(), indent=2))
