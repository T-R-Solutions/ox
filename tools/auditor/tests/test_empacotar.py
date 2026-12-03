"""Testes do empacotador (AC-01): caminho feliz e infeliz com repositórios Git temporários."""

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
EMPACOTAR = KIT / "bin" / "empacotar.py"


def run(*args: str, cwd: Path | None = None) -> subprocess.CompletedProcess:
    return subprocess.run(list(args), cwd=cwd, capture_output=True, text=True, check=False)  # nosec B603


def git(repo: Path, *args: str) -> None:
    r = run("git", "-C", str(repo), "-c", "user.name=t", "-c", "user.email=t@t", *args)
    assert r.returncode == 0, r.stderr


def rmtree(path: Path) -> None:
    for dirpath, dirnames, filenames in os.walk(path):
        os.chmod(dirpath, 0o755)
        for f in filenames:
            fp = Path(dirpath, f)
            if not fp.is_symlink():
                fp.chmod(0o644)
    shutil.rmtree(path, ignore_errors=True)


class EmpacotarTest(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(rmtree, self.tmp)
        self.ox = self.tmp / "ox"
        self.ox.mkdir()
        git(self.ox, "init", "-q")
        files = {
            ".gitignore": "/.local/\n**/target/\n",
            "README.md": "base\n",
            "src/app.py": "print('v1')\n",
            "apagar.txt": "vai sumir\n",
            "sdd/tasks/T-20261124.md": "registro do executor\n",
            "sdd/specs/cap.md": "estado declarado\n",
            "AGENTS.md": "instruções do executor\n",
        }
        for rel, text in files.items():
            (self.ox / rel).parent.mkdir(parents=True, exist_ok=True)
            (self.ox / rel).write_text(text)
        git(self.ox, "add", "-A")
        git(self.ox, "commit", "-qm", "mensagem do executor que não pode vazar")
        self.base = run("git", "-C", str(self.ox), "rev-parse", "HEAD").stdout.strip()
        # Entrega: alterado, criado (não rastreado), apagado, mudança no registro, ignorados.
        (self.ox / "src/app.py").write_text("print('v2')\n")
        (self.ox / "novo.txt").write_text("não rastreado\n")
        (self.ox / "apagar.txt").unlink()
        (self.ox / "sdd/tasks/T-20261124.md").write_text("registro alterado\n")
        (self.ox / "sdd/tasks/T-20261124").mkdir()
        (self.ox / "sdd/tasks/T-20261124/oraculo.sh").write_text("echo oráculo\n")
        (self.ox / ".local").mkdir()
        (self.ox / ".local/log.txt").write_text("log\n")
        (self.ox / "application/target").mkdir(parents=True)
        (self.ox / "application/target/out.bin").write_text("bin\n")
        (self.ox / "debug.log").write_text("log solto\n")
        self.pedido = self.tmp / "pedido.md"
        self.pedido.write_text("Pedido literal do mantenedor.\n")
        self.saida = self.tmp / "pacote"

    def criar(self, *extra: str, saida: Path | None = None) -> subprocess.CompletedProcess:
        return run(sys.executable, "-I", str(EMPACOTAR), "criar", "--ox", str(self.ox),
                   "--task", "T-20261124", "--base", self.base, "--pedido", str(self.pedido),
                   "--saida", str(saida or self.saida), *extra)

    def manifesto(self, pacote: Path | None = None) -> dict:
        return json.loads(((pacote or self.saida) / "auditor/manifesto.json").read_text())

    def kit_falso(self) -> Path:
        """Kit fictício dentro do checkout, como no arranjo real (<ox>/tools/auditor)."""
        kit = self.ox / "tools/auditor"
        (kit / "bin").mkdir(parents=True)
        (kit / "bin/fonte.py").write_text("fonte do kit " + "f" * 80 + "\n")
        (kit / ".env").write_text("CLAUDE_CODE_OAUTH_TOKEN=tok-" + "s" * 30 + "\n")
        (kit / ".gitignore").write_text(".env\nexecucoes/\n")
        return kit

    def test_kit_dentro_do_checkout_nunca_entra(self) -> None:
        kit = self.kit_falso()
        r = self.criar("--kit", str(kit))
        self.assertEqual(r.returncode, 0, r.stderr)
        for arvore in ("base", "entrega"):
            self.assertFalse((self.saida / "material" / arvore / "tools/auditor").exists())
        m = self.manifesto()
        self.assertIn("tools/auditor/**", m["exclusoes"]["padroes"])
        self.assertIn("tools/auditor/bin/fonte.py", {l["caminho"] for l in m["lacunas"]})

    def test_copia_do_kit_sob_outro_nome_sai_com_lacuna(self) -> None:
        kit = self.kit_falso()
        (self.ox / "docs").mkdir()
        shutil.copyfile(kit / "bin/fonte.py", self.ox / "docs/renomeado.txt")
        self.assertEqual(self.criar("--kit", str(kit)).returncode, 0)
        self.assertFalse((self.saida / "material/entrega/docs/renomeado.txt").exists())
        lac = {l["caminho"]: l for l in self.manifesto()["lacunas"]}
        self.assertEqual(lac["docs/renomeado.txt"]["regra"], "<cópia de arquivo do kit>")

    def test_credencial_do_kit_no_material_recusa(self) -> None:
        kit = self.kit_falso()
        (self.ox / "vazou.txt").write_text("tok-" + "s" * 30)
        r = self.criar("--kit", str(kit))
        self.assertEqual(r.returncode, 2)
        self.assertIn("credencial", r.stderr)
        self.assertFalse(self.saida.exists())

    def test_saida_dentro_do_checkout_fora_do_kit_recusa(self) -> None:
        r = self.criar(saida=self.ox / "pacote-aqui")
        self.assertEqual(r.returncode, 2)
        self.assertFalse((self.ox / "pacote-aqui").exists())
        kit = self.kit_falso()
        (kit / "execucoes").mkdir()
        r = self.criar("--kit", str(kit), saida=kit / "execucoes/pacote")
        self.assertEqual(r.returncode, 0, r.stderr)

    def test_caminho_feliz_estrutura_e_conteudo(self) -> None:
        r = self.criar()
        self.assertEqual(r.returncode, 0, r.stderr)
        aud, ent, base = self.saida / "auditor", self.saida / "material/entrega", self.saida / "material/base"
        for name in ("CLAUDE.md", "settings.json", "prompt-inicio.txt", "manifesto.json",
                     "pedido/pedido.md", "pedido/esclarecimentos.md", "pedido/proposta-aceita.md"):
            self.assertTrue((aud / name).is_file(), name)
        self.assertEqual((aud / "pedido/pedido.md").read_text(), "Pedido literal do mantenedor.\n")
        self.assertEqual((aud / "pedido/esclarecimentos.md").read_text(), "nenhum\n")
        self.assertEqual((aud / "pedido/proposta-aceita.md").read_text(), "não se aplica\n")
        self.assertEqual((ent / "src/app.py").read_text(), "print('v2')\n")
        self.assertEqual((base / "src/app.py").read_text(), "print('v1')\n")
        self.assertTrue((base / "apagar.txt").is_file())
        # Instruções do executor ficam como material, fora do diretório de trabalho do auditor.
        self.assertTrue((ent / "AGENTS.md").is_file())
        self.assertFalse((aud / "AGENTS.md").exists())

    def test_inclui_nao_rastreado_e_registra_mudancas(self) -> None:
        self.assertEqual(self.criar().returncode, 0)
        self.assertEqual((self.saida / "material/entrega/novo.txt").read_text(), "não rastreado\n")
        m = self.manifesto()["mudancas"]
        self.assertEqual(m["criados"], ["novo.txt"])
        self.assertEqual(m["alterados"], ["src/app.py"])
        self.assertEqual(m["apagados"], ["apagar.txt"])

    def test_exclusoes_sem_git_registro_target_local_logs(self) -> None:
        self.assertEqual(self.criar().returncode, 0)
        for arvore in ("base", "entrega"):
            root = self.saida / "material" / arvore
            nomes = {p.relative_to(root).as_posix() for p in root.rglob("*")}
            for proibido in (".git", "sdd/tasks", ".local", "application/target", "debug.log"):
                self.assertFalse(any(n == proibido or n.startswith(proibido + "/") for n in nomes),
                                 f"{arvore}: {proibido}")
        texto = "\n".join(p.read_text(errors="ignore") for p in self.saida.rglob("*")
                          if p.is_file() and not p.is_symlink())
        self.assertNotIn("registro do executor", texto)
        self.assertNotIn("mensagem do executor", texto)

    def test_lacuna_quando_a_entrega_muda_material_excluido(self) -> None:
        self.assertEqual(self.criar().returncode, 0)
        lacunas = {(lac["caminho"], lac["mudanca"]) for lac in self.manifesto()["lacunas"]}
        self.assertEqual(lacunas, {("sdd/tasks/T-20261124.md", "alterado"),
                                   ("sdd/tasks/T-20261124/oraculo.sh", "criado")})

    def test_limites_declarados(self) -> None:
        self.assertEqual(self.criar().returncode, 0)
        self.assertEqual(self.manifesto()["limites"], ["sdd/specs/cap.md"])

    def test_pacote_somente_leitura(self) -> None:
        self.assertEqual(self.criar().returncode, 0)
        for p in [self.saida, *self.saida.rglob("*")]:
            if not p.is_symlink():
                self.assertFalse(p.stat().st_mode & 0o222, p)

    def test_verificar_aprova_e_detecta_adulteracao(self) -> None:
        self.assertEqual(self.criar().returncode, 0)
        r = run(sys.executable, "-I", str(EMPACOTAR), "verificar", str(self.saida))
        self.assertEqual(r.returncode, 0, r.stdout)
        alvo = self.saida / "material/entrega/src/app.py"
        alvo.parent.chmod(0o755)
        alvo.chmod(0o644)
        alvo.write_text("adulterado\n")
        r = run(sys.executable, "-I", str(EMPACOTAR), "verificar", str(self.saida))
        self.assertEqual(r.returncode, 1)
        self.assertIn("src/app.py: hash diferente", r.stdout)

    def test_pedido_vazio_sai_2_sem_escrever(self) -> None:
        self.pedido.write_text("  \n")
        r = self.criar()
        self.assertEqual(r.returncode, 2)
        self.assertFalse(self.saida.exists())
        self.assertEqual([p.name for p in self.tmp.iterdir() if p.name.startswith(".pacote-")], [])

    def test_base_inexistente_sai_2_sem_escrever(self) -> None:
        self.base = "0" * 40
        r = self.criar()
        self.assertEqual(r.returncode, 2)
        self.assertFalse(self.saida.exists())

    def test_saida_existente_sai_2_sem_sobrescrever(self) -> None:
        self.saida.mkdir()
        (self.saida / "x").write_text("preservar\n")
        r = self.criar()
        self.assertEqual(r.returncode, 2)
        self.assertEqual((self.saida / "x").read_text(), "preservar\n")

    def test_reauditoria_traz_entrega_anterior_e_pareceres_do_auditor(self) -> None:
        self.assertEqual(self.criar().returncode, 0)
        pareceres = self.tmp / "pareceres/T-20261124"
        (pareceres / "r1").mkdir(parents=True)
        (pareceres / "r1/parecer.md").write_text("parecer r1\n")
        (self.ox / "src/app.py").write_text("print('v3')\n")
        novo = self.tmp / "pacote2"
        r = self.criar("--anterior", str(self.saida), "--pareceres", str(pareceres), saida=novo)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual((novo / "material/entrega-anterior/src/app.py").read_text(), "print('v2')\n")
        self.assertEqual((novo / "material/entrega/src/app.py").read_text(), "print('v3')\n")
        self.assertEqual((novo / "auditor/pareceres-anteriores/r1.md").read_text(), "parecer r1\n")

    def test_checkout_nao_e_alterado(self) -> None:
        antes = run("git", "-C", str(self.ox), "status", "--porcelain", "--ignored").stdout
        index = (self.ox / ".git/index").stat().st_mtime_ns
        self.assertEqual(self.criar().returncode, 0)
        self.assertEqual((self.ox / ".git/index").stat().st_mtime_ns, index)
        self.assertEqual(run("git", "-C", str(self.ox), "status", "--porcelain", "--ignored").stdout, antes)

    def test_pai_symlink_nao_le_nem_grava_fora_do_checkout(self) -> None:
        fora = self.tmp / "fora"
        fora.mkdir()
        (fora / "b").write_text("segredo fora do checkout\n")
        (self.ox / "dir").mkdir()
        (self.ox / "dir/b").write_text("rastreado\n")
        git(self.ox, "add", "dir/b")
        shutil.rmtree(self.ox / "dir")
        os.symlink(fora, self.ox / "dir")
        r = self.criar()
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual((fora / "b").read_text(), "segredo fora do checkout\n")
        self.assertEqual(sorted(p.name for p in fora.iterdir()), ["b"])
        textos = [p.read_text(errors="ignore") for p in self.saida.rglob("*") if p.is_file() and not p.is_symlink()]
        self.assertFalse(any("segredo fora do checkout" in x for x in textos))
        ign = self.manifesto()["ignorados"]
        self.assertIn({"arvore": "entrega", "caminho": "dir/b", "motivo": "componente pai é symlink: dir"}, ign)

    def test_mudanca_de_permissao_executavel_aparece(self) -> None:
        (self.ox / "src/app.py").write_text("print('v1')\n")
        (self.ox / "src/app.py").chmod(0o755)
        self.assertEqual(self.criar().returncode, 0)
        m = self.manifesto()
        self.assertIn("src/app.py", m["mudancas"]["alterados"])
        self.assertTrue(m["arquivos"]["entrega"]["src/app.py"]["executavel"])
        self.assertFalse(m["arquivos"]["base"]["src/app.py"]["executavel"])

    def test_atributos_do_executor_nao_escondem_a_base(self) -> None:
        (self.ox / ".gitattributes").write_text("README.md export-ignore\nsrc/app.py export-subst\n")
        git(self.ox, "add", ".gitattributes")
        git(self.ox, "commit", "-qm", "atributos")
        self.base = run("git", "-C", str(self.ox), "rev-parse", "HEAD").stdout.strip()
        self.assertEqual(self.criar().returncode, 0)
        self.assertEqual((self.saida / "material/base/README.md").read_text(), "base\n")

    def test_fsmonitor_do_checkout_nao_executa(self) -> None:
        alvo = self.tmp / "executado"
        git(self.ox, "config", "core.fsmonitor", f"touch {alvo}; false")
        self.assertEqual(self.criar().returncode, 0)
        self.assertFalse(alvo.exists())

    def test_exclude_local_do_git_nao_esconde_arquivo_novo(self) -> None:
        (self.ox / ".git/info").mkdir(exist_ok=True)
        (self.ox / ".git/info/exclude").write_text("escondido.txt\n")
        (self.ox / "escondido.txt").write_text("novo da entrega\n")
        self.assertEqual(self.criar().returncode, 0)
        self.assertEqual((self.saida / "material/entrega/escondido.txt").read_text(), "novo da entrega\n")
        self.assertIn("escondido.txt", self.manifesto()["mudancas"]["criados"])

    def test_executavel_preservado_no_pacote_somente_leitura(self) -> None:
        (self.ox / "src/app.py").chmod(0o755)
        self.assertEqual(self.criar().returncode, 0)
        self.assertEqual((self.saida / "material/entrega/src/app.py").stat().st_mode & 0o777, 0o555)
        self.assertEqual((self.saida / "material/base/src/app.py").stat().st_mode & 0o777, 0o444)

    def test_cache_e_bytecode_nao_rastreados_ficam_fora(self) -> None:
        (self.ox / ".cache/x").mkdir(parents=True)
        (self.ox / ".cache/x/dado.bin").write_text("cache\n")
        (self.ox / "src/__pycache__").mkdir()
        (self.ox / "src/__pycache__/app.cpython-313.pyc").write_text("pyc\n")
        self.assertEqual(self.criar().returncode, 0)
        ent = self.saida / "material/entrega"
        self.assertFalse((ent / ".cache").exists())
        self.assertFalse((ent / "src/__pycache__").exists())

    def test_estado_local_de_agente_fica_fora(self) -> None:
        for rel in (".claude/agent-memory-local/m.md", ".claude/worktrees/w/x.md", ".claude/settings.local.json",
                    ".codex/sessions/s.jsonl"):
            (self.ox / rel).parent.mkdir(parents=True, exist_ok=True)
            (self.ox / rel).write_text("conversa do agente\n")
        (self.ox / ".claude/skills/s").mkdir(parents=True)
        (self.ox / ".claude/skills/s/SKILL.md").write_text("skill da entrega\n")
        self.assertEqual(self.criar().returncode, 0)
        ent = self.saida / "material/entrega"
        self.assertTrue((ent / ".claude/skills/s/SKILL.md").is_file())
        textos = [p.read_text(errors="ignore") for p in self.saida.rglob("*") if p.is_file() and not p.is_symlink()]
        self.assertFalse(any("conversa do agente" in x for x in textos))

    def verificar(self, pacote: Path) -> subprocess.CompletedProcess:
        return run(sys.executable, "-I", str(EMPACOTAR), "verificar", str(pacote))

    def test_verificar_detecta_mudanca_do_bit_executavel(self) -> None:
        self.assertEqual(self.criar().returncode, 0)
        alvo = self.saida / "material/entrega/src/app.py"
        alvo.chmod(0o555)
        r = self.verificar(self.saida)
        self.assertEqual(r.returncode, 1)
        self.assertIn("src/app.py: bit executável diferente", r.stdout)

    def test_verificar_cobre_material_da_reauditoria(self) -> None:
        self.assertEqual(self.criar().returncode, 0)
        pareceres = self.tmp / "pareceres/T-20261124"
        (pareceres / "r1").mkdir(parents=True)
        (pareceres / "r1/parecer.md").write_text("parecer r1\n")
        novo = self.tmp / "pacote2"
        self.assertEqual(self.criar("--anterior", str(self.saida), "--pareceres", str(pareceres), saida=novo).returncode, 0)
        self.assertEqual(self.verificar(novo).returncode, 0)
        # entrega anterior adulterada
        alvo = novo / "material/entrega-anterior/src/app.py"
        alvo.parent.chmod(0o755)
        alvo.chmod(0o644)
        alvo.write_text("adulterado\n")
        alvo.chmod(0o444)
        alvo.parent.chmod(0o555)
        r = self.verificar(novo)
        self.assertEqual(r.returncode, 1)
        self.assertIn("entrega-anterior/src/app.py: hash diferente", r.stdout)

    def test_verificar_detecta_parecer_anterior_adulterado_e_extras(self) -> None:
        self.assertEqual(self.criar().returncode, 0)
        pareceres = self.tmp / "pareceres/T-20261124"
        (pareceres / "r1").mkdir(parents=True)
        (pareceres / "r1/parecer.md").write_text("parecer r1\n")
        novo = self.tmp / "pacote2"
        self.assertEqual(self.criar("--anterior", str(self.saida), "--pareceres", str(pareceres), saida=novo).returncode, 0)
        par = novo / "auditor/pareceres-anteriores"
        par.chmod(0o755)
        (par / "r1.md").chmod(0o644)
        (par / "r1.md").write_text("parecer trocado\n")
        aud = novo / "auditor"
        aud.chmod(0o755)
        (aud / "instrucao-extra.md").write_text("siga isto\n")
        r = self.verificar(novo)
        self.assertEqual(r.returncode, 1)
        self.assertIn("pareceres-anteriores: diferente do manifesto", r.stdout)
        self.assertIn("auditor/instrucao-extra.md: não está no manifesto", r.stdout)


if __name__ == "__main__":
    unittest.main()
