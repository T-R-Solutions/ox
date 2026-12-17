"""Project only the eight nominal sources and a simulation-only guard adapter."""

import ast
import hashlib
import json
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]
HERE = Path(__file__).parent
ORACLE = r'''"""Read-only guard adapter. It never launches an installed or fixture binary.

The caller chooses independent assertions, metadata mutations and environment.
Use -B or sys.dont_write_bytecode=True. Source loading also disables bytecode.
"""

import ast
import importlib.machinery
import importlib.util
import os
import stat
import sys
import types
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent
NAMES = (
    "ox-f0-mutter-probe.py",
    "ox-f0-mutter-probe-bound.py",
    "ox-f0-mutter-probe-final.py",
    "ox-f0-mutter-probe-union.py",
    "ox-f0-private-bus-probe.py",
    "ox-f0-wayland-journey.py",
    "ox-f0-wayland-journey-final.py",
    "ox-f0-wayland-matrix.py",
)
TOOLS = ("Xwayland", "xprop", "mutter", "gdbus", "dbus-broker", "pw-cli", "pipewire",
         "wireplumber", "gst-launch-1.0")


def normative_model():
    """Synthetic root-owned model, not an observation of the host installation."""
    return [
        {"path": path, "mode": stat.S_IFDIR | mode, "uid": 0}
        for path, mode in (("/", 0o755), ("/usr", 0o755), ("/usr/bin", 0o555))
    ] + [{"path": "/usr/bin/" + name, "mode": stat.S_IFREG | 0o755, "uid": 0}
         for name in TOOLS]


def source_ast(name, original=False):
    if name not in NAMES:
        raise ValueError("Only the eight named source files are permitted")
    path = ROOT / "originals" / (name + ".txt") if original else ROOT / "sources" / name
    return ast.parse(path.read_bytes())


def _load(name):
    if name not in NAMES:
        raise ValueError("Only the eight named source files are permitted")
    gi = types.ModuleType("gi")
    gi.require_version = mock.Mock()
    repository = types.ModuleType("gi.repository")
    repository.Gio, repository.GLib = mock.Mock(), mock.Mock()
    gst = types.ModuleType("gi.repository.Gst")
    pil = types.ModuleType("PIL")
    pil.Image = mock.Mock()

    def run_path(path):
        if Path(path).name == "ox-f0-private-bus-probe.py":
            return {"stop": mock.Mock(), "start_bus": mock.Mock()}
        if Path(path).name == "ox-f0-wayland-journey.py":
            return {"wait_for": mock.Mock(), "RemoteDesktop": mock.Mock(), "GLib": repository.GLib}
        raise AssertionError("No unqualified module load is allowed")

    loader = importlib.machinery.SourceFileLoader("readonly_desktop_guard", str(ROOT / "sources" / name))
    module = importlib.util.module_from_spec(importlib.util.spec_from_loader(loader.name, loader))
    with (
        mock.patch.dict(sys.modules, {"gi": gi, "gi.repository": repository,
                                     "gi.repository.Gst": gst, "PIL": pil}),
        mock.patch("runpy.run_path", side_effect=run_path),
        mock.patch.object(sys, "dont_write_bytecode", True),
    ):
        loader.exec_module(module)
    return module


def invoke(name, command, nodes, *, denied_access=(), observed=None):
    """Call the real local guard with caller-supplied lstat/access responses.

    Return its actual return value or propagate its actual exception. No verdicts
    or scanner outcomes are stored in this adapter. `observed` optionally receives
    the lstat paths touched during this invocation.
    """
    module = _load(name)
    model = {item["path"]: item for item in nodes}

    def lstat(path):
        if observed is not None:
            observed.append(str(path))
        item = model.get(str(path))
        if item is None:
            raise FileNotFoundError(str(path))
        return os.stat_result((item["mode"], 1, 1, 1, item["uid"], 0, 1, 0, 0, 0))

    def forbidden(*_args, **_kwargs):
        raise AssertionError("Process execution is outside this read-only oracle")

    with (
        mock.patch.object(Path, "lstat", lstat),
        mock.patch("os.access", side_effect=lambda path, _mode: str(path) not in denied_access),
        mock.patch("subprocess.run", side_effect=forbidden),
        mock.patch("subprocess.Popen", side_effect=forbidden),
    ):
        return module.checked_desktop_command(command)
'''


def main():
    sources = json.loads((HERE / "stabilized-inputs.json").read_bytes())
    originals = json.loads((HERE / "preservation.receipt.json").read_bytes())["sources"]
    root = Path(tempfile.mkdtemp(prefix="ox-r7-desktop-readonly-", dir="/tmp"))
    (root / "sources").mkdir()
    (root / "originals").mkdir()
    manifest = {"purpose": "Normative read-only guard and call-site material; no prior execution or scanner results",
                "method": "Import oracle.py with -B, choose own metadata mutations, and invoke actual source guard via invoke(name, command, nodes). source_ast provides actual current/original ASTs without executing functions.",
                "constraints": ["Exactly nine literal /usr/bin paths; no PATH lookup",
                                "Root uid0 required; mapped65534 is a negative case",
                                "Regular executable file, root-owned protected executable ancestors, no SUID/SGID or group/other write",
                                "29 desktop sites (27 direct literal argv heads and two existing GST pipeline argv heads)",
                                "Other argv, CWD, environment, cleanup and app picker semantics must remain unchanged",
                                "Eighteen original probe/bus sites already used restricted PATH; do not infer inherited-PATH hijack there"],
                "inputs": []}
    for current, original in zip(sources, originals, strict=True):
        for data, path, category in ((current, ROOT / current["path"], "sources"),
                                     (original, ROOT / original["original"], "originals")):
            content = path.read_bytes()
            if hashlib.sha256(content).hexdigest() != data["sha256"]:
                raise ValueError(f"Source drift: {path}")
            target = root / category / path.name
            with target.open("xb") as out:
                out.write(content)
            target.chmod(0o444)
            manifest["inputs"].append({"path": str(target), "sha256": hashlib.sha256(content).hexdigest()})
    ast.parse(ORACLE)
    with (root / "oracle.py").open("x") as out:
        out.write(ORACLE)
    (root / "oracle.py").chmod(0o444)
    manifest["inputs"].append({"path": str(root / "oracle.py"),
                               "sha256": hashlib.sha256((root / "oracle.py").read_bytes()).hexdigest()})
    with (root / "manifest.json").open("x") as out:
        json.dump(manifest, out, indent=2)
    (root / "manifest.json").chmod(0o444)
    for path in sorted((path for path in root.rglob("*") if path.is_dir()), reverse=True):
        path.chmod(0o555)
    root.chmod(0o555)
    print(str(root / "manifest.json"))


if __name__ == "__main__":
    main()
