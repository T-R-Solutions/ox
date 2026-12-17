"""Run fast fixtures, full-copy integration checks, or both (default), with timings."""

import argparse
import json
import sys
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
# Explicit classification: unknown/new tests are fast unless decorated or their class
# is integration. Default/discovery always executes every test regardless of grouping.
INTEGRATION = frozenset()  # nenhum teste atual copia o checkout inteiro
# Suites in discovery order: directory and explicit top-level directory (None: default).
SUITES = {
    "governance": ("tools/governance/tests", None),
    "sdd": ("sdd/tools/tests", "sdd/tools/tests"),
    "scripts": ("scripts/tests", None),
}


def flatten(suite):
    for test in suite:
        if isinstance(test, unittest.TestSuite):
            yield from flatten(test)
        else:
            yield test


def group(test):
    return (
        "integration"
        if (getattr(test, "integration", False) or test._testMethodName in INTEGRATION)
        else "fast"
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--group", choices=("fast", "integration", "all"), default="all"
    )
    parser.add_argument("--timings", type=Path)
    parser.add_argument(
        "--only", action="append", choices=tuple(SUITES), default=[],
        help="discover only these suites (repeatable); default: every suite",
    )
    args = parser.parse_args()
    suites = [name for name in SUITES if not args.only or name in args.only]
    timings = []

    class TimedResult(unittest.TextTestResult):
        def startTest(self, test):
            self.started = time.perf_counter()
            super().startTest(test)

        def stopTest(self, test):
            timings.append(
                {
                    "test": test.id(),
                    "group": group(test),
                    "seconds": time.perf_counter() - self.started,
                }
            )
            super().stopTest(test)

    discovered = []
    for name in suites:
        directory, top_level = SUITES[name]
        discovered += list(flatten(unittest.TestLoader().discover(
            str(ROOT / directory), top_level_dir=str(ROOT / top_level) if top_level else None)))
    selected = [t for t in discovered if args.group == "all" or group(t) == args.group]
    result = unittest.TextTestRunner(verbosity=2, resultclass=TimedResult).run(
        unittest.TestSuite(selected)
    )
    if args.timings:
        # Never overwrite a previous observation.
        with args.timings.open("x") as output:
            json.dump(
                {
                    "group": args.group,
                    "discovered": len(discovered),
                    "executed": result.testsRun,
                    "failures": len(result.failures),
                    "errors": len(result.errors),
                    "skipped": len(result.skipped),
                    "tests": timings,
                },
                output,
                indent=2,
            )
            output.write("\n")
    return int(not result.wasSuccessful())


if __name__ == "__main__":
    sys.exit(main())
