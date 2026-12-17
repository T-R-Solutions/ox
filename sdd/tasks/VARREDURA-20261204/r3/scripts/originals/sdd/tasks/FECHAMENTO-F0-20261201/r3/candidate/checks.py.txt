#!/usr/bin/env python3
import hashlib
import json
from pathlib import Path
import sys
from build import run, OUT, ROOT, save

def main():
    failures=[]
    for variant in sys.argv[1:] or ['B','C','A']:
        commands=[
            ('fmt',['cargo','fmt','--all','--','--check']),
            ('check',['cargo','check','--workspace','--all-targets','--locked','--offline']),
            ('clippy',['cargo','clippy','--workspace','--all-targets','--locked','--offline','--','-D','warnings']),
            ('test',['cargo','test','--workspace','--locked','--offline']),
        ]
        if variant=='C':
            commands.append(('geometry',['cargo','test','-p','iced_tiny_skia','--lib','--locked','--offline','f0_union_damage_geometry','--','--nocapture']))
        for label,args in commands:
            code=run(variant,label,args,required=False)
            if code: failures.append([variant,label,code])
    save(OUT/'checks-summary.json',dict(failures=failures))
    sys.exit(bool(failures))

if __name__=='__main__': main()
