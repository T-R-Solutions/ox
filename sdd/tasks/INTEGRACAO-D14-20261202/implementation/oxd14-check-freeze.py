import runpy,re
globals().update(runpy.run_path('/tmp/oxd14-build.py',run_name='module'))
dest=Path('/tmp/oxd14-check-frozen');debug=dest/'debug';(debug/'deps').mkdir(parents=True,exist_ok=False);(debug/'examples').mkdir()
helpers=['local-agent','local-task','local-plugin','local-oracle','task-oracle','held-task-oracle'];bindings=[]
for n in helpers:
 src=Path(ENV['CARGO_TARGET_DIR'])/'debug'/n;target=debug/n;shutil.copy2(src,target);assert sha(src)==sha(target)
 bindings.append({'name':n,'embedded_path':str(src),'frozen_copy':str(target),'sha256':sha(src),'binding':'runtime/host/engine use compile-time CARGO_BIN_EXE paths; those original paths remain available with these hashes. local_task resolves helpers relative to frozen current_exe/debug/deps.'})
tests=[]
for a in artifacts((OUT/'checks-tests.stdout').read_text()):
 if a['target']['name'] in ['runtime','host','engine','local_task'] and a.get('executable') and a['profile']['test']:
  src=Path(a['executable']);target=debug/'deps'/a['target']['name'];shutil.copy2(src,target);tests.append({'target':a['target']['name'],'source':a['target']['src_path'],'binary':str(target),'sha256':sha(target),'compiler_artifact':a})
assert len(tests)==4
examples=[]
for n in ['f0_measure','history_measure']:
 src=Path(ENV['CARGO_TARGET_DIR'])/'debug/examples'/n;target=debug/'examples'/n;shutil.copy2(src,target);examples.append({'name':n,'binary':str(target),'sha256':sha(target)})
save('checks-frozen-tests-examples.json',{'helpers':bindings,'tests':tests,'examples':examples,'original_dependency_paths_preserved':True,'no_modification_to_final_app_artifact':True,'source_inputs':snapshot()})
raw=(OUT/'checks-tests.stdout').read_text();totals=[tuple(map(int,m)) for m in re.findall(r'test result: ok\. (\d+) passed; (\d+) failed; (\d+) ignored',raw)]
ignores=re.findall(r'(?m)^test (.+?) \.\.\. ignored(?:, (.*))?$',raw)
warns=(OUT/'checks-renderer-clippy.stderr').read_text();warnings=re.findall(r'(?m)^warning: (.+)$',warns)
save('checks-observations.json',{'workspace_totals':{'passed':sum(x[0] for x in totals),'failed':sum(x[1] for x in totals),'ignored':sum(x[2] for x in totals),'individual_test_results':len(totals)},'ignored_tests':[{'name':n,'reason':reason} for n,reason in ignores],'tiny_skia_tests':61,'renderer_clippy_warnings':warnings,'warning_disposition':'8 upstream tiny-skia warnings: unused f32x2 and mismatched lifetime syntax in unmodified shader/pixmap sources. Cargo cap-lints for dependency means own renderer target -Dwarnings passes; no zero-warnings-global claim. Exact pristine/source delta map distinguishes unchanged upstream files. Desktop ignores require explicit final native journeys; they are not counted as native execution.'})
print('Frozen4focusedtests,6helpers,2examples; totals',sum(x[0] for x in totals),'passed',sum(x[2] for x in totals),'ignored')
