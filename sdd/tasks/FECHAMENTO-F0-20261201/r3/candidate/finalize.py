#!/usr/bin/env python3
"""Hash only named baseline manifest inputs, variants and frozen binaries."""

import difflib
import hashlib
import json
from contextlib import ExitStack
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


OUT = Path(__file__).resolve().parent
TASK = OUT.parents[1]
REPO = TASK.parents[2]
BASE = Path("/tmp/ox-f0-client-20261201-nflmesyc/application")


def digest(p):
    for x in [p, *p.parents]:
        if not (not x.is_symlink()):
            raise AssertionError(x)
    if not (p.is_file()):
        raise AssertionError(p)
    return hashlib.sha256(p.read_bytes()).hexdigest()


def save(stream, value):
    stream.write(json.dumps(value, indent=2) + "\n")


def runtime_compositor_diff(before, after):
    return "".join(
        difflib.unified_diff(
            retained_runtime(before, "B", "src/window/compositor.rs", "current").splitlines(True),
            retained_runtime(after, "C", "src/window/compositor.rs", "current").splitlines(True),
            fromfile="0.14.0/compositor.rs",
            tofile="C/compositor.rs",
        )
    )


def main():
    destinations = (
        OUT / "canonical-binding.json",
        OUT / "frozen-postcheck.json",
        OUT / "runtime-compositor.diff",
        OUT / "union-compositor-final.diff",
        TASK / "r3/backend-history/impact.json",
        OUT / "test-instrumentation.json",
    )
    for path in destinations:
        for parent in reversed(path.parents):
            if parent.is_symlink() or not parent.is_dir():
                raise ValueError(f"Invalid output directory: {parent}")
        if path.is_symlink() or path.exists():
            raise FileExistsError(path)
    with ExitStack() as stack:
        outputs = {
            path.name: stack.enter_context(path.open("x", encoding="utf-8"))
            for path in destinations
        }
        write_results(outputs)
    print("named baseline inputs and all frozen bins unchanged")


def write_results(outputs):
    root = Path(json.loads((OUT / "location.json").read_text())["root"])
    manifest = json.loads((TASK / "client/union-clone.json").read_text())["source_inputs"]
    if not (all((digest(Path(p)) == h for p, h in manifest.items()))):
        raise AssertionError
    rows = []
    for name, expected in manifest.items():
        p = Path(name)
        if not p.is_relative_to(BASE):
            continue
        rel = p.relative_to(BASE)
        canonical = REPO / "application" / rel
        rows.append(
            dict(
                path=str(canonical),
                relative=str(rel),
                baseline_clone_sha256=expected,
                canonical_sha256=digest(canonical),
                variants={v: digest(root / v / "application" / rel) for v in "ABC"},
            )
        )
    save(outputs["canonical-binding.json"], rows)
    artifacts = {v: json.loads((OUT / f"{v}-artifact.json").read_text()) for v in "ABC"}
    binaries = {}
    for v, a in artifacts.items():
        binaries[v] = {n: digest(Path(a["app_binary"]).parent / n) for n in a["binary_sha256"]}
        if not (binaries[v] == a["binary_sha256"]):
            raise AssertionError
        if not (digest(Path(a["native_test_binary"])) == a["native_test_binary_sha256"]):
            raise AssertionError
    prior = json.loads((TASK / "client/x11-union-artifact.json").read_text())
    old = {n: digest(Path(prior["app_binary"]).parent / n) for n in prior["binary_sha256"]}
    if not (old == prior["binary_sha256"]):
        raise AssertionError
    save(outputs["frozen-postcheck.json"], dict(current=binaries, previous_union_unchanged=old))
    before = (root / "B/iced_tiny_skia-0.14.0/src/window/compositor.rs").read_bytes().decode("utf-8")
    after = (root / "C/iced_tiny_skia-0.14.0/src/window/compositor.rs").read_bytes().decode("utf-8")
    outputs["runtime-compositor.diff"].write(runtime_compositor_diff(before, after))
    outputs["union-compositor-final.diff"].write(
        "".join(
            difflib.unified_diff(
                before.splitlines(True),
                after.splitlines(True),
                fromfile="B/compositor.rs",
                tofile="C/compositor.rs",
            )
        )
    )
    backend = [
        r
        for r in rows
        if r["relative"]
        not in [
            "Cargo.toml",
            "Cargo.lock",
            "crates/ox-ui/src/desktop.rs",
            "crates/ox-app/tests/desktop.rs",
        ]
    ]
    if not (all(len(set(r["variants"].values()) | {r["canonical_sha256"]}) == 1 for r in backend)):
        raise AssertionError
    fixture = {n: {v: binaries[v][n] for v in "ABC"} for n in binaries["A"] if n != "ox"}
    save(
        outputs["impact.json"],
        dict(
            method="exact allowlisted source/dependency impact analysis",
            sources=backend,
            fixture_binaries=fixture,
            all_fixtures_identical_A_B_C=all(len(set(x.values())) == 1 for x in fixture.values()),
            baseline_corpus="sdd/tasks/FECHAMENTO-F0-20261201/exec/backend-summary.json",
            decision="No affected backend/history runtime path: only renderer implementation version and damage union changed. Domain/task/process/verification/history source and active transitive versions/features unchanged. Original corpus retained; no repeated timing claim.",
            limits="Backend example links ox-ui at crate granularity; exact byte identity of old f0_measure/history_measure executables was not established. Source/dependency impact reasoning, not a new candidate backend/history benchmark.",
        ),
    )
    # Record final clone-only test additions independently of frozen build inputs.
    test_inputs = {}
    for v in "ABC":
        tiny = root / v / ("iced_tiny_skia-0.14.1" if v == "A" else "iced_tiny_skia-0.14.0")
        test_inputs[v] = {
            str(tiny / rel): digest(tiny / rel)
            for rel in ["src/lib.rs", "src/f0_offscreen.rs", "src/window/compositor.rs"]
        }
    save(
        outputs["test-instrumentation.json"],
        dict(
            inputs=test_inputs,
            notes="After frozen builds, added cfg(test) module and hook only, plus corrected cfg(test) geometry expected group count. Runtime helper unchanged. Frozen build patch stays union-compositor.diff; final test patch is union-compositor-final.diff. No frozen files overwritten.",
        ),
    )


if __name__ == "__main__":
    main()
