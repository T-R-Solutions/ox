"""Copy only the 389 frozen D12 inputs; add the single authorized profile override."""
from pathlib import Path
import difflib
import hashlib
import json
import tomllib

OUT = Path(__file__).resolve().parent
BASE = Path('/tmp/ox-f0-r4-candidate-D12')
ROOT = Path('/tmp/ox-f0-r5-candidate-D12P')
CONTROL = OUT.parents[1] / 'r4/optimization'

def sha(data):
    return hashlib.sha256(data).hexdigest()

def save(name, value):
    (OUT / name).write_text(json.dumps(value, indent=2, ensure_ascii=False) + '\n')

def main():
    source = CONTROL / 'D12-pre-build-inputs.json'
    inputs = json.loads(source.read_text())
    assert len(inputs) == 389
    # Validate the complete allowlist and bytes before creating the candidate.
    for name, digest in inputs.items():
        path = Path(name)
        assert path.is_relative_to(BASE) and 'auditor' not in path.parts
        assert all(not p.is_symlink() for p in [path, *path.parents])
        assert sha(path.read_bytes()) == digest, name
    ROOT.mkdir(exist_ok=False)
    copied = {}
    for name, digest in inputs.items():
        src = Path(name)
        data = src.read_bytes()
        assert sha(data) == digest
        dst = ROOT / src.relative_to(BASE)
        dst.parent.mkdir(parents=True, exist_ok=True)
        dst.write_bytes(data)
        assert sha(src.read_bytes()) == sha(dst.read_bytes()) == digest
        copied[str(dst)] = digest
    save('source-copy.json', {'control_manifest': str(source), 'control_manifest_sha256': sha(source.read_bytes()), 'inputs': copied})
    manifest = ROOT / 'application/Cargo.toml'
    before = manifest.read_text()
    needle = '[profile.dev.package.tiny-skia]\nopt-level = 3\n'
    assert before.count(needle) == 1
    after = before.replace(needle, needle + '\n[profile.dev.package.iced_tiny_skia]\nopt-level = 3\n')
    old, new = tomllib.loads(before), tomllib.loads(after)
    assert new['profile']['dev']['package'].pop('iced_tiny_skia') == {'opt-level': 3}
    assert old == new
    manifest.write_text(after)
    (OUT / 'profile.diff').write_text(''.join(difflib.unified_diff(before.splitlines(True), after.splitlines(True), fromfile='D12/application/Cargo.toml', tofile='D12P/application/Cargo.toml')))
    post = {str(ROOT / Path(name).relative_to(BASE)): sha((ROOT / Path(name).relative_to(BASE)).read_bytes()) for name in inputs}
    changed = [name for name, digest in post.items() if copied[name] != digest]
    assert changed == [str(manifest)]
    save('pre-build-inputs.json', post)
    save('source-deltas.json', {'control': str(BASE), 'candidate': str(ROOT), 'copied_inputs': 389, 'changed': changed, 'profile': 'dev; tiny-skia opt-level=3; iced_tiny_skia opt-level=3', 'all_other_388_bytes_equal': True, 'hypothesis': 'Optimizing D12 renderer composition code reduces its heavy frame and action-to-pixel latency without changing exact raster. Native contrast uses unchanged collector, ROI and sampling; effect is not yet observed.', 'control_profile': 'dev; tiny-skia opt-level=3; iced_tiny_skia unoptimized', 'prediction': 'Heavy frame cost falls; next lightweight frame and pixel-poll remainder are not claimed as eliminated.', 'constraints': 'No algorithm, fixture, instrument, feature, lockfile, toolchain, canonical profile or ADR changes.'})
    print('D12P prepared: 389 bound inputs, 1 profile delta, 388 byte-identical inputs')

if __name__ == '__main__':
    main()
