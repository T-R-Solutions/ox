"""Read-only independent source/binary bridge for the corrected native harness."""
import difflib
import hashlib
import json
from pathlib import Path

BASE = Path('/home/rodrigo/Projetos/ox/sdd/tasks/INTEGRACAO-D14-20261202')


def read(p):
    p = Path(p)
    assert p.is_file() and p.resolve() == p
    return p.read_bytes()


def sha(p):
    return hashlib.sha256(read(p)).hexdigest()


def main():
    binding = json.loads(read(BASE / 'implementation/native-cancel-binding.json'))
    command = json.loads(read(BASE / 'implementation/native-cancel-rustc.json'))
    assert binding['build'] == command and command['exit'] == 0
    before = read(binding['source_before']['path'])
    after = read(binding['source_after']['path'])
    assert sha(binding['source_before']['path']) == binding['source_before']['sha256']
    assert sha(binding['source_after']['path']) == binding['source_after']['sha256']
    assert before == read(BASE / 'implementation/native-cancel-desktop.before.rs')
    assert after == read(BASE / 'implementation/native-cancel-desktop.after.rs')
    old = b'''    let built = std::path::Path::new(env!("CARGO_BIN_EXE_ox"))
        .parent()
        .ok_or("bin parent")?;
    for (source, target) in [
        ("ox", "ox"),'''
    new = b'''    let selected_binary = std::env::var_os("OX_F0_BINARY")
        .map(std::path::PathBuf::from)
        .unwrap_or_else(|| std::path::PathBuf::from(env!("CARGO_BIN_EXE_ox")));
    let built = selected_binary.parent().ok_or("bin parent")?;
    std::fs::copy(&selected_binary, bins.join("ox"))?;
    for (source, target) in ['''
    assert before.count(old) == 1 and before.replace(old, new) == after
    original = json.loads(read(command['prior_native_compile_manifest']['path']))['artifacts']
    assert sha(command['prior_native_compile_manifest']['path']) == command['prior_native_compile_manifest']['sha256']
    native, = [a for a in original if a['target']['name'] == 'desktop']
    assert native['profile'] == binding['test_compile_profile']
    assert native['features'] == binding['test_features'] == []
    externs = []
    for item in command['reused_extern_artifacts']:
        assert sha(item['path']) == item['sha256']
        assert item['original_compiler_artifact'] in original
        assert item['path'] in item['original_compiler_artifact']['filenames']
        externs += ['--extern', item['name'] + '=' + item['path']]
    expected = ['/home/rodrigo/.rustup/toolchains/1.99.1-x86_64-unknown-linux-gnu/bin/rustc',
                '--test', '--edition=2024', '-C', 'opt-level=0', '-C', 'debuginfo=0',
                '-C', 'debug-assertions=on', '-C', 'overflow-checks=on', '--crate-name', 'desktop',
                '/tmp/oxd14-native-cancel/desktop.rs', '-L',
                'dependency=/home/rodrigo/Projetos/ox/application/target/ox-d14-instrumental/debug/deps',
                '-o', '/tmp/oxd14-native-cancel/desktop-built'] + externs
    assert command['command'] == expected
    assert command['env']['CARGO_BIN_EXE_ox'] == '/tmp/oxd14-final-frozen/normal/ox'
    for name in ('RUSTFLAGS', 'CARGO_ENCODED_RUSTFLAGS', 'RUSTC_WRAPPER', 'RUSTC_WORKSPACE_WRAPPER'):
        assert command['env'][name] is None
    frozen = Path('/tmp/oxd14-native-cancel-frozen')
    current = json.loads(read(frozen / 'artifact.json'))
    previous = json.loads(read('/tmp/oxd14-final-frozen/artifact.json'))
    assert sha(frozen / 'artifact.json') == binding['artifact']['sha256']
    assert sha('/tmp/oxd14-final-frozen/artifact.json') == binding['original_artifact_unchanged']['sha256']
    for key in ('app_binary', 'test_binary', 'native_app_binary'):
        assert read(current[key]) == read(previous[key])
        assert sha(current[key]) == current[key + '_sha256'] == previous[key + '_sha256']
    helpers = []
    for mode in ('normal', 'instrumental'):
        for name in ('local-task', 'task-oracle', 'held-task-oracle'):
            p = frozen / mode / name
            assert read(p) == read(Path('/tmp/oxd14-final-frozen') / mode / name)
            helpers.append({'path': str(p), 'sha256': sha(p)})
    assert read(current['native_test_binary']) == read('/tmp/oxd14-native-cancel/desktop-built')
    assert sha(current['native_test_binary']) == current['native_test_binary_sha256'] == binding['new_test']['sha256']
    assert b'/tmp/oxd14-final-frozen/normal/ox' in read(current['native_test_binary'])
    # Each canonical case reaches launch(), except held/cancel, whose exact changed
    # block above copies the selected binary and sibling helpers before spawning.
    text = after.decode()
    assert text.count('Command::new(binary)') == 1
    assert text.count('env!("CARGO_BIN_EXE_ox")') == 2
    assert text.count('let (mut app, conn, window) = launch()?;') == 6
    assert text.count('launch_in_workspace(&bins.join("ox"), &workspace)?;') == 1
    result = {'status': 'CORRECTED_NATIVE_HARNESS_BRIDGE_CONFIRMED',
              'source_delta': list(difflib.unified_diff(before.decode().splitlines(), text.splitlines(), lineterm='')),
              'profile_and_features_equal_prior_native': True,
              'reused_externs': command['reused_extern_artifacts'], 'helpers_checked': helpers,
              'app_and_collector_byte_identical': True, 'all_seven_native_call_paths_reviewed': True,
              'method': 'Read actual before/after sources, require exact single picker replacement, compare direct rustc command/profile/features to original compiler artifacts, hash exact nominated extern rlibs, compare all copied app/collector/helper bytes, and inspect both runtime and embedded fallback resolution.',
              'limits': 'No rebuild or test execution by verifier. Direct extern artifacts are bound to preceding native compiler records; transitive linkage relies on rustc metadata resolution and prior source/build bridge, not a new compiler or linker audit. Only rebound journeys can supply canonical cancel acceptance.'}
    (BASE / 'verification/native-rebound-independent.json').write_text(json.dumps(result, indent=2) + '\n')
    print(result['status'])


if __name__ == '__main__':
    main()
