#!/usr/bin/env python3
"""Prepare concrete immutable admission inputs after coordination signal.

No Engine or candidate execution. Oracle is the actually compiled neutral fixture.
Repeated snapshot occurrences are charged independently even when bytes are reused.
"""

import hashlib
import json
import os
from pathlib import Path

from supervisor import BUILD, FIXTURE, ROOT, safe

MIB = 1024 * 1024
CAP = 4 * 1024 * MIB
PREFLIGHT = BUILD.parent


def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as source:
        while chunk := source.read(MIB):
            h.update(chunk)
    return h.hexdigest()


def allocation():
    total = 0
    # Only the explicitly owned preflight build. No links or traversal outside it.
    for directory, dirs, files in os.walk(PREFLIGHT, followlinks=False):
        for name in (*dirs, *files):
            p = Path(directory) / name
            if p.is_symlink():
                raise ValueError(f"owned build contains symlink: {p}")
        for name in files:
            total += (Path(directory) / name).stat().st_size
    return total


def materialize(path, length, offset):
    safe(path)
    period = bytes((offset + j) % 251 for j in range(251))
    block = period * 4096
    expected = hashlib.sha256()
    remaining = length
    # Chunk is an exact multiple of the 251-byte period.
    while remaining:
        part = block[: min(len(block), remaining)]
        expected.update(part)
        remaining -= len(part)
    expected = expected.hexdigest()
    if path.exists():
        if not (path.stat().st_size == length and digest(path) == expected):
            raise AssertionError
    else:
        if allocation() + length > CAP:
            raise RuntimeError("4 GiB preflight cap; preserve existing bytes and stop")
        with path.open("xb") as output:
            remaining = length
            while remaining:
                part = block[: min(len(block), remaining)]
                output.write(part)
                remaining -= len(part)
            output.flush()
            os.fsync(output.fileno())
        if not (digest(path) == expected):
            raise AssertionError
    return dict(path=str(path), bytes=length, sha256=expected)


def main():
    oracle = safe(FIXTURE)
    oracle_size = oracle.stat().st_size
    if not (0 < oracle_size < 16 * MIB):
        raise AssertionError
    area = safe(BUILD / "admission")
    area.mkdir(parents=True, exist_ok=True)
    regular = materialize(area / "snapshot-input.bin", 16 * MIB - oracle_size, 11)
    plus_one = materialize(area / "snapshot-input-plus-one.bin", 16 * MIB - oracle_size + 1, 11)
    full = materialize(area / "new-before-input-one.bin", 16 * MIB, 37)
    oracle_ref = dict(path=str(oracle), bytes=oracle_size, sha256=digest(oracle))

    def capture(identity, inputs):
        charge = oracle_size + sum(v["bytes"] for v in inputs)
        if not (charge <= 32 * MIB and all(v["bytes"] <= 16 * MIB for v in inputs)):
            raise AssertionError
        return dict(
            id=identity,
            oracle_capture=dict(oracle_ref),
            inputs=inputs,
            logical_charge_bytes=charge,
            reused_bytes_still_charged=True,
        )

    vectors = []
    for variant in ("equal", "plus_one"):
        observations = []
        for i in (1, 2):
            observations.append(
                dict(
                    id=f"A{i}",
                    before=capture(f"{variant}-A{i}-before", [regular]),
                    after=capture(
                        f"{variant}-A{i}-after",
                        [plus_one if variant == "plus_one" and i == 2 else regular],
                    ),
                )
            )
        retained = sum(
            v[phase]["logical_charge_bytes"] for v in observations for phase in ("before", "after")
        )
        new_before = capture(f"{variant}-new-before", [full, regular])
        reserved_after = 32 * MIB
        total = retained + new_before["logical_charge_bytes"] + reserved_after
        if not (retained == 64 * MIB + (variant == "plus_one")):
            raise AssertionError
        if not (new_before["logical_charge_bytes"] == 32 * MIB):
            raise AssertionError
        if not (total == 128 * MIB + (variant == "plus_one")):
            raise AssertionError
        vectors.append(
            dict(
                id=variant,
                observations=observations,
                retained_logical_bytes=retained,
                new_before=new_before,
                reserved_after_bytes=reserved_after,
                admission_total_bytes=total,
                limit_bytes=128 * MIB,
                expected="admit" if variant == "equal" else "refuse-before-effect",
                execution="NOT EXECUTED BY ENGINE/CANDIDATE; input recipe and concrete byte identities only",
            )
        )
    report = dict(
        oracle=oracle_ref,
        vectors=vectors,
        distinct_raw_files=[regular, plus_one, full],
        physical_distinct_raw_bytes=sum(v["bytes"] for v in (regular, plus_one, full)),
        accounting="oracle charged in each snapshot occurrence; reuse never reduces logical retained cost; after is a 32MiB reservation, not a fabricated capture",
        scope="prepared admission input, not Engine/candidate execution or acceptance",
    )
    target = ROOT / "sdd/tasks/PREFLIGHT-PERSISTENCIA-20261201/neutral/admission-manifest.json"
    data = (json.dumps(report, indent=2) + "\n").encode()
    if target.exists():
        if not (target.read_bytes() == data):
            raise AssertionError
    else:
        with target.open("xb") as output:
            output.write(data)
    print(
        json.dumps(
            dict(
                vectors=2,
                total_equal=128 * MIB,
                total_plus_one=128 * MIB + 1,
                oracle_bytes=oracle_size,
            )
        )
    )


if __name__ == "__main__":
    main()
