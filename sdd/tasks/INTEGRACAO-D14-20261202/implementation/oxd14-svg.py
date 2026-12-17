import runpy
from pathlib import Path

builder_path = Path(__file__).absolute().with_name("oxd14-build.py")
if not builder_path.is_file() or builder_path.resolve() != builder_path:
    raise ValueError("Expected the regular versioned builder next to this script")
_build_namespace = runpy.run_path(str(builder_path), run_name="module")
globals().update(_build_namespace)
APP = _build_namespace["APP"]
ENV = _build_namespace["ENV"]
OUT = _build_namespace["OUT"]
run = _build_namespace["run"]
save = _build_namespace["save"]
sha = _build_namespace["sha"]
snapshot = _build_namespace["snapshot"]
sys = _build_namespace["sys"]
MODE = sys.argv[1]
renderer = APP / "vendor/iced_tiny_skia-0.14.0"
env = ENV.copy()
env["OX_F0_SVG_ASSETS"] = str(APP / "crates/ox-ui/assets/identity")
env["OX_F0_SVG_OUT"] = str(OUT / ("raster-svg-" + MODE))
args = [
    "cargo",
    "test",
    "-p",
    "ox-ui",
    "-p",
    "iced_tiny_skia",
    "--lib",
    "--locked",
    "--offline",
    "f0_svg_",
    "--",
    "--nocapture",
    "--test-threads=1",
]
if MODE == "control":
    env["OX_F0_SVG_TEXT_SUPPORTED"] = "1"
    save("raster-svg-control-inputs.json", snapshot())
    run("raster-svg-control", args, env=env)
elif MODE == "after":
    env["OX_F0_SVG_CONTROL"] = str(OUT / "raster-svg-control")
    run("raster-svg-after", args, env=env)
    save("raster-svg-after-inputs.json", snapshot())
    rows = []
    for p in sorted((OUT / "raster-svg-after").iterdir()):
        control = OUT / "raster-svg-control" / p.name
        if not (p.read_bytes() == control.read_bytes()):
            raise AssertionError
        rows.append(
            {
                "name": p.name,
                "bytes": p.stat().st_size,
                "control_sha256": sha(control),
                "after_sha256": sha(p),
                "identical": True,
            }
        )
    if not (len(rows) == 24):
        raise AssertionError
    save(
        "raster-svg-integral-comparison.json",
        {
            "files": rows,
            "cases": 12,
            "all_rgba_and_metadata_equal": True,
            "text_feature_boundary_after": "text-only SVG produces transparent raster; Iced text unaffected",
        },
    )
else:
    raise SystemExit("control or after")
