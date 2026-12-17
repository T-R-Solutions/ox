"""Check direct string or pathlib comparisons without accessing the compared paths."""
import argparse
import ast
import hashlib
import json
import operator
from pathlib import Path, PurePosixPath


def digest(data):
    return hashlib.sha256(data).hexdigest()


def safe_source(root, filename):
    relative = PurePosixPath(filename)
    if relative.is_absolute() or ".." in relative.parts or not filename.endswith(".py"):
        raise ValueError(f"Invalid Python source name: {filename}")
    path = root.joinpath(*relative.parts)
    if path.resolve(strict=True) != path or not path.is_file():
        raise ValueError(f"Source must be a regular in-scope file: {filename}")
    return path.read_bytes()


def context(data):
    tree = ast.parse(data)
    parents = {child: node for node in ast.walk(tree) for child in ast.iter_child_nodes(node)}
    coordinates = {
        (node.lineno, node.col_offset): node
        for node in ast.walk(tree)
        if isinstance(node, ast.Constant) and isinstance(node.value, str)
    }
    return tree, parents, coordinates


def pathlib_bound(tree):
    import_present = any(
        isinstance(node, ast.ImportFrom)
        and node.module == "pathlib"
        and node.level == 0
        and any(item.name == "Path" and item.asname is None for item in node.names)
        for node in tree.body
    )
    return import_present and not any(rebinds_path(node) for node in ast.walk(tree))


def rebinds_path(node):
    if isinstance(node, ast.Import):
        return any((item.asname or item.name.split(".")[0]) == "Path" for item in node.names)
    if isinstance(node, ast.ImportFrom):
        for item in node.names:
            if item.name == "*":
                return True
            if (item.asname or item.name) == "Path":
                if (node.module, node.level, item.name) != ("pathlib", 0, "Path"):
                    return True
        return False
    if isinstance(node, ast.Name):
        return node.id == "Path" and isinstance(node.ctx, (ast.Store, ast.Del))
    if isinstance(node, ast.arg):
        return node.arg == "Path"
    if isinstance(
        node,
        (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.ExceptHandler, ast.MatchAs, ast.MatchStar),
    ):
        return node.name == "Path"
    if isinstance(node, ast.MatchMapping):
        return node.rest == "Path"
    if isinstance(node, (ast.Global, ast.Nonlocal)):
        return "Path" in node.names
    return False


def direct_comparison(tree, parents, literal):
    operand = parents.get(literal)
    from_pathlib = isinstance(operand, ast.Call) and (
        isinstance(operand.func, ast.Name)
        and operand.func.id == "Path"
        and operand.args == [literal]
        and not operand.keywords
    )
    if from_pathlib:
        compare = parents.get(operand)
    else:
        compare = operand
        operand = literal

    if not isinstance(compare, ast.Compare) or compare.comparators != [operand]:
        return None
    if len(compare.ops) != 1 or not isinstance(compare.ops[0], (ast.Eq, ast.NotEq)):
        return None
    if any(isinstance(node, ast.Call) for node in ast.walk(compare.left)):
        return None
    if from_pathlib and not pathlib_bound(tree):
        return None
    return compare, from_pathlib


def inspect(data, line, column):
    tree, parents, positions = context(data)
    literal = positions.get((line, column))
    if literal is None:
        return None
    result = direct_comparison(tree, parents, literal)
    if result is None:
        return None
    comparison, is_path = result
    details = {
        "source_sha256": digest(data),
        "ast_sha256": digest(ast.dump(comparison, include_attributes=True).encode()),
        "operator": type(comparison.ops[0]).__name__,
        "literal_type": "pathlib.Path" if is_path else "str",
    }
    return details, literal.value


def exercise(details, expected):
    if details["literal_type"] == "pathlib.Path":
        operand = Path(expected)
        different = operand.parent / (operand.name + ".different")
    else:
        operand = expected
        different = operand + ".different"
    equal_operator = details["operator"] == "Eq"
    compare = operator.eq if equal_operator else operator.ne
    cases = ((operand, equal_operator), (different, not equal_operator), (None, not equal_operator))
    return all(compare(value, operand) is expected_result for value, expected_result in cases)


def validate(index, root, projections=None):
    projections = projections or {}
    seen = set()
    sources = {}
    observed_projections = set()
    for row in index:
        file = row["file"]
        line, column = row["line"], row["column"]
        key = (file, line, column)
        if key in seen:
            raise ValueError(f"Duplicate comparison coordinate: {key}")
        seen.add(key)
        if file not in sources:
            sources[file] = safe_source(root, file)
        observed = inspect(sources[file], line, column)
        if observed is None:
            raise ValueError(f"Missing direct comparison at {key}")
        details, literal = observed
        if file in projections:
            binding = projections[file]
            if (
                binding["source_sha256"] != row["source_sha256"]
                or binding["delivered_sha256"] != details["source_sha256"]
            ):
                raise ValueError(f"Projection binding changed at {key}")
            observed_projections.add(file)
            details["source_sha256"] = binding["source_sha256"]
        for field, actual in details.items():
            if row[field] != actual:
                raise ValueError(f"Comparison binding changed at {key}: {field}")
        if not exercise(details, literal):
            raise ValueError(f"Unexpected comparison result at {key}")
    if observed_projections != set(projections):
        raise ValueError("Projection list contains an unused source")
    return len(seen)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("index", type=Path)
    parser.add_argument("source", type=Path)
    parser.add_argument("--projections", type=Path)
    args = parser.parse_args()
    index = json.loads(args.index.read_bytes())
    projections = json.loads(args.projections.read_bytes()) if args.projections else {}
    count = validate(index, args.source.resolve(strict=True), projections)
    print(json.dumps({"sites":count,"checks":3*count}))


if __name__ == "__main__":
    main()
