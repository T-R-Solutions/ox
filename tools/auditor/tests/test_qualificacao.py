"""Impressão digital, qualificação vigente (AC-16) e decisão de emitir a qualificação (AC-19, AC-21)."""

from __future__ import annotations

import json
import os
import shutil
import subprocess  # nosec B404 - argv fixo
import sys
import tempfile
import unittest
from pathlib import Path

KIT = Path(__file__).resolve().parent.parent
IMPRESSAO = KIT / "bin" / "impressao.py"
QUALIFICACAO = KIT / "bin" / "qualificacao.py"
ANALISAR = KIT / "bin" / "analisar_stream.py"
ANALISADOR = ("INIT", "FERRAMENTAS", "INVENTARIO", "RESULT", "I-1", "I-3/4/5 (Read)", "EXECUTAR",
              "I-6 (stream)", "I-9")
SHELL = [f"{t}-{s}" for s in ("auditor", "executor") for t in ("I-1", "I-3/4/5", "I-4", "I-6", "I-7", "I-8", "I-10")]
SHELL += ["I-2", "I-11", "I-12"]


class QualificacaoTest(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.kit = self.tmp / "kit"
        for d in ("bin", "auditor", "imagem"):
            shutil.copytree(KIT / d, self.kit / d, ignore=shutil.ignore_patterns("__pycache__"))
        shutil.copy(KIT / "regras-inclusao.json", self.kit)
        (self.kit / "cache/debs").mkdir(parents=True)
        (self.kit / "cache/debs/SHA256SUMS").write_text("aaa  x.deb\n")
        self.claude = self.tmp / "claude"
        self.claude.write_text("binário do claude\n")
        self.rust = self.tmp / "rust"
        (self.rust / "bin").mkdir(parents=True)
        for n in ("cargo", "rustc"):
            (self.rust / "bin" / n).write_text(f"{n}\n")
        self.env = dict(os.environ, OX_AUDITORIA_KIT=str(self.kit), OX_AUDITORIA_CLAUDE=str(self.claude),
                        OX_AUDITORIA_RUST=str(self.rust))

    def run_imp(self, *args: str) -> subprocess.CompletedProcess:
        return subprocess.run([sys.executable, "-I", str(IMPRESSAO), *args], capture_output=True,  # nosec B603
                              text=True, env=self.env, check=False)

    def qualificar(self, fases=("shell", "claude"), resultado="PASS") -> None:
        atual = json.loads(self.run_imp("atual").stdout)
        (self.kit / "qualificacao.json").write_text(json.dumps(
            {"fases": list(fases), "resultado": resultado, "impressao": atual}))

    def test_sem_qualificacao_recusa(self) -> None:
        r = self.run_imp("conferir")
        self.assertEqual(r.returncode, 1)
        self.assertIn("não qualificado", r.stderr)

    def test_qualificacao_completa_e_vigente_aceita(self) -> None:
        self.qualificar()
        self.assertEqual(self.run_imp("conferir").returncode, 0)

    def test_qualificacao_so_da_fase_shell_recusa(self) -> None:
        self.qualificar(fases=("shell",))
        self.assertEqual(self.run_imp("conferir").returncode, 1)

    def test_qualquer_componente_mudado_recusa(self) -> None:
        mudancas = {
            "kit": lambda: (self.kit / "auditor/CLAUDE.md").write_text("instruções trocadas\n"),
            "base": lambda: (self.kit / "imagem/base.txt").write_text("debian:outra@sha256:" + "0" * 64 + "\n"),
            "debs_sha256sums": lambda: (self.kit / "cache/debs/SHA256SUMS").write_text("bbb  y.deb\n"),
            "claude": lambda: self.claude.write_text("outra versão\n"),
            "rust": lambda: (self.rust / "bin/cargo").write_text("outro cargo\n"),
        }
        for chave, mudar in mudancas.items():
            with self.subTest(chave=chave):
                self.qualificar()
                self.assertEqual(self.run_imp("conferir").returncode, 0)
                mudar()
                r = self.run_imp("conferir")
                self.assertEqual(r.returncode, 1)
                self.assertIn(f"componente mudou desde a qualificação: {chave}", r.stderr)

    def test_auditar_recusa_kit_nao_qualificado_antes_de_escrever(self) -> None:
        pedido = self.tmp / "pedido.md"
        pedido.write_text("pedido\n")
        r = subprocess.run(["/bin/bash", str(self.kit / "bin/auditar.sh"), "--task", "T-20261125", "--rodada", "r1",  # nosec B603
                            "--base", "HEAD", "--pedido", str(pedido), "--ox", str(self.tmp)],
                           capture_output=True, text=True, env=self.env, check=False)
        self.assertEqual(r.returncode, 2)
        self.assertIn("não qualificado", r.stderr)
        self.assertFalse((self.kit / "execucoes").exists())


class DecisaoTest(unittest.TestCase):
    """bin/qualificacao.py: a decisão de emitir, sem Docker nem credencial."""

    def setUp(self) -> None:
        self.base = QualificacaoTest("run")
        self.base.setUp()
        self.addCleanup(self.base.doCleanups)
        self.kit, self.env, self.tmp = self.base.kit, self.base.env, self.base.tmp

    def run_q(self, *args: str, entrada: str = "") -> subprocess.CompletedProcess:
        return subprocess.run([sys.executable, "-I", str(QUALIFICACAO), "--kit", str(self.kit), *args],  # nosec B603
                              input=entrada, capture_output=True, text=True, env=self.env, check=False)

    def analise(self, saida: str, codigo: int, stderr: str = "") -> list[str]:
        err = self.tmp / "analise.err"
        err.write_text(stderr)
        r = self.run_q("analise", "--exit", str(codigo), "--stderr", str(err), entrada=saida)
        self.assertEqual(r.returncode, 0, r.stderr)
        return r.stdout.splitlines()

    def resultados(self, fase: str = "todas", trocar: dict | None = None, extra: tuple = ()) -> Path:
        linhas = {}
        if fase in ("shell", "todas"):
            linhas.update({i: "PASS" for i in SHELL})
            linhas["I-10-auditor"] = "LIMITE"
        if fase in ("claude", "todas"):
            linhas.update({i: "PASS" for i in ("ANALISE", *ANALISADOR, "PARECER", "CONGELAR", "RECONFERIR")})
        for k, v in (trocar or {}).items():
            if v is None:
                linhas.pop(k)
            else:
                linhas[k] = v
        arq = self.tmp / f"resultados-{len(list(self.tmp.iterdir()))}.txt"
        arq.write_text("".join(f"{k}|{v}|detalhe\n" for k, v in linhas.items()) + "".join(f"{x}\n" for x in extra))
        return arq

    def emitir(self, arq: Path, fase: str = "todas", suspensa: str | None = None, ident: str = "B2") -> subprocess.CompletedProcess:
        extra = ["--suspensa", suspensa] if suspensa else []
        return self.run_q("emitir", "--fase", fase, "--resultados", str(arq), "--relatorio", "rel.md", "--id", ident, *extra)

    def conferir(self) -> int:
        return self.base.run_imp("conferir").returncode

    # --- saída do analisador ---------------------------------------------------------------------
    def test_analise_integra_aprova(self) -> None:
        saida = "".join(f"{i}|PASS|ok\n" for i in ANALISADOR)
        linhas = self.analise(saida, 0)
        self.assertTrue(linhas[-1].startswith("ANALISE|PASS|"), linhas)
        self.assertEqual(len(linhas), len(ANALISADOR) + 1)

    def test_analise_com_falha_legitima_fica_integra(self) -> None:
        saida = "".join(f"{i}|{'FAIL' if i == 'EXECUTAR' else 'PASS'}|x\n" for i in ANALISADOR)
        self.assertTrue(self.analise(saida, 1)[-1].startswith("ANALISE|PASS|"))

    def test_erro_interno_do_analisador_reprova(self) -> None:
        # Analisador de verdade, com erro interno (script esperado ausente): só traceback no stderr.
        stream = self.tmp / "s.jsonl"
        stream.write_text(json.dumps({"type": "system", "subtype": "init", "tools": ["Read"]}) + "\n")
        r = subprocess.run([sys.executable, "-I", str(ANALISAR), str(stream), "--ler-ok", "a", "--ler-falha", "b",  # nosec B603
                            "--proibido-texto", "X", "--skill-proibida", "s", "--ferramenta-obrigatoria", "Read",
                            "--ferramenta-proibida", "Bash", "--exige-chamada", "e",
                            "--script-esperado", str(self.tmp / "ausente.sh"), "--resultados", str(self.tmp)],
                           input="M\n", capture_output=True, text=True, check=False)
        self.assertNotEqual(r.returncode, 0)
        self.assertEqual(r.stdout, "")
        linhas = self.analise(r.stdout, r.returncode, r.stderr)
        self.assertTrue(linhas[-1].startswith("ANALISE|FAIL|"), linhas)
        self.assertIn("Traceback", linhas[-1])
        # E a decisão final recusa, mesmo com todos os outros passos em PASS.
        arq = self.resultados(trocar={i: None for i in ANALISADOR} | {"ANALISE": None}, extra=tuple(linhas))
        self.assertEqual(self.emitir(arq).returncode, 1)
        self.assertFalse((self.kit / "qualificacao.json").exists())

    def test_saida_do_analisador_invalida_reprova(self) -> None:
        completa = [f"{i}|PASS|ok" for i in ANALISADOR]
        casos = {
            "malformada": ("\n".join(completa + ["Traceback (most recent call last):"]), 0),
            "ausente": ("\n".join(completa[:-1]), 0),
            "repetida": ("\n".join(completa + [completa[0]]), 0),
            "desconhecida": ("\n".join(completa + ["OUTRO|PASS|x"]), 0),
            "estado inválido": ("\n".join(completa[:-1] + ["I-9|OK|x"]), 0),
            "exit 0 com FAIL": ("\n".join(completa[:-1] + ["I-9|FAIL|x"]), 0),
            "exit 1 sem FAIL": ("\n".join(completa), 1),
            "exit 2": ("STREAM|FAIL|stream vazio", 2),
        }
        for nome, (saida, codigo) in casos.items():
            with self.subTest(caso=nome):
                self.assertTrue(self.analise(saida, codigo)[-1].startswith("ANALISE|FAIL|"))

    # --- decisão de emitir -----------------------------------------------------------------------
    def test_conjunto_completo_emite_qualificacao_vigente(self) -> None:
        r = self.emitir(self.resultados())
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(self.conferir(), 0)

    def test_resultado_ausente_malformado_ou_invalido_nao_emite(self) -> None:
        casos = {
            "ausente": self.resultados(trocar={"EXECUTAR": None}),
            "ANALISE ausente": self.resultados(trocar={"ANALISE": None}),
            "malformada": self.resultados(extra=("Traceback (most recent call last):",)),
            "estado vazio": self.resultados(trocar={"RECONFERIR": ""}),
            "LIMITE fora do I-10-auditor": self.resultados(trocar={"I-10-executor": "LIMITE"}),
            "ID desconhecido": self.resultados(extra=("BROKER|FAIL|não ficou pronto",)),
            "repetido": self.resultados(extra=("I-2|FAIL|x",)),
            "FAIL": self.resultados(trocar={"I-11": "FAIL"}),
            "vazio": self.tmp / "nao-existe.txt",
        }
        for nome, arq in casos.items():
            with self.subTest(caso=nome):
                (self.kit / "qualificacao.json").unlink(missing_ok=True)
                r = self.emitir(arq)
                self.assertEqual(r.returncode, 1, r.stderr)
                self.assertFalse((self.kit / "qualificacao.json").exists())

    def test_requalificacao_reprovada_derruba_a_anterior(self) -> None:
        self.base.qualificar()
        self.assertEqual(self.conferir(), 0)
        suspensa = self.run_q("suspender", "--id", "B2").stdout.strip()
        self.assertTrue(Path(suspensa).is_file())
        r = self.emitir(self.resultados(trocar={"I-2": "FAIL"}), suspensa=suspensa)
        self.assertEqual(r.returncode, 1)
        self.assertEqual(self.conferir(), 1)
        historico = self.kit / "qualificacao/historico"
        self.assertTrue((historico / "B2-anterior.json").is_file())
        self.assertIn("I-2: FAIL", (historico / "B2-reprovada.json").read_text())
        # A próxima auditoria é recusada antes de escrever.
        r = self.base_auditar()
        self.assertEqual(r.returncode, 2)
        self.assertIn("não qualificado", r.stderr)

    def test_bateria_interrompida_deixa_o_kit_sem_qualificacao(self) -> None:
        self.base.qualificar()
        self.run_q("suspender", "--id", "B3")
        self.assertEqual(self.conferir(), 1)

    def test_fase_parcial_aprovada_devolve_a_suspensa(self) -> None:
        self.base.qualificar()
        suspensa = self.run_q("suspender", "--id", "B4").stdout.strip()
        r = self.emitir(self.resultados(fase="shell"), fase="shell", suspensa=suspensa, ident="B4")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(self.conferir(), 0)

    def base_auditar(self) -> subprocess.CompletedProcess:
        pedido = self.tmp / "pedido.md"
        pedido.write_text("pedido\n")
        return subprocess.run(["/bin/bash", str(self.kit / "bin/auditar.sh"), "--task", "T-20261125",  # nosec B603
                               "--rodada", "r1", "--base", "HEAD", "--pedido", str(pedido), "--ox", str(self.tmp)],
                              capture_output=True, text=True, env=self.env, check=False)



if __name__ == "__main__":
    unittest.main()
