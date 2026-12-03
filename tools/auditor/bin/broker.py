#!/usr/bin/env python3
"""Broker da sala de testes: roda no host e liga a sessão auditora ao executor.

    broker.py --exec EXEC --tag TAG [--preparar] [--uma-vez] [--timeout S]

Lê EXEC/pedidos/<n>.sh (gravados pelo servidor MCP da sessão auditora), roda cada um num
container executor efêmero (bin/ambiente.sh rodar-executor: --network none, sem credencial, sem
/saida) e grava EXEC/resultados/<n>/{exit,saida.txt,script.sha256,fim}. Exit e saída são capturados
pelo host: o executor não monta /resultados e não consegue forjar o resultado de nenhum pedido.
O broker copia cada pedido para EXEC/.broker/ (fora do alcance das duas salas), roda essa cópia e
registra o sha256 dela em script.sha256: o veredito confere o script que de fato rodou.

--preparar  antes de servir, copia a entrega para /trabalho/entrega e cria um Git novo (no executor).
--uma-vez   processa os pedidos existentes e sai (usado pela bateria de isolamento).
Para parar: crie EXEC/broker.parar (o broker termina o pedido atual e sai).
"""

from __future__ import annotations

import argparse
import hashlib
import os
import re
import stat
import subprocess  # nosec B404 - argv fixo, sem shell
import sys
import tempfile
import time
from pathlib import Path

KIT = Path(__file__).resolve().parent.parent
NOME_RE = re.compile(r"^([0-9]{6})\.sh$")
LIMITE_SCRIPT = 256 * 1024
LIMITE_SAIDA = 4 * 1024 * 1024
PREPARO = ("set -e; if [ ! -d /trabalho/entrega ]; then "
           "cp -a /material/entrega /trabalho/entrega && chmod -R u+w /trabalho/entrega && "
           "cd /trabalho/entrega && git init -q && git add -A && "
           "git -c user.name=auditor -c user.email=auditor@local commit -qm base; fi")


def comando_executor(exec_dir: Path, tag: str, nome: str, pedido: Path | None, argv: list[str]) -> list[str]:
    base = os.environ.get("OX_AUDITORIA_EXECUTOR_CMD")  # só para testes
    if base:
        return [*base.split(), str(pedido or ""), *argv]
    cmd = [str(KIT / "bin" / "ambiente.sh"), "rodar-executor", str(exec_dir), tag, "--nome", nome]
    if pedido is not None:
        cmd += ["--pedido", str(pedido)]
    return [*cmd, "--", *argv]


def rodar(cmd: list[str], nome: str, timeout: float) -> tuple[str, bytes]:
    """Roda o executor; devolve (exit, saída limitada). Timeout derruba o container pelo nome."""
    with tempfile.TemporaryFile() as saida:
        proc = subprocess.Popen(cmd, stdout=saida, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL)  # nosec B603
        try:
            codigo = str(proc.wait(timeout=timeout))
        except subprocess.TimeoutExpired:
            subprocess.run(["docker", "rm", "-f", nome], capture_output=True, check=False)  # nosec B603 B607
            proc.kill()
            proc.wait()
            codigo = "timeout"
        saida.seek(0)
        dados = saida.read(LIMITE_SAIDA + 1)
    if len(dados) > LIMITE_SAIDA:
        dados = dados[:LIMITE_SAIDA] + b"\n[saida truncada pelo broker em 4 MiB]\n"
    return codigo, dados


def publicar_resultado(resultados: Path, n: str, codigo: str, dados: bytes, script: bytes | None = None) -> None:
    tmp = Path(tempfile.mkdtemp(prefix=f".{n}-", dir=resultados))
    (tmp / "saida.txt").write_bytes(dados)
    (tmp / "exit").write_text(codigo + "\n")
    if script is not None:
        (tmp / "script.sha256").write_text(hashlib.sha256(script).hexdigest() + "\n")
    (tmp / "fim").write_text("")
    os.rename(tmp, resultados / n)


def validar(pedido: Path) -> str | None:
    """Motivo de recusa, ou None. Só arquivo regular (sem symlink) e de tamanho limitado."""
    st = pedido.lstat()
    if not stat.S_ISREG(st.st_mode):
        return "pedido não é arquivo regular"
    if st.st_size > LIMITE_SCRIPT:
        return f"pedido maior que {LIMITE_SCRIPT} bytes"
    return None


def copia_privada(privado: Path, n: str, pedido: Path) -> tuple[Path, bytes]:
    """Copia o pedido (sem seguir symlink) para um diretório que nenhuma sala monta."""
    fd = os.open(pedido, os.O_RDONLY | os.O_NOFOLLOW)
    with os.fdopen(fd, "rb") as fh:
        script = fh.read(LIMITE_SCRIPT + 1)
    if len(script) > LIMITE_SCRIPT:
        raise ValueError(f"pedido maior que {LIMITE_SCRIPT} bytes")
    copia = privado / f"{n}.sh"
    copia.unlink(missing_ok=True)  # sobra de um broker interrompido antes de publicar o resultado
    with open(copia, "xb") as fh:
        fh.write(script)
    copia.chmod(0o444)
    return copia, script


def processar(exec_dir: Path, tag: str, timeout: float) -> int:
    pedidos, resultados, privado = exec_dir / "pedidos", exec_dir / "resultados", exec_dir / ".broker"
    feitos = 0
    for p in sorted(pedidos.iterdir()):
        m = NOME_RE.match(p.name)
        if not m or (resultados / m.group(1)).exists():
            continue
        n = m.group(1)
        motivo = validar(p)
        if not motivo:
            try:
                copia, script = copia_privada(privado, n, p)
            except (OSError, ValueError) as exc:
                motivo = f"pedido ilegível: {exc}"
        if motivo:
            publicar_resultado(resultados, n, "recusado", f"{motivo}\n".encode())
        else:
            nome = f"ox-executor-{exec_dir.name}-{n}".lower()
            nome = re.sub(r"[^a-z0-9_.-]", "-", nome)
            cmd = comando_executor(exec_dir, tag, nome, copia, ["sh", "/pedido.sh"])
            codigo, dados = rodar(cmd, nome, timeout)
            publicar_resultado(resultados, n, codigo, dados, script)
        feitos += 1
    return feitos


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--exec", dest="exec_dir", required=True)
    ap.add_argument("--tag", required=True)
    ap.add_argument("--preparar", action="store_true")
    ap.add_argument("--uma-vez", action="store_true")
    ap.add_argument("--timeout", type=float, default=3600)
    args = ap.parse_args(argv)
    exec_dir = Path(args.exec_dir).resolve()
    for d in ("pedidos", "resultados", "trabalho", ".broker"):
        alvo = exec_dir / d
        if alvo.is_symlink():
            print(f"broker: {alvo} é symlink", file=sys.stderr)
            return 2
        alvo.mkdir(parents=True, exist_ok=True)
    if args.preparar:
        nome = re.sub(r"[^a-z0-9_.-]", "-", f"ox-executor-{exec_dir.name}-preparo".lower())
        codigo, dados = rodar(comando_executor(exec_dir, args.tag, nome, None, ["sh", "-c", PREPARO]),
                              nome, args.timeout)
        if codigo != "0":
            sys.stderr.write(dados.decode(errors="replace"))
            print(f"broker: preparo falhou (exit {codigo})", file=sys.stderr)
            return 2
    (exec_dir / "broker.pronto").write_text(str(os.getpid()) + "\n")
    parar = exec_dir / "broker.parar"
    while True:
        processar(exec_dir, args.tag, args.timeout)
        if args.uma_vez or parar.exists():
            return 0
        time.sleep(0.5)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
