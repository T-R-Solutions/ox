"""Strict in-memory reconstruction of the two integrated vendors."""

import argparse
import hashlib
import json
import re
import tarfile
from pathlib import Path

ROOT = Path("/home/rodrigo/Projetos/ox")
OLD = ROOT / "sdd/tasks/FECHAMENTO-F0-20261201"
HERE = ROOT / "sdd/tasks/INTEGRACAO-D14-20261202/verification"


def read(path):
    if not (path.is_file() and path.resolve(strict=True) == path):
        raise AssertionError(path)
    return path.read_bytes()


def apply(source_bytes, diff):
    source = source_bytes.splitlines(keepends=True)
    lines = diff.splitlines(keepends=True)
    if not (lines[0].startswith(b"--- ") and lines[1].startswith(b"+++ ")):
        raise AssertionError
    result, position, cursor, hunks = [], 0, 2, 0
    while cursor < len(lines):
        match = re.fullmatch(rb"@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@[^\n]*\n", lines[cursor])
        if not (match):
            raise AssertionError(lines[cursor])
        start, count, new_start, new_count = [
            int(x) if x is not None else 1 for x in match.groups()
        ]
        old_index = start - 1 if start else 0
        if not (old_index >= position):
            raise AssertionError
        result.extend(source[position:old_index])
        position = old_index
        if not (len(result) == (new_start - 1 if new_start else 0)):
            raise AssertionError
        used_old = used_new = 0
        cursor += 1
        while used_old < count or used_new < new_count:
            tag, content = lines[cursor][:1], lines[cursor][1:]
            if tag not in (b" ", b"-", b"+"):
                raise AssertionError
            if tag in (b" ", b"-"):
                if not (source[position] == content):
                    raise AssertionError((hunks, position))
                position += 1
                used_old += 1
            if tag in (b" ", b"+"):
                result.append(content)
                used_new += 1
            cursor += 1
        if not (used_old == count and used_new == new_count):
            raise AssertionError
        hunks += 1
    result.extend(source[position:])
    return b"".join(result), hunks


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--svg-final", action="store_true")
    args = parser.parse_args()
    old_plan = json.loads(read(OLD / "r4/optimization/D12-rebuild.json"))
    archive = Path(old_plan["tiny_skia_archive"]["path"])
    if not (
        archive
        == ROOT
        / ".cache/ox/cargo-home/registry/cache/index.crates.io-1949cf8c6b5b557f/tiny-skia-0.11.4.crate"
    ):
        raise AssertionError
    if not (hashlib.sha256(read(archive)).hexdigest() == old_plan["tiny_skia_archive"]["sha256"]):
        raise AssertionError
    tiny = {}
    with tarfile.open(archive) as bundle:
        for member in bundle.getmembers():
            name = Path(member.name)
            if not (not name.is_absolute() and ".." not in name.parts):
                raise AssertionError
            if not (name.parts[0] == "tiny-skia-0.11.4" and (member.isfile() or member.isdir())):
                raise AssertionError
            if member.isfile():
                key = name.relative_to("tiny-skia-0.11.4").as_posix()
                if not (key not in tiny):
                    raise AssertionError
                tiny[key] = bundle.extractfile(member).read()
    source_names = [
        "Cargo.toml",
        "Cargo.toml.orig",
        ".cargo_vcs_info.json",
        "Cargo.lock",
        "LICENSE",
        "src/engine.rs",
        "src/geometry.rs",
        "src/layer.rs",
        "src/lib.rs",
        "src/primitive.rs",
        "src/raster.rs",
        "src/settings.rs",
        "src/text.rs",
        "src/vector.rs",
        "src/window.rs",
        "src/window/compositor.rs",
    ]
    renderer = {name: read(Path("/tmp/oxd14-v-pristine") / name) for name in source_names}
    trees = {"iced_tiny_skia-0.14.0": renderer, "tiny-skia-0.11.4": tiny}
    rows = []
    for row in old_plan["consolidated_patches"]:
        patch = ROOT / row["file"]
        if not (patch.is_relative_to(OLD / "r4/optimization")):
            raise AssertionError
        body = read(patch)
        if not (hashlib.sha256(body).hexdigest() == row["sha256"]):
            raise AssertionError
        package = "iced_tiny_skia-0.14.0" if "renderer" in patch.name else "tiny-skia-0.11.4"
        rel = row["target"].split(package + "/", 1)[1]
        result, hunks = apply(trees[package][rel], body)
        if not (hashlib.sha256(result).hexdigest() == row["target_sha256"]):
            raise AssertionError
        trees[package][rel] = result
        rows.append(
            {"patch": str(patch.relative_to(ROOT)), "package": package, "path": rel, "hunks": hunks}
        )
    for name in ("offscreen", "mask", "text_damage"):
        renderer[f"src/f0_{name}.rs"] = read(OLD / f"r4/equivalence/D2-f0_{name}.rs")
    renderer["src/f0_repaint.rs"] = read(OLD / "r4/optimization/D12-f0_repaint.rs")
    for rel, final in [
        ("src/engine.rs", "D14-final-engine.rs"),
        ("src/f0_repaint.rs", "D14-final-f0_repaint.rs"),
    ]:
        patch = OLD / (
            "r5/implementation/D14-consolidated-iced_tiny_skia-0.14.0_"
            + rel.replace("/", "_")
            + ".diff"
        )
        result, hunks = apply(renderer[rel], read(patch))
        if not (result == read(OLD / "r5/implementation" / final)):
            raise AssertionError
        renderer[rel] = result
        rows.append(
            {
                "patch": str(patch.relative_to(ROOT)),
                "package": "iced_tiny_skia-0.14.0",
                "path": rel,
                "hunks": hunks,
            }
        )
    if args.svg_final:

        def replace_once(body, before, after):
            if not (body.count(before) == 1):
                raise AssertionError
            return body.replace(before, after)

        vector = renderer["src/vector.rs"]
        control = HERE.parent / "implementation/source-svg-control"
        control_vector = vector.replace(
            b"use std::sync::Arc;\n",
            b'use std::sync::Arc;\n\n#[cfg(test)]\n#[path = "f0_svg.rs"]\nmod f0_svg;\n',
        )
        if not (read(control / "vendor_iced_tiny_skia-0.14.0_src_vector.rs") == control_vector):
            raise AssertionError
        vector = replace_once(control_vector, b"use std::sync::Arc;\n", b"")
        vector = replace_once(vector, b"    fontdb: Option<Arc<usvg::fontdb::Database>>,\n", b"")
        start = vector.index(b"        // TODO: Reuse `cosmic-text` font database\n")
        end = vector.index(b"        if let hash_map::Entry::Vacant(entry)", start)
        vector = (
            vector[:start] + b"        let options = usvg::Options::default();\n\n" + vector[end:]
        )
        renderer["src/vector.rs"] = vector
        renderer["Cargo.toml"] = replace_once(
            renderer["Cargo.toml"],
            b'[dependencies.resvg]\nversion = "0.45"\noptional = true\n',
            b'[dependencies.resvg]\nversion = "0.45"\noptional = true\ndefault-features = false\nfeatures = ["raster-images"]\n',
        )
        test = read(control / "vendor_iced_tiny_skia-0.14.0_src_f0_svg.rs")
        setup = b'    // Control-only setup: use the retained font fixture instead of host fonts.\n    let mut fontdb = usvg::fontdb::Database::new();\n    fontdb.load_font_data(std::fs::read(std::env::var_os("OX_F0_OFFSCREEN_FONT").unwrap()).unwrap());\n    cache.fontdb = Some(Arc::new(fontdb));\n'
        renderer["src/f0_svg.rs"] = replace_once(test, setup, b"")
    checked = []
    for package, files in trees.items():
        for name, expected in files.items():
            path = ROOT / "application/vendor" / package / name
            if not (read(path) == expected):
                raise AssertionError(path)
            checked.append(str(path.relative_to(ROOT)))
    if not (
        json.loads(tiny[".cargo_vcs_info.json"])["git"]["sha1"]
        == "ce3fe9bab0659fb928d6c22c03b74e009a8a2b77"
    ):
        raise AssertionError
    result = {
        "status": "BOTH_VENDOR_SOURCES_RECONSTRUCTED_EXACTLY",
        "patches": rows,
        "svg_final_delta": args.svg_final,
        "files_compared_to_actual_product": checked,
        "tiny_publication_files": len(tiny),
        "tiny_notice_verbatim": True,
        "renderer_notice_matches_verified_origin": True,
        "method": "Strict in-memory unified-hunk application, check every context/deletion and hunk count, compare complete reconstructed bytes to actual product. Renderer starts at independently recovered pristine; tiny-skia starts from checksum-qualified retained publication. Four test modules and D14 final snapshots checked.",
        "svg_method": "When --svg-final: verify control vector is pristine plus cfg(test) module only; independently reconstruct removal of Arc/fontdb and default options, exact resvg features, and final fifth test module from control minus its isolated font setup."
        if args.svg_final
        else None,
        "limits": "No compilation, no binary equivalence claim; OX-NOTICE documents local provenance and is reviewed separately. Original renderer archive absent as recorded by origin replay.",
    }
    (
        HERE
        / ("patches-svg-final-independent.json" if args.svg_final else "patches-independent.json")
    ).write_text(json.dumps(result, indent=2) + "\n")
    print(
        json.dumps(
            {k: v for k, v in result.items() if k != "files_compared_to_actual_product"}, indent=2
        )
    )


if __name__ == "__main__":
    main()
