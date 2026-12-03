#!/usr/bin/env python3
"""Congela a saída de uma rodada de auditoria e, opcionalmente, publica a cópia para o executor.

    congelar.py --task ID --rodada rN [--exec DIR] [--publicar OX] [--kit DIR]

Congelar copia EXEC/saida/ (parecer.md e verificacoes/), EXEC/transcricao.jsonl e o manifesto do
pacote para KIT/pareceres/ID/rN/, grava SHA256SUMS e deixa tudo somente leitura. Nunca
sobrescreve uma rodada congelada.

Publicar regenera OX/sdd/tasks/ID.review.md a partir de TODAS as rodadas congeladas, em ordem; o
arquivo publicado é derivado (pode ser regenerado), a fonte é o diretório congelado e seu hash.

Saídas: 0 sucesso; 2 entrada inválida (nada é escrito).
"""

from __future__ import annotations

import argparse
import json
import hashlib
import os
import re
import shutil
import stat
import subprocess  # nosec B404 - argv fixo, sem shell
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

KIT = Path(__file__).resolve().parent.parent
RODADA_RE = re.compile(r"^r([1-9][0-9]*)$")
ID_RE = re.compile(r"^[A-Z0-9][A-Z0-9-]*[0-9]{8}(-[0-9]+)?$")


class Invalido(Exception):
    pass


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def somente_leitura(root: Path) -> None:
    for dirpath, _, filenames in os.walk(root, topdown=False):
        for f in filenames:
            Path(dirpath, f).chmod(0o444)
        Path(dirpath).chmod(0o555)


def so_regulares(raiz: Path) -> None:
    """Recusa symlink e arquivo não regular: /saida é gravável pelo auditor, e um link levaria um
    arquivo do host para o parecer congelado e para a cópia publicada ao executor."""
    if raiz.is_symlink() or not raiz.is_dir():
        raise Invalido(f"saída ausente ou é symlink: {raiz}")
    for dirpath, dirnames, filenames in os.walk(raiz):
        for nome in dirnames + filenames:
            fp = Path(dirpath, nome)
            modo = fp.lstat().st_mode
            if stat.S_ISLNK(modo) or not (stat.S_ISREG(modo) or stat.S_ISDIR(modo)):
                raise Invalido(f"não é arquivo regular, não congelo: {fp}")


def segredos(env_file: Path) -> list[bytes]:
    """Valores do .env, lidos só para comparação em memória; nunca são impressos."""
    if not env_file.is_file():
        return []
    valores = []
    for linha in env_file.read_text(encoding="utf-8", errors="replace").splitlines():
        if "=" in linha and not linha.lstrip().startswith("#"):
            v = linha.split("=", 1)[1].strip().strip('"').strip("'")
            if len(v) >= 8:
                valores.append(v.encode())
    return valores


def sem_credencial(arquivos: list[Path], env_file: Path) -> None:
    """Uma injeção no material poderia levar o auditor a escrever o token no parecer, que seria
    publicado ao executor. Recusa congelar se algum arquivo contiver um valor do .env."""
    valores = segredos(env_file)
    for fp in arquivos:
        dados = fp.read_bytes()
        if any(v in dados for v in valores):
            raise Invalido(f"{fp} contém a credencial do .env; não congelo (valor não exibido)")


def conferir_pacote(exec_dir: Path, task: str) -> Path:
    """O parecer só é congelado junto do pacote que o produziu: manifesto presente, da mesma
    task, e pacote íntegro (empacotar.py verificar)."""
    manifesto = exec_dir / "pacote" / "auditor" / "manifesto.json"
    if manifesto.is_symlink() or not manifesto.is_file():
        raise Invalido(f"execução sem manifesto do pacote: {manifesto}")
    try:
        dados = json.loads(manifesto.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise Invalido(f"manifesto ilegível: {exc}") from exc
    if dados.get("task") != task:
        raise Invalido(f"manifesto é da task {dados.get('task')!r}, não de {task}")
    r = subprocess.run([sys.executable, "-I", str(KIT / "bin" / "empacotar.py"), "verificar",  # nosec B603
                        str(exec_dir / "pacote")], capture_output=True, text=True, check=False)
    if r.returncode != 0:
        raise Invalido("pacote da execução não confere com o manifesto:\n" + r.stdout.strip())
    return manifesto


def congelar(kit: Path, task: str, rodada: str, exec_dir: Path, env_file: Path) -> Path:
    saida = exec_dir / "saida"
    parecer = saida / "parecer.md"
    manifesto = conferir_pacote(exec_dir, task)
    so_regulares(saida)
    sem_credencial([q for q in saida.rglob("*") if q.is_file()]
                   + [q for q in (exec_dir / "transcricao.jsonl",) if q.is_file() and not q.is_symlink()],
                   env_file)
    if not parecer.is_file() or not parecer.read_text(encoding="utf-8", errors="replace").strip():
        raise Invalido(f"parecer ausente ou vazio: {parecer}")
    dest = kit / "pareceres" / task / rodada
    if dest.exists():
        raise Invalido(f"rodada já congelada, não sobrescrevo: {dest}")
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = Path(tempfile.mkdtemp(prefix=f".{rodada}-", dir=dest.parent))
    try:
        shutil.copytree(saida, tmp, dirs_exist_ok=True, symlinks=False)
        for extra, nome in ((exec_dir / "transcricao.jsonl", "transcricao.jsonl"),
                            (exec_dir / "pacote" / "auditor" / "manifesto.json", "manifesto.json")):
            if extra.is_file() and not extra.is_symlink():
                shutil.copyfile(extra, tmp / nome)
        (tmp / "congelado_em.txt").write_text(
            datetime.now(timezone.utc).isoformat(timespec="seconds") + "\n", encoding="utf-8")
        qualificacao = kit / "qualificacao.json"
        vinculo = {"task": task, "rodada": rodada, "manifesto_sha256": sha256(manifesto),
                   "qualificacao_sha256": sha256(qualificacao) if qualificacao.is_file() else None}
        (tmp / "vinculo.json").write_text(json.dumps(vinculo, indent=2) + "\n", encoding="utf-8")
        linhas = []
        for p in sorted(q for q in tmp.rglob("*") if q.is_file()):
            linhas.append(f"{sha256(p)}  {p.relative_to(tmp).as_posix()}\n")
        (tmp / "SHA256SUMS").write_text("".join(linhas), encoding="utf-8")
        somente_leitura(tmp)
        tmp.chmod(0o755)
        os.rename(tmp, dest)
        dest.chmod(0o555)
    except BaseException:
        for dirpath, _, filenames in os.walk(tmp):
            Path(dirpath).chmod(0o755)
            for f in filenames:
                Path(dirpath, f).chmod(0o644)
        shutil.rmtree(tmp, ignore_errors=True)
        raise
    return dest


def conferir_rodada(r: Path, task: str) -> None:
    """Antes de publicar ou reutilizar: SHA256SUMS confere, nada a mais, vínculo com a task."""
    somas = r / "SHA256SUMS"
    if somas.is_symlink() or not somas.is_file():
        raise Invalido(f"rodada sem SHA256SUMS: {r}")
    esperado = {}
    for linha in somas.read_text(encoding="utf-8").splitlines():
        h, _, nome = linha.partition("  ")
        esperado[nome] = h
    presentes = {q.relative_to(r).as_posix() for q in r.rglob("*")
                 if (q.is_file() or q.is_symlink()) and q.name != "SHA256SUMS"}
    if presentes != set(esperado):
        raise Invalido(f"rodada {r.name}: arquivos diferentes do SHA256SUMS")
    for nome, h in esperado.items():
        fp = r / nome
        if fp.is_symlink() or sha256(fp) != h:
            raise Invalido(f"rodada {r.name}: {nome} não confere com o SHA256SUMS")
    vinculo = json.loads((r / "vinculo.json").read_text(encoding="utf-8")) if "vinculo.json" in esperado else {}
    if vinculo.get("task") != task or vinculo.get("rodada") != r.name:
        raise Invalido(f"rodada {r.name}: vínculo ausente ou de outra task/rodada")


def rebaixar_titulos(texto: str) -> str:
    """Desce dois níveis os títulos Markdown fora de blocos cercados."""
    out, cercado = [], False
    for linha in texto.splitlines():
        if linha.lstrip().startswith("```"):
            cercado = not cercado
        out.append("##" + linha if (not cercado and re.match(r"^#{1,4} ", linha)) else linha)
    return "\n".join(out) + "\n"


def publicar(kit: Path, task: str, ox: Path) -> Path:
    destino_dir = ox / "sdd" / "tasks"
    if not destino_dir.is_dir():
        raise Invalido(f"checkout sem sdd/tasks/: {ox}")
    # O checkout é do executor: um symlink em sdd/, sdd/tasks/ ou no próprio arquivo faria o
    # mantenedor sobrescrever outro arquivo (por exemplo, as instruções do auditor no kit).
    for parte in (ox / "sdd", destino_dir):
        if parte.is_symlink():
            raise Invalido(f"symlink no caminho de publicação, não publico: {parte}")
    if ox.resolve() not in destino_dir.resolve().parents:
        raise Invalido(f"sdd/tasks/ fora do checkout: {destino_dir.resolve()}")
    raiz = kit / "pareceres" / task
    rodadas = sorted((p for p in raiz.iterdir() if RODADA_RE.match(p.name) and (p / "parecer.md").is_file()),
                     key=lambda p: int(p.name[1:])) if raiz.is_dir() else []
    if not rodadas:
        raise Invalido(f"nenhuma rodada congelada em {raiz}")
    partes = [f"# {task} — Parecer externo\n\n",
              "Cópia publicada pelo mantenedor a partir das rodadas congeladas da auditoria "
              "independente. A fonte é o diretório congelado e o SHA-256 de cada rodada; este "
              "arquivo é regenerado a cada publicação e não deve ser editado.\n"]
    for r in rodadas:
        conferir_rodada(r, task)
        quando = (r / "congelado_em.txt").read_text(encoding="utf-8").strip()[:10]
        partes.append(f"\n## Revisão {r.name} — {quando}\n\n"
                      f"Parecer congelado: `pareceres/{task}/{r.name}/parecer.md` · "
                      f"SHA-256 `{sha256(r / 'parecer.md')}`\n\n")
        partes.append(rebaixar_titulos((r / "parecer.md").read_text(encoding="utf-8")))
    destino = destino_dir / f"{task}.review.md"
    if destino.is_symlink() or (destino.exists() and not destino.is_file()):
        raise Invalido(f"destino não é arquivo regular, não publico: {destino}")
    fd, tmp_name = tempfile.mkstemp(prefix=f".{task}.review-", dir=destino_dir)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            fh.write("".join(partes))
        os.chmod(tmp_name, 0o644)
        os.replace(tmp_name, destino)
    except BaseException:
        Path(tmp_name).unlink(missing_ok=True)
        raise
    return destino


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--task", required=True)
    ap.add_argument("--rodada", help="rN a congelar; omita para só publicar")
    ap.add_argument("--exec", dest="exec_dir")
    ap.add_argument("--publicar", metavar="OX")
    ap.add_argument("--kit", default=str(KIT))
    args = ap.parse_args(argv)
    kit = Path(args.kit).resolve()
    try:
        if not ID_RE.match(args.task):
            raise Invalido(f"ID de task inválido: {args.task}")
        if args.rodada is None and not args.publicar:
            raise Invalido("informe --rodada, --publicar ou ambos")
        if args.rodada is not None:
            if not RODADA_RE.match(args.rodada):
                raise Invalido(f"rodada inválida: {args.rodada} (use r1, r2, …)")
            exec_dir = Path(args.exec_dir) if args.exec_dir else kit / "execucoes" / f"{args.task}-{args.rodada}"
            env_file = Path(os.environ.get("OX_AUDITORIA_ENV", kit / ".env"))
            dest = congelar(kit, args.task, args.rodada, exec_dir, env_file)
            print(f"congelado: {dest}")
            print(f"parecer SHA-256: {sha256(dest / 'parecer.md')}")
        if args.publicar:
            print(f"publicado: {publicar(kit, args.task, Path(args.publicar).resolve())}")
    except Invalido as exc:
        print(f"erro: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
