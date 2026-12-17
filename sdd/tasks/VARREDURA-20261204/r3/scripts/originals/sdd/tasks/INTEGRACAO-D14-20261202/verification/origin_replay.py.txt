"""Check recovered source against named retained official origin responses only."""
import hashlib
import json
from pathlib import Path
import tomllib

ROOT = Path('/home/rodrigo/Projetos/ox')
ORIGIN = ROOT / 'sdd/tasks/FECHAMENTO-F0-20261201/r3/origin'
RECOVERED = Path('/tmp/oxd14-v-pristine')
OUT = ROOT / 'sdd/tasks/INTEGRACAO-D14-20261202/verification/origin-independent.json'


def read(path):
    assert path.is_file() and path.resolve(strict=True) == path, path
    return path.read_bytes()


def main():
    commit = json.loads(read(ORIGIN / 'upstream-commit.json'))
    tree = json.loads(read(ORIGIN / 'upstream-tree-object.json'))
    binding = json.loads(read(ORIGIN / 'upstream-bindings.json'))
    assert commit['sha'] == binding['commit']
    assert tree['sha'] == commit['tree']['sha'] == binding['tree']
    assert tree['truncated'] is False
    assert len(tree['tree']) == binding['untruncated_tree_entries']
    rows = []
    for item in binding['checked_blobs']:
        name = item['upstream_path']
        if name == 'Cargo.toml':
            path = ORIGIN / 'upstream-workspace.toml'
        elif name == 'LICENSE':
            path = RECOVERED / 'LICENSE'
        else:
            assert name.startswith('tiny_skia/')
            tail = name.removeprefix('tiny_skia/')
            assert tail == 'Cargo.toml' or tail.startswith('src/')
            path = RECOVERED / ('Cargo.toml.orig' if tail == 'Cargo.toml' else tail)
        data = read(path)
        entries = [entry for entry in tree['tree'] if entry['path'] == name]
        entry, = entries
        assert entry['type'] == 'blob' and entry['mode'] == '100644'
        assert entry['sha'] == item['git_blob_sha1']
        assert hashlib.sha1(b'blob %d\0' % len(data) + data).hexdigest() == entry['sha']
        assert len(data) == item['bytes']
        assert hashlib.sha256(data).hexdigest() == item['sha256']
        rows.append({'upstream_path': name, 'bytes': len(data), 'matches_official_tree': True})
    index = [json.loads(line) for line in read(ORIGIN / 'registry-index.jsonl').splitlines()]
    published, = [row for row in index if row['name'] == 'iced_tiny_skia' and row['vers'] == '0.14.0']
    assert published['cksum'] == binding['archive_sha256'] and published['yanked'] is False
    original = tomllib.loads(read(RECOVERED / 'Cargo.toml.orig').decode())
    normalized = tomllib.loads(read(RECOVERED / 'Cargo.toml').decode())
    workspace = tomllib.loads(read(ORIGIN / 'upstream-workspace.toml').decode())
    assert original['package']['license']['workspace'] is True
    assert workspace['workspace']['package']['license'] == normalized['package']['license'] == 'MIT'
    vcs = json.loads(read(RECOVERED / '.cargo_vcs_info.json'))
    assert vcs['git']['sha1'] == commit['sha'] and vcs['path_in_vcs'] == 'tiny_skia'
    result = {'status': 'RECOVERED_SOURCE_MATCHES_RETAINED_OFFICIAL_TREE', 'blob_checks': rows,
              'notice_and_license_inheritance_verified': True,
              'published_index_entry_not_yanked': True,
              'method': 'Independently derive Git blob IDs from recovered bytes and compare directly to retained untruncated official tree response, not just the binding summary; inspect VCS, manifests and exact LICENSE.',
              'limits': ['No network acquisition or signature verification repeated.',
                         'The publication archive container is absent; its checksum is matched between retained index and prior binding, not remeasured.',
                         'Cargo.lock and normalized manifest are publication inputs reconstructed against historical publication bindings; upstream source blobs and LICENSE are checked against official tree objects.']}
    OUT.write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
