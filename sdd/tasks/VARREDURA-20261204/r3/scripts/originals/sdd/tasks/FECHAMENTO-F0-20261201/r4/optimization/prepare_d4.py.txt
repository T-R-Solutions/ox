from pathlib import Path
import json,hashlib,tarfile,tomllib
OUT=Path(__file__).resolve().parent
ROOT=Path('/tmp/ox-f0-r4-candidate-D4')
BASE=Path('/tmp/ox-f0-r4-candidate-D3')
SKIA=Path('/home/rodrigo/Projetos/ox/.cache/ox/cargo-home/registry/src/index.crates.io-1949cf8c6b5b557f/tiny-skia-0.11.4')
sha=lambda b:hashlib.sha256(b).hexdigest()
ROOT.mkdir(exist_ok=True)
(OUT/'D4-location.json').write_text(json.dumps({'root':str(ROOT),'base':str(BASE),'extra_source':str(SKIA),'scope':'T24 opt-in scanner clip; exact manifests; original D3 retained'},indent=2)+'\n')
d=json.loads((OUT/'pre-build-inputs.json').read_text());record={}
for src,h in d.items():
 p=Path(src);b=p.read_bytes();assert sha(b)==h,src
 dest=ROOT/p.relative_to(BASE);dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(b);assert sha(p.read_bytes())==h;record[str(dest)]=h
archive=SKIA.parents[2]/'cache/index.crates.io-1949cf8c6b5b557f/tiny-skia-0.11.4.crate'
lock=tomllib.loads((BASE/'application/Cargo.lock').read_text());expected=next(p['checksum'] for p in lock['package'] if p['name']=='tiny-skia' and p['version']=='0.11.4')
assert sha(archive.read_bytes())==expected
with tarfile.open(archive) as tf:
    for member in tf.getmembers():
        assert member.name.startswith('tiny-skia-0.11.4/') and '..' not in Path(member.name).parts
        if member.isdir():continue
        assert member.isfile(),member.name
        b=tf.extractfile(member).read();dest=ROOT/member.name;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(b);record[str(dest)]=sha(b)
(OUT/'D4-source-copy.json').write_text(json.dumps({'base_inputs':len(d),'tiny_skia_package_checksum':expected,'extra_archive':str(archive),'inputs':record},indent=2)+'\n')
p=ROOT/'application/Cargo.toml';s=p.read_text();s+='\ntiny-skia = { path = "../tiny-skia-0.11.4" }\n';p.write_text(s)
print('copied',len(record),'inputs; added only local same-version source patch')
