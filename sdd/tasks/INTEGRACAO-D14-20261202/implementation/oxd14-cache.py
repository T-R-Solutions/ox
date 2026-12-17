import hashlib
import json
import shutil as shutil
import tomllib
from pathlib import Path

R = Path("/home/rodrigo/Projetos/ox")
OUTPUT_DIR = R / "sdd/tasks/INTEGRACAO-D14-20261202/implementation"
DEST = Path("/tmp/oxd14-cargo-home")
DEST.mkdir(mode=0o700, exist_ok=False)
roots = [R / ".cache/ox/cargo-home", Path("/home/rodrigo/.cargo")]
pkgs = tomllib.loads((R / "application/Cargo.lock").read_text())["package"]
rows = []
for p in pkgs:
    if not p.get("source", "").startswith("registry+"):
        continue
    name = p["name"]
    version = p["version"]
    n = len(name)
    index_rel = (
        "1/" + name
        if n == 1
        else "2/" + name
        if n == 2
        else "3/" + name[0] + "/" + name
        if n == 3
        else name[:2] + "/" + name[2:4] + "/" + name
    )
    row = {"name": name, "version": version, "checksum": p["checksum"]}
    for kind, rel in [
        ("index", Path("registry/index/index.crates.io-1949cf8c6b5b557f/.cache") / index_rel),
        (
            "archive",
            Path("registry/cache/index.crates.io-1949cf8c6b5b557f") / f"{name}-{version}.crate",
        ),
    ]:
        found = next((base / rel for base in roots if (base / rel).is_file()), None)
        if found:
            data = found.read_bytes()
            digest = hashlib.sha256(data).hexdigest()
            if kind == "archive":
                if not (digest == p["checksum"]):
                    raise AssertionError(str(found))
            dst = DEST / rel
            dst.parent.mkdir(parents=True, exist_ok=True)
            dst.write_bytes(data)
            row[kind] = {"origin": str(found), "sha256": digest}
        else:
            row[kind] = None
    rows.append(row)
config = Path("registry/index/index.crates.io-1949cf8c6b5b557f/config.json")
origin = next(base / config for base in roots if (base / config).is_file())
(DEST / config).write_bytes(origin.read_bytes())
(OUTPUT_DIR / "build-offline-cache.json").write_text(
    json.dumps(
        {
            "packages": rows,
            "config": {
                "origin": str(origin),
                "sha256": hashlib.sha256(origin.read_bytes()).hexdigest(),
            },
        },
        indent=2,
    )
    + "\n"
)
print(
    "exact lock packages:",
    len(rows),
    "missing archives:",
    sum(r["archive"] is None for r in rows),
    "missing sparse entries:",
    sum(r["index"] is None for r in rows),
)
