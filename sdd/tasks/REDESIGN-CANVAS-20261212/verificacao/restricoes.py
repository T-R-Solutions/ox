#!/usr/bin/env python3
"""AC-09 da REDESIGN-CANVAS-20261212: restrições e entregáveis.

Somente leitura. Executar na raiz do repositório:
    python3 sdd/tasks/REDESIGN-CANVAS-20261212/verificacao/restricoes.py
Sai com 0 quando todas as verificações passam; imprime cada uma.

Limites declarados: remedição F0/Q08 e publicação não deixam rastro local
próprio; a remedição só alteraria evidências versionadas (cobertas pela
verificação 2) e a publicação não é observável no repositório.
"""

from __future__ import annotations

import difflib
from collections import Counter
import hashlib
import json
import os
import subprocess
import sys
import tarfile
from pathlib import Path

TASK = Path("sdd/tasks/REDESIGN-CANVAS-20261212")
BASE = TASK / "base"
# Caminhos autorizados pela seção 1.3 do registro (incluindo a emenda
# sobre application/tools registrada na execução).
ALLOWED = (
    "application/crates/ox-ui/",
    "application/crates/ox-app/tests/desktop.rs",
    "application/tools/build_canvas_icons.py",
    "application/tools/check_contrast.py",
    "docs/design/tokens.json",
    "docs/design/surfaces.md",
    "DESIGN.md",
    "sdd/specs/ide-shell.md",
    "sdd/project.md",
    f"{TASK}.md",
    f"{TASK}/",
)


def allowed(path: str) -> bool:
    """Exact name for an authorized file; descendants only for a directory
    (an entry ending in "/")."""
    return any(path.startswith(e) if e.endswith("/") else path == e for e in ALLOWED)


MANIFESTS = (
    "application/Cargo.toml",
    "application/Cargo.lock",
)
DELIVERABLES = {
    "sdd/specs/ide-shell.md": ("REQ-13", "REQ-16", "AC-28"),
    "docs/design/surfaces.md": ("Canvas v3 fidelity — 2026-12-12",),
    "DESIGN.md": ("Canvas v3 fidelity successor — 2026-12-12",),
    "sdd/project.md": ("REDESIGN-CANVAS-20261212",),
}


def git(*args: str) -> str:
    return subprocess.run(
        ["git", *args], capture_output=True, text=True, check=True
    ).stdout


def head_blob_bytes(path: str) -> bytes:
    return subprocess.run(
        ["git", "show", f"HEAD:{path}"], capture_output=True, check=True
    ).stdout


def main() -> int:
    failures = 0

    def report(ok: bool, label: str, detail: str = "") -> None:
        nonlocal failures
        failures += 0 if ok else 1
        print(f"{'PASS' if ok else 'FAIL'} {label}{(': ' + detail) if detail else ''}")

    base_time = (BASE / "head.txt").stat().st_mtime
    base_head = (BASE / "head.txt").read_text().split()[0]

    # 1. Instantâneo-base íntegro.
    sums = {
        line.split()[1]: line.split()[0]
        for line in (BASE / "SHA256SUMS").read_text().splitlines()
        if line.strip()
    }
    for name, digest in sorted(sums.items()):
        actual = hashlib.sha256((BASE / name).read_bytes()).hexdigest()
        report(actual == digest, f"base/{name} confere com SHA256SUMS")

    # 2. Escopo. O instantâneo-base guarda os arquivos do escopo da task
    #    (status filtrado pelos caminhos autorizados); fora dele, a referência
    #    é o HEAD. Arquivo no instantâneo: diferença só em caminho autorizado
    #    (comparação de conteúdo). Arquivo fora do instantâneo que difere do
    #    HEAD: caminho autorizado ou edição preexistente intocada desde a base
    #    (mtime anterior à base; remoção: diretório-pai sem mudança desde a
    #    base). O critério por mtime é um limite declarado.
    with tarfile.open(BASE / "base-working-tree.tar.gz") as tar:
        snapshot = {
            m.name: tar.extractfile(m).read()  # type: ignore[union-attr]
            for m in tar.getmembers()
            if m.isfile()
        }
    current = set(git("ls-files", "-co", "--exclude-standard").splitlines())
    head_blobs = {
        line.split("\t", 1)[1]: line.split()[2]
        for line in git("ls-tree", "-r", "HEAD").splitlines()
    }

    def blob(path: str) -> str:
        data = Path(path).read_bytes()
        header = f"blob {len(data)}\0".encode()
        return hashlib.sha1(header + data).hexdigest()  # noqa: S324 - Git object id

    def untouched(path: str) -> bool:
        if os.path.isfile(path):
            return os.stat(path).st_mtime <= base_time
        parent = Path(path).parent
        while not parent.exists():
            parent = parent.parent
        return parent.stat().st_mtime <= base_time

    in_scope_changes: list[str] = []
    outside: list[str] = []
    preexisting = 0
    removed: list[str] = []
    for path in sorted(current | set(head_blobs) | set(snapshot)):
        exists = os.path.isfile(path)
        if path in snapshot:
            same = exists and Path(path).read_bytes() == snapshot[path]
        elif path in head_blobs:
            same = exists and blob(path) == head_blobs[path]
        else:
            same = False  # untracked and not in the snapshot
        if same:
            continue
        if not exists:
            removed.append(path)
        if allowed(path):
            in_scope_changes.append(path)
        elif path not in snapshot and untouched(path):
            preexisting += 1
        else:
            outside.append(path)
    report(
        not outside,
        f"{len(in_scope_changes)} arquivos diferem da base em caminhos autorizados; "
        f"{preexisting} arquivos preexistentes fora do escopo (editados ou não versionados) intocados desde a base",
        ", ".join(outside),
    )
    # Inventário completo, para conferência fora do repositório.
    for path in in_scope_changes:
        print(f"INFO alterado em caminho autorizado: {path}")
    for path in removed:
        print(f"INFO removido: {path}")
    report(
        all(allowed(f) or untouched(f) for f in removed),
        f"{len(removed)} remoções em relação à base/HEAD, todas autorizadas ou preexistentes",
        ", ".join(removed),
    )

    # 2b. Edições preexistentes dentro do escopo preservadas (comparação
    #     posicional em três vias). Para cada arquivo do instantâneo que já
    #     diferia do HEAD na base, cada trecho da edição preexistente
    #     (HEAD -> instantâneo) é localizado no instantâneo e seguido pelo
    #     alinhamento instantâneo -> atual: "mantido" quando a task não tocou
    #     a região (nem inseriu no ponto de uma exclusão); "revertido" quando,
    #     no bloco alterado pela task, trocar as linhas do trecho pelas do HEAD
    #     (sozinho ou com os demais trechos do bloco) reproduz exatamente o
    #     atual; "revertido em parte" quando, no bloco reescrito, uma linha
    #     acrescentada pela edição preexistente é apagada sem substituição ou
    #     uma linha do HEAD retirada por ela volta no mesmo ponto; "reescrito"
    #     nos demais casos. Falha com qualquer reversão fora das exceções.
    #     Limite declarado: reescrita não é julgada semanticamente; a lista dos
    #     trechos reescritos é impressa para conferência.
    def pre_hunks(a: list[str], b: list[str]) -> list[tuple[int, int, int, int]]:
        ops = difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes()
        return [(i1, i2, j1, j2) for op, i1, i2, j1, j2 in ops if op != "equal"]

    def touches(a1: int, a2: int, b1: int, b2: int) -> bool:
        """Overlap of [a1, a2) and [b1, b2); an empty range touches at its point."""
        if a1 == a2 or b1 == b2:
            return b1 <= a2 and a1 <= b2
        return a1 < b2 and b1 < a2

    def classify(head: list[str], snap: list[str], cur: list[str]) -> list[tuple[str, int]]:
        pre = pre_hunks(head, snap)
        ops = difflib.SequenceMatcher(None, snap, cur, autojunk=False).get_opcodes()
        changed = [(s1, s2) for op, s1, s2, _, _ in ops if op != "equal"]

        def to_cur(x: int, end: bool) -> int:
            # Snapshot boundary -> current index. A task change that starts
            # (window start) or ends (window end) at the boundary wins, so an
            # insertion at that point falls inside the window.
            for op, a1, a2, b1, b2 in ops:
                if op != "equal" and (a2 if end else a1) == x:
                    return b2 if end else b1
            for op, a1, a2, b1, _ in ops:
                if op == "equal" and a1 <= x <= a2:
                    return b1 + (x - a1)
            return len(cur)

        out = []
        for i1, i2, j1, j2 in pre:
            if not any(touches(s1, s2, j1, j2) for s1, s2 in changed):
                out.append(("mantido", j1))
                continue
            # Comparison window: the hunk plus every task change and every
            # pre-existing hunk that touches it, closed transitively, so both
            # sides are compared over the same snapshot range.
            w1, w2 = j1, j2
            grown = True
            while grown:
                grown = False
                for a1, a2 in changed + [(h[2], h[3]) for h in pre]:
                    if touches(a1, a2, w1, w2) and (a1 < w1 or a2 > w2):
                        w1, w2, grown = min(w1, a1), max(w2, a2), True
            target = cur[to_cur(w1, end=False):to_cur(w2, end=True)]
            inside = [h for h in pre if w1 <= h[2] and h[3] <= w2]

            def substitute(selected: list[tuple[int, int, int, int]]) -> list[str]:
                rebuilt, pos = [], w1
                for h1, h2, k1, k2 in selected:
                    rebuilt += snap[pos:k1] + head[h1:h2]
                    pos = k2
                return rebuilt + snap[pos:w2]

            if substitute([(i1, i2, j1, j2)]) == target or substitute(inside) == target:
                out.append(("revertido", j1))
                continue
            # Reversão parcial: linha acrescentada pela edição preexistente
            # apagada sem substituição, ou linha do HEAD retirada por ela que
            # volta a ser inserida no mesmo ponto.
            # Restauração: uma linha do HEAD retirada por este trecho aparece no
            # atual da janela mais vezes que no instantâneo da janela (contagem,
            # independente de onde começa o bloco da task).
            # Rótulos também exatos: linhas inteiras, vazias incluídas.
            window_before = Counter(snap[w1:w2])
            window_after = Counter(target)
            restored = [line for line in set(head[i1:i2]) if window_after[line] > window_before[line]]
            # Perda: linha acrescentada por este trecho apagada sem substituição.
            # Restauração no ponto: bloco da task que começa dentro do trecho e
            # reinsere linha do HEAD retirada por ele (mesmo que a contagem da
            # janela não suba, por a linha ter saído de outro ponto).
            removed_head = set(head[i1:i2])
            lost = []
            sub = difflib.SequenceMatcher(None, snap[w1:w2], target, autojunk=False)
            for op, k1, k2, m1, m2 in sub.get_opcodes():
                a1, a2 = w1 + k1, w1 + k2
                if op == "delete" and j1 < j2 and a1 < j2 and j1 < a2:
                    lost += [snap[k] for k in range(max(a1, j1), min(a2, j2))]
                if op in ("insert", "replace") and j1 <= a1 <= j2:
                    restored += [line for line in target[m1:m2] if line in removed_head]
            # Preservado: toda linha acrescentada por este trecho continua na
            # janela (contagem) e nenhuma linha do HEAD retirada por ele volta;
            # a task só acrescentou ou moveu ao redor. Qualquer outro caso é
            # alteração da edição preexistente e precisa de autorização, seja
            # qual for o rótulo (o rótulo é só informativo: a fronteira entre
            # reescrita e reversão parcial não é decidível pelo texto).
            # Critério estrito e exato (sem strip, linhas vazias incluídas): na
            # janela a task só inseriu linhas (nenhuma substituição, exclusão ou
            # reordenação) e nenhuma linha inserida é linha do HEAD retirada por
            # este trecho.
            removed_exact = set(head[i1:i2])
            window_ops = difflib.SequenceMatcher(None, snap[w1:w2], target, autojunk=False).get_opcodes()
            # Trecho que só excluiu linhas do HEAD não tem o que perder; basta
            # que nada do que a task pôs na janela seja uma dessas linhas.
            only_inserts = j1 == j2 or all(op in ("equal", "insert") for op, *_ in window_ops)
            reinserted = any(
                line in removed_exact
                for op, _, _, m1, m2 in window_ops
                if op in ("insert", "replace")
                for line in target[m1:m2]
            )
            if only_inserts and not reinserted and not restored:
                out.append(("preservado", j1))
                continue
            out.append(("revertido em parte" if restored or lost else "reescrito", j1))
        return out

    # Autoteste do classificador (HEAD, instantâneo, atual -> classificação).
    # Os rótulos "reescrito" e "revertido em parte" exigem a mesma autorização
    # explícita; o autoteste fixa que nenhum caso de perda ou restauração cai em
    # "mantido" ou "preservado", os únicos estados que dispensam autorização.
    # incluindo os contraexemplos apontados pelo verificador nas rodadas 12-15.
    cases = [
        (["a", "b"], ["a", "x", "y", "b"], ["a", "x", "y", "b", "z"], "mantido"),
        (["a", "b", "c", "d"], ["a", "B", "c", "d"], ["a", "B", "c", "D"], "mantido"),
        (["a", "b"], ["a", "x", "y", "b"], ["a", "b"], "revertido"),
        (["a", "c", "b"], ["a", "b"], ["a", "c", "b"], "revertido"),
        (["x", "k", "y", "k"], ["x", "y", "k"], ["x", "k", "y", "k"], "revertido"),
        (["a", "b"], ["a", "x", "y", "b"], ["a", "y", "b"], "revertido em parte"),
        (["a", "deleted", "b", "c"], ["a", "b", "c"], ["A", "deleted", "b", "c"], "revertido em parte"),
        (["a", "old1", "old2", "b"], ["a", "new1", "new2", "b"], ["A", "old1", "new2", "b"], "revertido em parte"),
        (["a", "b", "c"], ["a", "x", "b", "c"], ["A", "b", "c"], "reescrito"),
        (["a", "b"], ["a", "x", "y", "b"], ["A", "y", "b"], "reescrito"),
        (["a", "b"], ["a", "x", "b"], ["a", "x", "n", "b"], "preservado"),
        (["a", "b"], ["a", "x", "b"], ["n", "a", "x", "b"], "mantido"),
        (["a", "    value", "b"], ["a", "value", "b"], ["A", "    value", "b"], "revertido em parte"),
        (["a", "", "b"], ["a", "b"], ["A", "", "b"], "revertido em parte"),
        (["a", "b"], ["a", "x", "", "b"], ["A", "x", "b"], "revertido em parte"),
        (["a", "b"], ["a", "x", "y", "b"], ["a", "y", "x", "b"], "revertido em parte"),
        (["a", "b"], ["a", "x", "y", "b"], ["a", "x", "n", "y", "b"], "preservado"),
        (["a", "gone", "b", "c"], ["a", "b", "c"], ["a", "b", "C"], "mantido"),
        (["a", "gone", "b", "c"], ["a", "b", "c"], ["a", "B", "c"], "preservado"),
        (["a", "gone", "b", "c"], ["a", "b", "c"], ["a", "gone", "B", "c"], "revertido em parte"),
        (["a", "b"], ["a", "x", "b"], ["a", "q", "b"], "reescrito"),
    ]
    # Mesmos casos em bytes com terminador, e os contraexemplos da rodada 16.
    cases += [
        (b"a\nb\n".splitlines(keepends=True), b"a\r\nb\r\n".splitlines(keepends=True),
         b"a\nb\n".splitlines(keepends=True), "revertido"),
        (b"a\nb\n".splitlines(keepends=True), b"a\nb".splitlines(keepends=True),
         b"a\nb\n".splitlines(keepends=True), "revertido"),
    ]
    scope_cases = {
        "application/crates/ox-app/tests/desktop.rs": True,
        "application/crates/ox-app/tests/desktop.rs.extra": False,
        "application/tools/check_contrast.py.extra": False,
        "application/tools/build_canvas_icons.py.extra": False,
        "application/crates/ox-ui/src/desktop/kit.rs": True,
        "DESIGN.md.bak": False,
        f"{TASK}.md": True,
        f"{TASK}.mdx": False,
    }
    scope_wrong = [k for k, v in scope_cases.items() if allowed(k) != v]
    report(not scope_wrong, f"autoteste do escopo por nome exato ({len(scope_cases)} casos)", ", ".join(scope_wrong))

    wrong = []
    for head_case, snap_case, cur_case, expected in cases:
        got = [state for state, _ in classify(head_case, snap_case, cur_case)]
        if got != [expected]:
            wrong.append(f"{snap_case}->{cur_case}: {got} (esperado {expected})")
    report(not wrong, f"autoteste do classificador de preservação ({len(cases)} casos)", "; ".join(wrong))

    # Exceção autorizada pelo usuário em 2026-12-12 e registrada nas Restrições
    # do contrato: exatamente estas três reversões do redesenho anterior (sem
    # commit na base), substituído por esta task. O conteúdo original permanece
    # em base/base-working-tree.tar.gz. Qualquer outra reversão reprova.
    deliberate = {
        "application/crates/ox-ui/src/desktop/glyphs.rs:1": "glifos próprios substituídos pela arte do canvas (canvas_icons.rs)",
        "application/crates/ox-ui/src/desktop/panes.rs:1": "blocos de painel substituídos por desktop/kit.rs",
        "application/crates/ox-ui/src/desktop.rs:19": "declaração `mod glyphs;` removida com o arquivo",
    }
    # Segunda exceção autorizada pelo usuário em 2026-12-12 (rodada 10): remoção
    # de partes do redesenho anterior das mesmas telas, dentro de trechos que a
    # task reescreveu. Lista exata, linha do instantâneo da base.
    partial_authorized = {
        "application/crates/ox-app/tests/desktop.rs:1444": "passo de teclado do teste nativo antigo",
        "application/crates/ox-ui/src/desktop.rs:577": "faixa de ids PIN_BASE da lista antiga de recentes",
        "application/crates/ox-ui/src/desktop.rs:1033": "ordem de foco antiga do inspetor de S01",
        "application/crates/ox-ui/src/desktop.rs:1099": "hint dos controles de entrada antigos",
        "application/crates/ox-ui/src/desktop.rs:1119": "argumentos do hint dos controles de entrada antigos",
        "application/crates/ox-ui/src/desktop/charts.rs:1": "stacked_bar e auxiliares do gráfico antigo",
        "application/crates/ox-ui/src/desktop/chrome.rs:322": "fechamento de estilo antigo do chrome",
        "application/crates/ox-ui/src/desktop/chrome.rs:481": "cor esmaecida antiga dos menus",
        "application/crates/ox-ui/src/desktop/chrome.rs:509": "comentário da sombra do painel antigo",
        "application/crates/ox-ui/src/desktop/plugins.rs:1": "cabeçalho antigo de Plugins",
        "application/crates/ox-ui/src/desktop/settings.rs:1": "Page::description e rodapé antigos de Configurações",
        "application/crates/ox-ui/src/desktop/start.rs:1": "PIN_BASE, glifos e aviso de redefinição antigos de S01",
        "application/crates/ox-ui/src/desktop/views.rs:403": "action_tile antigo",
        "application/crates/ox-ui/src/desktop/views.rs:443": "estilo panes::shaped antigo",
        "application/crates/ox-ui/src/desktop/views.rs:1211": "argumentos do trilho antigo",
        "application/crates/ox-ui/src/desktop/views.rs:527": "cabeçalho da Central reescrito (exceção da rodada 13)",
    }
    # Terceira exceção autorizada pelo usuário em 2026-12-13 (rodada 14): os
    # demais trechos preexistentes que a task alterou (antes aceitos sem lista
    # como "reescritos"); descrição em alterados-autorizados-r14.txt.
    for where in (
        "application/crates/ox-app/tests/desktop.rs:804",
        "application/crates/ox-ui/src/desktop.rs:23",
        "application/crates/ox-ui/src/desktop.rs:31",
        "application/crates/ox-ui/src/desktop.rs:175",
        "application/crates/ox-ui/src/desktop.rs:518",
        "application/crates/ox-ui/src/desktop.rs:751",
        "application/crates/ox-ui/src/desktop.rs:842",
        "application/crates/ox-ui/src/desktop.rs:964",
        "application/crates/ox-ui/src/desktop.rs:979",
        "application/crates/ox-ui/src/desktop.rs:988",
        "application/crates/ox-ui/src/desktop.rs:1017",
        "application/crates/ox-ui/src/desktop.rs:1020",
        "application/crates/ox-ui/src/desktop.rs:1379",
        "application/crates/ox-ui/src/desktop.rs:1729",
        "application/crates/ox-ui/src/desktop.rs:1880",
        "application/crates/ox-ui/src/desktop.rs:1959",
        "application/crates/ox-ui/src/desktop.rs:2047",
        "application/crates/ox-ui/src/desktop.rs:2121",
        "application/crates/ox-ui/src/desktop.rs:2280",
        "application/crates/ox-ui/src/desktop.rs:2348",
        "application/crates/ox-ui/src/desktop.rs:2539",
        "application/crates/ox-ui/src/desktop.rs:2543",
        "application/crates/ox-ui/src/desktop.rs:3073",
        "application/crates/ox-ui/src/desktop.rs:3143",
        "application/crates/ox-ui/src/desktop/chrome.rs:5",
        "application/crates/ox-ui/src/desktop/chrome.rs:15",
        "application/crates/ox-ui/src/desktop/chrome.rs:46",
        "application/crates/ox-ui/src/desktop/chrome.rs:48",
        "application/crates/ox-ui/src/desktop/chrome.rs:52",
        "application/crates/ox-ui/src/desktop/chrome.rs:375",
        "application/crates/ox-ui/src/desktop/chrome.rs:408",
        "application/crates/ox-ui/src/desktop/chrome.rs:434",
        "application/crates/ox-ui/src/desktop/chrome.rs:475",
        "application/crates/ox-ui/src/desktop/chrome.rs:495",
        "application/crates/ox-ui/src/desktop/chrome.rs:514",
        "application/crates/ox-ui/src/desktop/chrome.rs:525",
        "application/crates/ox-ui/src/desktop/project_facts.rs:1",
        "application/crates/ox-ui/src/desktop/views.rs:1",
        "application/crates/ox-ui/src/desktop/views.rs:991",
    ):
        partial_authorized[where] = "trecho alterado pela task (exceção da rodada 14)"
    partial_at: list[str] = []
    counts = {"mantido": 0, "preservado": 0, "reescrito": 0, "revertido": 0, "revertido em parte": 0}
    edited_files = 0
    reverted: list[str] = []
    rewritten_at: list[str] = []
    for path, data in sorted(snapshot.items()):
        if path.startswith(f"{TASK}"):
            continue
        try:
            head = head_blob_bytes(path)
        except subprocess.CalledProcessError:
            head = b""
        if head == data:
            continue
        edited_files += 1
        now = Path(path).read_bytes() if os.path.isfile(path) else b""
        for state, line in classify(
            # Bytes exatos, com terminadores: CRLF, LF final ou bytes não UTF-8
            # revertidos também contam.
            head.splitlines(keepends=True),
            data.splitlines(keepends=True),
            now.splitlines(keepends=True),
        ):
            counts[state] += 1
            if state == "revertido":
                reverted.append(f"{path}:{line + 1}")
            elif state == "revertido em parte":
                partial_at.append(f"{path}:{line + 1}")
            elif state == "reescrito":
                rewritten_at.append(f"{path}:{line + 1}")
    # Toda edição preexistente alterada pela task (reescrita ou revertida em
    # parte) precisa estar na lista exata autorizada; só "mantido" e
    # "preservado" dispensam autorização.
    altered = partial_at + rewritten_at
    undeclared = [r for r in reverted if r not in deliberate]
    undeclared += [r for r in altered if r not in partial_authorized]
    stale = sorted((set(deliberate) - set(reverted)) | (set(partial_authorized) - set(altered)))
    report(
        not undeclared and not stale,
        f"edições preexistentes no escopo ({edited_files} arquivos): {counts['mantido']} trechos "
        f"mantidos, {counts['preservado']} preservados com acréscimos, {counts['reescrito']} reescritos pela task, {counts['revertido']} revertidos ao HEAD, "
        f"{counts['revertido em parte']} revertidos em parte; reversões exatamente as autorizadas "
        f"pelo usuário (Restrições do contrato)",
        ", ".join(undeclared + [f"autorizada e não encontrada: {s}" for s in stale]),
    )
    for where, why in sorted(deliberate.items()):
        print(f"INFO reversão autorizada {where}: {why}")
    for where, why in sorted(partial_authorized.items()):
        state = "revertido em parte" if where in partial_at else "reescrito"
        print(f"INFO trecho alterado autorizado ({state}) {where}: {why}")
    print("INFO trechos preexistentes reescritos pela task: " + (", ".join(rewritten_at) or "nenhum"))

    # 3. Sem dependências novas: manifest do ox-ui idêntico à base (conteúdo);
    #    manifests do workspace sem modificação desde a base.
    report(
        Path("application/crates/ox-ui/Cargo.toml").read_bytes()
        == snapshot.get("application/crates/ox-ui/Cargo.toml", head_blob_bytes("application/crates/ox-ui/Cargo.toml")),
        "ox-ui/Cargo.toml idêntico à base (conteúdo)",
    )
    for manifest in MANIFESTS:
        report(untouched(manifest), f"{manifest} sem modificação desde a base")

    # 4. Ações proibidas.
    head = git("rev-parse", "HEAD").strip()
    report(head == base_head, "HEAD igual ao da base (sem commit)", head)
    staged = git("diff", "--cached", "--name-only").strip()
    report(not staged, "índice vazio (sem stage)", staged.replace("\n", ", "))
    pushes = []
    for log in Path(".git/logs/refs/remotes").rglob("*"):
        if log.is_file():
            for line in log.read_text(errors="replace").splitlines():
                fields = line.split("\t", 1)[0].split()
                if len(fields) >= 2 and fields[-2].isdigit() and int(fields[-2]) > base_time:
                    pushes.append(f"{log.name}: {line.split(chr(9))[-1]}")
    report(not pushes, "nenhuma atualização de ref remota após a base (sem push/fetch)",
           "; ".join(pushes))
    runs = []
    for result in Path(".local/logs").rglob("*--results.json.log"):
        try:
            data = json.loads(result.read_text())
        except (OSError, ValueError):
            continue
        if data.get("generated_epoch", 0) > base_time:
            runs.append((result.name.split("--")[0], data.get("profile")))
    full = [run for run, profile in runs if profile not in ("quick", "standard")]
    report(not full, f"{len(runs)} execuções do automate após a base, nenhuma do perfil full",
           ", ".join(full))

    # 5. Entregáveis documentais.
    for path, anchors in DELIVERABLES.items():
        text = Path(path).read_text(encoding="utf-8")
        missing = [a for a in anchors if a not in text]
        report(not missing, f"{path} contém {', '.join(anchors)}", ", ".join(missing))

    print(f"exit={1 if failures else 0}")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
