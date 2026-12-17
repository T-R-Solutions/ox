"""Keep both prior producer assertions, adapting only the reservation AST scope."""

import ast
import unittest
from unittest import mock

from test_preservation import TASKS, load


def main():
    path = TASKS / "VARREDURA-20261204/r6/wayland-helpers/test_producers.py"
    module = load(path, "prior_producer_tests")
    real_parse = ast.parse

    def inspect_reserved_body(source, *args, **kwargs):
        tree = real_parse(source, *args, **kwargs)
        # The original assertions query top-level artifact data flow. Preserve
        # every assertion and original line number while exposing the body of
        # the new top-level reservation context to that same query.
        body = []
        for node in tree.body:
            if isinstance(node, ast.With) and any(
                isinstance(item.context_expr, ast.Call)
                and isinstance(item.context_expr.func, ast.Name)
                and item.context_expr.func.id == "reserve_outputs" for item in node.items
            ):
                body.extend(node.body)
            else:
                body.append(node)
        tree.body = body
        return tree

    suite = unittest.defaultTestLoader.loadTestsFromModule(module)
    if suite.countTestCases() != 2:
        raise AssertionError("Prior producer test selection changed")
    with mock.patch.object(module.ast, "parse", side_effect=inspect_reserved_body):
        result = unittest.TextTestRunner(verbosity=2).run(suite)
    return int(not result.wasSuccessful())


if __name__ == "__main__":
    raise SystemExit(main())
