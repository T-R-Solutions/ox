#!/usr/bin/env python3
"""Bind post-build cfg(test) additions to runtime sources of frozen build."""
import hashlib
import json
from pathlib import Path
import re
import subprocess
import tarfile

OUT=Path(__file__).resolve().parent
TASK=OUT.parents[1]
ROOT=Path(json.loads((OUT/'location.json').read_text())['root'])
ARCHIVE=Path('/tmp/ox-f0-r3-origin-iN6qcGOQ/iced_tiny_skia-0.14.0.crate')
def sha(raw):return hashlib.sha256(raw).hexdigest()
def apply_unified(before,patch):
    lines=before.splitlines(True);result=[];cursor=0
    for line in patch.splitlines(True)[2:]:
        if line.startswith('@@'):
            start=int(re.match(r'@@ -(\d+)',line)[1])-1
            result.extend(lines[cursor:start]);cursor=start
        elif line.startswith(' '):
            assert lines[cursor]==line[1:];result.append(line[1:]);cursor+=1
        elif line.startswith('-'):
            assert lines[cursor]==line[1:];cursor+=1
        elif line.startswith('+'):result.append(line[1:])
        else:raise ValueError(line)
    result.extend(lines[cursor:]);return ''.join(result)
def main():
    assert sha(ARCHIVE.read_bytes())=='fe0acf8b75a3bc914aff5f2329fdffc1b36eeaea29dda0e4bd232f1c62e9cc3d'
    originals={}
    with tarfile.open(ARCHIVE,'r:gz') as archive:
        for entry in archive.getmembers():
            if entry.isfile() and entry.name.endswith('.rs'):
                originals[str(Path(entry.name).relative_to('iced_tiny_skia-0.14.0'))]=archive.extractfile(entry).read().decode()
    patch=(OUT/'union-compositor.diff').read_text()
    initial_c=apply_unified(originals['src/window/compositor.rs'],patch)
    manifest=json.loads((TASK/'client/union-clone.json').read_text())['source_inputs']
    rows=[]
    for v in 'ABC':
        tiny=ROOT/v/('iced_tiny_skia-0.14.1' if v=='A' else 'iced_tiny_skia-0.14.0')
        for relative,original in originals.items():
            current=(tiny/relative).read_text()
            if v=='A':
                name=next(p for p in manifest if p.endswith('/iced_tiny_skia-0.14.1/'+relative))
                expected=Path(name).read_text()
            else:expected=initial_c if v=='C' and relative=='src/window/compositor.rs' else original
            # Only lib.rs and compositor receive standalone trailing test modules.
            prefix=lambda text:text.split('\n#[cfg(test)]')[0]
            identical=prefix(current)==prefix(expected)
            if not identical:
                def formatted(text):
                    p=subprocess.run(['rustfmt','--edition','2024','--emit','stdout','--config','skip_children=true'],input=text,text=True,capture_output=True,cwd=ROOT/v/'application')
                    assert p.returncode==0,p.stderr
                    return p.stdout
                assert formatted(prefix(current))==formatted(prefix(expected)),(v,relative)
            rows.append(dict(variant=v,path=str(tiny/relative),current_sha256=sha(current.encode()),
                frozen_build_source_sha256=sha(expected.encode()),runtime_prefix_sha256=sha(prefix(current).encode()),
                runtime_prefix_byte_identical=identical,runtime_prefix_equal_after_rustfmt=True))
    (OUT/'runtime-bindings.json').write_text(json.dumps(dict(method='Reconstruct initial C source from exact archive and frozen-build unified patch, A from original allowlist. Post-build code adds trailing cfg(test) modules; A/B compositor also received rustfmt layout changes. Prefixes compare exact, or normalized independently with pinned rustfmt skip_children. No compilation or binary equivalence claim beyond frozen digests.',inputs=rows),indent=2)+'\n')
    print('all 36 runtime source prefixes agree exactly or after rustfmt with frozen-build inputs')
if __name__=='__main__':main()
