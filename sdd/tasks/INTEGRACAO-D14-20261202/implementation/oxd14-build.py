from pathlib import Path
import subprocess,os,json,time,hashlib,shutil,sys,difflib
ROOT=Path('/home/rodrigo/Projetos/ox'); APP=ROOT/'application'
OUT=ROOT/'sdd/tasks/INTEGRACAO-D14-20261202/implementation'
WORK=Path('/tmp/oxd14-build'); WORK.mkdir(exist_ok=True)
FROZEN=Path('/tmp/oxd14-frozen'); FROZEN.mkdir(exist_ok=True)
ENV=os.environ.copy(); ENV.update(CARGO_HOME='/tmp/oxd14-cargo-home',CARGO_TARGET_DIR=str(APP/'target/ox-d14-normal'),TMPDIR=str(WORK))
for key in ['RUSTFLAGS','RUSTC_WRAPPER','RUSTC_WORKSPACE_WRAPPER','CARGO_ENCODED_RUSTFLAGS']: ENV.pop(key,None)
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def save(n,v): (OUT/n).write_text(json.dumps(v,indent=2)+'\n')
def run(n,args,cwd=APP,env=None):
 e=env or ENV; t=time.monotonic()
 with (OUT/(n+'.stdout')).open('wb') as a,(OUT/(n+'.stderr')).open('wb') as b:
  p=subprocess.run(args,cwd=cwd,env=e,stdout=a,stderr=b)
 save(n+'.json',{'command':args,'cwd':str(cwd),'exit':p.returncode,'seconds':time.monotonic()-t,'env':{k:e.get(k) for k in ['CARGO_HOME','CARGO_TARGET_DIR','TMPDIR','RUSTFLAGS','RUSTC_WRAPPER','RUSTC_WORKSPACE_WRAPPER','CARGO_ENCODED_RUSTFLAGS','OX_F0_BINARY']}})
 print(n,p.returncode,flush=True)
 if p.returncode: raise SystemExit(p.returncode)
 return (OUT/(n+'.stdout')).read_text()
def snapshot():
 files=[APP/'Cargo.toml',APP/'Cargo.lock',APP/'rust-toolchain.toml']
 for base in [APP/'crates',APP/'vendor/cryoglyph-0.1.0',APP/'vendor/png-0.18.1',APP/'vendor/iced_tiny_skia-0.14.0',APP/'vendor/tiny-skia-0.11.4']:
  files += [p for p in base.rglob('*') if p.is_file()]
 assert all(not p.is_symlink() for p in files)
 return {str(p):sha(p) for p in sorted(files)}
def artifacts(log):
 a=[]
 for line in log.splitlines():
  try: v=json.loads(line)
  except ValueError: continue
  if v.get('reason')=='compiler-artifact': a.append(v)
 return a
def freeze_normal(log):
 dest=FROZEN/'normal';dest.mkdir(exist_ok=False)
 for n in ['ox','local-task','task-oracle','held-task-oracle']:
  p=Path(ENV['CARGO_TARGET_DIR'])/'debug'/n; assert p.is_file();shutil.copy2(p,dest/n)
 save('build-normal-freeze.json',{'binaries':{str(p):sha(p) for p in dest.iterdir()},'source_inputs':snapshot(),'artifacts':artifacts(log),'frozen_before_native_or_test':True})
 return dest
if __name__=='__main__':
 run('build-toolchain',['rustc','-vV']);run('build-cargo-version',['cargo','-V'])
 before=(APP/'Cargo.lock').read_text()
 run('build-update-lock',['cargo','update','-p','iced_tiny_skia','--precise','0.14.0','--offline'])
 (OUT/'build-lock.diff').write_text(''.join(difflib.unified_diff(before.splitlines(True),(APP/'Cargo.lock').read_text().splitlines(True),fromfile='before/Cargo.lock',tofile='after/Cargo.lock')))
 run('dependencies-metadata',['cargo','metadata','--format-version','1','--filter-platform','x86_64-unknown-linux-gnu','--locked','--offline'])
 save('build-normal-pre-inputs.json',snapshot())
 log=run('build-normal',['cargo','build','--workspace','--bins','--locked','--offline','--message-format=json'])
 freeze_normal(log)
 save('build-normal-post-inputs.json',snapshot())
 print('NORMAL FROZEN',flush=True)
