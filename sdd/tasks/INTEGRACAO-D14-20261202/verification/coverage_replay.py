"""Independent LCOV/source-line eligibility and denominator recomposition."""

import difflib
import hashlib
import json
import re
import tarfile
from collections import defaultdict
from pathlib import Path

ROOT = Path("/home/rodrigo/Projetos/ox")
BASE = ROOT / "sdd/tasks/INTEGRACAO-D14-20261202"
IMPL = BASE / "implementation"


def read(path):
    if not (path.is_file() and path.resolve(strict=True) == path):
        raise AssertionError(path)
    return path.read_bytes()


def code_only(text):
    output = list(text)
    cursor = 0
    while cursor < len(text):
        start = cursor
        end = None
        if text.startswith("//", cursor):
            end = text.find("\n", cursor)
            if end < 0:
                end = len(text)
        elif text.startswith("/*", cursor):
            depth = 1
            end = cursor + 2
            while depth:
                if not (end < len(text)):
                    raise AssertionError
                if text.startswith("/*", end):
                    depth += 1
                    end += 2
                elif text.startswith("*/", end):
                    depth -= 1
                    end += 2
                else:
                    end += 1
        else:
            raw = re.match(r'(?:br|r)(#*)"', text[cursor:])
            if raw:
                ending = '"' + raw[1]
                end = text.index(ending, cursor + len(raw[0])) + len(ending)
            elif text[cursor] == '"':
                end = cursor + 1
                while text[end] != '"':
                    end += 2 if text[end] == "\\" else 1
                end += 1
            elif text[cursor] == "'":
                char = re.match(
                    r"'(?:\\(?:x[0-9a-fA-F]{2}|u\{[0-9a-fA-F_]+\}|.)|[^'\\\n])'", text[cursor:]
                )
                if char:
                    end = cursor + len(char[0])
        if end is None:
            cursor += 1
        else:
            output[start:end] = ["\n" if c == "\n" else " " for c in text[start:end]]
            cursor = end
    return "".join(output)


def test_only(text):
    cleaned = code_only(text)
    excluded = set()
    ranges = []
    for match in re.finditer(r"#\s*\[\s*cfg\s*\(\s*test\s*\)\s*\]", cleaned):
        stack = []
        body = False
        end = match.end()
        function = bool(
            re.match(
                r"\s*(?:#\[[^\]]*\]\s*)*(?:pub(?:\([^)]*\))?\s+)?(?:(?:const|async|unsafe)\s+)*fn\b",
                cleaned[end:],
            )
        )
        while end < len(cleaned):
            char = cleaned[end]
            if char in "([{":
                stack.append(char)
                if char == "{":
                    body = True
            elif char in ")]}":
                if not (stack and stack.pop() == {")": "(", "]": "[", "}": "{"}[char]):
                    raise AssertionError
                if body and not stack:
                    end += 1
                    break
            elif not stack and (char == ";" or (char == "," and not function)):
                end += 1
                break
            end += 1
        first, last = text.count("\n", 0, match.start()) + 1, text.count("\n", 0, end) + 1
        ranges.append([first, last])
        excluded.update(range(first, last + 1))
    return excluded, ranges


def lcov(path, combined):
    source = None
    for line in read(path).decode().splitlines():
        if line.startswith("SF:"):
            source = line[3:]
        elif line.startswith("DA:"):
            number, count, *_ = line[3:].split(",")
            number, count = int(number), int(count)
            if not (source is not None and number > 0 and count >= 0):
                raise AssertionError
            combined[source][number] = max(combined[source].get(number, 0), count)


def main():
    if not (test_only('#[cfg(test)]\nfn x<T,U>() { let s = r#"{}"#; }\nfn y() {}\n')[0] == {1, 2}):
        raise AssertionError
    if not (test_only('#[cfg(test)]\n#[path="x.rs"]\nmod tests;\nfn y() {}\n')[0] == {1, 2, 3}):
        raise AssertionError
    if not (
        test_only("struct S {\n#[cfg(test)]\nx: usize,\n}\nimpl S { fn y() {} }\n")[0] == {2, 3}
    ):
        raise AssertionError
    maps = defaultdict(dict)
    for path in (IMPL / "coverage-own.lcov", IMPL / "coverage-renderer-direct-export.stdout"):
        lcov(path, maps)
    before = {}
    for name in ("lib.rs", "layer.rs", "engine.rs", "vector.rs"):
        before[ROOT / "application/vendor/iced_tiny_skia-0.14.0/src" / name] = read(
            Path("/tmp/oxd14-v-pristine/src") / name
        )
    archive = (
        ROOT
        / ".cache/ox/cargo-home/registry/cache/index.crates.io-1949cf8c6b5b557f/tiny-skia-0.11.4.crate"
    )
    if not (
        hashlib.sha256(read(archive)).hexdigest()
        == "83d13394d44dae3207b52a326c0c85a8bf87f1541f23b0d143811088497b09ab"
    ):
        raise AssertionError
    with tarfile.open(archive) as bundle:
        for name in ("src/painter.rs", "src/pipeline/blitter.rs"):
            before[ROOT / "application/vendor/tiny-skia-0.11.4" / name] = bundle.extractfile(
                "tiny-skia-0.11.4/" + name
            ).read()
    summary = json.loads(read(IMPL / "coverage-summary.json"))
    changed = []
    for path, pristine in before.items():
        actual = read(path)
        original_lines = pristine.decode().splitlines(True)
        current_lines = actual.decode().splitlines(True)
        candidates = set()
        for tag, _old_start, _old_end, new_start, new_end in difflib.SequenceMatcher(
            None, original_lines, current_lines, autojunk=False
        ).get_opcodes():
            if tag in ("insert", "replace"):
                candidates.update(range(new_start + 1, new_end + 1))
        excluded, ranges = test_only(actual.decode())
        hits = maps[str(path)]
        eligible = sorted(candidates.intersection(hits) - excluded)
        covered = [number for number in eligible if hits[number] > 0]
        result = {
            "path": str(path),
            "eligible": len(eligible),
            "covered": len(covered),
            "eligible_lines": eligible,
            "covered_lines": covered,
            "uncovered_lines": sorted(set(eligible) - set(covered)),
            "excluded_cfg_test_ranges": ranges,
            "excluded_nonexecutable_changed_lines": sorted(candidates - set(hits) - excluded),
        }
        (reported,) = [
            row for row in summary["changed_own_forks"]["files"] if row["path"] == str(path)
        ]
        for key, value in result.items():
            if not (reported[key] == value):
                raise AssertionError((path, key))
        changed.append(result)
    approved_sources = json.loads(read(IMPL / "final/build-normal-pre-inputs.json"))
    production = defaultdict(lambda: {"covered": 0, "eligible": 0})
    inline = {"covered": 0, "eligible": 0}
    files = []
    for name, hits in maps.items():
        path = Path(name)
        if not path.is_relative_to(ROOT / "application/crates") or "/src/" not in name:
            continue
        if not (name in approved_sources and ".." not in path.parts):
            raise AssertionError
        text = read(path).decode()
        excluded, ranges = test_only(text)
        eligible = set(hits) - excluded
        covered = {number for number in eligible if hits[number] > 0}
        crate = path.relative_to(ROOT / "application/crates").parts[0]
        production[crate]["eligible"] += len(eligible)
        production[crate]["covered"] += len(covered)
        inline["eligible"] += len(hits)
        inline["covered"] += sum(count > 0 for count in hits.values())
        files.append(
            {
                "path": name,
                "covered": len(covered),
                "eligible": len(eligible),
                "excluded_cfg_test_ranges": ranges,
            }
        )
    if not (dict(production) == summary["total_own_production"]["per_component"]):
        raise AssertionError
    if not (inline == summary["own_src_mapped_comparable_including_inline_tests"]):
        raise AssertionError

    def json_lines(path):
        result = defaultdict(lambda: {"covered": 0, "eligible": 0})
        per_file = {}
        data = json.loads(read(path))
        for row in data["data"][0]["files"]:
            source = Path(row["filename"])
            if source.is_relative_to(ROOT / "application/crates") and "/src/" in str(source):
                name = source.relative_to(ROOT / "application/crates").parts[0]
                values = {
                    "covered": row["summary"]["lines"]["covered"],
                    "eligible": row["summary"]["lines"]["count"],
                }
                for key, value in values.items():
                    result[name][key] += value
                per_file[str(source)] = values
        return dict(result), per_file

    current_json, current_files = json_lines(Path("/tmp/oxd14-retained-large/coverage-own.json"))
    prior_json, prior_files = json_lines(
        ROOT / "sdd/tasks/FECHAMENTO-F0-20261201/exec/coverage.json"
    )
    if not (current_json == summary["total_own_historical_json_convention"]["per_component"]):
        raise AssertionError
    if not (
        prior_json
        == summary["total_own_historical_json_convention"]["historical_baseline"]["per_component"]
    ):
        raise AssertionError
    changed_json = [
        {"path": name, "prior": prior_files.get(name), "current": current_files.get(name)}
        for name in sorted(prior_files.keys() | current_files.keys())
        if prior_files.get(name) != current_files.get(name)
    ]
    total = {
        "covered": sum(v["covered"] for v in production.values()),
        "eligible": sum(v["eligible"] for v in production.values()),
    }
    delta = {
        "covered": sum(v["covered"] for v in changed),
        "eligible": sum(v["eligible"] for v in changed),
    }
    if not (
        delta == {"covered": 646, "eligible": 767}
        and total
        == {
            "covered": 3536,
            "eligible": 5232,
        }
    ):
        raise AssertionError
    result = {
        "status": "CURRENT_COVERAGE_RECOMPOSED",
        "changed": delta,
        "changed_files": changed,
        "prior_verifier_attempt": "First exit1: own cfg(test) lexer searched too far ahead when distinguishing a field from a generic function. Corrected to inspect only the immediate item header; added a struct-field boundary self-check. No coverage/source input changed.",
        "own_production": total,
        "own_production_components": dict(production),
        "own_files": files,
        "LCOV_including_inline_tests": inline,
        "LLVM_JSON_current": current_json,
        "LLVM_JSON_prior": prior_json,
        "LLVM_JSON_file_differences": changed_json,
        "changed_target_passed": delta["covered"] / delta["eligible"] >= 0.8,
        "method": "Parse two raw LCOV exports and independently union boolean hit maps; reconstruct raw changed-line positions from own recovered pristine/archive with strict source comparison; lex comments/strings/chars and cfg(test) item ranges; recompute each eligible/covered/excluded line and per-component totals, then compare summary. Separately sum current/prior LLVM JSON line summaries.",
        "limits": "No coverage build rerun. Metrics depend on mappings, included objects/features and corpus. Production DA, DA with inline tests and JSON summary are distinct denominators; historical source/corpus changed, so percentages do not establish controlled improvement/regression. GUI and killed-child internals are not presumed covered. No 80% total target; execution coverage does not prove assertion adequacy.",
    }
    (BASE / "verification/coverage-independent.json").write_text(
        json.dumps(result, indent=2) + "\n"
    )
    print(
        json.dumps(
            {
                k: v
                for k, v in result.items()
                if k not in ("changed_files", "own_files", "LLVM_JSON_current", "LLVM_JSON_prior")
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
