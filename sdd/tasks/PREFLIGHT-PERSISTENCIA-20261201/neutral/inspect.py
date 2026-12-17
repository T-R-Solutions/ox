#!/usr/bin/env python3
"""Read/reconcile observed neutral outputs and concrete admission identities.

No Engine, candidate or child execution. Retain small raw files in task for review.
"""

import hashlib
import json
from pathlib import Path

from supervisor import BUILD, CASES, ROOT, safe

TASK = ROOT / "sdd/tasks/PREFLIGHT-PERSISTENCIA-20261201/neutral"
OBSERVATION = "neutral-20261201-01"


def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as source:
        while chunk := source.read(1024 * 1024):
            h.update(chunk)
    return h.hexdigest()


def main():
    manifest = json.loads((TASK / "admission-manifest.json").read_bytes())
    checked = {}

    def observe(ref):
        p = safe(Path(ref["path"]))
        if not (p.is_file()):
            raise AssertionError
        if p not in checked:
            checked[p] = dict(path=str(p), bytes=p.stat().st_size, sha256=digest(p))
        if not (checked[p]["bytes"] == ref["bytes"] and checked[p]["sha256"] == ref["sha256"]):
            raise AssertionError
        return ref["bytes"]

    observe(manifest["oracle"])
    admission = []
    for vector in manifest["vectors"]:
        captures = [o[phase] for o in vector["observations"] for phase in ("before", "after")]

        def charge(capture):
            oracle = observe(capture["oracle_capture"])
            sizes = [observe(i) for i in capture["inputs"]]
            if not (all(n <= 16 * 1024 * 1024 for n in sizes)):
                raise AssertionError
            total = oracle + sum(sizes)
            if not (total <= 32 * 1024 * 1024 and total == capture["logical_charge_bytes"]):
                raise AssertionError
            return total

        retained = sum(charge(c) for c in captures)
        before = charge(vector["new_before"])
        reservation = vector["reserved_after_bytes"]
        total = retained + before + reservation
        extra = 1 if vector["id"] == "plus_one" else 0
        if not (len(captures) == 4 and retained == 64 * 1024 * 1024 + extra):
            raise AssertionError
        if not (before == reservation == 32 * 1024 * 1024):
            raise AssertionError
        if not (total == 128 * 1024 * 1024 + extra == vector["admission_total_bytes"]):
            raise AssertionError
        if not (vector["expected"] == ("refuse-before-effect" if extra else "admit")):
            raise AssertionError
        admission.append(
            dict(
                id=vector["id"],
                retained=retained,
                before=before,
                reservation=reservation,
                total=total,
                expected=vector["expected"],
                executed_by_engine=False,
            )
        )
    run = safe(BUILD / "runs" / OBSERVATION)
    result = json.loads((run / "results.json").read_bytes())
    cases = []
    archive = []
    for spec, observed in zip(CASES, result["cases"], strict=True):
        name, _, code, count = spec
        if not (observed["case"] == name and observed["exit"] == code):
            raise AssertionError
        if not (observed["effect_count"] == observed["effect_observed_ack_count"] == count):
            raise AssertionError
        if not (observed["candidate_commit_ack_count"] == 0 and not observed["restarted"]):
            raise AssertionError
        events = [
            json.loads(line) for line in (run / (name + "-events.jsonl")).read_bytes().splitlines()
        ]
        if not ([e["sequence"] for e in events] == list(range(1, len(events) + 1))):
            raise AssertionError
        if not (
            any(e["kind"] == "before_admission_effect_count" and e["count"] == 0 for e in events)
        ):
            raise AssertionError
        if not (
            events[-1]["kind"] == "after_death_reconciliation"
            and events[-1]["effect_count"] == count
        ):
            raise AssertionError
        effects = [
            json.loads(line) for line in (run / (name + "-effects.jsonl")).read_bytes().splitlines()
        ]
        if not (len(effects) == count):
            raise AssertionError
        for row in effects:
            if not (digest(safe(Path(row["path"]))) == row["sha256"]):
                raise AssertionError
        cases.append(
            dict(case=name, exit=code, effects=count, reconciled_after_death=True, commit_acks=0)
        )
    # Only tiny files of this exact run, retained with source hashes and raw bytes.
    for p in sorted(run.iterdir()):
        if p.is_file():
            if not (p.stat().st_size <= 1024 * 1024):
                raise AssertionError
            data = p.read_bytes()
            dest = TASK / "observations" / OBSERVATION / "supervisor" / p.name
            dest.parent.mkdir(parents=True, exist_ok=True)
            if dest.exists():
                if not (dest.read_bytes() == data):
                    raise AssertionError
            else:
                with dest.open("xb") as output:
                    output.write(data)
            archive.append(
                dict(
                    source=str(p),
                    path=str(dest),
                    bytes=len(data),
                    sha256=hashlib.sha256(data).hexdigest(),
                )
            )
    report = dict(
        cases=cases,
        admission=admission,
        checked_files=list(checked.values()),
        supervisor_archive=archive,
        result="passed",
        limits="real neutral process/file effects and concrete input accounting; no Engine/candidate/database acceptance",
    )
    path = TASK / "observations" / OBSERVATION / "inspection.json"
    data = (json.dumps(report, indent=2) + "\n").encode()
    if path.exists():
        if not (path.read_bytes() == data):
            raise AssertionError
    else:
        with path.open("xb") as output:
            output.write(data)
    print(
        "PASS: 6 real neutral process cases reconciled; 2 concrete admission vectors and all physical identities checked; no Engine/candidate execution"
    )


if __name__ == "__main__":
    main()
