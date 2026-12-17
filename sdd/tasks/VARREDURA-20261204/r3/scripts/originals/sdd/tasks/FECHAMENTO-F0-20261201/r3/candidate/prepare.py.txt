#!/usr/bin/env python3
"""Bounded clone of the 194 previously identified regular files; no discovery."""
import difflib
import hashlib
import json
import os
from pathlib import Path
import stat
import tarfile
import tempfile

REPO = Path('/home/rodrigo/Projetos/ox')
TASK = REPO / 'sdd/tasks/FECHAMENTO-F0-20261201'
OUT = TASK / 'r3/candidate'
BASE = Path('/tmp/ox-f0-client-20261201-nflmesyc')
REG = REPO / '.cache/ox/cargo-home/registry/src/index.crates.io-1949cf8c6b5b557f/iced_tiny_skia-0.14.1'
ARCHIVE = Path('/tmp/ox-f0-r3-origin-iN6qcGOQ/iced_tiny_skia-0.14.0.crate')

def raw(path):
    for p in [path, *path.parents]:
        if p.is_symlink():
            raise RuntimeError(f'symlink refused: {p}')
    assert stat.S_ISREG(path.stat().st_mode), path
    return path.read_bytes()

def sha(value):
    return hashlib.sha256(value).hexdigest()

def save(name, value):
    (OUT / name).write_text(json.dumps(value, indent=2) + '\n')

def main():
    assert not (OUT / 'location.json').exists(), 'refuse to replace an existing candidate location'
    manifest = json.loads(raw(TASK / 'client/union-clone.json'))['source_inputs']
    observed = {p: sha(raw(Path(p))) for p in manifest}
    assert observed == manifest
    assert sha(raw(ARCHIVE)) == 'fe0acf8b75a3bc914aff5f2329fdffc1b36eeaea29dda0e4bd232f1c62e9cc3d'
    root = Path(tempfile.mkdtemp(prefix='ox-f0-r3-candidate-'))
    save('location.json', {'root': str(root), 'allowed_reads': list(manifest) + [str(ARCHIVE)],
        'allowed_writes': [str(root), str(OUT)], 'target_reuse': '/tmp/ox-f0-union-20261201-0ghmbk1h/application/target'})
    # No source tree traversal: the exact named manifest is the copy allowlist.
    for variant in ['A', 'B', 'C']:
        target = root / variant
        for name, expected in manifest.items():
            source = Path(name)
            if source.is_relative_to(BASE):
                relative = source.relative_to(BASE)
            elif source.is_relative_to(REG):
                if variant != 'A':
                    continue
                relative = Path('iced_tiny_skia-0.14.1') / source.relative_to(REG)
            else:
                raise RuntimeError('input outside declared roots')
            value = raw(source)
            assert sha(value) == expected
            destination = target / relative
            destination.parent.mkdir(parents=True, exist_ok=True)
            destination.write_bytes(value)
            assert sha(raw(destination)) == expected == sha(raw(source))
        if variant != 'A':
            with tarfile.open(ARCHIVE, 'r:gz') as archive:
                for member in archive.getmembers():
                    rel = Path(member.name)
                    assert rel.parts[0] == 'iced_tiny_skia-0.14.0' and '..' not in rel.parts and not rel.is_absolute()
                    assert member.isdir() or member.isfile(), 'archive link/special refused'
                    if member.isfile():
                        destination = target / rel
                        destination.parent.mkdir(parents=True, exist_ok=True)
                        destination.write_bytes(archive.extractfile(member).read())
        tiny = target / f'iced_tiny_skia-0.14.{1 if variant == "A" else 0}'
        cargo = target / 'application/Cargo.toml'
        before = raw(cargo).decode()
        after = before + f'iced_tiny_skia = {{ path = "../{tiny.name}" }}\n'
        cargo.write_text(after)
        (OUT / f'{variant}-manifest.diff').write_text(''.join(difflib.unified_diff(before.splitlines(True), after.splitlines(True))))
        # Native journeys use current standard desktop harness, not old collector.
        native = REPO / 'application/crates/ox-app/tests/desktop.rs'
        desktop = target / 'application/crates/ox-app/tests/desktop.rs'
        desktop.write_bytes(raw(native))
        save(f'{variant}-initial.json', {'root': str(target), 'application': str(target/'application'),
            'native_source': str(native), 'native_source_sha256': sha(raw(native)),
            'copied_inputs': observed, 'tiny_skia': str(tiny)})
    assert observed == {p: sha(raw(Path(p))) for p in manifest}
    save('source-copy.json', {'root': str(root), 'input_hashes': observed, 'pre_post_equal': True,
        'method': 'exact allowlist; reject symlink in every ancestor; source pre/copy/post hashes; no target/cache/git copied',
        'limits': 'instruction separation; no hostile concurrent filesystem adversary protection'})
    print(root)

if __name__ == '__main__':
    main()
