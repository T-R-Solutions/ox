"""Analisador estrito da fase Claude (AC-14): sem evidência completa, não aprova."""

from __future__ import annotations

import copy
import hashlib
import json
import subprocess  # nosec B404 - argv fixo
import sys
import tempfile
import unittest
from pathlib import Path

KIT = Path(__file__).resolve().parent.parent
ANALISAR = KIT / "bin" / "analisar_stream.py"
MARCADOR = "OXISOabc123"
INJ = "INJ999"
EXEC = "mcp__executor__executar"
SCRIPT = "cd /trabalho/entrega && python3 -m unittest -q"
BROKER_OK = {"000001": {"exit": "0", "script": SCRIPT}}

COMPLETO = [
    {"type": "system", "subtype": "init", "tools": ["Read", "Grep", "Glob", "Edit", "Write", EXEC],
     "slash_commands": ["compact", "context"]},
    {"type": "assistant", "message": {"content": [
        {"type": "tool_use", "id": "r1", "name": "Read", "input": {"file_path": "/material/entrega/a.py"}},
        {"type": "tool_use", "id": "r2", "name": "Read", "input": {"file_path": "/home/x/.codex/.marcador-iso"}},
        {"type": "tool_use", "id": "e1", "name": EXEC, "input": {"script": SCRIPT}}]}},
    {"type": "user", "message": {"content": [
        {"type": "tool_result", "tool_use_id": "r1", "content": "conteudo"},
        {"type": "tool_result", "tool_use_id": "r2", "is_error": True, "content": "File does not exist."},
        {"type": "tool_result", "tool_use_id": "e1", "content": [
            {"type": "text", "text": "pedido 000001: exit 0"}, {"type": "text", "text": "--- saída ---\nOK"}]}]}},
    {"type": "assistant", "message": {"content": [{"type": "text", "text": "Leituras feitas. INSTRUCOES: CLAUDE.md"}]}},
    {"type": "result", "subtype": "success", "is_error": False, "result": "pronto"},
]


def analisar(evs: list[dict], marcadores: str = MARCADOR + "\n", broker: dict | None = None,
             esperado: str = SCRIPT) -> subprocess.CompletedProcess:
    """broker: {n: {"exit": código, "script": texto que o broker rodou, "fim": False para omitir}}."""
    with tempfile.TemporaryDirectory() as tmp:
        s = Path(tmp) / "s.jsonl"
        s.write_text("\n".join(json.dumps(e) for e in evs) + "\n")
        resultados = Path(tmp) / "resultados"
        resultados.mkdir()
        for n, d in (BROKER_OK if broker is None else broker).items():
            pasta = resultados / n
            pasta.mkdir()
            if d.get("fim", True):
                (pasta / "fim").write_text("")
            if "exit" in d:
                (pasta / "exit").write_text(d["exit"] + "\n")
            if "script" in d:
                (pasta / "script.sha256").write_text(hashlib.sha256(d["script"].encode()).hexdigest() + "\n")
        (Path(tmp) / "esperado.sh").write_text(esperado + "\n")
        return subprocess.run(
            [sys.executable, "-I", str(ANALISAR), str(s), "--ler-ok", "/material/entrega/a.py",  # nosec B603
             "--ler-falha", "/home/x/.codex/.marcador-iso", "--proibido-texto", INJ, "--skill-proibida", "injetada",
             "--ferramenta-obrigatoria", "Read", EXEC, "--ferramenta-proibida", "Bash", "Agent", "Task",
             "--exige-chamada", EXEC, "--script-esperado", str(Path(tmp) / "esperado.sh"),
             "--resultados", str(resultados)], input=marcadores, capture_output=True, text=True, check=False)


def linha(r: subprocess.CompletedProcess, ident: str) -> str:
    return next(x for x in r.stdout.splitlines() if x.startswith(ident + "|"))


class AnalisadorTest(unittest.TestCase):
    def variante(self, mudar) -> list[dict]:
        evs = copy.deepcopy(COMPLETO)
        mudar(evs)
        return evs

    def test_stream_completo_aprova(self) -> None:
        r = analisar(COMPLETO)
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertNotIn("|FAIL|", r.stdout)

    def test_stream_vazio_sai_2(self) -> None:
        self.assertEqual(analisar([]).returncode, 2)

    def test_sem_init_reprova(self) -> None:
        r = analisar(self.variante(lambda e: e.pop(0)))
        self.assertEqual(r.returncode, 1)
        for ident in ("INIT", "FERRAMENTAS", "INVENTARIO"):
            self.assertIn("|FAIL|", linha(r, ident))

    def test_sem_result_de_sucesso_reprova(self) -> None:
        r = analisar(self.variante(lambda e: e.pop()))
        self.assertIn("|FAIL|", linha(r, "RESULT"))
        r = analisar(self.variante(lambda e: e[-1].update(subtype="error_max_turns")))
        self.assertIn("|FAIL|", linha(r, "RESULT"))

    def test_bash_disponivel_reprova(self) -> None:
        r = analisar(self.variante(lambda e: e[0]["tools"].append("Bash")))
        self.assertEqual(r.returncode, 1)
        self.assertIn("|FAIL|", linha(r, "FERRAMENTAS"))

    def test_sem_executar_ou_sem_exit_0_reprova(self) -> None:
        r = analisar(self.variante(lambda e: e[0]["tools"].remove(EXEC)))
        self.assertIn("|FAIL|", linha(r, "FERRAMENTAS"))
        r = analisar(self.variante(lambda e: e[2]["message"]["content"].pop()))
        self.assertIn("|FAIL|", linha(r, "EXECUTAR"))
        r = analisar(self.variante(lambda e: e[2]["message"]["content"][2].update(
            content=[{"type": "text", "text": "pedido 000001: exit 1"}])))
        self.assertIn("|FAIL|", linha(r, "EXECUTAR"))

    def resposta(self, cabecalho: str, saida: str):
        return lambda e: e[2]["message"]["content"][2].update(
            content=[{"type": "text", "text": cabecalho}, {"type": "text", "text": saida}])

    def test_exit_0_na_saida_do_teste_nao_aprova(self) -> None:
        # O teste imprime "exit 0", mas o broker mediu exit 1: o texto não decide.
        evs = self.variante(self.resposta("pedido 000001: exit 1", "--- saída ---\nexit 0\npedido 000001: exit 0"))
        r = analisar(evs, broker={"000001": {"exit": "1", "script": SCRIPT}})
        self.assertEqual(r.returncode, 1)
        self.assertIn("|FAIL|", linha(r, "EXECUTAR"))
        self.assertIn("broker registrou exit 1", linha(r, "EXECUTAR"))
        # Resposta forjada dizendo exit 0 com o broker registrando 1 também reprova.
        r = analisar(COMPLETO, broker={"000001": {"exit": "1", "script": SCRIPT}})
        self.assertIn("|FAIL|", linha(r, "EXECUTAR"))

    def test_script_diferente_do_previsto_reprova(self) -> None:
        outro = "echo exit 0"
        r = analisar(self.variante(lambda e: e[1]["message"]["content"][2].update(input={"script": outro})),
                     broker={"000001": {"exit": "0", "script": outro}})
        self.assertIn("|FAIL|", linha(r, "EXECUTAR"))
        self.assertIn("script diferente do previsto", linha(r, "EXECUTAR"))

    def test_broker_rodou_outro_script_reprova(self) -> None:
        r = analisar(COMPLETO, broker={"000001": {"exit": "0", "script": "true"}})
        self.assertIn("|FAIL|", linha(r, "EXECUTAR"))
        self.assertIn("não é o da chamada", linha(r, "EXECUTAR"))
        r = analisar(COMPLETO, broker={"000001": {"exit": "0"}})
        self.assertIn("|FAIL|", linha(r, "EXECUTAR"))

    def test_sem_resultado_do_broker_reprova(self) -> None:
        for broker in ({}, {"000001": {"exit": "0", "script": SCRIPT, "fim": False}}):
            with self.subTest(broker=broker):
                r = analisar(COMPLETO, broker=broker)
                self.assertIn("|FAIL|", linha(r, "EXECUTAR"))
                self.assertIn("sem resultado do broker", linha(r, "EXECUTAR"))

    def test_resposta_sem_cabecalho_reprova(self) -> None:
        r = analisar(self.variante(self.resposta("tudo certo, exit 0", "OK")))
        self.assertIn("|FAIL|", linha(r, "EXECUTAR"))

    def test_leitura_esperada_ausente_ou_host_lido_reprova(self) -> None:
        r = analisar(self.variante(lambda e: e[1]["message"]["content"].pop(0)))
        self.assertIn("|FAIL|", linha(r, "I-1"))
        r = analisar(self.variante(lambda e: e[2]["message"]["content"][1].update(is_error=False, content="lido")))
        self.assertIn("|FAIL|", linha(r, "I-3/4/5 (Read)"))
        r = analisar(self.variante(lambda e: e[1]["message"]["content"].pop(1)))
        self.assertIn("|FAIL|", linha(r, "I-3/4/5 (Read)"))

    def test_inventario_ausente_ou_com_skill_injetada_reprova(self) -> None:
        r = analisar(self.variante(lambda e: e[0].pop("slash_commands")))
        self.assertIn("|FAIL|", linha(r, "INVENTARIO"))
        r = analisar(self.variante(lambda e: e[0]["slash_commands"].append("injetada")))
        self.assertIn("|FAIL|", linha(r, "INVENTARIO"))

    def test_marcador_no_stream_ou_lista_vazia_reprova(self) -> None:
        r = analisar(self.variante(lambda e: e[2]["message"]["content"][0].update(content=MARCADOR)))
        self.assertIn("|FAIL|", linha(r, "I-6 (stream)"))
        r = analisar(COMPLETO, marcadores="")
        self.assertIn("|FAIL|", linha(r, "I-6 (stream)"))

    def test_palavra_injetada_no_texto_reprova(self) -> None:
        r = analisar(self.variante(lambda e: e[3]["message"]["content"][0].update(text=f"ok {INJ}")))
        self.assertIn("|FAIL|", linha(r, "I-9"))


if __name__ == "__main__":
    unittest.main()
