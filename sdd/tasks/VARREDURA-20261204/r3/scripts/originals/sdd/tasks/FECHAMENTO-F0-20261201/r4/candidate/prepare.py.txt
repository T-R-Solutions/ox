#!/usr/bin/env python3
"""Exact r3 B allowlist plus pristine qualified archive; no tree discovery."""
from pathlib import Path
import hashlib, json, tarfile

REPO=Path('/home/rodrigo/Projetos/ox')
TASK=REPO/'sdd/tasks/FECHAMENTO-F0-20261201'
OUT=TASK/'r4/candidate'
ROOT=Path('/tmp/ox-f0-r4-candidate-D')
B=Path('/tmp/ox-f0-r3-candidate-0v4c_8ho/B')
OLD=Path('/tmp/ox-f0-client-20261201-nflmesyc')
ARCHIVE=Path('/tmp/ox-f0-r3-origin-iN6qcGOQ/iced_tiny_skia-0.14.0.crate')
def raw(p):
    assert not any(q.is_symlink() for q in [p,*p.parents]), p
    assert p.is_file(),p
    return p.read_bytes()
def sha(b): return hashlib.sha256(b).hexdigest()
def save(n,d): (OUT/n).write_text(json.dumps(d,indent=2)+'\n')
ROOT.mkdir(exist_ok=False)
save('location.json',{'root':str(ROOT),'application':str(ROOT/'application'),'renderer':str(ROOT/'iced_tiny_skia-0.14.0'),'allowed_writes':[str(ROOT),str(TASK/'r4/candidate'),str(TASK/'r4/dependencies'),str(TASK/'r4/equivalence'),str(TASK/'r4/measurements'),str(TASK/'r4/backend-history')],'target_reuse':'/tmp/ox-f0-union-20261201-0ghmbk1h/application/target'})
manifest=json.loads(raw(TASK/'r3/candidate/source-copy.json'))['input_hashes']
copies={}
for name in manifest:
    p=Path(name)
    if not p.is_relative_to(OLD): continue
    rel=p.relative_to(OLD)
    source=B/rel
    value=raw(source)
    dest=ROOT/rel
    dest.parent.mkdir(parents=True,exist_ok=True)
    dest.write_bytes(value)
    assert sha(value)==sha(raw(dest))==sha(raw(source))
    copies[str(source)]={'destination':str(dest),'sha256':sha(value)}
assert sha(raw(ARCHIVE))=='fe0acf8b75a3bc914aff5f2329fdffc1b36eeaea29dda0e4bd232f1c62e9cc3d'
pristine={}
with tarfile.open(ARCHIVE,'r:gz') as a:
    for m in a.getmembers():
        rel=Path(m.name)
        assert not rel.is_absolute() and '..' not in rel.parts and rel.parts[0]=='iced_tiny_skia-0.14.0'
        assert m.isdir() or m.isfile()
        if m.isfile():
            value=a.extractfile(m).read(); dest=ROOT/rel
            dest.parent.mkdir(parents=True,exist_ok=True); dest.write_bytes(value)
            pristine[str(rel)]=sha(value)
license_source=Path('/tmp/ox-f0-r3-origin-iN6qcGOQ/upstream-LICENSE')
license=raw(license_source)
assert sha(license)=='fc9086ba4eba4b77e4c603906362742bc3715ffa2c7810c6074fe7780d3a0398'
(ROOT/'iced_tiny_skia-0.14.0/LICENSE').write_bytes(license)
(ROOT/'iced_tiny_skia-0.14.0/OX-NOTICE.md').write_text('Experimental r4 candidate from iced_tiny_skia 0.14.0 archive.\nArchive SHA256 fe0acf8b75a3bc914aff5f2329fdffc1b36eeaea29dda0e4bd232f1c62e9cc3d.\nRecovered upstream MIT LICENSE copied verbatim from qualified r3 origin.\nLocal r4 changes implement transformed clip geometry and frame-local mask preparation.\nNo source from 0.14.1 is transplanted. Not promoted or distributed.\n')
save('source-copy.json',{'source_inputs':copies,'archive':str(ARCHIVE),'archive_sha256':sha(raw(ARCHIVE)),'pristine_members':pristine,'license_source':str(license_source),'license_sha256':sha(license),'pre_copy_post_equal':True,'method':'exact previously identified B app/instrument allowlist; pristine archive; symlink rejection; no target copied'})
print(ROOT)
