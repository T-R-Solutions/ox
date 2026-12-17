"""Bounded snapshot fixtures: no repository traversal or real Cargo/scanners."""

import contextlib
import json
import os
import shutil
import stat
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import support as S

ROOT = Path(__file__).resolve().parents[2]
COPIED = (
    "scripts/lib/common.sh", "scripts/lib/process.sh", "scripts/lib/registry.sh",
    "scripts/lib/files.sh", "scripts/lib/reports.sh", "scripts/lib/backends.sh",
    "scripts/checks/run.sh", "scripts/config/automation.json",
)


@contextlib.contextmanager
def fixture(check="check"):
    with tempfile.TemporaryDirectory(prefix="ox-inventory-") as directory:
        root = Path(directory)
        for relative in COPIED:
            target = root / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT / relative, target)
        preimages = os.environ.get("OX_SNAPSHOT_PREIMAGES")
        if preimages:
            for relative, name in (("scripts/lib/files.sh", "files.sh.txt"), ("scripts/checks/run.sh", "run.sh.txt")):
                shutil.copyfile(Path(preimages) / name, root / relative)
        catalog_path = root / "scripts/config/automation.json"
        catalog = json.loads(catalog_path.read_bytes())
        catalog["checks"]["geiger"].pop("executable", None)
        catalog_path.write_text(json.dumps(catalog))
        files = {
            "application/Cargo.toml": '[workspace]\nmembers=["crates/one","crates/two"]\n',
            "application/Cargo.lock": "version = 4\n",
            "application/rust-toolchain.toml": '[toolchain]\nchannel="fixture"\n',
            "application/crates/one/Cargo.toml": '[package]\nname="one"\nversion="1"\n',
            "application/crates/one/src/lib.rs": "pub fn one() {}\n",
            "application/crates/two/Cargo.toml": '[package]\nname="two"\nversion="1"\n',
            "application/crates/two/src/lib.rs": "pub fn two() {}\n",
            "application/vendor/fork/Cargo.toml": '[package]\nname="fork"\n',
            "application/vendor/fork/src/lib.rs": "pub fn fork() {}\n",
            "application/target/generated.rs": "generated\n", "docs/note.md": "external documentation\n",
        }
        for relative, text in files.items():
            target = root / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(text)
        (root / "application/empty").mkdir()
        output = root / "run" / check
        output.mkdir(parents=True)
        (output.parent / ".owner").write_text("ox-local-v2\n")
        yield root, output


def shell(root, code, *args, extra_env=None):
    environment = S.environment(PYTHONDONTWRITEBYTECODE="1")
    environment.update(extra_env or {})
    return subprocess.run(["/bin/bash", "-c", code, "_", str(root), *map(str, args)],
                          env=environment, capture_output=True, timeout=30, check=False)


PRELUDE = '''source "$1/scripts/lib/common.sh"
source "$1/scripts/lib/registry.sh"
source "$1/scripts/lib/files.sh"
ROOT=$1
AUTOMATION_JSON=$(cat -- "$ROOT/scripts/config/automation.json")
'''


def snapshot(root, output, fault=""):
    return shell(root, PRELUDE + fault + '\nsource_snapshot "$2" application', output)


def verify(root, output, fault=""):
    return shell(root, PRELUDE + fault + '''
if declare -F verify_source_inventory >/dev/null; then verify_source_inventory "$2" application || exit 1; fi
verify_inputs "$2"
''', output)


def mutate(root, kind):
    lib = root / "application/crates/one/src/lib.rs"
    if kind in ("file", "manifest", "vendor", "directory"):
        relative = {"file": "crates/one/src/new.rs", "manifest": "crates/new/Cargo.toml",
                    "vendor": "vendor/fork/src/new.rs", "directory": "empty-new"}[kind]
        path = root / "application" / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        if kind == "directory":
            path.mkdir()
        else:
            path.write_text("new selected input\n")
    elif kind == "remove":
        lib.rename(root / "retained-input")
    elif kind == "type":
        lib.rename(root / "retained-input")
        lib.mkdir()
    elif kind == "directory-type":
        path = root / "application/empty"
        path.rmdir()
        path.write_bytes(b"now a file")
    elif kind == "mode":
        lib.chmod(0o600 if stat.S_IMODE(lib.stat().st_mode) != 0o600 else 0o644)
    elif kind == "directory-mode":
        path = root / "application/empty"
        path.chmod(0o700 if stat.S_IMODE(path.stat().st_mode) != 0o700 else 0o755)
    elif kind == "content":
        lib.write_bytes(b"changed bytes\x00\xff")
    elif kind in ("link", "dangling", "fifo"):
        path = root / "application/unexpected"
        if kind == "fifo":
            os.mkfifo(path)
        else:
            path.symlink_to(root / ("retained-input" if kind == "dangling" else "application/Cargo.lock"))
    else:
        raise AssertionError(kind)


FAKE_TOOL = '''#!{python}
import json,os,sys
from pathlib import Path
if "--version" in sys.argv:
 print("0.9.2");raise SystemExit(0)
root=Path(os.environ["FIXTURE_ROOT"])
marker=root/"scanner-count"
count=int(marker.read_text())+1 if marker.exists() else 1
marker.write_text(str(count))
origin=root if os.environ.get("MUTATE_ORIGIN")=="original" else Path.cwd().parent
when=os.environ.get("MUTATE_WHEN","")
if when=="during" or (when=="member" and count==1):
 (origin/"application/added.rs").write_text("new selected input")
name=os.environ["CHECK"]
if name=="coverage":
 Path(sys.argv[sys.argv.index("--output-path")+1]).write_text("SF:fixture.rs\\nend_of_record\\n")
elif name=="machete":
 print("cargo-machete didn't find any unused dependencies in this directory. Good job!")
 print("Analyzing dependencies of crates in ....\\nDone!",file=sys.stderr)
elif name=="audit":
 print(json.dumps({{"database":{{}},"lockfile":{{}},"vulnerabilities":{{"list":[],"count":0}}}}))
elif name=="deny":
 print(json.dumps({{"type":"summary","fields":{{k:{{"errors":0,"warnings":0,"notes":0,"helps":0}} for k in ("bans","licenses","sources")}}}}),file=sys.stderr)
else:
 print(json.dumps({{"packages":[{{}}],"packages_without_metrics":[],"used_but_not_scanned_files":[]}}))
if name not in ("machete","deny"):sys.stderr.buffer.write(b"retained raw\\x00\\xff\\n")
'''


def adapter(root, output, name, when="", origin="original"):
    tool = root / "bin/tool"
    tool.parent.mkdir(exist_ok=True)
    tool.write_text(FAKE_TOOL.format(python=sys.executable))
    tool.chmod(0o700)
    policy = root / "scripts/config/native/cargo-audit/audit.toml"
    policy.parent.mkdir(parents=True, exist_ok=True)
    policy.write_text("# controlled none-route policy\n")
    for filename in ("llvm-cov", "llvm-profdata"):
        path = root / "lib/rustlib/fixture/bin" / filename
        path.parent.mkdir(parents=True, exist_ok=True)
        path.touch()
    code = '''source "$1/scripts/checks/run.sh"
select_backend() {
 BACKEND=native; TOOL_BIN=$ROOT/bin/tool
 if [[ $CHECK == audit || $CHECK == deny ]]; then DATA=''; CONFIG=''; RULE=''; fi
}
installed_cargo() { CARGO=$ROOT/bin/cargo; }
workspace_metadata() {
 jq -n --arg root "$ROOT" '{workspace_members:["one","two"],packages:[{id:"one",manifest_path:($root+"/application/crates/one/Cargo.toml")},{id:"two",manifest_path:($root+"/application/crates/two/Cargo.toml")}]}';
}
check_command() {
 local check=$1 result=$2 selected=$3 origin
 CWD=$selected/application
 [[ $SNAPSHOT != none ]] || CWD=$ROOT/application
 CMD=("$ROOT/bin/tool")
 [[ $check != coverage ]] || CMD+=(--output-path "$result/coverage.lcov")
 if [[ ${MUTATE_WHEN:-} == before ]]; then
  origin=$ROOT; [[ $MUTATE_ORIGIN == original ]] || origin=$selected
  printf 'new selected input' >"$origin/application/added.rs"
 fi
}
main --root "$1" --check "$2" --output "$3"
'''
    return shell(root, code, name, output, extra_env={"OX_ACTIVE_RUN": str(output.parent), "FIXTURE_ROOT": str(root),
                  "CHECK": name, "MUTATE_WHEN": when, "MUTATE_ORIGIN": origin})


class SnapshotInventoryTests(unittest.TestCase):
    def test_each_original_and_copy_mutation_invalidates_inventory(self):
        for origin in ("original", "copy"):
            for kind in ("file", "manifest", "vendor", "directory", "remove", "type", "directory-type",
                         "mode", "directory-mode", "content", "link", "dangling", "fifo"):
                with self.subTest(origin=origin, kind=kind), fixture() as (root, output):
                    self.assertEqual(snapshot(root, output).returncode, 0)
                    mutate(root if origin == "original" else output / "source", kind)
                    result = verify(root, output)
                    self.assertNotEqual(result.returncode, 0, result.stderr)

    def test_special_names_round_trip_and_target_docs_remain_excluded(self):
        with fixture() as (root, output):
            for name in ("space name.rs", "unicode-ação.rs", "back\\slash.rs", "line\nbreak.rs", "trailing\n"):
                (root / "application" / name).write_bytes(b"named bytes\x00\xff")
            self.assertEqual(snapshot(root, output).returncode, 0)
            result = verify(root, output)
            self.assertEqual(result.returncode, 0, result.stderr)
            for base in (root, output / "source"):
                (base / "application/target").mkdir(exist_ok=True)
                (base / "application/target/new.rs").write_text("excluded output")
                (base / "docs").mkdir(exist_ok=True)
                (base / "docs/new.md").write_text("excluded docs")
                (base / "application/target/link").symlink_to(base / "docs")
                os.mkfifo(base / "application/target/ignored.pipe")
            result = verify(root, output)
            self.assertEqual(result.returncode, 0, result.stderr)

    def test_input_add_does_not_change_selection_or_require_recopy(self):
        with fixture() as (root, output):
            self.assertEqual(snapshot(root, output).returncode, 0)
            baseline = (output / "selected-inputs.json").read_bytes()
            (root / "policy.json").write_text("configuration outside application")
            result = shell(root, PRELUDE + '''
input_add "$2" policy.json || exit 1
cp() { return 7; }
chmod() { return 7; }
verify_source_inventory "$2" application || exit 1
verify_inputs "$2"
''', output)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual((output / "selected-inputs.json").read_bytes(), baseline)
            self.assertIn("policy.json", json.loads((output / "inputs.json").read_bytes()))

    def test_failed_find_capture_hash_stat_and_partial_enumeration_reject(self):
        faults = (
            'find() { return 7; }', 'capture_nul() { return 7; }', 'capture_lines() { return 7; }',
            'hash_file() { return 7; }', 'stat() { return 7; }',
            'find() { printf "./application\\0"; return 7; }',
        )
        for fault in faults:
            with self.subTest(fault=fault), fixture() as (root, output):
                self.assertNotEqual(snapshot(root, output, fault).returncode, 0)
            for origin in ("original", "copy"):
                with self.subTest(fault=fault, origin=origin), fixture() as (root, output):
                    self.assertEqual(snapshot(root, output).returncode, 0)
                    if origin == "copy":
                        result = shell(root, PRELUDE + fault + '\nsource_inventory "$2/source" application "$2/copy-current.json"', output)
                    else:
                        result = verify(root, output, fault)
                    self.assertNotEqual(result.returncode, 0)

    def test_all_and_code_keep_legacy_selection_and_bytes(self):
        original = ROOT / "sdd/tasks/VARREDURA-20261204/r7/snapshot-inventory/files.sh.txt"
        for mode in ("all", "code"):
            with self.subTest(mode=mode), fixture() as (root, output):
                other = output.parent / "legacy"
                other.mkdir()
                result = shell(root, PRELUDE + 'source_snapshot "$2" "$3"', output, mode)
                self.assertEqual(result.returncode, 0, result.stderr)
                result = shell(root, PRELUDE + 'source "$4"; source_snapshot "$2" "$3"', other, mode, original)
                self.assertEqual(result.returncode, 0, result.stderr)
                for name in ("inputs.json", "input_modes.json"):
                    self.assertEqual(json.loads((output / name).read_bytes()), json.loads((other / name).read_bytes()))

    def test_none_routes_do_not_receive_a_source_inventory(self):
        for name in ("audit", "deny"):
            with self.subTest(name=name), fixture(name) as (root, output):
                result = adapter(root, output, name)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertFalse((output / "selected-inputs.json").exists())
                self.assertFalse((output / "source").exists())

    def test_invalid_initial_source_never_starts_scanner(self):
        for name in ("machete", "coverage", "geiger"):
            with self.subTest(name=name), fixture(name) as (root, output):
                mutate(root, "link")
                result = adapter(root, output, name)
                self.assertEqual(result.returncode, 3, result.stderr)
                self.assertFalse((root / "scanner-count").exists())

    def test_native_routes_positive_preflight_and_final_drift_preserve_raw(self):
        for name in ("machete", "coverage", "geiger"):
            for origin in ("original", "copy"):
                for when in ("", "before", "during"):
                    with self.subTest(name=name, origin=origin, when=when), fixture(name) as (root, output):
                        result = adapter(root, output, name, when, origin)
                        assessment = json.loads((output / "assessment.json").read_bytes())
                        if not when:
                            self.assertEqual(result.returncode, 0, result.stderr)
                            self.assertEqual(assessment["tool_exit_code"], 0)
                        elif when == "before":
                            self.assertEqual(result.returncode, 3, result.stderr)
                            self.assertEqual(assessment["reason_code"], "INPUT_INVALID")
                            self.assertFalse((root / "scanner-count").exists())
                        else:
                            self.assertEqual(result.returncode, 2, result.stderr)
                            self.assertEqual(assessment["reason_code"], "INPUT_INVALID")
                            raw = output / ("tool/0/stderr.log" if name == "geiger" else "tool/stderr.log")
                            expected = (b"Analyzing dependencies of crates in ....\nDone!\n" if name == "machete"
                                        else b"retained raw\x00\xff\n")
                            self.assertEqual(raw.read_bytes(), expected)

    def test_geiger_drift_stops_the_next_member(self):
        for origin in ("original", "copy"):
            with self.subTest(origin=origin), fixture("geiger") as (root, output):
                result = adapter(root, output, "geiger", "member", origin)
                self.assertEqual(result.returncode, 2, result.stderr)
                self.assertEqual((root / "scanner-count").read_text(), "1")
                self.assertFalse((output / "tool/1").exists())

    def test_fake_scanner_addition_cannot_be_reported_as_passed(self):
        with fixture("machete") as (root, output):
            result = adapter(root, output, "machete", "during", "original")
            assessment = json.loads((output / "assessment.json").read_bytes())
            self.assertTrue((root / "application/added.rs").is_file())
            self.assertEqual(assessment["tool_exit_code"], 0)
            self.assertEqual(result.returncode, 2, assessment)
            self.assertEqual(assessment["reason_code"], "INPUT_INVALID")


if __name__ == "__main__":
    unittest.main(verbosity=2)
