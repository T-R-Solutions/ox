"""Independent read-only recomposition; writes only this verification directory."""

import collections
import csv
import hashlib
import json
import re
from pathlib import Path

ROOT = Path("/home/rodrigo/Projetos/ox")
TASK = ROOT / "sdd/tasks/FECHAMENTO-F0-20261201"
OUT = TASK / "verification"


def read(path):
    path = Path(path)
    if not (
        path.is_relative_to(TASK)
        or path.is_relative_to(ROOT / "application/crates")
        or path.is_relative_to(ROOT / "application/vendor/cryoglyph-0.1.0")
        or path.is_relative_to(ROOT / "application/vendor/png-0.18.1")
        or (
            path
            in [
                ROOT / "application/Cargo.toml",
                ROOT / "application/Cargo.lock",
                ROOT / "application/rust-toolchain.toml",
            ]
        )
    ):
        raise AssertionError(path)
    if not (path.resolve() == path.absolute()):
        raise AssertionError(path)
    return path.read_bytes()


def data(name):
    return json.loads(read(TASK / name))


report = {}
rejected_markers = []
before, after = data("exec/sources-before.json"), data("exec/sources-summary.json")
report["baseline_changes"] = [
    p for p in sorted(before.keys() | after.keys()) if before.get(p) != after.get(p)
]
report["current_source_mismatches_to_backend"] = [
    p for p, digest in after.items() if hashlib.sha256(read(ROOT / p)).hexdigest() != digest
]
report["source_manifest_entries"] = len(after)

rows = list(csv.DictReader(read(TASK / "exec/backend-measure.log").decode().splitlines()))
maxima = {k: max(float(r[k]) for r in rows) for k in rows[0] if k != "iteration"}


def rss(p):
    return int(
        re.search("Maximum resident set size \\(kbytes\\): (\\d+)", read(TASK / p).decode())[1]
    )


report["backend"] = dict(
    samples=len(rows),
    iterations=[int(r["iteration"]) for r in rows],
    maxima_ms=maxima,
    rss_kib=rss("exec/backend-time.log"),
)
summary = data("exec/backend-summary.json")
if not (maxima == summary["maxima_ms"] and len(rows) == summary["samples"]):
    raise AssertionError
report["history"] = [
    dict(
        log=read(TASK / f"exec/history-{i}.log").decode().strip(),
        rss_kib=rss(f"exec/history-{i}-time.log"),
    )
    for i in range(3)
]
if not ([x["rss_kib"] for x in report["history"]] == summary["history_peak_rss_kib"]):
    raise AssertionError

coverage = data("exec/coverage.json")["data"][0]
components = collections.defaultdict(lambda: [0, 0])
for f in coverage["files"]:
    if not (f["filename"].startswith(str(ROOT / "application/crates/"))):
        raise AssertionError(f["filename"])
    name = Path(f["filename"]).relative_to(ROOT / "application/crates").parts[0]
    components[name][0] += f["summary"]["lines"]["covered"]
    components[name][1] += f["summary"]["lines"]["count"]
report["coverage_components"] = dict(components)
total = [sum(c[i] for c in components.values()) for i in (0, 1)]
if not (total == [5318, 7156]):
    raise AssertionError
if not (total == [coverage["totals"]["lines"]["covered"], coverage["totals"]["lines"]["count"]]):
    raise AssertionError
report["coverage_total"] = total
diff = read(TASK / "exec/f0_measure.after.diff").decode()
added = []
line = None
for text in diff.splitlines():
    if text.startswith("@@"):
        line = int(re.search(r"\+(\d+)", text)[1])
    elif line is not None and text.startswith("+"):
        added.append(line)
        line += 1
    elif line is not None and not text.startswith(("-", "\\")):
        line += 1
counts = {}
for text in read(TASK / "exec/coverage-changed.lcov").decode().splitlines():
    if text.startswith("DA:"):
        n, c, *_ = text[3:].split(",")
        counts[int(n)] = int(c)
report["changed_instrument"] = dict(
    added=len(added),
    executable=sum(n in counts for n in added),
    covered=sum(counts.get(n, 0) > 0 for n in added),
    unmapped=[n for n in added if n not in counts],
)
if not (
    report["changed_instrument"]["executable"] == report["changed_instrument"]["covered"] == 35
):
    raise AssertionError


def markers(text, name):
    records = []
    for line in text.splitlines():
        if line.startswith(name + " "):
            fields = dict(re.findall(r"(\w+)=(.*?)(?= \w+=|$)", line[len(name) + 1 :]))
            if name == "OX_F0_CLIENT_FRAME" and not all(
                k in fields
                for k in (
                    "pid",
                    "unix_ns",
                    "elapsed_ms",
                    "physical_width",
                    "physical_height",
                    "logical_width",
                    "logical_height",
                    "scale",
                    "success",
                )
            ):
                rejected_markers.append(line)
                continue
            records.append(fields)
    return records


wayland = []
summaries = data("gui/matrix-3650a321/summary.json")
for scale in (100, 150, 200):
    for size in ("640x480", "900x700"):
        name = f"wayland-{scale}-{size}"
        folder = TASK / "gui/matrix-3650a321" / name
        s = json.loads(read(folder / "samples.json"))
        frames = markers(read(folder / "client.log").decode(), "OX_F0_CLIENT_FRAME")
        durations = []
        missing = []
        wrong = []
        for i, r in enumerate(s["response"]):
            if not (abs(r["response_ms"] - (r["observed_ns"] - r["start_ns"]) / 1000000.0) < 1e-06):
                raise AssertionError
            f = [
                f
                for f in frames
                if r["start_unix_ns"] <= int(f["unix_ns"]) <= r["observed_unix_ns"]
            ]
            if not f:
                missing.append(i)
            for x in f:
                if (
                    int(x["pid"]),
                    int(x["physical_width"]),
                    int(x["physical_height"]),
                    float(x["logical_width"]),
                    float(x["logical_height"]),
                    float(x["scale"]),
                    x["success"],
                ) != (s["pid"], *s["physical_client_size"], *s["logical_size"], s["scale"], "true"):
                    wrong.append(i)
                durations.append(float(x["elapsed_ms"]))
        idle = [100 * x["ticks"] / x["clock_hz"] / x["wall_s"] for x in s["idle_cpu"]]
        if not (all(x["wall_s"] >= 10 for x in s["idle_cpu"])):
            raise AssertionError
        m = dict(
            cell=name,
            warmups=len(s["warmups"]),
            responses=len(s["response"]),
            missing=missing,
            wrong=wrong,
            response_ms=max(r["response_ms"] for r in s["response"]),
            frame_ms=max(durations),
            rss_kib=max(x[1] for x in s["rss_samples_kib"]),
            cpu=idle,
        )
        prior = next(x for x in summaries if x["cell"] == name)
        if not (
            (m["response_ms"], m["frame_ms"], m["rss_kib"], m["cpu"])
            == (
                prior["max_response_ms"],
                prior["max_frame_ms"],
                prior["max_rss_kib"],
                prior["idle_percent"],
            )
        ):
            raise AssertionError
        if not (
            len(s["warmups"]) == 3 and len(s["response"]) == 20 and (not missing) and (not wrong)
        ):
            raise AssertionError
        wayland.append(m)
report["wayland"] = wayland

x11 = []
matrix = "gui/x11-run-9c3f9f74/x11-matrix"
for prior in data(matrix + "/summary.json")["cells"]:
    folder = TASK / matrix / prior["cell"]
    raw = read(folder / "raw.log").decode()
    app = read(folder / "app-stderr.log").decode()
    responses = markers(raw, "OX_F0_X11_RESPONSE")
    frames = markers(app, "OX_F0_CLIENT_FRAME")
    cpu = markers(raw, "OX_F0_X11_CPU")
    rsses = markers(raw, "OX_F0_X11_RSS")
    measured = [r for r in responses if r["phase"] == "measured"]
    durations = []
    missing = []
    wrong = []
    for i, r in enumerate(measured):
        candidates = [
            f
            for f in frames
            if f["pid"] == r["pid"]
            and int(r["action_unix_ns"])
            <= int(f["unix_ns"])
            <= int(r["changed_unix_ns"]) + 2_000_000
        ]
        if not candidates:
            missing.append(i)
        for f in candidates:
            durations.append(float(f["elapsed_ms"]))
            if (
                float(f["scale"]),
                float(f["logical_width"]),
                float(f["logical_height"]),
                int(f["physical_width"]),
                int(f["physical_height"]),
                f["success"],
            ) != (
                prior["scale"],
                prior["logical_width"],
                prior["logical_height"],
                int(prior["scale"] * prior["logical_width"]),
                int(prior["scale"] * prior["logical_height"]),
                "true",
            ):
                wrong.append(i)
    idle = [
        100
        * (int(x["after_ticks"]) - int(x["before_ticks"]))
        / int(x["clock_ticks_per_second"])
        / float(x["wall_seconds"])
        for x in cpu
    ]
    if not (all(float(x["wall_seconds"]) >= 10 for x in cpu)):
        raise AssertionError
    m = dict(
        cell=prior["cell"],
        responses=len(measured),
        total_responses=len(responses),
        missing=missing,
        wrong=wrong,
        response_ms=max(float(r["elapsed_ms"]) for r in measured),
        frame_ms=max(durations),
        rss_kib=max(int(x["rss_kib"]) for x in rsses),
        cpu=idle,
        recorded_exit=prior["exit"],
    )
    if not (
        (m["response_ms"], m["frame_ms"], m["rss_kib"])
        == (prior["maximum_response_ms"], prior["maximum_client_frame_ms"], prior["peak_rss_kib"])
    ):
        raise AssertionError
    if not (
        len(responses) == 23
        and len(measured) == 20
        and (len(cpu) == 3)
        and (not missing)
        and (not wrong)
    ):
        raise AssertionError
    if not (hashlib.sha256(read(folder / "raw.log")).hexdigest() == prior["raw_log_sha256"]):
        raise AssertionError
    if not (
        hashlib.sha256(read(folder / "app-stderr.log")).hexdigest() == prior["app_stderr_sha256"]
    ):
        raise AssertionError
    x11.append(m)
report["x11"] = x11
packages = data("dependencies.json")["packages"]
notices = data("license-files.json")
report["dependencies"] = dict(
    packages=len(packages),
    own=sum(p["first_party"] for p in packages),
    declared_license=sum(bool(p["license"]) for p in packages),
    packages_with_notices=sum(bool(p["license_files"]) for p in notices["packages"]),
    unlocated=len(notices["unlocated"]),
)
report["rejected_marker_lines"] = rejected_markers
report["commands"] = {}
for name in (
    "toolchain",
    "cargo-version",
    "fmt",
    "check",
    "clippy",
    "test",
    "build-examples",
    "backend-measure",
    "history-0",
    "history-1",
    "history-2",
):
    d = data("exec/" + name + ".json")
    report["commands"][name] = {k: d[k] for k in ("command", "exit")}
(OUT / "recomposition.json").write_text(json.dumps(report, indent=2) + "\n")
print(json.dumps(report, indent=2))
