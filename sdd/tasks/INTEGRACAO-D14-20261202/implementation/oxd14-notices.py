import hashlib
import json
import shutil as shutil
import tomllib
from pathlib import Path

R = Path("/home/rodrigo/Projetos/ox")
OUTPUT_DIR = R / "sdd/tasks/INTEGRACAO-D14-20261202/implementation"
OLD = R / "sdd/tasks/FECHAMENTO-F0-20261201"
P = OUTPUT_DIR.parent / "preflight"


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


rows = json.loads((OUTPUT_DIR / "dependencies-identities-notices.json").read_text())
original = {
    p["name"] + "@" + p["version"]: p
    for p in json.loads((OLD / "license-files.json").read_text())["packages"]
}
retained = OUTPUT_DIR / "dependencies-notices"
retained.mkdir(exist_ok=True)
iced = {
    "iced_core": "3997291f318a8bc06fa522f5579836fb3feb94df",
    "iced_debug": "3997291f318a8bc06fa522f5579836fb3feb94df",
    "iced_futures": "3997291f318a8bc06fa522f5579836fb3feb94df",
    "iced_graphics": "3997291f318a8bc06fa522f5579836fb3feb94df",
    "iced_program": "3997291f318a8bc06fa522f5579836fb3feb94df",
    "iced_renderer": "3997291f318a8bc06fa522f5579836fb3feb94df",
    "iced_runtime": "3997291f318a8bc06fa522f5579836fb3feb94df",
    "iced_wgpu": "3997291f318a8bc06fa522f5579836fb3feb94df",
    "iced_widget": "54abf81d13fec06d4d9ac754b03ce2c3313e8a1f",
    "iced_winit": "38237dd294da3256c2ac4d3f8288fc73956c91e0",
}
gaps = []
for row in rows:
    identity = row["identity"]
    name, version = identity.split("@")
    directory = Path(row["manifest_path"]).parent
    if "notices" not in row:
        row["notices"] = []
        if identity not in original:
            raise AssertionError(identity)
        base = original[identity]
        for notice in base["license_files"]:
            source = Path(notice["path"])
            if row["source"]:
                # Identical publication bytes, resolved under the new bounded cache home.
                oldmarker = (
                    source.parts.index(identity.replace("@", "-"))
                    if identity.replace("@", "-") in source.parts
                    else None
                )
                if oldmarker is not None:
                    source = directory / Path(*source.parts[oldmarker + 1 :])
            if not (sha(source) == notice["sha256"]):
                raise AssertionError(source)
            row["notices"].append(
                {
                    "path": str(source),
                    "sha256": sha(source),
                    "bytes": source.stat().st_size,
                    "baseline_inventory": str(OLD / "license-files.json"),
                    "baseline_sha256": sha(OLD / "license-files.json"),
                    "baseline_identity_unchanged": True,
                }
            )
    if not row["notices"] and name in iced:
        vcs = json.loads((directory / ".cargo_vcs_info.json").read_text())
        if not (vcs["git"]["sha1"] == iced[name]):
            raise AssertionError
        source = (
            R
            / "sdd/tasks/PREFLIGHT-PERSISTENCIA-20261201/notice-sources"
            / (iced[name] + "-LICENSE")
        )
        if not (sha(source) == "fc9086ba4eba4b77e4c603906362742bc3715ffa2c7810c6074fe7780d3a0398"):
            raise AssertionError
        original_manifest = (directory / "Cargo.toml.orig").read_text()
        if "license.workspace = true" not in original_manifest:
            raise AssertionError
        row["notices"].append(
            {
                "path": str(source),
                "sha256": sha(source),
                "bytes": source.stat().st_size,
                "commit": iced[name],
                "applicability": "Published manifest explicitly inherits workspace MIT; package VCS matches exact notice commit.",
                "vcs_path": str(directory / ".cargo_vcs_info.json"),
                "vcs_sha256": sha(directory / ".cargo_vcs_info.json"),
            }
        )
    if not row["notices"] and name in ["profiling", "svg_fmt"]:
        vcs = json.loads((directory / ".cargo_vcs_info.json").read_text())["git"]["sha1"]
        expected = {
            "profiling": "8271551172eb6fa4cba47369aedd93790c623df9",
            "svg_fmt": "93f414cd572b5c2781df93dbdc068ed13443d05a",
        }[name]
        if not (vcs == expected):
            raise AssertionError
        files = (
            ["profiling-LICENSE-MIT", "profiling-LICENSE-APACHE"]
            if name == "profiling"
            else ["svg_fmt-LICENSE"]
        )
        for f in files:
            source = OLD / "license-source-recheck" / f
            row["notices"].append(
                {
                    "path": str(source),
                    "sha256": sha(source),
                    "bytes": source.stat().st_size,
                    "commit": vcs,
                    "source_binding": str(OLD / "license-source-recheck/observations.json"),
                }
            )
    if not row["notices"] and name == "hexf-parse":
        manifest = tomllib.loads((directory / "Cargo.toml").read_text())
        if not (manifest["package"]["license"] == "CC0-1.0"):
            raise AssertionError
        vcs = json.loads((directory / ".cargo_vcs_info.json").read_text())
        if not (vcs["git"]["sha1"] == "4225763d744183d720f575ae96d04161b4d08ea0"):
            raise AssertionError
        source = P / "CC0-1.0-official.txt"
        if not (sha(source) == "a2010f343487d3f7618affe54f789f5487602331c0a8d03f49e9a7c547cf0499"):
            raise AssertionError
        row["notices"].append(
            {
                "path": str(source),
                "sha256": sha(source),
                "bytes": source.stat().st_size,
                "origin": "Official standard CC0-1.0 text retained; exact package declaration/VCS. Upstream tree lacks a standalone LICENSE.",
                "binding": str(P / "CC0-1.0-official.json"),
            }
        )
    if not row["notices"]:
        gaps.append(identity)
    for index, n in enumerate(row["notices"]):
        source = Path(n["path"])
        if not (sha(source) == n["sha256"]):
            raise AssertionError
        dest = retained / identity / (str(index) + "-" + source.name)
        dest.parent.mkdir(exist_ok=True)
        if not dest.exists():
            dest.write_bytes(source.read_bytes())
        if not (sha(dest) == n["sha256"]):
            raise AssertionError
        n["retained_path"] = str(dest)
(OUTPUT_DIR / "dependencies-identities-notices.json").write_text(json.dumps(rows, indent=2) + "\n")
summary = {
    "packages": len(rows),
    "packages_with_applicable_text": sum(bool(r["notices"]) for r in rows),
    "retained_text_records": sum(len(r["notices"]) for r in rows),
    "unresolved": gaps,
    "new_or_altered_packages": 30,
    "baseline_inventory": str(OLD / "license-files.json"),
    "baseline_inventory_sha256": sha(OLD / "license-files.json"),
    "note": "All SPDX declarations distinguished from applicable exact or standard text; no publication or distribution clearance. Zune chooses Zlib; hexf official CC0 standard is not claimed as upstream LICENSE.",
}
(OUTPUT_DIR / "dependencies-notices-summary.json").write_text(json.dumps(summary, indent=2) + "\n")
print(summary)
if not (not gaps):
    raise AssertionError
