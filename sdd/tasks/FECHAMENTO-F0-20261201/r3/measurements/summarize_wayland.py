#!/usr/bin/env python3
"""Recompute explicitly named stable Wayland corpus without executing GUI."""

import hashlib
import json
import sys
from pathlib import Path

OUT = Path(__file__).resolve().parent
TMP = Path("/tmp/ox-f0-r3-gui-bFCjJJtX")
CANON = OUT.parent / "gui"


def read(p):
    if not (p.is_relative_to(TMP) or p.is_relative_to(CANON)):
        raise AssertionError
    for x in [p, *p.parents]:
        if not (not x.is_symlink()):
            raise AssertionError(x)
    return p.read_bytes()


def main():
    source, directory = map(lambda s: Path(s).absolute(), sys.argv[1:])
    raw = read(source)
    budget = json.loads(raw)
    inputs = [dict(path=str(source), sha256=hashlib.sha256(raw).hexdigest())]
    cells = []
    for expected in budget:
        folder = directory / expected["cell"]
        sample = read(folder / "samples.json")
        client = read(folder / "client.log")
        for name, value in [("samples.json", sample), ("client.log", client)]:
            inputs.append(dict(path=str(folder / name), sha256=hashlib.sha256(value).hexdigest()))
        data = json.loads(sample)
        frames = [
            dict(p.split("=", 1) for p in line.split()[1:] if "=" in p)
            for line in client.decode().splitlines()
            if line.startswith("OX_F0_CLIENT_FRAME ")
        ]
        response = [(r["observed_ns"] - r["start_ns"]) / 1e6 for r in data["response"]]
        if not (response == [r["response_ms"] for r in data["response"]]):
            raise AssertionError
        correlated = [
            [
                f
                for f in frames
                if int(f["pid"]) == data["pid"]
                and r["start_unix_ns"] <= int(f["unix_ns"]) <= r["observed_unix_ns"] + 2000000
            ]
            for r in data["response"]
        ]
        frame = max(float(f["elapsed_ms"]) for group in correlated for f in group)
        peak = max(x[1] for x in data["rss_samples_kib"])
        cpu = [c["ticks"] / c["clock_hz"] / c["wall_s"] * 100 for c in data["idle_cpu"]]
        maximum = max(response)
        if not (
            maximum == expected["max_response_ms"]
            and frame == expected["max_frame_ms"]
            and (peak == expected["max_rss_kib"])
        ):
            raise AssertionError
        checks = dict(
            observed=data["outcome"] == "observed",
            warmups=len(data["warmups"]) == 3,
            samples=len(response) == 20,
            response=maximum <= 120,
            frame=frame <= 125,
            correlated=all(correlated),
            frames_success=all(f["success"] == "true" for group in correlated for f in group),
            rss=peak <= 65536,
            cpu=len(cpu) == 3
            and all(c["wall_s"] >= 10 for c in data["idle_cpu"])
            and all(n <= 5 for n in cpu),
        )
        cells.append(
            dict(
                cell=expected["cell"],
                samples=len(response),
                warmups=len(data["warmups"]),
                cpu_windows=len(cpu),
                max_response_ms=maximum,
                max_client_frame_ms=frame,
                peak_rss_kib=peak,
                cpu_percent_one_core=cpu,
                checks=checks,
                passed=all(checks.values()),
            )
        )
    result = dict(
        source=str(source),
        inputs=inputs,
        cells=cells,
        passed=all(c["passed"] for c in cells),
        passed_cells=sum(c["passed"] for c in cells),
        observed_cells=len(cells),
        maxima=dict(
            response_ms=max(c["max_response_ms"] for c in cells),
            frame_ms=max(c["max_client_frame_ms"] for c in cells),
            rss_kib=max(c["peak_rss_kib"] for c in cells),
            cpu_percent_one_core=max(n for c in cells for n in c["cpu_percent_one_core"]),
        ),
        limits="Recomposes monotonic response timestamps, emitted frame timers, RSS/CPU samples and file hashes; GUI observation and functional preservation stay separate.",
    )
    (OUT / "C-wayland-summary.json").write_text(json.dumps(result, indent=2) + "\n")
    print(
        json.dumps({k: result[k] for k in ["passed", "passed_cells", "observed_cells", "maxima"]})
    )


if __name__ == "__main__":
    main()
