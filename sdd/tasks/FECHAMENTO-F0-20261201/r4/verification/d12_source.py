"""Recompose source/license provenance and inspect exact D12 scanner preservation."""

import hashlib
import json
import re
import tarfile
import tomllib
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = Path("/tmp/ox-f0-r4-candidate-D12")
ARCHIVE = Path(
    "/home/rodrigo/Projetos/ox/.cache/ox/cargo-home/registry/cache/index.crates.io-1949cf8c6b5b557f/tiny-skia-0.11.4.crate"
)


def read(path):
    if not (all(not p.is_symlink() for p in [path, *path.parents])):
        raise AssertionError
    return path.read_bytes()


def body(source, function):
    start = source.index("fn " + function + "(")
    left = source.index("{", start)
    depth, right = 1, left + 1
    while depth:
        depth += (source[right] == "{") - (source[right] == "}")
        right += 1
    return source[left:right]


def main():
    lock = tomllib.loads(read(Path("/tmp/ox-f0-r4-candidate-D2/application/Cargo.lock")).decode())
    (package,) = [
        p for p in lock["package"] if p["name"] == "tiny-skia" and p["version"] == "0.11.4"
    ]
    if not (hashlib.sha256(read(ARCHIVE)).hexdigest() == package["checksum"]):
        raise AssertionError
    with tarfile.open(ARCHIVE) as tf:
        members = tf.getmembers()
        if not (
            all(
                m.isfile()
                and m.name.startswith("tiny-skia-0.11.4/")
                and (".." not in Path(m.name).parts)
                for m in members
            )
        ):
            raise AssertionError
        files = {m.name.split("/", 1)[1]: tf.extractfile(m).read() for m in members}
    changed = [name for name, raw in files.items() if read(ROOT / "tiny-skia-0.11.4" / name) != raw]
    if not (tomllib.loads(files["Cargo.toml"].decode())["package"]["license"] == "BSD-3-Clause"):
        raise AssertionError
    notices = [name for name in files if name.startswith("LICENSE")]
    if not (
        notices and all(read(ROOT / "tiny-skia-0.11.4" / name) == files[name] for name in notices)
    ):
        raise AssertionError
    old = files["src/painter.rs"].decode()
    new = read(ROOT / "tiny-skia-0.11.4/src/painter.rs").decode()

    def compact(s):
        return re.sub("\\s", "", s)

    # Pixmap::fill_path occurs before PixmapMut::fill_path; select the implementation
    # by its actual rejection branch rather than comparing the forwarding facade.
    choices = [body(old[m.start() :], "fill_path") for m in re.finditer(r"pub fn fill_path\(", old)]
    (original,) = [compact(c) for c in choices if "is_too_big_for_math(path)" in c]
    candidate = compact(body(new, "fill_path_impl"))
    candidate = candidate.replace(
        "blitter.set_output_exclusions(excluded);blitter.set_output_clip(output_clip);", ""
    )
    candidate = candidate.replace(
        "self.fill_path_impl(&path,&paint,fill_rule,Transform::identity(),mask,excluded,output_clip,)",
        "self.fill_path(&path,&paint,fill_rule,Transform::identity(),mask)",
    )
    if not (candidate == original):
        raise AssertionError(
            "Default scanner/body changed beyond opt-in blitter setter and recursion threading"
        )
    original_engine = read(
        Path("/tmp/ox-f0-r4-candidate-D2/iced_tiny_skia-0.14.0/src/engine.rs")
    ).decode()
    engine = read(ROOT / "iced_tiny_skia-0.14.0/src/engine.rs").decode()
    reference_equal = body(original_engine, "draw_quad") == body(engine, "draw_quad_reference")
    if not (reference_equal):
        raise AssertionError
    result = {
        "status": "D12_SOURCE_RECOMPOSED",
        "archive_members": len(files),
        "archive_checksum_matches_qualified_lock": True,
        "license": "BSD-3-Clause",
        "notices_exact_archive": notices,
        "archive_members_changed": changed,
        "default_scanner_normalized_body_preserved": True,
        "quad_reference_body_exact_D2": reference_equal,
        "method": "Read archive against original qualified lock; compare each named member and license bytes; extract real function bodies and normalize only documented output setters/recursion changes.",
        "limits": "Frozen D12 sources observed. No independent build or runtime claim in this source-only reducer. Native/raster replay, graph, source/build/binary bindings and final source snapshot remain separate.",
    }
    (HERE / "D12-source-independent.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
