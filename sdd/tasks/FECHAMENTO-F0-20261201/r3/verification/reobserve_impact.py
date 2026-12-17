"""Reobserve explicitly named product sources supporting backend/history impact."""

import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
CANONICAL = Path("/home/rodrigo/Projetos/ox/application")
BASE = Path("/tmp/ox-f0-client-20261201-nflmesyc/application")
ROOT = Path("/tmp/ox-f0-r3-candidate-0v4c_8ho")


def sha(path):
    if not (all(not part.is_symlink() for part in [path, *path.parents])):
        raise AssertionError
    return hashlib.sha256(path.read_bytes()).hexdigest()


def observe():
    report = json.loads((HERE.parent / "backend-history/impact.json").read_text())
    bindings = json.loads((HERE.parent / "candidate/canonical-binding.json").read_text())
    differences = []
    for row in bindings:
        relative = Path(row["relative"])
        if not (not relative.is_absolute() and ".." not in relative.parts):
            raise AssertionError
        if not (Path(row["path"]) == CANONICAL / relative):
            raise AssertionError
        if not (sha(CANONICAL / relative) == row["canonical_sha256"]):
            raise AssertionError
        if not (sha(BASE / relative) == row["baseline_clone_sha256"]):
            raise AssertionError
        for variant in "ABC":
            if not (sha(ROOT / variant / "application" / relative) == row["variants"][variant]):
                raise AssertionError
        if (
            row["canonical_sha256"] != row["baseline_clone_sha256"]
            or len(set(row["variants"].values()) | {row["canonical_sha256"]}) > 1
        ):
            differences.append(str(relative))
    for row in report["sources"]:
        relative = Path(row["relative"])
        if not (not relative.is_absolute() and ".." not in relative.parts):
            raise AssertionError
        if not (Path(row["path"]) == CANONICAL / relative):
            raise AssertionError
        baseline = sha(BASE / relative)
        if not (
            baseline
            == row["baseline_clone_sha256"]
            == sha(CANONICAL / relative)
            == row["canonical_sha256"]
        ):
            raise AssertionError
        for variant in "ABC":
            if not (
                sha(ROOT / variant / "application" / relative)
                == baseline
                == row["variants"][variant]
            ):
                raise AssertionError
    return {
        "status": "PASS_SOURCE_BINDING",
        "source_paths_reobserved": len(report["sources"]),
        "canonical_bindings_reobserved": len(bindings),
        "instrumental_or_configuration_differences": differences,
        "method": "Recomputed each explicitly allowlisted canonical/baseline/A/B/C source hash and compared all copies.",
        "impact_review": "history_measure imports ox_verification/std; f0_measure uses Controller/EvidenceState plus runtime and verification, without renderer event loop. Active graph unchanged except renderer identity.",
        "limits": [
            "Source/dependency impact supports preserving original backend/history observations as permitted by T-19.",
            "No candidate backend/history timing or RSS replay; prior corpus executables not proven byte-identical.",
            "Not an updated GUI measurement, coverage measurement or claim of universal absence of indirect performance effects.",
        ],
    }


if __name__ == "__main__":
    print(json.dumps(observe(), indent=2))
