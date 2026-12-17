import runpy
from pathlib import Path
b=runpy.run_path('/tmp/oxd14-build.py',run_name='module')
out=b['OUT']/'final';out.mkdir(exist_ok=False)
frozen=Path('/tmp/oxd14-final-frozen');frozen.mkdir(exist_ok=False)
for f in [b['run'],b['save'],b['snapshot'],b['freeze_normal']]: f.__globals__.update(OUT=out,FROZEN=frozen)
run=b['run'];save=b['save'];snapshot=b['snapshot'];freeze=b['freeze_normal']
save('build-normal-pre-inputs.json',snapshot())
run('dependencies-metadata-final',['cargo','metadata','--format-version','1','--filter-platform','x86_64-unknown-linux-gnu','--locked','--offline'])
log=run('build-normal',['cargo','build','--workspace','--bins','--locked','--offline','--message-format=json'])
freeze(log)
save('build-normal-post-inputs.json',snapshot())
print('FINAL NORMAL FROZEN',flush=True)
# The frozen normal precedes every test/native command in this final stage.
source=Path('/tmp/oxd14-instrument.py').read_text()
source=source.replace("CLONE=Path('/tmp/oxd14-instrumental')", "CLONE=Path('/tmp/oxd14-final-instrumental')")
source=source.replace("globals().update(runpy.run_path('/tmp/oxd14-build.py',run_name='module'))", "globals().update(runpy.run_path('/tmp/oxd14-build.py',run_name='module'))\nOUT=Path('/home/rodrigo/Projetos/ox/sdd/tasks/INTEGRACAO-D14-20261202/implementation/final')\nFROZEN=Path('/tmp/oxd14-final-frozen')\nfor f in [run,save,freeze_normal]: f.__globals__.update(OUT=OUT,FROZEN=FROZEN)")
exec(compile(source,'/tmp/oxd14-final-instrument.py','exec'))
