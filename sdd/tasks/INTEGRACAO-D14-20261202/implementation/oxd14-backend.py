import runpy
globals().update(runpy.run_path('/tmp/oxd14-build.py',run_name='module'))
frozen=Path('/tmp/oxd14-check-frozen/debug');corpus=Path('/tmp/oxd14-corpus');corpus.mkdir(exist_ok=False)
paths=[frozen/n for n in ['local-agent','local-task','local-plugin','local-oracle','task-oracle','held-task-oracle']]+[frozen/'examples'/n for n in ['f0_measure','history_measure']]
before={str(p):sha(p) for p in paths}
env=ENV.copy();env['CARGO_BUILD_JOBS']='2'
run('backend-measure',['/usr/bin/time','-v','-o',str(OUT/'backend-time.log'),str(frozen/'examples/f0_measure'),str(frozen),str(corpus/'backend')],env=env)
for n in range(3):run('history-'+str(n),['/usr/bin/time','-v','-o',str(OUT/('history-'+str(n)+'-time.log')),str(frozen/'examples/history_measure'),str(corpus/('history-'+str(n))),str(frozen/'local-oracle')],env=env)
assert before=={str(p):sha(p) for p in paths}
save('backend-current-binding.json',{'binaries':before,'corpus':str(corpus),'backend_warmups':3,'backend_samples':20,'history_runs':3,'history_inputs_each_run':2,'history_bytes_each':15*1024*1024,'exclusive_window':'Cargo/coverage stopped; verifier confirmed all functional processes stopped; root matrix not started.','commands':['backend-measure.json','history-0.json','history-1.json','history-2.json'],'binary_hashes_unchanged_after':True})
print('BACKEND/HISTORY COMPLETE; NO CARGO OR TEST PROCESS ACTIVE',flush=True)
