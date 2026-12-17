"""Keep the 24 prior D14 regressions using qualified, disposable fixture roots."""

import sys
import unittest
from pathlib import Path
from unittest import mock

from test_snapshot import PATCHES, TASKS, load_module, manifest


def main():
    paths = (
        TASKS / "VARREDURA-20261204/r5/preservation/d14/test_main_preservation.py",
        TASKS / "VARREDURA-20261204/r4/d14/test_output_preservation.py",
        TASKS / "VARREDURA-20261204/r4/d14/phase2/test_phase_transition.py",
    )
    modules = [load_module(path, f"legacy_d14_{index}") for index, path in enumerate(paths)]
    suite = unittest.TestSuite(unittest.defaultTestLoader.loadTestsFromModule(module) for module in modules)
    if suite.countTestCases() != 24:
        raise AssertionError("Legacy D14 regression selection changed")
    original_write = Path.write_text

    def fixture_write(path, data, *args, **kwargs):
        # Older fixture builders supplied no crate/fork roots or local patches.
        # Supply only those now-required inputs in their own disposable trees.
        if (
            path.name == "Cargo.toml" and path.parent.name == "application"
            and path.parent.parent.name.startswith(("ox-d14-main-", "ox-d14-phase-test-"))
            and path.parent.parent.parent == Path("/tmp")
        ):
            if data != "[workspace]\n":
                raise AssertionError("Unexpected legacy fixture manifest")
            app = path.parent
            (app / "crates").mkdir(exist_ok=True)
            for name, relative in PATCHES.items():
                base = app / relative
                base.mkdir(parents=True, exist_ok=True)
                original_write(base / "Cargo.toml", f'[package]\nname = "{name}"\n')
            return original_write(path, manifest(), *args, **kwargs)
        return original_write(path, data, *args, **kwargs)

    with mock.patch.object(Path, "write_text", fixture_write):
        result = unittest.TextTestRunner(verbosity=2, stream=sys.stderr).run(suite)
    return int(not result.wasSuccessful())


if __name__ == "__main__":
    raise SystemExit(main())
