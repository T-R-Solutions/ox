#!/usr/bin/env python3
"""Impressão digital dos componentes da auditoria e conferência da qualificação.

    impressao.py atual                       imprime a impressão atual (JSON)
    impressao.py conferir [QUALIFICACAO]     exit 0 só se a qualificação existe, foi completa
                                             (fases shell e claude) e a impressão é a mesma

Componentes: os arquivos do kit que entram na auditoria (bin/, auditor/, imagem/,
regras-inclusao.json), o digest da imagem-base, o SHA256SUMS dos .deb, o binário do Claude Code,
os binários cargo/rustc do toolchain e o arranjo (kit em <ox>/tools/auditor, sem Git aninhado). Mudou qualquer um, a bateria de isolamento tem de rodar de
novo antes de uma auditoria (bin/auditar.sh recusa começar).
"""

from __future__ import annotations

import hashlib
import json
import os
import sys
from pathlib import Path

KIT = Path(os.environ.get("OX_AUDITORIA_KIT", Path(__file__).resolve().parent.parent))
PADROES = ("bin/*.py", "bin/*.sh", "auditor/*", "imagem/*", "regras-inclusao.json")


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for bloco in iter(lambda: fh.read(1 << 20), b""):
            h.update(bloco)
    return h.hexdigest()


def caminho_claude() -> Path:
    if os.environ.get("OX_AUDITORIA_CLAUDE"):
        return Path(os.environ["OX_AUDITORIA_CLAUDE"])
    return (Path.home() / ".local/bin/claude").resolve()


def caminho_rust() -> Path:
    return Path(os.environ.get("OX_AUDITORIA_RUST",
                               Path.home() / ".rustup/toolchains/1.99.1-x86_64-unknown-linux-gnu"))


def arranjo() -> dict:
    """Onde o kit está: dentro do Ox (tools/auditor) e sem Git próprio (ADR isolamento-do-auditor)."""
    ox = KIT.parent.parent
    no_ox = KIT.parent.name == "tools" and (ox / "sdd").is_dir()
    return {"ox": str(ox) if no_ox else None, "kit": KIT.relative_to(ox).as_posix() if no_ox else str(KIT),
            "git_aninhado": (KIT / ".git").exists()}


def atual() -> dict:
    kit = {}
    for padrao in PADROES:
        for p in sorted(KIT.glob(padrao)):
            if p.is_file() and not p.is_symlink():
                kit[p.relative_to(KIT).as_posix()] = sha256(p)
    debs = KIT / "cache" / "debs" / "SHA256SUMS"
    claude, rust = caminho_claude(), caminho_rust()
    return {
        "kit": kit,
        "base": (KIT / "imagem" / "base.txt").read_text(encoding="utf-8").strip(),
        "debs_sha256sums": sha256(debs) if debs.is_file() else None,
        "claude": sha256(claude) if claude.is_file() else None,
        "rust": {n: sha256(rust / "bin" / n) if (rust / "bin" / n).is_file() else None for n in ("cargo", "rustc")},
        "arranjo": arranjo(),
    }


def conferir(qualificacao: Path) -> list[str]:
    if not qualificacao.is_file() or qualificacao.is_symlink():
        return [f"kit não qualificado: {qualificacao} ausente (rode bin/isolamento.sh)"]
    try:
        dados = json.loads(qualificacao.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return [f"qualificação ilegível: {qualificacao}"]
    problemas = []
    if dados.get("fases") != ["shell", "claude"] or dados.get("resultado") != "PASS":
        problemas.append("a qualificação não cobre as duas fases com PASS")
    registrada, agora = dados.get("impressao") or {}, atual()
    for chave in sorted(set(registrada) | set(agora)):
        if registrada.get(chave) != agora.get(chave):
            problemas.append(f"componente mudou desde a qualificação: {chave}")
    return problemas


def main(argv: list[str]) -> int:
    if argv[:1] == ["atual"]:
        print(json.dumps(atual(), indent=2, ensure_ascii=False))
        return 0
    if argv[:1] == ["conferir"]:
        problemas = conferir(Path(argv[1]) if len(argv) > 1 else KIT / "qualificacao.json")
        for p in problemas:
            print(f"qualificação: {p}", file=sys.stderr)
        return 1 if problemas else 0
    print(__doc__, file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
