"""Contratos do check-ox.py: mapa de skills do workflow, links locais e inspeção de conteúdo
externo (GOV-01). Raízes temporárias; stdlib."""

import hashlib
import importlib.util
import io
import json
import subprocess
import sys
import tarfile
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest import mock

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[3]
SCRIPT = ROOT / "tools/governance/scripts/check-ox.py"
SPEC = importlib.util.spec_from_file_location("check_ox_subject", SCRIPT)
OX = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(OX)


def sha(data):
    return hashlib.sha256(data if isinstance(data, bytes) else data.encode()).hexdigest()


class TempRoot(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def write(self, rel, data):
        path = self.root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        if isinstance(data, bytes):
            path.write_bytes(data)
        else:
            path.write_text(data)
        return path


class SkillMapTests(TempRoot):
    WORKFLOW = ("# W\n\n## Skills\n\nRegras.\n\n| Skill | Etapa | Usar quando |\n|---|---|---|\n"
                "| `alpha` | 1 | x |\n| `beta` | 4 | y |\n\nFora do perfil: `gamma` não é instalada.\n\n"
                "## Agentes\n\n| Skill | x |\n|---|---|\n| `fora-da-secao` | z |\n")

    def setUp(self):
        super().setUp()
        self.write("sdd/tools/sddtask.py", (ROOT / "sdd/tools/sddtask.py").read_bytes())
        self.write("sdd/workflow.md", self.WORKFLOW)
        self.write(".codex/skills/alpha/SKILL.md", "x")
        self.write(".codex/skills/beta/SKILL.md", "x")

    def test_inventory_equal_to_workflow_table_passes(self):
        self.assertEqual(OX.skill_errors(self.root), [])

    def test_legacy_tree_is_not_an_inventory_fallback(self):
        legacy = self.root / ".agents/skills/alpha/SKILL.md"
        self.write(legacy.relative_to(self.root), "x")
        (self.root / ".codex/skills/alpha/SKILL.md").unlink()
        self.assertIn("Mapped skill not installed: alpha", OX.skill_errors(self.root))

    def test_unmapped_missing_and_excluded_skills_fail(self):
        self.write(".codex/skills/delta/SKILL.md", "x")
        self.write(".codex/skills/gamma/SKILL.md", "x")
        (self.root / ".codex/skills/beta/SKILL.md").unlink()
        errors = OX.skill_errors(self.root)
        self.assertIn("Skill not mapped in sdd/workflow.md#skills: delta", errors)
        self.assertIn("Mapped skill not installed: beta", errors)
        self.assertIn("Excluded skill installed: gamma", errors)
        self.assertNotIn("Mapped skill not installed: fora-da-secao", errors, "só a seção Skills conta")

    def test_missing_or_duplicate_table_fails(self):
        self.write("sdd/workflow.md", "# W\n\n## Skills\n\nsem tabela\n")
        self.assertEqual(OX.skill_errors(self.root), ["Skill table missing in sdd/workflow.md#skills"])
        self.write("sdd/workflow.md", self.WORKFLOW.replace("| `beta` | 4 | y |", "| `beta` | 4 | y |\n| `alpha` | 5 | z |"))
        self.assertIn("Duplicate skill in sdd/workflow.md#skills", OX.skill_errors(self.root))


class NormativeIdTests(TempRoot):
    def test_unique_ids_pass_and_duplicates_fail(self):
        self.write("sdd/constitution.md", "# C\n\n- POL-01: a.\n- GOV-01: b\n  continua.\n- RQ-01: c.\n")
        self.assertEqual(OX.normative_errors(self.root), [])
        self.write("sdd/constitution.md", "# C\n\n- POL-01: a.\n- POL-01: de novo.\n- GOV-02: x.\n")
        self.assertEqual(OX.normative_errors(self.root), ["Duplicate local normative ID: POL-01"])


def seed_link_root(case):
    case.write("sdd/tools/sddtask.py", (ROOT / "sdd/tools/sddtask.py").read_bytes())
    case.write("sdd/workflow.md", "# W\n\n### 9. Fechar\n\n### 3. Especificar (o quê e por quê)\n\n## Dup\n\n## Dup\n")


class LinkTests(TempRoot):
    def setUp(self):
        super().setUp()
        seed_link_root(self)

    def errors(self, text, rel="docs/a.md"):
        self.write(rel, text)
        return OX.link_errors(self.root, OX.governance_files(self.root))

    def test_valid_links_and_unicode_anchors(self):
        text = ("[w](../sdd/workflow.md#9-fechar) [e](../sdd/workflow.md#3-especificar-o-quê-e-por-quê) "
                "[d](../sdd/workflow.md#dup-1) [web](https://example.com/x) [dir](../sdd/)\n")
        self.assertEqual(self.errors(text), [])

    def test_broken_escaping_and_bad_anchor(self):
        text = "[a](missing.md) [b](../../outside.md) [c](../sdd/workflow.md#nao-existe)\n"
        errors = self.errors(text)
        self.assertEqual(errors, ["Broken/escaping link: docs/a.md: missing.md",
                                  "Broken/escaping link: docs/a.md: ../../outside.md",
                                  "Broken/escaping link: docs/a.md: ../sdd/workflow.md#nao-existe"])

    def test_code_is_ignored_and_every_markdown_is_checked(self):
        text = "```\n[x](missing.md)\n```\n`[y](missing.md)`\n"
        self.assertEqual(self.errors(text), [])
        self.assertEqual(self.errors("[z](gone.md)\n", rel="docs/antigo/old.md"),
                         ["Broken/escaping link: docs/antigo/old.md: gone.md"], "não há mais pasta isenta")


    def test_unregistered_source_symlinks_are_skipped_without_following(self):
        self.write("docs/target.md", "[invalid](gone.md)\n")
        (self.root / "docs/alias.md").symlink_to(self.root / "docs/target.md")
        (self.root / "alias").symlink_to(self.root / "docs", target_is_directory=True)
        self.assertEqual(OX.link_errors(self.root, ["docs/alias.md", "alias/target.md"]), [])

    def test_regular_destination_passes_and_symlink_destination_is_rejected(self):
        self.write("docs/target.md", "# Target\n")
        (self.root / "docs/alias.md").symlink_to(self.root / "docs/target.md")
        self.assertEqual(self.errors("[valid](target.md#target) [alias](alias.md#target)\n"), [
            "Broken/escaping link: docs/a.md: alias.md#target",
        ])


class LinkOriginTests(TempRoot):
    def setUp(self):
        super().setUp()
        seed_link_root(self)

    SNAPSHOT = "sdd/tasks/EXEMPLO-20261204/original.md"
    ORIGINAL = "docs/original.md"

    def bind(self, text, origin=ORIGINAL):
        self.write(self.SNAPSHOT, text)
        self.write(OX.LINK_ORIGINS, json.dumps({
            self.SNAPSHOT: {"origin": origin, "sha256": sha(text)},
        }))

    def check_snapshot(self):
        return OX.link_errors(self.root, [self.SNAPSHOT])

    def test_relocated_snapshot_uses_bound_origin_and_local_fragment(self):
        text = "# Snapshot heading\n[relative](../sdd/workflow.md#9-fechar) [self](#snapshot-heading)\n"
        self.bind(text)
        # A current origin has different bytes; it cannot supply the local anchors.
        self.write(self.ORIGINAL, "# Current heading\n")
        self.assertEqual(self.check_snapshot(), [])
        self.assertEqual((self.root / self.SNAPSHOT).read_text(), text)
        self.assertEqual(OX.link_errors(self.root, [self.ORIGINAL]), [])

    def test_missing_origin_retains_base_but_missing_target_fails(self):
        self.bind("[valid](../sdd/workflow.md) [broken](gone.md)\n")
        self.assertFalse((self.root / self.ORIGINAL).exists())
        self.assertEqual(self.check_snapshot(), [
            f"Broken/escaping link: {self.SNAPSHOT}: gone.md",
        ])

    def test_unregistered_snapshot_has_no_origin_inference(self):
        self.write(self.SNAPSHOT, "[relative](../sdd/workflow.md)\n")
        self.assertEqual(self.check_snapshot(), [
            f"Broken/escaping link: {self.SNAPSHOT}: ../sdd/workflow.md",
        ])

    def test_changed_snapshot_fails_before_resolving_links(self):
        self.bind("[valid](../sdd/workflow.md)\n")
        self.write(self.SNAPSHOT, "changed\n")
        with self.assertRaisesRegex(ValueError, "snapshot changed"):
            self.check_snapshot()

    def test_invalid_metadata_duplicate_keys_and_prohibited_paths_fail(self):
        entry = {"origin": self.ORIGINAL, "sha256": "0" * 64}
        cases = [[], {self.SNAPSHOT: {}}, {self.SNAPSHOT: entry | {"extra": True}},
                 {self.SNAPSHOT: entry | {"sha256": "malformed"}},
                 {self.SNAPSHOT: entry | {"origin": "../outside.md"}},
                 {self.SNAPSHOT: entry | {"origin": "/outside.md"}},
                 {self.SNAPSHOT: entry | {"origin": "docs//original.md"}},
                 {self.SNAPSHOT: entry | {"origin": "tools/auditor/original.md"}},
                 {self.SNAPSHOT: entry | {"origin": ".git/original.md"}},
                 {"tools/auditor/snapshot.md": entry}]
        for data in cases:
            with self.subTest(data=data):
                self.write(OX.LINK_ORIGINS, json.dumps(data))
                with self.assertRaises(ValueError):
                    self.check_snapshot()
        self.write(OX.LINK_ORIGINS, '{"same": {}, "same": {}}')
        with self.assertRaisesRegex(ValueError, "duplicada"):
            self.check_snapshot()

    def test_snapshot_origin_and_manifest_symlinks_fail(self):
        self.bind("# Snapshot\n")
        snapshot = self.root / self.SNAPSHOT
        snapshot.unlink()
        snapshot.symlink_to(self.root / "sdd/workflow.md")
        with self.assertRaisesRegex(ValueError, "Symbolic link"):
            self.check_snapshot()
        snapshot.unlink()
        self.bind("# Snapshot\n")
        (self.root / "docs").symlink_to(self.root / "sdd", target_is_directory=True)
        with self.assertRaisesRegex(ValueError, "Symbolic link"):
            self.check_snapshot()
        (self.root / "docs").unlink()
        manifest = self.root / OX.LINK_ORIGINS
        manifest.unlink()
        manifest.symlink_to(self.root / "sdd/workflow.md")
        with self.assertRaisesRegex(ValueError, "Symbolic link"):
            self.check_snapshot()

    def test_manifest_must_be_a_regular_file(self):
        (self.root / OX.LINK_ORIGINS).mkdir(parents=True)
        with self.assertRaisesRegex(ValueError, "manifest file"):
            self.check_snapshot()

    def test_only_selected_snapshot_bytes_are_read(self):
        # An entry outside the supplied scope does not expand the read scope.
        self.write(OX.LINK_ORIGINS, json.dumps({
            self.SNAPSHOT: {"origin": self.ORIGINAL, "sha256": "0" * 64},
        }))
        self.assertEqual(OX.link_errors(self.root, ["sdd/workflow.md"]), [])
        with self.assertRaisesRegex(ValueError, "Invalid link origin file"):
            self.check_snapshot()

    def test_prohibited_destination_is_rejected_before_filesystem_access(self):
        for target in ("../tools/auditor/x.md", "../.git/x.md", "../../outside.md"):
            with self.subTest(target=target), mock.patch.object(
                    Path, "is_symlink", side_effect=AssertionError("unexpected filesystem access")):
                with self.assertRaises(ValueError):
                    OX.local_link_destination(self.root, self.root / self.ORIGINAL, target)

    def test_destination_traversal_symlink_and_prohibited_paths_fail(self):
        self.bind("[escape](../../outside.md) [prohibited](../tools/auditor/x.md) "
                  "[encoded](../tools/%61uditor/x.md) [git](../.git/x.md) "
                  "[symlink](alias/workflow.md)\n")
        self.write(self.ORIGINAL, "# Origin\n")
        (self.root / "docs/alias").symlink_to(self.root / "sdd", target_is_directory=True)
        self.assertEqual(len(self.check_snapshot()), 5)


class LinkReferenceTests(LinkOriginTests):
    def reference(self, text, target, counterpart, data, *, fragment="", line=1):
        self.bind(text)
        self.write(counterpart, data)
        manifest = json.loads((self.root / OX.LINK_ORIGINS).read_text())
        record = {
            "line": line, "target": target, "destination": counterpart + fragment,
            "sha256": sha(data),
        }
        manifest[self.SNAPSHOT]["links"] = [record]
        self.write(OX.LINK_ORIGINS, json.dumps(manifest))
        return manifest, record

    def save(self, manifest):
        self.write(OX.LINK_ORIGINS, json.dumps(manifest))

    def test_excerpt_fragment_uses_pinned_canonical_section_and_preserves_local_anchor(self):
        self.reference("# Local\n[section](#external) [local](#local)\n", "#external",
                       "sdd/canonical.md", "# Canonical\n\n## External\n", fragment="#external", line=2)
        self.assertEqual(self.check_snapshot(), [])

    def test_absolute_historical_line_locator_uses_exact_counterpart(self):
        target = "/historical/session/source.py:2"
        self.reference(f"[source]({target})\n", target, "sdd/old-source.py.txt", "first\nsecond\n")
        self.assertEqual(self.check_snapshot(), [])

    def test_unregistered_absolute_locator_remains_rejected(self):
        self.bind("[source](/tmp/arbitrary/source.py:2)\n")
        self.assertEqual(self.check_snapshot(), [
            f"Broken/escaping link: {self.SNAPSHOT}: /tmp/arbitrary/source.py:2",
        ])

    def test_counterpart_body_change_before_anchor_rejects_binding(self):
        self.reference("[section](#external)\n", "#external", "sdd/canonical.md",
                       "introduction\n\n## External\n", fragment="#external")
        self.write("sdd/canonical.md", "changed\n\n## External\n")
        with self.assertRaisesRegex(ValueError, "counterpart changed"):
            self.check_snapshot()

    def test_missing_fragment_and_out_of_range_line_locator_fail(self):
        self.reference("[section](#absent)\n", "#absent", "sdd/canonical.md", "# Canonical\n",
                       fragment="#absent")
        self.assertEqual(self.check_snapshot(), [f"Broken/escaping link: {self.SNAPSHOT}: #absent"])
        self.reference("[source](/historical/session/source.py:3)\n", "/historical/session/source.py:3",
                       "sdd/source.py.txt", "first\nsecond\n")
        with self.assertRaisesRegex(ValueError, "line locator"):
            self.check_snapshot()

    def test_duplicate_missing_and_fenced_occurrences_fail(self):
        manifest, record = self.reference("[section](#external)\n", "#external",
                                          "sdd/canonical.md", "## External\n", fragment="#external")
        manifest[self.SNAPSHOT]["links"].append(dict(record))
        self.save(manifest)
        with self.assertRaisesRegex(ValueError, "Duplicate link reference"):
            self.check_snapshot()
        manifest[self.SNAPSHOT]["links"] = [record | {"line": 2}]
        self.save(manifest)
        with self.assertRaisesRegex(ValueError, "Missing link reference occurrence"):
            self.check_snapshot()
        self.reference("```\n[section](#external)\n```\n", "#external", "sdd/canonical.md",
                       "## External\n", fragment="#external", line=2)
        with self.assertRaisesRegex(ValueError, "Missing link reference occurrence"):
            self.check_snapshot()
        self.reference("[a](#external) [b](#external)\n", "#external", "sdd/canonical.md",
                       "## External\n", fragment="#external")
        self.assertEqual(self.check_snapshot(), [f"Broken/escaping link: {self.SNAPSHOT}: #external"])

    def test_invalid_reference_schema_and_coordinates_fail(self):
        changes = [{"extra": True}, {"line": True}, {"line": 0}, {"line": "1"},
                   {"target": ""}, {"sha256": "not-a-digest"}]
        for change in changes:
            with self.subTest(change=change):
                manifest, record = self.reference("[section](#external)\n", "#external",
                                                  "sdd/canonical.md", "## External\n", fragment="#external")
                record.update(change)
                self.save(manifest)
                with self.assertRaisesRegex(ValueError, "Invalid link reference"):
                    self.check_snapshot()

    def test_missing_counterpart_and_digest_mismatch_fail(self):
        manifest, record = self.reference("[section](#external)\n", "#external", "sdd/canonical.md",
                                          "## External\n", fragment="#external")
        (self.root / "sdd/canonical.md").unlink()
        with self.assertRaisesRegex(ValueError, "Missing link reference counterpart"):
            self.check_snapshot()
        self.write("sdd/canonical.md", "## External\n")
        record["sha256"] = "0" * 64
        self.save(manifest)
        with self.assertRaisesRegex(ValueError, "counterpart changed"):
            self.check_snapshot()

    def test_reference_symlink_at_leaf_and_parent_is_rejected(self):
        self.reference("[section](#external)\n", "#external", "docs/canonical.md",
                       "## External\n", fragment="#external")
        target = self.root / "docs/canonical.md"
        target.unlink()
        target.symlink_to(self.root / "sdd/workflow.md")
        with self.assertRaisesRegex(ValueError, "Symbolic link"):
            self.check_snapshot()
        target.unlink()
        target.parent.rmdir()
        target.parent.symlink_to(self.root / "sdd", target_is_directory=True)
        with self.assertRaisesRegex(ValueError, "Symbolic link"):
            self.check_snapshot()

    def test_prohibited_reference_path_is_rejected_before_filesystem_access(self):
        for destination in ("tools/auditor/source.md", ".git/source.md", "../outside.md", "/outside/source.md",
                            "tools/%61uditor/source.md", "tools%2Fauditor/source.md", "%2e%2e/outside.md",
                            "sdd/%2Foutside.md"):
            with self.subTest(destination=destination), mock.patch.object(
                    Path, "is_symlink", side_effect=AssertionError("unexpected filesystem access")):
                with self.assertRaises(ValueError):
                    OX.link_reference(self.root, {
                        "line": 1, "target": "#section", "destination": destination, "sha256": "0" * 64,
                    })

    def test_unselected_reference_does_not_expand_read_scope(self):
        self.reference("[section](#external)\n", "#external", "sdd/canonical.md", "## External\n",
                       fragment="#external")
        (self.root / "sdd/canonical.md").unlink()
        self.assertEqual(OX.link_errors(self.root, ["sdd/workflow.md"]), [])


class UnavailableLinkTests(LinkOriginTests):
    SNAPSHOT = "sdd/tasks/T-20261215/verificacao/parecer.md"
    TARGET = "/removed/package/desktop.rs:10"

    def declare(self, text, links, **entry):
        self.bind(text, origin=self.SNAPSHOT)
        manifest = json.loads((self.root / OX.LINK_ORIGINS).read_text())
        manifest[self.SNAPSHOT]["unavailable"] = {"reason": "pacote removido", "links": links} | entry
        self.write(OX.LINK_ORIGINS, json.dumps(manifest))

    def test_declared_occurrence_is_accepted_and_every_other_link_still_fails(self):
        link = {"line": 1, "target": self.TARGET}
        self.declare(f"[a]({self.TARGET})\n", [link])
        self.assertEqual(self.check_snapshot(), [])
        for extra in (f"[b]({self.TARGET})", "[b](/removed/other.rs:1)", "[b](missing.md)"):
            with self.subTest(extra=extra):
                self.declare(f"[a]({self.TARGET})\n{extra}\n", [link])
                self.assertEqual(len(self.check_snapshot()), 1)

    def test_changed_file_unused_or_resolvable_declaration_fails(self):
        link = {"line": 1, "target": self.TARGET}
        self.declare(f"[a]({self.TARGET})\n", [link])
        self.write(self.SNAPSHOT, f"[a]({self.TARGET})\nnovo\n")
        with self.assertRaisesRegex(ValueError, "snapshot changed"):
            self.check_snapshot()
        self.declare("sem link\n", [link])
        with self.assertRaisesRegex(ValueError, "Missing unavailable link"):
            self.check_snapshot()
        self.declare("# Local\n[a](#local)\n", [{"line": 2, "target": "#local"}])
        with self.assertRaisesRegex(ValueError, "resolves"):
            self.check_snapshot()
        self.write("sdd/tasks/T-20261215/verificacao/material/base.md", "# Base\n")
        for target in ("material/base.md", "material/base.md#base"):
            with self.subTest(target=target):
                self.declare(f"[a]({target})\n", [{"line": 1, "target": target}])
                with self.assertRaisesRegex(ValueError, "resolves"):
                    self.check_snapshot()
        self.write("sdd/tasks/T-20261215/verificacao/base.rs", "x\n")
        absolute = f"{self.root.as_posix()}/sdd/tasks/T-20261215/verificacao/base.rs"
        for target in ("./base.rs:1", "./base.rs:1:2", "./base.rs:1-2", "base.rs#L1", "base.rs#L1-L2", absolute,
                       f"{absolute}:1", absolute.replace("/sdd/", "/docs/../sdd/")):
            with self.subTest(target=target):
                self.declare(f"[a]({target})\n", [{"line": 1, "target": target}])
                with self.assertRaisesRegex(ValueError, "resolves"):
                    self.check_snapshot()
        for target in ("#outra", "material/ausente.txt", "material/base.md#outra", "../../../../tools/auditor/x.md"):
            with self.subTest(target=target):
                self.declare(f"[a]({target})\n", [{"line": 1, "target": target}])
                self.assertEqual(self.check_snapshot(), [])

    def test_invalid_declarations_fail(self):
        link = {"line": 1, "target": self.TARGET}
        text = f"[a]({self.TARGET})\n"
        for links in ([], [link, link], [link | {"line": 0}], [link | {"line": True}], [link | {"extra": 1}],
                      [{"line": 1, "target": ""}], [{"line": 1, "target": "//host/x"}], [{"line": 1, "target": "#"}], "links"):
            with self.subTest(links=links):
                self.declare(text, links)
                with self.assertRaisesRegex(ValueError, "unavailable link"):
                    self.check_snapshot()
        for entry in ({"reason": " "}, {"reason": None}, {"destination": "sdd/workflow.md"}):
            with self.subTest(entry=entry):
                self.declare(text, [link], **entry)
                with self.assertRaisesRegex(ValueError, "Invalid unavailable link"):
                    self.check_snapshot()

    def test_declaration_outside_the_inventory_fails(self):
        self.declare(f"[a]({self.TARGET})\n", [{"line": 1, "target": self.TARGET}])
        self.assertEqual(OX.declaration_errors(self.root, [self.SNAPSHOT]), [])
        self.assertEqual(OX.declaration_errors(self.root, []),
                         [f"Missing unavailable link source: {self.SNAPSHOT}"])

    def test_live_documents_and_task_records_cannot_declare(self):
        entry = {"reason": "x", "links": [{"line": 1, "target": self.TARGET}]}
        for rel in ("sdd/workflow.md", "docs/a.md", "sdd/tasks/T-20261215.md", ".claude/skills/x/SKILL.md"):
            with self.subTest(rel=rel), self.assertRaisesRegex(ValueError, "Invalid unavailable link"):
                OX.unavailable_links(OX.link_path(rel), entry)


class SealedArchiveTests(TempRoot):
    ARCHIVE = "sdd/tasks/T-20261215/r1/sealed.tar"
    MEMBERS = ("cases/leaf", "cases/other")

    def setUp(self):
        super().setUp()
        self.write(OX.FINGERPRINTS, "{}")

    def pack(self, links):
        buffer = io.BytesIO()
        with tarfile.open(fileobj=buffer, mode="w", format=tarfile.USTAR_FORMAT) as archive:
            for name in links:
                member = tarfile.TarInfo(name)
                member.type, member.linkname = tarfile.SYMTYPE, "data"
                archive.addfile(member)
        self.write(self.ARCHIVE, buffer.getvalue())
        return sha(buffer.getvalue())

    def declare(self, digest, members=MEMBERS, name=ARCHIVE, **entry):
        record = {"sha256": digest, "reason": "fixture", "nonregular": list(members)} | entry
        self.write(OX.SEALED_ARCHIVES, json.dumps({name: record}))

    def errors(self):
        return OX.external_errors(self.root, [self.ARCHIVE])

    def test_only_the_exact_archive_and_members_are_accepted(self):
        digest = self.pack(self.MEMBERS)
        self.assertEqual(len(self.errors()), 2, "sem declaração, os dois membros falham")
        self.declare(digest)
        self.assertEqual(self.errors(), [])
        self.declare(digest, self.MEMBERS[:1])
        self.assertEqual(self.errors(), [f"Archive nonregular member: {self.ARCHIVE}::cases/other"])
        self.declare(digest, (*self.MEMBERS, "cases/ghost"))
        self.assertEqual(len(self.errors()), 1)
        self.assertIn("Unused sealed archive exception", self.errors()[0])

    def test_changed_or_missing_archive_fails_with_its_members(self):
        self.declare(self.pack(self.MEMBERS))
        self.pack((*self.MEMBERS, "cases/new"))
        errors = self.errors()
        self.assertIn(f"Sealed archive changed: {self.ARCHIVE}", errors)
        self.assertEqual(sum("nonregular member" in e for e in errors), 3)
        self.assertEqual(OX.external_errors(self.root, []), [f"Missing sealed archive: {self.ARCHIVE}"])
        archive = self.root / self.ARCHIVE
        archive.rename(archive.with_name("other.tar"))
        archive.symlink_to("other.tar")
        self.assertEqual(self.errors(), [f"Sealed archive changed: {self.ARCHIVE}"])

    def test_repeated_member_name_is_not_covered_by_one_declaration(self):
        self.declare(self.pack((*self.MEMBERS, self.MEMBERS[0])))
        self.assertEqual(self.errors(), [f"Archive nonregular member: {self.ARCHIVE}::{self.MEMBERS[0]}"])

    def test_invalid_declarations_fail(self):
        digest = self.pack(self.MEMBERS)
        for change in ({"sha256": "x"}, {"reason": ""}, {"nonregular": []}, {"nonregular": ["a", "a"]},
                       {"nonregular": "a"}, {"extra": 1}):
            with self.subTest(change=change):
                self.declare(digest, **change)
                with self.assertRaisesRegex(ValueError, "Invalid sealed archive"):
                    self.errors()
        for name in ("docs/a.tar", "sdd/tasks/a.tar", "tools/auditor/a.tar", "../a.tar"):
            with self.subTest(name=name):
                self.declare(digest, name=name)
                with self.assertRaises(ValueError):
                    self.errors()


class ExternalContentTests(TempRoot):
    STUDY = "linha um do estudo\nlinha dois\nlinha tres\nlinha quatro\nlinha cinco\nlinha seis\n"

    def setUp(self):
        super().setUp()
        hashes = [sha(line.strip()) for line in self.STUDY.encode().splitlines() if line.strip()]
        self.write(OX.FINGERPRINTS, json.dumps({"estudo.md": {"sha256": sha(self.STUDY), "line_hashes": hashes}}))

    def errors(self):
        return OX.external_errors(self.root, OX.governance_files(self.root))

    def test_clean_tree_passes(self):
        self.write("docs/ok.md", "nada\n")
        self.assertEqual(self.errors(), [])

    def test_embedded_study_and_name_are_rejected(self):
        self.write("docs/copia.md", "prefixo\n" + self.STUDY + "sufixo\n")
        self.write("docs/Ox_Roadmap_Arquitetura_v0.2.md", "x")
        errors = self.errors()
        self.assertIn("External document content: docs/copia.md: estudo.md", errors)
        self.assertIn("External document name: docs/Ox_Roadmap_Arquitetura_v0.2.md", errors)

    def test_new_skill_source_and_codex_configuration_remain_inspected(self):
        self.write(".codex/skills/alpha/references/copied.md", self.STUDY)
        self.write(".codex/config.toml", self.STUDY)
        self.write(".agents/config-alheia.txt", self.STUDY)
        errors = self.errors()
        for path in (".codex/skills/alpha/references/copied.md", ".codex/config.toml"):
            self.assertIn(f"External document content: {path}: estudo.md", errors)
        self.assertNotIn("External document content: .agents/config-alheia.txt: estudo.md", errors)

    def test_archive_content_and_unsafe_member(self):
        buf = io.BytesIO()
        with zipfile.ZipFile(buf, "w") as z:
            z.writestr("dentro/estudo.txt", self.STUDY)
            z.writestr("../fora.txt", "x")
        self.write("docs/pacote.zip", buf.getvalue())
        errors = self.errors()
        self.assertIn("External document content: docs/pacote.zip::dentro/estudo.txt: estudo.md", errors)
        self.assertIn("Unsafe archive path: docs/pacote.zip::../fora.txt", errors)


class CliTests(TempRoot):
    def run_cli(self, *args):
        return subprocess.run([sys.executable, "-B", str(SCRIPT), *args], capture_output=True, text=True, check=False)

    def test_configuration_error_exits_2(self):
        res = self.run_cli("--root", str(self.root))
        self.assertEqual(res.returncode, 2)
        self.assertTrue(res.stdout.startswith("FAIL:"))



class RealRepositoryTests(unittest.TestCase):
    integration = True

    def test_real_repository_passes(self):
        res = subprocess.run([sys.executable, "-B", str(SCRIPT)], capture_output=True, text=True, check=False)
        self.assertEqual(res.returncode, 0, res.stdout[-4000:] + res.stderr[-2000:])
        self.assertTrue(res.stdout.startswith("PASS:"))


if __name__ == "__main__":
    unittest.main()
