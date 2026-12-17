"""Verification profiles (quick, standard, complete) on disposable Git repositories.

Contract: sdd/workflow.md#verificação. Every case uses a temporary root with a copied
scripts/ tree and stub governance tools; the real checkout is never executed or scanned.
"""

import json
import shutil
import tempfile
import unittest
from pathlib import Path

import support as S

STUB = "import sys\nprint('stub ok', sys.argv[1:])\n"


class ProfileFixture:
    def __init__(self):
        self.temp = tempfile.TemporaryDirectory(prefix="ox-profiles-")
        self.root = Path(self.temp.name)
        S.copy_scripts_fixture(self.root)
        for rel in ("AGENTS.md", "sdd/workflow.md", "docs/guide.md", "application/src/lib.rs",
                    "tools/governance/tests/README.md", "tools/auditor/kit.md"):
            path = self.root / rel
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text("base\n")
        for rel in ("sdd/tools/validate.py", "tools/governance/scripts/check-ox.py",
                    "tools/governance/scripts/run-tests.py"):
            path = self.root / rel
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(STUB)
        (self.root / "application/Cargo.lock").write_text("# lock\n")
        self.git("init", "-q")
        self.git("add", "-A")
        self.git("-c", "user.email=t@t", "-c", "user.name=t", "commit", "-qm", "base")

    def git(self, *args):
        # Reviewed test adapter (support.run): fixed argv, no shell.
        S.run(["git", "-C", str(self.root), *args], check=True, capture_output=True)

    def touch(self, rel, text="changed\n"):
        path = self.root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)

    def automate(self, *args, check=True):
        result = S.run(["/bin/bash", str(self.root / "scripts/automate.sh"), *args, "--root", str(self.root)],
                       capture_output=True, timeout=120, env=S.environment(TOOLBOX_BIN="/nonexistent/toolbox"))
        if check and result.returncode:
            raise AssertionError(result.stderr.decode(errors="replace"))
        return result

    def plan(self, *args):
        rows = json.loads(self.automate("plan", *args).stdout)
        return [row[0] for row in rows], {row[0]: row[2] for row in rows}

    def shell(self, code, *args):
        prelude = ('source "$1/lib/common.sh"; for m in process registry profiles; do source "$1/lib/$m.sh"; done; '
                   'ROOT=$2; shift 2; ')
        result = S.run(["/bin/bash", "-c", prelude + code, "_", str(self.root / "scripts"), str(self.root), *args],
                       capture_output=True, env=S.environment())
        if result.returncode:
            raise AssertionError(result.stderr.decode(errors="replace"))
        return result.stdout.decode()

    def cleanup(self):
        self.temp.cleanup()


class ProfileSelectionTests(unittest.TestCase):
    def setUp(self):
        self.fixture = ProfileFixture()
        self.addCleanup(self.fixture.cleanup)

    def test_documentation_change_never_selects_rust_docker_or_whole_repository_checks(self):
        self.fixture.touch("sdd/workflow.md")
        self.fixture.touch("NOTES.md")
        names, argv = self.fixture.plan("--profile", "quick")
        self.assertEqual(names, ["sdd-structure", "governance-tests"])
        self.assertEqual(argv["governance-tests"][-6:], ["--group", "fast", "--only", "governance", "--only", "sdd"])

    def test_scripts_change_selects_native_script_checks_only(self):
        self.fixture.touch("scripts/new-helper.sh", "#!/usr/bin/env bash\n")
        names, _ = self.fixture.plan("--profile", "quick")
        self.assertEqual(names, ["sdd-structure", "governance-tests", "scripts-syntax", "scripts-tests"])

    def test_application_change_avoids_redundant_compilation(self):
        self.fixture.touch("application/src/lib.rs", "pub fn x() {}\n")
        names, _ = self.fixture.plan("--profile", "quick")
        self.assertEqual(names, ["sdd-structure", "governance-tests", "rust-fmt", "rust-test", "rust-clippy"])

    def test_auditor_kit_is_outside_change_detection(self):
        self.fixture.touch("tools/auditor/kit.md", "alterado\n")
        self.assertEqual(self.fixture.shell("changed_surfaces"), "")
        names, _ = self.fixture.plan("--profile", "quick")
        self.assertEqual(names, ["sdd-structure", "governance-tests"], "só a superfície obrigatória")

    def test_unmapped_directories_and_deleted_root_files_are_detected(self):
        self.fixture.touch("assets/logo.svg", "<svg/>\n")
        self.assertEqual(self.fixture.shell("changed_surfaces").split(), ["application", "docs", "scripts"])
        (self.fixture.root / "assets/logo.svg").unlink()
        # tools/ is never listed (POL-11): only catalog-declared tools/ entries are watched.
        self.fixture.touch("tools/other/x.txt")
        self.assertEqual(self.fixture.shell("changed_surfaces").split(), [])
        self.assertEqual(self.fixture.shell("catalog_load; top_level_dirs | grep '^tools' || true").split(),
                         ["tools/governance"])
        self.fixture.touch("tools/governance/tests/README.md", "changed\n")
        self.assertEqual(self.fixture.shell("changed_surfaces").split(), ["docs"])
        self.fixture.git("checkout", "--", "tools/governance/tests/README.md")
        (self.fixture.root / "tools/other/x.txt").unlink()
        (self.fixture.root / "AGENTS.md").unlink()
        self.assertEqual(self.fixture.shell("changed_surfaces").split(), ["docs"], "raiz apagada é detectada")

    def test_standard_adds_security_without_complete_only_or_history(self):
        self.fixture.touch("docs/guide.md")
        names, _ = self.fixture.plan("--profile", "standard")
        self.assertEqual(names, ["sdd-structure", "governance-tests", "gitleaks", "opengrep", "osv", "trivy"])

    def test_python_change_under_sdd_or_governance_selects_python_checks(self):
        expected = ["sdd-structure", "governance-tests", "ruff", "gitleaks", "opengrep", "osv", "trivy", "bandit"]
        for rel in ("sdd/tools/helper.py", "tools/governance/scripts/helper.py"):
            with self.subTest(path=rel):
                self.fixture.touch(rel, "x = 1\n")
                names, _ = self.fixture.plan("--profile", "standard")
                self.assertEqual(names, expected)
                (self.fixture.root / rel).unlink()
        self.fixture.touch("tools/governance/scripts/old.py", "x = 1\n")
        self.fixture.git("add", "-A")
        self.fixture.git("-c", "user.email=t@t", "-c", "user.name=t", "commit", "-qm", "old")
        (self.fixture.root / "tools/governance/scripts/old.py").unlink()
        names, _ = self.fixture.plan("--profile", "standard")
        self.assertEqual(names, expected, "Python apagado também seleciona")

    def test_non_python_change_or_explicit_check_adds_no_python_checks(self):
        self.fixture.touch("sdd/workflow.md")
        names, _ = self.fixture.plan("--profile", "standard")
        self.assertNotIn("ruff", names)
        self.assertNotIn("bandit", names)
        self.fixture.touch("sdd/tools/helper.py", "x = 1\n")
        names, _ = self.fixture.plan("--profile", "standard", "--check", "gitleaks")
        self.assertEqual(names, ["sdd-structure", "governance-tests", "gitleaks"])

    def test_quick_records_python_checks_outside_the_profile_instead_of_passing(self):
        self.fixture.touch("sdd/tools/helper.py", "x = 1\n")
        names, _ = self.fixture.plan("--profile", "quick")
        self.assertEqual(names, ["sdd-structure", "governance-tests"], "quick não usa Docker")
        result = self.fixture.automate("run", "--profile", "quick", check=False)
        self.assertEqual(result.returncode, 0, result.stderr.decode(errors="replace")[-3000:])
        out = result.stdout.decode()
        self.assertIn("omitted - ruff toolbox executor (Docker) is outside this profile", out)
        self.assertNotRegex(out, r"(?m)^(passed|reused) \S+ ruff ")

    def test_python_paths_never_reach_tools_or_the_auditor_kit(self):
        catalog = self.fixture.root / "scripts/config/automation.json"
        original = json.loads(catalog.read_text())
        for bad in (["tools"], ["tools/auditor"], ["tools/auditor/x"], ["../sdd"]):
            with self.subTest(paths=bad):
                data = json.loads(json.dumps(original))
                data["selection"]["python_paths"] = bad
                catalog.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n")
                result = self.fixture.automate("plan", "--profile", "standard", check=False)
                self.assertNotEqual(result.returncode, 0)
                self.assertIn("Invalid selection/environment catalog", result.stderr.decode(errors="replace"))

    def test_complete_profile_is_the_complete_scope(self):
        complete, _ = self.fixture.plan("--profile", "complete")
        scope, _ = self.fixture.plan("--scope", "complete")
        self.assertEqual(complete, scope)
        self.assertIn("ox", complete)
        self.assertIn("history", complete)

    def test_invalid_combinations_are_rejected(self):
        for args in (("--profile", "quick", "--scope", "complete"),
                     ("--profile", "fast"),
                     ("--profile", "quick", "--profile", "standard"),
                     ("--profile", "complete", "--surface", "docs")):
            with self.subTest(args=args):
                self.assertEqual(self.fixture.automate("plan", *args, check=False).returncode, 2)
        results = self.fixture.root / "previous.json"
        results.write_text('{"results":[]}\n')
        self.assertEqual(self.fixture.automate("plan", "--profile", "complete", "--reuse-from", str(results),
                                               check=False).returncode, 2)


class ProfileIdentityAndReuseTests(unittest.TestCase):
    def setUp(self):
        self.fixture = ProfileFixture()
        self.addCleanup(self.fixture.cleanup)

    def identity(self):
        return self.fixture.shell("catalog_load; input_identity").strip()

    def test_identity_follows_uncommitted_bytes_anywhere_in_the_permitted_tree(self):
        first = self.identity()
        self.fixture.touch("sdd/untracked.md", "novo\n")
        second = self.identity()
        self.assertNotEqual(second, first, "não rastreado entra na identidade")
        self.fixture.touch("application/src/lib.rs", "pub fn y() {}\n")
        self.assertNotEqual(self.identity(), second, "dependência entre superfícies é incerta: tudo conta")
        third = self.identity()
        self.fixture.touch("tools/auditor/kit.md", "alterado\n")
        self.assertEqual(self.identity(), third, "kit fora das raízes de identidade")
        self.fixture.touch(".local/logs/x.log", "saída do runner\n")
        self.assertEqual(self.identity(), third, "saídas do próprio runner não contam")

    def reuse(self, previous, identity, check="sdd-structure", age=0):
        import time
        path = self.fixture.root / "previous.json"
        path.write_text(json.dumps(dict(previous, generated_epoch=int(time.time()) - age)))
        shutil.rmtree(self.fixture.root / "reused", ignore_errors=True)
        return self.fixture.shell(
            'catalog_load; REUSE_FROM=$1; declare -gA CHECK_IDENTITY=(["$4"]=$2); '
            'if reuse_result "$4" "$3"; then cat "$3/process.json"; else echo none; fi',
            str(path), identity, str(self.fixture.root / "reused"), check)

    def test_only_passed_results_with_identical_identity_are_reused(self):
        row = {"check": "sdd-structure", "state": "passed", "exit_code": 0, "inputs_sha256": "a" * 64,
               "duration_ms": 900}
        reused = json.loads(self.reuse({"results": [row]}, "a" * 64))
        self.assertEqual((reused["state"], reused["reused"], reused["original_duration_ms"]), ("passed", True, 900))
        shutil.rmtree(self.fixture.root / "reused")
        self.assertEqual(self.reuse({"results": [row]}, "b" * 64).strip(), "none")
        failed = dict(row, state="failed", exit_code=1)
        self.assertEqual(self.reuse({"results": [failed]}, "a" * 64).strip(), "none")
        self.assertEqual(self.reuse({"results": [row]}, "a" * 64, age=25 * 3600).strip(), "none",
                         "resultado mais velho que a idade máxima")
        for check in ("osv", "audit"):  # base de vulnerabilidades / toolbox envelhecem sozinhas
            with self.subTest(check=check):
                scanner = dict(row, check=check)
                self.assertEqual(self.reuse({"results": [scanner]}, "a" * 64, check=check).strip(), "none")

    def test_identity_covers_the_whole_runner(self):
        before = self.identity()
        self.fixture.touch("scripts/lib/backends.sh", "# adapter changed\n")
        self.assertNotEqual(self.identity(), before, "adaptadores e bibliotecas do runner contam")

    def test_reused_rows_are_never_reused_again(self):
        row = {"check": "sdd-structure", "state": "passed", "exit_code": 0, "inputs_sha256": "a" * 64,
               "reused": True}
        self.assertEqual(self.reuse({"results": [row]}, "a" * 64).strip(), "none", "idade não é renovada")

    def test_documented_recipe_variable_is_accepted_by_the_backend(self):
        out = S.run(["/bin/bash", "-c",
                     'source "$1/lib/common.sh"; source "$1/lib/registry.sh"; source "$1/lib/backends.sh"; '
                     'EXECUTOR=toolbox; export TOOLBOX_BIN=/bin/true; '
                     'if select_backend; then echo ok; else echo "refused: $BACKEND_REASON"; fi',
                     "_", str(self.fixture.root / "scripts")],
                    capture_output=True, env=S.environment(SHARED_TOOLBOX_BIN="/bin/true"))
        self.assertEqual(out.stdout.decode().strip(), "ok", out.stderr.decode())


class CompactRunTests(unittest.TestCase):
    def setUp(self):
        self.fixture = ProfileFixture()
        self.addCleanup(self.fixture.cleanup)

    def test_quick_run_prints_one_line_per_check_and_keeps_acceptance_false(self):
        self.fixture.touch("sdd/workflow.md")
        result = self.fixture.automate("run", "--profile", "quick", check=False)
        self.assertEqual(result.returncode, 0, result.stderr.decode(errors="replace")[-3000:])
        lines = result.stdout.decode().splitlines()
        checks = [line.split() for line in lines if line.split()[0] in {"passed", "reused", "failed", "error", "blocked"}]
        self.assertEqual([c[2] for c in checks], ["sdd-structure", "governance-tests"])
        for state, duration, _, reference in checks:
            self.assertEqual(state, "passed")
            self.assertRegex(duration, r"^\d+(\.\d)?s$")
            self.assertTrue(Path(reference).is_file(), reference)
        self.assertNotIn("stub ok", result.stdout.decode(), "bruto fica retido, não no resumo")
        summary = [line for line in lines if line.startswith("results ")]
        self.assertEqual(len(summary), 1)
        self.assertTrue(summary[0].endswith("product_acceptance=false"))
        published = Path(summary[0].split()[1])
        data = json.loads(published.read_text())
        self.assertEqual(data["profile"], "quick")
        self.assertFalse(data["product_acceptance"])
        self.assertTrue(all(len(r["inputs_sha256"]) == 64 for r in data["results"]))
        omitted = {row["check"]: row["reason"] for row in data["profile_omitted"]}
        self.assertIn("POL-11", omitted["ox"])

        # Second run reuses the unchanged identity and says so explicitly.
        second = self.fixture.automate("run", "--profile", "quick", "--reuse-from", str(published), check=False)
        self.assertEqual(second.returncode, 0, second.stderr.decode(errors="replace")[-3000:])
        states = [line.split()[0] for line in second.stdout.decode().splitlines()
                  if len(line.split()) == 4 and line.split()[0] != "results"]
        self.assertEqual(states, ["reused", "reused"])

    def test_failure_stays_explicit_in_compact_output(self):
        self.fixture.touch("sdd/tools/validate.py", "import sys\nsys.exit(1)\n")
        result = self.fixture.automate("run", "--profile", "quick", "--surface", "docs", check=False)
        self.assertEqual(result.returncode, 1, result.stderr.decode(errors="replace")[-3000:])
        first = result.stdout.decode().splitlines()[0].split()
        self.assertEqual((first[0], first[2]), ("failed", "sdd-structure"))


if __name__ == "__main__":
    unittest.main()
