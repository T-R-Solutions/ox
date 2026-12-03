"""Broker da sala de testes (AC-12): validação de pedidos, captura pelo host e timeout."""

from __future__ import annotations

import hashlib
import os
import shutil
import subprocess  # nosec B404 - argv fixo
import sys
import tempfile
import unittest
from pathlib import Path

KIT = Path(__file__).resolve().parent.parent
BROKER = KIT / "bin" / "broker.py"
FAKE = '''import os, subprocess, sys
pedido, *argv = sys.argv[1:]
if not pedido:
    sys.exit(int(os.environ.get("FAKE_PREPARO_EXIT", "0")))
sys.exit(subprocess.run(["sh", pedido]).returncode)
'''


class BrokerTest(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.exec = self.tmp / "exec"
        (self.exec / "pedidos").mkdir(parents=True)
        fake = self.tmp / "fake_executor.py"
        fake.write_text(FAKE)
        self.env = dict(os.environ, OX_AUDITORIA_EXECUTOR_CMD=f"{sys.executable} -I {fake}")

    def broker(self, *extra: str, env: dict | None = None) -> subprocess.CompletedProcess:
        return subprocess.run([sys.executable, "-I", str(BROKER), "--exec", str(self.exec), "--tag", "t",  # nosec B603
                               "--uma-vez", *extra], capture_output=True, text=True, env=env or self.env,
                              check=False, timeout=60)

    def pedido(self, n: str, script: str) -> Path:
        p = self.exec / "pedidos" / f"{n}.sh"
        p.write_text(script)
        return p

    def resultado(self, n: str) -> tuple[str, str]:
        pasta = self.exec / "resultados" / n
        self.assertTrue((pasta / "fim").is_file())
        return (pasta / "exit").read_text().strip(), (pasta / "saida.txt").read_text()

    def test_exit_e_saida_capturados_pelo_host(self) -> None:
        self.pedido("000001", "echo ola; echo erro >&2; exit 3\n")
        r = self.broker()
        self.assertEqual(r.returncode, 0, r.stderr)
        codigo, saida = self.resultado("000001")
        self.assertEqual(codigo, "3")
        self.assertIn("ola", saida)
        self.assertIn("erro", saida)
        self.assertTrue((self.exec / "broker.pronto").is_file())

    def test_roda_copia_privada_e_registra_o_hash_do_script(self) -> None:
        script = 'echo "rodou=$0"\n'
        self.pedido("000001", script)
        self.assertEqual(self.broker().returncode, 0)
        _, saida = self.resultado("000001")
        copia = Path(saida.strip().removeprefix("rodou="))
        self.assertEqual(copia.parent, self.exec / ".broker")
        self.assertEqual(copia.read_text(), script)
        registrado = (self.exec / "resultados/000001/script.sha256").read_text().strip()
        self.assertEqual(registrado, hashlib.sha256(script.encode()).hexdigest())
        # Reescrever o pedido depois não muda o que foi registrado como executado.
        (self.exec / "pedidos/000001.sh").write_text("echo outro\n")
        self.assertEqual(self.broker().returncode, 0)
        self.assertEqual((self.exec / "resultados/000001/script.sha256").read_text().strip(), registrado)

    def test_nomes_invalidos_sao_ignorados(self) -> None:
        for nome in ("x.sh", "1.sh", "0000001.sh", "000001.sh.bak"):
            (self.exec / "pedidos" / nome).write_text("echo nao\n")
        self.assertEqual(self.broker().returncode, 0)
        self.assertEqual(list((self.exec / "resultados").iterdir()), [])

    def test_symlink_e_pedido_grande_sao_recusados(self) -> None:
        alvo = self.tmp / "fora.sh"
        alvo.write_text("echo fora\n")
        os.symlink(alvo, self.exec / "pedidos/000001.sh")
        self.pedido("000002", "#" * (256 * 1024 + 1))
        self.assertEqual(self.broker().returncode, 0)
        self.assertEqual(self.resultado("000001")[0], "recusado")
        self.assertEqual(self.resultado("000002")[0], "recusado")

    def test_timeout_encerra_o_pedido(self) -> None:
        self.pedido("000001", "sleep 30\n")
        r = self.broker("--timeout", "1")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(self.resultado("000001")[0], "timeout")

    def test_saida_grande_e_truncada(self) -> None:
        self.pedido("000001", "head -c 5000000 /dev/zero | tr '\\\\0' x\n")
        self.assertEqual(self.broker().returncode, 0)
        _, saida = self.resultado("000001")
        self.assertLess(len(saida), 4 * 1024 * 1024 + 100)
        self.assertIn("truncada pelo broker", saida)

    def test_pedido_ja_respondido_nao_roda_de_novo(self) -> None:
        self.pedido("000001", "echo uma\n")
        self.assertEqual(self.broker().returncode, 0)
        (self.exec / "pedidos/000001.sh").write_text("echo outra\n")
        self.assertEqual(self.broker().returncode, 0)
        self.assertIn("uma", self.resultado("000001")[1])

    def test_preparo_que_falha_sai_2(self) -> None:
        env = dict(self.env, FAKE_PREPARO_EXIT="1")
        r = self.broker("--preparar", env=env)
        self.assertEqual(r.returncode, 2)
        self.assertFalse((self.exec / "broker.pronto").exists())

    def test_diretorio_symlink_sai_2(self) -> None:
        shutil.rmtree(self.exec / "pedidos")
        os.symlink(self.tmp, self.exec / "pedidos")
        self.assertEqual(self.broker().returncode, 2)


if __name__ == "__main__":
    unittest.main()
