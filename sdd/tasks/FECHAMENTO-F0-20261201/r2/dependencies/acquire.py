#!/usr/bin/env python3
"""Public textual evidence only; no package acquisition and no private upload.

Reads only this task's dependencies.json; writes only r2/dependencies and
r2/origin. URLs use fixed primary hosts; package download endpoints are absent.
Each HTTP body is capped at 1 MiB. Fresh acquisition uses --fetch; offline
analysis lives separately. This script neither executes fetched content nor
refreshes cargo-audit.
"""

import argparse
import concurrent.futures
import datetime
import hashlib
import json
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

TASK = Path(__file__).resolve().parents[2]
DEP = TASK / "r2/dependencies"
ORIGIN = TASK / "r2/origin"
LIMIT = 1024 * 1024
HOSTS = {"api.github.com", "raw.githubusercontent.com", "crates.io", "docs.rs"}


def validate_text_url(url):
    """Check every request before its transport or redirect is followed."""
    if not isinstance(url, str) or any(ord(char) <= 32 or ord(char) == 127 for char in url):
        raise ValueError("URL contains whitespace or control characters")
    parts = urllib.parse.urlsplit(url)
    if parts.scheme != "https" or parts.hostname not in HOSTS:
        raise ValueError("Text acquisition requires HTTPS on a declared primary host")
    if parts.username is not None or parts.password is not None or parts.port not in (None, 443):
        raise ValueError("Unexpected URL credentials or port")
    path = urllib.parse.unquote(parts.path).lower()
    if "/download" in path or path.endswith((".crate", ".tar.gz", ".zip")):
        raise ValueError("Package acquisition is outside the textual review contract")
    return url


class TextRedirectHandler(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        validate_text_url(newurl)
        redirected = super().redirect_request(req, fp, code, msg, headers, newurl)
        if redirected is not None:
            validate_text_url(redirected.full_url)
        return redirected


def fetch(url, target):
    validate_text_url(url)
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": "Ox-F0-textual-review/1.0",
            "Accept": "application/json,text/plain,text/html",
        },
    )
    started = datetime.datetime.now(datetime.UTC).isoformat()
    opener = urllib.request.build_opener(TextRedirectHandler())
    try:
        response = opener.open(req, timeout=40)
    except urllib.error.HTTPError as err:
        response = err
    with response:
        validate_text_url(response.geturl())
        body = response.read(LIMIT + 1)
        if len(body) > LIMIT:
            raise RuntimeError(f"Body exceeds 1 MiB: {url}")
        body.decode("utf-8")  # refuse binary/non-text inputs
        target.parent.mkdir(parents=True, exist_ok=True)
        with target.open("xb") as stream:
            stream.write(body)
        return {
            "url": url,
            "final_url": response.geturl(),
            "requested_utc": started,
            "http": response.status,
            "content_type": response.headers.get("Content-Type"),
            "server_date": response.headers.get("Date"),
            "path": str(target.relative_to(TASK)),
            "bytes": len(body),
            "sha256": hashlib.sha256(body).hexdigest(),
        }


def save(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=2, ensure_ascii=False) + "\n")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--fetch", action="store_true", required=True)
    parser.parse_args()
    jobs = [
        (
            "https://api.github.com/repos/rustsec/advisory-db/commits/main",
            DEP / "sources/head.json",
        ),
        (
            "https://crates.io/api/v1/crates/iced_tiny_skia/0.14.1",
            ORIGIN / "sources/crates-metadata.json",
        ),
        (
            "https://docs.rs/crate/iced_tiny_skia/0.14.1/source/",
            ORIGIN / "sources/docs-package-list.html",
        ),
        (
            "https://raw.githubusercontent.com/iced-rs/iced/0ecf60664df7b8ac7d7aef5f7279d5323027f693/LICENSE",
            ORIGIN / "sources/exact-LICENSE.txt",
        ),
        (
            "https://api.github.com/repos/iced-rs/iced/commits/0ecf60664df7b8ac7d7aef5f7279d5323027f693",
            ORIGIN / "sources/exact-commit.json",
        ),
        (
            "https://docs.rs/crate/iced_tiny_skia/0.14.1/source/Cargo.toml.orig",
            ORIGIN / "sources/docs-Cargo.toml.orig.html",
        ),
        (
            "https://docs.rs/crate/iced_tiny_skia/0.14.1/source/.cargo_vcs_info.json",
            ORIGIN / "sources/docs-vcs.html",
        ),
    ]
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        results = list(pool.map(lambda job: fetch(*job), jobs))
    save(ORIGIN / "acquisition.json", results[1:])
    head = json.loads((DEP / "sources/head.json").read_text())
    if not (results[0]["http"] == 200):
        raise AssertionError
    sha = head["sha"]
    tree = fetch(
        f"https://api.github.com/repos/rustsec/advisory-db/git/trees/{sha}?recursive=1",
        DEP / "sources/tree.json",
    )
    results = [results[0], tree]
    save(DEP / "acquisition.json", results)
    entries = json.loads((DEP / "sources/tree.json").read_text())
    if not (tree["http"] == 200 and entries["truncated"] is False):
        raise AssertionError
    graph = json.loads((TASK / "dependencies.json").read_text())
    names = {p["name"] for p in graph["packages"]}
    paths = [
        e["path"]
        for e in entries["tree"]
        if e["type"] == "blob"
        and e["path"].startswith("crates/")
        and e["path"].endswith(".md")
        and e["path"].split("/")[1] in names
    ]
    selection = {
        "commit": sha,
        "commit_date": head["commit"]["committer"]["date"],
        "truncated": False,
        "tree_entries": len(entries["tree"]),
        "all_crate_advisories": sum(
            e["type"] == "blob" and e["path"].startswith("crates/") and e["path"].endswith(".md")
            for e in entries["tree"]
        ),
        "graph_packages": len(graph["packages"]),
        "names": sorted(names),
        "selected_paths": sorted(paths),
    }
    save(DEP / "selection.json", selection)
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        advisories = list(
            pool.map(
                lambda path: fetch(
                    f"https://raw.githubusercontent.com/rustsec/advisory-db/{sha}/{path}",
                    DEP / "sources" / path,
                ),
                paths,
            )
        )
    save(DEP / "acquisition.json", results + advisories)
    if not (all(r["http"] == 200 for r in advisories)):
        raise AssertionError
    print(
        json.dumps(
            {
                "commit": sha,
                "selected": len(paths),
                "origin_http": [
                    r["http"] for r in json.loads((ORIGIN / "acquisition.json").read_text())
                ],
            }
        )
    )


if __name__ == "__main__":
    main()
