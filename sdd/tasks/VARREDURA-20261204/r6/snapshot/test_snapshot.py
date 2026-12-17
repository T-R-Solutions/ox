"""Bound the declared local patch inputs with real disposable file fixtures."""

import argparse
import contextlib
import hashlib
import importlib.machinery
import importlib.util
import os
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

TASKS = Path(__file__).resolve().parents[3]
SOURCE = TASKS / "INTEGRACAO-D14-20261202/implementation/oxd14-build.py"
PATCHES = {
    "cryoglyph": "vendor/cryoglyph-0.1.0",
    "png": "vendor/png-0.18.1",
    "iced_tiny_skia": "vendor/iced_tiny_skia-0.14.0",
    "tiny-skia": "vendor/tiny-skia-0.11.4",
    "usvg": "vendor/usvg-0.45.1",
}


def manifest(patches=None, registry="crates-io"):
    selected = PATCHES if patches is None else patches
    return "[workspace]\n\n[patch." + registry + "]\n" + "".join(
        f'{name} = {{ path = "{relative}" }}\n' for name, relative in selected.items()
    )


def load_module(path, name):
    loader = importlib.machinery.SourceFileLoader(name, str(path))
    specification = importlib.util.spec_from_loader(name, loader)
    module = importlib.util.module_from_spec(specification)
    with mock.patch.object(sys, "dont_write_bytecode", True):
        loader.exec_module(module)
    return module


@contextlib.contextmanager
def fixture():
    with tempfile.TemporaryDirectory(prefix="ox-snapshot-r6-") as directory:
        root = Path(directory)
        app = root / "application"
        app.mkdir()
        (root / "cargo-home").mkdir(mode=0o700)
        (app / "Cargo.toml").write_text(manifest())
        (app / "Cargo.lock").write_text("version = 4\n")
        (app / "rust-toolchain.toml").write_text('[toolchain]\nchannel = "fixture"\n')
        expected = [app / name for name in ("Cargo.toml", "Cargo.lock", "rust-toolchain.toml")]
        files = {
            "crates/ox-ui/Cargo.toml": b'[package]\nname = "ox-ui"\n',
            "crates/ox-ui/src/lib.rs": b"pub fn fixture() {}\n",
        }
        for name, relative in PATCHES.items():
            files[relative + "/Cargo.toml"] = f'[package]\nname = "{name}"\nbuild = "build.rs"\n'.encode()
            files[relative + "/src/lib.rs"] = ("// fixture " + name + "\n").encode()
            files[relative + "/build.rs"] = b'fn main() { let _ = include_bytes!("data/table.bin"); }\n'
            files[relative + "/data/table.bin"] = b"build input\x00\xff\r\n"
        for relative, data in files.items():
            path = app / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
            expected.append(path)
        for path in (root / "docs/note.md", app / "target/generated.rs", app / "vendor/unselected/src/lib.rs"):
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(b"outside selected inputs")
        # Only the four fixed bootstrap roots are projected. The snapshot code,
        # its manifest parsing, path checks and enumeration run unchanged.
        projected = SOURCE.read_text()
        for old, new in (
            ("/home/rodrigo/Projetos/ox", str(root)),
            ("/tmp/oxd14-build", str(root / "work")),
            ("/tmp/oxd14-frozen", str(root / "frozen")),
            ("/tmp/oxd14-cargo-home", str(root / "cargo-home")),
        ):
            if projected.count(old) != 1:
                raise AssertionError(f"Unexpected root binding: {old}")
            projected = projected.replace(old, new)
        path = root / "oxd14-build.py"
        path.write_text(projected)
        module = load_module(path, "snapshot_fixture")
        yield SimpleNamespace(root=root, app=app, module=module, snapshot=module.snapshot, expected=expected)


@contextlib.contextmanager
def no_link_reads(state):
    """Fail before an attempted read could follow an external or linked path."""
    original_open = Path.open
    attempts = []

    def checked(path, mode="r", *args, **kwargs):
        if "r" in mode:
            attempts.append(path)
            if not path.is_relative_to(state.app) or any(p.is_symlink() for p in (path, *path.parents)):
                raise AssertionError(f"Read attempted outside the regular application tree: {path}")
        return original_open(path, mode, *args, **kwargs)

    with mock.patch.object(Path, "open", checked):
        yield attempts


def refuse_before_enumeration(test, state):
    with (
        mock.patch.object(Path, "iterdir", side_effect=AssertionError("Enumeration before qualification")),
        mock.patch.object(Path, "rglob", side_effect=AssertionError("Enumeration before qualification")),
        no_link_reads(state),
        test.assertRaises((ValueError, FileNotFoundError)),
    ):
        state.snapshot()


class SnapshotTests(unittest.TestCase):
    def test_other_inputs_and_their_order_match_preserved_snapshot(self):
        with fixture() as state:
            current = state.snapshot()
            with mock.patch.dict(globals(), SOURCE=Path(__file__).with_name("oxd14-build.py.txt")), fixture() as old:
                old.module.APP = state.app
                previous = old.snapshot()
            added = {str(state.app / PATCHES["usvg"] / suffix) for suffix in
                     ("Cargo.toml", "src/lib.rs", "build.rs", "data/table.bin")}
            self.assertEqual(set(current) - set(previous), added)
            self.assertEqual({key: value for key, value in current.items() if key not in added}, previous)
            self.assertEqual([key for key in current if key not in added], list(previous))

    def test_exact_coverage_format_and_sorted_order(self):
        with fixture() as state:
            actual = state.snapshot()
            expected = {str(p): hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(state.expected)}
            self.assertEqual(actual, expected)
            self.assertEqual(list(actual), sorted(actual))
            self.assertEqual(len(actual), 25)
            self.assertTrue(all(isinstance(k, str) and len(v) == 64 for k, v in actual.items()))

    def test_real_usvg_source_manifest_build_inputs_and_iced_control_mutations(self):
        for relative in (
            "vendor/usvg-0.45.1/src/lib.rs", "vendor/usvg-0.45.1/Cargo.toml",
            "vendor/usvg-0.45.1/build.rs", "vendor/usvg-0.45.1/data/table.bin",
            "vendor/iced_tiny_skia-0.14.0/src/lib.rs",
        ):
            with self.subTest(relative=relative), fixture() as state:
                target = state.app / relative
                before = state.snapshot()
                self.assertIn(str(target), before)
                target.write_bytes(target.read_bytes() + b"mutation\x00\xff")
                after = state.snapshot()
                self.assertEqual(set(after), set(before))
                self.assertEqual({path for path in before if before[path] != after[path]}, {str(target)})

    def test_virtual_usvg_source_manifest_build_inputs_and_iced_control_mutations(self):
        for relative in (
            "vendor/usvg-0.45.1/src/lib.rs", "vendor/usvg-0.45.1/Cargo.toml",
            "vendor/usvg-0.45.1/build.rs", "vendor/usvg-0.45.1/data/table.bin",
            "vendor/iced_tiny_skia-0.14.0/src/lib.rs",
        ):
            with self.subTest(relative=relative), fixture() as state:
                target = state.app / relative
                before = state.snapshot()
                original_read = Path.read_bytes
                physical = target.read_bytes()

                def changed(path, selected=target, read=original_read):
                    data = read(path)
                    return data + b"virtual mutation" if path == selected else data

                with mock.patch.object(Path, "read_bytes", changed):
                    after = state.snapshot()
                self.assertEqual(set(after), set(before))
                self.assertEqual({path for path in before if before[path] != after[path]}, {str(target)})
                self.assertEqual(target.read_bytes(), physical)

    def test_external_docs_target_and_unselected_fork_stay_out(self):
        with fixture() as state:
            before = state.snapshot()
            excluded = (state.root / "docs/note.md", state.app / "target/generated.rs",
                        state.app / "vendor/unselected/src/lib.rs")
            for path in excluded:
                path.write_bytes(b"changed outside coverage")
            (state.app / "target/link").symlink_to(state.root / "docs")
            self.assertEqual(state.snapshot(), before)
            self.assertTrue(all(str(path) not in before for path in excluded))

    def test_patch_selection_unknown_missing_escape_and_registry_refused_before_enumeration(self):
        cases = (
            {**PATCHES, "unknown": "vendor/new"},
            {key: value for key, value in PATCHES.items() if key != "usvg"},
            {**PATCHES, "usvg": "../outside"},
            {**PATCHES, "usvg": "/outside/absolute"},
            {**PATCHES, "usvg": "vendor/usvg-0.45.1/../usvg-0.45.1"},
        )
        for selected in cases:
            with self.subTest(selected=selected), fixture() as state:
                (state.app / "Cargo.toml").write_text(manifest(selected))
                refuse_before_enumeration(self, state)
        with fixture() as state:
            (state.app / "Cargo.toml").write_text(manifest(registry="other-registry"))
            refuse_before_enumeration(self, state)

    def test_missing_roots_manifests_or_non_directory_refused_before_enumeration(self):
        for relative in ("crates", *PATCHES.values()):
            for replacement in ("absent", "file"):
                with self.subTest(relative=relative, replacement=replacement), fixture() as state:
                    path = state.app / relative
                    path.rename(state.root / "retained-root")
                    if replacement == "file":
                        path.write_bytes(b"not a directory")
                    refuse_before_enumeration(self, state)
        with fixture() as state:
            (state.app / "vendor/usvg-0.45.1/Cargo.toml").rename(state.root / "retained-manifest")
            refuse_before_enumeration(self, state)

    def test_base_ancestor_and_top_level_links_refused_without_external_reads(self):
        for relative in (".", "vendor", "crates", *PATCHES.values(), "Cargo.toml", "Cargo.lock", "rust-toolchain.toml"):
            with self.subTest(relative=relative), fixture() as state:
                path = state.app / relative
                retained = state.root / "retained-input"
                path.rename(retained)
                path.symlink_to(retained)
                refuse_before_enumeration(self, state)
        with fixture() as state:
            parent = state.root / "alias"
            parent.symlink_to(state.root)
            state.module.APP = parent / "application"
            refuse_before_enumeration(self, state)

    def test_nested_directory_file_and_dangling_links_never_read_their_targets(self):
        for relative in ("vendor/usvg-0.45.1/src", "vendor/usvg-0.45.1/src/lib.rs",
                         "vendor/usvg-0.45.1/Cargo.toml", "crates/ox-ui/src"):
            for dangling in (False, True):
                with self.subTest(relative=relative, dangling=dangling), fixture() as state:
                    path = state.app / relative
                    retained = state.root / "retained-entry"
                    path.rename(retained)
                    path.symlink_to(state.root / "missing" if dangling else retained)
                    with no_link_reads(state), self.assertRaises((ValueError, FileNotFoundError)):
                        state.snapshot()

    def test_non_regular_nested_entry_is_refused(self):
        with fixture() as state:
            path = state.app / "vendor/usvg-0.45.1/input.pipe"
            os.mkfifo(path)
            with self.assertRaises(ValueError):
                state.snapshot()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument("--source", type=Path, default=SOURCE)
    options, remaining = parser.parse_known_args()
    SOURCE = options.source
    unittest.main(argv=[__file__, *remaining])
