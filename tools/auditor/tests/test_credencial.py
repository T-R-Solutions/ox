"""bin/gravar-credencial.sh: grava o .env no formato exigido sem exibir o valor."""

from __future__ import annotations

import os
import shutil
import stat
import subprocess  # nosec B404 - argv fixo
import tempfile
import unittest
from pathlib import Path

KIT = Path(__file__).resolve().parent.parent
GRAVAR = KIT / "bin" / "gravar-credencial.sh"
TOKEN = "sk-ant-oat01-" + "A1b2_C3d4-" * 4  # falso


class GravarCredencialTest(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.env_file = self.tmp / ".env"
        self.env = dict(os.environ, OX_AUDITORIA_ENV=str(self.env_file))

    def gravar(self, entrada: str, *args: str) -> subprocess.CompletedProcess:
        return subprocess.run(["/bin/bash", str(GRAVAR), *args], input=entrada, capture_output=True,  # nosec B603
                              text=True, env=self.env, check=False)

    def test_grava_uma_linha_modo_600_sem_exibir(self) -> None:
        r = self.gravar(TOKEN + "\n")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(self.env_file.read_text(), f"CLAUDE_CODE_OAUTH_TOKEN={TOKEN}\n")
        self.assertEqual(stat.S_IMODE(self.env_file.stat().st_mode), 0o600)
        self.assertNotIn(TOKEN, r.stdout + r.stderr)
        self.assertEqual([p.name for p in self.tmp.iterdir()], [".env"])

    def test_tolera_fim_de_linha_windows(self) -> None:
        self.assertEqual(self.gravar(TOKEN + "\r\n").returncode, 0)
        self.assertEqual(self.env_file.read_text(), f"CLAUDE_CODE_OAUTH_TOKEN={TOKEN}\n")

    def test_valor_invalido_nao_grava_nem_exibe(self) -> None:
        for valor in ("", "xq7Zk2", f"CLAUDE_CODE_OAUTH_TOKEN={TOKEN}", f"{TOKEN} extra", f'"{TOKEN}"'):
            with self.subTest(valor=valor[:12]):
                r = self.gravar(valor + "\n")
                self.assertEqual(r.returncode, 2)
                self.assertFalse(self.env_file.exists())
                if valor:
                    self.assertNotIn(valor, r.stdout + r.stderr)
                self.assertEqual(list(self.tmp.iterdir()), [])

    def test_nao_sobrescreve_sem_substituir(self) -> None:
        self.assertEqual(self.gravar(TOKEN + "\n").returncode, 0)
        outro = TOKEN.replace("A1", "Z9")
        r = self.gravar(outro + "\n")
        self.assertEqual(r.returncode, 2)
        self.assertIn(TOKEN, self.env_file.read_text())
        self.assertEqual(self.gravar(outro + "\n", "--substituir").returncode, 0)
        self.assertIn(outro, self.env_file.read_text())

    def test_token_como_argumento_e_recusado_sem_repetir_o_valor(self) -> None:
        r = self.gravar("", TOKEN)
        self.assertEqual(r.returncode, 2)
        self.assertIn("não passe o token como argumento", r.stderr)
        self.assertIn("revogue", r.stderr)
        self.assertNotIn(TOKEN, r.stdout + r.stderr)
        self.assertFalse(self.env_file.exists())

    def test_recusa_symlink(self) -> None:
        alvo = self.tmp / "alvo"
        alvo.write_text("")
        os.symlink(alvo, self.env_file)
        r = self.gravar(TOKEN + "\n", "--substituir")
        self.assertEqual(r.returncode, 2)
        self.assertEqual(alvo.read_text(), "")


if __name__ == "__main__":
    unittest.main()
