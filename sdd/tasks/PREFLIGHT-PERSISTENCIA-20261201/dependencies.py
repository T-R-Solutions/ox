#!/usr/bin/env python3
"""Offline package/archive, source, notice and Linux closure observations.

Fixed product-free scope: exact lock packages in confirmed crates.io cache, isolated
empty dependency package, explicit Cargo config ancestry, no historical execution.
Metadata may unpack exact dependencies in the explicitly delegated Cargo cache.
"""

import hashlib as hashlib
import json
import os
import re
import subprocess
import tarfile
import tomllib
from pathlib import Path

from prepare import BUILD, ROOT, TASK, preserve, safe, sha

CACHE = ROOT / ".cache/ox/cargo-home"
REGISTRY = "index.crates.io-1949cf8c6b5b557f"
ARCHIVES = CACHE / "registry/cache" / REGISTRY
EXTRA = Path("/home/rodrigo/.cargo/registry/cache") / REGISTRY / "winnow-1.0.5.crate"
TARGET = "x86_64-unknown-linux-gnu"


def save(name, value):
    preserve(TASK / name, (json.dumps(value, ensure_ascii=False, indent=2) + "\n").encode())


def command(args, cwd=BUILD, env=None):
    r = subprocess.run(args, cwd=cwd, env=env, capture_output=True)
    return dict(
        command=args,
        cwd=str(cwd),
        exit=r.returncode,
        stdout=r.stdout.decode(errors="replace"),
        stderr=r.stderr.decode(errors="replace"),
    )


def cfg_match(expr, cfg):
    """Evaluate only rustc target cfg predicates, rejecting unknown grammar."""
    if not expr.startswith("cfg("):
        return expr == TARGET
    tokens = re.findall(r'"[^"\\]*"|[A-Za-z_][A-Za-z_0-9]*|[(),=]', expr)
    pos = 0

    def parse():
        nonlocal pos
        word = tokens[pos]
        pos += 1
        if pos < len(tokens) and tokens[pos] == "(":
            pos += 1
            values = []
            while tokens[pos] != ")":
                values.append(parse())
                if tokens[pos] == ",":
                    pos += 1
            pos += 1
            if word == "all":
                return all(values)
            if word == "any":
                return any(values)
            if word == "not":
                if not (len(values) == 1):
                    raise AssertionError
                return not values[0]
            if word == "cfg":
                if not (len(values) == 1):
                    raise AssertionError
                return values[0]
            raise ValueError(word)
        if pos < len(tokens) and tokens[pos] == "=":
            pos += 1
            value = tokens[pos]
            pos += 1
            return word + "=" + value in cfg
        return word in cfg

    value = parse()
    if not (pos == len(tokens)):
        raise AssertionError(expr)
    return value


def main():
    lock = tomllib.loads((TASK / "historical/Cargo.lock").read_text())
    pkgs = [p for p in lock["package"] if "source" in p]
    if not (
        len(pkgs) == 272
        and all(
            p["source"] == "registry+https://github.com/rust-lang/crates.io-index" for p in pkgs
        )
    ):
        raise AssertionError
    records = []
    manifests = {}
    notices = {}
    vcs = {}
    sources = []
    history = json.loads((TASK / "historical/successor/licenses.json").read_text())
    by_history = {(p["name"], p["version"]): p for p in history}
    native = json.loads((TASK / "historical/native-source.json").read_text())
    source_expected = {
        str(
            Path(f["path"]).relative_to(
                ".local/build/persistence-experiment-preflight-20261105/dependency-source"
            )
        ): f["sha256"]
        for f in native["source_files"]
    }
    for p in pkgs:
        key = (p["name"], p["version"])
        stem = "-".join(key)
        path = safe(ARCHIVES / (stem + ".crate"))
        if not path.exists() and stem == "winnow-1.0.5":
            path = safe(EXTRA)
        rec = dict(
            name=p["name"],
            version=p["version"],
            checksum_expected=p["checksum"],
            archive=str(path),
            available=path.exists(),
        )
        records.append(rec)
        if not path.exists():
            continue
        data = path.read_bytes()
        rec["bytes"] = len(data)
        rec["sha256"] = sha(data)
        if not (rec["sha256"] == p["checksum"]):
            raise AssertionError(stem)
        with tarfile.open(path, "r:gz") as archive:
            prefix = stem + "/"
            manifest = archive.extractfile(prefix + "Cargo.toml").read()
            manifests[key] = tomllib.loads(manifest.decode())
            rec["manifest_sha256"] = sha(manifest)
            if key in by_history:
                if not (rec["manifest_sha256"] == by_history[key]["manifest_sha256"]):
                    raise AssertionError(stem)
            preserve(BUILD / "dependency-manifests" / stem / "Cargo.toml", manifest)
            members = {
                m.name: m for m in archive.getmembers() if m.isfile() and m.name.startswith(prefix)
            }
            if prefix + ".cargo_vcs_info.json" in members:
                info = archive.extractfile(prefix + ".cargo_vcs_info.json").read()
                vcs[key] = json.loads(info)
                preserve(BUILD / "dependency-manifests" / stem / ".cargo_vcs_info.json", info)
            available = []
            # Enumerate only this exact checked crates.io archive, never workspace.
            for member in members.values():
                rel = member.name[len(prefix) :]
                if ".." in Path(rel).parts:
                    raise ValueError("unsafe archive path")
                base = Path(rel).name.upper()
                if base.startswith(("LICENSE", "LICENCE", "COPYING", "NOTICE", "UNLICENSE")):
                    text = archive.extractfile(member).read()
                    dest = BUILD / "notices" / stem / rel
                    preserve(dest, text)
                    available.append(
                        dict(
                            member=rel,
                            path=str(dest.relative_to(ROOT)),
                            sha256=sha(text),
                            bytes=len(text),
                        )
                    )
            notices[key] = available
            # Only known source members, retained separately from manifests/notices.
            for source, expected in source_expected.items():
                if source.startswith(stem + "/"):
                    text = archive.extractfile(source).read()
                    if not (sha(text) == expected):
                        raise AssertionError(source)
                    dest = BUILD / "dependency-source" / source
                    preserve(dest, text)
                    sources.append(
                        dict(path=str(dest.relative_to(ROOT)), sha256=sha(text), bytes=len(text))
                    )
    save("dependency-archives.json", records)
    save("native-source-checks.json", sources)
    # Explicit Cargo search ancestry. No global config is silently inherited.
    config_records = []
    for base in (BUILD, *BUILD.parents):
        for name in (".cargo/config", ".cargo/config.toml"):
            path = safe(base / name)
            config_records.append(dict(path=str(path), present=path.exists()))
            if not (not path.exists()):
                raise AssertionError(f"unreviewed Cargo config: {path}")
    for name in ("config", "config.toml"):
        path = safe(CACHE / name)
        config_records.append(dict(path=str(path), present=path.exists()))
        if not (not path.exists()):
            raise AssertionError(f"unreviewed Cargo config: {path}")
    save("cargo-config-check.json", config_records)
    # Sanitized environment: no ambient RUSTFLAGS, CC, SQLITE or Cargo overrides.
    env = {k: os.environ[k] for k in ("PATH", "HOME", "RUSTUP_HOME", "TMPDIR") if k in os.environ}
    env.update(
        CARGO_HOME=str(CACHE), CARGO_TARGET_DIR=str(BUILD / "target"), CARGO_NET_OFFLINE="true"
    )
    preserve(BUILD / "Cargo.toml", (TASK / "historical/Cargo.toml").read_bytes())
    preserve(BUILD / "Cargo.lock", (TASK / "historical/Cargo.lock").read_bytes())
    preserve(
        BUILD / "src/lib.rs",
        b"#![forbid(unsafe_code)]\n// Empty dependency-resolution package; no candidate encoders or harness.\n",
    )
    before_lock = sha((BUILD / "Cargo.lock").read_bytes())
    cmds = []
    for args in (
        ["rustc", "-vV"],
        ["cargo", "--version"],
        ["rustc", "--print", "cfg", "--target", TARGET],
        [
            "cargo",
            "metadata",
            "--offline",
            "--locked",
            "--format-version",
            "1",
            "--filter-platform",
            TARGET,
        ],
        ["cargo", "metadata", "--offline", "--locked", "--format-version", "1", "--no-deps"],
    ):
        result = command(args, env=env)
        cmds.append(result)
    if not (before_lock == sha((BUILD / "Cargo.lock").read_bytes())):
        raise AssertionError("metadata changed lock")
    # Large successful metadata, if ever produced, belongs under BUILD.
    for i, c in enumerate(cmds):
        if len(c["stdout"].encode()) > 100000:
            dest = BUILD / f"metadata-{i}.json"
            preserve(dest, c["stdout"].encode())
            c["stdout_artifact"] = str(dest.relative_to(ROOT))
            del c["stdout"]
    save("cargo-commands.json", cmds)
    rust_cfg = set(cmds[2]["stdout"].splitlines())
    if not (cmds[2]["exit"] == 0):
        raise AssertionError
    locked = {(p["name"], p["version"]): p for p in lock["package"]}

    def depkey(spec):
        words = spec.split()
        options = [k for k in locked if k[0] == words[0] and (len(words) == 1 or k[1] == words[1])]
        if not (len(options) == 1):
            raise AssertionError((spec, options))
        return options[0]

    root_key = ("ox-persistence-preflight", "0.0.0")
    manifests[root_key] = tomllib.loads((BUILD / "Cargo.toml").read_text())
    visited = set()
    edges = []
    excluded = []
    pending = [root_key]
    missing_manifests = []
    # Conservative upper bound: normal/build dependencies in the historical lock,
    # target filtered; optional edges may overinclude globally enabled features.
    while pending:
        key = pending.pop()
        if key in visited:
            continue
        visited.add(key)
        if key not in manifests:
            missing_manifests.append(key)
            continue
        manifest = manifests[key]
        targets = [(None, manifest)] + list(manifest.get("target", {}).items())
        locked_deps = [depkey(d) for d in locked[key].get("dependencies", [])]
        for target, section in targets:
            applicable = target is None or cfg_match(target, rust_cfg)
            for kind in ("dependencies", "build-dependencies"):
                for alias, spec in section.get(kind, {}).items():
                    spec = {"version": spec} if isinstance(spec, str) else spec
                    name = spec.get("package", alias)
                    matches = [k for k in locked_deps if k[0] == name]
                    if not matches:
                        continue  # optional dependency absent from locked feature graph
                    for child in matches:
                        edge = dict(
                            parent="@".join(key),
                            dependency="@".join(child),
                            alias=alias,
                            kind=kind,
                            target=target,
                            optional=spec.get("optional", False),
                        )
                        if applicable:
                            edges.append(edge)
                            pending.append(child)
                        else:
                            excluded.append(edge)
    closure = sorted(visited - {root_key})
    if not (not missing_manifests):
        raise AssertionError(missing_manifests)
    save(
        "linux-closure.json",
        dict(
            target=TARGET,
            method="conservative normal/build target-filtered historical lock closure; all optional edges present in lock included; not exact Cargo feature resolution",
            rustc_cfg=sorted(rust_cfg),
            packages=["@".join(k) for k in closure],
            edges=edges,
            excluded_target_edges=excluded,
            missing_manifests=missing_manifests,
            missing_archives_in_conservative_closure=[
                r for r in records if (r["name"], r["version"]) in visited and not r["available"]
            ],
            limits=[
                "optional feature union may overinclude packages; not compiler or linker evidence",
                "full Cargo metadata failure is recorded separately; missing non-Linux crates do not by themselves block Linux availability",
            ],
        ),
    )
    root_iced = ("iced", "0.14.0")
    root_texts = notices[root_iced]
    root_vcs = vcs[root_iced]
    licenses = []
    for key in sorted(by_history):
        p = by_history[key]
        texts = notices.get(key, [])
        retained = {x["sha256"] for x in texts}
        same_vcs = bool(key in vcs and vcs[key].get("git") == root_vcs.get("git"))
        inherited = []
        if key[0].startswith("iced_") and not texts and same_vcs:
            inherited = [
                dict(
                    x,
                    reason="matching full packaged git commit and Iced repository root notice; applicability still requires review",
                    root_vcs=root_vcs,
                    crate_vcs=vcs[key],
                )
                for x in root_texts
            ]
        licenses.append(
            dict(
                name=key[0],
                version=key[1],
                in_conservative_linux_closure=key in visited,
                declared_license=p.get("declared_license"),
                available_texts=texts,
                historical_texts_match=all(t["sha256"] in retained for t in p.get("texts", []))
                if texts
                else False,
                vcs=vcs.get(key),
                matching_iced_root_vcs=same_vcs,
                root_notice_candidates=inherited,
                gap=(
                    None
                    if texts
                    else "no notice text in exact package; root notice candidate requires explicit applicability review"
                    if inherited
                    else "no notice text in available exact package; no matching-root provenance established"
                ),
                legal_compatibility="NOT ASSESSED; declaration/text identity is not legal clearance",
            )
        )
    save("license-checks.json", licenses)
    envobs = dict(
        target=TARGET,
        environment_passed=env,
        commands=cmds[:2],
        filesystem=command(
            ["findmnt", "-T", str(BUILD), "-J", "-o", "TARGET,SOURCE,FSTYPE,OPTIONS,AVAIL"]
        ),
        kernel=command(["uname", "-a"]),
        cpu=command(["lscpu"]),
        ram=Path("/proc/meminfo").read_text(),
        free_bytes=os.statvfs(BUILD).f_bavail * os.statvfs(BUILD).f_frsize,
        limits="reobserve immediately before trials; no competing benchmark-jobs observation performed because no trial/build launched",
    )
    save("environment.json", envobs)
    save(
        "dependency-summary.json",
        dict(
            lock_registry_packages=len(pkgs),
            archives_available=sum(r["available"] for r in records),
            missing=[r["name"] + "@" + r["version"] for r in records if not r["available"]],
            conservative_linux_packages=len(closure),
            linux_notice_gaps=[
                p["name"] + "@" + p["version"]
                for p in licenses
                if p["in_conservative_linux_closure"] and p["gap"]
            ],
            metadata_exit=cmds[3]["exit"],
            no_deps_metadata_exit=cmds[4]["exit"],
            build="NOT RUN: corpus executable/hook/admission fixtures and material notice review prerequisites remain; no need to compile before those gaps are resolved",
            native="11 exact source identities checked against historical ledger; actual compiler flags/source_id/PRAGMAs remain unobserved",
        ),
    )
    print(
        "archives",
        sum(r["available"] for r in records),
        "/",
        len(records),
        "Linux conservative closure",
        len(closure),
        "metadata exit",
        cmds[3]["exit"],
        "no-deps exit",
        cmds[4]["exit"],
    )


if __name__ == "__main__":
    main()
