#!/usr/bin/env python3
"""Compare only the frozen metadata, explicit source manifest and RustSec selection."""
import difflib
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import tomllib

sys.dont_write_bytecode = True

OUT=Path(__file__).resolve().parent
TASK=OUT.parents[1]
CAND=TASK/'r3/candidate'
ROOT=Path(json.loads((CAND/'location.json').read_text())['root'])

def sha(p):
    for part in [p,*p.parents]: assert not part.is_symlink(),part
    return hashlib.sha256(p.read_bytes()).hexdigest()
def data(p): return json.loads(p.read_text())
def save(name,v): (OUT/name).write_text(json.dumps(v,indent=2,default=str)+'\n')

def normalized(raw):
    byid={p['id']:p for p in raw['packages']}
    key=lambda identity: byid[identity]['name']+'@'+byid[identity]['version']
    return {key(n['id']):dict(features=sorted(n['features']),dependencies=sorted(key(x) for x in n['dependencies']),
        edges=sorted([dict(name=x['name'],package=key(x['pkg']),kinds=x['dep_kinds']) for x in n['deps']],key=lambda x:(x['name'],x['package']))) for n in raw['resolve']['nodes']}

def main():
    baseline=data(TASK/'dependencies.json')['packages']
    graphs={v:normalized(data(CAND/f'{v}-metadata.log')) for v in ['A','B','C']}
    expected={p['name']+'@'+p['version']:sorted(p['features']) for p in baseline}
    assert {k:v['features'] for k,v in graphs['A'].items()}==expected
    identity=lambda key:key.replace('iced_tiny_skia@0.14.0','iced_tiny_skia@0.14.1')
    def ignore_tiny_version(graph):
        return {identity(k):dict(features=n['features'],dependencies=sorted(identity(x) for x in n['dependencies']),
            edges=[dict(e,package=identity(e['package'])) for e in n['edges']]) for k,n in graph.items()}
    assert graphs['B']==graphs['C']
    graphdiff={k:{'A':graphs['A'].get(k),'B':ignore_tiny_version(graphs['B']).get(k)} for k in set(graphs['A'])|set(ignore_tiny_version(graphs['B'])) if graphs['A'].get(k)!=ignore_tiny_version(graphs['B']).get(k)}
    save('graphs.json',graphs)
    save('graph-summary.json',dict(packages={v:len(g) for v,g in graphs.items()},baseline_r2_packages=len(baseline),
        A_features_identical_r2=True,B_equals_C=True,A_vs_B_ignoring_tiny_version=graphdiff,
        metadata_inputs={v:dict(path=str(CAND/f'{v}-metadata.log'),sha256=sha(CAND/f'{v}-metadata.log')) for v in graphs},
        normalization='package name/version; full active Linux feature/edges/kind/target; excludes absolute path/source identity only',
        lock_note='Cargo update also rewrites windows-sys selections in errno/rustix/winapi-util inactive target lock entries; no active Linux graph edge differences beyond tiny_skia version'))
    names=['Cargo.toml','Cargo.toml.orig','.cargo_vcs_info.json','src/engine.rs','src/geometry.rs','src/layer.rs','src/lib.rs','src/primitive.rs','src/raster.rs','src/settings.rs','src/text.rs','src/vector.rs','src/window.rs','src/window/compositor.rs']
    differences=[]
    for name in names:
        a=ROOT/'A/iced_tiny_skia-0.14.1'/name
        b=ROOT/'B/iced_tiny_skia-0.14.0'/name
        row=dict(path=name,A_sha256=sha(a),B_sha256=sha(b),equal=sha(a)==sha(b))
        differences.append(row)
        if not row['equal']:
            (OUT/('source-'+name.replace('/','_')+'.diff')).write_text(''.join(difflib.unified_diff(a.read_text().splitlines(True),b.read_text().splitlines(True),fromfile='0.14.1/'+name,tofile='0.14.0/'+name)))
    save('upstream-differences.json',differences)
    spec=importlib.util.spec_from_file_location('rustsec_review',TASK/'r2/dependencies/review.py')
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    selection=data(TASK/'r2/dependencies/selection.json')
    tree=data(TASK/'r2/dependencies/sources/tree.json')
    assert tree['sha']==selection['commit'] and not tree['truncated']
    selected=[e['path'] for e in tree['tree'] if e['type']=='blob' and e['path'].startswith('crates/') and e['path'].endswith('.md') and e['path'].split('/')[1] in {p['name'] for p in baseline}]
    assert sorted(selected)==selection['selected_paths']
    entries={e['path']:e for e in tree['tree']}
    advisories=[]
    for path in selection['selected_paths']:
        p=TASK/'r2/dependencies/sources'/path
        text=module.regular(p)
        assert hashlib.sha1(b'blob '+str(len(text)).encode()+b'\0'+text).hexdigest()==entries[path]['sha']
        a=tomllib.loads(text.decode().split('```toml\n',1)[1].split('```',1)[0])
        advisories.append((path,a))
    rows=[]
    for p in data(CAND/'C-metadata.log')['packages']:
        relevant=[dict(path=path,id=a['advisory']['id'],status=module.disposition(p['version'],a),versions=a['versions'],informational=a['advisory'].get('informational')) for path,a in advisories if a['advisory']['package']==p['name']]
        rows.append(dict(name=p['name'],version=p['version'],license=p['license'],features=graphs['C'][p['name']+'@'+p['version']]['features'],advisories=relevant))
    save('rustsec-review.json',dict(commit=selection['commit'],snapshot_only=True,packages=rows,
        selected_count=len(advisories),selection_sha256=sha(TASK/'r2/dependencies/selection.json'),
        findings=[p for p in rows if any(a['status']=='affected' for a in p['advisories'])],
        limits='No new network. Frozen RustSec is the r2 snapshot, not assurance against subsequently published advisories. ttf-parser unmaintained remains the existing F0 disposition; experimental tiny_skia notice is separately bound by r3/origin, no adoption.'))
    print(json.dumps(dict(graph_differences=graphdiff,source_changed=[x['path'] for x in differences if not x['equal']],packages=len(rows))))

if __name__=='__main__':main()
