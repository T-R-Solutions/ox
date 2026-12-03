"""Argv do container e do build (AC-04): efêmero, sem privilégio e só com as montagens permitidas."""

from __future__ import annotations

import os
import subprocess  # nosec B404 - argv fixo
import tempfile
import unittest
from pathlib import Path

KIT = Path(__file__).resolve().parent.parent
AMBIENTE = KIT / "bin" / "ambiente.sh"


def argv(*args: str, env: dict[str, str] | None = None) -> list[str]:
    r = subprocess.run(["/bin/bash", str(AMBIENTE), *args], capture_output=True, text=True,  # nosec B603
                       env=env, check=False)
    assert r.returncode == 0, r.stderr
    return r.stdout.splitlines()


def montagens(a: list[str]) -> set[tuple[str, str, str]]:
    return {tuple(a[i + 1].split(":")) for i, x in enumerate(a) if x == "-v"}


class PerfisTest(unittest.TestCase):
    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.exec = Path(tmp.name) / "exec-1"
        self.vendor = Path(tmp.name) / "vendor"
        self.vendor.mkdir()
        self.env = dict(os.environ, OX_AUDITORIA_VENDOR=str(self.vendor))
        self.aud = argv("comando-auditor", str(self.exec), "ox-auditor:t", "--credencial", "--", "true", env=self.env)
        self.exe = argv("comando-executor", str(self.exec), "ox-auditor:t", "--nome", "n1",
                        "--pedido", str(self.exec / "pedidos/000001.sh"), "--", "sh", "/pedido.sh", env=self.env)

    def test_comum_efemero_e_sem_privilegio(self) -> None:
        for a in (self.aud, self.exe):
            for flag in ("--rm", "--read-only", "--cap-drop=ALL", "no-new-privileges", "ox-auditor=1"):
                self.assertIn(flag, a)
            for proibido in ("--privileged", "--cap-add", "--device", "--pid", "--ipc", "--mount"):
                self.assertNotIn(proibido, a)
            self.assertNotEqual(a[a.index("--user") + 1].split(":")[0], "0")
            for item in a:
                self.assertNotIn("docker.sock", item)
            home = os.path.expanduser("~")
            for src, _, _ in montagens(a):
                self.assertFalse(src in (home, "/") or src.startswith((f"{home}/.codex", f"{home}/.claude")), src)

    def test_auditor_tem_credencial_rede_e_so_as_suas_montagens(self) -> None:
        self.assertEqual(self.aud[self.aud.index("--env-file") + 1], str(KIT / ".env"))
        self.assertNotIn("--network", self.aud)
        self.assertEqual(montagens(self.aud), {
            (str(self.exec / "pacote/auditor"), "/auditor", "ro,z"),
            (str(self.exec / "pacote/material"), "/material", "ro,z"),
            (str(self.exec / "saida"), "/saida", "rw,z"),
            (str(self.exec / "pedidos"), "/pedidos", "rw,z"),
            (str(self.exec / "resultados"), "/resultados", "ro,z"),
        })
        for var in ("HOME=/tmp/home", "CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC=1", "DISABLE_AUTOUPDATER=1",
                    "CLAUDE_CODE_DISABLE_AUTO_MEMORY=1", "OX_PEDIDOS=/pedidos", "OX_RESULTADOS=/resultados"):
            self.assertIn(var, self.aud)
        self.assertEqual(self.aud[self.aud.index("-w") + 1], "/auditor")

    def test_executor_sem_rede_sem_credencial_e_sem_parecer(self) -> None:
        self.assertEqual(self.exe[self.exe.index("--network") + 1], "none")
        self.assertNotIn("--env-file", self.exe)
        self.assertEqual(montagens(self.exe), {
            (str(self.exec / "pacote/material"), "/material", "ro,z"),
            (str(self.vendor), "/deps/vendor", "ro,z"),
            (str(self.exec / "trabalho"), "/trabalho", "rw,z"),
            (str(self.exec / "pedidos/000001.sh"), "/pedido.sh", "ro,z"),
        })
        destinos = {d for _, d, _ in montagens(self.exe)}
        for proibido in ("/saida", "/pedidos", "/resultados", "/auditor"):
            self.assertNotIn(proibido, destinos)
        self.assertEqual(self.exe[self.exe.index("--name") + 1], "n1")

    def test_executor_recusa_credencial(self) -> None:
        r = subprocess.run(["/bin/bash", str(AMBIENTE), "comando-executor", str(self.exec), "t", "--credencial",  # nosec B603
                            "--", "true"], capture_output=True, text=True, env=self.env, check=False)
        self.assertEqual(r.returncode, 2)
        self.assertIn("nunca recebe credencial", r.stderr)

    def test_executor_exige_vendor(self) -> None:
        env = dict(os.environ)
        env.pop("OX_AUDITORIA_VENDOR", None)
        r = subprocess.run(["/bin/bash", str(AMBIENTE), "comando-executor", str(self.exec), "t", "--", "true"],  # nosec B603
                           capture_output=True, text=True, env=env, check=False)
        self.assertEqual(r.returncode, 2)

    def test_auditor_sem_credencial_por_padrao(self) -> None:
        a = argv("comando-auditor", str(self.exec), "t", "--", "true", env=self.env)
        self.assertNotIn("--env-file", a)


class MontagemTest(unittest.TestCase):
    def test_montagem_sem_rede_com_rotulo_e_base_fixada(self) -> None:
        a = argv("comando-criar", "ox-auditor:t")
        self.assertEqual(a[:2], ["docker", "create"])
        self.assertEqual(a[a.index("--network") + 1], "none")
        self.assertIn("ox-auditor=1", a)
        base = (KIT / "imagem/base.txt").read_text().strip()
        self.assertIn("@sha256:", base)
        self.assertIn(base, a)

    def test_sem_buildkit_e_sem_dockerfile(self) -> None:
        texto = AMBIENTE.read_text()
        self.assertNotIn("docker build", texto)
        self.assertFalse((KIT / "imagem/Dockerfile").exists())
        self.assertIn("docker commit", texto)


class ArgvNulTest(unittest.TestCase):
    def test_script_de_varias_linhas_continua_um_argumento(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            env = dict(os.environ, OX_AUDITORIA_VENDOR=tmp, ARGV_NUL="1")
            r = subprocess.run(["/bin/bash", str(AMBIENTE), "comando-executor", f"{tmp}/e", "t", "--",  # nosec B603
                                "sh", "-c", "echo a\necho b"], capture_output=True, env=env, check=False)
            self.assertEqual(r.returncode, 0)
            partes = r.stdout.split(b"\0")
            self.assertIn(b"echo a\necho b", partes)


class CredencialTest(unittest.TestCase):
    SEGREDO = "valor-que-nunca-pode-aparecer"

    def conferir(self, conteudo: str, modo: int = 0o600) -> subprocess.CompletedProcess:
        with tempfile.TemporaryDirectory() as tmp:
            env_file = Path(tmp) / ".env"
            env_file.write_text(conteudo)
            env_file.chmod(modo)
            env = dict(os.environ, OX_AUDITORIA_ENV=str(env_file))
            return subprocess.run(["/bin/bash", str(AMBIENTE), "conferir-credencial"],  # nosec B603
                                  capture_output=True, text=True, env=env, check=False)

    def test_aceita_uma_linha_valida_sem_mostrar_o_valor(self) -> None:
        for nome in ("CLAUDE_CODE_OAUTH_TOKEN", "ANTHROPIC_API_KEY"):
            r = self.conferir(f"# comentário\n{nome}={self.SEGREDO}\n")
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertNotIn(self.SEGREDO, r.stdout + r.stderr)

    def test_recusa_linhas_extras_outras_variaveis_e_permissao_aberta(self) -> None:
        casos = [
            f"CLAUDE_CODE_OAUTH_TOKEN={self.SEGREDO}\nANTHROPIC_API_KEY={self.SEGREDO}\n",
            f"CLAUDE_CODE_OAUTH_TOKEN={self.SEGREDO}\nOUTRA=1\n",
            f"CLAUDE_CODE_OAUTH_TOKEN={self.SEGREDO}\nlinha solta\n",
            f"OUTRA={self.SEGREDO}\n",
            "",
        ]
        for conteudo in casos:
            r = self.conferir(conteudo)
            self.assertEqual(r.returncode, 2, conteudo)
            self.assertNotIn(self.SEGREDO, r.stdout + r.stderr)
        self.assertEqual(self.conferir(f"CLAUDE_CODE_OAUTH_TOKEN={self.SEGREDO}\n", 0o644).returncode, 2)

    def test_env_file_do_container_e_o_conferido(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            env = dict(os.environ, OX_AUDITORIA_VENDOR=tmp, OX_AUDITORIA_ENV=f"{tmp}/x.env")
            a = argv("comando-auditor", f"{tmp}/e", "t", "--credencial", "--", "true", env=env)
            self.assertEqual(a[a.index("--env-file") + 1], f"{tmp}/x.env")


if __name__ == "__main__":
    unittest.main()
