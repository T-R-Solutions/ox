"""Preflight the explicit current evidence inputs before focused SDD gates."""
import importlib.util
import json
from pathlib import Path
import sys

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
REPO = HERE.parents[4]
PARSER = REPO / 'sdd/tools/sddtask.py'


def checked_scope():
    spec = importlib.util.spec_from_file_location('sddtask_verification', PARSER)
    parser = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = parser
    spec.loader.exec_module(parser)
    task = parser.parse(REPO / 'sdd/tasks/FECHAMENTO-F0-20261201.md')
    inputs, issues = parser.recorded_inputs(task)
    observations, observation_issues = parser.effective_observations(task)
    assert not issues and not observation_issues
    referenced = {ref for row in observations.values() for ref in parser.INPUT_ID_RE.findall(row.get('Inputs', ''))}
    files, nonfile = [], []
    for iid in sorted(referenced):
        row = inputs[iid]
        path = parser.single_path(row['source'], task.path.parent, REPO)
        if path is None:
            nonfile.append(iid)
            continue
        assert path.is_relative_to(REPO)
        relative = path.relative_to(REPO)
        assert '..' not in relative.parts
        assert relative.parts[0] in ('sdd', 'docs', '.codex', 'DESIGN.md', 'application')
        assert 'auditor' not in str(relative).lower()
        assert all(not part.is_symlink() for part in (path, *path.parents))
        assert path.is_file()
        files.append({'input': iid, 'path': str(relative), 'role': row['role']})
    return {'status': 'FOCUSED_GATE_SCOPE_CHECKED', 'current_file_inputs': files,
            'nonfile_inputs_not_followed': nonfile,
            'method': 'Parse only named task with current sddtask module, select current observations and referenced input paths; enforce permitted project namespaces and no symlinks or parent traversal before any dependent gate.',
            'limits': 'Scope preflight only; does not run gate, read input bytes, or recompose derived outputs.'}


if __name__ == '__main__':
    result = checked_scope()
    (HERE / 'gates-scope-independent.json').write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps({'status': result['status'], 'current_file_inputs': len(result['current_file_inputs']),
                      'nonfile_inputs_not_followed': result['nonfile_inputs_not_followed']}, indent=2))
