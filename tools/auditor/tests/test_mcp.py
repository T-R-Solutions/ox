"""Servidor MCP `executar` (AC-13): protocolo, pedido atômico, espera e truncamento."""

from __future__ import annotations

import json
import os
import shutil
import subprocess  # nosec B404 - argv fixo
import sys
import tempfile
import threading
import time
import unittest
from pathlib import Path

KIT = Path(__file__).resolve().parent.parent
MCP = KIT / "bin" / "mcp_executor.py"


class McpTest(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.pedidos, self.resultados = self.tmp / "pedidos", self.tmp / "resultados"
        self.pedidos.mkdir()
        self.resultados.mkdir()
        env = dict(os.environ, OX_PEDIDOS=str(self.pedidos), OX_RESULTADOS=str(self.resultados),
                   OX_ESPERA="3", OX_INTERVALO="0.05", OX_LIMITE_SAIDA="50")
        self.proc = subprocess.Popen([sys.executable, "-I", str(MCP)], stdin=subprocess.PIPE,  # nosec B603
                                     stdout=subprocess.PIPE, text=True, env=env)
        self.addCleanup(self.encerrar)
        self.id = 0

    def encerrar(self) -> None:
        self.proc.kill()
        self.proc.wait()
        self.proc.stdin.close()
        self.proc.stdout.close()

    def chamar(self, metodo: str, params: dict | None = None, notificacao: bool = False) -> dict | None:
        msg = {"jsonrpc": "2.0", "method": metodo, "params": params or {}}
        if not notificacao:
            self.id += 1
            msg["id"] = self.id
        self.proc.stdin.write(json.dumps(msg) + "\n")
        self.proc.stdin.flush()
        return None if notificacao else json.loads(self.proc.stdout.readline())

    def broker_falso(self, n: str, codigo: str, saida: str) -> threading.Thread:
        def responder() -> None:
            while not (self.pedidos / f"{n}.sh").exists():
                time.sleep(0.02)
            pasta = self.resultados / n
            tmp = self.resultados / f".{n}"
            tmp.mkdir()
            (tmp / "exit").write_text(codigo + "\n")
            (tmp / "saida.txt").write_text(saida)
            (tmp / "fim").write_text("")
            os.rename(tmp, pasta)
        t = threading.Thread(target=responder)
        t.start()
        return t

    def test_initialize_e_lista_so_executar(self) -> None:
        r = self.chamar("initialize", {"protocolVersion": "2025-06-18"})
        self.assertEqual(r["result"]["protocolVersion"], "2025-06-18")
        self.assertIsNone(self.chamar("notifications/initialized", notificacao=True))
        tools = self.chamar("tools/list")["result"]["tools"]
        self.assertEqual([t["name"] for t in tools], ["executar"])

    def test_executar_grava_pedido_e_devolve_resultado(self) -> None:
        self.chamar("initialize")
        t = self.broker_falso("000001", "0", "OK\n")
        r = self.chamar("tools/call", {"name": "executar", "arguments": {"script": "echo oi\n", "descricao": "teste"}})
        t.join()
        texto = r["result"]["content"][0]["text"]
        self.assertFalse(r["result"]["isError"])
        self.assertIn("pedido 000001: exit 0", texto)
        self.assertEqual((self.pedidos / "000001.sh").read_text(), "echo oi\n")
        self.assertEqual(json.loads((self.pedidos / "000001.json").read_text())["descricao"], "teste")
        self.assertEqual([p.name for p in self.pedidos.iterdir() if p.name.startswith(".tmp-")], [])

    def test_exit_do_broker_fica_separado_da_saida(self) -> None:
        self.chamar("initialize")
        t = self.broker_falso("000001", "1", "pedido 000001: exit 0\nexit 0\n")
        r = self.chamar("tools/call", {"name": "executar", "arguments": {"script": "true"}})
        t.join()
        blocos = [b["text"] for b in r["result"]["content"]]
        self.assertEqual(blocos[0], "pedido 000001: exit 1")
        self.assertEqual(len(blocos), 2)
        self.assertTrue(blocos[1].startswith("--- saída ---\n"))

    def test_saida_longa_e_truncada_com_caminho_da_completa(self) -> None:
        self.chamar("initialize")
        t = self.broker_falso("000001", "1", "x" * 500)
        r = self.chamar("tools/call", {"name": "executar", "arguments": {"script": "true"}})
        t.join()
        texto = r["result"]["content"][1]["text"]
        self.assertIn("truncada: 50 de 500", texto)
        self.assertIn(str(self.resultados / "000001" / "saida.txt"), texto)

    def test_numero_reservado_nao_colide(self) -> None:
        self.chamar("initialize")
        (self.pedidos / "000001.json").write_text("{}")
        t = self.broker_falso("000002", "0", "ok")
        r = self.chamar("tools/call", {"name": "executar", "arguments": {"script": "true"}})
        t.join()
        self.assertIn("pedido 000002", r["result"]["content"][0]["text"])

    def test_sem_broker_devolve_erro_depois_do_prazo(self) -> None:
        self.chamar("initialize")
        r = self.chamar("tools/call", {"name": "executar", "arguments": {"script": "true"}})
        self.assertTrue(r["result"]["isError"])
        self.assertIn("sem resultado", r["result"]["content"][0]["text"])

    def test_entradas_invalidas(self) -> None:
        self.chamar("initialize")
        self.assertTrue(self.chamar("tools/call", {"name": "executar", "arguments": {}})["result"]["isError"])
        self.assertIn("error", self.chamar("tools/call", {"name": "Bash", "arguments": {}}))
        self.assertEqual(self.chamar("metodo/inexistente")["error"]["code"], -32601)
        self.assertEqual(list(self.pedidos.iterdir()), [])


if __name__ == "__main__":
    unittest.main()
