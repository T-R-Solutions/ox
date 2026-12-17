"""Check candidate writes against the original text transformations in fixtures."""

import ast
import contextlib
import hashlib
import io
import json
import os
import runpy
import stat
import subprocess
import sys
import tarfile
import tempfile
import unittest
from pathlib import Path
from unittest import mock

REPO = Path(__file__).resolve().parents[5]
RECEIPTS = Path(__file__).resolve().parent
RECORDS = json.loads((RECEIPTS / "originals.json").read_bytes())
RECORD_BY_NAME = {Path(item["source"]).name: item for item in RECORDS}
NAMES = tuple(RECORD_BY_NAME)

ENGINE = """    pub fn draw_quad(&mut self) {
        pixels.fill_path(
            &path,
            &tiny_skia::Paint {
            },
            tiny_skia::FillRule::EvenOdd,
            transform,
            clip_mask,
        );

        if border_width > 0.0 {
        }
    }
    pub fn draw_text(&mut self) {}
"""
PAINTER = """impl PixmapMut<'_> {
    /// Draws a filled path onto the pixmap.
    pub fn fill_path(
        &mut self,
        mask: Option<&Mask>,
    ) {
                let clip_rect = self.size().to_screen_int_rect(0, 0);
                if paint.anti_alias {
                    scan::path_aa::fill_path(path, fill_rule, &clip_rect, &mut blitter);
                }
                self.fill_path(&path, &paint, fill_rule, Transform::identity(), mask)
    }
    /// Strokes a path.
}
"""


def original(name):
    return (REPO / RECORD_BY_NAME[name]["original"]).read_text()


def literal(name, fragment):
    values = [
        node.value
        for node in ast.walk(ast.parse(original(name)))
        if isinstance(node, ast.Constant) and isinstance(node.value, str) and fragment in node.value
    ]
    if not values:
        raise RuntimeError(f"Missing fixture anchor in {name}: {fragment}")
    return min(values, key=len)


def function_preimage(name):
    function = next(
        node
        for node in ast.parse(original("patch.py")).body
        if isinstance(node, ast.FunctionDef) and node.name == name
    )
    anchors = []
    for node in ast.walk(function):
        if isinstance(node, ast.Assign) and any(
            isinstance(target, ast.Name) and target.id == "anchor" for target in node.targets
        ):
            if isinstance(node.value, ast.Constant):
                anchors.append(node.value.value)
        if (
            isinstance(node, ast.Call)
            and isinstance(node.func, ast.Attribute)
            and node.func.attr == "replace"
            and isinstance(node.args[0], ast.Constant)
            and isinstance(node.args[0].value, str)
        ):
            anchors.append(node.args[0].value)
    return "\n".join(dict.fromkeys(anchors)) + "\n"


def blitter():
    header = "\n".join(
        (
            "use crate::{BlendMode, Color, LengthU32, Paint, PixmapRef, PremultipliedColorU8, Shader};",
            "    is_mask: bool,",
            "            is_mask: false,",
            "            is_mask: true,",
            "    pub fn new_mask(pixmap: &'a mut SubPixmapMut<'b>) -> Option<Self> {",
            "    }",
            "    fn blit_rect(&mut self, rect: &ScreenIntRect) {",
            "    }",
            "    fn blit_mask(&mut self, mask: &Mask, clip: &ScreenIntRect) {",
            literal("patch_d11.py", "        self.blit_mask_rp\n"),
            "    }",
            "                    let rect = ScreenIntRect::from_xywh_safe(x, y, width, LENGTH_U32_ONE);",
            literal("patch_d11.py", "                    self.blit_anti_h_rp.run(\n"),
            "                }\n            }\n\n            x += width.get();",
        )
    )
    return header + "\n"


def snapshots(root):
    return {
        str(path.relative_to(root)): path.read_bytes()
        for path in root.rglob("*")
        if not path.is_symlink() and path.is_file()
    }


def remapped_original(name, overrides):
    text = original(name)
    lines = text.splitlines(keepends=True)
    offsets = [0]
    for line in lines:
        offsets.append(offsets[-1] + len(line))
    edits = []
    for node in ast.parse(text).body:
        if not isinstance(node, ast.Assign) or len(node.targets) != 1:
            continue
        target = node.targets[0]
        if not isinstance(target, ast.Name) or target.id not in overrides:
            continue
        replacement = f"{target.id} = Path({str(overrides[target.id])!r})"
        start = offsets[node.lineno - 1] + node.col_offset
        end = offsets[node.end_lineno - 1] + node.end_col_offset
        edits.append((start, end, replacement))
    for start, end, replacement in sorted(edits, reverse=True):
        text = text[:start] + replacement + text[end:]
    if name == "patch_restricted_fill.py":
        text = text.replace(
            'Path("/tmp/ox-f0-r4-candidate-D2/iced_tiny_skia-0.14.0/src/lib.rs")',
            f"Path({str(overrides['BASE'] / 'src/lib.rs')!r})",
        )
    return text


class CandidatePathTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.use_originals = os.environ.get("F0_CANDIDATE_TEST_ORIGINALS") == "1"
        cls.modules = {
            name: runpy.run_path(str(REPO / record["source"]))
            for name, record in RECORD_BY_NAME.items()
        }

    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix="ox-f0-r4-candidate-test-")
        self.addCleanup(self.temporary.cleanup)
        self.workspace = Path(self.temporary.name)
        self.sequence = 0

    def fixture(self, name):
        self.sequence += 1
        case = self.workspace / f"{self.sequence}-{name}"
        case.mkdir()
        root = case / "candidate"
        base = case / "base"
        out = case / "out"
        out.mkdir()
        base.mkdir()
        if name != "prepare_d4.py":
            root.mkdir(mode=0o755)
        content = {}
        destinations = []
        failure = None

        def put(path, text):
            content[path] = text.encode()

        painter = root / "tiny-skia-0.11.4/src/painter.rs"
        engine = root / "iced_tiny_skia-0.14.0/src/engine.rs"
        pipeline = root / "tiny-skia-0.11.4/src/pipeline/blitter.rs"
        if name == "patch.py":
            for module in ("lib", "layer", "engine"):
                path = root / f"src/{module}.rs"
                put(path, function_preimage(module))
                destinations.extend((path, out / f"src_{module}.rs.diff"))
            failure = (root / "src/engine.rs", literal(name, "                let clip_mask = (!physical_bounds"))
        elif name == "patch_text_damage.py":
            layer = root / "src/layer.rs"
            put(layer, "        let text = damage::diff(\n            fixture\n        );\n        let primitives = damage::list(\n        );\n")
            destinations = [layer, out / "D2-text-damage.diff"]
            failure = (layer, "\n        let primitives = damage::list(")
        elif name in ("patch_d4.py", "patch_d5.py", "patch_d11.py"):
            put(painter, PAINTER)
            destinations.append(painter)
            if name == "patch_d4.py":
                put(out / "D2-engine.rs", ENGINE)
                put(engine, "old engine\n")
                destinations.append(engine)
                failure = (out / "D2-engine.rs", "        if border_width > 0.0 {")
            elif name == "patch_d5.py":
                put(pipeline, blitter())
                put(out / "run_d4.py", "root='candidate-D4'\nlabel='D4-'\nD4-native-compile\nvariant='D4'\nD4-artifact.json\nOUT/'D4-offscreen'\n")
                destinations.extend((pipeline, out / "run_d5.py"))
                failure = (pipeline, literal(name, "                        self.pixmap,\n                    );\n                }"))
            else:
                put(pipeline, blitter())
                put(engine, "\n".join(("    future_clears: Vec<Rectangle>,", "            future_clears: Vec::new(),", "        self.future_clears = clears;", literal(name, "            pixels.fill_path(\n"))))
                destinations.extend((pipeline, engine))
                failure = (engine, literal(name, "            pixels.fill_path(\n"))
        elif name == "patch_d6.py":
            for filename in ("Cargo.toml", "Cargo.lock"):
                put(base / "application" / filename, f"frozen {filename}\n")
                put(root / "application" / filename, f"old {filename}\n")
                destinations.append(root / "application" / filename)
            put(out / "D2-engine.rs", ENGINE)
            put(engine, "old engine\n")
            quad = root / "iced_tiny_skia-0.14.0/src/f0_quad.rs"
            put(quad, "\n".join(("fn f0_quad_restricted_fill_cost() {}", literal(name, "let color = Background::Color(Color::from_rgb"), literal(name, "let clip = rect(40.25"), "Color::TRANSPARENT,", "F0_QUAD_COST", "#[test]\nfn f0_fill_mask_clip_pipeline_exact() {}")))
            destinations.extend((engine, quad))
            failure = (quad, "#[test]\nfn f0_fill_mask_clip_pipeline_exact()")
        elif name == "patch_d12.py":
            put(painter, "\n".join(("self.fill_path_impl(path, paint, fill_rule, transform, mask, None);", "self.fill_path_impl(path, paint, fill_rule, transform, mask, Some(excluded));", "    /// Draws a filled path onto the pixmap.\n    fn fill_path_impl(", "        excluded: Option<&[IntRect]>,\n    ) {", "                blitter.set_output_exclusions(excluded);", "                excluded,\n            )")))
            put(pipeline, "\n".join(("    output_exclusions: Option<&'a [IntRect]>,", "            output_exclusions: None,", "    pub(crate) fn set_output_exclusions(&mut self, excluded: Option<&'a [IntRect]>) {", "surviving_spans(excluded, *rect,", "surviving_spans(excluded, rect,", "surviving_spans(excluded, *clip,", literal(name, "    excluded: Option<&[IntRect]>,\n    rect: ScreenIntRect,"), "    if !excluded.iter().any(|r| r.intersect(&full).is_some()) {")))
            put(engine, "\n".join(("        let discarded = self.fill_is_discarded(", "            pixels.fill_path_omitting(", "                &self.future_output_exclusions,\n            );", "    pub fn draw_text(")))
            repaint = root / "iced_tiny_skia-0.14.0/src/f0_repaint.rs"
            put(repaint, "fn f0_future_output_spans_pipeline_exact() {\n                b.as_mut().fill_path_omitting(\n                                &excluded,\n                            );\n    assert!(omitted);\n}\n")
            put(out / "D2-engine.rs", ENGINE)
            destinations = [painter, pipeline, engine, repaint]
            failure = (repaint, "    assert!(omitted")
        elif name == "patch_restricted_fill.py":
            put(out / "D2-engine.rs", ENGINE)
            put(base / "src/lib.rs", "frozen lib\n")
            put(root / "src/engine.rs", "old engine\n")
            put(root / "src/lib.rs", "old lib\n")
            destinations = [root / "src/engine.rs", root / "src/lib.rs"]
            failure = (out / "D2-engine.rs", "            tiny_skia::FillRule::EvenOdd,\n            transform,")
        elif name == "prepare_d4.py":
            package = io.BytesIO()
            with tarfile.open(fileobj=package, mode="w") as archive:
                for filename, data in (("Cargo.toml", b"[package]\nname='tiny-skia'\n"), ("src/lib.rs", b"package source fixture\n")):
                    member = tarfile.TarInfo("tiny-skia-0.11.4/" + filename)
                    member.size = len(data)
                    archive.addfile(member, io.BytesIO(data))
            registry = case / "registry"
            archive_path = registry / "cache/index.crates.io-1949cf8c6b5b557f/tiny-skia-0.11.4.crate"
            content[archive_path] = package.getvalue()
            put(base / "application/Cargo.toml", "[workspace]\n[patch.crates-io]\n")
            put(base / "application/Cargo.lock", "[[package]]\nname='tiny-skia'\nversion='0.11.4'\nchecksum='" + hashlib.sha256(package.getvalue()).hexdigest() + "'\n")
            put(base / "iced_tiny_skia-0.14.0/src/lib.rs", "base candidate source\n")
            frozen = {str(path): hashlib.sha256(data).hexdigest() for path, data in content.items() if path.is_relative_to(base)}
            put(out / "pre-build-inputs.json", json.dumps(frozen))
            destinations = [root / path.relative_to(base) for path in content if path.is_relative_to(base)]
            destinations.extend((root / "tiny-skia-0.11.4/Cargo.toml", root / "tiny-skia-0.11.4/src/lib.rs", out / "D4-location.json", out / "D4-source-copy.json"))
            failure = (archive_path, "package source fixture")
        for path, data in content.items():
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
        for path in destinations:
            if name != "prepare_d4.py":
                path.parent.mkdir(parents=True, exist_ok=True)
        overrides = {
            "ROOT": root,
            "OUT": out,
            "BASE": base,
            "P": root / "src/layer.rs",
            "SKIA": case / "registry/src/index.crates.io-1949cf8c6b5b557f/tiny-skia-0.11.4",
        }
        script = case / "original-run.py"
        script.write_text(remapped_original(name, overrides))
        return {"name": name, "case": case, "root": root, "out": out, "overrides": overrides, "destinations": destinations, "failure": failure, "original_script": script}

    def invoke(
        self,
        fixture,
        *,
        original_mode=None,
        owner_mismatch=None,
        mutate_before_apply=False,
        mutate_preparation=False,
        tmp_mode=None,
    ):
        name = fixture["name"]
        use_original = self.use_originals if original_mode is None else original_mode
        if use_original:
            result = subprocess.run(
                [sys.executable, "-B", str(fixture["original_script"])],
                capture_output=True,
                check=False,
                timeout=5,
            )
            return None if result.returncode == 0 else RuntimeError(result.stderr.decode())
        module = self.modules[name]
        namespace = module["main"].__globals__
        real_lstat = Path.lstat
        real_read_bytes = Path.read_bytes
        read_count = 0

        def lstat(path):
            result = real_lstat(path)
            if path == owner_mismatch or (tmp_mode is not None and path == Path("/tmp")):
                fields = list(result)
                if path == owner_mismatch:
                    fields[stat.ST_UID] = os.getuid() + 1
                if tmp_mode is not None and path == Path("/tmp"):
                    fields[stat.ST_MODE] = tmp_mode
                return os.stat_result(fields)
            return result

        def read_bytes(path):
            nonlocal read_count
            if mutate_preparation and path == fixture["overrides"]["BASE"] / "application/Cargo.toml":
                read_count += 1
                if read_count == 2:
                    path.write_bytes(real_read_bytes(path) + b"concurrent bytes\n")
                    fixture["mutated_path"] = path
            return real_read_bytes(path)

        replacements = dict(fixture["overrides"])
        if mutate_before_apply:
            apply_changes = namespace["apply_changes"]

            def apply_with_mutation(changes, originals, roots):
                target = next(iter(originals))
                target.write_bytes(originals[target] + b"concurrent bytes\n")
                fixture["mutated_path"] = target
                apply_changes(changes, originals, roots)

            replacements["apply_changes"] = apply_with_mutation
        with (
            mock.patch.dict(namespace, replacements),
            mock.patch.object(Path, "lstat", lstat),
            mock.patch.object(Path, "read_bytes", read_bytes),
            contextlib.redirect_stdout(io.StringIO()),
        ):
            try:
                module["main"]()
            except (OSError, ValueError, RuntimeError, AssertionError) as error:
                return error
        return None

    def test_legitimate_transform_matches_original_bytes(self):
        for name in NAMES:
            with self.subTest(script=name):
                old = self.fixture(name)
                current = self.fixture(name)
                self.assertIsNone(self.invoke(old, original_mode=True))
                self.assertIsNone(self.invoke(current, original_mode=False))
                old_bytes = [path.read_bytes().replace(str(old["case"]).encode(), b"<CASE>") for path in old["destinations"]]
                current_bytes = [path.read_bytes().replace(str(current["case"]).encode(), b"<CASE>") for path in current["destinations"]]
                self.assertEqual(current_bytes, old_bytes)

    def test_private_candidate_roots_remain_supported(self):
        for name in NAMES:
            with self.subTest(script=name):
                fixture = self.fixture(name)
                protected = fixture["root"] if fixture["root"].exists() else fixture["case"]
                protected.chmod(0o700)
                self.assertIsNone(self.invoke(fixture))

    def test_root_symlink_preserves_external_tree(self):
        for name in NAMES:
            with self.subTest(script=name):
                fixture = self.fixture(name)
                external = fixture["case"] / "external"
                if fixture["root"].exists():
                    fixture["root"].rename(external)
                else:
                    external.mkdir()
                fixture["root"].symlink_to(external, target_is_directory=True)
                before = snapshots(fixture["case"])
                self.assertIsNotNone(self.invoke(fixture))
                self.assertEqual(snapshots(fixture["case"]), before)

    def test_last_destination_symlink_preserves_all_sources(self):
        for name in NAMES:
            with self.subTest(script=name):
                fixture = self.fixture(name)
                destination = fixture["destinations"][-1]
                external = fixture["case"] / "external-sentinel"
                external.write_bytes(destination.read_bytes() if destination.exists() else b"sentinel\n")
                if destination.exists():
                    destination.unlink()
                destination.symlink_to(external)
                before = snapshots(fixture["case"])
                self.assertIsNotNone(self.invoke(fixture))
                self.assertEqual(snapshots(fixture["case"]), before)

    def test_ancestor_symlink_is_rejected_before_changes(self):
        for name in NAMES:
            with self.subTest(script=name):
                fixture = self.fixture(name)
                parent = fixture["root"].parent
                external = parent.with_name(parent.name + "-external")
                parent.rename(external)
                parent.symlink_to(external, target_is_directory=True)
                before = snapshots(external)
                self.assertIsNotNone(self.invoke(fixture))
                self.assertEqual(snapshots(external), before)

    def test_group_writable_root_is_rejected(self):
        for name in NAMES:
            with self.subTest(script=name):
                fixture = self.fixture(name)
                protected = fixture["root"] if fixture["root"].exists() else fixture["case"]
                protected.chmod(0o770)
                before = snapshots(fixture["case"])
                self.assertIsNotNone(self.invoke(fixture))
                self.assertEqual(snapshots(fixture["case"]), before)

    def test_foreign_root_owner_is_rejected(self):
        for name in NAMES:
            with self.subTest(script=name):
                fixture = self.fixture(name)
                protected = fixture["root"] if fixture["root"].exists() else fixture["case"]
                before = snapshots(fixture["case"])
                self.assertIsNotNone(self.invoke(fixture, owner_mismatch=protected))
                self.assertEqual(snapshots(fixture["case"]), before)

    def test_writable_last_destination_is_rejected(self):
        for name in NAMES:
            with self.subTest(script=name):
                fixture = self.fixture(name)
                destination = fixture["destinations"][-1]
                if not destination.exists():
                    destination.write_bytes(b"existing output\n")
                destination.chmod(0o666)
                before = snapshots(fixture["case"])
                self.assertIsNotNone(self.invoke(fixture))
                self.assertEqual(snapshots(fixture["case"]), before)

    def test_foreign_last_destination_owner_is_rejected(self):
        for name in NAMES:
            with self.subTest(script=name):
                fixture = self.fixture(name)
                destination = fixture["destinations"][-1]
                if not destination.exists():
                    destination.write_bytes(b"existing output\n")
                before = snapshots(fixture["case"])
                self.assertIsNotNone(self.invoke(fixture, owner_mismatch=destination))
                self.assertEqual(snapshots(fixture["case"]), before)

    def test_parent_traversal_is_rejected(self):
        for name in NAMES:
            with self.subTest(script=name):
                fixture = self.fixture(name)
                root = fixture["root"]
                traversal = root / ".." / root.name
                fixture["overrides"]["ROOT"] = traversal
                fixture["overrides"]["P"] = traversal / "src/layer.rs"
                fixture["original_script"].write_text(remapped_original(name, fixture["overrides"]))
                before = snapshots(fixture["case"])
                self.assertIsNotNone(self.invoke(fixture))
                self.assertEqual(snapshots(fixture["case"]), before)

    def test_invalid_system_tmp_is_rejected(self):
        modes = (stat.S_IFLNK | 0o1777, stat.S_IFREG | 0o1777, stat.S_IFDIR | 0o777)
        for name in NAMES:
            for mode in modes:
                with self.subTest(script=name, tmp_mode=oct(mode)):
                    fixture = self.fixture(name)
                    before = snapshots(fixture["case"])
                    self.assertIsNotNone(self.invoke(fixture, tmp_mode=mode))
                    self.assertEqual(snapshots(fixture["case"]), before)

    def test_last_anchor_failure_preserves_prior_destinations(self):
        for name in NAMES:
            with self.subTest(script=name):
                fixture = self.fixture(name)
                path, anchor = fixture["failure"]
                original_bytes = path.read_bytes()
                token = anchor.encode()
                self.assertIn(token, original_bytes)
                path.write_bytes(original_bytes.replace(token, b"invalidated fixture anchor", 1))
                before = snapshots(fixture["case"])
                self.assertIsNotNone(self.invoke(fixture))
                self.assertEqual(snapshots(fixture["case"]), before)

    def test_snapshot_change_aborts_before_any_patch_write(self):
        if self.use_originals:
            self.skipTest("The original scripts have no preparation/application seam to inject this mutation")
        for name in NAMES:
            if name == "prepare_d4.py":
                continue
            with self.subTest(script=name):
                fixture = self.fixture(name)
                before = snapshots(fixture["case"])
                self.assertIsNotNone(self.invoke(fixture, mutate_before_apply=True))
                if not self.use_originals:
                    path = fixture["mutated_path"]
                    before[str(path.relative_to(fixture["case"]))] += b"concurrent bytes\n"
                self.assertEqual(snapshots(fixture["case"]), before)

    def test_prepare_source_change_aborts_before_root_creation(self):
        if self.use_originals:
            self.skipTest("The original runs in a separate process without this controlled read mutation")
        fixture = self.fixture("prepare_d4.py")
        before = snapshots(fixture["case"])
        self.assertIsNotNone(self.invoke(fixture, mutate_preparation=True))
        path = fixture["mutated_path"]
        before[str(path.relative_to(fixture["case"]))] += b"concurrent bytes\n"
        self.assertEqual(snapshots(fixture["case"]), before)
        self.assertFalse(fixture["root"].exists())

    def test_prepare_rejects_preexisting_root_and_receipt(self):
        for obstacle in ("root", "receipt"):
            with self.subTest(obstacle=obstacle):
                fixture = self.fixture("prepare_d4.py")
                if obstacle == "root":
                    fixture["root"].mkdir()
                    (fixture["root"] / "sentinel").write_text("existing root\n")
                else:
                    (fixture["out"] / "D4-location.json").write_text("existing receipt\n")
                before = snapshots(fixture["case"])
                self.assertIsNotNone(self.invoke(fixture))
                self.assertEqual(snapshots(fixture["case"]), before)


if __name__ == "__main__":
    unittest.main(verbosity=2)
