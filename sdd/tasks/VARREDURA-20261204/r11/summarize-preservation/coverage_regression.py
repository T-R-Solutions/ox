"""Reapply the existing coverage tests using the successor AST and bindings."""

import importlib.machinery
import importlib.util
import unittest
from pathlib import Path


def main():
    original = Path(__file__).resolve().parents[1] / "coverage-contract/test_contract.py"
    loader = importlib.machinery.SourceFileLoader("preceding_coverage_tests", str(original))
    module = importlib.util.module_from_spec(importlib.util.spec_from_loader(loader.name, loader))
    loader.exec_module(module)
    suite = unittest.defaultTestLoader.loadTestsFromModule(module)
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    return 0 if result.wasSuccessful() else 1


if __name__ == "__main__":
    raise SystemExit(main())
