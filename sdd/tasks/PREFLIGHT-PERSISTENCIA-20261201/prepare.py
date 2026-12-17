#!/usr/bin/env python3
"""Fixed-scope offline fixture preparation. Never executes historical programs.

Run from repository root. Existing historical/raw bytes must match, never overwrite.
Generated reports are deterministic and fail on concurrent/unexpected changes.
"""

import hashlib
import json
import os as os
import re
import subprocess
from pathlib import Path

ROOT = Path("/home/rodrigo/Projetos/ox")
TASK = ROOT / "sdd/tasks/PREFLIGHT-PERSISTENCIA-20261201"
BUILD = ROOT / ".local/build/persistence-experiment-preflight-20261201"
OLD = "docs/validation/persistence-preflight-20261105/"
FILES = (
    "Cargo.toml",
    "Cargo.lock",
    "M0.json",
    "M1.json",
    "M32.json",
    "ML.json",
    "expected-cases.json",
    "revalidation.json",
    "migration-v0.json",
    "migration-v1.json",
    "migration-v2.json",
    "migration-expected.json",
    "admission.json",
    "fixture-hashes.json",
    "native-source.json",
    "resolved-dependencies.json",
    "fixture-authoring.py.txt",
    "successor/review.md",
    "successor/licenses.json",
    "successor/resolved-features.json",
)
PROTOCOL = "sdd/features/product-local-persistence/experiment-protocol.md"


def sha(data):
    return hashlib.sha256(data).hexdigest()


def safe(path):
    # Do not follow links at any existing component, including output ancestors.
    if not (path.is_absolute()):
        raise AssertionError
    for component in (path, *path.parents):
        if component.is_symlink():
            raise ValueError(f"symlink forbidden: {component}")
    return path


def preserve(path, data):
    safe(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        if not (path.read_bytes() == data):
            raise AssertionError(f"preserve unexpected bytes: {path}")
    else:
        with path.open("xb") as out:
            out.write(data)


def output(name, value):
    data = (json.dumps(value, indent=2, ensure_ascii=False) + "\n").encode()
    preserve(TASK / name, data)


def load(name):
    return json.loads((TASK / "historical" / name).read_bytes())


def main():
    if not (Path.cwd() == ROOT):
        raise AssertionError
    historic = []
    for file in (*FILES, PROTOCOL):
        source = file if file == PROTOCOL else OLD + file
        result = subprocess.run(
            ["/usr/bin/git", "show", "ea3cf0f:" + source], cwd=ROOT, check=True, stdout=subprocess.PIPE
        )
        dest = TASK / "historical" / (Path(PROTOCOL).name if file == PROTOCOL else file)
        preserve(dest, result.stdout)
        historic.append(
            dict(
                source="ea3cf0f:" + source,
                path=str(dest.relative_to(ROOT)),
                bytes=len(result.stdout),
                sha256=sha(result.stdout),
            )
        )
    output("historical-inputs.json", historic)
    raw = [r for r in load("fixture-hashes.json") if r["path"].endswith(".bin")]
    if not (len(raw) == 83):
        raise AssertionError
    binding = []
    for r in raw:
        name = Path(r["path"]).name
        if name == "oracle.bin":
            data = safe(Path("/usr/bin/true")).read_bytes()
        else:
            match = re.fullmatch(r"(M1|M32|ML)-V(\d+)-P(\d+)-(before|after)\.bin", name)
            if not (match):
                raise AssertionError(name)
            i, k = int(match[2]), int(match[3])
            period = bytes((i + k - 1 + j) % 251 for j in range(251))
            data = (period * ((r["bytes"] + 250) // 251))[: r["bytes"]]
        if not (len(data) == r["bytes"] and sha(data) == r["sha256"]):
            raise AssertionError(name)
        target = BUILD / "raw" / name
        preserve(target, data)
        binding.append(
            dict(
                historical_path=r["path"],
                path=str(target.relative_to(ROOT)),
                bytes=len(data),
                sha256=sha(data),
            )
        )
    if not (sum(r["bytes"] for r in binding) == 126130608):
        raise AssertionError
    output("raw-binding.json", binding)
    # The historical paths remain data. All accesses use the explicit new binding.
    references = []
    for corpus in ("M0", "M1", "M32", "ML"):
        m = load(corpus + ".json")
        by_id = {}
        for table in (
            "tasks",
            "attempts",
            "checks",
            "operations",
            "observations",
            "dispositions",
            "payloads",
        ):
            ids = [v["id"] for v in m[table]]
            if not (len(ids) == len(set(ids))):
                raise AssertionError((corpus, table))
            by_id[table] = {v["id"]: v for v in m[table]}

        def ref(table, value, by_id=by_id, corpus=corpus):
            if value not in by_id[table]:
                raise AssertionError((corpus, table, value))

        for a in m["attempts"]:
            ref("tasks", a["task_id"])
        for check in m["checks"]:
            ref("payloads", check["executable_payload_id"])
        for op in m["operations"]:
            payload = op["payload"]
            if not (
                sha(json.dumps(payload, sort_keys=True, separators=(",", ":")).encode())
                == op["payload_sha256"]
            ):
                raise AssertionError
            for field, table in (
                ("task_id", "tasks"),
                ("attempt_id", "attempts"),
                ("check_id", "checks"),
                ("intent_id", "operations"),
            ):
                if field in payload:
                    ref(table, payload[field])
        for obs in m["observations"]:
            for field, table in (
                ("attempt_id", "attempts"),
                ("intent_id", "operations"),
                ("check_id", "checks"),
            ):
                ref(table, obs[field])
            for e in obs["evidence"]:
                ref("payloads", e["payload_id"])
            for value in obs["oracle_captures"].values():
                if isinstance(value, str):
                    ref("payloads", value)
        for d in m["dispositions"]:
            if not (d["execution"] == {"tag": "absent"} and d["reason"].strip()):
                raise AssertionError
            ref("checks", d["check_id"])
            ref("attempts", d["attempt_id"])
        for p in m["payloads"]:
            current = next(b for b in binding if Path(b["path"]).name == p["id"])
            if not (p["sha256"] == current["sha256"] and p["length"] == current["bytes"]):
                raise AssertionError
        for ack in m["ack_sequence"]:
            ref("operations", ack["operation_id"])
        references.append(
            dict(
                corpus=corpus,
                tables={k: len(v) for k, v in by_id.items()},
                reference_check="passed",
                operation_payload_hashes="passed",
                states=m["expected_current"],
            )
        )
    output("references.json", references)
    cases = load("expected-cases.json")
    if not (len(cases["cases"]) == 54):
        raise AssertionError
    oracles = {
        "E01": ["M0.json", "M1.json", "M32.json", "ML.json"],
        "E02": ["expected-cases.json"],
        "E03": ["fixture-hashes.json", "expected-cases.json"],
        "E04": ["revalidation.json"],
        "E05": ["migration-expected.json"],
        "E06": ["fixture-hashes.json", "expected-cases.json"],
        "E07": ["admission.json", "expected-cases.json"],
        "E08": ["expected-cases.json"],
    }
    barriers = {
        "B0": "before intent",
        "B1": "durable intent acknowledged",
        "B2": "external effect counter observed",
        "B3": "before observation commit",
        "B4": "successful internal observation commit returned; before reply",
        "B5": "supervisor observed observation reply",
    }
    rows = []
    for c in cases["cases"]:
        e, v = c["case"], c["variant"]
        gaps = [
            "candidate encoders and independent executable effect/ack supervisor not implemented; no trials before F0 and freeze review"
        ]
        if e == "E02":
            gaps += [
                "candidate-specific physical hook mapping and independent effect/ack binaries missing"
            ]
        if e == "E03":
            gaps += ["physical structure offsets/cuts and damaged-byte retention not exercised"]
        if e == "E04":
            gaps += [
                "all checks share oracle.bin; oracle mutation must invalidate all including dispositions; current decoder/revalidation not exercised"
            ]
        if e == "E05":
            gaps += [
                "v0 is header-only synthetic conversion; v2 unsupported sentinel, no historical Ox migration proof"
            ]
        if e == "E06":
            gaps += [
                "backup pin/copy/advance barrier hooks and independent restore executable absent"
            ]
        if e == "E07":
            gaps += [
                "same Iced error shell and native X11/Wayland graphical evidence absent; heartbeat alone insufficient"
            ]
            if v.startswith("logical_"):
                gaps += [
                    "arithmetic boundary vectors only; concrete retained-prefix/before/after file fixtures missing"
                ]
            if "enospc_real" in v:
                gaps += [
                    "not authorized: separate bounded disposable filesystem grant required; no mount or host filling"
                ]
            if v == "enospc_simulated":
                gaps += ["injected write error is simulated, does not establish real ENOSPC"]
        if e == "E08":
            gaps += [
                "two real processes, interprocess lease, no-effect loser and duplicate/conflict counters not exercised"
            ]
        row = dict(
            c,
            owner="future paired-experiment implementer; independent reviewer before run",
            fixture=oracles[e],
            independent_oracle=oracles[e],
            barrier=barriers.get(
                v, "deterministic readiness hooks required for this variant; no sleeps"
            ),
            corpus_coverage={
                x: (
                    "listed; empty-cut operation fixtures still required"
                    if x == "M0"
                    else "listed; variant operation fixtures still required"
                )
                for x in ("M0", "M1", "M32", "ML")
            },
            coverage_missing=gaps,
            execution="NOT EXECUTED",
        )
        if e in ("E01", "E03", "E04") and v != "roundtrip":
            row["corpus_coverage"]["M0"] = (
                "conditional exclusion: no populated record/payload to mutate; empty malformed-operation fixture must be separately frozen or justified inapplicable"
            )
        if v == "B4":
            row["oracle_clarification"] = (
                "Concrete expected-cases.json requires [1] after successful commit returned internally. Protocol prose also allows absent-or-whole B3/B4. Use the concrete B4 boundary and [1]; review and freeze this clarification and physical successful-return hook before trials. Do not silently weaken the expected JSON."
            )
        rows.append(row)
    output(
        "cases.json",
        dict(
            source="ea3cf0f:" + OLD + "expected-cases.json",
            cases=rows,
            schedule=cases["schedule"],
            counter_contract=cases["counter_contract"],
            exclusions=[
                "OS crash",
                "power loss",
                "hostile writers",
                "remote sync",
                "real ENOSPC without separate authorization",
            ],
            independence="historical fixtures authored before candidates; synthetic histories are not outcomes of /usr/bin/true",
        ),
    )
    print(
        "prepared: 21 exact historical blobs, 83 raw binaries / 126130608 bytes, 4 corpus reference checks, 54 case rows; no candidate/build/trial"
    )


if __name__ == "__main__":
    main()
