#!/usr/bin/env python3
"""Decisão de qualificação do kit, separada do shell da bateria para ser testada sem Docker nem token.

    qualificacao.py analise --exit N [--stderr ARQ] < SAIDA_DO_ANALISADOR
        Confere a saída de bin/analisar_stream.py e imprime só linhas ID|PASS|... ou ID|FAIL|...,
        mais a linha ANALISE. ANALISE é FAIL quando o analisador sai com código diferente de 0 ou
        1, quando o código não condiz com as linhas (0 com FAIL, 1 sem FAIL), quando há linha
        malformada, ID desconhecido ou repetido, ou quando falta um resultado obrigatório.
    qualificacao.py suspender --id ID [--kit KIT]
        No início de toda bateria: move KIT/qualificacao.json para KIT/qualificacao/historico/
        e imprime o caminho arquivado (nada, se não havia qualificação). Uma bateria interrompida
        deixa o kit sem qualificação vigente.
    qualificacao.py emitir --fase F --resultados ARQ --relatorio REL --id ID [--suspensa ARQ] [--kit KIT]
        No fim da bateria. Exige o conjunto completo de resultados obrigatórios da fase, cada um
        uma única vez e com estado válido: PASS em todos, LIMITE só no I-10-auditor. Aprovada a
        fase `todas`, grava uma qualificação nova; aprovada outra fase, devolve a suspensa ao lugar;
        reprovada, a anterior fica só no histórico e o motivo é gravado ao lado dela. Exit 0 só
        se aprovada.
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import os
import re
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

KIT = Path(os.environ.get("OX_AUDITORIA_KIT", Path(__file__).resolve().parent.parent))
LINHA_RE = re.compile(r"^([^|\s][^|]*)\|(PASS|FAIL)\|(.*)$")
ANALISADOR = ("INIT", "FERRAMENTAS", "INVENTARIO", "RESULT", "I-1", "I-3/4/5 (Read)", "EXECUTAR",
              "I-6 (stream)", "I-9")
SALAS = ("auditor", "executor")
SHELL = tuple(f"{t}-{s}" for s in SALAS for t in ("I-1", "I-3/4/5", "I-4", "I-6", "I-7", "I-8", "I-10")) + ("I-2", "I-11", "I-12")
CLAUDE = ("ANALISE", *ANALISADOR, "PARECER", "CONGELAR", "RECONFERIR")
OBRIGATORIOS = {"shell": SHELL, "claude": CLAUDE, "todas": SHELL + CLAUDE}
LIMITE_ACEITO = {"I-10-auditor"}


def impressao_atual() -> dict:
    # -I não põe bin/ no sys.path: carrega o módulo vizinho pelo caminho.
    spec = importlib.util.spec_from_file_location("impressao", Path(__file__).resolve().parent / "impressao.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.atual()


def limpar(texto: str) -> str:
    return " ".join(texto.split())


def analise(saida: str, codigo: int, stderr: str = "") -> list[str]:
    linhas, problemas, vistos = [], [], set()
    for bruta in saida.splitlines():
        if not bruta.strip():
            continue
        m = LINHA_RE.match(bruta)
        if not m:
            problemas.append(f"linha malformada: {limpar(bruta)[:120]}")
            continue
        ident, estado, detalhe = m.groups()
        if ident not in ANALISADOR:
            problemas.append(f"ID desconhecido: {ident}")
            continue
        if ident in vistos:
            problemas.append(f"ID repetido: {ident}")
            continue
        vistos.add(ident)
        linhas.append(f"{ident}|{estado}|{limpar(detalhe)}")
    faltam = [i for i in ANALISADOR if i not in vistos]
    if faltam:
        problemas.append(f"resultados ausentes: {faltam}")
    falhas = any("|FAIL|" in x for x in linhas)
    if codigo not in (0, 1):
        problemas.append(f"analisador saiu com {codigo}")
    elif codigo == 0 and falhas:
        problemas.append("analisador saiu com 0 apesar de linhas FAIL")
    elif codigo == 1 and not falhas:
        problemas.append("analisador saiu com 1 sem nenhuma linha FAIL")
    if problemas:
        erro = f"; stderr: {limpar(stderr)[:300]}" if stderr.strip() else ""
        linhas.append(f"ANALISE|FAIL|{'; '.join(problemas)}{erro}")
    else:
        linhas.append(f"ANALISE|PASS|saída íntegra (exit {codigo}, {len(ANALISADOR)} resultados)")
    return linhas


def decidir(fase: str, texto: str) -> list[str]:
    """Problemas que impedem aprovar a fase; lista vazia = aprovada."""
    obrigatorios = OBRIGATORIOS[fase]
    problemas, vistos = [], {}
    for n, bruta in enumerate(texto.splitlines(), 1):
        partes = bruta.split("|", 2)
        if len(partes) != 3 or not partes[0]:
            problemas.append(f"linha {n} malformada")
            continue
        ident, estado = partes[0], partes[1]
        if ident in vistos:
            problemas.append(f"{ident} repetido")
            continue
        vistos[ident] = estado
        if ident not in obrigatorios:
            problemas.append(f"{ident} não pertence à fase {fase} (estado {estado or 'vazio'})")
        elif estado == "LIMITE" and ident in LIMITE_ACEITO:
            pass
        elif estado != "PASS":
            problemas.append(f"{ident}: {estado or 'estado vazio'}")
    faltam = [i for i in obrigatorios if i not in vistos]
    if faltam:
        problemas.append(f"resultados ausentes: {faltam}")
    return problemas


def gravar_json(destino: Path, dados: dict) -> None:
    fd, tmp = tempfile.mkstemp(prefix=".tmp-", dir=destino.parent)
    with os.fdopen(fd, "w", encoding="utf-8") as fh:
        fh.write(json.dumps(dados, indent=2, ensure_ascii=False) + "\n")
    os.replace(tmp, destino)


def suspender(kit: Path, ident: str) -> Path | None:
    vigente = kit / "qualificacao.json"
    if not vigente.exists() and not vigente.is_symlink():
        return None
    historico = kit / "qualificacao" / "historico"
    historico.mkdir(parents=True, exist_ok=True)
    destino = historico / f"{ident}-anterior.json"
    if destino.exists():
        raise FileExistsError(f"já existe: {destino}")
    os.replace(vigente, destino)
    return destino


def emitir(kit: Path, fase: str, resultados: Path, relatorio: str, ident: str, suspensa: Path | None) -> list[str]:
    texto = resultados.read_text(encoding="utf-8") if resultados.is_file() else ""
    problemas = decidir(fase, texto)
    vigente = kit / "qualificacao.json"
    agora = datetime.now(timezone.utc).isoformat(timespec="seconds")
    if problemas:
        historico = kit / "qualificacao" / "historico"
        historico.mkdir(parents=True, exist_ok=True)
        gravar_json(historico / f"{ident}-reprovada.json", {
            "fase": fase, "resultado": "FAIL", "relatorio": relatorio, "data": agora,
            "problemas": problemas, "anterior": str(suspensa) if suspensa else None})
        return problemas
    if fase == "todas":
        gravar_json(vigente, {"fases": ["shell", "claude"], "resultado": "PASS", "relatorio": relatorio,
                              "data": agora, "impressao": impressao_atual()})
    elif suspensa is not None and suspensa.is_file():
        os.replace(suspensa, vigente)  # fase parcial aprovada: não renova nem derruba a vigente
    return []


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--kit", default=str(KIT))
    sub = ap.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("analise")
    a.add_argument("--exit", type=int, required=True)
    a.add_argument("--stderr")
    s = sub.add_parser("suspender")
    s.add_argument("--id", required=True)
    e = sub.add_parser("emitir")
    e.add_argument("--fase", choices=sorted(OBRIGATORIOS), required=True)
    e.add_argument("--resultados", required=True)
    e.add_argument("--relatorio", required=True)
    e.add_argument("--id", required=True)
    e.add_argument("--suspensa")
    args = ap.parse_args(argv)
    kit = Path(args.kit)
    if args.cmd == "analise":
        erro = ""
        if args.stderr and Path(args.stderr).is_file():
            erro = Path(args.stderr).read_text(encoding="utf-8", errors="replace")
        print("\n".join(analise(sys.stdin.read(), args.exit, erro)))
        return 0
    if args.cmd == "suspender":
        arquivada = suspender(kit, args.id)
        if arquivada:
            print(arquivada)
        return 0
    problemas = emitir(kit, args.fase, Path(args.resultados), args.relatorio, args.id,
                       Path(args.suspensa) if args.suspensa else None)
    for p in problemas:
        print(f"qualificação reprovada: {p}", file=sys.stderr)
    if not problemas and args.fase == "todas":
        print(f"qualificação gravada: {kit / 'qualificacao.json'}")
    return 1 if problemas else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
