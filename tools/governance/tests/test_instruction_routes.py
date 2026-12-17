"""Static instruction contracts and real plan-only CLI routing; no model execution.

Profiles and the workflow are checked by structure (TOML fields, existing anchors, single
location of commands, model values and rule text), never by frozen wording.
"""

import importlib
import json
import os
import re
import shlex
import subprocess
import sys
import tomllib
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
COMMON = "sdd/workflow.md"
GUIDE = "docs/development/replicar-governanca.md"
SKILL = ".codex/skills/commit-governance/SKILL.md"
CONFIG = ".codex/config.toml"
NORMATIVE = ("AGENTS.md", "sdd/constitution.md", "sdd/project.md", COMMON,
             "sdd/templates/task.md", "sdd/templates/spec.md")
# Profiles only point to the workflow: any script, flag or tool invocation is a copied procedure.
COMMAND_RE = re.compile(r"\b[\w-]+\.(?:py|sh)\b|(?<![\w-])--[a-z]|\b(?:python3?|cargo|git|bash)\b")
EFFORT_RE = r"\b{}\b"
SHINGLE = 8
sys.dont_write_bytecode = True


def agent_text(source):
    return (ROOT / source).read_text()


def sections(text):
    return dict(
        re.findall(r"^## ([^\n]+)\n(.*?)(?=^## |\Z)", text, re.MULTILINE | re.DOTALL)
    )


def table_rows(text):
    """Data cells from Markdown tables, without formatting or separator rows."""
    return [
        [cell.strip().strip("*`") for cell in line.strip().strip("|").split("|")]
        for line in text.splitlines()
        if line.startswith("|") and not re.fullmatch(r"[| :\-]+", line)
    ][1:]


def anchors(text):
    return {
        re.sub(r"[^\w\- ]", "", h.strip().lower()).replace(" ", "-")
        for h in re.findall(r"^#{1,6} (.+)$", text, re.MULTILINE)
    }


def profiles():
    return {p.stem: tomllib.loads(p.read_text()) for p in sorted((ROOT / ".codex/agents").glob("*.toml"))}


def toml_paths():
    return [CONFIG, *sorted(str(p.relative_to(ROOT)) for p in (ROOT / ".codex/agents").glob("*.toml"))]


def normative_texts():
    """Rule text per file: whole Markdown; for TOML, comments, description and instructions."""
    texts = {path: [agent_text(path)] for path in NORMATIVE}
    for path in toml_paths():
        raw = agent_text(path)
        data = tomllib.loads(raw)
        texts[path] = [line for line in raw.splitlines() if line.lstrip().startswith("#")]
        texts[path] += [str(data[k]) for k in ("description", "developer_instructions") if k in data]
    return texts


def shingles(text, width=SHINGLE):
    words = re.findall(r"\w+", text.lower())
    return {" ".join(words[i:i + width]) for i in range(len(words) - width + 1)}


def guide_authorities():
    """Authorities adapted by the guide; auditor content is outside this guard's scope."""
    constitution = agent_text("sdd/constitution.md")
    constitution = re.sub(r"^- POL-11\b.*?(?=^## |^- |\Z)", "", constitution, flags=re.M | re.S)
    project = sections(agent_text("sdd/project.md"))
    project.pop("Auditoria independente", None)
    return {
        "AGENTS.md": agent_text("AGENTS.md"),
        "sdd/constitution.md": constitution,
        "sdd/project.md": "\n\n".join(project.values()),
        "sdd/templates/spec.md": agent_text("sdd/templates/spec.md"),
    }


def guide_rule_copies(guide, authorities):
    # A run of 24 words catches copied models while allowing short identifiers and instructions.
    copied = shingles(guide, width=24)
    return {source: sorted(copied & shingles(text, width=24))
            for source, text in authorities.items() if copied & shingles(text, width=24)}


def model_names(model):
    """Identifier and display form (`gpt-<version>-<name>` -> `<Name> <version>`) of a model."""
    names = {model}
    m = re.fullmatch(r"gpt-([\d.]+)-([a-z]+)", model)
    if m:
        names.add(f"{m.group(2).capitalize()} {m.group(1)}")
    return names


def complete_recipe(text):
    """Read the documented command as argv, never evaluate its shell source."""
    section = sections(text)["Verificação completa"]
    block = re.search(r"```bash\n(.*?)```", section, re.DOTALL).group(1)
    tokens = shlex.split(block.replace("\\\n", " "))
    environment = {}
    while tokens and re.match(r"^[A-Z_]+=", tokens[0]):
        key, value = tokens.pop(0).split("=", 1)
        environment[key] = value.replace("$PWD", str(ROOT))
    return environment, tokens


def validation_context_conflicts(workflow, template):
    """Detect the two former self-validation escape hatches, without executing agents."""
    stage = re.search(r"^### 8\. [^\n]*\n(.*?)(?=^### |^## |\Z)", workflow, re.M | re.S)
    context = re.search(r"^Contexto do validador: (.+)$", template, re.M)
    conflicts = set()
    if stage and re.search(r"\([^)]*Local[^)]*\braiz\b[^)]*\)", stage.group(1), re.I):
        conflicts.add("local-self-validation")
    if context and re.search(r"\bmesmo contexto\b", context.group(1), re.I):
        conflicts.add("inherited-context-option")
    return conflicts


class InstructionRoutes(unittest.TestCase):
    def test_routes_separate_known_coordination_from_material_risk(self):
        route_text = sections(agent_text(COMMON))["Rotas"]
        routes = {row[0]: row[1:] for row in table_rows(route_text)}
        self.assertEqual(set(routes), {"Consulta", "Local", "Completa"})
        cases = {
            # A question requires no file edits; a reversible isolated fix needs no coordination.
            "Consulta": (r"sem alterar arquivos",),
            "Local": (r"conhecidos", r"reversível", r"sem necessidade de coordenação", r"sem risco material"),
            # A coordinated implementation can keep known contracts and still require the full route.
            "Completa": (r"componentes(?: ou |/)consumidores", r"execução", r"verificação conjunta",
                         r"risco material", r"incerteza relevante"),
        }
        for route, conditions in cases.items():
            for condition in conditions:
                with self.subTest(route=route, condition=condition):
                    self.assertRegex(routes[route][0], condition)
        self.assertIn("NOT APPLICABLE", routes["Local"][1])
        self.assertIn("Skills lidas", routes["Local"][1])
        self.assertIn("Todas as seções", routes["Completa"][1])
        for risk in ("autorização", "evidência/gates", "integridade", "dados persistidos",
                     "concorrência", "migração", "compatibilidade", "recuperação"):
            with self.subTest(risk=risk):
                self.assertIn(risk, route_text)

    def test_triage_assigns_all_four_cases_and_escalates_new_risk(self):
        triage = re.search(r"^### Triagem\n(.*?)(?=^#{2,3} |\Z)",
                           agent_text(COMMON), re.M | re.S).group(1)
        rows = table_rows(triage)
        cases = (
            ("Consulta", ("Consulta",), "A raiz", None),
            ("Local", ("Local",), "A raiz", None),
            ("coordenação conhecida", ("Completa", "coordenação", "sem risco material"),
             "ec_orquestrador_normal", "ec_orquestrador_alta"),
            ("risco novo", ("Completa", "risco material", "risco novo"),
             "ec_orquestrador_alta", "ec_orquestrador_normal"),
        )
        for name, conditions, executor, forbidden in cases:
            with self.subTest(case=name):
                matches = [row for row in rows if all(c in row[0] for c in conditions)]
                self.assertEqual(len(matches), 1, f"{name}: executor deve ser inequívoco")
                self.assertIn(executor, matches[0][1])
                if forbidden:
                    self.assertNotIn(forbidden, matches[0][1])
        routes = sections(agent_text(COMMON))["Rotas"]
        self.assertRegex(routes, r"Risco novo[^.]*Completa[^.]*perfil alto")

    def test_common_reading_precedes_details_and_links_conditional_sources(self):
        workflow = agent_text(COMMON)
        common_end = workflow.index("## Detalhes por etapa\n")
        positions = [workflow.index(heading) for heading in (
            "## Entrada e leitura comum\n", "### 0. Entrada\n", "### Triagem\n",
            "## Rotas\n", "## Etapas\n", "## Detalhes por etapa\n", "### 1. Prompt\n")]
        self.assertEqual(positions, sorted(positions))
        common = workflow[:common_end]
        for source in ("constitution.md", "project.md"):
            self.assertIn(f"]({source})", common)
        for anchor in ("identificação-e-revisões", "1-prompt", "skills", "agentes",
                       "delegação", "8-validar", "evidência-e-retomada"):
            with self.subTest(anchor=anchor):
                self.assertIn(f"](#{anchor})", common)
                self.assertIn(anchor, anchors(workflow))
        self.assertEqual(re.findall(r"^### ([0-9])\.", workflow, re.M), list("0123456789"))

    def test_replication_guide_rejects_fenced_and_unfenced_authority_copies(self):
        guide = agent_text(GUIDE)
        authorities = guide_authorities()
        self.assertEqual(guide_rule_copies(guide, authorities), {})
        for source, text in authorities.items():
            for fence in ("", "~~~markdown\n"):
                with self.subTest(source=source, fenced=bool(fence)):
                    candidate = guide + "\n" + fence + text + ("\n~~~" if fence else "")
                    self.assertIn(source, guide_rule_copies(candidate, authorities))

    def test_commit_affirmative_resolves_current_complete_recipe(self):
        workflow = agent_text(COMMON)
        choice = re.search(r"^### Escolha antes do stage\n(.*?)(?=^## )", workflow, re.M | re.S).group(1)
        yes = choice.split("- **Sim:**", 1)[1].split("- **Não:**", 1)[0]
        self.assertIn("scripts/README.md", yes)
        self.assertIn("](#verificação-completa)", yes)
        # A copied executable command reintroduces a second recipe owner.
        self.assertNotRegex(yes, r"`(?:bash |\./)?scripts/automate\.sh[^`]*`")
        self.assertNotIn("TOOLBOX_BIN=", agent_text("AGENTS.md"))
        self.assertIn("sdd/workflow.md#verificação-completa", agent_text("AGENTS.md"))
        environment, argv = complete_recipe(workflow)
        self.assertEqual(argv, ["./scripts/automate.sh", "run", "--scope", "complete"])
        self.assertEqual(
            set(environment), {"TOOLBOX_BIN", "TOOLBOX_SELINUX_LABEL", "CARGO_HOME"}
        )
        self.assertEqual(environment["TOOLBOX_SELINUX_LABEL"], "shared")
        self.assertTrue(Path(environment["TOOLBOX_BIN"]).is_absolute())
        self.assertEqual(environment["CARGO_HOME"], str(ROOT / ".cache/ox/cargo-home"))

    def test_plan_only_selection_matches_catalog_without_running_checks(self):
        environment, argv = complete_recipe(agent_text(COMMON))
        argv[1] = "plan"
        run = subprocess.run(
            ["/bin/bash", *argv],
            cwd=ROOT,
            env=dict(os.environ, **environment),
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(run.returncode, 0, run.stderr)
        planned = json.loads(run.stdout)
        names = [row[0] for row in planned]
        catalog = json.loads((ROOT / "scripts/config/automation.json").read_text())
        expected = {
            name
            for surface in catalog["selection"]["surfaces"].values()
            for name in surface
        }
        self.assertEqual(set(names), expected)
        self.assertEqual(len(names), len(set(names)))
        self.assertTrue(set(catalog["selection"]["complete_only"]) <= set(names))
        legacy = subprocess.run(
            ["/bin/bash", "scripts/automate.sh", "--scope", "full", "--plan"],
            cwd=ROOT,
            env=dict(os.environ, **environment),
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(legacy.returncode, 0, legacy.stderr)
        legacy_names = [row[0] for row in json.loads(legacy.stdout)]
        self.assertEqual(legacy_names, catalog["scopes"]["full"])
        self.assertLess(set(legacy_names), set(names))

    def test_commit_choice_safety_and_negative_route_preserved(self):
        policy = sections(agent_text(COMMON))["Operações Git e permissões"]
        choice = policy.split("### Escolha antes do stage", 1)[1]
        self.assertIn("**Sim** e **Não**", choice)
        self.assertRegex(choice, r"Silêncio, timeout e seleção prévia não são consentimento")
        self.assertRegex(choice, r"já decidiu[\s\S]*sem perguntar novamente")
        self.assertIn("antes do\nstage ou commit", choice)
        yes, no = choice.split("- **Sim:**", 1)[1].split("- **Não:**", 1)
        self.assertIn("exit 0", yes)
        self.assertRegex(yes, r"bloqueia\s+todos os commits")
        self.assertIn("não reduzir o escopo", yes)
        self.assertIn("validadores automáticos avulsos", no)
        skill = agent_text(SKILL)
        self.assertNotIn("Ox", skill)
        self.assertNotIn("Pre-commit automation choice", skill)
        self.assertNotIn("spec.md`, `plan.md`", skill)
        self.assertIn("repository policy", skill)

    def test_commit_method_checks_included_index_and_preserves_unrelated_staging(self):
        skill = agent_text(SKILL)
        self.assertIn("includes the whole index", skill)
        self.assertRegex(skill, r"scoped diff\s+does not prove")
        self.assertIn("preserves the\n   index", skill)
        self.assertIn("stop the commit", skill)

    def test_focused_closure_declares_scope_and_keeps_acceptance_gate(self):
        workflow = agent_text(COMMON)
        close = re.search(r"^### 9\. [^\n]*\n(.*?)(?=^## )", workflow, re.M | re.S).group(1)
        self.assertRegex(close, r"validate\.py --root \. --task <ID>")
        for required in ("testes selecionados", "motivo", "caminhos cobertos", "limites", "ACs", "pendência"):
            with self.subTest(required=required):
                self.assertIn(required, close)
        self.assertIn("Falha de gate aplicável impede", close)
        self.assertIn("não é dispensa silenciosa", close)

    def test_skill_catalog_preserves_inventory_and_selection_boundaries(self):
        rows = table_rows(sections(agent_text(COMMON))["Skills"])
        mapped = {row[0]: row[2] for row in rows}
        installed = {path.parent.name for path in (ROOT / ".codex/skills").glob("*/SKILL.md")}
        self.assertEqual(len(rows), 31)
        self.assertEqual(set(mapped), installed)
        for skill, boundary in (("software-evolution", "compatibilidade"),
                                ("distributed-systems", "falham independentemente"),
                                ("software-testing", "não toda edição"),
                                ("commit-governance", "Pedido explícito")):
            with self.subTest(skill=skill):
                self.assertIn(boundary, mapped[skill])

    def test_profiles_point_only_to_existing_workflow_roles(self):
        workflow = agent_text(COMMON)
        known = anchors(workflow)
        config = tomllib.loads(agent_text(CONFIG))
        instructions = {CONFIG: config["developer_instructions"]}
        for stem, agent in profiles().items():
            self.assertEqual(agent["name"], stem)
            for key in ("description", "model", "model_reasoning_effort"):
                self.assertTrue(str(agent.get(key, "")).strip(), f"{stem}: {key} vazio")
            instructions[stem] = agent["developer_instructions"]
            instructions[f"{stem} (description)"] = agent["description"]
        for key in ("model", "model_reasoning_effort"):
            self.assertTrue(str(config.get(key, "")).strip(), f"{CONFIG}: {key} vazio")
        for source, text in instructions.items():
            cited = re.findall(r"sdd/workflow\.md#([\w-]+)", text)
            if not source.endswith("(description)"):
                self.assertTrue(cited, f"{source}: sem âncora do workflow")
            self.assertLessEqual(set(cited), known, f"{source}: âncora inexistente")
            self.assertNotRegex(text, COMMAND_RE, f"{source}: comando ou procedimento fora do workflow")
        self.assertIsInstance(config["agents"]["max_concurrent_threads_per_session"], int)
        self.assertIn("max_concurrent_threads_per_session", workflow, "vagas lidas do config.toml")

    def test_workflow_names_exactly_the_installed_profiles(self):
        section = sections(agent_text(COMMON))["Agentes"]
        self.assertEqual(set(re.findall(r"`(ec_[a-z_]+)`", section)), set(profiles()))

    def test_model_and_effort_values_live_only_in_toml(self):
        agents = [*profiles().values(), tomllib.loads(agent_text(CONFIG))]
        models = set().union(*(model_names(str(a["model"])) for a in agents))
        efforts = {str(a["model_reasoning_effort"]) for a in agents}
        for path in NORMATIVE:
            text = agent_text(path)
            for name in models:
                self.assertNotIn(name.lower(), text.lower(), f"{path} repete o modelo {name}")
            for effort in efforts:
                self.assertNotRegex(text, EFFORT_RE.format(re.escape(effort)), f"{path} repete o esforço {effort}")

    def test_stage_8_writes_before_full_check_and_owns_the_sequence(self):
        workflow = agent_text(COMMON)
        stage = re.search(r"^### 8\. [^\n]*\n(.*?)(?=^##)", workflow, re.M | re.S).group(1)
        write, check = stage.find("--write"), stage.find("--check --require-all")
        self.assertGreaterEqual(write, 0, "etapa 8 sem --write")
        self.assertGreater(check, write, "a etapa 8 grava os hashes antes de conferir")
        everywhere = sum(agent_text(path).count("--write") for path in (*NORMATIVE, *toml_paths()))
        self.assertEqual(everywhere, stage.count("--write"), "--write só na etapa 8")
        stage6 = re.search(r"^### 6\. [^\n]*\n(.*?)(?=^### )", workflow, re.M | re.S).group(1)
        self.assertRegex(stage6, r"validate\.py[^`]*--task[^`]*--matrix")

    def test_no_rule_text_repeated_across_normative_files(self):
        owners = {}
        for path, parts in normative_texts().items():
            for piece in set().union(*(shingles(part) for part in parts)):
                owners.setdefault(piece, set()).add(path)
        shared = {piece: sorted(paths) for piece, paths in owners.items() if len(paths) > 1}
        self.assertEqual(shared, {}, "trecho de 8 palavras repetido: aponte para a fonte única")

    def test_validation_has_no_local_or_template_self_acceptance_exception(self):
        workflow, template = agent_text(COMMON), agent_text("sdd/templates/task.md")
        self.assertEqual(validation_context_conflicts(workflow, template), set())
        # The former instructions are controlled faults in memory, never workspace edits.
        former_stage = re.sub(
            r"(^### 8\. [^\n]*\n)",
            r"\1O verificador (na rota Local, a raiz) executa os métodos.\n",
            workflow, count=1, flags=re.M,
        )
        former_template = re.sub(
            r"^Contexto do validador: .+$",
            "Contexto do validador: <independente | mesmo contexto — motivo>",
            template, count=1, flags=re.M,
        )
        cases = (
            (former_stage, template, {"local-self-validation"}),
            (workflow, former_template, {"inherited-context-option"}),
            (former_stage, former_template,
             {"local-self-validation", "inherited-context-option"}),
        )
        for candidate_workflow, candidate_template, expected in cases:
            with self.subTest(conflicts=expected):
                self.assertEqual(
                    validation_context_conflicts(candidate_workflow, candidate_template), expected
                )
        reworded = re.sub(
            r"^Contexto do validador: .+$", "Contexto do validador: <protocolo da rodada>",
            template, count=1, flags=re.M,
        )
        self.assertEqual(validation_context_conflicts(workflow, reworded), set())

    def test_template_keeps_the_tables_the_validator_reads(self):
        if str(ROOT / "sdd/tools") not in sys.path:
            sys.path.insert(0, str(ROOT / "sdd/tools"))
        sddtask = importlib.import_module("sddtask")
        task = sddtask.parse(ROOT / "sdd/templates/task.md")
        self.assertIn("Skill", task.table(5, "Item").header)
        self.assertIsNotNone(task.table(4, "SKILL.md"))
        self.assertEqual([t.header[0] for t in task.tables(8)], ["Input", "AC"])


if __name__ == "__main__":
    unittest.main()
