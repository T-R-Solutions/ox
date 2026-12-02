from pathlib import Path
import hashlib,json,subprocess,os,time,shutil
R=Path('/home/rodrigo/Projetos/ox');O=R/'sdd/tasks/INTEGRACAO-D14-20261202/implementation';H=Path('/tmp/oxd14-native-cancel');F=Path('/tmp/oxd14-native-cancel-frozen')
SOURCE=Path('/tmp/oxd14-final-instrumental/application/crates/ox-app/tests/desktop.rs');before=(O/'native-cancel-desktop.before.rs').read_bytes();sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert SOURCE.read_bytes()==before
oldartifact=Path('/tmp/oxd14-final-frozen/artifact.json');old=json.loads(oldartifact.read_text());oldhash=sha(oldartifact);original={v:sha(Path(v)) for k,v in old.items() if k.endswith('_binary')}
prior=O/'final/build-native-artifacts.json';artifacts=json.loads(prior.read_text())['artifacts'];extern=[]
for name in ['x11rb','ox_ui']:
 a=next(a for a in artifacts if a['target']['name']==name and 'lib' in a['target']['kind'] and not a['profile']['test']);p=next(Path(f) for f in a['filenames'] if f.endswith('.rlib'));assert p.is_file();extern.append({'name':name,'path':str(p),'sha256':sha(p),'original_compiler_artifact':a})
env=os.environ.copy();env.update(CARGO_BIN_EXE_ox=old['native_app_binary'],TMPDIR='/tmp/oxd14-build')
for k in ['RUSTFLAGS','CARGO_ENCODED_RUSTFLAGS','RUSTC_WRAPPER','RUSTC_WORKSPACE_WRAPPER']:env.pop(k,None)
built=H/'desktop-built';args=['/home/rodrigo/.rustup/toolchains/1.99.1-x86_64-unknown-linux-gnu/bin/rustc','--test','--edition=2024','-C','opt-level=0','-C','debuginfo=0','-C','debug-assertions=on','-C','overflow-checks=on','--crate-name','desktop',str(H/'desktop.rs'),'-L','dependency='+str(R/'application/target/ox-d14-instrumental/debug/deps'),'-o',str(built)]
for e in extern:args+=['--extern',e['name']+'='+e['path']]
start=time.monotonic()
with (O/'native-cancel-rustc.stdout').open('xb') as a,(O/'native-cancel-rustc.stderr').open('xb') as b:p=subprocess.run(args,cwd=H,env=env,stdout=a,stderr=b)
record={'command':args,'cwd':str(H),'exit':p.returncode,'seconds':time.monotonic()-start,'env':{k:env.get(k) for k in ['CARGO_BIN_EXE_ox','TMPDIR','RUSTFLAGS','CARGO_ENCODED_RUSTFLAGS','RUSTC_WRAPPER','RUSTC_WORKSPACE_WRAPPER']},'reused_extern_artifacts':extern,'prior_native_compile_manifest':{'path':str(prior),'sha256':sha(prior)},'method':'Compile test harness only with pinned rustc and exact original native .rlib dependencies; no product or renderer compilation.'}
(O/'native-cancel-rustc.json').write_text(json.dumps(record,indent=2)+'\n');print('native-cancel-rustc',p.returncode,flush=True);assert p.returncode==0
for parent in ['normal','instrumental']:(F/parent).mkdir()
for key in ['app_binary','test_binary','native_app_binary']:
 src=Path(old[key]);dest=F/src.relative_to('/tmp/oxd14-final-frozen');shutil.copy2(src,dest);assert sha(src)==sha(dest)
for sub in ['normal','instrumental']:
 for helper in ['local-task','task-oracle','held-task-oracle']:
  src=Path('/tmp/oxd14-final-frozen')/sub/helper;dest=F/sub/helper;shutil.copy2(src,dest);assert sha(src)==sha(dest)
newtest=F/'normal/desktop';shutil.copy2(built,newtest)
artifact={k:str(F/Path(v).relative_to('/tmp/oxd14-final-frozen')) for k,v in old.items() if k.endswith('_binary')}
for key,value in list(artifact.items()):artifact[key+'_sha256']=sha(Path(value))
(F/'artifact.json').write_text(json.dumps(artifact,indent=2)+'\n')
assert SOURCE.read_bytes()==before and sha(oldartifact)==oldhash and original=={p:sha(Path(p)) for p in original}
report={'source_before':{'path':str(SOURCE),'sha256':hashlib.sha256(before).hexdigest()},'source_after':{'path':str(H/'desktop.rs'),'sha256':sha(H/'desktop.rs')},'only_native_source_delta':'Held/cancel fixture resolves exact OX_F0_BINARY (fallback compile-time normal path) and sibling helpers. No canonical or historical source changed.','harness_manifest':{'path':str(H/'Cargo.toml'),'sha256':sha(H/'Cargo.toml')},'harness_lock':{'path':str(H/'Cargo.lock'),'sha256':sha(H/'Cargo.lock')},'harness_toolchain':{'path':str(H/'rust-toolchain.toml'),'sha256':sha(H/'rust-toolchain.toml')},'build':record,'product_or_renderer_compiled':False,'artifact':{'path':str(F/'artifact.json'),'sha256':sha(F/'artifact.json')},'new_test':{'path':str(newtest),'sha256':sha(newtest)},'original_artifact_unchanged':{'path':str(oldartifact),'sha256':oldhash},'original_product_and_collector_binaries_unchanged':original,'copied_binary_bridge':{k:{'before':old[k],'after':artifact[k],'equal_sha256':artifact[k+'_sha256']} for k in ['app_binary','test_binary','native_app_binary']},'jornadas_reexecution':'Required by coordinator; no journey observed by this build script.','prior_standalone_attempt':'Metadata exit0/check101 because test imports ox_ui::workbench::Surface. Reused exact original ox_ui rlib to preserve source and avoid rebuilding product.'}
(O/'native-cancel-binding.json').write_text(json.dumps(report,indent=2)+'\n')
print('NATIVE HARNESS FROZEN',str(F/'artifact.json'),flush=True)
