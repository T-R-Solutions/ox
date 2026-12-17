import collections
import hashlib
import json
import re
from pathlib import Path

R = Path("/home/rodrigo/Projetos/ox")
OUTPUT_DIR = R / "sdd/tasks/INTEGRACAO-D14-20261202/implementation"


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


RAW_OWN = Path("/tmp/oxd14-retained-large/coverage-own.json")


def lcov(path):
    result = {}
    source = None
    for line in path.read_text().splitlines():
        if line.startswith("SF:"):
            source = line[3:]
            result.setdefault(source, {})
        elif line.startswith("DA:"):
            n, h, *_ = line[3:].split(",")
            n = int(n)
            result[source][n] = max(result[source].get(n, 0), int(h))
    return result


def mask(text):
    # Preserve offsets/newlines while masking Rust comments, strings and character literals.
    out = list(text)
    i = 0
    while i < len(text):
        start = i
        end = None
        if text.startswith("//", i):
            end = text.find("\n", i)
            end = len(text) if end < 0 else end
        elif text.startswith("/*", i):
            depth = 1
            j = i + 2
            while depth:
                if not (j < len(text)):
                    raise AssertionError
                if text.startswith("/*", j):
                    depth += 1
                    j += 2
                elif text.startswith("*/", j):
                    depth -= 1
                    j += 2
                else:
                    j += 1
            end = j
        else:
            raw = re.match(r'(?:br|r)(#*)"', text[i:])
            if raw:
                terminator = '"' + raw[1]
                j = text.find(terminator, i + len(raw[0]))
                if not (j >= 0):
                    raise AssertionError
                end = j + len(terminator)
            elif text[i] == '"':
                j = i + 1
                while j < len(text):
                    if text[j] == "\\":
                        j += 2
                    elif text[j] == '"':
                        end = j + 1
                        break
                    else:
                        j += 1
                if not (end):
                    raise AssertionError
            elif text[i] == "'":
                char = re.match(
                    r"'(?:\\(?:x[0-9a-fA-F]{2}|u\{[0-9a-fA-F_]+\}|.)|[^'\\\n])'", text[i:]
                )
                if char:
                    end = i + len(char[0])
        if end is not None:
            for j in range(start, end):
                if out[j] != "\n":
                    out[j] = " "
            i = end
        else:
            i += 1
    return "".join(out)


def test_lines(path):
    text = path.read_text()
    masked = mask(text)
    excluded = set()
    ranges = []
    for match in re.finditer(r"#\[cfg\(test\)\]", masked):
        start = match.start()
        i = match.end()
        paren = bracket = curly = 0
        block = False
        while i < len(masked):
            c = masked[i]
            if c == "(":
                paren += 1
            elif c == ")":
                paren -= 1
            elif c == "[":
                bracket += 1
            elif c == "]":
                bracket -= 1
            elif c == "{":
                curly += 1
                block = True
            elif c == "}":
                curly -= 1
                if block and curly == 0 and paren == bracket == 0:
                    i += 1
                    break
            elif c in ";," and paren == bracket == curly == 0:
                i += 1
                break
            i += 1
        a = text.count("\n", 0, start) + 1
        b = text.count("\n", 0, i) + 1
        excluded.update(range(a, b + 1))
        ranges.append([a, b])
    return excluded, ranges


maps = {}
for path in [
    OUTPUT_DIR / "coverage-own.lcov",
    OUTPUT_DIR / "coverage-renderer-direct-export.stdout",
]:
    for name, lines in lcov(path).items():
        dest = maps.setdefault(name, {})
        for n, h in lines.items():
            dest[n] = max(dest.get(n, 0), h)
changed = []
totals = collections.Counter()
for row in json.loads((OUTPUT_DIR / "impact-own-vendor-lines.json").read_text()):
    path = Path(row["path"])
    hits = maps[str(path)]
    excluded, ranges = test_lines(path)
    raw = set(row["raw_added_or_modified_lines"])
    eligible = sorted(raw & set(hits) - excluded)
    covered = [n for n in eligible if hits[n] > 0]
    uncovered = [n for n in eligible if hits[n] == 0]
    changed.append(
        {
            "path": str(path),
            "source_sha256": sha(path),
            "covered": len(covered),
            "eligible": len(eligible),
            "percent": 100 * len(covered) / len(eligible) if eligible else None,
            "eligible_lines": eligible,
            "covered_lines": covered,
            "uncovered_lines": uncovered,
            "excluded_cfg_test_ranges": ranges,
            "excluded_changed_cfg_test_lines": sorted(raw & excluded),
            "excluded_nonexecutable_changed_lines": sorted(raw - set(hits) - excluded),
            "raw_candidate_lines": len(raw),
        }
    )
    totals.update(covered=len(covered), eligible=len(eligible))
own = []
for name, hits in sorted(maps.items()):
    p = Path(name)
    if not p.is_relative_to(R / "application/crates") or "/src/" not in name:
        continue
    excluded, ranges = test_lines(p)
    eligible = sorted(set(hits) - excluded)
    covered = [n for n in eligible if hits[n] > 0]
    own.append(
        {
            "path": name,
            "source_sha256": sha(p),
            "eligible": len(eligible),
            "covered": len(covered),
            "excluded_cfg_test_ranges": ranges,
            "uncovered_lines": [n for n in eligible if hits[n] == 0],
            "all_src_mapped_lines_including_cfg_test": len(hits),
            "covered_src_mapped_lines_including_cfg_test": sum(h > 0 for h in hits.values()),
        }
    )
owncovered = sum(v["covered"] for v in own)
owneligible = sum(v["eligible"] for v in own)
result = {
    "metric": "LLVM source-mapped executable lines (LCOV DA); boolean hit union across workspace objects and direct renderer test object; conservative raw added/modified byte-lines against exact pristine intersected with DA; cfg(test)items excluded explicitly.",
    "tool": "cargo-llvm-cov0.9.1; pinned rustc1.99.1 LLVM tools",
    "changed_own_forks": {
        "covered": totals["covered"],
        "eligible": totals["eligible"],
        "percent": 100 * totals["covered"] / totals["eligible"],
        "target_percent": 80,
        "files": changed,
    },
    "total_own_production": {
        "covered": owncovered,
        "eligible": owneligible,
        "percent": 100 * owncovered / owneligible,
        "files": own,
        "scope": "16own crates; production src only, excludes inline cfg(test), tests/, examples/fixtures, all pristine thirdparty code. No80%total target.",
    },
    "own_src_mapped_comparable_including_inline_tests": {
        "covered": sum(v["covered_src_mapped_lines_including_cfg_test"] for v in own),
        "eligible": sum(v["all_src_mapped_lines_including_cfg_test"] for v in own),
    },
    "retained_raw": [
        {"path": str(p), "sha256": sha(p), "bytes": p.stat().st_size}
        for p in [
            OUTPUT_DIR / "coverage-own.lcov",
            OUTPUT_DIR / "coverage-renderer-direct-export.stdout",
            RAW_OWN,
        ]
    ],
    "limits": [
        "Graphical desktop tests are not executed by coverage; final GUI journeys have separate observed evidence.",
        "Coverage is execution, not assertion adequacy. Direct renderer export is necessary because default report omitted excluded dependency test object; empty --dep-coverage report is preserved as limitation.",
        "No upstream source or tests altered for coverage; initial all-dependency cfgcoverage failed on tiny-xlib nightly-only attribute and is preserved.",
    ],
}
(OUTPUT_DIR / "coverage-summary.json").write_text(json.dumps(result, indent=2) + "\n")
historical = json.loads((R / "sdd/tasks/FECHAMENTO-F0-20261201/exec/coverage.json").read_text())
current = json.loads(RAW_OWN.read_text())


def components(export):
    values = collections.defaultdict(lambda: {"covered": 0, "eligible": 0})
    for f in export["data"][0]["files"]:
        p = Path(f["filename"])
        if not p.is_relative_to(R / "application/crates") or "/src/" not in str(p):
            continue
        name = p.parts[p.parts.index("crates") + 1]
        values[name]["covered"] += f["summary"]["lines"]["covered"]
        values[name]["eligible"] += f["summary"]["lines"]["count"]
    return dict(values)


old = components(historical)
new = components(current)
production = collections.defaultdict(lambda: {"covered": 0, "eligible": 0})
for f in own:
    p = Path(f["path"])
    name = p.parts[p.parts.index("crates") + 1]
    production[name]["covered"] += f["covered"]
    production[name]["eligible"] += f["eligible"]
result["total_own_historical_json_convention"] = {
    "covered": sum(v["covered"] for v in new.values()),
    "eligible": sum(v["eligible"] for v in new.values()),
    "per_component": new,
    "historical_baseline": {
        "covered": sum(v["covered"] for v in old.values()),
        "eligible": sum(v["eligible"] for v in old.values()),
        "per_component": old,
        "path": str(R / "sdd/tasks/FECHAMENTO-F0-20261201/exec/coverage.json"),
    },
    "definition": "Same prior convention: LLVM JSON per-file summary.lines totals for first-party src, including inline cfg(test) mappings, excludes external tests/examples and vendors. This differs from LCOV DA eligible-line production metric. Source/corpus changed, so this is not a controlled performance/regression comparison.",
}
result["total_own_production"]["per_component"] = dict(production)
result["components_without_mapped_executable_lines"] = [
    p.parent.name
    for p in (R / "application/crates").glob("*/Cargo.toml")
    if p.parent.name not in new
]
(OUTPUT_DIR / "coverage-summary.json").write_text(json.dumps(result, indent=2) + "\n")
print(
    "changed",
    totals["covered"],
    totals["eligible"],
    result["changed_own_forks"]["percent"],
    "ownproduction",
    owncovered,
    owneligible,
)
for r in changed:
    print(Path(r["path"]).name, r["covered"], r["eligible"], r["uncovered_lines"])
