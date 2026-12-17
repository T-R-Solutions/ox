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
             "sdd/templates/task.md", "sdd/templates/task-local.md", "sdd/templates/spec.md")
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


def run_plan(argv, environment):
    """Plan-only runner invocation: fixed /bin/bash argv, no shell, no checks executed."""
    return subprocess.run(
        ["/bin/bash", *argv],
        cwd=ROOT,
        env=dict(os.environ, **environment),
        capture_output=True,
        text=True,
        check=False,
    )


def flat(text):
    return re.sub(r"\s+", " ", text)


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
    """Detect self-acceptance escape hatches, without executing agents."""
    role = re.search(r"^### Papel verificador\n(.*?)(?=^### |^## |\Z)", workflow, re.M | re.S)
    context = re.search(r"^Rodada: (.+)$", template, re.M)
    conflicts = set()
    body = flat(role.group(1)) if role else ""
    if not re.search(r"obrigatório na Completa", body) or "nunca aprova por autodeclaração" not in body:
        conflicts.add("self-acceptance")
    if context and re.search(r"\bmesmo contexto\b", context.group(1), re.I):
        conflicts.add("inherited-context-option")
    return conflicts


class InstructionRoutes(unittest.TestCase):
    def test_routes_separate_known_coordination_from_material_risk(self):
        route_text = sections(agent_text(COMMON))["Rotas"]
        first = next(line for line in route_text.splitlines() if line.startswith("|"))
        header = [c.strip() for c in first.strip().strip("|").split("|")]
        self.assertEqual(header[1:], ["Consulta", "Local", "Completa"])
        rows = {row[0]: row[1:] for row in table_rows(route_text)}
        when = dict(zip(header[1:], rows["Quando"], strict=True))
        record = dict(zip(header[1:], rows["Registro"], strict=True))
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
                    self.assertRegex(when[route], condition)
        self.assertRegex(record["Local"], r"^Só para ")
        self.assertIn("Obrigatório", record["Completa"])
        self.assertIn("Não", record["Consulta"])
        for risk in ("autorização", "evidência/gates", "integridade", "dados persistidos",
                     "concorrência", "migração", "compatibilidade", "recuperação"):
            with self.subTest(risk=risk):
                self.assertIn(risk, route_text)
        self.assertRegex(flat(route_text), r"reclassificar antes do trabalho que depende")

    def test_triage_lets_the_root_coordinate_and_justifies_orchestrators(self):
        triage = re.search(r"^### Triagem\n(.*?)(?=^#{2,3} |\Z)",
                           agent_text(COMMON), re.M | re.S).group(1)
        rows = table_rows(triage)
        cases = (
            ("Consulta", ("Consulta",), "A raiz", "ec_orquestrador"),
            ("Local", ("Local",), "A raiz", "ec_orquestrador"),
            ("Completa sem justificativa", ("Completa", "sem complexidade"), "A raiz", "ec_orquestrador"),
            ("coordenação justificada", ("Completa", "justifica orquestrador", "sem risco material"),
             "ec_orquestrador_normal", "ec_orquestrador_alta"),
            ("risco novo", ("Completa", "risco material", "risco novo"),
             "ec_orquestrador_alta", "ec_orquestrador_normal"),
        )
        for name, conditions, executor, forbidden in cases:
            with self.subTest(case=name):
                matches = [row for row in rows if all(c in row[0] for c in conditions)]
                self.assertEqual(len(matches), 1, f"{name}: executor deve ser inequívoco")
                self.assertIn(executor, matches[0][1])
                self.assertNotIn(forbidden, matches[0][1])
        routes = sections(agent_text(COMMON))["Rotas"]
        self.assertRegex(routes, r"Risco novo[^.]*Completa[^.]*perfil alto")
        self.assertIn("a raiz, ou o orquestrador quando houver", agent_text(COMMON))

    def test_common_reading_precedes_details_and_links_conditional_sources(self):
        workflow = agent_text(COMMON)
        positions = [workflow.index(heading) for heading in (
            "## Entrada e leitura comum\n", "### Triagem\n", "## Rotas\n", "## Fases\n",
            "### Critérios observáveis\n", "### Estados e conclusão\n", "## Convergência\n")]
        self.assertEqual(positions, sorted(positions))
        common = workflow[:workflow.index("## Rotas\n")]
        for source in ("constitution.md", "project.md"):
            self.assertIn(f"]({source})", common)
        for anchor in ("identificação-e-revisões", "fases", "estados-e-conclusão", "convergência",
                       "evidência-e-retomada", "verificação", "agentes", "delegação"):
            with self.subTest(anchor=anchor):
                self.assertIn(f"](#{anchor})", common)
                self.assertIn(anchor, anchors(workflow))
        # The nine numbered stages became five phases; numbered stage headings are gone.
        self.assertEqual(re.findall(r"^### ([0-9])\.", workflow, re.M), [])
        phases = [row[0] for row in table_rows(sections(workflow)["Fases"]) if re.match(r"\d\. ", row[0])]
        self.assertEqual(phases, ["1. Entender", "2. Especificar e planejar", "3. Implementar",
                                  "4. Verificar", "5. Entregar"])

    def test_replication_guide_rejects_fenced_and_unfenced_authority_copies(self):
        guide = agent_text(GUIDE)
        authorities = guide_authorities()
        self.assertEqual(guide_rule_copies(guide, authorities), {})
        for source, text in authorities.items():
            for fence in ("", "~~~markdown\n"):
                with self.subTest(source=source, fenced=bool(fence)):
                    candidate = guide + "\n" + fence + text + ("\n~~~" if fence else "")
                    self.assertIn(source, guide_rule_copies(candidate, authorities))

    def test_commit_default_resolves_current_complete_recipe(self):
        workflow = agent_text(COMMON)
        choice = re.search(r"^### Automação antes do commit\n(.*?)(?=^## )", workflow, re.M | re.S).group(1)
        self.assertIn("scripts/README.md", choice)
        self.assertIn("](#verificação-completa)", choice)
        # A copied executable command reintroduces a second recipe owner.
        self.assertNotRegex(choice, r"`(?:bash |\./)?scripts/automate\.sh[^`]*`")
        self.assertNotIn("TOOLBOX_BIN=", agent_text("AGENTS.md"))
        self.assertIn("sdd/workflow.md#verificação-completa", agent_text("AGENTS.md"))
        environment, argv = complete_recipe(workflow)
        self.assertEqual(argv, ["./scripts/automate.sh", "run", "--scope", "complete"])
        self.assertEqual(
            set(environment), {"TOOLBOX_BIN", "TOOLBOX_SELINUX_LABEL", "CARGO_HOME"}
        )
        self.assertEqual(environment["TOOLBOX_SELINUX_LABEL"], "shared")
        # The maintainer's machine path lives in the environment, never in the contract.
        self.assertEqual(environment["TOOLBOX_BIN"], "$SHARED_TOOLBOX_BIN")
        self.assertNotRegex(workflow, r"/home/[a-z]")
        self.assertEqual(environment["CARGO_HOME"], str(ROOT / ".cache/ox/cargo-home"))

    def test_plan_only_selection_matches_catalog_without_running_checks(self):
        environment, argv = complete_recipe(agent_text(COMMON))
        environment["TOOLBOX_BIN"] = os.environ.get("SHARED_TOOLBOX_BIN", "/nonexistent/toolbox")
        argv[1] = "plan"
        run = run_plan(argv, environment)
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
        legacy = run_plan(["scripts/automate.sh", "--scope", "full", "--plan"], environment)
        self.assertEqual(legacy.returncode, 0, legacy.stderr)
        legacy_names = [row[0] for row in json.loads(legacy.stdout)]
        self.assertEqual(legacy_names, catalog["scopes"]["full"])
        self.assertLess(set(legacy_names), set(names))
        # The complete profile is the same selection; quick on docs never reaches Rust,
        # Docker-backed scanners or whole-repository enumeration.
        for extra, expected_names in ((["--profile", "complete"], names),
                                      (["--profile", "quick", "--surface", "docs"],
                                       ["sdd-structure", "governance-tests"])):
            with self.subTest(profile=extra):
                profile = run_plan(["scripts/automate.sh", "plan", *extra], environment)
                self.assertEqual(profile.returncode, 0, profile.stderr)
                self.assertEqual([row[0] for row in json.loads(profile.stdout)], expected_names)

    def test_commit_default_safety_and_negative_route_preserved(self):
        policy = sections(agent_text(COMMON))["Operações Git e permissões"]
        choice = flat(policy.split("### Automação antes do commit", 1)[1])
        self.assertIn("não executar `automate.sh` antes de commits e não perguntar", choice)
        self.assertIn("Se o próprio pedido de commit solicitar a verificação integral", choice)
        self.assertIn("exit 0", choice)
        self.assertRegex(choice, r"bloqueia todos os commits")
        self.assertIn("sem reduzir o escopo", choice)
        self.assertIn("não amplia autorização", choice)
        self.assertIn("sem alegar aprovação", choice)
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
        close = flat(sections(agent_text(COMMON))["Verificação"])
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

    def test_evidence_writes_before_full_check_and_owns_the_sequence(self):
        workflow = agent_text(COMMON)
        evidence = sections(workflow)["Evidência e retomada"]
        write, check = evidence.find("--write"), evidence.find("--check --require-all")
        self.assertGreaterEqual(write, 0, "evidência sem --write")
        self.assertGreater(check, write, "o escritor grava os hashes antes de conferir")
        everywhere = sum(agent_text(path).count("--write") for path in (*NORMATIVE, *toml_paths()))
        self.assertEqual(everywhere, evidence.count("--write"), "--write só em Evidência e retomada")
        self.assertRegex(sections(workflow)["Fases"], r"validate\.py[^`]*--task[^`]*--matrix")

    def test_no_rule_text_repeated_across_normative_files(self):
        owners = {}
        for path, parts in normative_texts().items():
            for piece in set().union(*(shingles(part) for part in parts)):
                owners.setdefault(piece, set()).add(path)
        shared = {piece: sorted(paths) for piece, paths in owners.items() if len(paths) > 1}
        self.assertEqual(shared, {}, "trecho de 8 palavras repetido: aponte para a fonte única")

    def test_validation_has_no_self_acceptance_or_template_context_exception(self):
        workflow, template = agent_text(COMMON), agent_text("sdd/templates/task.md")
        self.assertEqual(validation_context_conflicts(workflow, template), set())
        # Controlled faults in memory, never workspace edits.
        weakened = workflow.replace("nunca aprova por\nautodeclaração", "pode aprovar por\nautodeclaração")
        weakened = weakened.replace("nunca aprova por autodeclaração", "pode aprovar por autodeclaração")
        inherited = re.sub(r"^Rodada: .+$", "Rodada: <contexto novo | mesmo contexto — motivo>",
                           template, count=1, flags=re.M)
        cases = (
            (weakened, template, {"self-acceptance"}),
            (workflow, inherited, {"inherited-context-option"}),
            (weakened, inherited, {"self-acceptance", "inherited-context-option"}),
        )
        for candidate_workflow, candidate_template, expected in cases:
            with self.subTest(conflicts=expected):
                self.assertEqual(
                    validation_context_conflicts(candidate_workflow, candidate_template), expected
                )

    def test_transition_rule_is_single_reachable_and_keeps_the_previous_contract(self):
        agents, workflow = agent_text("AGENTS.md"), agent_text(COMMON)
        gov11 = flat(re.search(r"^- GOV-11:(.*?)(?=^- |^## |\Z)", agent_text("sdd/constitution.md"),
                               re.M | re.S).group(1))
        for required in ("só vigoram quando o estado do projeto registrar a ativação",
                         "vale integralmente o contrato anterior", "inclusive Consulta e Local",
                         "pergunta antes de commits", "--template", "não regra vigente"):
            with self.subTest(required=required):
                self.assertIn(required, gov11)
        self.assertIn("GOV-11", flat(agents))
        self.assertIn("project.md", flat(agents))
        head = workflow[:workflow.index("## Entrada e leitura comum")]
        self.assertIn("](constitution.md#governança-do-processo)", head, "vigência antes da entrada")
        self.assertRegex(agent_text("sdd/project.md"), r"\*\*Ativação: (pendente|registrada)")
        previous = agent_text("sdd/tasks/SDD-PROPORCIONAL-20261210/preimages/sdd__workflow.md")
        self.assertIn("### Escolha antes do stage", previous, "o contrato anterior continua legível")
        # A única definição normativa da transição é a GOV-11.
        for path in ("AGENTS.md", COMMON, "sdd/project.md"):
            with self.subTest(pointer=path):
                self.assertNotIn("vale integralmente o contrato anterior", agent_text(path))

    def test_quality_scenarios_select_controls_by_impact(self):
        workflow = agent_text(COMMON)
        quality = sections(workflow)["Qualidade por impacto"]
        dimensions = [row[0] for row in table_rows(quality)]
        self.assertEqual(len(dimensions), 8)
        self.assertIn("UI e acessibilidade", dimensions)
        self.assertIn("Nenhum scanner, cobertura numérica ou build isolado equivale", flat(quality))
        self.assertIn("Mapa de seleção de controles, não checklist", flat(quality))
        fases = flat(sections(workflow)["Fases"])
        self.assertIn("Toda task que cria ou altera layout tem ao menos um AC visual", fases)
        visual = flat(re.search(r"^### Papel revisor visual\n(.*?)(?=^### |^## |\Z)", workflow, re.M | re.S).group(1))
        self.assertIn("RQ-01 continua exigindo", visual)
        self.assertIn("screenshot isolado não comprova comportamento", visual)
        catalog = json.loads((ROOT / "scripts/config/automation.json").read_text())
        standard = catalog["selection"]["profiles"]["standard"]
        self.assertEqual(standard["add_surfaces"], ["security"], "segurança e dependências no Padrão")
        self.assertNotIn("toolbox", standard["exclude_executors"])

    def test_preimages_are_registered_snapshots_with_their_origin(self):
        import hashlib
        origins = json.loads((ROOT / "tools/governance/config/link-origins.json").read_text())
        for path in sorted((ROOT / "sdd/tasks/SDD-PROPORCIONAL-20261210/preimages").glob("*.md")):
            rel = str(path.relative_to(ROOT))
            with self.subTest(snapshot=rel):
                self.assertIn(rel, origins, "pré-imagem sem origem quebraria os links relativos")
                self.assertEqual(origins[rel]["sha256"], hashlib.sha256(path.read_bytes()).hexdigest())

    def test_template_keeps_the_tables_the_validator_reads(self):
        if str(ROOT / "sdd/tools") not in sys.path:
            sys.path.insert(0, str(ROOT / "sdd/tools"))
        sddtask = importlib.import_module("sddtask")
        task = sddtask.parse(ROOT / "sdd/templates/task.md")
        self.assertEqual((task.format, task.route), (2, "Completa"))
        self.assertIn("Teste", task.table(5, "Item").header)
        self.assertIsNotNone(task.table(4, "Decisão"))
        self.assertEqual([t.header[0] for t in task.tables(8)], ["Input", "AC"])
        local = sddtask.parse(ROOT / "sdd/templates/task-local.md")
        self.assertEqual((local.format, local.route), (2, "Local"))
        self.assertEqual([t.header[0] for t in local.tables(8)], ["AC"])


if __name__ == "__main__":
    unittest.main()
