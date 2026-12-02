import runpy,tarfile
globals().update(runpy.run_path('/tmp/oxd14-build.py',run_name='module'))
CLONE=Path('/tmp/oxd14-instrumental');CLONE.mkdir(exist_ok=False)
before=snapshot()
for name,digest in before.items():
 p=Path(name); assert sha(p)==digest;dest=CLONE/p.relative_to(ROOT);dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,dest)
inst=CLONE/'application'; winit=CLONE/'iced_winit-0.14.1'
archive=Path('/tmp/oxd14-cargo-home/registry/cache/index.crates.io-1949cf8c6b5b557f/iced_winit-0.14.1.crate')
assert sha(archive)=='7589888c8e951899cc688247a69933bb7a0511f0b4b2e122ac3fcd5dacb37f72'
with tarfile.open(archive) as t:
 assert all(m.name.startswith('iced_winit-0.14.1/') and '..' not in Path(m.name).parts and (m.isfile() or m.isdir()) for m in t.getmembers())
 t.extractall(CLONE,filter='data')
old=ROOT/'sdd/tasks/FECHAMENTO-F0-20261201/client'
patch=old/'iced_winit-complete.diff'
p=subprocess.run(['patch','--batch','--fuzz=0',str(winit/'src/lib.rs'),str(patch)],capture_output=True,text=True)
assert p.returncode==0,p.stdout+p.stderr
(inst/'Cargo.toml').write_text((inst/'Cargo.toml').read_text()+'iced_winit = { path = "../iced_winit-0.14.1" }\n')
p=inst/'crates/ox-ui/src/desktop.rs';b=p.read_text();needle='.window_size((1280.0, 820.0))'; assert b.count(needle)==1
a=b.replace(needle,'''.window_size((
            std::env::var("OX_F0_WIDTH").ok().and_then(|s| s.parse::<f32>().ok()).filter(|v| v.is_finite() && *v > 0.0).unwrap_or(1280.0),
            std::env::var("OX_F0_HEIGHT").ok().and_then(|s| s.parse::<f32>().ok()).filter(|v| v.is_finite() && *v > 0.0).unwrap_or(820.0),
        ))''');p.write_text(a)
(OUT/'build-instrumental-geometry.diff').write_text(''.join(difflib.unified_diff(b.splitlines(True),a.splitlines(True))))
env=ENV.copy();env['CARGO_TARGET_DIR']=str(APP/'target/ox-d14-instrumental')
run('build-instrumental-update',['cargo','update','-p','iced_winit','--precise','0.14.1','--offline'],inst,env)
# Keep every unchanged package block byte-identical to the canonical lock.
import tomllib
canonical=(APP/'Cargo.lock').read_text();entries={ (tomllib.loads('[[package]]'+s)['package'][0]['name'],tomllib.loads('[[package]]'+s)['package'][0]['version']):s for s in canonical.split('[[package]]')[1:] }
parts=(inst/'Cargo.lock').read_text().split('[[package]]')
for i,s in enumerate(parts[1:],1):
 pkg=tomllib.loads('[[package]]'+s)['package'][0];key=(pkg['name'],pkg['version'])
 if pkg['name']!='iced_winit' and key in entries:parts[i]=entries[key]
(inst/'Cargo.lock').write_text('[[package]]'.join(parts))
run('build-instrumental-metadata',['cargo','metadata','--format-version','1','--filter-platform','x86_64-unknown-linux-gnu','--locked','--offline'],inst,env)
save('build-instrumental-pre-inputs.json',{str(p):sha(p) for p in CLONE.rglob('*') if p.is_file()})
log=run('build-instrumental',['cargo','build','--workspace','--bins','--locked','--offline','--message-format=json'],inst,env)
dest=FROZEN/'instrumental';dest.mkdir(exist_ok=False)
for n in ['ox','local-task','task-oracle','held-task-oracle']:shutil.copy2(Path(env['CARGO_TARGET_DIR'])/'debug'/n,dest/n)
save('build-instrumental-freeze.json',{'binaries':{str(p):sha(p) for p in dest.iterdir()},'artifacts':artifacts(log),'frozen_before_native_or_test':True})
print('INSTRUMENTAL FROZEN',flush=True)
# Compile tests only after both app freezes. Runtime override preserves frozen app binding.
for p in [inst/'crates/ox-app/tests/desktop.rs']:
 b=p.read_text();needle='launch_binary(std::path::Path::new(env!("CARGO_BIN_EXE_ox")))';assert b.count(needle)==1
 p.write_text(b.replace(needle,'launch_binary(&std::env::var_os("OX_F0_BINARY").map(std::path::PathBuf::from).unwrap_or_else(|| std::path::PathBuf::from(env!("CARGO_BIN_EXE_ox"))))'))
collector=inst/'crates/ox-app/tests/f0_collector.rs';shutil.copyfile(old/'x11-sampler-collector.after.rs',collector)
env['OX_F0_BINARY']=str(FROZEN/'normal/ox')
log=run('build-native-tests',['cargo','test','-p','ox-app','--test','desktop','--test','f0_collector','--no-run','--locked','--offline','--message-format=json'],inst,env)
test_paths={a['target']['name']:Path(a['executable']) for a in artifacts(log) if a.get('executable') and a['profile']['test']}
assert set(test_paths)=={'desktop','f0_collector'},test_paths
shutil.copy2(test_paths['desktop'],FROZEN/'normal/desktop')
shutil.copy2(test_paths['f0_collector'],FROZEN/'instrumental/f0_collector')
save('build-native-artifacts.json',{'artifacts':artifacts(log),'tests':{str(p):sha(p) for p in [FROZEN/'normal/desktop',FROZEN/'instrumental/f0_collector']}})
artifact={'app_binary':str(FROZEN/'instrumental/ox'),'test_binary':str(FROZEN/'instrumental/f0_collector'),'native_app_binary':str(FROZEN/'normal/ox'),'native_test_binary':str(FROZEN/'normal/desktop')}
for key,value in list(artifact.items()):artifact[key+'_sha256']=sha(Path(value))
(FROZEN/'artifact.json').write_text(json.dumps(artifact,indent=2)+'\n');save('build-artifact.json',artifact)
save('build-instrumental-post-inputs.json',{str(p):sha(p) for p in CLONE.rglob('*') if p.is_file()})
assert snapshot()==before
print(str(FROZEN/'artifact.json'),flush=True)
