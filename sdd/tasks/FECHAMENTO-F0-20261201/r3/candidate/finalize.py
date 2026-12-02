#!/usr/bin/env python3
"""Hash only named baseline manifest inputs, variants and frozen binaries."""
import difflib
import hashlib
import json
from pathlib import Path

OUT=Path(__file__).resolve().parent
TASK=OUT.parents[1]
REPO=TASK.parents[2]
ROOT=Path(json.loads((OUT/'location.json').read_text())['root'])
BASE=Path('/tmp/ox-f0-client-20261201-nflmesyc/application')

def digest(p):
    for x in [p,*p.parents]:assert not x.is_symlink(),x
    assert p.is_file(),p
    return hashlib.sha256(p.read_bytes()).hexdigest()
def save(path,value):path.write_text(json.dumps(value,indent=2)+'\n')

def main():
    manifest=json.loads((TASK/'client/union-clone.json').read_text())['source_inputs']
    assert all(digest(Path(p))==h for p,h in manifest.items())
    rows=[]
    for name,expected in manifest.items():
        p=Path(name)
        if not p.is_relative_to(BASE):continue
        rel=p.relative_to(BASE);canonical=REPO/'application'/rel
        rows.append(dict(path=str(canonical),relative=str(rel),baseline_clone_sha256=expected,
            canonical_sha256=digest(canonical),variants={v:digest(ROOT/v/'application'/rel) for v in 'ABC'}))
    save(OUT/'canonical-binding.json',rows)
    artifacts={v:json.loads((OUT/f'{v}-artifact.json').read_text()) for v in 'ABC'}
    binaries={}
    for v,a in artifacts.items():
        binaries[v]={n:digest(Path(a['app_binary']).parent/n) for n in a['binary_sha256']}
        assert binaries[v]==a['binary_sha256']
        assert digest(Path(a['native_test_binary']))==a['native_test_binary_sha256']
    prior=json.loads((TASK/'client/x11-union-artifact.json').read_text())
    old={n:digest(Path(prior['app_binary']).parent/n) for n in prior['binary_sha256']}
    assert old==prior['binary_sha256']
    save(OUT/'frozen-postcheck.json',dict(current=binaries,previous_union_unchanged=old))
    before=(ROOT/'B/iced_tiny_skia-0.14.0/src/window/compositor.rs').read_text()
    after=(ROOT/'C/iced_tiny_skia-0.14.0/src/window/compositor.rs').read_text()
    (OUT/'runtime-compositor.diff').write_text(''.join(difflib.unified_diff(before.split('\n#[cfg(test)]')[0].splitlines(True),after.split('\n#[cfg(test)]')[0].splitlines(True),fromfile='0.14.0/compositor.rs',tofile='C/compositor.rs')))
    (OUT/'union-compositor-final.diff').write_text(''.join(difflib.unified_diff(before.splitlines(True),after.splitlines(True),fromfile='B/compositor.rs',tofile='C/compositor.rs')))
    backend=[r for r in rows if r['relative'] not in ['Cargo.toml','Cargo.lock','crates/ox-ui/src/desktop.rs','crates/ox-app/tests/desktop.rs']]
    assert all(len(set(r['variants'].values())|{r['canonical_sha256']})==1 for r in backend)
    fixture={n:{v:binaries[v][n] for v in 'ABC'} for n in binaries['A'] if n!='ox'}
    save(TASK/'r3/backend-history/impact.json',dict(method='exact allowlisted source/dependency impact analysis',sources=backend,
        fixture_binaries=fixture,all_fixtures_identical_A_B_C=all(len(set(x.values()))==1 for x in fixture.values()),
        baseline_corpus='sdd/tasks/FECHAMENTO-F0-20261201/exec/backend-summary.json',
        decision='No affected backend/history runtime path: only renderer implementation version and damage union changed. Domain/task/process/verification/history source and active transitive versions/features unchanged. Original corpus retained; no repeated timing claim.',
        limits='Backend example links ox-ui at crate granularity; exact byte identity of old f0_measure/history_measure executables was not established. Source/dependency impact reasoning, not a new candidate backend/history benchmark.'))
    # Record final clone-only test additions independently of frozen build inputs.
    test_inputs={}
    for v in 'ABC':
        tiny=ROOT/v/('iced_tiny_skia-0.14.1' if v=='A' else 'iced_tiny_skia-0.14.0')
        test_inputs[v]={str(tiny/rel):digest(tiny/rel) for rel in ['src/lib.rs','src/f0_offscreen.rs','src/window/compositor.rs']}
    save(OUT/'test-instrumentation.json',dict(inputs=test_inputs,
        notes='After frozen builds, added cfg(test) module and hook only, plus corrected cfg(test) geometry expected group count. Runtime helper unchanged. Frozen build patch stays union-compositor.diff; final test patch is union-compositor-final.diff. No frozen files overwritten.'))
    print('named baseline inputs and all frozen bins unchanged')

if __name__=='__main__':main()
