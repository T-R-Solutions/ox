"""Bind the twelve authorized archive members separately from supporting inputs."""

import hashlib
import json

BINDINGS_SHA256 = "733399c29b0d84c5c86d7c5d75e6c944166085f1aef6edb9041ce2ff389e217b"
TREE_SHA256 = "bced492cdb53b5bea69521e77d3fa23d29707562157b5139778ff3389d1b442d"
ARCHIVE_SHA256 = "fe0acf8b75a3bc914aff5f2329fdffc1b36eeaea29dda0e4bd232f1c62e9cc3d"
PREFIX = "iced_tiny_skia-0.14.0/"
MEMBERS = (
    "Cargo.toml", "src/engine.rs", "src/geometry.rs", "src/layer.rs",
    "src/lib.rs", "src/primitive.rs", "src/raster.rs", "src/settings.rs",
    "src/text.rs", "src/vector.rs", "src/window/compositor.rs", "src/window.rs",
)
AUXILIARIES = {"Cargo.toml": "upstream-workspace.toml", "LICENSE": "upstream-LICENSE"}


def pinned_json(raw, expected):
    if hashlib.sha256(raw).hexdigest() != expected:
        raise ValueError("Preserved input differs from its fixed binding")
    return json.loads(raw)


def derive(bindings_raw, tree_raw):
    """Derive a prospective input contract; perform no archive or network operation."""
    bindings = pinned_json(bindings_raw, BINDINGS_SHA256)
    tree = pinned_json(tree_raw, TREE_SHA256)
    rows = bindings["checked_blobs"]
    by_name = {row["upstream_path"]: row for row in rows}
    wanted = {"tiny_skia/" + name for name in MEMBERS}
    if len(rows) != len(by_name) or set(by_name) != wanted | AUXILIARIES.keys():
        raise ValueError("The exact twelve package and two auxiliary identities are required")
    if bindings["archive_sha256"] != ARCHIVE_SHA256 or tree["truncated"]:
        raise ValueError("Archive or complete tree contract differs")
    package = []
    auxiliary = []
    for name in MEMBERS:
        member = "Cargo.toml.orig" if name == "Cargo.toml" else name
        package.append(dict(by_name["tiny_skia/" + name], archive_member=PREFIX + member))
    for name, source in AUXILIARIES.items():
        auxiliary.append(dict(by_name[name], source_file=source))
    return {
        "schema": 1,
        "archive": {"name": "iced_tiny_skia-0.14.0.crate", "sha256": ARCHIVE_SHA256},
        "package_blobs": package,
        "auxiliary_blobs": auxiliary,
        "tree_object_count": 1 + sum(row["type"] == "tree" for row in tree["tree"]),
        "source_bindings_sha256": BINDINGS_SHA256,
        "source_tree_sha256": TREE_SHA256,
        "scope": "Offline consistency with preserved public records; no fresh external authentication.",
    }


def validate(delivered, bindings_raw, tree_raw):
    if delivered != derive(bindings_raw, tree_raw):
        raise ValueError("Delivered membership, role, digest or count differs from the source contract")
