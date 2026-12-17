"""Formato 2 do registro (sdd/workflow.md): Local e Completa, convergência, retenção e inventário.

Cada caso monta um repositório descartável com os templates reais; nenhum registro real é
alterado. O formato 1 continua coberto por test_sddtask.py e test_validate.py.
"""
from __future__ import annotations

import contextlib
import importlib
import io
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

TOOLS = Path(__file__).resolve().parents[1]
SDD = TOOLS.parent
sys.path.insert(0, str(TOOLS))
sys.dont_write_bytecode = True
sddtask = importlib.import_module("sddtask")
validate = importlib.import_module("validate")

AC1 = "- AC-01: arquivo gerado contém a linha esperada | método: `grep -c ok out.txt` | esperado: 1"
AC2 = "- AC-02: segundo arquivo preservado | método: comparar bytes | esperado: idênticos"


def quiet(fn, *args):
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
        return fn(*args)


class Repo:
    """Raiz mínima do SDD com os templates e a tabela de termos reais."""

    def __init__(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        (self.root / "sdd/templates").mkdir(parents=True)
        for name in ("tasks", "specs", "tools"):
            (self.root / "sdd" / name).mkdir()
        for name in ("constitution.md", "project.md", "workflow.md"):
            shutil.copyfile(SDD / name, self.root / "sdd" / name)
        for name in ("task.md", "task-local.md", "spec.md"):
            shutil.copyfile(SDD / "templates" / name, self.root / "sdd/templates" / name)
        self.pattern = validate.term_pattern(validate.forbidden_terms(self.root))

    def path(self, tid: str) -> Path:
        return self.root / "sdd/tasks" / f"{tid}.md"

    def write(self, tid: str, text: str) -> Path:
        path = self.path(tid)
        path.write_text(text, encoding="utf-8")
        return path

    def errors(self, tid: str) -> list[str]:
        return validate.task_errors(self.root, self.path(tid), self.pattern)

    def cleanup(self) -> None:
        self.tmp.cleanup()


def local_record(rows: str, *, state: str = "aberta", final: str = "<concluída | incompleta | bloqueada>",
                 rounds: str = "0", extra: str = "") -> str:
    return f"""# FIX-20261210 — Corrigir link

- Formato: 2
- Data de abertura: 2026-12-10
- Rota: Local — link quebrado em um documento
- Revisão atual: r1
- Rodadas de correção: {rounds}
- Execução/identidade: `.local/logs/2026-12-10/run--results.json.log`
- Estado: {state}
{extra}
## 1. Pedido e escopo

Pedido original (literal ou referência estável): "corrija o link"

Restrições: só o documento citado.

## 2. Critérios

{AC1}
- Regra de conclusão: AC-01…AC-01

## 3. Verificação e entrega

| AC | Referência e observado | Estado | Limites |
|---|---|---|---|
{rows}
- Pendências e retomada: nenhuma
- Estado final: {final}
"""


def full_record(evidence: str, *, state: str = "aberta", delivery: str = "", rounds: str = "0") -> str:
    return f"""# PLAN-20261210 — Ajuste coordenado

- Formato: 2
- Data de abertura: 2026-12-10
- Rota: Completa — dois consumidores
- Revisão atual: r1
- Rodadas de correção: {rounds}
- Spec(s): NOT APPLICABLE — fixture
- Estado: {state}

## 1. Pedido, escopo e critérios

Pedido original (literal): "ajuste os dois consumidores"

- NÃO alterar terceiros.

{AC1}
{AC2}
- Regra de conclusão: AC-01…AC-02

## 2. Especificação e plano

- REQ-01: saída gerada.
- REQ-02: preservação.
- AC-01 → REQ-01
- AC-02 → REQ-02

| Decisão | REQ | Escolha | Alternativa descartada e motivo |
|---|---|---|---|
| D-01 | REQ-01, REQ-02 | gerar e preservar | reescrever: perde bytes |

| Item | D | Arquivos | Teste | Pronto quando |
|---|---|---|---|---|
| T-01 | D-01 | `out.txt` | AC-01, AC-02 | testes passam |

## 3. Implementação

Arquivo gerado.

## 4. Verificação

{evidence}

## 5. Entrega

{delivery}
"""


class LocalFormat2Tests(unittest.TestCase):
    def setUp(self) -> None:
        self.repo = Repo()
        self.addCleanup(self.repo.cleanup)

    def test_new_local_uses_its_own_template_without_hash_tables(self) -> None:
        code = quiet(sddtask.main, ["new", "--root", str(self.repo.root), "--task", "FIX-20261210",
                                    "--route", "Local", "--title", "Corrigir link"])
        self.assertEqual(code, 0)
        task = sddtask.parse(self.repo.path("FIX-20261210"))
        self.assertEqual((task.format, task.route), (2, "Local"))
        text = self.repo.path("FIX-20261210").read_text()
        self.assertNotIn("SHA-256", text, "Local não exige tabela manual de hashes")
        self.assertNotIn("NOT APPLICABLE — rota Local", text, "sem seções criadas só para dispensa")
        self.assertNotIn("SKILL.md", text, "Local não exige tabela de skills")

    def test_local_with_deterministic_oracle_concludes_without_hashes(self) -> None:
        rows = "| AC-01 | `results.json` exit 0; grep devolveu 1 | APPROVED | só o documento citado |"
        self.repo.write("FIX-20261210", local_record(rows, state="concluída", final="concluída"))
        self.assertEqual(self.repo.errors("FIX-20261210"), [])

    def test_local_conclusion_requires_every_criterion_and_state(self) -> None:
        rows = "| AC-01 | — | UNVERIFIED | sem execução |"
        self.repo.write("FIX-20261210", local_record(rows, state="concluída", final="concluída"))
        self.assertTrue(any("AC-01 em 'UNVERIFIED'" in e for e in self.repo.errors("FIX-20261210")))
        self.repo.write("FIX-20261210", local_record("| AC-01 | ok | PRONTO | — |"))
        self.assertTrue(any("fora dos cinco estados" in e for e in self.repo.errors("FIX-20261210")))
        self.repo.write("FIX-20261210", local_record("| AC-01 |  | APPROVED | — |"))
        self.assertTrue(any("sem referência" in e for e in self.repo.errors("FIX-20261210")))

    def test_require_all_counts_local_observations(self) -> None:
        self.repo.write("FIX-20261210", local_record(""))
        args = ["evidence", "--root", str(self.repo.root), "--task", "FIX-20261210", "--check", "--require-all"]
        self.assertEqual(quiet(sddtask.main, args), 1, "AC sem observação")
        self.repo.write("FIX-20261210", local_record("| AC-01 | exit 0 | APPROVED | — |"))
        self.assertEqual(quiet(sddtask.main, args), 0)


class NoRecordTests(unittest.TestCase):
    def test_trivial_local_without_record_has_nothing_to_validate(self) -> None:
        repo = Repo()
        self.addCleanup(repo.cleanup)
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = validate.main(["--root", str(repo.root)])
        self.assertEqual(code, 0)
        self.assertIn("0 task(s)", out.getvalue())

    def test_transition_template_creates_a_format_1_record(self) -> None:
        repo = Repo()
        self.addCleanup(repo.cleanup)
        legacy = repo.root / "sdd/legacy-task.md"
        shutil.copyfile(TOOLS / "tests/fixtures/task-format1.md", legacy)
        args = ["new", "--root", str(repo.root), "--task", "OLD-20261210", "--route", "Completa", "--title", "x"]
        self.assertEqual(quiet(sddtask.main, args + ["--template", "sdd/legacy-task.md"]), 0)
        self.assertEqual(sddtask.parse(repo.path("OLD-20261210")).format, 1)
        for bad in ("../outside.md", "tools/auditor/t.md", "sdd/missing.md", "AGENTS.md"):
            with self.subTest(template=bad):
                args = ["new", "--root", str(repo.root), "--task", "BAD-20261210", "--route", "Local",
                        "--title", "x", "--template", bad]
                self.assertEqual(quiet(sddtask.main, args), 2)
        self.assertFalse(repo.path("BAD-20261210").exists())


class ConvergenceTests(unittest.TestCase):
    def setUp(self) -> None:
        self.repo = Repo()
        self.addCleanup(self.repo.cleanup)

    def test_round_limit_per_route_needs_user_decision(self) -> None:
        rows = "| AC-01 | exit 0 | APPROVED | — |"
        self.repo.write("FIX-20261210", local_record(rows, rounds="2"))
        self.assertEqual(self.repo.errors("FIX-20261210"), [], "limite da Local é 2")
        self.repo.write("FIX-20261210", local_record(rows, rounds="3"))
        self.assertTrue(any("acima do limite 2" in e for e in self.repo.errors("FIX-20261210")))
        self.repo.write("FIX-20261210", local_record(
            rows, rounds="3", extra="- Continuação autorizada: até 3 rodadas — usuário em 2026-12-10\n"))
        self.assertEqual(self.repo.errors("FIX-20261210"), [])
        self.repo.write("FIX-20261210", local_record(
            rows, rounds="99", extra="- Continuação autorizada: até 3 rodadas — usuário em 2026-12-10\n"))
        self.assertTrue(any("acima do limite 3" in e for e in self.repo.errors("FIX-20261210")),
                        "uma continuação não libera rodadas ilimitadas")
        for extra in ("- Continuação autorizada: até 5 rodadas — <decisão do usuário>\n",
                      "<!--\n- Continuação autorizada: até 5 rodadas — usuário\n-->\n",
                      "```\n- Continuação autorizada: até 5 rodadas — usuário\n```\n",
                      "- Continuação autorizada: usuário sem teto\n"):
            with self.subTest(extra=extra):
                self.repo.write("FIX-20261210", local_record(rows, rounds="3", extra=extra))
                self.assertTrue(any("acima do limite 2" in e for e in self.repo.errors("FIX-20261210")))

    def test_completa_limit_is_three_and_metadata_is_required(self) -> None:
        self.repo.write("PLAN-20261210", full_record("", rounds="3"))
        self.assertFalse(any("Rodadas" in e for e in self.repo.errors("PLAN-20261210")))
        self.repo.write("PLAN-20261210", full_record("", rounds="4"))
        self.assertTrue(any("acima do limite 3" in e for e in self.repo.errors("PLAN-20261210")))
        self.repo.write("PLAN-20261210", full_record("").replace("- Rodadas de correção: 0\n", ""))
        self.assertTrue(any("'Rodadas de correção' ausente" in e for e in self.repo.errors("PLAN-20261210")))


class CompletaFormat2Tests(unittest.TestCase):
    def setUp(self) -> None:
        self.repo = Repo()
        self.addCleanup(self.repo.cleanup)
        (self.repo.root / "out.txt").write_text("ok\n")
        (self.repo.root / "keep.txt").write_text("preservado\n")
        (self.repo.root / "oracle.sh").write_text("grep -c ok out.txt\n")

    def evidence(self, local_path: str | None = None) -> str:
        source = f"`{local_path}`" if local_path else "`out.txt`"
        return ("| Input | Caminho ou saída | Papel | SHA-256 |\n|---|---|---|---|\n"
                f"| I-01 | {source} | material | — |\n"
                "| I-02 | `keep.txt` | material | — |\n"
                "| I-03 | `oracle.sh` | oráculo | — |\n\n"
                "| AC | Critério (SHA-256) | Método executado | Inputs | Resultado observado | Estado |\n"
                "|---|---|---|---|---|---|\n"
                "| AC-01 | — | grep | I-01, I-03 | 1 | APPROVED |\n"
                "| AC-02 | — | cmp | I-02, I-03 | idênticos | APPROVED |\n")

    def write_and_hash(self, text: str) -> None:
        self.repo.write("PLAN-20261210", text)
        quiet(sddtask.main, ["evidence", "--root", str(self.repo.root), "--task", "PLAN-20261210", "--write"])

    def test_matrix_and_hashed_evidence_validate(self) -> None:
        self.write_and_hash(full_record(self.evidence()))
        self.assertEqual(self.repo.errors("PLAN-20261210"), [])
        task = sddtask.parse(self.repo.path("PLAN-20261210"))
        self.assertEqual(validate.coherence_matrix(task),
                         [("REQ-01", ["D-01"], ["T-01"], ["AC-01"]), ("REQ-02", ["D-01"], ["T-01"], ["AC-02"])])

    def test_missing_plan_link_breaks_the_matrix(self) -> None:
        text = full_record(self.evidence()).replace("- AC-02 → REQ-02\n", "")
        self.write_and_hash(text)
        errors = self.repo.errors("PLAN-20261210")
        self.assertIn("plano: AC-02 sem REQ ('- AC-02 → REQ-n')", errors)
        self.assertIn("plano: REQ-02 sem AC", errors)

    def test_changed_uncommitted_input_reopens_only_the_dependent_criterion(self) -> None:
        self.write_and_hash(full_record(self.evidence()))
        (self.repo.root / "out.txt").write_text("ok\nmudou\n")  # alteração não commitada
        task = sddtask.parse(self.repo.path("PLAN-20261210"))
        status = {(r["kind"], r["id"]): r["status"] for r in sddtask.freshness(task, self.repo.root)}
        self.assertEqual(status[("input", "I-01")], "stale")
        self.assertEqual(status[("input", "I-02")], "fresh")
        errors = self.repo.errors("PLAN-20261210")
        self.assertTrue(any(e.startswith("verificação: AC-01 APPROVED com input I-01 stale") for e in errors))
        self.assertFalse(any("AC-02" in e for e in errors), "AC sem dependência do input continua válido")

    def test_retained_raw_is_accepted_and_its_absence_never_approves(self) -> None:
        raw = self.repo.root / ".local/evidence/PLAN-20261210/out.log"
        raw.parent.mkdir(parents=True)
        raw.write_text("ok\n")
        self.write_and_hash(full_record(self.evidence(".local/evidence/PLAN-20261210/out.log")))
        self.assertEqual(self.repo.errors("PLAN-20261210"), [])
        raw.unlink()
        task = sddtask.parse(self.repo.path("PLAN-20261210"))
        status = {(r["kind"], r["id"]): r["status"] for r in sddtask.freshness(task, self.repo.root)}
        self.assertEqual(status[("input", "I-01")], "unavailable")
        self.assertIn("verificação: AC-01 APPROVED com input I-01 unavailable", self.repo.errors("PLAN-20261210"))
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            sddtask.main(["evidence", "--root", str(self.repo.root), "--task", "PLAN-20261210", "--check"])
        self.assertIn("unavailable", out.getvalue())

    def test_auditor_kit_inputs_are_never_read(self) -> None:
        for cell in ("`tools/auditor/README.md`", "`sdd/../tools/auditor/x.md`", "`tools/%61uditor/x.md`",
                     "[kit](../../tools/auditor/README.md)"):
            with self.subTest(cell=cell):
                self.assertTrue(sddtask.prohibited(cell, self.repo.root / "sdd/tasks", self.repo.root))
        self.assertFalse(sddtask.prohibited("`tools/governance/x.py`", self.repo.root / "sdd/tasks", self.repo.root))
        text = full_record(self.evidence()).replace("| I-02 | `keep.txt` |", "| I-02 | `tools/auditor/README.md` |")
        self.repo.write("PLAN-20261210", text)
        from unittest import mock
        touched: list[str] = []
        def guard(name):
            real = getattr(Path, name)
            def wrapper(path, *args, **kwargs):
                if "auditor" in str(path):
                    touched.append(f"{name}:{path}")
                return real(path, *args, **kwargs)
            return wrapper
        with mock.patch.object(Path, "read_bytes", guard("read_bytes")), \
                mock.patch.object(Path, "resolve", guard("resolve")), \
                mock.patch.object(Path, "is_file", guard("is_file")):
            task = sddtask.parse(self.repo.path("PLAN-20261210"))
            rows = sddtask.freshness(task, self.repo.root)
            errors = self.repo.errors("PLAN-20261210")
        self.assertEqual(touched, [], "nenhum acesso ao caminho vedado")
        self.assertEqual({r["id"]: r["status"] for r in rows if r["kind"] == "input"}["I-02"], "prohibited")
        self.assertIn("verificação: AC-02 APPROVED com input I-02 sob tools/auditor (vedado, POL-11)",
                      errors)

    def test_other_local_paths_stay_rejected(self) -> None:
        other = self.repo.root / ".local/logs/out.log"
        other.parent.mkdir(parents=True)
        other.write_text("ok\n")
        self.write_and_hash(full_record(self.evidence(".local/logs/out.log")))
        self.assertTrue(any("fora do Git" in e for e in self.repo.errors("PLAN-20261210")))

    def test_delivery_fields_and_pending_audit(self) -> None:
        delivery = ("- Estado final: concluída\n- Checks executados: unittest exit 0\n"
                    "- Auditoria: pendente com o mantenedor\n- Documentação: sem impacto: fixture\n"
                    "- Pendências e retomada: auditoria externa\n")
        self.write_and_hash(full_record(self.evidence(), state="concluída", delivery=delivery))
        self.assertEqual(self.close(), 0)
        self.assertEqual(self.repo.errors("PLAN-20261210"), [])
        self.write_and_hash(full_record(self.evidence(), state="concluída",
                                        delivery=delivery.replace("- Auditoria: pendente com o mantenedor\n", "")))
        self.assertIn("entrega: campo 'Auditoria' ausente ou vazio", self.repo.errors("PLAN-20261210"))

    def test_pending_audit_pins_retained_raw(self) -> None:
        delivery = ("- Estado final: incompleta\n- Checks executados: unittest exit 0\n"
                    "- Auditoria: pendente com o mantenedor\n- Documentação: sem impacto: fixture\n"
                    "- Pendências e retomada: auditoria externa\n")
        self.write_and_hash(full_record(self.evidence(), state="incompleta", delivery=delivery))
        self.assertEqual(self.repo.errors("PLAN-20261210"), [], "sem bruto retido nada a fixar")
        retained = self.repo.root / ".local/evidence/PLAN-20261210"
        retained.mkdir(parents=True)
        (retained / "raw.log").write_text("x\n")
        self.assertIn("entrega: auditoria pendente com bruto em .local/evidence/PLAN-20261210/ sem '.pin'",
                      self.repo.errors("PLAN-20261210"))
        (retained / ".pin").write_text("auditoria pendente\n")
        self.assertEqual(self.repo.errors("PLAN-20261210"), [])

    def test_unavailable_raw_blocks_require_all_while_open(self) -> None:
        raw = self.repo.root / ".local/evidence/PLAN-20261210/out.log"
        raw.parent.mkdir(parents=True)
        raw.write_text("ok\n")
        self.write_and_hash(full_record(self.evidence(".local/evidence/PLAN-20261210/out.log")))
        raw.unlink()
        args = ["evidence", "--root", str(self.repo.root), "--task", "PLAN-20261210", "--check", "--require-all"]
        self.assertEqual(quiet(sddtask.main, args), 1, "bruto podado não sustenta task aberta")

    def close(self) -> int:
        args = ["evidence", "--root", str(self.repo.root), "--task", "PLAN-20261210", "--close"]
        return quiet(sddtask.main, args)

    def test_closure_requires_a_seal_written_only_with_complete_evidence(self) -> None:
        delivery = ("- Estado final: concluída\n- Checks executados: unittest exit 0\n"
                    "- Auditoria: não exigida — fixture\n- Documentação: sem impacto: fixture\n"
                    "- Pendências e retomada: nenhuma\n")
        self.write_and_hash(full_record(self.evidence(), state="concluída", delivery=delivery))
        self.assertTrue(any("sem 'Evidência conferida no fechamento:'" in e for e in self.repo.errors("PLAN-20261210")))
        (self.repo.root / "keep.txt").write_text("alterado antes do fechamento\n")
        self.assertEqual(self.close(), 1, "input alterado antes do fechamento recusa o selo")
        self.assertIsNone(sddtask.recorded_seal(sddtask.parse(self.repo.path("PLAN-20261210"))))
        (self.repo.root / "keep.txt").write_text("preservado\n")
        self.assertEqual(self.close(), 0)
        self.assertEqual(self.repo.errors("PLAN-20261210"), [])
        # Retenção legítima após aceite válido: bruto descartável podado é retomada, não falha.
        (self.repo.root / "out.txt").unlink()
        self.assertEqual(self.repo.errors("PLAN-20261210"), [])
        # Evidência registrada alterada depois do selo invalida o fechamento.
        path = self.repo.path("PLAN-20261210")
        path.write_text(path.read_text().replace("| idênticos | APPROVED |", "| idênticos | NOT APPLICABLE |"))
        self.assertTrue(any("selo não corresponde" in e for e in self.repo.errors("PLAN-20261210")))

    def test_missing_raw_before_closure_blocks_the_seal(self) -> None:
        raw = self.repo.root / ".local/evidence/PLAN-20261210/out.log"
        raw.parent.mkdir(parents=True)
        raw.write_text("ok\n")
        self.write_and_hash(full_record(self.evidence(".local/evidence/PLAN-20261210/out.log")))
        raw.unlink()
        self.assertEqual(self.close(), 1, "bruto indisponível antes do fechamento impede a conclusão")
        path = self.repo.path("PLAN-20261210")
        path.write_text(path.read_text().replace("- Estado: aberta", "- Estado: concluída") +
                        "\n- Evidência conferida no fechamento: `" + "0" * 64 + "`\n")
        errors = self.repo.errors("PLAN-20261210")
        self.assertTrue(any("selo não corresponde" in e for e in errors))
        self.assertTrue(any("I-01 unavailable" in e for e in errors), "sem selo válido não há tolerância")

    def test_absent_or_invalid_evidence_before_closure_blocks_the_seal(self) -> None:
        # AC-16 nomeia quatro condições; alterada e indisponível estão nos testes vizinhos.
        self.write_and_hash(full_record(self.evidence()))
        path = self.repo.path("PLAN-20261210")
        (self.repo.root / "keep.txt").unlink()
        self.assertEqual(self.close(), 1, "input ausente antes do fechamento recusa o selo")
        (self.repo.root / "keep.txt").write_text("preservado\n")
        recorded = sddtask.recorded_inputs(sddtask.parse(path))[0]["I-02"]["sha256"]
        path.write_text(path.read_text().replace(recorded, recorded[:12]))
        self.assertEqual(self.close(), 1, "hash inválido antes do fechamento recusa o selo")
        self.assertIsNone(sddtask.recorded_seal(sddtask.parse(path)))

    def test_dependent_resumption_pins_retained_raw(self) -> None:
        self.write_and_hash(full_record(self.evidence(), state="incompleta"))
        retained = self.repo.root / ".local/evidence/PLAN-20261210"
        retained.mkdir(parents=True)
        (retained / "raw.log").write_text("x\n")
        self.assertTrue(any("sem '.pin'" in e for e in self.repo.errors("PLAN-20261210")))
        (retained / ".pin").write_text("retomada dependente\n")
        self.assertFalse(any("sem '.pin'" in e for e in self.repo.errors("PLAN-20261210")))

    def test_conclusion_rule_must_cover_every_criterion(self) -> None:
        text = full_record(self.evidence())
        self.write_and_hash(text.replace("- Regra de conclusão: AC-01…AC-02", "- Regra de conclusão: AC-01…AC-01"))
        self.assertIn("critérios: regra de conclusão omite AC-02", self.repo.errors("PLAN-20261210"))
        self.write_and_hash(text)
        self.assertFalse(any("regra de conclusão" in e for e in self.repo.errors("PLAN-20261210")))

    def test_evidence_budget_needs_a_reason(self) -> None:
        self.write_and_hash(full_record(self.evidence()))
        big = self.repo.root / "sdd/tasks/PLAN-20261210/big.bin"
        big.parent.mkdir()
        big.write_bytes(b"\0" * (validate.EVIDENCE_BUDGET + 1))
        self.assertTrue(any("acima de" in e for e in self.repo.errors("PLAN-20261210")))
        path = self.repo.path("PLAN-20261210")
        path.write_text(path.read_text() + "\nExceção de evidência: baseline irreproduzível do F0\n")
        self.assertFalse(any("acima de" in e for e in self.repo.errors("PLAN-20261210")))


def format1_record(tid: str, opened: str, rule: str, revision: str = "") -> str:
    """Registro mínimo do formato 1 só para a regra de conclusão (outras falhas são ignoradas)."""
    return (f"# {tid} — x\n\n- Data de abertura: {opened}\n- Rota: Local\n- Revisão atual: r1\n"
            f"- Estado: aberta\n\n## 1. Prompt\n\n### 4 - Critérios de Aceitação\n\n{AC1}\n{AC2}\n\n"
            f"### 5 - Entrega\n\n{rule}\n\n## 9. Fechamento\n\n- Estado final: aberta\n{revision}")


class ConclusionRuleTests(unittest.TestCase):
    """M1: uma linha canônica `Regra de conclusão: AC-NN…AC-NN` por camada, vigente a mais recente."""

    def setUp(self) -> None:
        self.repo = Repo()
        self.addCleanup(self.repo.cleanup)

    def rule_errors(self, tid: str, text: str) -> list[str]:
        self.repo.write(tid, text)
        return [e for e in self.repo.errors(tid) if "regra de conclusão" in e.lower()]

    def local(self, rule: str, extra_ac: bool = False) -> str:
        text = local_record("")
        if extra_ac:
            text = text.replace(f"{AC1}\n", f"{AC1}\n{AC2}\n")
        return text.replace("- Regra de conclusão: AC-01…AC-01\n", rule)

    def test_canonical_rule_covering_every_criterion_passes(self) -> None:
        self.assertEqual(self.rule_errors("FIX-20261210", self.local("- Regra de conclusão: AC-01…AC-01\n")), [])
        self.assertEqual(self.rule_errors("FIX-20261210", self.local(
            "Regra de conclusão (vigente): concluída quando AC-01…AC-02 estiverem APPROVED\n", extra_ac=True)), [])

    def test_absent_duplicated_ambiguous_unrecognized_or_incomplete_rule_fails(self) -> None:
        cases = [
            ("ausente", "", False),
            ("duplicada", "- Regra de conclusão: AC-01…AC-01\n- Regra de conclusão: AC-01…AC-01\n", False),
            ("formato não reconhecido", "- Regra de conclusão: AC-01..AC-02\n", True),
            ("formato não reconhecido", "- Regra de conclusão: AC-01 a AC-02\n", True),
            ("formato não reconhecido", "- Regra de conclusão: todos os ACs obrigatórios\n", True),
            ("formato não reconhecido", "- Regra de conclusão: AC-01…AC-n\n", False),
            ("formato não reconhecido", "- Regra de conclusão: AC-02…AC-01\n", True),
            ("ambígua", "- Regra de conclusão: AC-01…AC-01 e AC-02\n", True),
            ("ambígua", "- Regra de conclusão: AC-01…AC-01, AC-02…AC-02\n", True),
            ("omite AC-02", "- Regra de conclusão: AC-01…AC-01\n", True),
            ("cita AC inexistente", "- Regra de conclusão: AC-01…AC-03\n", True),
        ]
        for expected, rule, extra_ac in cases:
            with self.subTest(rule=rule):
                errors = self.rule_errors("FIX-20261210", self.local(rule, extra_ac))
                self.assertEqual(len(errors), 1, errors)
                self.assertIn(expected, errors[0])

    def test_prose_mentioning_the_rule_neither_counts_nor_masks(self) -> None:
        incomplete = self.local("- Regra de conclusão: AC-01…AC-01\n", extra_ac=True)
        masked = incomplete.replace("- Pendências e retomada: nenhuma",
                                    "- Pendências e retomada: a regra de conclusão será revista (AC-01…AC-02)")
        self.assertIn("omite AC-02", " ".join(self.rule_errors("FIX-20261210", masked)))

    def test_latest_revision_rule_prevails_and_must_cover_new_criteria(self) -> None:
        base = format1_record("FIX-20261211", "2026-12-11", "- Regra de conclusão: AC-01…AC-02")
        ac3 = "- AC-03: terceiro | método: `true` | esperado: exit 0"
        added = f"\n## Revisão r2 — 2026-12-11\n\n### 1. Prompt\n\n{ac3}\n"
        self.assertIn("omite AC-03", " ".join(self.rule_errors("FIX-20261211", base + added)))
        ruled = added + "\nRegra de conclusão (vigente): AC-01…AC-03\n"
        self.assertEqual(self.rule_errors("FIX-20261211", base + ruled), [])
        twice = ruled + "- Regra de conclusão: AC-01…AC-03\n"
        self.assertIn("duplicada", " ".join(self.rule_errors("FIX-20261211", base + twice)))

    def test_historical_format1_records_are_not_reinterpreted(self) -> None:
        rule = "- Regra de conclusão: AC-01 e AC-02 APPROVED."
        self.assertEqual(self.rule_errors("FIX-20261130", format1_record("FIX-20261130", "2026-11-30", rule)), [])
        current = self.rule_errors("FIX-20261211", format1_record("FIX-20261211", "2026-12-11", rule))
        self.assertIn("formato não reconhecido", " ".join(current), "registro sob as regras atuais é conferido")


class InventoryTests(unittest.TestCase):
    """`inventory`: classificação conservadora só sobre `sdd/tasks`, com listas de estado Git
    fornecidas pelo operador (o módulo não executa processos)."""

    def setUp(self) -> None:
        self.repo = Repo()
        self.addCleanup(self.repo.cleanup)
        root = self.repo.root
        base = root / "sdd/tasks/OLD-20261201"
        base.mkdir()
        (base / "cited.log").write_text("citado\n")
        (base / "raw.json").write_text("{}\n")
        (base / "replay.py").write_text("print(1)\n")
        (base / "manifest.json").write_text('{"files": ["sdd/tasks/OLD-20261201/listed.bin"]}\n')
        (base / "listed.bin").write_bytes(b"\1")
        (base / "new.log").write_text("novo\n")
        self.repo.write("OLD-20261201", "# OLD-20261201 — x\n\n## 8. Validação\n\n"
                        "| Input | Caminho ou saída | Papel | SHA-256 |\n|---|---|---|---|\n"
                        "| I-01 | `sdd/tasks/OLD-20261201/manifest.json` | material | — |\n"
                        "| I-02 | `tools/auditor/README.md` | material | — |\n\n"
                        "Ver [log](OLD-20261201/cited.log). Kit: `tools/auditor/README.md`.\n")
        tracked = [p for p in ("OLD-20261201.md", "OLD-20261201/cited.log", "OLD-20261201/raw.json",
                               "OLD-20261201/replay.py", "OLD-20261201/manifest.json", "OLD-20261201/listed.bin")]
        self.lists = {"tracked": ["sdd/tasks/" + p for p in tracked],
                      "untracked": ["sdd/tasks/OLD-20261201/new.log"],
                      "modified": ["sdd/tasks/OLD-20261201/cited.log"]}

    def classify(self, *audited: str, lists: dict | None = None) -> tuple[int, dict[str, dict]]:
        args = ["inventory", "--root", str(self.repo.root)] + [a for t in audited for a in ("--audited", t)]
        for name, paths in (lists or self.lists).items():
            target = self.repo.root / f"{name}.lst"
            target.write_bytes(b"".join(p.encode() + b"\0" for p in paths))
            args += [f"--{name}", str(target)]
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(io.StringIO()):
            code = sddtask.main(args)
        files = {f["path"]: f for f in json.loads(out.getvalue())["files"]} if code == 0 else {}
        return code, files

    def test_unconfirmed_audit_keeps_everything(self) -> None:
        code, files = self.classify()
        self.assertEqual(code, 0)
        self.assertTrue(all(f["kept"] for f in files.values()))
        self.assertIn("auditoria-nao-confirmada", files["sdd/tasks/OLD-20261201/raw.json"]["reasons"])

    def test_confirmed_audit_frees_only_unreferenced_clean_files(self) -> None:
        code, files = self.classify("OLD-20261201")
        self.assertEqual(code, 0)
        kept = {p: f["reasons"] for p, f in files.items() if f["kept"]}
        freed = sorted(p for p, f in files.items() if not f["kept"])
        self.assertEqual(freed, ["sdd/tasks/OLD-20261201/raw.json"])
        self.assertIn("input", kept["sdd/tasks/OLD-20261201/manifest.json"])
        self.assertIn("citado", kept["sdd/tasks/OLD-20261201/listed.bin"], "fecho transitivo pelo manifesto")
        self.assertIn("script", kept["sdd/tasks/OLD-20261201/replay.py"])
        self.assertIn("nao-rastreado", kept["sdd/tasks/OLD-20261201/new.log"])
        self.assertIn("alterado", kept["sdd/tasks/OLD-20261201/cited.log"])
        self.assertFalse(any("auditor" in p for p in files), "citação ao kit nunca vira caminho do escopo")

    def test_lists_outside_sdd_tasks_are_refused(self) -> None:
        for bad in ("tools/auditor/README.md", "sdd/tasks/../../tools/auditor/x", "sdd/project.md"):
            with self.subTest(entry=bad):
                lists = dict(self.lists, untracked=[bad])
                code, _ = self.classify(lists=lists)
                self.assertEqual(code, 2)

    def test_reference_base_outside_root_fails_closed(self) -> None:
        root = self.repo.root
        scope = {"sdd/tasks/OLD-20261201/cited.log"}
        inside = sddtask.references("[log](cited.log)", root / "sdd/tasks/OLD-20261201", root, scope, None)
        self.assertEqual(inside, scope)
        with self.assertRaises(ValueError, msg="base fora da raiz não pode omitir citações em silêncio"):
            sddtask.references("[log](cited.log)", root.parent, root, scope, None)

if __name__ == "__main__":
    unittest.main()
