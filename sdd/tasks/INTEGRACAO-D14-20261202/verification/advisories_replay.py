"""Select every matching advisory from the retained complete tree and read its body."""
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
import tomllib

ROOT = Path('/home/rodrigo/Projetos/ox')
BASE = ROOT / 'sdd/tasks/INTEGRACAO-D14-20261202'
OLD = ROOT / 'sdd/tasks/FECHAMENTO-F0-20261201/r2/dependencies'


def read(path):
    assert path.is_file() and path.resolve(strict=True) == path, path
    return path.read_bytes()


def version(text):
    assert re.fullmatch(r'\d+\.\d+\.\d+', text), text
    return tuple(map(int, text.split('.')))


def matches(text, requirement):
    current = version(text)
    for piece in requirement.split(','):
        match = re.fullmatch(r'\s*(>=|<=|>|<|\^|=)\s*(\d+\.\d+\.\d+)\s*', piece)
        assert match, piece
        operator, target = match.groups(); target = version(target)
        if operator == '^':
            a, b, c = target
            upper = (a + 1, 0, 0) if a else (0, b + 1, 0) if b else (0, 0, c + 1)
            ok = target <= current < upper
        else:
            ok = {'>=': current >= target, '<=': current <= target, '>': current > target,
                  '<': current < target, '=': current == target}[operator]
        if not ok:
            return False
    return True


def main():
    assert matches('0.22.1', '>= 0.5.2') and not matches('0.5.1', '>= 0.5.2')
    assert matches('0.8.53', '>= 0.8.20') and not matches('0.8.19', '>= 0.8.20')
    assert matches('0.4.9', '^0.4.5') and not matches('0.5.0', '^0.4.5')
    meta = json.loads(read(BASE / 'implementation/final/dependencies-metadata-final.stdout'))
    identities = {p['id']: p['name'] + '@' + p['version'] for p in meta['packages']}
    compiled = set()
    for line in read(BASE / 'implementation/final/build-normal.stdout').splitlines():
        if line.startswith(b'{'):
            row = json.loads(line)
            if row.get('reason') == 'compiler-artifact':
                compiled.add(identities[row['package_id']])
    tree = json.loads(read(OLD / 'sources/tree.json'))
    assert tree['truncated'] is False
    names = {p['name'] for p in meta['packages']}
    entries = [entry for entry in tree['tree'] if entry['type'] == 'blob' and entry['path'].startswith('crates/') and entry['path'].endswith('.md') and entry['path'].split('/')[1] in names]
    selected = json.loads(read(BASE / 'implementation/dependencies-advisory-selection.json'))
    assert selected['commit'] == '8b46c1ad6c00f8bf237b4b12a64652364eb3b2e8'
    rows = []
    for entry in entries:
        name = entry['path']
        assert len(Path(name).parts) == 3
        path = OLD / 'sources' / name
        if not path.is_file():
            path = BASE / 'preflight' / Path(name).name
            assert path.name in {'RUSTSEC-2017-0004.md', 'RUSTSEC-2020-0029.md', 'RUSTSEC-2026-0206.md'}
        body = read(path)
        assert hashlib.sha1(b'blob %d\0' % len(body) + body).hexdigest() == entry['sha']
        text = body.decode(); assert text.startswith('```toml\n')
        advisory = tomllib.loads(text.split('```toml\n', 1)[1].split('```', 1)[0])
        package = advisory['advisory']['package']
        assert package == name.split('/')[1]
        for package_record in meta['packages']:
            if package_record['name'] != package:
                continue
            number = package_record['version']; ranges = advisory['versions']
            outcome = 'withdrawn' if advisory['advisory'].get('withdrawn') else 'unaffected' if any(matches(number, req) for req in ranges.get('unaffected', [])) else 'patched' if any(matches(number, req) for req in ranges.get('patched', [])) else 'affected'
            identity = package + '@' + number
            rows.append({'package': identity, 'id': advisory['advisory']['id'], 'status': outcome,
                         'compiled': identity in compiled, 'informational': advisory['advisory'].get('informational'),
                         'versions': ranges, 'body': str(path.relative_to(ROOT))})
    affected = [row for row in rows if row['status'] == 'affected']
    assert {(r['package'], r['id'], r['compiled']) for r in affected} == {
        ('ttf-parser@0.25.1', 'RUSTSEC-2026-0192', True),
        ('rustybuzz@0.20.1', 'RUSTSEC-2026-0206', False)}
    result = {'status': 'FULL_METADATA_ADVISORY_SELECTION_RECOMPOSED', 'snapshot_commit': selected['commit'],
              'snapshot_date': selected['commit_date'], 'tree_entries': len(tree['tree']),
              'metadata_packages': len(meta['packages']), 'selected_advisories': len(entries),
              'version_comparisons': len(rows), 'outcomes': dict(Counter(r['status'] for r in rows)),
              'affected': affected, 'comparisons': rows,
              'method': 'Select by all 239 metadata package names across the complete retained official tree, verify each of 33 body blob IDs, parse actual version ranges and independently evaluate all selected package versions with bounded comparator/caret parser and boundary checks; label compiler presence from raw final build units.',
              'limits': 'Snapshot is 2026-12-01; no online refresh or general security guarantee. ttf-parser remains under the adopted F0 exception. rustybuzz is not accepted as active: retained metadata-only disposition requires requalification before activating SVG text/wgpu.'}
    (BASE / 'verification/advisories-independent.json').write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps({k: v for k, v in result.items() if k != 'comparisons'}, indent=2))


if __name__ == '__main__':
    main()
