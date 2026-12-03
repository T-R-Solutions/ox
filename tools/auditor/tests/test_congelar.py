"""Congelamento e publicação do parecer (AC-08)."""

from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess  # nosec B404 - argv fixo
import sys
import tempfile
import unittest
from pathlib import Path

KIT = Path(__file__).resolve().parent.parent
CONGELAR = KIT / "bin" / "congelar.py"
TASK = "T-20261125"


def run(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, "-I", str(CONGELAR), *args], capture_output=True,  # nosec B603
                          text=True, check=False)


def rmtree(path: Path) -> None:
    for dirpath, _, filenames in os.walk(path):
        os.chmod(dirpath, 0o755)
        for f in filenames:
            os.chmod(Path(dirpath, f), 0o644)
    shutil.rmtree(path, ignore_errors=True)


class CongelarTest(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(rmtree, self.tmp)
        self.kit = self.tmp / "kit"
        self.ox = self.tmp / "ox"
        (self.ox / "sdd/tasks").mkdir(parents=True)

    def repo(self) -> Path:
        repo = self.tmp / "repo"
        if not repo.exists():
            repo.mkdir()
            for args in (["init", "-q"],):
                subprocess.run(["git", "-C", str(repo), *args], check=True)  # nosec B603 B607
            (repo / "a.txt").write_text("a\n")
            subprocess.run(["git", "-C", str(repo), "add", "-A"], check=True)  # nosec B603 B607
            subprocess.run(["git", "-C", str(repo), "-c", "user.name=t", "-c", "user.email=t@t",  # nosec B603 B607
                            "commit", "-qm", "base"], check=True)
            (self.tmp / "pedido.md").write_text("pedido\n")
        return repo

    def execucao(self, rodada: str, parecer: str = "# Parecer\n\n## Veredito\n\nAPROVADA\n",
                 task: str = TASK) -> Path:
        e = self.kit / "execucoes" / f"{TASK}-{rodada}"
        (e / "saida/verificacoes").mkdir(parents=True)
        (e / "saida/parecer.md").write_text(parecer)
        (e / "saida/verificacoes/teste.sh").write_text("echo ok\n")
        (e / "transcricao.jsonl").write_text('{"type":"result"}\n')
        r = subprocess.run([sys.executable, "-I", str(KIT / "bin/empacotar.py"), "criar", "--ox", str(self.repo()),  # nosec B603
                            "--task", task, "--base", "HEAD", "--pedido", str(self.tmp / "pedido.md"),
                            "--saida", str(e / "pacote")], capture_output=True, text=True, check=False)
        assert r.returncode == 0, r.stderr
        return e

    def congelar(self, rodada: str, *extra: str) -> subprocess.CompletedProcess:
        return run("--kit", str(self.kit), "--task", TASK, "--rodada", rodada, *extra)

    def test_copia_hashes_e_somente_leitura(self) -> None:
        self.execucao("r1")
        r = self.congelar("r1")
        self.assertEqual(r.returncode, 0, r.stderr)
        dest = self.kit / "pareceres" / TASK / "r1"
        for nome in ("parecer.md", "verificacoes/teste.sh", "transcricao.jsonl", "manifesto.json",
                     "congelado_em.txt", "SHA256SUMS"):
            self.assertTrue((dest / nome).is_file(), nome)
        for linha in (dest / "SHA256SUMS").read_text().splitlines():
            h, nome = linha.split("  ", 1)
            self.assertEqual(hashlib.sha256((dest / nome).read_bytes()).hexdigest(), h, nome)
        for p in [dest, *dest.rglob("*")]:
            self.assertFalse(p.stat().st_mode & 0o222, p)
        self.assertIn(hashlib.sha256((dest / "parecer.md").read_bytes()).hexdigest(), r.stdout)

    def test_recusa_sobrescrever_rodada_congelada(self) -> None:
        self.execucao("r1")
        self.assertEqual(self.congelar("r1").returncode, 0)
        antes = (self.kit / "pareceres" / TASK / "r1/parecer.md").read_bytes()
        rmtree(self.kit / "execucoes")
        self.execucao("r1", parecer="outro parecer\n")
        r = self.congelar("r1")
        self.assertEqual(r.returncode, 2)
        self.assertEqual((self.kit / "pareceres" / TASK / "r1/parecer.md").read_bytes(), antes)

    def test_recusa_parecer_ausente_ou_vazio(self) -> None:
        e = self.execucao("r1", parecer="  \n")
        self.assertEqual(self.congelar("r1").returncode, 2)
        (e / "saida/parecer.md").unlink()
        self.assertEqual(self.congelar("r1").returncode, 2)
        self.assertFalse((self.kit / "pareceres" / TASK / "r1").exists())

    def test_recusa_rodada_e_task_invalidas(self) -> None:
        self.execucao("r1")
        self.assertEqual(self.congelar("1").returncode, 2)
        self.assertEqual(run("--kit", str(self.kit), "--task", "../x", "--rodada", "r1").returncode, 2)

    def test_publicar_deriva_de_todas_as_rodadas_em_ordem(self) -> None:
        self.execucao("r1", parecer="# Parecer r1\n\n## Veredito\n\nREPROVADA\n\n```\n# não é título\n```\n")
        self.assertEqual(self.congelar("r1").returncode, 0)
        self.execucao("r2", parecer="# Parecer r2\n\n## Veredito\n\nAPROVADA\n")
        r = self.congelar("r2", "--publicar", str(self.ox))
        self.assertEqual(r.returncode, 0, r.stderr)
        texto = (self.ox / f"sdd/tasks/{TASK}.review.md").read_text()
        self.assertLess(texto.index("## Revisão r1"), texto.index("## Revisão r2"))
        self.assertIn("#### Veredito", texto)
        self.assertIn("\n# não é título\n", texto)
        for rodada in ("r1", "r2"):
            h = hashlib.sha256((self.kit / "pareceres" / TASK / rodada / "parecer.md").read_bytes()).hexdigest()
            self.assertIn(f"SHA-256 `{h}`", texto)

    def test_publicacao_adulterada_e_regenerada_da_fonte(self) -> None:
        self.execucao("r1")
        self.assertEqual(self.congelar("r1", "--publicar", str(self.ox)).returncode, 0)
        publicado = self.ox / f"sdd/tasks/{TASK}.review.md"
        original = publicado.read_text()
        publicado.write_text("adulterado pelo executor\n")
        self.assertEqual(run("--kit", str(self.kit), "--task", TASK, "--publicar", str(self.ox)).returncode, 0)
        self.assertEqual(publicado.read_text(), original)

    def test_publicar_sem_rodada_ou_sem_sdd_tasks(self) -> None:
        self.assertEqual(run("--kit", str(self.kit), "--task", TASK, "--publicar", str(self.ox)).returncode, 2)
        self.execucao("r1")
        self.assertEqual(self.congelar("r1").returncode, 0)
        self.assertEqual(run("--kit", str(self.kit), "--task", TASK, "--publicar", str(self.tmp)).returncode, 2)

    def test_recusa_symlink_na_saida(self) -> None:
        segredo = self.tmp / "segredo.txt"
        segredo.write_text("arquivo do host\n")
        e = self.execucao("r1")
        os.symlink(segredo, e / "saida/verificacoes/vazamento.txt")
        self.assertEqual(self.congelar("r1").returncode, 2)
        self.assertFalse((self.kit / "pareceres" / TASK / "r1").exists())

    def test_recusa_parecer_que_e_symlink(self) -> None:
        segredo = self.tmp / "segredo.md"
        segredo.write_text("# arquivo do host\n")
        e = self.execucao("r1")
        (e / "saida/parecer.md").unlink()
        os.symlink(segredo, e / "saida/parecer.md")
        self.assertEqual(self.congelar("r1").returncode, 2)
        self.assertFalse((self.kit / "pareceres" / TASK / "r1").exists())

    def test_publicar_nao_segue_symlink_do_executor(self) -> None:
        self.execucao("r1")
        self.assertEqual(self.congelar("r1").returncode, 0)
        alvo = self.tmp / "instrucoes-do-auditor.md"
        alvo.write_text("original\n")
        os.symlink(alvo, self.ox / f"sdd/tasks/{TASK}.review.md")
        r = run("--kit", str(self.kit), "--task", TASK, "--publicar", str(self.ox))
        self.assertEqual(r.returncode, 2)
        self.assertEqual(alvo.read_text(), "original\n")

    def test_publicar_recusa_sdd_tasks_symlink(self) -> None:
        self.execucao("r1")
        self.assertEqual(self.congelar("r1").returncode, 0)
        fora = self.tmp / "fora"
        fora.mkdir()
        shutil.rmtree(self.ox / "sdd/tasks")
        os.symlink(fora, self.ox / "sdd/tasks")
        r = run("--kit", str(self.kit), "--task", TASK, "--publicar", str(self.ox))
        self.assertEqual(r.returncode, 2)
        self.assertEqual(list(fora.iterdir()), [])

    def test_recusa_saida_com_a_credencial_sem_exibir(self) -> None:
        segredo = "sk-ant-oat-valor-de-teste-123456"
        self.kit.mkdir(parents=True, exist_ok=True)
        (self.kit / ".env").write_text(f"CLAUDE_CODE_OAUTH_TOKEN={segredo}\n")
        self.execucao("r1", parecer=f"# Parecer\n\ntoken: {segredo}\n")
        r = self.congelar("r1")
        self.assertEqual(r.returncode, 2)
        self.assertNotIn(segredo, r.stdout + r.stderr)
        self.assertFalse((self.kit / "pareceres" / TASK / "r1").exists())
        rmtree(self.kit / "execucoes")
        e = self.execucao("r1")
        (e / "transcricao.jsonl").write_text(f'{{"result": "{segredo}"}}\n')
        self.assertEqual(self.congelar("r1").returncode, 2)
        rmtree(self.kit / "execucoes")
        self.execucao("r1")
        self.assertEqual(self.congelar("r1").returncode, 0)

    def test_recusa_execucao_sem_manifesto_ou_de_outra_task(self) -> None:
        e = self.execucao("r1")
        rmtree(e / "pacote")
        self.assertEqual(self.congelar("r1").returncode, 2)
        rmtree(self.kit / "execucoes")
        self.execucao("r1", task="OUTRA-20261125")
        r = self.congelar("r1")
        self.assertEqual(r.returncode, 2)
        self.assertIn("OUTRA-20261125", r.stderr)
        self.assertFalse((self.kit / "pareceres" / TASK / "r1").exists())

    def test_recusa_pacote_adulterado(self) -> None:
        e = self.execucao("r1")
        alvo = e / "pacote/material/entrega/a.txt"
        alvo.parent.chmod(0o755)
        alvo.chmod(0o644)
        alvo.write_text("adulterado\n")
        r = self.congelar("r1")
        self.assertEqual(r.returncode, 2)
        self.assertIn("não confere", r.stderr)

    def test_vinculo_gravado_e_conferido(self) -> None:
        self.execucao("r1")
        self.assertEqual(self.congelar("r1").returncode, 0)
        dest = self.kit / "pareceres" / TASK / "r1"
        vinculo = json.loads((dest / "vinculo.json").read_text())
        self.assertEqual((vinculo["task"], vinculo["rodada"]), (TASK, "r1"))
        manifesto = self.kit / "execucoes" / f"{TASK}-r1" / "pacote/auditor/manifesto.json"
        self.assertEqual(vinculo["manifesto_sha256"], hashlib.sha256(manifesto.read_bytes()).hexdigest())

    def test_publicar_recusa_rodada_adulterada(self) -> None:
        self.execucao("r1")
        self.assertEqual(self.congelar("r1").returncode, 0)
        dest = self.kit / "pareceres" / TASK / "r1"
        dest.chmod(0o755)
        (dest / "parecer.md").chmod(0o644)
        (dest / "parecer.md").write_text("# Parecer trocado depois do congelamento\n")
        r = run("--kit", str(self.kit), "--task", TASK, "--publicar", str(self.ox))
        self.assertEqual(r.returncode, 2)
        self.assertIn("não confere com o SHA256SUMS", r.stderr)
        self.assertFalse((self.ox / f"sdd/tasks/{TASK}.review.md").exists())
        (dest / "parecer.md").write_text("# Parecer\n\n## Veredito\n\nAPROVADA\n")
        (dest / "extra.md").write_text("intruso\n")
        r = run("--kit", str(self.kit), "--task", TASK, "--publicar", str(self.ox))
        self.assertEqual(r.returncode, 2)
        self.assertIn("arquivos diferentes do SHA256SUMS", r.stderr)


if __name__ == "__main__":
    unittest.main()
