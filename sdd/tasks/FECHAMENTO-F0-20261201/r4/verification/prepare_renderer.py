"""Freeze the exact named D3 test executable; does not run it."""

import hashlib
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = Path("/tmp/ox-f0-r4-verify-renderer")


def regular(path):
    if not (all(not part.is_symlink() for part in [path, *path.parents])):
        raise AssertionError
    if not (path.is_file()):
        raise AssertionError


def main():
    log = (HERE.parent / "optimization/D3-restricted-final.log").read_text()
    matches = re.findall(
        r"Running unittests src/lib.rs \((/tmp/ox-f0-union-20261201-0ghmbk1h/application/target/debug/deps/iced_tiny_skia-[a-f0-9]+)\)",
        log,
    )
    if not (len(matches) == 1):
        raise AssertionError
    source = Path(matches[0])
    regular(source)
    before = source.read_bytes()
    OUT.mkdir(exist_ok=True)
    if not (not OUT.is_symlink()):
        raise AssertionError
    target = OUT / "renderer-test"
    if target.exists():
        regular(target)
        if not (target.read_bytes() == before):
            raise AssertionError
    else:
        with target.open("xb") as stream:
            stream.write(before)
        target.chmod(0o700)
    copied = target.read_bytes()
    after = source.read_bytes()
    if not (before == copied == after):
        raise AssertionError
    digest = hashlib.sha256(before).hexdigest()
    metadata = {
        "source": str(source),
        "copy": str(target),
        "bytes": len(before),
        "pre_sha256": digest,
        "copy_sha256": hashlib.sha256(copied).hexdigest(),
        "post_sha256": hashlib.sha256(after).hexdigest(),
        "pre_copy_post_equal": True,
        "source_build_record": str(HERE.parent / "optimization/D3-restricted-final.json"),
        "source_build_log": str(HERE.parent / "optimization/D3-restricted-final.log"),
        "execution": "not yet executed; awaiting coordinator CPU window",
        "retention": "External binary above 1 MiB, retained at exact /tmp path; no repository binary copy",
        "limits": "Copy of previously built test executable, not an independent rebuild. Source bindings and actual tests must be observed separately.",
    }
    (HERE / "renderer-replay-input.json").write_text(json.dumps(metadata, indent=2) + "\n")
    print(json.dumps({k: v for k, v in metadata.items() if "sha256" not in k}, indent=2))


if __name__ == "__main__":
    main()
