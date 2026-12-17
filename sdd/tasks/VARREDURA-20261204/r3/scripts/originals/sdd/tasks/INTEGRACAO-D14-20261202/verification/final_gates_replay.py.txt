"""Run only the three authorized focused governance checks; preserve own outputs."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys

sys.dont_write_bytecode = True
ROOT = Path('/home/rodrigo/Projetos/ox')
BASE = ROOT / 'sdd/tasks/INTEGRACAO-D14-20261202'
sys.path.insert(0, str(ROOT / 'sdd/tools'))
import sddtask as T


def digest(path):
    assert path.is_file() and path.resolve() == path
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    task_path = ROOT / 'sdd/tasks/INTEGRACAO-D14-20261202.md'
    task = T.parse(task_path)
    inputs, issues = T.recorded_inputs(task)
    observations, other_issues = T.effective_observations(task)
    assert not issues and not other_issues and len(inputs) == 79
    allowed = {
        'application/Cargo.toml', 'application/Cargo.lock', 'application/rust-toolchain.toml',
        'application/vendor/iced_tiny_skia-0.14.0/src/engine.rs',
        'application/vendor/iced_tiny_skia-0.14.0/src/layer.rs',
        'application/vendor/iced_tiny_skia-0.14.0/src/vector.rs',
        'application/vendor/iced_tiny_skia-0.14.0/src/lib.rs',
        'application/vendor/tiny-skia-0.11.4/src/painter.rs',
        'application/vendor/tiny-skia-0.11.4/src/pipeline/blitter.rs',
        'docs/decisions/integracao-d14-f0-20261202.md',
        'docs/decisions/f0-boundary-20261102.md', 'docs/decisions/open-questions.md',
        'sdd/specs/f0-gate.md', 'sdd/project.md', 'sdd/tools/validate.py', 'sdd/tools/sddtask.py',
        'sdd/tasks/FECHAMENTO-F0-20261201/r2/dependencies/sources/tree.json',
    }
    paths = {task_path, ROOT / 'sdd/workflow.md'}
    for item in inputs.values():
        path = T.single_path(item['source'], task_path.parent, ROOT)
        assert path is not None
        relative = path.relative_to(ROOT).as_posix()
        assert relative in allowed or path.is_relative_to(BASE), relative
        paths.add(path)
    before = {str(p.relative_to(ROOT)): digest(p) for p in sorted(paths)}
    assert {x['Estado'] for x in observations.values()} == {'APPROVED', 'UNVERIFIED'}
    commands = [
        ('matrix', ['python3', '-B', 'sdd/tools/validate.py', '--root', '.', '--task', 'INTEGRACAO-D14-20261202', '--matrix']),
        ('spec', ['python3', '-B', '-c',
                  "import sys; from pathlib import Path; sys.dont_write_bytecode=True; sys.path.insert(0,'sdd/tools'); import validate; errors=validate.spec_errors(Path('sdd/specs/f0-gate.md')); print('spec_errors(f0-gate):', errors); sys.exit(bool(errors))"]),
        ('evidence', ['python3', '-B', 'sdd/tools/sddtask.py', 'evidence', '--root', '.', '--task', 'INTEGRACAO-D14-20261202', '--check', '--require-all']),
    ]
    results = []
    environment = os.environ.copy()
    environment['PYTHONDONTWRITEBYTECODE'] = '1'
    for name, command in commands:
        result = subprocess.run(command, cwd=ROOT, env=environment, capture_output=True, check=False)
        output = BASE / 'verification' / ('final-gate-' + name + '.stdout')
        error = BASE / 'verification' / ('final-gate-' + name + '.stderr')
        output.write_bytes(result.stdout); error.write_bytes(result.stderr)
        results.append({'name': name, 'argv': command, 'cwd': str(ROOT), 'exit': result.returncode,
                        'stdout': str(output.relative_to(ROOT)), 'stdout_sha256': digest(output),
                        'stderr': str(error.relative_to(ROOT)), 'stderr_sha256': digest(error)})
    after = {str(p.relative_to(ROOT)): digest(p) for p in sorted(paths)}
    assert before == after, 'Inputs changed during focused checks; this attempt cannot approve.'
    fresh = T.freshness(T.parse(task_path), ROOT)
    assert len([r for r in fresh if r['kind'] == 'input' and r['status'] == 'fresh']) == 79
    assert len([r for r in fresh if r['kind'] == 'criterion' and r['status'] == 'fresh']) == 5
    record = {'status': 'FOCUSED_GATES_PASSED' if all(r['exit'] == 0 for r in results) else 'FOCUSED_GATES_FAILED',
              'commands': results, 'inputs_before_and_after_equal': True,
              'snapshots': before, 'fresh_inputs': 79, 'fresh_criteria': 5,
              'current_recorded_states': {k: v['Estado'] for k, v in observations.items()},
              'limits': 'Only INTEGRACAO-D14-20261202 and spec_errors for f0-gate checked. No global enumeration, full verification, Cargo, GUI, source or evidence-table mutation. Exit zero proves focused structure/freshness declarations; semantic criterion acceptance uses independent technical review.'}
    (BASE / 'verification/final-gates-execution.json').write_text(json.dumps(record, indent=2) + '\n')
    print(json.dumps({k: v for k, v in record.items() if k != 'snapshots'}, indent=2))
    return int(any(r['exit'] != 0 for r in results))


if __name__ == '__main__':
    raise SystemExit(main())
