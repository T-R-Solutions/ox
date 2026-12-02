"""Bind the retained Zlib notices to the exact two published VCS revisions."""
import base64
import hashlib
import json
from pathlib import Path
import tomllib

ROOT = Path('/home/rodrigo/Projetos/ox')
BASE = ROOT / 'sdd/tasks/INTEGRACAO-D14-20261202'


def read(path):
    assert path.is_file() and path.resolve(strict=True) == path, path
    return path.read_bytes()


def main():
    rows = []
    for package in ('zune-core-0.4.12', 'zune-jpeg-0.4.21'):
        source = Path('/tmp/oxd14-cargo-home/registry/src/index.crates.io-1949cf8c6b5b557f') / package
        vcs = json.loads(read(source / '.cargo_vcs_info.json'))
        manifest = tomllib.loads(read(source / 'Cargo.toml').decode())
        assert manifest['package']['license'] == 'MIT OR Apache-2.0 OR Zlib'
        header = read(source / 'src/lib.rs').split(b'*/', 1)[0]
        assert b'Copyright (c) 2023.' in header and b'MIT, Apache License or Zlib license' in header
        commit = vcs['git']['sha1']
        binding = json.loads(read(BASE / 'preflight' / (package + '-license-binding.json')))
        notice = read(BASE / 'preflight' / (package + '-LICENSE-ZLIB'))
        assert binding['url'].endswith('?ref=' + commit)
        assert binding['download_url'] == f'https://raw.githubusercontent.com/etemesi254/zune-image/{commit}/LICENSE-ZLIB'
        assert binding['name'] == binding['path'] == 'LICENSE-ZLIB' and binding['type'] == 'file'
        assert binding['encoding'] == 'base64' and base64.b64decode(binding['content']) == notice
        assert len(notice) == binding['size'] == 818
        assert hashlib.sha1(b'blob %d\0' % len(notice) + notice).hexdigest() == binding['sha']
        rows.append({'package': package, 'vcs_subdirectory': vcs['path_in_vcs'], 'notice_bytes': len(notice),
                     'exact_commit_api_and_raw_bytes_equal': True, 'zlib_alternative_declared': True,
                     'original_header_retained_in_source': True})
    result = {'status': 'ZUNE_EXACT_NOTICES_RECOMPOSED', 'packages': rows,
              'method': 'Read actual cached package VCS, manifest and original copyright header; bind each API URL to that revision; independently decode API base64, compare whole notice, derive Git blob ID and size.',
              'limits': 'No network request or legal opinion. This identifies the declared Zlib alternative and its exact upstream text; source-distribution notice/header obligations remain applicable.'}
    (BASE / 'verification/zune-independent.json').write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
