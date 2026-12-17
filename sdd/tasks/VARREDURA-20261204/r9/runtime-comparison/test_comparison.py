"""Compare complete retained sources using bound external tails and inert fixtures."""

import ast
import difflib
import hashlib
import importlib.machinery
import importlib.util
import json
import os
import sys
import tempfile
import types
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[5]
HERE = Path(__file__).parent
CATALOG = HERE.parent / "runtime-catalog"
CATALOG_DATA = json.loads((CATALOG / "material.json").read_bytes())
TAILS = {item["name"]: (CATALOG / (item["name"] + ".rs.txt")).read_bytes()
         for item in CATALOG_DATA["allowed"]}
RECORDS = json.loads((HERE / "preservation.receipt.json").read_bytes())["sources"]
PREIMAGE = os.environ.get("OX_RUNTIME_PREIMAGE") == "1"
REFERENCES = HERE.parent / "compositor-reference"
BASE = b"pub fn runtime_value() -> u8 { 1 }\n"
METHOD_LOADER = importlib.machinery.SourceFileLoader("qualified_comparison_projection", str(HERE / "method.py"))
METHOD = importlib.util.module_from_spec(importlib.util.spec_from_loader(METHOD_LOADER.name, METHOD_LOADER))
with mock.patch.object(sys, "dont_write_bytecode", True):
    METHOD_LOADER.exec_module(METHOD)


class ComparisonTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory(prefix="ox-runtime-compare-", dir="/tmp")
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.modules = []
        for record in RECORDS[:2]:
            source = ROOT / record["original" if PREIMAGE else "path"]
            self.modules.append(METHOD.load_projection(source, self.root / (Path(record["path"]).stem + ".py")))

    def retained(self, module, data, item):
        return module.retained_runtime(data.decode("utf-8"), item["variant"], item["relative_source"], item["side"]).encode("utf-8")

    def test_exact_six_external_bindings_and_identical_local_implementations(self):
        expected_keys = {(item["side"], item["variant"], item["relative_source"]) for item in CATALOG_DATA["allowed"]}
        for module in self.modules:
            self.assertEqual(set(getattr(module, "RUNTIME_SUFFIXES", {})), expected_keys)
            for item in CATALOG_DATA["allowed"]:
                suffix, size, digest = module.RUNTIME_SUFFIXES[(item["side"], item["variant"], item["relative_source"])]
                self.assertEqual(suffix.encode(), TAILS[item["name"]])
                self.assertEqual(size, len(TAILS[item["name"]]))
                self.assertEqual(digest, hashlib.sha256(TAILS[item["name"]]).hexdigest())
        functions = []
        for record in RECORDS[:2]:
            tree = ast.parse((ROOT / record["path"]).read_bytes())
            functions.append(ast.dump(next(node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == "retained_runtime")))
        self.assertEqual(functions[0], functions[1])

    def test_six_exact_suffixes_remove_once_and_preserve_utf8_prefix(self):
        base = "// café\r\npub fn runtime_value() -> u8 { 1 }\r\n".encode()
        for module in self.modules:
            for item in CATALOG_DATA["allowed"]:
                with self.subTest(module=module.__file__, item=item):
                    self.assertEqual(self.retained(module, base + TAILS[item["name"]], item), base)

    def test_unmatched_tail_mutations_and_extra_runtime_are_retained(self):
        for module in self.modules:
            for item in CATALOG_DATA["allowed"]:
                tail = TAILS[item["name"]]
                cases = {
                    "truncated": tail[:-1], "mutated": tail.replace(b"f0_", b"f1_", 1),
                    "crlf-tail": tail.replace(b"\n", b"\r\n"),
                    "extra-newline": tail + b"\n", "runtime-after": tail + b"pub fn hidden() -> u8 { 9 }\n",
                    "unknown-module": b"\n#[cfg(test)]\nmod unknown {}\n",
                }
                for name, changed in cases.items():
                    with self.subTest(module=module.__file__, item=item, mutation=name):
                        data = BASE + changed
                        self.assertEqual(self.retained(module, data, item), data)
                        self.assertNotEqual(self.retained(module, data, item), BASE)
                duplicated = BASE + tail + tail
                with self.subTest(module=module.__file__, item=item, mutation="duplicate"):
                    self.assertEqual(self.retained(module, duplicated, item), BASE + tail)
                    self.assertNotEqual(self.retained(module, duplicated, item), BASE)
                inserted = BASE + b"pub fn inserted() -> u8 { 3 }\n" + tail
                self.assertEqual(self.retained(module, inserted, item), BASE + b"pub fn inserted() -> u8 { 3 }\n")

    def test_wrong_side_variant_path_and_defaults_never_infer_an_exclusion(self):
        keys = {(item["side"], item["variant"], item["relative_source"]) for item in CATALOG_DATA["allowed"]}
        for module in self.modules:
            for item in CATALOG_DATA["allowed"]:
                data = BASE + TAILS[item["name"]]
                for side in ("current", "expected", "unknown"):
                    for variant in ("A", "B", "C", "D"):
                        for relative in ("src/lib.rs", "src/window/compositor.rs", "src/other.rs", "src/../lib.rs"):
                            key = (side, variant, relative)
                            if key in keys:
                                allowed = next(binding for binding in CATALOG_DATA["allowed"] if (binding["side"], binding["variant"], binding["relative_source"]) == key)
                                expected = data.removesuffix(TAILS[allowed["name"]])
                            else:
                                expected = data
                            with self.subTest(module=module.__file__, source_tail=item["name"], key=key):
                                observed = module.retained_runtime(data.decode(), variant, relative, side).encode()
                                self.assertEqual(observed, expected)
                for variant in ("A", "B", "C"):
                    self.assertEqual(module.retained_runtime((BASE + TAILS["current-lib-declaration"]).decode(), variant, "src/lib.rs", "expected").encode(), BASE + TAILS["current-lib-declaration"])

    def test_all_cross_tail_combinations_and_reordering_follow_only_exact_eof(self):
        for module in self.modules:
            for item in CATALOG_DATA["allowed"]:
                bound = TAILS[item["name"]]
                for first in TAILS.values():
                    for last in TAILS.values():
                        data = BASE + first + last
                        with self.subTest(module=module.__file__, binding=item, first=hashlib.sha256(first).hexdigest(), last=hashlib.sha256(last).hexdigest()):
                            self.assertEqual(self.retained(module, data, item), data.removesuffix(bound))

    def test_strings_comments_and_intermediate_cfg_content_survive(self):
        bodies = [
            b'const TEXT: &str = r#"text\n#[cfg(test)]\nnot_an_attribute"#;\npub fn after() {}\n',
            b'/* comment\n#[cfg(test)]\nnot_a_module */\npub fn after() {}\n',
            b'#[cfg(test)]\nmod existing {}\npub fn after() -> u8 { 1 }\n',
        ]
        for module in self.modules:
            for item in CATALOG_DATA["allowed"]:
                for body in bodies:
                    with self.subTest(module=module.__file__, item=item, body=body):
                        self.assertEqual(self.retained(module, body, item), body)
                        self.assertEqual(self.retained(module, body + TAILS[item["name"]], item), body)

    def test_diff_contains_runtime_after_cfg_and_keeps_original_labels(self):
        module = self.modules[1]
        common = BASE + b"#[cfg(test)]\nmod existing {}\n"
        before = common + b"pub fn later() -> u8 { 1 }\n" + TAILS["b-current-compositor"]
        after = common + b"pub fn later() -> u8 { 2 }\n" + TAILS["c-current-compositor"]
        observed = module.runtime_compositor_diff(before.decode(), after.decode())
        self.assertIn("--- 0.14.0/compositor.rs\n", observed)
        self.assertIn("+++ C/compositor.rs\n", observed)
        self.assertIn("-pub fn later() -> u8 { 1 }\n", observed)
        self.assertIn("+pub fn later() -> u8 { 2 }\n", observed)
        self.assertIn("@@", observed)

    def test_selected_finalize_reads_preserve_crlf_and_both_diff_consumers(self):
        module = self.modules[1]
        before = "// café\r\npub fn value() -> u8 { 1 }\r\n".encode() + TAILS["b-current-compositor"]
        after = "// café\r\npub fn value() -> u8 { 2 }\r\n".encode() + TAILS["c-current-compositor"]
        for variant, data in (("B", before), ("C", after)):
            path = self.root / variant / "iced_tiny_skia-0.14.0/src/window/compositor.rs"
            path.parent.mkdir(parents=True)
            path.write_bytes(data)
        actual_before, actual_after = module.read_compositors(self.root)
        self.assertEqual(actual_before.encode(), before)
        self.assertEqual(actual_after.encode(), after)
        out = self.root / "diffs"
        out.mkdir()
        module.emit_compositor_diffs(out, actual_before, actual_after)
        full = "".join(difflib.unified_diff(before.decode().splitlines(True), after.decode().splitlines(True), fromfile="B/compositor.rs", tofile="C/compositor.rs"))
        self.assertEqual((out / "union-compositor-final.diff").read_bytes(), full.encode())
        runtime = module.runtime_compositor_diff(actual_before, actual_after)
        self.assertEqual((out / "runtime-compositor.diff").read_bytes(), runtime.encode())
        self.assertIn("pub fn value", runtime)

    def test_differences_before_and_after_known_suffix_remain_in_runtime_diff(self):
        module = self.modules[1]
        for location in ("before", "after"):
            with self.subTest(location=location):
                before = BASE + TAILS["b-current-compositor"]
                after = BASE + TAILS["c-current-compositor"]
                if location == "before":
                    after = after.replace(b"{ 1 }", b"{ 7 }", 1)
                else:
                    after += b"pub fn appended() -> u8 { 7 }\n"
                observed = module.runtime_compositor_diff(before.decode(), after.decode())
                self.assertTrue(observed)
                self.assertIn("7", observed)

    def test_documentary_diff_projection_preserves_its_original_names(self):
        source = ROOT / RECORDS[1]["original"]
        module = METHOD.load_projection(source, self.root / "documentary_diff.py")
        before = (BASE + b"#[cfg(test)]\nmod existing {}\npub fn later() -> u8 { 1 }\n").decode()
        after = before.replace("{ 1 }", "{ 2 }")
        out = self.root / "documentary-output"
        out.mkdir()
        module.emit_compositor_diffs(out, before, after)
        self.assertEqual((out / "runtime-compositor.diff").read_bytes(), module.runtime_compositor_diff(before, after).encode())
        full = "".join(difflib.unified_diff(before.splitlines(True), after.splitlines(True), fromfile="B/compositor.rs", tofile="C/compositor.rs"))
        self.assertEqual((out / "union-compositor-final.diff").read_bytes(), full.encode())


class MainComparisonTests(unittest.TestCase):
    def setUp(self):
        source = ROOT / "sdd/tasks/VARREDURA-20261204/r8/rustfmt/test_rustfmt.py"
        loader = importlib.machinery.SourceFileLoader("formatter_contract_fixture", str(source))
        fixture_module = importlib.util.module_from_spec(importlib.util.spec_from_loader(loader.name, loader))
        with mock.patch.object(sys, "dont_write_bytecode", True):
            loader.exec_module(fixture_module)
        if PREIMAGE:
            fixture_module.RECORDS = [dict(record) for record in fixture_module.RECORDS]
            fixture_module.RECORDS[0]["path"] = RECORDS[0]["original"]
        self.harness = fixture_module.RustfmtTests("test_main_1")
        self.harness.setUp()
        self.addCleanup(self.harness.doCleanups)
        with mock.patch.dict(os.environ, {"OX_FORMATTER_ORIGINAL": "0"}):
            self.harness.runtime_fixture()
        self.upstream = (REFERENCES / "upstream-compositor.rs.txt").read_bytes()
        self.b = (REFERENCES / "b-reconstructed.rs.txt").read_bytes()
        self.c = (REFERENCES / "c-reconstructed-current.rs.txt").read_bytes()
        self.frozen_c = (REFERENCES / "c-reconstructed-frozen.rs.txt").read_bytes()
        self.assertTrue(self.b.endswith(TAILS["b-current-compositor"]))
        self.assertTrue(self.c.endswith(TAILS["c-current-compositor"]))
        self.assertTrue(self.frozen_c.endswith(TAILS["c-frozen-compositor"]))
        self.b_runtime = self.b[:-len(TAILS["b-current-compositor"])]
        self.c_runtime = self.c[:-len(TAILS["c-current-compositor"])]
        self.frozen_runtime = self.frozen_c[:-len(TAILS["c-frozen-compositor"])]
        self.formats = {self.upstream.decode(): self.b_runtime.decode(), self.b_runtime.decode(): self.b_runtime.decode(),
                        self.frozen_runtime.decode(): self.c_runtime.decode(), self.c_runtime.decode(): self.c_runtime.decode()}
        archive = self.harness.archive_context.enter_result
        archive.getmembers.return_value[0].fixture_bytes = self.upstream
        patch = ROOT / "sdd/tasks/FECHAMENTO-F0-20261201/r3/candidate/union-compositor.diff"
        (self.harness.out / "union-compositor.diff").write_bytes(patch.read_bytes())
        self.assertEqual(self.harness.module.apply_unified(self.upstream.decode(), patch.read_bytes().decode()).encode(), self.frozen_c)
        self.paths = {}
        for variant, data in (("A", self.upstream), ("B", self.b), ("C", self.c)):
            version = "0.14.1" if variant == "A" else "0.14.0"
            path = self.harness.clone / variant / ("iced_tiny_skia-" + version) / "src/window/compositor.rs"
            path.write_bytes(data)
            self.paths[variant] = path
        self.expected_a = self.harness.root / "frozen/iced_tiny_skia-0.14.1/src/window/compositor.rs"
        self.expected_a.write_bytes(self.upstream)

    def run_main(self):
        def formatted(argv, **kwargs):
            self.assertTrue(self.harness.events)
            self.assertEqual(self.harness.events[-1][0], "hash")
            self.harness.events.append(("format", argv))
            self.assertEqual(argv[0], self.harness.module.RUSTFMT)
            self.assertTrue(kwargs["text"])
            self.assertIn(kwargs["cwd"], [self.harness.clone / variant / "application" for variant in "ABC"])
            text = kwargs["input"]
            # Only the external, qualified before/after layout pairs normalize.
            # Every unknown text remains itself, including semantic mutations.
            return types.SimpleNamespace(returncode=0, stdout=self.formats.get(text, text), stderr="")

        with self.harness.controlled() as process:
            process.side_effect = formatted
            return self.harness.main()

    def test_external_recompositions_and_complete_retained_hash_fields(self):
        self.run_main()
        data = json.loads(self.harness.receipt.read_bytes())
        rows = {row["variant"]: row for row in data["inputs"]}
        self.assertEqual(len(rows), 3)
        for variant, retained, current in (("A", self.upstream, self.upstream), ("B", self.b_runtime, self.b), ("C", self.c_runtime, self.c)):
            self.assertEqual(rows[variant]["current_sha256"], hashlib.sha256(current).hexdigest())
            self.assertEqual(rows[variant]["runtime_prefix_sha256"], hashlib.sha256(retained).hexdigest())
        self.assertIn("complete retained", data["method"])
        self.assertIn("all 3 runtime source prefixes", self.harness.printed.getvalue())

    def test_appended_runtime_after_test_suffix_is_rejected(self):
        self.paths["B"].write_bytes(self.b + b"\npub fn appended_runtime() -> u8 { 99 }\n")
        with self.assertRaises(AssertionError):
            self.run_main()
        self.assertEqual(self.harness.receipt.read_bytes(), b"")

    def test_inserted_runtime_before_suffix_is_rejected(self):
        self.paths["B"].write_bytes(self.b_runtime + b"\npub fn inserted_runtime() -> u8 { 99 }\n" + TAILS["b-current-compositor"])
        with self.assertRaises(AssertionError):
            self.run_main()

    def test_unknown_or_changed_test_tail_cannot_be_hidden_by_formatter(self):
        self.paths["C"].write_bytes(self.c.replace(b"mod f0_union_tests", b"mod changed_tests", 1))
        with self.assertRaises(AssertionError):
            self.run_main()

    def test_a_compositor_is_whole_and_not_authorized_by_b_or_c_tail(self):
        self.paths["A"].write_bytes(self.upstream + TAILS["b-current-compositor"])
        with self.assertRaises(AssertionError):
            self.run_main()

    def test_utf8_crlf_and_no_final_newline_are_hashed_without_normalization(self):
        raw = "// café\r\n".encode() + self.upstream.replace(b"\n", b"\r\n").removesuffix(b"\r\n")
        self.paths["A"].write_bytes(raw)
        self.expected_a.write_bytes(raw)
        self.run_main()
        a = next(row for row in json.loads(self.harness.receipt.read_bytes())["inputs"] if row["variant"] == "A")
        self.assertEqual(a["current_sha256"], hashlib.sha256(raw).hexdigest())
        self.assertEqual(a["frozen_build_source_sha256"], hashlib.sha256(raw).hexdigest())
        self.assertEqual(a["runtime_prefix_sha256"], hashlib.sha256(raw).hexdigest())
        self.assertTrue(a["runtime_prefix_byte_identical"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
