"""Bounded independent recomposition of the new native journal and local notices."""
from pathlib import Path
import hashlib
import json
import re
from PIL import Image

ROOT = Path('/home/rodrigo/Projetos/ox')
TASK = ROOT / 'sdd/tasks/FECHAMENTO-F0-20261201'
OUT = TASK / 'verification'
journal = json.loads((TASK/'gui/native-bound-f812516a.json').read_text())
allowed = {
    ROOT/'application/target/debug/deps/desktop-c64b02931dbbe2e6',
    *(ROOT/'application/target/debug'/n for n in ('ox','local-task','task-oracle','held-task-oracle')),
    ROOT/'application/Cargo.lock', ROOT/'application/crates/ox-app/tests/desktop.rs',
    *(Path('/tmp')/n for n in ('ox-f0-mutter-probe.py','ox-f0-private-bus-probe.py','ox-f0-x11-modifier-bridge.py','ox-f0-wayland-journey.py')),
}

def identity(path):
    path=Path(path)
    assert path.resolve()==path.absolute(), path
    contents=path.read_bytes()
    return dict(path=str(path),bytes=len(contents),sha256=hashlib.sha256(contents).hexdigest())

assert journal['before']==journal['after']
assert journal['journeys_finished'] and journal['identity_stable']
assert set(Path(x['path']) for x in journal['before'])==allowed
script_drift=[]
for row in journal['before']:
    if identity(row['path'])!=row:
        assert row['path']=='/tmp/ox-f0-mutter-probe.py'
        script_drift.append(row['path'])
for row in journal['outputs']:
    assert Path(row['path']).is_relative_to(TASK/'gui')
    assert identity(row['path'])==row
assert identity(TASK/'gui/ox-f0-mutter-probe-bound.py')['sha256']==next(x['sha256'] for x in journal['before'] if x['path']=='/tmp/ox-f0-mutter-probe.py')

result=dict(native_journal_inputs=len(allowed),before_after_identical=True,current_application_inputs_match=True,
            current_script_drift=script_drift,outputs_verified=len(journal['outputs']),launcher_preserved_matches=True)
native=[]
directory=OUT/'r3-native'
directory.mkdir(exist_ok=True)
for name,prefix in [('x11-local_task_rendered_flow-d117d54d.log','/tmp/ox-f0-x11-frames-b0uo0b2f'),('x11-cancel_verification_observes_oracle_exit_in_ui-f90569bd.log','/tmp/ox-f0-x11-frames-nzzvitez')]:
    text=(TASK/'gui'/name).read_text()
    assert 'test result: ok. 1 passed; 0 failed;' in text and '\nExit: 0' in text
    assert re.search(r'Raw PPM captures: (\S+)',text)[1]==prefix
    native.append(dict(log=name,exit=0,scroll_top_steps=[int(x) for x in re.findall(r'page_up_steps=(\d+)',text)],
                       initial_equality=re.findall(r'content_matches_initial=(\w+)',text)))

copies=[]
for state,raw in [
    ('approved','/tmp/ox-f0-x11-frames-b0uo0b2f/local_task_rendered_flow--correct-verdict-details-page-down-3.ppm'),
    ('stale','/tmp/ox-f0-x11-frames-b0uo0b2f/local_task_rendered_flow--stale-verdict-details-page-down-3.ppm'),
    ('rejected','/tmp/ox-f0-x11-frames-b0uo0b2f/local_task_rendered_flow--incorrect-verdict-details-page-down-3.ppm'),
    ('failed','/tmp/ox-f0-x11-frames-b0uo0b2f/local_task_rendered_flow--process-failure-terminal-expected-exit-17-details-page-down-3.ppm'),
    ('cancelled','/tmp/ox-f0-x11-frames-nzzvitez/cancel_verification_observes_oracle_exit_in_ui--cancelled-verification-details-page-down-3.ppm')]:
    path=Path(raw)
    assert path.resolve()==path.absolute()
    target=directory/(state+'.png')
    with Image.open(path) as original:
        rgb=original.convert('RGB')
        rgb.save(target)
        with Image.open(target) as reread:
            assert reread.convert('RGB').tobytes()==rgb.tobytes()
        copies.append(dict(state=state,original=identity(path),encoded=identity(target),size=list(rgb.size),pixels_identical=True))
result['x11_journeys']=native
result['representation_copies']=copies

license_root=TASK/'license-source-recheck'
observations=json.loads((license_root/'observations.json').read_text())
files=[]
for name,row in observations.items():
    if 'file' in row:
        path=license_root/row['file']
        assert path.is_relative_to(license_root)
        got=identity(path)
        assert got['bytes']==row['bytes'] and got['sha256']==row['sha256']
        files.append(row['file'])
initial=json.loads((TASK/'license-files.json').read_text())['unlocated']
assert len(initial)==14
initial_ids={(x['name'],x['version']) for x in initial}
root_reported_remainder={('iced_tiny_skia','0.14.1')}
assert root_reported_remainder<=initial_ids
tree=json.loads((license_root/'hexf-tree.json').read_text())
result['license_complement']=dict(initial_unlocated=len(initial),root_reported_remainder=sorted(root_reported_remainder),
    root_reported_located_or_declaration_count=len(initial_ids-root_reported_remainder),
    local_success_files_verified=files,
    public_tiny_commit_search=json.loads((license_root/'iced_tiny_skia-public-commit-search.json').read_text()),
    hexf_tree_license_named_paths=[x['path'] for x in tree['tree'] if re.search(r'license|copying',x['path'],re.I)],
    borrowed_other_task_evidence_not_read=True,
    advisory_review_executed=False)

# Exact seven-file expansion explicitly granted by coordination for notice review.
pref=ROOT/'sdd/tasks/PREFLIGHT-PERSISTENCIA-20261201'
pref_names=['notice-review.md','notice-sources/observations.json','notice-sources/manifest-inheritance.json','notice-sources/tiny-skia-source-recheck.json',
 'notice-sources/3997291f318a8bc06fa522f5579836fb3feb94df-LICENSE',
 'notice-sources/54abf81d13fec06d4d9ac754b03ce2c3313e8a1f-LICENSE',
 'notice-sources/38237dd294da3256c2ac4d3f8288fc73956c91e0-LICENSE']
for name in pref_names:
    path=pref/name
    assert path.is_file() and not path.is_symlink() and path.resolve()==path.absolute()
obs=json.loads((pref/'notice-sources/observations.json').read_text())
allowed_notices={str((pref/name).relative_to(ROOT)) for name in pref_names if name.endswith('-LICENSE')}
notices=[]
for row in obs:
    if row['exit']==0:
        assert row['path'] in allowed_notices
        got=identity(ROOT/row['path'])
        assert got['bytes']==row['bytes'] and got['sha256']==row['sha256']
        notices.append(dict(commit=row['commit'],bytes=got['bytes']))
inheritance=json.loads((pref/'notice-sources/manifest-inheritance.json').read_text())
packages={(p['name'],p['version']):p for p in json.loads((TASK/'dependencies.json').read_text())['packages']}
matched=[]
for row in inheritance:
    if row['name']=='iced_tiny_skia':continue
    assert (row['name'],row['version']) in packages
    assert packages[row['name'],row['version']]['license']=='MIT'
    assert 'license.workspace = true' in row['license_repository_lines']
    assert row['commit'] in {x['commit'] for x in notices}
    matched.append(row['name'])
assert len(matched)==9
result['license_complement']['borrowed_other_task_evidence_not_read']=False
result['license_complement']['exact_seven_file_expansion_observed']=pref_names
result['license_complement']['three_iced_notice_bytes_verified']=notices
result['license_complement']['nine_inheritance_records_matched_to_resolution']=matched
result['license_complement']['original_archive_extraction_reexecuted']=False

panels=json.loads((TASK/'gui/x11-native-bound-details/manifest.json').read_text())
assert panels['binding']=='native-bound-f812516a.json'
assert identity(TASK/'gui'/panels['binding'])['sha256']==panels['binding_sha256']
for row in panels['panels']:
    assert row['raw_path'] in {x['original']['path'] for x in copies}
    original=identity(row['raw_path'])
    assert original['bytes']==row['raw_bytes'] and original['sha256']==row['raw_sha256']
    png=ROOT/row['png']
    assert png.is_relative_to(TASK/'gui/x11-native-bound-details')
    assert identity(png)['sha256']==row['png_sha256']
    with Image.open(png) as image, Image.open(row['raw_path']) as raw:
        assert image.convert('RGB').tobytes()==raw.convert('RGB').tobytes()
result['bound_panel_manifest']=dict(panels_recomputed=len(panels['panels']),pixel_parity=True,binding_identity_verified=True)
(OUT/'r3-recomposition.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({k:v for k,v in result.items() if k!='representation_copies'},indent=2))
