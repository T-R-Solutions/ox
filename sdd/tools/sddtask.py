#!/usr/bin/env python3
"""Leitura do registro de task do SDD do Ox (sdd/templates/task.md e task-local.md).

Módulo único de parsing, usado pelo validador (sdd/tools/validate.py) e por
ferramentas de revisão. Python 3.11+ stdlib. Somente leitura, exceto `new`, que cria um
registro que ainda não existe, e `evidence --write`, que regrava apenas as células SHA-256 da
evidência vigente.

Uso, da raiz do Ox:
  python3 sdd/tools/sddtask.py new --task <ID> --route <Local|Completa> --title "<título>"
  python3 sdd/tools/sddtask.py evidence --task <ID>           # mostra o estado dos hashes
  python3 sdd/tools/sddtask.py evidence --task <ID> --write   # grava os hashes atuais
  python3 sdd/tools/sddtask.py evidence --task <ID> --check   # exit 1 se algum não estiver atual
  python3 sdd/tools/sddtask.py inventory --tracked T --untracked U --modified M  # JSON de sdd/tasks

Formatos (sdd/workflow.md, Identificação e revisões):
- Formato 1 (histórico, nove etapas): seções `## 1.`…`## 9.`, lidas como estão.
- Formato 2 (`- Formato: 2`): Completa com `## 1.`…`## 5.` e Local com `## 1.`…`## 3.`.
  As seções físicas são mapeadas para as etapas lógicas do formato 1 (V2_STAGES), de modo
  que validador e evidência usam uma só leitura; `Task.physical` guarda as seções reais.

Regras de leitura:
- Linhas dentro de blocos cercados (``` ou ~~~) e de comentários HTML iniciados no
  começo da linha (`<!-- … -->`) nunca são estrutura.
- Seções `## 1.`…`## 9.`; revisões `## Revisão rN — data` acrescentadas ao final,
  com subseções `### <n>. <nome>` das etapas afetadas.
- Critérios, mapa AC → REQ e tabelas das etapas 4 e 5 (`Task.table`): a seção original e o
  `### 1.`/`### 3.`/`### 4.`/`### 5.` de cada revisão; por ID vale a revisão mais recente.
- Evidência vigente: tabelas da seção 8 e de cada `### 8.` de revisão, fora de
  subseções cujo título contém "obsolet". Por AC vale a observação da revisão mais
  recente. IDs de input (`I-n`) são únicos no registro inteiro; só os citados por uma
  observação vigente são verificados.
"""
from __future__ import annotations

import argparse
import hashlib
import re
import sys
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path

SHA_RE = re.compile(r"^[0-9a-f]{64}$")
SECTION_RE = re.compile(r"^## (?P<num>[1-9])\. (?P<name>.+?)\s*$")
REVISION_RE = re.compile(r"^## Revisão (?P<rev>r\d+)\b.*$")
REV_STAGE_RE = re.compile(r"^### (?P<num>[1-9])\. (?P<name>.+?)\s*$")
DIVISION_RE = re.compile(r"^### (?P<num>[1-5]) - (?P<name>.+?)\s*$")
HEADING_RE = re.compile(r"^(?P<hashes>#{1,6}) ")
FENCE_RE = re.compile(r"^\s{0,3}(?P<fence>`{3,}|~{3,})")
META_RE = re.compile(r"^- (?P<key>[^:]+): (?P<value>.*)$")
AC_LINE_RE = re.compile(r"^- (?P<id>AC-\d+): (?P<body>.+)$")
AC_REQ_RE = re.compile(r"^- (?P<ac>AC-\d+) → (?P<req>REQ-\d+)\b")
REQ_RE = re.compile(r"^- (?P<id>REQ-\d+): (?P<text>.+)$")
PENDING_RE = re.compile(r"\bPENDENTE: (?P<q>Q-\d+)\b")
AC_ID_RE = re.compile(r"^AC-\d+$")
INPUT_ID_RE = re.compile(r"\bI-\d+\b")
CRITERION_HEADERS = ("Critério (SHA-256)", "Critério (sha256 da linha)")

DIVISIONS = {1: "Objetivos", 2: "Requisitos", 3: "Restrições", 4: "Critérios de Aceitação", 5: "Entrega"}
FORMAT_KEY = "Formato"
# Formato 2: seção física → etapas lógicas do formato 1 (1 critérios, 2 perguntas, 3 REQ,
# 4 decisões, 5 itens, 6 matriz, 7 execução, 8 evidência, 9 entrega).
V2_STAGES = {
    "Completa": {1: (1, 2), 2: (3, 4, 5, 6), 3: (7,), 4: (8,), 5: (9,)},
    "Local": {1: (2,), 2: (1, 2), 3: (8, 9)},
}
V2_SECTIONS = {
    "Completa": {1: "Pedido, escopo e critérios", 2: "Especificação e plano", 3: "Implementação",
                 4: "Verificação", 5: "Entrega"},
    "Local": {1: "Pedido e escopo", 2: "Critérios", 3: "Verificação e entrega"},
}
EVIDENCE_DIR = (".local", "evidence")
STATES = {"APPROVED", "REJECTED", "UNVERIFIED", "INCONCLUSIVE", "NOT APPLICABLE"}
DECIDED = {"APPROVED", "REJECTED"}

Lines = list[tuple[int, str]]


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_line(line: str) -> str:
    """SHA-256 do critério: a linha do AC em UTF-8, sem o newline final."""
    return sha256_bytes(line.rstrip("\n").encode("utf-8"))


def strip_code(cell: str) -> str:
    return cell.strip().strip("`").strip()


def unfenced(lines: list[str]) -> list[tuple[int, str]]:
    """(número da linha, texto) das linhas fora de blocos cercados e de comentários HTML
    que ocupam linhas inteiras; as linhas delimitadoras também são omitidas."""
    out, fence, comment = [], None, False
    for n, line in enumerate(lines, 1):
        if comment:
            comment = "-->" not in line
            continue
        if fence is None and line.lstrip().startswith("<!--"):
            comment = "-->" not in line
            continue
        m = FENCE_RE.match(line)
        if fence is None and m:
            fence = m.group("fence")
            continue
        if fence is not None:
            if m and m.group("fence")[0] == fence[0] and len(m.group("fence")) >= len(fence) \
                    and not line.strip()[len(m.group("fence")):].strip():
                fence = None
            continue
        out.append((n, line))
    return out


@dataclass
class Criterion:
    id: str
    line: str
    lineno: int
    sha256: str
    method: str | None
    expected: str | None
    pending: str | None


@dataclass
class Table:
    header: list[str]
    rows: list[dict[str, str]]
    lineno: int
    row_linenos: list[int]
    duplicates: list[str] = field(default_factory=list)  # IDs repetidos numa mesma camada (Task.table)


@dataclass
class Revision:
    rev: str
    lineno: int
    stages: dict[int, Lines]


@dataclass
class Task:
    path: Path
    id: str | None
    title: str | None
    meta: dict[str, str]
    sections: dict[int, Lines]
    revisions: list[Revision]
    divisions: dict[int, Lines]
    format: int = 1
    route: str = ""
    physical: dict[int, Lines] = field(default_factory=dict)
    criteria: list[Criterion] = field(default_factory=list)
    reqs: dict[str, str] = field(default_factory=dict)
    ac_req: dict[str, list[str]] = field(default_factory=dict)
    issues: list[dict[str, str]] = field(default_factory=list)

    @property
    def hashed(self) -> bool:
        """Evidência com hash por critério: formato 1 e Completa do formato 2."""
        return self.format == 1 or self.route == "Completa"

    def section_text(self, num: int) -> str:
        parts = [line for _, line in self.sections.get(num, [])]
        for r in self.revisions:
            parts += [line for _, line in r.stages.get(num, [])]
        return "\n".join(parts)

    def tables(self, num: int) -> list[Table]:
        return parse_tables(self.sections.get(num, []))

    def stage_layers(self, num: int) -> list[Lines]:
        """Linhas da etapa `num`: a seção original e o `### num.` de cada revisão, em ordem."""
        return [self.sections.get(num, [])] + [r.stages[num] for r in self.revisions if num in r.stages]

    def stage_tables(self, num: int) -> list[Table]:
        """Todas as tabelas da etapa `num`, em todas as camadas."""
        return [t for lines in self.stage_layers(num) for t in parse_tables(lines)]

    def table(self, num: int, first_header: str) -> Table | None:
        """Tabela da etapa `num` cujo primeiro cabeçalho é `first_header`, com as revisões aplicadas.

        Camadas: a seção original e o `### num.` de cada revisão, em ordem; numa camada, todas
        as tabelas com esse cabeçalho contam. A linha de uma revisão substitui, na mesma posição,
        a de camada anterior com o mesmo ID (primeira coluna); ID novo é acrescentado. ID repetido
        na mesma camada mantém as duas linhas e entra em `duplicates`, para o validador reprovar.
        Colunas novas de uma revisão entram no cabeçalho.
        """
        merged: Table | None = None
        index: dict[str, int] = {}
        for lines in self.stage_layers(num):
            in_layer: set[str] = set()
            for t in parse_tables(lines):
                if not t.header or t.header[0] != first_header:
                    continue
                if merged is None:
                    merged = Table(list(t.header), [], t.lineno, [])
                else:
                    merged.header += [h for h in t.header if h not in merged.header]
                for row, n in zip(t.rows, t.row_linenos, strict=True):
                    key = strip_code(row.get(first_header, ""))
                    if key in in_layer:
                        merged.duplicates.append(key)
                    if key in index and key not in in_layer:
                        merged.rows[index[key]], merged.row_linenos[index[key]] = row, n
                    else:
                        index.setdefault(key, len(merged.rows))
                        merged.rows.append(row)
                        merged.row_linenos.append(n)
                    in_layer.add(key)
        return merged

    def evidence_layers(self) -> list[tuple[str, Lines]]:
        """Linhas vigentes da seção 8 e de cada `### 8.` de revisão, em ordem."""
        layers = [("r0", current_lines(self.sections.get(8, [])))]
        for r in self.revisions:
            if 8 in r.stages:
                layers.append((r.rev, current_lines(r.stages[8])))
        return layers


def current_lines(lines: Lines) -> Lines:
    """Remove subseções cujo título contém "obsolet" (até o próximo título de nível igual ou maior)."""
    out: Lines = []
    skip_level: int | None = None
    for n, line in lines:
        m = HEADING_RE.match(line)
        if m:
            level = len(m.group("hashes"))
            if skip_level is not None and level <= skip_level:
                skip_level = None
            if skip_level is None and "obsolet" in line.lower():
                skip_level = level
                continue
        if skip_level is None:
            out.append((n, line))
    return out


def split_row(line: str) -> list[str]:
    body = line.strip()
    if body.startswith("|"):
        body = body[1:]
    if body.endswith("|"):
        body = body[:-1]
    cells, cur, tick, prev = [], "", False, ""
    for ch in body:
        if ch == "`":
            tick = not tick
        if ch == "|" and not tick and prev != "\\":
            cells.append(cur.strip())
            cur = ""
        else:
            cur += ch
        prev = ch
    cells.append(cur.strip())
    return cells


def parse_tables(lines: Lines) -> list[Table]:
    tables: list[Table] = []
    i = 0
    while i < len(lines):
        n, line = lines[i]
        nxt = lines[i + 1][1] if i + 1 < len(lines) else ""
        consecutive = i + 1 < len(lines) and lines[i + 1][0] == n + 1
        if line.lstrip().startswith("|") and consecutive and re.match(r"^\s*\|[\s:|-]+\|\s*$", nxt):
            header = split_row(line)
            rows, nums, j = [], [], i + 2
            while j < len(lines) and lines[j][1].lstrip().startswith("|") and lines[j][0] == lines[j - 1][0] + 1:
                cells = split_row(lines[j][1])
                rows.append({h: (cells[k] if k < len(cells) else "") for k, h in enumerate(header)})
                nums.append(lines[j][0])
                j += 1
            tables.append(Table(header, rows, n, nums))
            i = j
        else:
            i += 1
    return tables


def parse_criterion(line: str, lineno: int) -> Criterion | None:
    m = AC_LINE_RE.match(line)
    if not m:
        return None
    parts = [p.strip() for p in m.group("body").split(" | ")]
    method = next((p.split(":", 1)[1].strip() for p in parts if p.startswith("método:")), None)
    expected = next((p.split(":", 1)[1].strip() for p in parts if p.startswith("esperado:")), None)
    pend = PENDING_RE.search(m.group("body"))
    return Criterion(m.group("id"), line, lineno, sha256_line(line), method or None,
                     expected or None, pend.group("q") if pend else None)


def parse(path: Path) -> Task:
    raw_lines = path.read_text(encoding="utf-8").splitlines()
    tid = title = None
    if raw_lines and raw_lines[0].startswith("# "):
        tid, _, title = raw_lines[0][2:].partition(" — ")
        tid, title = tid.strip() or None, title.strip() or None
    meta: dict[str, str] = {}
    sections: dict[int, Lines] = {}
    revisions: list[Revision] = []
    current: int | None = None
    rev: Revision | None = None
    rev_stage: int | None = None
    for n, line in unfenced(raw_lines):
        if m := REVISION_RE.match(line):
            rev = Revision(m.group("rev"), n, {})
            revisions.append(rev)
            current = rev_stage = None
            continue
        if rev is None and (m := SECTION_RE.match(line)):
            current = int(m.group("num"))
            sections.setdefault(current, [])
            continue
        if rev is not None:
            if m := REV_STAGE_RE.match(line):
                rev_stage = int(m.group("num"))
                rev.stages.setdefault(rev_stage, [])
            elif rev_stage is not None:
                rev.stages[rev_stage].append((n, line))
            continue
        if current is None:
            if not sections and (mm := META_RE.match(line)):
                meta[mm.group("key").strip()] = mm.group("value").strip()
            continue
        sections[current].append((n, line))

    fmt = 2 if meta.get(FORMAT_KEY, "").strip() == "2" else 1
    route = next((r for r in ("Completa", "Local") if meta.get("Rota", "").startswith(r)), "")
    physical = sections
    if fmt == 2:
        stages = V2_STAGES.get(route, V2_STAGES["Completa"])
        sections = remap(physical, stages)
        for r in revisions:
            r.stages = remap(r.stages, stages)

    divisions: dict[int, Lines] = {}
    cur_div: int | None = None
    for n, line in (sections.get(1, []) if fmt == 1 else []):
        if m := DIVISION_RE.match(line):
            cur_div = int(m.group("num"))
            divisions.setdefault(cur_div, [])
        elif cur_div is not None:
            divisions[cur_div].append((n, line))

    task = Task(path, tid, title, meta, sections, revisions, divisions, fmt, route, physical)
    # Camadas: o texto original e, em ordem, o `### 1.`/`### 3.` de cada revisão.
    # Por ID vale a camada mais recente; ID repetido na mesma camada é problema.
    first = divisions.get(4, []) if fmt == 1 else sections.get(1, [])
    crit_layers = [first] + [r.stages.get(1, []) for r in revisions]
    by_id: dict[str, Criterion] = {}
    for layer in crit_layers:
        seen: set[str] = set()
        for n, line in layer:
            if c := parse_criterion(line, n):
                if c.id in seen:
                    task.issues.append({"kind": "duplicate-criterion", "id": c.id, "line": str(n)})
                    continue
                seen.add(c.id)
                by_id[c.id] = c
    task.criteria = list(by_id.values())
    for layer in [sections.get(3, [])] + [r.stages.get(3, []) for r in revisions]:
        layer_map: dict[str, list[str]] = {}
        for _, line in layer:
            if m := REQ_RE.match(line):
                task.reqs[m.group("id")] = m.group("text")
            elif m := AC_REQ_RE.match(line):
                layer_map.setdefault(m.group("ac"), []).append(m.group("req"))
        task.ac_req |= layer_map
    return task


def remap(physical: dict[int, Lines], stages: dict[int, tuple[int, ...]]) -> dict[int, Lines]:
    """Seções físicas do formato 2 como etapas lógicas; seção fora do mapa é descartada."""
    out: dict[int, Lines] = {}
    for num, lines in sorted(physical.items()):
        for stage in stages.get(num, ()):
            out.setdefault(stage, []).extend(lines)
    return out


def recorded_inputs(task: Task) -> tuple[dict[str, dict[str, str]], list[dict[str, str]]]:
    """Inputs de todas as camadas vigentes e os IDs repetidos (o primeiro vale)."""
    out: dict[str, dict[str, str]] = {}
    issues: list[dict[str, str]] = []
    for layer, lines in task.evidence_layers():
        for t in parse_tables(lines):
            if not t.header or t.header[0] != "Input":
                continue
            for row, n in zip(t.rows, t.row_linenos, strict=True):
                iid = strip_code(row.get("Input", ""))
                if iid in out:
                    issues.append({"kind": "duplicate-input", "id": iid, "line": str(n)})
                    continue
                out[iid] = {"source": row.get("Caminho ou saída", ""), "role": row.get("Papel", "").strip(),
                            "sha256": strip_code(row.get("SHA-256", "")), "layer": layer, "line": str(n),
                            "column": str(t.header.index("SHA-256")) if "SHA-256" in t.header else ""}
    return out, issues


def effective_observations(task: Task) -> tuple[dict[str, dict[str, str]], list[dict[str, str]]]:
    """Observação vigente por AC (a da camada mais recente) e ACs repetidos na mesma camada."""
    out: dict[str, dict[str, str]] = {}
    issues: list[dict[str, str]] = []
    for layer, lines in task.evidence_layers():
        in_layer: set[str] = set()
        for t in parse_tables(lines):
            if not t.header or t.header[0] != "AC":
                continue
            for row, n in zip(t.rows, t.row_linenos, strict=True):
                ac = strip_code(row.get("AC", ""))
                if not AC_ID_RE.match(ac):
                    continue  # linhas de faixa (AC-08 a AC-11, unidos por travessão) não decidem critério
                if ac in in_layer:
                    issues.append({"kind": "duplicate-observation", "id": ac, "line": str(n)})
                    continue
                in_layer.add(ac)
                out[ac] = dict(row) | {"_layer": layer, "_line": str(n)}
    return out, issues


PROHIBITED_ROOT = ("tools", "auditor")  # POL-11: nunca enumerar, ler ou resolver


def cited_relative(cell: str, task_dir: Path, root: Path) -> str | None:
    """Caminho citado, normalizado só lexicamente (sem tocar o sistema de arquivos)."""
    import posixpath
    from urllib.parse import unquote
    m = re.fullmatch(r"\s*`([^`\s]+)`\s*", cell)
    if m:
        raw = m.group(1)
    else:
        m = re.match(r"\s*\[[^\]]+\]\(([^)#\s]+)", cell)
        if not m:
            return None
        try:
            base = task_dir.relative_to(root).as_posix()
        except ValueError:
            base = ""
        raw = posixpath.join(base, unquote(m.group(1)))
    return posixpath.normpath(unquote(raw))


def prohibited(cell: str, task_dir: Path, root: Path) -> bool:
    """Input sob `tools/auditor` (inclusive por `..` ou escape %): vedado ao executor (POL-11)."""
    rel = cited_relative(cell, task_dir, root)
    if rel is None:
        return False
    parts = tuple(p.lower() for p in rel.split("/"))
    return parts[:2] == PROHIBITED_ROOT


def single_path(cell: str, task_dir: Path, root: Path) -> Path | None:
    """Arquivo citado pela célula: `caminho` (relativo à raiz) ou [texto](link)
    (relativo ao registro da task). Outras formas não são verificáveis por bytes."""
    m = re.fullmatch(r"\s*`([^`\s]+)`\s*", cell)
    if m:
        return root / m.group(1)
    m = re.match(r"\s*\[[^\]]+\]\(([^)#\s]+)", cell)
    return task_dir / m.group(1) if m else None


def contained(target: Path, root: Path) -> bool:
    """O input precisa estar dentro do repositório (caminho absoluto ou `..` não vale)."""
    try:
        return target.resolve().is_relative_to(root.resolve())
    except (OSError, RuntimeError):
        return False


def freshness(task: Task, root: Path) -> list[dict[str, str]]:
    """Compara hashes registrados com bytes atuais, sem executar comandos derivados.

    Uma linha por verificação: kind (criterion|input|reference), id, recorded,
    current, status. Status: fresh, stale, malformed, unverifiable, missing,
    unknown-criterion, no-inputs, unreferenced (input que nenhuma observação
    vigente cita; não é verificado nem conta como problema). `fresh` para arquivo
    confirma apenas seus bytes, não a atualidade da geração ou da observação.
    `unverifiable` mantém compatibilidade com saídas registradas sem arquivo,
    inclusive a exceção de retenção >1 MiB; não prova recomposição ou aceite.
    """
    results: list[dict[str, str]] = []
    by_id = {c.id: c for c in task.criteria}
    inputs, input_issues = recorded_inputs(task)
    observations, obs_issues = effective_observations(task)
    for ac, row in observations.items():
        state = row.get("Estado", "").split("(")[0].strip()
        rec = next((strip_code(row[h]) for h in CRITERION_HEADERS if h in row), "")
        if not task.hashed:
            # Local do formato 2: referência compacta, sem hash por critério (workflow, Evidência).
            results.append({"kind": "criterion", "id": ac, "recorded": "", "current": "",
                            "status": "recorded" if ac in by_id else "unknown-criterion",
                            "state": state, "layer": row["_layer"]})
            continue
        if ac not in by_id:
            results.append({"kind": "criterion", "id": ac, "recorded": rec, "current": "", "status": "unknown-criterion",
                            "state": state, "layer": row["_layer"]})
            continue
        cur = by_id[ac].sha256
        status = "malformed" if not SHA_RE.match(rec) else ("fresh" if rec == cur else "stale")
        results.append({"kind": "criterion", "id": ac, "recorded": rec, "current": cur, "status": status,
                        "state": state, "layer": row["_layer"]})
        refs = INPUT_ID_RE.findall(row.get("Inputs", ""))
        if state in DECIDED and not refs:
            results.append({"kind": "reference", "id": ac, "recorded": row.get("Inputs", ""), "current": "",
                            "status": "no-inputs", "state": state, "layer": row["_layer"]})
        for ref in refs:
            if ref not in inputs:
                results.append({"kind": "reference", "id": f"{ac}→{ref}", "recorded": "", "current": "",
                                "status": "missing", "state": state, "layer": row["_layer"]})
    referenced = {ref for row in observations.values() for ref in INPUT_ID_RE.findall(row.get("Inputs", ""))}
    for iid, inp in inputs.items():
        rec = inp["sha256"]
        if iid not in referenced:
            # Só a observação vigente sustenta estado; input sem referência vigente é histórico.
            results.append({"kind": "input", "id": iid, "recorded": rec, "current": "", "status": "unreferenced",
                            "layer": inp["layer"]})
            continue
        if prohibited(inp["source"], task.path.parent, root):
            # POL-11: o executor nunca lê nem resolve o caminho; o bruto não é conferido.
            results.append({"kind": "input", "id": iid, "recorded": rec, "current": "", "status": "prohibited",
                            "layer": inp["layer"]})
            continue
        target = single_path(inp["source"], task.path.parent, root)
        if target is None:
            # Formato de hash válido não prova que a saída foi recomposta ou observada.
            status = "unverifiable" if SHA_RE.match(rec) else "malformed"
            results.append({"kind": "input", "id": iid, "recorded": rec, "current": "", "status": status,
                            "layer": inp["layer"]})
            continue
        if not contained(target, root):
            results.append({"kind": "input", "id": iid, "recorded": rec, "current": "", "status": "escaping",
                            "layer": inp["layer"]})
            continue
        if not target.is_file() or target.is_symlink():
            # Bruto retido em .local/evidence/ e podado pela retenção: indisponível, nunca aprovado.
            gone = task.format == 2 and not target.is_symlink() and retained(target, root)
            results.append({"kind": "input", "id": iid, "recorded": rec, "current": "",
                            "status": "unavailable" if gone else "missing", "layer": inp["layer"]})
            continue
        cur = sha256_bytes(target.read_bytes())
        status = "malformed" if not SHA_RE.match(rec) else ("fresh" if rec == cur else "stale")
        results.append({"kind": "input", "id": iid, "recorded": rec, "current": cur, "status": status,
                        "layer": inp["layer"]})
    for issue in task.issues + input_issues + obs_issues:
        results.append({"kind": issue["kind"], "id": issue["id"], "recorded": "", "current": "",
                        "status": "duplicate", "layer": "", "line": issue["line"]})
    return results


def retained(target: Path, root: Path) -> bool:
    """Caminho dentro de `.local/evidence/` (retenção local, fora do Git)."""
    try:
        rel = target.resolve().relative_to(root.resolve())
    except (OSError, RuntimeError, ValueError):
        return False
    return rel.parts[:2] == EVIDENCE_DIR


SEAL_LABEL = "Evidência conferida no fechamento:"
SEAL_RE = re.compile(r"^(?:- )?Evidência conferida no fechamento: `?([0-9a-f]{64})`?\s*$")


def evidence_seal(task: Task) -> str:
    """Selo do fechamento: sha256 das observações vigentes (AC, estado, hash do critério) e dos
    hashes registrados dos inputs que elas citam. Muda se a evidência registrada mudar."""
    import json
    observations, _ = effective_observations(task)
    inputs, _ = recorded_inputs(task)
    referenced = sorted({ref for row in observations.values() for ref in INPUT_ID_RE.findall(row.get("Inputs", ""))})
    payload = {
        "observations": sorted([ac, row.get("Estado", "").split("(")[0].strip(),
                                next((strip_code(row[h]) for h in CRITERION_HEADERS if h in row), "")]
                               for ac, row in observations.items()),
        "inputs": [[iid, inputs[iid]["sha256"] if iid in inputs else ""] for iid in referenced],
    }
    return sha256_bytes(json.dumps(payload, ensure_ascii=False, sort_keys=True).encode("utf-8"))


def recorded_seal(task: Task) -> str | None:
    """Último selo estrutural (fora de blocos cercados e comentários)."""
    seals = [m.group(1) for _, line in unfenced(task.path.read_text(encoding="utf-8").splitlines())
             if (m := SEAL_RE.match(line.strip()))]
    return seals[-1] if seals else None


PROBLEM_STATUSES = {"stale", "malformed", "missing", "unknown-criterion", "no-inputs", "duplicate", "escaping"}
TASK_ID_RE = re.compile(r"^[A-Z0-9]+(?:-[A-Z0-9]+)*-\d{8}(?:-\d+)?$")


def find_tasks(root: Path) -> list[Path]:
    base = root / "sdd" / "tasks"
    if not base.is_dir():
        return []
    return sorted(p for p in base.glob("*.md")
                  if p.is_file() and not p.is_symlink() and not p.name.endswith(".review.md")
                  and p.name != "README.md")


PLACEHOLDER_RE = re.compile(r"^(?:|—|-|<[^<>]*>)$")
INPUT_ROW_RE = re.compile(r"^\|\s*`?I-(?P<n>\d+)`?\s*\|")
# Data do ID: o grupo de 8 dígitos seguido só do sufixo de repetição (`-2`, `-3`, ...).
ID_DATE_RE = re.compile(r"-(?P<date>\d{8})(?:-(?:[2-9]|[1-9]\d{1,2}))?$")
LOCAL_NA = "NOT APPLICABLE — rota Local"
LOCAL_NA_SECTIONS = (3, 5, 6)


def next_input_id(path: Path) -> str:
    """Próximo `I-n` livre: IDs de input são únicos no registro inteiro, inclusive nos obsoletos."""
    used = [int(m.group("n")) for _, line in unfenced(path.read_text(encoding="utf-8").splitlines())
            if (m := INPUT_ROW_RE.match(line.strip()))]
    return f"I-{max(used, default=0) + 1:02d}"


def _skills_block(body: list[str]) -> list[str]:
    """Linha "Skills lidas" da seção 4 do template e a tabela que a segue."""
    start = next((i for i, line in enumerate(body) if line.startswith("Skills lidas")), None)
    if start is None:
        raise ValueError("template sem 'Skills lidas' na seção 4")
    end = start + 1
    while end < len(body) and (not body[end].strip() or body[end].lstrip().startswith("|")):
        end += 1
    block = body[start:end]
    while block and not block[-1].strip():
        block.pop()
    return block


def new_record(template: str, tid: str, route: str, title: str, opened: str) -> str:
    """Registro inicial a partir do template (sdd/workflow.md, Identificação e revisões).

    Preenche ID, título, data de abertura, rota e estado `aberta`; remove comentários HTML de
    linha inteira. Na rota Local, as seções 3, 5 e 6 ficam em NOT APPLICABLE e a seção 4 só com
    a tabela Skills lidas (sdd/workflow.md, Rotas).
    """
    out: list[str] = []
    comment = False
    for line in template.splitlines():
        if comment or line.lstrip().startswith("<!--"):
            comment = "-->" not in line
            continue
        if line.strip() or (out and out[-1].strip()):
            out.append(line)  # a linha do comentário removido não deixa duas linhas em branco
    for i, line in enumerate(out):
        if SECTION_RE.match(line):
            break
        if i == 0 and line.startswith("# "):
            out[i] = f"# {tid} — {title}"
        elif m := META_RE.match(line):
            key, value = m.group("key").strip(), m.group("value")
            if key == "Data de abertura":
                out[i] = f"- {key}: {opened}"
            elif key == "Estado":
                out[i] = f"- {key}: aberta"
            elif key == "Rota":
                reason = value.partition(" — ")[2] or "<motivo em uma linha>"
                out[i] = f"- {key}: {route} — {reason}"
    v2 = any(META_RE.match(line) and line.startswith(f"- {FORMAT_KEY}: 2") for line in out)
    if route == "Local" and not v2:
        heads = [(i, int(m.group("num"))) for i, line in enumerate(out) if (m := SECTION_RE.match(line))]
        result = out[:heads[0][0]] if heads else out
        for k, (i, num) in enumerate(heads):
            end = heads[k + 1][0] if k + 1 < len(heads) else len(out)
            body = out[i + 1:end]
            if num in LOCAL_NA_SECTIONS:
                body = ["", LOCAL_NA, ""]
            elif num == 4:
                body = ["", *_skills_block(body), ""]
            result += [out[i], *body]
        out = result
    return "\n".join(out).rstrip("\n") + "\n"


def create(root: Path, tid: str, route: str, title: str, template_rel: str | None = None) -> int:
    """`new`: cria sdd/tasks/<ID>.md; nunca sobrescreve (POL-05). Exit 0 criado, 2 recusado."""
    m = ID_DATE_RE.search(tid)
    if not TASK_ID_RE.fullmatch(tid) or not m:
        print(f"ID de task inválido: {tid}", file=sys.stderr)
        return 2
    raw = m.group("date")
    try:
        opened = date.fromisoformat(f"{raw[:4]}-{raw[4:6]}-{raw[6:]}").isoformat()
    except ValueError:
        print(f"data inválida no ID: {tid}", file=sys.stderr)
        return 2
    title = title.strip()
    if not title or title.splitlines() != [title]:
        print("título vazio ou com quebra de linha", file=sys.stderr)
        return 2
    tasks = root / "sdd" / "tasks"
    if tasks.is_symlink() or not tasks.is_dir() or not contained(tasks, root):
        print("sdd/tasks/ ausente, symlink ou fora da raiz", file=sys.stderr)
        return 2
    path = tasks / f"{tid}.md"
    templates = root / "sdd" / "templates"
    # Formato 2: template próprio da Local; sem ele, o template único com as dispensas antigas.
    template = templates / ("task-local.md" if route == "Local" and (templates / "task-local.md").is_file()
                            else "task.md")
    if template_rel is not None:
        # Template explícito (transição: formato anterior preservado em sdd/); nunca fora de sdd/.
        candidate = root / template_rel
        if (not template_rel.endswith(".md") or prohibited(f"`{template_rel}`", root, root)
                or not contained(candidate, root) or candidate.is_symlink() or not candidate.is_file()
                or not candidate.resolve().is_relative_to((root / "sdd").resolve())):
            print(f"template inválido: {template_rel}", file=sys.stderr)
            return 2
        template = candidate
    try:
        text = new_record(template.read_text(encoding="utf-8"), tid, route, title, opened)
        data = text.encode("utf-8")  # antes de abrir: falha de codificação não deixa arquivo vazio
        with path.open("xb") as fh:
            fh.write(data)
    except FileExistsError:
        print(f"registro já existe: sdd/tasks/{tid}.md (não sobrescrito)", file=sys.stderr)
        return 2
    except (OSError, UnicodeDecodeError, ValueError) as exc:
        print(f"erro: {exc}", file=sys.stderr)
        return 2
    print(f"criado: sdd/tasks/{tid}.md (rota {route})")
    return 0


def _replace_cell(lines: list[str], lineno: int, column: int, value: str) -> bool:
    """Preenche a célula `column` da linha `lineno` (1-based) só se ela está vazia ou é um
    marcador de template (`<…>`, `—`).

    Qualquer outro conteúdo, inclusive um hash registrado em qualquer forma, nunca é
    sobrescrito: hash que diverge dos bytes atuais indica observação desatualizada, que precisa
    ser refeita (sdd/workflow.md, Evidência e retomada), não renovada. Linha com crase
    desbalanceada não é reescrita.
    """
    raw = lines[lineno - 1]
    body = raw.rstrip("\r\n")
    cells = split_row(body)
    if body.count("`") % 2 or column >= len(cells) or not PLACEHOLDER_RE.match(strip_code(cells[column])):
        return False
    cells[column] = value
    lines[lineno - 1] = "| " + " | ".join(cells) + " |" + raw[len(body):]
    return True


def write_hashes(task: Task, root: Path) -> int:
    """Preenche os sha256 ainda ausentes da evidência vigente; devolve o número de células preenchidas.

    Critério: sha256 da linha do AC. Input: sha256 dos bytes do arquivo citado, só para inputs
    referenciados por observação vigente, com caminho verificável dentro do repositório.
    Observações obsoletas, inputs não referenciados e hashes já registrados não são tocados.
    """
    lines = task.path.read_text(encoding="utf-8").splitlines(keepends=True)
    by_id = {c.id: c for c in task.criteria}
    observations, _ = effective_observations(task)
    inputs, _ = recorded_inputs(task)
    headers = {n: t.header for _, layer in task.evidence_layers()
               for t in parse_tables(layer) for n in t.row_linenos}
    changed = 0
    for ac, row in observations.items():
        header = headers.get(int(row["_line"]), [])
        column = next((header.index(h) for h in CRITERION_HEADERS if h in header), None)
        if ac in by_id and column is not None:
            changed += _replace_cell(lines, int(row["_line"]), column, f"`{by_id[ac].sha256}`")
    referenced = {ref for row in observations.values() for ref in INPUT_ID_RE.findall(row.get("Inputs", ""))}
    for iid, inp in inputs.items():
        if iid not in referenced or not inp["column"] or prohibited(inp["source"], task.path.parent, root):
            continue
        target = single_path(inp["source"], task.path.parent, root)
        if target is None or not contained(target, root) or not target.is_file() or target.is_symlink():
            continue
        if target.resolve() == task.path.resolve():
            continue  # o próprio registro não é input (sdd/workflow.md, etapa 8)
        digest = sha256_bytes(target.read_bytes())
        changed += _replace_cell(lines, int(inp["line"]), int(inp["column"]), f"`{digest}`")
    if changed:
        task.path.write_text("".join(lines), encoding="utf-8")
    return changed


# --- Inventário de evidência (somente leitura; sdd/workflow.md, Evidência e retomada) ---

TEXT_SUFFIXES = {".md", ".json", ".txt", ".log", ".py", ".sh", ".toml", ".csv", ".jsonl", ".yml", ".yaml", ".err"}
SCRIPT_SUFFIXES = {".py", ".sh"}
SCAN_LIMIT = 2 * 1024 * 1024  # textos maiores não são varridos em busca de referências
LIVE_TEXTS = ("AGENTS.md", "DESIGN.md", "README.md")
LIVE_DIRS = ("sdd", "docs")
LINK_ORIGINS = "tools/governance/config/link-origins.json"
TOKEN_RE = re.compile(r"[A-Za-z0-9_][A-Za-z0-9_.\-/%]*")
LINK_RE = re.compile(r"\]\(([^)\s#]+)")


def listed_paths(path: Path) -> set[str]:
    """Lista NUL de caminhos produzida pelo operador com pathspec positivo `sdd/tasks`.

    O módulo não executa processos (somente leitura): o estado Git vem de
    `git ls-files -z --cached -- sdd/tasks`, `git ls-files -z --others --exclude-standard
    -- sdd/tasks` e `git diff -z --name-only HEAD -- sdd/tasks`. Entrada fora de `sdd/tasks/`
    (inclusive por `..`) é recusada, para que a lista não amplie o alcance (POL-11).
    """
    import posixpath
    out: set[str] = set()
    for raw in path.read_bytes().split(b"\0"):
        if not raw:
            continue
        name = raw.decode("utf-8", "surrogateescape")
        norm = posixpath.normpath(name)
        if norm != name or not norm.startswith("sdd/tasks/"):
            raise ValueError(f"caminho fora de sdd/tasks na lista: {name!r}")
        out.add(norm)
    return out


def task_of(rel: str) -> str:
    parts = rel.split("/")
    return parts[2].removesuffix(".md").removesuffix(".review") if len(parts) > 2 else ""


def references(text: str, base: Path, root: Path, scope: set[str], task_dir: Path | None) -> set[str]:
    """Caminhos do escopo citados no texto: links, caminhos relativos à raiz, ao arquivo ou à task.

    Resolução só lexical: nenhum token é resolvido no sistema de arquivos, então citações a
    caminhos vedados (POL-11) nunca são tocadas; o escopo já exclui symlinks.
    `base` e `task_dir` são construídos sob `root`; fora dela, `relative_to` levanta
    ValueError e o inventário falha em vez de omitir as citações relativas a essa base.
    """
    import posixpath
    found: set[str] = set()
    tokens = set(LINK_RE.findall(text)) | set(TOKEN_RE.findall(text))
    prefixes = [""]
    for b in [base] + ([task_dir] if task_dir else []):
        prefixes.append(b.relative_to(root).as_posix())
    for token in tokens:
        token = token.rstrip(".,;:")
        for prefix in prefixes:
            rel = posixpath.normpath(posixpath.join(prefix, token)) if not token.startswith("/") else \
                posixpath.normpath(token[len(root.as_posix()) + 1:]) if token.startswith(root.as_posix() + "/") else ""
            if rel in scope:
                found.add(rel)
    return found


def recorded_input_paths(task_path: Path, root: Path) -> set[str]:
    """Todo caminho de tabela `Input` do registro, inclusive camadas obsoletas."""
    out: set[str] = set()
    lines = unfenced(task_path.read_text(encoding="utf-8").splitlines())
    for t in parse_tables(lines):
        if not t.header or t.header[0] != "Input":
            continue
        for row in t.rows:
            if prohibited(row.get("Caminho ou saída", ""), task_path.parent, root):
                continue
            target = single_path(row.get("Caminho ou saída", ""), task_path.parent, root)
            if target is not None and contained(target, root):
                out.add(target.resolve().relative_to(root.resolve()).as_posix())
    return out


def inventory(root: Path, audited: set[str], tracked: set[str], untracked: set[str], modified: set[str],
              only: str | None = None) -> dict:
    """Classifica cada arquivo de sdd/tasks: mantido (com motivos) ou candidato à retirada.

    Mantido: registro ou parecer; input de qualquer tabela; citado por texto vivo, por
    `link-origins.json` ou, transitivamente, por texto mantido; script; alterado ou não
    rastreado (bytes fora do histórico); task sem auditoria confirmada. Candidato só é
    arquivo limpo versus HEAD, recuperável por `git show HEAD:<caminho>`.
    """
    scope = {p for p in tracked | untracked if (root / p).is_file() and not (root / p).is_symlink()}
    reasons: dict[str, set[str]] = {p: set() for p in scope}
    records = {p for p in scope if p.count("/") == 2 and p.endswith(".md")}
    for p in records:
        reasons[p].add("registro")
        for ref in recorded_input_paths(root / p, root) & scope:
            reasons[ref].add("input")
    origins_path = root / LINK_ORIGINS
    if origins_path.is_file():
        import json
        for key, entry in json.loads(origins_path.read_text(encoding="utf-8")).items():
            for ref in [key, *(item.get("destination", "").split("#")[0] for item in entry.get("links", [])
                               if isinstance(item, dict))]:
                if ref in scope:
                    reasons[ref].add("link-origins")
    live = [root / name for name in LIVE_TEXTS if (root / name).is_file()]
    for d in LIVE_DIRS:
        live += [q for q in (root / d).rglob("*.md")
                 if q.is_file() and not q.is_symlink() and not q.relative_to(root).as_posix().startswith("sdd/tasks/")]
    for q in live:
        for ref in references(q.read_text(encoding="utf-8", errors="replace"), q.parent, root, scope, None):
            reasons[ref].add("citado-vivo")
    for p in scope:
        suffix = Path(p).suffix.lower()
        if suffix in SCRIPT_SUFFIXES:
            reasons[p].add("script")
        if p in modified:
            reasons[p].add("alterado")
        if p in untracked:
            reasons[p].add("nao-rastreado")
        tid = task_of(p)
        if tid and tid not in audited and not (root / "sdd" / "tasks" / f"{tid}.review.md").is_file():
            reasons[p].add("auditoria-nao-confirmada")
    # Fecho transitivo: texto mantido cita outros arquivos do escopo.
    queue = [p for p in scope if reasons[p] - {"auditoria-nao-confirmada"}]
    scanned: set[str] = set()
    while queue:
        p = queue.pop()
        if p in scanned:
            continue
        scanned.add(p)
        path = root / p
        if path.suffix.lower() not in TEXT_SUFFIXES or path.stat().st_size > SCAN_LIMIT:
            continue
        tid = task_of(p)
        task_dir = root / "sdd" / "tasks" / tid if tid else None
        for ref in references(path.read_text(encoding="utf-8", errors="replace"), path.parent, root, scope, task_dir):
            if ref != p and "citado" not in reasons[ref]:
                reasons[ref].add("citado")
                queue.append(ref)
    files, totals = [], {}
    for p in sorted(scope):
        tid = task_of(p)
        if only and tid != only:
            continue
        size = (root / p).stat().st_size
        kept = bool(reasons[p])
        files.append({"path": p, "bytes": size, "sha256": sha256_bytes((root / p).read_bytes()),
                      "task": tid, "git": "untracked" if p in untracked else ("modified" if p in modified else "clean"),
                      "kept": kept, "reasons": sorted(reasons[p])})
        t = totals.setdefault(tid or "(raiz)", {"files": 0, "bytes": 0, "kept_bytes": 0, "candidate_bytes": 0,
                                                "candidate_files": 0})
        t["files"] += 1
        t["bytes"] += size
        t["kept_bytes" if kept else "candidate_bytes"] += size
        t["candidate_files"] += 0 if kept else 1
    return {"scope": "sdd/tasks", "audited_confirmed": sorted(audited), "totals": totals, "files": files}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="command", required=True)
    nw = sub.add_parser("new", help="cria sdd/tasks/<ID>.md a partir do template")
    nw.add_argument("--root", default=".", type=Path)
    nw.add_argument("--task", required=True, help="ID da task")
    nw.add_argument("--route", required=True, choices=("Local", "Completa"))
    nw.add_argument("--title", required=True, help="título curto, uma linha")
    nw.add_argument("--template", help="template explícito dentro de sdd/ (transição de formato)")
    ev = sub.add_parser("evidence", help="estado e gravação dos hashes da seção 8")
    ev.add_argument("--root", default=".", type=Path)
    ev.add_argument("--task", required=True, help="ID da task")
    mode = ev.add_mutually_exclusive_group()
    mode.add_argument("--write", action="store_true", help="preenche os hashes ainda ausentes")
    mode.add_argument("--check", action="store_true", help="mostra só problemas; exit 1 se houver")
    mode.add_argument("--close", action="store_true",
                      help="fechamento: confere tudo como --check --require-all e, sem problema, grava o selo")
    ev.add_argument("--require-all", action="store_true",
                    help="exige observação vigente com critério atual para cada AC da seção 1")
    inv = sub.add_parser("inventory", help="JSON: bytes, sha256 e motivos de retenção em sdd/tasks")
    inv.add_argument("--root", default=".", type=Path)
    inv.add_argument("--task", help="limita a saída a uma task")
    inv.add_argument("--audited", action="append", default=[],
                     help="ID cuja auditoria o mantenedor confirmou resolvida (repetível)")
    for name in ("tracked", "untracked", "modified"):
        inv.add_argument(f"--{name}", required=True, type=Path,
                         help=f"lista NUL de arquivos {name} sob sdd/tasks (ver listed_paths)")
    args = ap.parse_args(argv)
    root = args.root.resolve()
    if args.command == "new":
        return create(root, args.task, args.route, args.title, args.template)
    if args.command == "inventory":
        import json
        bad = [t for t in [args.task or "", *args.audited] if t and not TASK_ID_RE.fullmatch(t)]
        if bad:
            print(f"ID de task inválido: {bad[0]}", file=sys.stderr)
            return 2
        try:
            lists = [listed_paths(getattr(args, n)) for n in ("tracked", "untracked", "modified")]
            print(json.dumps(inventory(root, set(args.audited), *lists, only=args.task), ensure_ascii=False, indent=1))
        except (OSError, UnicodeDecodeError, ValueError) as exc:
            print(f"erro: {exc}", file=sys.stderr)
            return 2
        return 0
    if not TASK_ID_RE.fullmatch(args.task):
        print(f"ID de task inválido: {args.task}", file=sys.stderr)
        return 2
    path = root / "sdd" / "tasks" / f"{args.task}.md"
    if not path.is_file() or path.is_symlink():
        print(f"task inexistente: sdd/tasks/{args.task}.md", file=sys.stderr)
        return 2
    try:
        if args.write:
            print(f"{write_hashes(parse(path), root)} célula(s) SHA-256 preenchida(s).")
        task = parse(path)
        rows = freshness(task, root)
        free = next_input_id(path)
    except (OSError, UnicodeDecodeError) as exc:
        print(f"erro de leitura: {exc}", file=sys.stderr)
        return 2
    problems = [r for r in rows if r["status"] in PROBLEM_STATUSES]
    # Bruto podado não sustenta observação de task aberta nem o fechamento; depois do selo de
    # um fechamento válido, a poda de bruto descartável é retomada declarada.
    if args.close or not task.meta.get("Estado", "").startswith("concluída"):
        problems += [r for r in rows if r["status"] in ("unavailable", "prohibited") and
                     (args.close or r["status"] == "unavailable")]
    if args.close:
        args.require_all = args.check = True
    if args.require_all:
        observed = {"fresh"} if task.hashed else {"recorded"}
        fresh = {r["id"] for r in rows if r["kind"] == "criterion" and r["status"] in observed
                 and r.get("state") in STATES}
        problems += [{"kind": "criterion", "id": c.id, "recorded": "", "current": c.sha256, "status": "unobserved"}
                     for c in task.criteria if c.id not in fresh]
    # --check não esconde uma saída não recomposta atrás de "0 problemas".
    visible = [r for r in rows if r["status"] in PROBLEM_STATUSES | {"unverifiable", "unavailable", "prohibited"}] \
        if args.check else rows
    if args.require_all and args.check:
        visible += [r for r in problems if r["status"] == "unobserved"]
    for r in visible:
        print(f"{r['status']:<18} {r['kind']:<10} {r['id']:<12} registrado={r['recorded'][:12] or '—'} "
              f"atual={r['current'][:12] or '—'}")
        if r["status"] == "unverifiable":
            print("  limite: saída derivada não recomposta; registrar observação independente e seus limites.")
        elif r["status"] == "prohibited":
            print("  limite: input sob tools/auditor não é lido pelo executor (POL-11); sem conferência de bytes.")
        elif r["status"] == "unavailable":
            print("  limite: bruto retido em .local/evidence/ não está mais disponível; declarar, nunca aprovar com ele.")
    print(f"próximo input livre: {free}")
    if args.close and not problems:
        seal = evidence_seal(task)
        text = path.read_text(encoding="utf-8")
        lines = text.splitlines(keepends=True)
        idx = [i for i, line in enumerate(lines) if SEAL_RE.match(line.strip())]
        new = f"- {SEAL_LABEL} `{seal}`\n"
        if idx:
            lines[idx[-1]] = new
        else:
            lines.append(("" if text.endswith("\n") else "\n") + "\n" + new)
        path.write_text("".join(lines), encoding="utf-8")
        print(f"selo de fechamento gravado: {seal[:12]}")
    elif args.close:
        print("fechamento recusado: evidência ausente, alterada, inválida ou indisponível; selo não gravado.")
    print(f"{len(problems)} problema(s) em {len(rows)} verificação(ões).")
    print("Escopo: hashes de bytes; não recompõe saídas derivadas nem renova observações ou estados de aceite.")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
