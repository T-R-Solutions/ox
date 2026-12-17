"""Verify only lock-nominated registry archives and sparse entries."""

import hashlib
import json
import tomllib
from pathlib import Path

ROOT = Path("/home/rodrigo/Projetos/ox")
BASE = ROOT / "sdd/tasks/INTEGRACAO-D14-20261202"
REGISTRY = "index.crates.io-1949cf8c6b5b557f"
HOMES = [ROOT / ".cache/ox/cargo-home", Path("/home/rodrigo/.cargo")]


def read(path):
    if not (path.is_file() and path.resolve(strict=True) == path):
        raise AssertionError(path)
    return path.read_bytes()


def index_name(name):
    if len(name) == 1:
        return "1/" + name
    if len(name) == 2:
        return "2/" + name
    if len(name) == 3:
        return "3/" + name[0] + "/" + name
    return name[:2] + "/" + name[2:4] + "/" + name


def main():
    lock = tomllib.loads(read(ROOT / "application/Cargo.lock").decode())
    packages = {
        (p["name"], p["version"]): p
        for p in lock["package"]
        if p.get("source", "").startswith("registry+")
    }
    delivery = json.loads(read(BASE / "implementation/build-offline-cache.json"))
    delivered = {(p["name"], p["version"]) for p in delivery["packages"]}
    if not (packages.keys() <= delivered):
        raise AssertionError
    extras = sorted(delivered - packages.keys())
    # The pre-integration renderer archive is retained but is not resolved.
    if not (extras == [("iced_tiny_skia", "0.14.1")]):
        raise AssertionError(extras)
    rows = []
    for row in delivery["packages"]:
        if (row["name"], row["version"]) not in packages:
            continue
        package = packages[(row["name"], row["version"])]
        name, version = row["name"], row["version"]
        if not (row["checksum"] == package["checksum"]):
            raise AssertionError
        archive_path = Path(row["archive"]["origin"])
        candidates = [
            home / "registry/cache" / REGISTRY / f"{name}-{version}.crate" for home in HOMES
        ]
        if archive_path not in candidates:
            raise AssertionError
        if not (
            hashlib.sha256(read(archive_path)).hexdigest()
            == row["archive"]["sha256"]
            == package["checksum"]
        ):
            raise AssertionError
        index_path = Path(row["index"]["origin"])
        candidates = [
            home / "registry/index" / REGISTRY / ".cache" / index_name(name) for home in HOMES
        ]
        if index_path not in candidates:
            raise AssertionError
        sparse = read(index_path)
        if not (hashlib.sha256(sparse).hexdigest() == row["index"]["sha256"]):
            raise AssertionError
        entries = [json.loads(part) for part in sparse.split(b"\0") if part.startswith(b"{")]
        (entry,) = [p for p in entries if (p["name"], p["vers"]) == (name, version)]
        if not (entry["cksum"] == package["checksum"]):
            raise AssertionError
        rows.append(
            {
                "package": name,
                "version": version,
                "archive_matches_lock_and_index": True,
                "cache_origin": str(archive_path),
                "index_yanked": entry["yanked"],
            }
        )
    result = {
        "status": "OFFLINE_CACHE_IDENTITIES_RECOMPOSED",
        "registry_packages": len(rows),
        "unused_preintegration_cache_entries": extras,
        "prior_verifier_attempt": "First execution exit 1 at overstrict cache-entry-set equality: cache retains iced_tiny_skia 0.14.1 while lock resolves the local fork. Corrected to verify all resolved entries and report the extra explicitly; no cache or lock mutation.",
        "packages": rows,
        "method": "Read each exact lock-nominated archive and matching sparse entry; compare archive bytes to lock and official retained index selected version, and to delivery record. No directory enumeration or HOME write.",
        "limits": "Retained index entries were not refreshed online; this establishes identity and recorded yanked state, not freshness or advisory/license clearance.",
    }
    (BASE / "verification/cache-independent.json").write_text(json.dumps(result, indent=2) + "\n")
    print(
        json.dumps(
            {
                "status": result["status"],
                "registry_packages": len(rows),
                "yanked_entries": [r for r in rows if r["index_yanked"]],
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
