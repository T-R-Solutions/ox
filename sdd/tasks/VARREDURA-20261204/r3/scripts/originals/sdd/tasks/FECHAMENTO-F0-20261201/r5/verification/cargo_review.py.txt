"""Inspect explicit Cargo checks and preserved environment failures, do not run Cargo."""
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
IMPL = HERE.parent / 'implementation'


def read(path):
    assert all(not p.is_symlink() for p in [path, *path.parents])
    return path.read_bytes()


def main():
    records = {}
    for name in ('D14-fmt', 'D14-check', 'D14-clippy', 'D14-metadata', 'D14-test', 'D14-test-no-incremental',
                 'D14-test-after-relocation', 'D14-test-relocated-short-temp'):
        row = json.loads(read(IMPL / (name + '.json')))
        assert row['cwd'] == '/tmp/ox-f0-r5-candidate-D14/application'
        assert row['source_bindings_equal_after']
        if name != 'D14-fmt':
            assert '--locked' in row['command'] and '--offline' in row['command']
        records[name] = row
    assert all(records[name]['exit'] == 0 for name in ('D14-fmt', 'D14-check', 'D14-clippy', 'D14-metadata', 'D14-test-relocated-short-temp'))
    assert all(records[name]['exit'] == 101 for name in ('D14-test', 'D14-test-no-incremental', 'D14-test-after-relocation'))
    for name in ('D14-test', 'D14-test-no-incremental'):
        log = read(IMPL / (name + '.log')).decode()
        assert 'Disk quota exceeded' in log or 'os error 122' in log
    failed = read(IMPL / 'D14-test-after-relocation.log').decode()
    assert 'test result: FAILED. 0 passed; 5 failed; 0 ignored' in failed and 'Io(InvalidInput)' in failed
    names = ('cancel_in_flight_call_reaps_before_return_and_cleans_socket', 'incompatible_and_unauthorized_are_rejected',
             'malformed_oversized_and_wrong_correlation_fail_closed', 'real_process_negotiation_shutdown_and_recovery',
             'timeout_and_crash_are_distinct_and_bounded')
    passed = read(IMPL / 'D14-test-relocated-short-temp.log').decode()
    assert 'test result: FAILED.' not in passed and not re.search(r'^error:', passed, re.M)
    assert all(f'test {name} ... FAILED' in failed and f'test {name} ... ok' in passed for name in names)
    old, new = (records[name]['extra_env'] for name in ('D14-test-after-relocation', 'D14-test-relocated-short-temp'))
    assert old['CARGO_INCREMENTAL'] == new['CARGO_INCREMENTAL'] == '0'
    assert new['TMPDIR'] == '/tmp' and len(old['TMPDIR'].encode()) == 86
    assert records['D14-test-after-relocation']['command'] == records['D14-test-relocated-short-temp']['command']
    source = read(Path('/tmp/ox-f0-r5-candidate-D14/application/crates/ox-plugin/src/host.rs')).decode()
    assert 'std::env::temp_dir().join(format!(' in source
    assert 'UnixListener::bind(host.directory.join("socket")).map_err(io)?' in source
    result = {'status': 'D14_CARGO_CHECKS_AND_ENVIRONMENT_RECOVERY_REVIEWED',
              'successful_checks': ['fmt', 'check workspace all-targets locked/offline', 'clippy workspace all-targets -D warnings locked/offline', 'metadata Linux locked/offline', 'test workspace locked/offline'],
              'preserved_quota_failures': ['D14-test', 'D14-test-no-incremental'],
              'preserved_long_TMPDIR_failure': {'record': 'D14-test-after-relocation', 'failed_host_cases': list(names), 'TMPDIR_bytes': 86},
              'successful_successor': 'D14-test-relocated-short-temp', 'successor_exit': 0,
              'same_command_sources_incremental_setting_shorter_TMPDIR': True,
              'source_causal_boundary': 'Host::start appends ox-plugin-<PID>-<sequence>/socket to std::env::temp_dir and binds UnixListener. The 86-byte home prefix overflows the Unix socket address budget for the observed process-name sizes; InvalidInput failures disappear with /tmp under the same command and source bindings.',
              'ignored_cases_limit': 'Workspace still ignores six dedicated native desktop cases and one subprocess helper entry as in the baseline. Native journey/matrix observations are separate; ignored is not counted as passed.',
              'method': 'Read command/environment/exit records and raw logs; verify all five failed host names pass in the unfiltered successor, inspect actual host temp/socket construction and same-command controlled environment change. No Cargo invocation by verifier.',
              'limits': 'Environment diagnosis uses actual controlled test contrast and source boundary, without syscall tracing. Build cache relocation and TMPDIR are operational recovery, not changes to accepted frozen binaries. Dependency warnings retained, no claim of a warning-free complete verification.'}
    (HERE / 'D14-cargo-independent.json').write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
