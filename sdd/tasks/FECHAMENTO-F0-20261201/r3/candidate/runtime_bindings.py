#!/usr/bin/env python3
"""Bind post-build cfg(test) additions to runtime sources of frozen build."""

import hashlib
import json
import os
import re
import stat
import subprocess
import tarfile
from pathlib import Path

# Exact qualified UTF-8 EOF suffixes; no candidate-derived exclusions.
_RUNTIME_C_FROZEN = '''
#[cfg(test)]
mod f0_union_tests {
    use super::*;
    fn rect(x: f32, y: f32, width: f32, height: f32) -> Rectangle {
        Rectangle {
            x,
            y,
            width,
            height,
        }
    }
    #[test]
    fn f0_union_damage_geometry() {
        assert!(f0_union_grouped_damage(Vec::new()).is_empty());
        let one = rect(10.0, 20.0, 30.0, 40.0);
        assert_eq!(f0_union_grouped_damage(vec![one]), vec![one]);
        for (regions, expected) in [
            (
                vec![rect(0.0, 0.0, 10.0, 10.0), rect(800.0, 600.0, 10.0, 10.0)],
                rect(0.0, 0.0, 810.0, 610.0),
            ),
            (
                vec![rect(10.0, 10.0, 20.0, 20.0), rect(20.0, 20.0, 20.0, 20.0)],
                rect(10.0, 10.0, 30.0, 30.0),
            ),
            (
                vec![
                    rect(0.25, 0.5, 10.5, 12.25),
                    rect(70.75, 60.25, 29.25, 39.75),
                ],
                rect(0.25, 0.5, 99.75, 99.5),
            ),
        ] {
            let result = f0_union_grouped_damage(regions.clone());
            assert_eq!(result, vec![expected]);
            for region in regions {
                assert_eq!(result[0].intersection(&region), Some(region));
            }
        }
        for viewport in [rect(0.0, 0.0, 900.0, 700.0), rect(0.0, 0.0, 100.25, 80.5)] {
            let grouped = damage::group(
                vec![
                    rect(-10.0, -20.0, 30.0, 40.0),
                    rect(viewport.width - 10.25, viewport.height - 10.5, 40.0, 40.0),
                    rect(1000.0, 1000.0, 5.0, 5.0),
                ],
                viewport,
            );
            assert_eq!(grouped.len(), 2);
            let result = f0_union_grouped_damage(grouped.clone());
            assert_eq!(result, vec![viewport]);
            for region in grouped {
                assert_eq!(result[0].intersection(&region), Some(region));
            }
        }
        assert!(
            f0_union_grouped_damage(damage::group(
                vec![rect(200.0, 200.0, 5.0, 5.0)],
                rect(0.0, 0.0, 100.0, 100.0)
            ))
            .is_empty()
        );
    }
}
'''

_RUNTIME_B_CURRENT = '''
#[cfg(test)]
pub(crate) fn f0_union_for_test(damage: Vec<Rectangle>) -> Vec<Rectangle> {
    if damage.len() > 1 {
        vec![damage.iter().skip(1).fold(damage[0], |b, r| b.union(r))]
    } else {
        damage
    }
}
'''

_RUNTIME_C_CURRENT = '''
#[cfg(test)]
mod f0_union_tests {
    use super::*;
    fn rect(x: f32, y: f32, width: f32, height: f32) -> Rectangle {
        Rectangle {
            x,
            y,
            width,
            height,
        }
    }
    #[test]
    fn f0_union_damage_geometry() {
        assert!(f0_union_grouped_damage(Vec::new()).is_empty());
        let one = rect(10.0, 20.0, 30.0, 40.0);
        assert_eq!(f0_union_grouped_damage(vec![one]), vec![one]);
        for (regions, expected) in [
            (
                vec![rect(0.0, 0.0, 10.0, 10.0), rect(800.0, 600.0, 10.0, 10.0)],
                rect(0.0, 0.0, 810.0, 610.0),
            ),
            (
                vec![rect(10.0, 10.0, 20.0, 20.0), rect(20.0, 20.0, 20.0, 20.0)],
                rect(10.0, 10.0, 30.0, 30.0),
            ),
            (
                vec![
                    rect(0.25, 0.5, 10.5, 12.25),
                    rect(70.75, 60.25, 29.25, 39.75),
                ],
                rect(0.25, 0.5, 99.75, 99.5),
            ),
        ] {
            let result = f0_union_grouped_damage(regions.clone());
            assert_eq!(result, vec![expected]);
            for region in regions {
                assert_eq!(result[0].intersection(&region), Some(region));
            }
        }
        for viewport in [rect(0.0, 0.0, 900.0, 700.0), rect(0.0, 0.0, 100.25, 80.5)] {
            let grouped = damage::group(
                vec![
                    rect(-10.0, -20.0, 30.0, 40.0),
                    rect(viewport.width - 10.25, viewport.height - 10.5, 40.0, 40.0),
                    rect(1000.0, 1000.0, 5.0, 5.0),
                ],
                viewport,
            );
            assert!(!grouped.is_empty() && grouped.len() <= 2);
            let result = f0_union_grouped_damage(grouped.clone());
            assert_eq!(result, vec![viewport]);
            for region in grouped {
                assert_eq!(result[0].intersection(&region), Some(region));
            }
        }
        assert!(
            f0_union_grouped_damage(damage::group(
                vec![rect(200.0, 200.0, 5.0, 5.0)],
                rect(0.0, 0.0, 100.0, 100.0)
            ))
            .is_empty()
        );
    }
}

#[cfg(test)]
pub(crate) fn f0_union_for_test(damage: Vec<Rectangle>) -> Vec<Rectangle> {
    f0_union_grouped_damage(damage)
}
'''

_RUNTIME_LIB_CURRENT = '''
#[cfg(test)]
mod f0_offscreen;
'''

RUNTIME_SUFFIXES = {
    ('expected', 'C', 'src/window/compositor.rs'): (_RUNTIME_C_FROZEN, 2202, 'a02784e9ada78eba1e1523d3fb8327742f6f8c460b05b258f8af0bc1bd5e972b'),
    ('current', 'B', 'src/window/compositor.rs'): (_RUNTIME_B_CURRENT, 223, '573f80e85ae96a46674803a953daf2fe2dcb0e8d24e5d52ddea25db39ad0fad2'),
    ('current', 'C', 'src/window/compositor.rs'): (_RUNTIME_C_CURRENT, 2352, '56f36d4eae9b218218a09490417a31c1f9cdb39d90f2972f71550a384b6a2621'),
    ('current', 'A', 'src/lib.rs'): (_RUNTIME_LIB_CURRENT, 32, 'f52f2898fecc29195ac60c5f2b58f5d6b282cae6485934a440d15263454e3aa4'),
    ('current', 'B', 'src/lib.rs'): (_RUNTIME_LIB_CURRENT, 32, 'f52f2898fecc29195ac60c5f2b58f5d6b282cae6485934a440d15263454e3aa4'),
    ('current', 'C', 'src/lib.rs'): (_RUNTIME_LIB_CURRENT, 32, 'f52f2898fecc29195ac60c5f2b58f5d6b282cae6485934a440d15263454e3aa4'),
}


def retained_runtime(text, variant, relative, side):
    binding = RUNTIME_SUFFIXES.get((side, variant, relative))
    if binding is None:
        return text
    suffix, size, digest = binding
    raw = suffix.encode("utf-8")
    if len(raw) != size or hashlib.sha256(raw).hexdigest() != digest:
        raise ValueError("Qualified runtime suffix binding changed")
    # Exactly one complete EOF match; all unmatched or preceding bytes survive.
    return text.removesuffix(suffix)


RUSTFMT = "/home/rodrigo/.rustup/toolchains/1.99.1-x86_64-unknown-linux-gnu/bin/rustfmt"
RUSTFMT_SHA256 = "68cb47a2a38daa8ff2ec6d623a2374b0a165d77ec74f1f654216665018c04598"


def checked_rustfmt(command):
    if command != RUSTFMT:
        raise ValueError("Expected the explicitly pinned current rustfmt successor")
    unsafe_mode = 0o022 | stat.S_ISUID | stat.S_ISGID
    ancestors = (
        ("/", 0),
        ("/home", 0),
        ("/home/rodrigo", 1000),
        ("/home/rodrigo/.rustup", 1000),
        ("/home/rodrigo/.rustup/toolchains", 1000),
        ("/home/rodrigo/.rustup/toolchains/1.99.1-x86_64-unknown-linux-gnu", 1000),
        ("/home/rodrigo/.rustup/toolchains/1.99.1-x86_64-unknown-linux-gnu/bin", 1000),
    )
    try:
        for name, uid in ancestors:
            directory = Path(name)
            info = directory.lstat()
            if (
                not stat.S_ISDIR(info.st_mode)
                or info.st_uid != uid
                or info.st_mode & unsafe_mode
                or not info.st_mode & 0o111
                or not os.access(directory, os.X_OK)
            ):
                raise ValueError(f"Expected a protected current-toolchain ancestor: {name}")
        binary = Path(command)
        info = binary.lstat()
        if (
            not stat.S_ISREG(info.st_mode)
            or info.st_uid != 1000
            or info.st_mode & unsafe_mode
            or not info.st_mode & 0o111
            or not os.access(binary, os.X_OK)
        ):
            raise ValueError("Expected the protected uid1000 current rustfmt executable")
        with binary.open("rb") as source:
            if hashlib.file_digest(source, "sha256").hexdigest() != RUSTFMT_SHA256:
                raise ValueError("Current rustfmt SHA-256 differs from the qualified successor")
    except OSError as error:
        raise ValueError("Cannot qualify the pinned current rustfmt successor") from error


OUT = Path(__file__).resolve().parent
TASK = OUT.parents[1]
ROOT = None
ARCHIVE = Path("/tmp/ox-f0-r3-origin-iN6qcGOQ/iced_tiny_skia-0.14.0.crate")


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def apply_unified(before, patch):
    lines = before.splitlines(True)
    result = []
    cursor = 0
    for line in patch.splitlines(True)[2:]:
        if line.startswith("@@"):
            start = int(re.match(r"@@ -(\d+)", line)[1]) - 1
            result.extend(lines[cursor:start])
            cursor = start
        elif line.startswith(" "):
            if not (lines[cursor] == line[1:]):
                raise AssertionError
            result.append(line[1:])
            cursor += 1
        elif line.startswith("-"):
            if not (lines[cursor] == line[1:]):
                raise AssertionError
            cursor += 1
        elif line.startswith("+"):
            result.append(line[1:])
        else:
            raise ValueError(line)
    result.extend(lines[cursor:])
    return "".join(result)


def main():
    global ROOT
    destination = OUT / "runtime-bindings.json"
    if destination.exists() or destination.is_symlink():
        raise FileExistsError(destination)
    with destination.open("x", encoding="utf-8") as receipt:
        ROOT = Path(json.loads((OUT / "location.json").read_text())["root"])
        if not (
            sha(ARCHIVE.read_bytes())
            == "fe0acf8b75a3bc914aff5f2329fdffc1b36eeaea29dda0e4bd232f1c62e9cc3d"
        ):
            raise AssertionError
        originals = {}
        with tarfile.open(ARCHIVE, "r:gz") as archive:
            for entry in archive.getmembers():
                if entry.isfile() and entry.name.endswith(".rs"):
                    originals[str(Path(entry.name).relative_to("iced_tiny_skia-0.14.0"))] = (
                        archive.extractfile(entry).read().decode()
                    )
        patch = (OUT / "union-compositor.diff").read_bytes().decode("utf-8")
        initial_c = apply_unified(originals["src/window/compositor.rs"], patch)
        manifest = json.loads((TASK / "client/union-clone.json").read_text())["source_inputs"]
        rows = []
        for v in "ABC":
            tiny = ROOT / v / ("iced_tiny_skia-0.14.1" if v == "A" else "iced_tiny_skia-0.14.0")
            for relative, original in originals.items():
                current = (tiny / relative).read_bytes().decode("utf-8")
                if v == "A":
                    name = next(p for p in manifest if p.endswith("/iced_tiny_skia-0.14.1/" + relative))
                    expected = Path(name).read_bytes().decode("utf-8")
                else:
                    expected = (
                        initial_c if v == "C" and relative == "src/window/compositor.rs" else original
                    )

                current_runtime = retained_runtime(current, v, relative, "current")
                expected_runtime = retained_runtime(expected, v, relative, "expected")
                identical = current_runtime == expected_runtime
                if not identical:

                    def formatted(text, variant=v):
                        checked_rustfmt(RUSTFMT)
                        p = subprocess.run(
                            [
                                "/home/rodrigo/.rustup/toolchains/1.99.1-x86_64-unknown-linux-gnu/bin/rustfmt",
                                "--edition",
                                "2024",
                                "--emit",
                                "stdout",
                                "--config",
                                "skip_children=true",
                            ],
                            input=text,
                            text=True,
                            capture_output=True,
                            cwd=ROOT / variant / "application",
                        )
                        if not (p.returncode == 0):
                            raise AssertionError(p.stderr)
                        return p.stdout

                    if not (formatted(current_runtime) == formatted(expected_runtime)):
                        raise AssertionError((v, relative))
                rows.append(
                    dict(
                        variant=v,
                        path=str(tiny / relative),
                        current_sha256=sha(current.encode()),
                        frozen_build_source_sha256=sha(expected.encode()),
                        runtime_prefix_sha256=sha(current_runtime.encode()),
                        runtime_prefix_byte_identical=identical,
                        runtime_prefix_equal_after_rustfmt=True,
                    )
                )
        receipt.write(
            json.dumps(
                dict(
                    method="Reconstruct initial C source from exact archive and frozen-build unified patch, A from original allowlist. Compare all UTF-8 content with terminators preserved after at most one exact side/variant/path-bound EOF suffix; defaults retain the whole source. Compatibility fields runtime_prefix_* now describe the complete retained content and its hash, including the whole file when no exclusion applies. Current lib declarations are an explicit present contract, not proof of historical A attachments. Differences may normalize independently with the explicitly pinned current rustfmt successor and skip_children; historical formatter identity is not established. No compilation or binary equivalence is demonstrated.",
                    inputs=rows,
                ),
                indent=2,
            )
            + "\n"
        )
        print(f"all {len(rows)} runtime source prefixes agree exactly or after rustfmt with frozen-build inputs")


if __name__ == "__main__":
    main()
