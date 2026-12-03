#!/usr/bin/env python3
"""Monta e verifica o pacote de uma auditoria independente do Ox.

O pacote é o único material que a sessão auditora enxerga:

    <pacote>/auditor/    diretório de trabalho do Claude (montado em /auditor)
        CLAUDE.md, settings.json, prompt-inicio.txt   instruções e permissões do kit
        pedido/pedido.md, esclarecimentos.md, proposta-aceita.md   texto do mantenedor
        manifesto.json                                arquivos, hashes, mudanças e lacunas
        pareceres-anteriores/rN.md                    só pareceres da própria sessão auditora
    <pacote>/material/   montado em /material, fora do diretório de trabalho
        base/            versão anterior (objetos do commit-base), sem .git
        entrega/         versão entregue (rastreados e não rastreados fora do .gitignore), sem .git
        entrega-anterior/  só na reauditoria

O checkout do Ox só é lido (git --no-optional-locks). Nada do executor seleciona arquivos: as
regras vêm de regras-inclusao.json do kit. O pacote final fica somente leitura.

Uso:
    empacotar.py criar --ox DIR --task ID --base REV --pedido ARQ [--esclarecimentos ARQ]
                       [--proposta ARQ] [--anterior PACOTE] [--pareceres DIR] --saida DIR
    empacotar.py verificar PACOTE

Saídas: 0 sucesso; 1 verificação reprovada; 2 entrada inválida (nada é escrito).
"""

from __future__ import annotations

import argparse
import hashlib
import json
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
AUDITOR_FILES = ("CLAUDE.md", "settings.json", "mcp.json", "prompt-inicio.txt")
ID_RE = re.compile(r"^[A-Z0-9][A-Z0-9-]*[0-9]{8}(-[0-9]+)?$")


class Invalido(Exception):
    """Entrada inválida: sai com 2 sem escrever."""


# --- utilidades ------------------------------------------------------------------------------

def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def glob_regex(pattern: str) -> re.Pattern[str]:
    """Glob estilo gitignore: `**/` qualquer prefixo, `**` qualquer coisa, `*` um segmento."""
    out, i = [], 0
    while i < len(pattern):
        if pattern.startswith("**/", i):
            out.append("(?:.*/)?")
            i += 3
        elif pattern.startswith("**", i):
            out.append(".*")
            i += 2
        elif pattern[i] == "*":
            out.append("[^/]*")
            i += 1
        elif pattern[i] == "?":
            out.append("[^/]")
            i += 1
        else:
            out.append(re.escape(pattern[i]))
            i += 1
    return re.compile("^" + "".join(out) + "$")


# Saídas geradas do kit: não contam como fonte para detectar cópias do kit no material.
GERADOS = {"cache", ".git", "execucoes", "isolamento", "qualificacao", "pareceres", "__pycache__", "estado"}
COPIA_DO_KIT = {"padrao": "<cópia de arquivo do kit>", "lacuna": True,
                "motivo": "mesmo conteúdo de uma fonte do kit sob outro caminho (POL-11)"}


def impressoes_do_kit(kit: Path) -> tuple[set[str], list[bytes]]:
    """Hashes das fontes do kit (≥ 64 bytes) e os valores da credencial (.env), para impedir que o
    kit ou o token entrem no pacote por outro caminho."""
    hashes: set[str] = set()
    segredos: list[bytes] = []
    for dirpath, dirnames, filenames in os.walk(kit):
        dirnames[:] = [d for d in dirnames if d not in GERADOS]
        for f in filenames:
            fp = Path(dirpath, f)
            if fp.is_symlink() or not fp.is_file():
                continue
            if f == ".env":
                for linha in fp.read_bytes().splitlines():
                    valor = linha.partition(b"=")[2].strip()
                    if len(valor) >= 16:
                        segredos.append(valor)
            elif f != "qualificacao.json" and 64 <= fp.stat().st_size <= 64 << 20:
                hashes.add(sha256(fp.read_bytes()))
    return hashes, segredos


class Regras:
    def __init__(self, path: Path):
        raw = path.read_bytes()
        data = json.loads(raw)
        self.sha256 = sha256(raw)
        self.exclui = [(glob_regex(r["padrao"]), r) for r in data["exclui"]]
        self.limite = [(glob_regex(r["padrao"]), r) for r in data.get("mantem_com_limite", [])]
        self.copias: set[str] = set()

    def exclusao(self, rel: str) -> dict | None:
        regra = next((r for rx, r in self.exclui if rx.match(rel)), None)
        if regra is None and rel in self.copias:
            return COPIA_DO_KIT
        return regra

    def limitado(self, rel: str) -> dict | None:
        return next((r for rx, r in self.limite if rx.match(rel)), None)


def git(ox: Path, *args: str, binary: bool = False, entrada: bytes | None = None) -> bytes | str:
    """Git só de leitura. `core.fsmonitor=false`: o `.git/config` do checkout é do executor e não
    pode fazer o Git executar um comando no host do mantenedor."""
    env = dict(os.environ, GIT_OPTIONAL_LOCKS="0", LC_ALL="C")
    proc = subprocess.run(  # nosec B603 - argv fixo, sem shell
        ["git", "--no-optional-locks", "-c", "core.fsmonitor=false", "-C", str(ox), *args],
        capture_output=True, env=env, input=entrada, check=False)
    if proc.returncode != 0:
        raise Invalido(f"git {' '.join(args)}: {proc.stderr.decode(errors='replace').strip()}")
    return proc.stdout if binary else proc.stdout.decode()


def safe_rel(name: str) -> str | None:
    """Caminho relativo seguro (sem absoluto, sem `..`), em forma POSIX."""
    p = Path(name)
    if p.is_absolute() or ".." in p.parts or not p.parts:
        return None
    return p.as_posix()


def make_readonly(root: Path) -> None:
    """Somente leitura, preservando o bit executável (scripts da entrega continuam executáveis)."""
    for dirpath, dirnames, filenames in os.walk(root, topdown=False):
        for f in filenames:
            fp = Path(dirpath, f)
            if not fp.is_symlink():
                fp.chmod(0o555 if fp.stat().st_mode & stat.S_IXUSR else 0o444)
        Path(dirpath).chmod(0o555)


def make_writable(root: Path) -> None:
    if not root.exists():
        return
    for dirpath, dirnames, filenames in os.walk(root):
        Path(dirpath).chmod(0o755)
        for f in filenames:
            fp = Path(dirpath, f)
            if not fp.is_symlink():
                fp.chmod(0o644)


def rmtree_force(root: Path) -> None:
    make_writable(root)
    shutil.rmtree(root, ignore_errors=True)


# --- leitura das árvores ---------------------------------------------------------------------

# Entrada de árvore: (tipo, conteúdo, executável). tipo "arquivo" (bytes) ou "link" (alvo).
Entrada = tuple[str, "bytes | str", bool]


def arvore_base(ox: Path, commit: str) -> tuple[dict[str, Entrada], list[dict]]:
    """Base lida dos objetos do commit (ls-tree + cat-file), sem `git archive`: atributos como
    `export-ignore`/`export-subst` do executor não escondem nem reescrevem arquivos."""
    listagem = git(ox, "ls-tree", "-r", "-z", "--full-tree", commit, binary=True)
    itens, ignorados = [], []
    for reg in listagem.split(b"\0"):  # type: ignore[union-attr]
        if not reg:
            continue
        meta, _, nome = reg.partition(b"\t")
        modo, tipo, obj = meta.decode().split(" ")
        rel = safe_rel(nome.decode())
        if rel is None:
            ignorados.append({"arvore": "base", "caminho": nome.decode(errors="replace"), "motivo": "caminho inseguro"})
        elif tipo != "blob":
            ignorados.append({"arvore": "base", "caminho": rel, "motivo": f"objeto {tipo} (submódulo)"})
        else:
            itens.append((rel, modo, obj))
    out: dict[str, Entrada] = {}
    if itens:
        bruto = git(ox, "cat-file", "--batch", binary=True,
                    entrada="".join(f"{obj}\n" for _, _, obj in itens).encode())
        pos = 0
        for rel, modo, obj in itens:
            fim = bruto.index(b"\n", pos)  # type: ignore[union-attr]
            tamanho = int(bruto[pos:fim].split(b" ")[2])  # type: ignore[index]
            conteudo = bruto[fim + 1: fim + 1 + tamanho]  # type: ignore[index]
            pos = fim + 1 + tamanho + 1
            if modo == "120000":
                out[rel] = ("link", conteudo.decode(errors="surrogateescape"), False)  # type: ignore[union-attr]
            else:
                out[rel] = ("arquivo", conteudo, modo == "100755")  # type: ignore[assignment]
    return out, ignorados


def pai_com_link(root: Path, rel: str) -> str | None:
    """Primeiro componente pai de `rel` (abaixo de `root`) que é symlink, se houver."""
    partes = Path(rel).parts
    for i in range(1, len(partes)):
        cand = root.joinpath(*partes[:i])
        if cand.is_symlink():
            return Path(*partes[:i]).as_posix()
    return None


def arvore_entrega(ox: Path) -> tuple[dict[str, Entrada], list[str], list[dict]]:
    """Arquivos rastreados e não rastreados não ignorados do checkout; os rastreados ausentes; e os
    ignorados por segurança (caminho inseguro ou pai symlink, que leria fora do checkout)."""
    # Só o .gitignore versionado decide os não rastreados: .git/info/exclude e core.excludesFile
    # são invisíveis ao auditor e poderiam esconder arquivos novos da entrega.
    listed = git(ox, "ls-files", "-co", "--exclude-per-directory=.gitignore", "-z", binary=True)
    out: dict[str, Entrada] = {}
    ausentes: list[str] = []
    ignorados: list[dict] = []
    for raw in sorted(set(listed.split(b"\0")) - {b""}):  # type: ignore[union-attr]
        rel = safe_rel(raw.decode(errors="surrogateescape"))
        if rel is None:
            ignorados.append({"arvore": "entrega", "caminho": raw.decode(errors="replace"), "motivo": "caminho inseguro"})
            continue
        link = pai_com_link(ox, rel)
        if link:
            ignorados.append({"arvore": "entrega", "caminho": rel, "motivo": f"componente pai é symlink: {link}"})
            continue
        fp = ox / rel
        if fp.is_symlink():
            out[rel] = ("link", os.readlink(fp), False)
        elif fp.is_file():
            out[rel] = ("arquivo", fp.read_bytes(), bool(fp.stat().st_mode & stat.S_IXUSR))
        elif not fp.exists():
            ausentes.append(rel)
        else:
            ignorados.append({"arvore": "entrega", "caminho": rel, "motivo": "não é arquivo regular"})
    return out, ausentes, ignorados


def digest(entry: Entrada) -> str:
    kind, value, _ = entry
    return sha256(value if isinstance(value, bytes) else f"link:{value}".encode())


def escrever_arvore(dest: Path, arvore: dict[str, Entrada], regras: Regras, nome: str,
                   ignorados: list[dict]) -> dict:
    manifest: dict[str, dict] = {}
    raiz = dest.resolve()
    for rel, entry in sorted(arvore.items()):
        if regras.exclusao(rel):
            continue
        fp = dest / rel
        link = pai_com_link(dest, rel)
        if link or raiz not in fp.parent.resolve().parents and fp.parent.resolve() != raiz:
            ignorados.append({"arvore": nome, "caminho": rel, "motivo": f"gravaria fora do pacote ({link or rel})"})
            continue
        fp.parent.mkdir(parents=True, exist_ok=True)
        kind, value, executavel = entry
        if kind == "link":
            os.symlink(str(value), fp)
        else:
            fp.write_bytes(value)  # type: ignore[arg-type]
            fp.chmod(0o755 if executavel else 0o644)
        manifest[rel] = {"sha256": digest(entry), "tipo": kind, "executavel": executavel}
    return manifest


# --- criar -----------------------------------------------------------------------------------

def ler_texto(path: str | None, padrao: str, nome: str) -> str:
    if path is None:
        return padrao + "\n"
    p = Path(path)
    if not p.is_file():
        raise Invalido(f"{nome}: arquivo inexistente: {path}")
    texto = p.read_text(encoding="utf-8")
    if not texto.strip():
        raise Invalido(f"{nome}: arquivo vazio: {path}")
    return texto


def criar(args: argparse.Namespace) -> int:
    saida = Path(args.saida).resolve()
    if saida.exists():
        raise Invalido(f"saída já existe: {saida}")
    if not ID_RE.match(args.task):
        raise Invalido(f"ID de task inválido: {args.task}")
    ox = Path(args.ox).resolve()
    if not (ox / ".git").exists():
        raise Invalido(f"não é um checkout Git: {ox}")
    regras_saida = Regras(Path(args.regras))
    if ox in saida.parents and not regras_saida.exclusao(f"{saida.relative_to(ox).as_posix()}/x"):
        # Uma saída dentro do checkout fora de uma área excluída entraria no próximo pacote.
        raise Invalido(f"saída dentro do checkout fora de uma área excluída: {saida}")
    pedido = ler_texto(args.pedido, "", "pedido")
    esclarecimentos = ler_texto(args.esclarecimentos, "nenhum", "esclarecimentos")
    proposta = ler_texto(args.proposta, "não se aplica", "proposta aceita")
    base = git(ox, "rev-parse", "--verify", "--quiet", f"{args.base}^{{commit}}").strip()  # type: ignore[union-attr]
    head = git(ox, "rev-parse", "HEAD").strip()  # type: ignore[union-attr]
    regras = Regras(Path(args.regras))
    anterior = Path(args.anterior).resolve() if args.anterior else None
    if anterior and not (anterior / "material" / "entrega").is_dir():
        raise Invalido(f"pacote anterior sem material/entrega: {anterior}")
    pareceres = sorted(Path(args.pareceres).glob("r*/parecer.md")) if args.pareceres else []
    auditor_src = Path(args.auditor)
    for name in AUDITOR_FILES:
        if not (auditor_src / name).is_file():
            raise Invalido(f"kit sem auditor/{name}")

    base_tree, ignorados = arvore_base(ox, base)
    entrega_tree, ausentes, ign_entrega = arvore_entrega(ox)
    ignorados += ign_entrega
    # POL-11: o kit não entra no pacote nem sob outro nome, e a credencial dele recusa o pacote.
    hashes_kit, segredos = impressoes_do_kit(Path(args.kit))
    for arvore in (base_tree, entrega_tree):
        for rel, (kind, value, _) in arvore.items():
            if kind != "arquivo" or regras.exclusao(rel):
                continue
            if sha256(value) in hashes_kit:  # type: ignore[arg-type]
                regras.copias.add(rel)
            elif any(s in value for s in segredos):  # type: ignore[operator]
                raise Invalido(f"a credencial do kit aparece em {rel}: pacote recusado")

    tmp = Path(tempfile.mkdtemp(prefix=".pacote-", dir=saida.parent))
    try:
        aud, mat = tmp / "auditor", tmp / "material"
        (aud / "pedido").mkdir(parents=True)
        (aud / "pedido" / "pedido.md").write_text(pedido, encoding="utf-8")
        (aud / "pedido" / "esclarecimentos.md").write_text(esclarecimentos, encoding="utf-8")
        (aud / "pedido" / "proposta-aceita.md").write_text(proposta, encoding="utf-8")
        kit_hashes = {}
        for name in AUDITOR_FILES:
            data = (auditor_src / name).read_bytes()
            (aud / name).write_bytes(data)
            kit_hashes[name] = sha256(data)
        if pareceres:
            (aud / "pareceres-anteriores").mkdir()
            for p in pareceres:
                shutil.copyfile(p, aud / "pareceres-anteriores" / f"{p.parent.name}.md")

        man_base = escrever_arvore(mat / "base", base_tree, regras, "base", ignorados)
        man_entrega = escrever_arvore(mat / "entrega", entrega_tree, regras, "entrega", ignorados)
        (mat / "base").mkdir(parents=True, exist_ok=True)
        (mat / "entrega").mkdir(parents=True, exist_ok=True)
        man_anterior = None
        if anterior:
            shutil.copytree(anterior / "material" / "entrega", mat / "entrega-anterior", symlinks=True)
            man_anterior = ler_arvore_pacote(mat / "entrega-anterior")
        man_pareceres = ({p.name: sha256(p.read_bytes()) for p in (aud / "pareceres-anteriores").iterdir()}
                         if pareceres else {})

        criados, alterados, apagados, lacunas, excluidos = [], [], [], [], 0
        todos = sorted(set(base_tree) | set(entrega_tree) | set(ausentes))
        for rel in todos:
            b, e = base_tree.get(rel), entrega_tree.get(rel)
            if b is None and e is None:
                continue
            mudanca = ("criado" if b is None else "apagado" if e is None
                       else "alterado" if digest(b) != digest(e) or b[2] != e[2] else None)
            regra = regras.exclusao(rel)
            if regra:
                excluidos += 1
                if mudanca and regra["lacuna"]:
                    lacunas.append({"caminho": rel, "mudanca": mudanca, "regra": regra["padrao"],
                                    "motivo": regra["motivo"]})
                continue
            if mudanca:
                {"criado": criados, "alterado": alterados, "apagado": apagados}[mudanca].append(rel)
        limites = sorted({rel for rel in man_entrega if regras.limitado(rel)})

        manifesto = {
            "versao": 1,
            "task": args.task,
            "criado_em": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "base_commit": base,
            "entrega_head": head,
            "regras_sha256": regras.sha256,
            "kit_auditor_sha256": kit_hashes,
            "entradas_sha256": {
                "pedido/pedido.md": sha256(pedido.encode()),
                "pedido/esclarecimentos.md": sha256(esclarecimentos.encode()),
                "pedido/proposta-aceita.md": sha256(proposta.encode()),
            },
            "arquivos": {"base": man_base, "entrega": man_entrega,
                         **({"entrega-anterior": man_anterior} if man_anterior is not None else {})},
            "pareceres_anteriores_sha256": man_pareceres,
            "mudancas": {"criados": criados, "alterados": alterados, "apagados": apagados},
            "exclusoes": {"padroes": [r["padrao"] for _, r in regras.exclui], "arquivos_excluidos": excluidos},
            "lacunas": lacunas,
            "ignorados": ignorados,
            "limites": limites,
            "reauditoria": {"entrega_anterior": bool(anterior),
                            "pareceres_anteriores": [p.parent.name for p in pareceres]},
        }
        (aud / "manifesto.json").write_text(json.dumps(manifesto, ensure_ascii=False, indent=2) + "\n",
                                            encoding="utf-8")
        make_readonly(tmp)
        tmp.chmod(0o755)
        os.rename(tmp, saida)
        saida.chmod(0o555)
    except BaseException:
        rmtree_force(tmp)
        raise
    print(f"pacote: {saida}")
    print(f"base {base[:12]} · entrega HEAD {head[:12]} · {len(man_entrega)} arquivos na entrega · "
          f"{len(criados)} criados, {len(alterados)} alterados, {len(apagados)} apagados · "
          f"{len(lacunas)} lacuna(s)")
    for lac in lacunas:
        print(f"LACUNA: {lac['caminho']} ({lac['mudanca']}, regra {lac['regra']})")
    for ign in ignorados:
        print(f"IGNORADO: {ign['arvore']}/{ign['caminho']} ({ign['motivo']})")
    return 0


# --- verificar -------------------------------------------------------------------------------

def ler_arvore_pacote(root: Path) -> dict[str, dict]:
    """{caminho: {sha256, tipo, executavel}} lido do pacote, sem seguir symlinks."""
    encontrados: dict[str, dict] = {}
    for dirpath, dirnames, filenames in os.walk(root):
        for d in list(dirnames):
            fp = Path(dirpath, d)
            if fp.is_symlink():
                encontrados[fp.relative_to(root).as_posix()] = {
                    "sha256": digest(("link", os.readlink(fp), False)), "tipo": "link", "executavel": False}
                dirnames.remove(d)
        for f in filenames:
            fp = Path(dirpath, f)
            rel = fp.relative_to(root).as_posix()
            if fp.is_symlink():
                encontrados[rel] = {"sha256": digest(("link", os.readlink(fp), False)), "tipo": "link",
                                    "executavel": False}
            else:
                encontrados[rel] = {"sha256": sha256(fp.read_bytes()), "tipo": "arquivo",
                                    "executavel": bool(fp.stat().st_mode & stat.S_IXUSR)}
    return encontrados


def verificar(args: argparse.Namespace) -> int:
    pacote = Path(args.pacote).resolve()
    man_path = pacote / "auditor" / "manifesto.json"
    if not man_path.is_file():
        raise Invalido(f"pacote sem auditor/manifesto.json: {pacote}")
    manifesto = json.loads(man_path.read_text(encoding="utf-8"))
    regras = [glob_regex(p) for p in manifesto["exclusoes"]["padroes"]]
    problemas: list[str] = []
    arvores = [a for a in ("base", "entrega", "entrega-anterior") if a in manifesto["arquivos"]]
    presentes = {p.name for p in (pacote / "material").iterdir()}
    for extra in sorted(presentes - set(arvores)):
        problemas.append(f"material/{extra}: não está no manifesto")
    for arvore in arvores:
        root = pacote / "material" / arvore
        esperado = manifesto["arquivos"][arvore]
        encontrados = ler_arvore_pacote(root) if root.is_dir() else {}
        for rel in sorted(set(esperado) | set(encontrados)):
            if rel not in encontrados:
                problemas.append(f"{arvore}/{rel}: ausente no pacote")
            elif rel not in esperado:
                problemas.append(f"{arvore}/{rel}: não está no manifesto")
            elif {k: encontrados[rel][k] for k in ("sha256", "tipo")} != {k: esperado[rel][k] for k in ("sha256", "tipo")}:
                problemas.append(f"{arvore}/{rel}: hash diferente do manifesto")
            elif encontrados[rel]["executavel"] != esperado[rel].get("executavel", False):
                problemas.append(f"{arvore}/{rel}: bit executável diferente do manifesto")
            if arvore != "entrega-anterior" and any(rx.match(rel) for rx in regras):
                problemas.append(f"{arvore}/{rel}: casa uma exclusão")
    # Pareceres anteriores e o conteúdo de auditor/: só o que o manifesto lista.
    esperados_par = manifesto.get("pareceres_anteriores_sha256", {})
    pasta_par = pacote / "auditor" / "pareceres-anteriores"
    achados_par = {p.name: sha256(p.read_bytes()) for p in pasta_par.iterdir()} if pasta_par.is_dir() else {}
    if achados_par != esperados_par:
        problemas.append("auditor/pareceres-anteriores: diferente do manifesto")
    permitidos = set(manifesto["kit_auditor_sha256"]) | {"manifesto.json", "pedido"} | (
        {"pareceres-anteriores"} if esperados_par else set())
    for extra in sorted({p.name for p in (pacote / "auditor").iterdir()} - permitidos):
        problemas.append(f"auditor/{extra}: não está no manifesto")
    pedidos_presentes = {p.name for p in (pacote / "auditor" / "pedido").iterdir()}
    esperados_pedido = {Path(r).name for r in manifesto["entradas_sha256"]}
    for extra in sorted(pedidos_presentes - esperados_pedido):
        problemas.append(f"auditor/pedido/{extra}: não está no manifesto")
    for rel, h in manifesto["entradas_sha256"].items():
        fp = pacote / "auditor" / rel
        if not fp.is_file() or sha256(fp.read_bytes()) != h:
            problemas.append(f"auditor/{rel}: ausente ou diferente do manifesto")
    for name, h in manifesto["kit_auditor_sha256"].items():
        fp = pacote / "auditor" / name
        if not fp.is_file() or sha256(fp.read_bytes()) != h:
            problemas.append(f"auditor/{name}: ausente ou diferente do manifesto")
    for dirpath, dirnames, filenames in os.walk(pacote):
        for name in dirnames + filenames:
            fp = Path(dirpath, name)
            if not fp.is_symlink() and fp.stat().st_mode & (stat.S_IWUSR | stat.S_IWGRP | stat.S_IWOTH):
                problemas.append(f"{fp.relative_to(pacote)}: gravável")
    for p in problemas:
        print("FALHA:", p)
    total = sum(len(v) for v in manifesto["arquivos"].values())
    print(f"{len(problemas)} problema(s) em {total} arquivo(s) do manifesto.")
    return 1 if problemas else 0


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("criar")
    c.add_argument("--ox", required=True)
    c.add_argument("--task", required=True)
    c.add_argument("--base", required=True)
    c.add_argument("--pedido", required=True)
    c.add_argument("--esclarecimentos")
    c.add_argument("--proposta")
    c.add_argument("--anterior", help="pacote da entrega anterior (reauditoria)")
    c.add_argument("--pareceres", help="diretório pareceres/<ID>/ do kit (reauditoria)")
    c.add_argument("--saida", required=True)
    c.add_argument("--regras", default=str(KIT / "regras-inclusao.json"))
    c.add_argument("--auditor", default=str(KIT / "auditor"))
    c.add_argument("--kit", default=str(KIT), help="kit cujas fontes e credencial não entram no pacote")
    v = sub.add_parser("verificar")
    v.add_argument("pacote")
    args = ap.parse_args(argv)
    try:
        return criar(args) if args.cmd == "criar" else verificar(args)
    except Invalido as exc:
        print(f"erro: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
