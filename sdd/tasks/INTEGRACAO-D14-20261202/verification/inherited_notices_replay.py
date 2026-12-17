"""Reobserve retained license texts and their exact package applicability."""

import hashlib
import json
import tomllib
from pathlib import Path

ROOT = Path("/home/rodrigo/Projetos/ox")
BASE = ROOT / "sdd/tasks/INTEGRACAO-D14-20261202"
OLD = ROOT / "sdd/tasks/FECHAMENTO-F0-20261201"
PRE = ROOT / "sdd/tasks/PREFLIGHT-PERSISTENCIA-20261201/notice-sources"


def read(path):
    if not (path.is_file() and path.resolve(strict=True) == path):
        raise AssertionError(path)
    return path.read_bytes()


def main():
    meta = json.loads(read(BASE / "implementation/final/dependencies-metadata-final.stdout"))
    packages = {p["name"] + "@" + p["version"]: p for p in meta["packages"]}
    legacy = json.loads(read(OLD / "r2/dependencies/license-recheck.json"))
    ordinary = []
    for row in legacy["checked"]:
        key = row["name"] + "@" + row["version"]
        if (
            key not in packages
            or row["name"].startswith("ox-")
            or row["name"] in {"iced_tiny_skia", "tiny-skia"}
        ):
            continue
        origin = Path(row["path"])
        token = row["name"] + "-" + row["version"]
        parts = origin.parts
        if token not in parts:
            raise AssertionError
        suffix = Path(*parts[parts.index(token) + 1 :])
        current = Path(packages[key]["manifest_path"]).parent / suffix
        body = read(current)
        if not (len(body) == row["bytes"] and hashlib.sha256(body).hexdigest() == row["sha256"]):
            raise AssertionError
        ordinary.append({"identity": key, "current_notice": str(current), "bytes": len(body)})
    observations = json.loads(read(PRE / "observations.json"))
    workspaces = json.loads(read(PRE / "workspace-observations.json"))
    notices = {r["commit"]: r for r in observations if r["exit"] == 0}
    workspace = {r["commit"]: r for r in workspaces}
    inherited = json.loads(read(PRE / "manifest-inheritance.json"))
    inherited = [r for r in inherited if r["name"] != "iced_tiny_skia"]
    inherited.append(
        {
            "name": "iced_wgpu",
            "version": "0.14.0",
            "commit": "3997291f318a8bc06fa522f5579836fb3feb94df",
        }
    )
    iced = []
    extra_inputs = {
        str(PRE / n)
        for n in ("observations.json", "workspace-observations.json", "manifest-inheritance.json")
    }
    for row in inherited:
        key = row["name"] + "@" + row["version"]
        source = Path(packages[key]["manifest_path"]).parent
        original = tomllib.loads(read(source / "Cargo.toml.orig").decode())
        vcs = json.loads(read(source / ".cargo_vcs_info.json"))
        if original["package"]["license"]["workspace"] is not True:
            raise AssertionError
        if not (vcs["git"]["sha1"] == row["commit"]):
            raise AssertionError
        notice_record, workspace_record = notices[row["commit"]], workspace[row["commit"]]
        for item in (notice_record, workspace_record):
            path = ROOT / item["path"]
            if not (path.parent == PRE):
                raise AssertionError
            body = read(path)
            if not (
                len(body) == item["bytes"] and hashlib.sha256(body).hexdigest() == item["sha256"]
            ):
                raise AssertionError
            if "/" + row["commit"] + "/" not in item["url"]:
                raise AssertionError
            extra_inputs.add(str(path))
        configuration = tomllib.loads(read(ROOT / workspace_record["path"]).decode())
        if not (configuration["workspace"]["package"]["license"] == "MIT"):
            raise AssertionError
        if not (packages[key]["license"] == "MIT"):
            raise AssertionError
        iced.append(
            {"identity": key, "notice": notice_record["path"], "inheritance_and_vcs_verified": True}
        )
    supplement = OLD / "license-source-recheck"
    rows = json.loads(read(supplement / "observations.json"))
    named = [
        "svg_fmt-LICENSE",
        "svg_fmt-Cargo.toml",
        "hexf-parse-Cargo.toml",
        "hexf-tree.json",
        "profiling-LICENSE-MIT",
        "profiling-LICENSE-APACHE",
    ]
    for name in named:
        body = read(supplement / name)
        row = rows[name]
        if not (len(body) == row["bytes"] and hashlib.sha256(body).hexdigest() == row["sha256"]):
            raise AssertionError
    for package, number, commit in [
        ("svg_fmt", "0.4.5", "93f414cd572b5c2781df93dbdc068ed13443d05a"),
        ("hexf-parse", "0.2.1", "4225763d744183d720f575ae96d04161b4d08ea0"),
        ("profiling", "1.0.18", "8271551172eb6fa4cba47369aedd93790c623df9"),
    ]:
        source = Path(packages[package + "@" + number]["manifest_path"]).parent
        if not (json.loads(read(source / ".cargo_vcs_info.json"))["git"]["sha1"] == commit):
            raise AssertionError
        if not (
            tomllib.loads(read(source / "Cargo.toml").decode())["package"]["license"]
            == packages[package + "@" + number]["license"]
        ):
            raise AssertionError
        if package != "profiling":
            if not (
                read(source / "Cargo.toml.orig") == read(supplement / (package + "-Cargo.toml"))
            ):
                raise AssertionError
    cc = json.loads(read(BASE / "preflight/CC0-1.0-official.json"))
    cc_text = read(BASE / "preflight/CC0-1.0-official.txt")
    if not (cc["url"] == "https://creativecommons.org/publicdomain/zero/1.0/legalcode.txt"):
        raise AssertionError
    if not (
        len(cc_text) == cc["bytes"] == 7048 and hashlib.sha256(cc_text).hexdigest() == cc["sha256"]
    ):
        raise AssertionError
    result = {
        "status": "INHERITED_NOTICE_APPLICABILITY_REOBSERVED",
        "ordinary_files": len(ordinary),
        "ordinary": ordinary,
        "iced_packages": iced,
        "additional_permitted_notice_inputs_read": sorted(extra_inputs),
        "other_supplements_current": named,
        "cc0_standard_text_retained": True,
        "method": "Read actual current package notice bytes against prior qualified bindings; re-read exact VCS and original manifests for ten Iced packages, three upstream workspace declarations and LICENSE texts; verify supplementary profiling/svg_fmt/hexf declarations and retained standard CC0 text.",
        "limits": "No acquisition repeated. CC0 is the official standard text applicable through the exact package declaration, not a missing package LICENSE. Inherited source attribution is retained; this is not legal clearance for distribution. Own GPL root text is outside this third-party reread.",
    }
    (BASE / "verification/inherited-notices-independent.json").write_text(
        json.dumps(result, indent=2) + "\n"
    )
    print(
        json.dumps(
            {
                k: v
                for k, v in result.items()
                if k not in ("ordinary", "iced_packages", "additional_permitted_notice_inputs_read")
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
