import runpy,tomllib
globals().update(runpy.run_path('/tmp/oxd14-build.py',run_name='module'))
lock=APP/'Cargo.lock';data=lock.read_text();(OUT/'build-resolver-lock.snapshot').write_text(data)
base=(OUT.parent/'preflight/application__Cargo.lock').read_text()
entries={ (tomllib.loads('[[package]]'+s)['package'][0]['name'],tomllib.loads('[[package]]'+s)['package'][0]['version']):s for s in base.split('[[package]]')[1:] }
parts=data.split('[[package]]');changed=[]
for i,s in enumerate(parts[1:],1):
 p=tomllib.loads('[[package]]'+s)['package'][0]; key=(p['name'],p['version'])
 if p['name'] not in ['iced_tiny_skia','tiny-skia'] and key in entries and s!=entries[key]:parts[i]=entries[key];changed.append(key)
assert len(changed)==3,changed
lock.write_text('[[package]]'.join(parts))
print(changed)
run('dependencies-metadata-preserved',['cargo','metadata','--format-version','1','--filter-platform','x86_64-unknown-linux-gnu','--locked','--offline'])
save('build-normal-final-pre-inputs.json',snapshot())
log=run('build-normal-final',['cargo','build','--workspace','--bins','--locked','--offline','--message-format=json'])
(FROZEN/'normal').rename(FROZEN/'normal-initial-resolver')
freeze_normal(log)
save('build-normal-final-post-inputs.json',snapshot())
(OUT/'build-lock.diff').write_text(''.join(difflib.unified_diff(base.splitlines(True),lock.read_text().splitlines(True),fromfile='before/Cargo.lock',tofile='after/Cargo.lock')))
