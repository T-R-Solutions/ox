#!/usr/bin/env python3
"""Verificação de governança do Ox (somente leitura, stdlib).

Verifica o que vale no SDD (sdd/constitution.md e sdd/workflow.md):
1. SDD: estrutura, tasks e specs pelo validador sdd/tools/validate.py.
2. Constituição: IDs POL/GOV/RQ únicos em sdd/constitution.md.
3. Skills (GOV-04): os diretórios .codex/skills/*/SKILL.md são exatamente as skills da
   tabela da seção "Skills" de sdd/workflow.md, e as excluídas não estão instaladas.
4. Links locais dos .md: arquivo e âncora existentes. Em evidência de task presa por hash,
   link-origins.json pode declarar uma ocorrência indisponível; a declaração não a resolve.
5. GOV-01: os estudos externos não estão na árvore, nem dentro de archives. Membro não regular
   só é aceito num archive de evidência, por hash e por nome, em sealed-archives.json.

Saída 0: PASS. Saída 1: linhas "FAIL: ...". Saída 2: erro de leitura ou configuração.
Um exit 0 não aceita o produto.
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import posixpath
import re
import sys
import unicodedata
from collections import Counter
from pathlib import Path, PurePosixPath
from urllib.parse import unquote, urlsplit

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(Path(__file__).resolve().parent))
_support = importlib.import_module("governance_support")
FINGERPRINTS = _support.FINGERPRINTS
governance_files = _support.governance_files
inspect_bytes = _support.inspect_bytes

WORKFLOW = "sdd/workflow.md"
CONSTITUTION = "sdd/constitution.md"
KIT_AUDITOR = "tools/auditor/"
LINK_ORIGINS = "tools/governance/config/link-origins.json"
SEALED_ARCHIVES = "tools/governance/config/sealed-archives.json"
RULE_ID_RE = re.compile(r"^- ((?:POL|GOV|RQ)-\d+):", re.M)
LINK_RE = re.compile(r"\[[^\]]*\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
INSPECTED_PREFIXES = ("sdd/", "docs/", ".codex/skills/", ".codex/", ".claude/", "tools/governance/", "scripts/")
INSPECTED_ROOT = ("AGENTS.md", "DESIGN.md", "README.md", "NOTICE", "LICENSE")


def load_module(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def read_json(path: Path):
    def no_duplicates(pairs):
        keys = [k for k, _ in pairs]
        if len(keys) != len(set(keys)):
            raise ValueError(f"chave duplicada em {path}")
        return dict(pairs)
    return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=no_duplicates)


def sdd_errors(root: Path) -> list[str]:
    validator = load_module(root / "sdd/tools/validate.py", "ox_sdd_validate")
    errors = [f"SDD: {e}" for e in validator.structure_errors(root)]
    if errors:
        return errors
    pattern = validator.term_pattern(validator.forbidden_terms(root))
    for path in validator.T.find_tasks(root):
        rel = path.relative_to(root).as_posix()
        errors += [f"SDD: {rel}: {e}" for e in validator.task_errors(root, path, pattern)]
    for path in sorted((root / "sdd/specs").glob("*.md")):
        if path.name != "README.md":
            rel = path.relative_to(root).as_posix()
            errors += [f"SDD: {rel}: {e}" for e in validator.spec_errors(path)]
    return errors


def normative_errors(root: Path) -> list[str]:
    """Cada ID POL/GOV/RQ aparece uma única vez como regra da constituição."""
    ids = RULE_ID_RE.findall((root / CONSTITUTION).read_text(encoding="utf-8"))
    return [f"Duplicate local normative ID: {rid}" for rid in sorted({i for i in ids if ids.count(i) > 1})]


def skill_errors(root: Path) -> list[str]:
    """Inventário de .codex/skills igual à tabela da seção Skills do workflow (GOV-04)."""
    sys.path.insert(0, str(root / "sdd/tools"))
    import sddtask
    lines = sddtask.unfenced((root / WORKFLOW).read_text(encoding="utf-8").splitlines())
    section, inside = [], False
    for n, line in lines:
        if line.startswith("## "):
            inside = line.strip() == "## Skills"
        elif inside:
            section.append((n, line))
    mapped: list[str] = []
    excluded: set[str] = set()
    for table in sddtask.parse_tables(section):
        if table.header and table.header[0] == "Skill":
            mapped += [sddtask.strip_code(row["Skill"]) for row in table.rows]
    for _, line in section:
        if line.startswith("Fora do perfil:"):
            excluded |= set(re.findall(r"`([^`]+)`", line))
    errors = []
    if not mapped:
        return [f"Skill table missing in {WORKFLOW}#skills"]
    if len(mapped) != len(set(mapped)):
        errors.append(f"Duplicate skill in {WORKFLOW}#skills")
    skills = root / ".codex/skills"
    installed = {p.parent.name for p in skills.glob("*/SKILL.md")}
    for name in sorted(installed - set(mapped)):
        errors.append(f"Skill not mapped in {WORKFLOW}#skills: {name}")
    for name in sorted(set(mapped) - installed):
        errors.append(f"Mapped skill not installed: {name}")
    for name in sorted(excluded & {p.name for p in skills.iterdir() if p.is_dir()}):
        errors.append(f"Excluded skill installed: {name}")
    return errors


def slug(heading: str) -> str:
    text = re.sub(r"[`*_]|<[^>]+>", "", heading.strip()).lower()
    text = "".join(ch for ch in text if ch.isalnum() or ch in " -" or unicodedata.category(ch) == "Mn")
    return text.replace(" ", "-")


def anchors(path: Path, cache: dict) -> set[str]:
    if path not in cache:
        sys.path.insert(0, str(ROOT / "sdd/tools"))
        import sddtask
        seen: dict[str, int] = {}
        out = set()
        for _, line in sddtask.unfenced(path.read_text(encoding="utf-8").splitlines()):
            m = re.match(r"^#{1,6}\s+(.+?)\s*#*\s*$", line)
            if not m:
                continue
            base = slug(m.group(1))
            n = seen.get(base, 0)
            out.add(base if n == 0 else f"{base}-{n}")
            seen[base] = n + 1
        cache[path] = out
    return cache[path]


def link_path(value: str) -> PurePosixPath:
    """Validate metadata before touching a path, including prohibited Git material."""
    if not isinstance(value, str) or not value or "\\" in value or "\x00" in value:
        raise ValueError("Invalid link origin path")
    path = PurePosixPath(value)
    if (path.is_absolute() or path.as_posix() != value or
            any(part in {".", "..", ".git"} for part in path.parts) or
            path.parts[:2] == ("tools", "auditor")):
        raise ValueError("Invalid or prohibited link origin path")
    return path


def no_link_symlinks(root: Path, rel: PurePosixPath) -> Path:
    """Do not follow symbolic links: their destination may exceed the allowed scope."""
    path = root
    for part in rel.parts:
        path = path / part
        if path.is_symlink():
            raise ValueError("Symbolic link in local link path")
    return path


def link_reference(root: Path, entry: dict) -> tuple[Path, str]:
    """Resolve one reviewed occurrence to a content-bound repository counterpart."""
    if (not isinstance(entry, dict) or
            set(entry) != {"line", "target", "destination", "sha256"} or
            type(entry["line"]) is not int or entry["line"] < 1 or
            not isinstance(entry["target"], str) or not entry["target"] or
            not isinstance(entry["destination"], str) or
            not isinstance(entry["sha256"], str) or
            not re.fullmatch(r"[a-f0-9]{64}", entry["sha256"])):
        raise ValueError("Invalid link reference binding")
    parsed = urlsplit(entry["destination"])
    if parsed.scheme or parsed.netloc or parsed.query or not parsed.path:
        raise ValueError("Invalid link reference destination")
    destination = no_link_symlinks(root, link_path(unquote(parsed.path)))
    if not destination.is_file():
        raise ValueError("Missing link reference counterpart")
    data = destination.read_bytes()
    if hashlib.sha256(data).hexdigest() != entry["sha256"]:
        raise ValueError("Link reference counterpart changed")
    numbered = re.search(r":([0-9]+)$", entry["target"])
    if numbered and not 1 <= int(numbered.group(1)) <= len(data.splitlines()):
        raise ValueError("Invalid link reference line locator")
    if parsed.fragment and destination.suffix != ".md":
        raise ValueError("Link reference fragments require Markdown")
    return destination, unquote(parsed.fragment).lower()


def task_evidence(rel: PurePosixPath) -> bool:
    """Only material inside a task evidence folder, never a live document or a task record."""
    return rel.parts[:2] == ("sdd", "tasks") and len(rel.parts) > 3


def unavailable_links(snapshot: PurePosixPath, entry) -> set[tuple[int, str]]:
    """Occurrences of one hash-bound evidence file whose destination no longer exists.

    The declaration never supplies a counterpart: the link stays unavailable. It covers files
    of removed temporary packages and fragments quoted from another document; link_errors
    rejects a declaration whose target does resolve.
    """
    if (not task_evidence(snapshot) or not isinstance(entry, dict) or
            set(entry) != {"reason", "links"} or not isinstance(entry["reason"], str) or
            not entry["reason"].strip() or not isinstance(entry["links"], list) or not entry["links"]):
        raise ValueError("Invalid unavailable link declaration")
    declared = set()
    for link in entry["links"]:
        if (not isinstance(link, dict) or set(link) != {"line", "target"} or
                type(link["line"]) is not int or link["line"] < 1 or
                not isinstance(link["target"], str) or not re.match(r"[^#/]|/[^/]|#.", link["target"])):
            raise ValueError("Invalid unavailable link occurrence")
        key = (link["line"], link["target"])
        if key in declared:
            raise ValueError("Duplicate unavailable link occurrence")
        declared.add(key)
    return declared


def link_origins(root: Path, files: list[str]) -> tuple[dict, dict, set]:
    """Only explicitly selected snapshots are read; origins supply a lexical base.

    Origin documents may have evolved or disappeared. Their contents are never
    substituted for the bound snapshot. Fragment-only links use that snapshot
    unless a particular occurrence has a content-bound reference of its own.
    """
    manifest = no_link_symlinks(root, link_path(LINK_ORIGINS))
    if not manifest.exists():
        return {}, {}, set()
    if not manifest.is_file():
        raise ValueError("Invalid link origins manifest file")
    data = read_json(manifest)
    if not isinstance(data, dict):
        raise ValueError("Invalid link origins map")
    selected = set(files)
    origins, references, unavailable = {}, {}, set()
    for snapshot, entry in data.items():
        snapshot_rel = link_path(snapshot)
        if (not isinstance(entry, dict) or
                set(entry) - {"links", "unavailable"} != {"origin", "sha256"} or
                not isinstance(entry["sha256"], str) or
                not re.fullmatch(r"[a-f0-9]{64}", entry["sha256"])):
            raise ValueError("Invalid link origin binding")
        if "links" in entry and not isinstance(entry["links"], list):
            raise ValueError("Invalid link references list")
        origin_rel = link_path(entry["origin"])
        if snapshot_rel.suffix != ".md" or origin_rel.suffix != ".md":
            raise ValueError("Link origins require Markdown paths")
        if snapshot not in selected:
            continue
        path = no_link_symlinks(root, snapshot_rel)
        origin = no_link_symlinks(root, origin_rel)
        if not path.is_file() or (origin.exists() and not origin.is_file()):
            raise ValueError("Invalid link origin file")
        if hashlib.sha256(path.read_bytes()).hexdigest() != entry["sha256"]:
            raise ValueError(f"Link origin snapshot changed: {snapshot}")
        origins[snapshot] = origin
        for reference in entry.get("links", []):
            destination = link_reference(root, reference)
            key = (snapshot, reference["line"], reference["target"])
            if key in references:
                raise ValueError("Duplicate link reference occurrence")
            references[key] = destination
        if "unavailable" in entry:
            unavailable |= {(snapshot, *key) for key in unavailable_links(snapshot_rel, entry["unavailable"])}
    if unavailable & references.keys():
        raise ValueError("Link reference declared both bound and unavailable")
    return origins, references, unavailable


def local_link_destination(root: Path, source: Path, target: str) -> Path:
    """Normalize traversal lexically and reject forbidden paths before filesystem IO."""
    parts = list(source.parent.relative_to(root).parts)
    relative = PurePosixPath(target)
    if relative.is_absolute() or "\\" in target or "\x00" in target:
        raise ValueError("Invalid local link target")
    for part in relative.parts:
        if part == "..":
            if not parts:
                raise ValueError("Escaping local link target")
            parts.pop()
        elif part != ".":
            parts.append(part)
    if not parts:
        return root
    rel = link_path(PurePosixPath(*parts).as_posix())
    return no_link_symlinks(root, rel)


def link_target_exists(root: Path, source: Path, path: Path, target: str, fragment: str, cache: dict) -> bool:
    try:
        if not target:
            dest = path
        elif PurePosixPath(target).is_relative_to(root.as_posix()):
            dest = no_link_symlinks(root, link_path(PurePosixPath(target).relative_to(root.as_posix()).as_posix()))
        else:
            dest = local_link_destination(root, source, target)
    except ValueError:
        return False
    return dest.exists() and (not fragment or dest.suffix != ".md" or fragment in anchors(dest, cache))


def link_resolves(root: Path, source: Path, path: Path, parsed, cache: dict) -> bool:
    """Would the target, also without a line suffix or the checkout prefix, name a real file?"""
    fragment = re.sub(r"^l[0-9]+(-l?[0-9]+)?$", "", unquote(parsed.fragment).lower())
    text = unquote(parsed.path)
    if text.startswith("/"):
        text = posixpath.normpath(text)
    targets = {text, re.sub(r"(:[0-9]+(-[0-9]+)?)+$", "", text)}
    return any(link_target_exists(root, source, path, target, fragment, cache) for target in targets)


def link_errors(root: Path, files: list[str]) -> list[str]:
    sys.path.insert(0, str(root / "sdd/tools"))
    import sddtask
    errors, cache = [], {}
    origins, references, unavailable = link_origins(root, files)
    used_references, used_unavailable = set(), set()
    for rel in files:
        if not rel.endswith(".md") or rel.startswith(KIT_AUDITOR):
            continue
        rel_path = link_path(rel)
        try:
            path = no_link_symlinks(root, rel_path)
        except ValueError:
            # Ordinary source symlinks retain the prior skip behavior without
            # following any ancestor. Registered snapshots already failed closed.
            if rel in origins:
                raise
            continue
        source = origins.get(rel, path)
        for number, line in sddtask.unfenced(path.read_text(encoding="utf-8").splitlines()):
            for target in LINK_RE.findall(re.sub(r"`[^`]*`", "", line)):
                parsed = urlsplit(target.strip("<>"))
                if parsed.scheme or parsed.netloc:
                    continue
                key = (rel, number, target)
                if key in unavailable:
                    if link_resolves(root, source, path, parsed, cache):
                        raise ValueError(f"Link declared unavailable resolves: {rel}: {target}")
                    used_unavailable.add(key)
                    continue
                try:
                    if key in references:
                        if key in used_references:
                            raise ValueError("Repeated link reference occurrence")
                        used_references.add(key)
                        dest, fragment = references[key]
                    else:
                        dest = (local_link_destination(root, source, unquote(parsed.path))
                                if parsed.path else path)
                        fragment = unquote(parsed.fragment).lower()
                    if not dest.exists():
                        raise ValueError("Missing local link target")
                except ValueError:
                    errors.append(f"Broken/escaping link: {rel}: {target}")
                    continue
                if fragment and dest.is_file() and dest.suffix == ".md":
                    if fragment not in anchors(dest, cache):
                        errors.append(f"Broken/escaping link: {rel}: {target}")
    if used_references != references.keys():
        raise ValueError("Missing link reference occurrence")
    if used_unavailable != unavailable:
        raise ValueError("Missing unavailable link occurrence")
    return errors


def sealed_archives(root: Path) -> dict[str, dict]:
    """Nonregular members accepted only inside an exact, hash-bound evidence archive."""
    manifest = no_link_symlinks(root, link_path(SEALED_ARCHIVES))
    if not manifest.exists():
        return {}
    data = read_json(manifest)
    if not isinstance(data, dict):
        raise ValueError("Invalid sealed archives map")
    for name, entry in data.items():
        if (not task_evidence(link_path(name)) or not isinstance(entry, dict) or
                set(entry) != {"sha256", "reason", "nonregular"} or
                not isinstance(entry["sha256"], str) or not re.fullmatch(r"[a-f0-9]{64}", entry["sha256"]) or
                not isinstance(entry["reason"], str) or not entry["reason"].strip() or
                not isinstance(entry["nonregular"], list) or not entry["nonregular"] or
                not all(isinstance(member, str) and member for member in entry["nonregular"]) or
                len(set(entry["nonregular"])) != len(entry["nonregular"])):
            raise ValueError("Invalid sealed archive declaration")
    return data


def sealed_errors(rel: str, data: bytes, entry: dict, errors: list[str]) -> list[str]:
    """Drop exactly the declared members; a changed archive or an unused exception fails."""
    if hashlib.sha256(data).hexdigest() != entry["sha256"]:
        return [*errors, f"Sealed archive changed: {rel}"]
    expected = Counter(f"Archive nonregular member: {rel}::{member}" for member in entry["nonregular"])
    observed = Counter(errors)  # a repeated member name needs its own declaration, so it fails
    unused = [f"Unused sealed archive exception: {e}" for e in sorted((expected - observed).elements())]
    return list((observed - expected).elements()) + unused


def external_errors(root: Path, files: list[str]) -> list[str]:
    fingerprints = read_json(root / FINGERPRINTS)
    sealed = sealed_archives(root)
    errors = [f"Missing sealed archive: {rel}" for rel in sorted(sealed.keys() - set(files))]
    for rel in files:
        if not (rel.startswith(INSPECTED_PREFIXES) or rel in INSPECTED_ROOT):
            continue
        path = root / rel
        if path.is_symlink():
            if rel in sealed:
                errors.append(f"Sealed archive changed: {rel}")
            continue
        data = path.read_bytes()
        found = inspect_bytes(rel, data, fingerprints)
        errors += sealed_errors(rel, data, sealed[rel], found) if rel in sealed else found
    return errors


def check(root: Path) -> list[str]:
    files = governance_files(root)
    return (sdd_errors(root) + normative_errors(root) + skill_errors(root)
            + link_errors(root, files) + declaration_errors(root, files) + external_errors(root, files))


def declaration_errors(root: Path, files: list[str]) -> list[str]:
    """A declaration outside the inventory is never checked against bytes, so it fails."""
    manifest = root / LINK_ORIGINS
    entries = read_json(manifest) if manifest.is_file() else {}
    declared = {name for name, entry in entries.items() if isinstance(entry, dict) and "unavailable" in entry}
    return [f"Missing unavailable link source: {name}" for name in sorted(declared - set(files))]


def declared_limits(root: Path) -> str:
    """Accepted exceptions stay visible in a passing result."""
    origins = root / LINK_ORIGINS
    entries = read_json(origins).values() if origins.is_file() else []
    links = sum(len(e["unavailable"]["links"]) for e in entries if "unavailable" in e)
    members = sum(len(e["nonregular"]) for e in sealed_archives(root).values())
    return f"Declared limits: {links} unavailable evidence links, {members} nonregular sealed members."


def main(argv: list[str]) -> int:
    root = ROOT
    if "--root" in argv:
        root = Path(argv[argv.index("--root") + 1]).resolve()
    try:
        errors = check(root)
    except (OSError, ValueError, KeyError, TypeError, UnicodeDecodeError) as exc:
        print("FAIL:", exc)
        return 2
    for error in errors:
        print("FAIL:", error)
    if not errors:
        print("PASS: SDD, normative IDs, skill map, local links and external-content inspection. "
              "No product acceptance.")
        print(declared_limits(root))
    return int(bool(errors))


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
