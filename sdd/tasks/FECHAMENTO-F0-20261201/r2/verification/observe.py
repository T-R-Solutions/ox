"""Independent offline observation of explicitly released F0 r2 artifacts.

Only named task artifacts/public-text bodies, current root/own Cargo
configuration and one explicitly released exact registry archive are read.
No cache discovery, subprocesses, extraction or network.
Output is restricted to /tmp/ox-f0-r2-verify-result.json.
"""
import collections
import hashlib
import html
import io
import json
from pathlib import Path
import re
import tarfile
import tomllib

ROOT = Path('/home/rodrigo/Projetos/ox')
TASK = ROOT / 'sdd/tasks/FECHAMENTO-F0-20261201'

def raw(p):
    p = Path(p)
    assert p.is_absolute() and '..' not in p.parts
    assert not any(x.is_symlink() for x in (p, *p.parents)), p
    assert p.is_file(), p
    return p.read_bytes()

def obj(rel):
    return json.loads(raw(TASK / rel))

def bodies(area):
    entries = obj(f'r2/{area}/acquisition.json')
    assert len({e['path'] for e in entries}) == len(entries)
    for e in entries:
        rel = Path(e['path'])
        assert not rel.is_absolute() and '..' not in rel.parts
        assert rel.parts[:3] == ('r2', area, 'sources'), rel
        b = raw(TASK / rel)
        assert len(b) == e['bytes']
        assert hashlib.sha256(b).hexdigest() == e['sha256']
    return entries

origin_acquisition = bodies('origin')
deps_acquisition = bodies('dependencies')
selection = obj('r2/dependencies/selection.json')
tree = obj('r2/dependencies/sources/tree.json')
head = obj('r2/dependencies/sources/head.json')
assert head['sha'] == selection['commit'] == tree['sha']
assert head['commit']['committer']['date'] == selection['commit_date']
assert tree['truncated'] is False
graph = obj('dependencies.json')
packages = graph['packages']
assert graph['exit'] == 0 and graph['target'] == 'x86_64-unknown-linux-gnu'
names = {p['name'] for p in packages}
selected = sorted(e['path'] for e in tree['tree'] if e['type'] == 'blob' and e['path'].startswith('crates/') and e['path'].endswith('.md') and e['path'].split('/')[1] in names)
assert sorted(names) == selection['names']
assert selected == selection['selected_paths']
tree_entries = {e['path']: e for e in tree['tree']}
advisories = []
blob_matches = []
for rel in selected:
    b = raw(TASK / 'r2/dependencies/sources' / rel)
    blob_matches.append(hashlib.sha1(b'blob ' + str(len(b)).encode() + b'\0' + b).hexdigest() == tree_entries[rel]['sha'])
    assert b.startswith(b'```toml\n')
    a = tomllib.loads(b.split(b'```', 2)[1][5:].decode())
    assert a['advisory']['package'] == rel.split('/')[1]
    advisories.append((rel, a))

# The released graph contains only stable three-component versions. Use a
# deliberately different, bounded numeric-tuple oracle for this snapshot.
def version(s):
    assert re.fullmatch(r'\d+\.\d+\.\d+', s), s
    return tuple(map(int, s.split('.')))

def contains(v, req):
    value = version(v)
    for part in req.split(','):
        m = re.fullmatch(r'\s*(>=|<=|>|<|=|\^)?\s*(\d+\.\d+\.\d+)\s*', part)
        assert m, req
        op, vtext = m.groups()
        bound = version(vtext)
        if not op or op == '^':
            major, minor, patch = bound
            upper = (major + 1, 0, 0) if major else (0, minor + 1, 0) if minor else (0, 0, patch + 1)
            answer = bound <= value < upper
        elif op == '>=': answer = value >= bound
        elif op == '<=': answer = value <= bound
        elif op == '>': answer = value > bound
        elif op == '<': answer = value < bound
        else: answer = value == bound
        if not answer: return False
    return True

comparisons = []
for p in packages:
    version(p['version'])
    for rel, a in advisories:
        if a['advisory']['package'] != p['name']: continue
        ranges = a['versions']
        if a['advisory'].get('withdrawn'): status = 'withdrawn'
        elif any(contains(p['version'], q) for q in ranges.get('unaffected', [])): status = 'unaffected'
        elif any(contains(p['version'], q) for q in ranges.get('patched', [])): status = 'patched'
        else: status = 'affected'
        comparisons.append((p['name'], p['version'], a['advisory']['id'], status))
reported = obj('r2/dependencies/package-review.json')
assert sorted(comparisons) == sorted((p['name'],p['version'],a['id'],a['status']) for p in reported for a in p['advisories'])
assert {(p['name'],p['version'],p['source']) for p in reported} == {(p['name'],p['version'],p['source']) for p in packages}

# Exact current configurations only: no third-party manifest paths followed.
lock = tomllib.loads(raw(ROOT/'application/Cargo.lock').decode())['package']
lockmap = {(p['name'],p['version']): p for p in lock}
assert len(lockmap) == len(lock)
for p in packages:
    assert lockmap[(p['name'],p['version'])].get('source') == p['source']
paths = [ROOT/'application'/n for n in ('Cargo.lock','Cargo.toml','rust-toolchain.toml')]
for p in packages:
    if p['first_party']:
        path = Path(p['manifest_path'])
        assert path == ROOT/'application/crates'/p['name']/'Cargo.toml'
        paths.append(path)
baseline = obj('exec/sources-final.json')
config_report = obj('r2/dependencies/config-binding.json')
for path in paths:
    digest = hashlib.sha256(raw(path)).hexdigest()
    assert digest == baseline[str(path.relative_to(ROOT))]
    row = next(x for x in config_report if x['path'] == str(path))
    assert row['sha256'] == digest and row['unchanged_from_f0'] is True

# Independent extraction: locate the exact source div then strip syntax spans.
def source(name):
    s = raw(TASK/'r2/origin/sources'/name).decode()
    chunk = s.split('<div id="source-code"',1)[1].split('<code>',1)[1].split('</code>',1)[0]
    return html.unescape(re.sub(r'<[^>]+>', '', chunk))
manifest = source('docs-Cargo.toml.orig.html')
assert manifest.encode() == raw(TASK/'r2/origin/docs-Cargo.toml.orig')
vcs = json.loads(source('docs-vcs.html'))
assert vcs == obj('r2/origin/docs-vcs.json')
metadata = obj('r2/origin/sources/crates-metadata.json')['version']
tiny = lockmap[('iced_tiny_skia','0.14.1')]
assert tiny['checksum'] == metadata['checksum']
assert metadata['license'] == 'MIT'
assert tomllib.loads(manifest)['package']['license'] == {'workspace': True}
summary = obj('r2/origin/summary.json')
assert summary['vcs_commit_declared'] == vcs['git']['sha1']
assert summary['registry_checksum_declared'] == tiny['checksum']
assert summary['path_in_vcs'] == vcs['path_in_vcs']

archive = ROOT/'.cache/ox/cargo-home/registry/cache/index.crates.io-1949cf8c6b5b557f/iced_tiny_skia-0.14.1.crate'
archive_bytes = raw(archive)
assert len(archive_bytes) == 32172
assert hashlib.sha256(archive_bytes).hexdigest() == tiny['checksum']
with tarfile.open(fileobj=io.BytesIO(archive_bytes),mode='r:gz') as tar:
    archive_names = tar.getnames()  # Listing only; never extract or read members.
assert len(archive_names) == 15
assert not any('license' in Path(n).name.lower() or 'notice' in Path(n).name.lower() for n in archive_names)

boundaries = obj('native-boundary-inventory.json')
chains = obj('r2/dependencies/boundary-chains.json')['packages']
assert {(p['name'],p['version']) for p in boundaries} == {(p['name'],p['version']) for p in chains}
for p in chains:
    assert p['lock_chain_from_app'], p['name']
    keys = [tuple(x.split(' ')) for x in p['lock_chain_from_app']]
    assert keys[0] == ('ox-app','0.1.0') and keys[-1] == (p['name'],p['version'])
    for a,b in zip(keys,keys[1:]):
        choices = [dep.split() for dep in lockmap[a].get('dependencies',[])]
        assert any(x[0] == b[0] and (len(x)==1 or x[1]==b[1]) for x in choices), (a,b)
licenses = obj('license-files.json')
license_recheck = obj('r2/dependencies/license-recheck.json')
license_rows = [(p['name'],p['version'],f['path'],f['sha256']) for p in licenses['packages'] for f in p['license_files']]
assert sorted(license_rows) == sorted((p['name'],p['version'],p['path'],p['sha256']) for p in license_recheck['checked'])
with_local_text = sum(bool(p['license_files']) for p in licenses['packages'])

result = {
    'method':'Independent offline reconstruction from released archived primary text, numeric stable SemVer tuple comparator, current exact Cargo configuration comparison; one explicitly allowed archive only; no network or collector main executed',
    'origin_bodies_checked': len(origin_acquisition),
    'dependency_bodies_checked': len(deps_acquisition),
    'docs_manifest_and_vcs_extracted_independently': True,
    'registry_checksum_matches_current_lock_declaration': True,
    'exact_notice_missing_http': [(e['path'],e['http']) for e in origin_acquisition if e['http'] != 200],
    'tree_entries':len(tree['tree']),
    'all_crate_advisories':sum(e['type']=='blob' and e['path'].startswith('crates/') and e['path'].endswith('.md') for e in tree['tree']),
    'tree_selected_complete':True,
    'selected_advisories':len(selected),
    'git_blob_matches':sum(blob_matches),
    'git_blob_mismatches':[rel for rel,ok in zip(selected,blob_matches) if not ok],
    'packages':len(packages),'own':sum(p['first_party'] for p in packages),
    'comparisons':len(comparisons),'statuses':dict(collections.Counter(x[3] for x in comparisons)),
    'affected':[x for x in comparisons if x[3]=='affected'],
    'comparisons_match_report':True,'configurations_current_and_unchanged':len(paths),
    'lock_packages':len(lock),'outside_archived_graph':len(lock)-len(packages),
    'current_archive_matches_lock_checksum': True,
    'archive_entries':len(archive_names),'archive_license_notice_entries':0,
    'boundary_lock_chains_checked':len(chains),
    'license_inventory_records_compared':len(license_rows),'packages_with_local_license_text':with_local_text,
    'limits':['Graph metadata not regenerated; config/own manifests unchanged; third-party manifest/cache bytes not independently reread', 'Existing exact archive hash recomputed and members listed; no extraction or Git source acquisition', 'No candidate exists in reviewed inputs', 'No product/GUI/performance tests rerun; historical observations preserved', 'Native/unsafe inventory is not an exhaustive source-level audit; license record comparison did not reread license bodies']
}
Path('/tmp/ox-f0-r2-verify-result.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result,indent=2))
