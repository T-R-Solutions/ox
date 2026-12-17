"""Bind the retained Zlib notices to the exact two published VCS revisions."""

import base64
import hashlib
import json
import tomllib
from pathlib import Path

ROOT = Path("/home/rodrigo/Projetos/ox")
BASE = ROOT / "sdd/tasks/INTEGRACAO-D14-20261202"


def read(path):
    if not (path.is_file() and path.resolve(strict=True) == path):
        raise AssertionError(path)
    return path.read_bytes()


def require_sha256(data, expected):
    """Check bytes against an existing acquisition binding before using Git identity."""
    if expected is None:
        raise ValueError("Missing preexisting SHA-256 binding")
    if hashlib.sha256(data).hexdigest() != expected:
        raise ValueError("Bytes differ from preexisting SHA-256 binding")


def main():
    rows = []
    notice_receipts = json.loads(read(BASE / "preflight/zune-notices.json"))["entries"]
    for package in ("zune-core-0.4.12", "zune-jpeg-0.4.21"):
        source = (
            Path("/tmp/oxd14-cargo-home/registry/src/index.crates.io-1949cf8c6b5b557f") / package
        )
        vcs = json.loads(read(source / ".cargo_vcs_info.json"))
        manifest = tomllib.loads(read(source / "Cargo.toml").decode())
        if not (manifest["package"]["license"] == "MIT OR Apache-2.0 OR Zlib"):
            raise AssertionError
        header = read(source / "src/lib.rs").split(b"*/", 1)[0]
        if not (
            b"Copyright (c) 2023." in header and b"MIT, Apache License or Zlib license" in header
        ):
            raise AssertionError
        commit = vcs["git"]["sha1"]
        binding = json.loads(read(BASE / "preflight" / (package + "-license-binding.json")))
        notice = read(BASE / "preflight" / (package + "-LICENSE-ZLIB"))
        (notice_receipt,) = [row for row in notice_receipts if row["package"] == package]
        expected_notice_path = str(
            (BASE / "preflight" / (package + "-LICENSE-ZLIB")).relative_to(ROOT)
        )
        if (
            notice_receipt["commit"] != commit
            or notice_receipt["notice_path"] != expected_notice_path
            or notice_receipt["git_blob_sha1"] != binding["sha"]
        ):
            raise ValueError("Notice acquisition binding differs from the selected origin")
        require_sha256(notice, notice_receipt["sha256"])
        if not (binding["url"].endswith("?ref=" + commit)):
            raise AssertionError
        if not (
            binding["download_url"]
            == f"https://raw.githubusercontent.com/etemesi254/zune-image/{commit}/LICENSE-ZLIB"
        ):
            raise AssertionError
        if not (binding["name"] == binding["path"] == "LICENSE-ZLIB" and binding["type"] == "file"):
            raise AssertionError
        if not (binding["encoding"] == "base64" and base64.b64decode(binding["content"]) == notice):
            raise AssertionError
        if not (len(notice) == binding["size"] == 818):
            raise AssertionError
        if not (
            hashlib.sha1(b"blob %d\0" % len(notice) + notice, usedforsecurity=False).hexdigest()
            == binding["sha"]
        ):
            raise AssertionError
        rows.append(
            {
                "package": package,
                "vcs_subdirectory": vcs["path_in_vcs"],
                "notice_bytes": len(notice),
                "exact_commit_api_and_raw_bytes_equal": True,
                "zlib_alternative_declared": True,
                "original_header_retained_in_source": True,
            }
        )
    result = {
        "status": "ZUNE_EXACT_NOTICES_RECOMPOSED",
        "packages": rows,
        "method": "Read actual cached package VCS, manifest and original copyright header; bind each API URL to that revision; independently decode API base64, compare whole notice, derive Git blob ID and size.",
        "limits": "No network request or legal opinion. This identifies the declared Zlib alternative and its exact upstream text; source-distribution notice/header obligations remain applicable.",
    }
    (BASE / "verification/zune-independent.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
