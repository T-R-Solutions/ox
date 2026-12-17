"""Compare the complete retained before/after SVG buffers independently."""

import json
from pathlib import Path

ROOT = Path("/home/rodrigo/Projetos/ox")
BASE = ROOT / "sdd/tasks/INTEGRACAO-D14-20261202"


def read(path):
    if not (path.is_file() and path.resolve(strict=True) == path):
        raise AssertionError(path)
    return path.read_bytes()


def main():
    rows = []
    for asset in ("logo-branco", "logo-escuro"):
        for scale in (100, 150, 200):
            for filtered in ("false", "true"):
                name = f"{asset}-{scale}-{filtered}"
                roots = [
                    BASE / "implementation" / ("raster-svg-" + label)
                    for label in ("control", "after")
                ]
                before, after = [read(root / (name + ".rgba")) for root in roots]
                width, height = 128 * scale // 100, 40 * scale // 100
                if not (len(before) == len(after) == width * height * 4):
                    raise AssertionError
                if not (before == after):
                    raise AssertionError(name)
                nonzero = sum(before[n] != 0 for n in range(3, len(before), 4))
                if not (nonzero > 0):
                    raise AssertionError(name)
                metas = [read(root / (name + ".meta")) for root in roots]
                if not (metas[0] == metas[1]):
                    raise AssertionError
                if not (list(map(int, metas[0].split())) == [width, height, 320, 100, len(before)]):
                    raise AssertionError
                rows.append(
                    {
                        "case": name,
                        "size": [width, height],
                        "nontransparent_pixels": nonzero,
                        "rgba_equal": True,
                        "metadata_equal": True,
                    }
                )
    result = {
        "status": "TWELVE_SVG_CASES_RECOMPOSED",
        "cases": rows,
        "method": "Read both complete RGBA buffers and metadata in all 12 explicit cases; independently verify byte equality, physical dimensions, viewport, byte count and nontransparent pixel count.",
        "limits": "No renderer execution in this recomposition; effective environment and source/binary binding are separate checks. Text-only boundary is observed by its own controlled test, not these branding assets.",
    }
    (BASE / "verification/svg-independent.json").write_text(json.dumps(result, indent=2) + "\n")
    print(
        json.dumps(
            {"status": result["status"], "cases": len(rows), "all_equal_and_nonempty": True},
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
