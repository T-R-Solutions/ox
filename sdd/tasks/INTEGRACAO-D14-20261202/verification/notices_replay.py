"""Read the thirty affected package identities, declared notices and source references."""
import hashlib
import json
from pathlib import Path
import tarfile
import tomllib

ROOT = Path('/home/rodrigo/Projetos/ox')
BASE = ROOT / 'sdd/tasks/INTEGRACAO-D14-20261202'
CACHE = Path('/tmp/oxd14-cargo-home/registry')


def read(path):
    assert path.is_file() and path.resolve(strict=True) == path, path
    return path.read_bytes()


def main():
    records = json.loads(read(BASE / 'implementation/dependencies-identities-notices.json'))
    old = json.loads(read(ROOT / 'sdd/tasks/FECHAMENTO-F0-20261201/r4/optimization/D12-metadata.log'))
    baseline = {p['name'] + '@' + p['version'] for p in old['packages']}
    meta = json.loads(read(BASE / 'implementation/final/dependencies-metadata-final.stdout'))
    identities = {p['name'] + '@' + p['version']: p for p in meta['packages']}
    assert {r['identity'] for r in records} == identities.keys()
    selected = [r for r in records if r['identity'] not in baseline or r['identity'] in {'iced_tiny_skia@0.14.0', 'tiny-skia@0.11.4'}]
    assert len(selected) == 30 and all(r.get('notices') for r in selected)
    lock = tomllib.loads(read(ROOT / 'application/Cargo.lock').decode())
    checksums = {p['name'] + '@' + p['version']: p.get('checksum') for p in lock['package']}
    notice_rows, source_files = [], {}
    for record in selected:
        identity = record['identity']; manifest_path = Path(record['manifest_path'])
        package = identities[identity]
        assert manifest_path == Path(package['manifest_path'])
        source_root = manifest_path.parent
        assert source_root.is_relative_to(CACHE / 'src') or source_root.is_relative_to(ROOT / 'application/vendor')
        manifest = tomllib.loads(read(manifest_path).decode())
        assert manifest['package']['name'] + '@' + manifest['package']['version'] == identity
        assert manifest['package']['license'] == record['license'] == package['license']
        assert record['links'] is None and record['build_scripts'] == []
        archive = None
        if record.get('archive'):
            archive_path = Path(record['archive']['path'])
            assert archive_path.is_relative_to(CACHE / 'cache')
            assert hashlib.sha256(read(archive_path)).hexdigest() == checksums[identity] == record['archive']['sha256']
            archive = tarfile.open(archive_path)
        for notice in record['notices']:
            path = Path(notice['path'])
            assert path.is_relative_to(source_root) or path in {BASE / 'preflight/zune-core-0.4.12-LICENSE-ZLIB', BASE / 'preflight/zune-jpeg-0.4.21-LICENSE-ZLIB'}
            body = read(path)
            assert len(body) == notice['bytes'] and hashlib.sha256(body).hexdigest() == notice['sha256']
            assert body.strip()
            if archive is not None and path.is_relative_to(source_root):
                member = source_root.name + '/' + path.relative_to(source_root).as_posix()
                assert archive.extractfile(member).read() == body
            notice_rows.append({'identity': identity, 'notice': str(path), 'bytes': len(body),
                                'publication_or_exact_upstream_text': True})
        if archive is not None:
            archive.close()
        for row in record.get('unsafe_lexical_occurrences', []):
            path = Path(row['path']); assert path.is_relative_to(source_root)
            if str(path) not in source_files:
                body = read(path)
                assert hashlib.sha256(body).hexdigest() == row['source_sha256']
                source_files[str(path)] = body
            assert b'unsafe' in source_files[str(path)].splitlines()[row['line'] - 1]
    result = {'status': 'AFFECTED_NOTICES_AND_SOURCE_REFERENCES_RECOMPOSED', 'affected_packages': len(selected),
              'notice_files': len(notice_rows), 'notices': notice_rows,
              'unsafe_lexical_source_files_current': len(source_files),
              'new_native_links_or_build_scripts': 0,
              'method': 'Read all 30 affected real manifests and every named notice, bind registry archives to lock, compare shipped notice bytes directly to archive members, verify exact external Zune texts separately, inspect current source files and locations behind lexical unsafe references.',
              'limits': 'License texts and origin are verified; this is not legal clearance or a soundness proof. Lexical unsafe hits include comments, declarations and inactive platform/test code. Unchanged inherited dependency notices require their prior qualified bindings and impact review; Zune external texts are covered by zune-independent.json.'}
    (BASE / 'verification/notices-independent.json').write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps({k: v for k, v in result.items() if k != 'notices'}, indent=2))


if __name__ == '__main__':
    main()
