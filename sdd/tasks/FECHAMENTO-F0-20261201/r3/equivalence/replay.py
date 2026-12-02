#!/usr/bin/env python3
"""Explicit offline replay; coordinate CPU with GUI owner before running."""
import json
import os
from pathlib import Path
import subprocess
import sys

OUT=Path(__file__).resolve().parent
TASK=OUT.parents[1]
REPO=TASK.parents[2]
ROOT=Path(json.loads((TASK/'r3/candidate/location.json').read_text())['root'])

def main():
    # Caller selects a fresh output directory within the named disposable root.
    destination=Path(sys.argv[1]).absolute()
    assert destination.is_relative_to(ROOT) and not destination.exists()
    destination.mkdir()
    for variant in 'ABC':
        env=dict(os.environ,CARGO_HOME=str(REPO/'.cache/ox/cargo-home'),
            CARGO_TARGET_DIR='/tmp/ox-f0-union-20261201-0ghmbk1h/application/target',
            OX_F0_OFFSCREEN_OUT=str(destination/variant),
            OX_F0_OFFSCREEN_FONT=str(ROOT/variant/'application/crates/ox-ui/assets/fonts/IBMPlexSans-Regular.ttf'),
            OX_F0_OFFSCREEN_STRATEGY='union' if variant=='C' else 'grouped')
        command=['cargo','test','-p','iced_tiny_skia','--lib','--locked','--offline','f0_offscreen_equivalence','--','--nocapture']
        with (destination/f'{variant}.log').open('wb') as log:
            p=subprocess.run(command,cwd=ROOT/variant/'application',env=env,stdout=log,stderr=subprocess.STDOUT)
        record=dict(variant=variant,command=command,exit=p.returncode,env={k:v for k,v in env.items() if k.startswith('OX_F0_') or k in ['CARGO_HOME','CARGO_TARGET_DIR']})
        (destination/f'{variant}.json').write_text(json.dumps(record,indent=2)+'\n')
        print(json.dumps(record))
    # B is expected to expose the legacy grouped repaint defect; never mask exit.

if __name__=='__main__':main()
