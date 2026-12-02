import runpy,json
globals().update(runpy.run_path('/tmp/oxd14-build.py',run_name='module'))
env=ENV.copy();env.update(json.loads((OUT/'coverage-instrument-environment.json').read_text()))
source=Path('/tmp/oxd14-coverage.py').read_text();exec(compile(source[source.index('# The show-env instruments'):],'/tmp/oxd14-coverage-resume.py','exec'))
