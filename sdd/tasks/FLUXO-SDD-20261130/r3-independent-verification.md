# Verificação independente — FLUXO-SDD-20261130 r3

Data: 2026-12-01. Papel: verificador, contexto independente da implementação.
Método: `software-testing` e `software-evolution`, lidas antes do movimento em
`.agents/skills/`; referências case-design, suite-quality, transition-decisions e
state-migration também lidas. Os respectivos bytes foram preservados no destino.

## Alcance e inputs

Leitura delimitada às autoridades, task/spec nomeadas, consumidores e fixtures
autorizados pela coordenação. Nenhuma enumeração global do checkout, histórico,
objetos Git ou remotos. Nenhum acesso ao conteúdo vedado pela POL-11.
O arquivo `.claude/skills/codex-task-audit/SKILL.md` foi somente comparado ao
baseline para conferir as duas substituições de caminho, sem seguir seus links.

| Input | Papel | Uso |
|---|---|---|
| `sdd/workflow.md` | material | Triagem atual, catálogo e caminho canônico |
| `AGENTS.md`, `sdd/constitution.md`, `sdd/project.md`, `sdd/templates/task.md` | material | Consumidores normativos ativos |
| `.codex/skills/` | material observado | Árvore atual de 31 skills e 186 arquivos |
| `sdd/tools/validate.py` | material | Fonte física atual e identidade histórica |
| `sdd/tools/sddtask.py` | oráculo auxiliar | Resolução literal de inputs e conservação dos hashes nas fixtures |
| `sdd/tools/tests/test_validate.py` | oráculo | Dez casos sintéticos de identidade, caminhos e evidência |
| `tools/governance/scripts/check-ox.py` | material | Catálogo ligado à fonte atual |
| `tools/governance/tests/test_check_ox.py` | oráculo | Quatro casos de SkillMapTests |
| `tools/governance/tests/test_instruction_routes.py` | oráculo | Duas provas estáticas de triagem e uma de catálogo |
| `tools/governance/scripts/check-new-skills.py` | material | Consumidor opcional inspecionado; não executado |
| `scripts/lib/files.sh` | material | Snapshot sem exceção para a antiga fonte |
| `scripts/tests/test_defaults.py` | oráculo | Dois snapshots sintéticos, incluindo rejeição de symlinks |
| `scripts/tests/support.py`, `scripts/lib/` | configuração | Alcance dos dois testes de snapshot conferido antes da execução |
| `scripts/config/automation.json` | configuração | `.codex` já é raiz normal; `.agents/skills` removido das raízes |
| `docs/development/replicar-governanca.md`, `docs/decisions/skills-agents-discovery.md`, `sdd/specs/fluxo-sdd.md` | material | Consumidores documentais e registro da correção |
| `sdd/tasks/FLUXO-SDD-20261130/r3-baseline.json` | oráculo | Manifesto anterior, 186 arquivos e 18 consumidores |
| `/tmp/ox-skills-r3-baseline` | oráculo temporário | Bytes anteriores dos 18 consumidores; conferidos contra o manifesto antes de comparar deltas |
| `sdd/tasks/FLUXO-SDD-20261130/r3-after.json` | material derivado | Manifesto recomposto dos arquivos atuais, comparado integralmente à baseline |

As cópias temporárias sustentam a revisão realizada nesta sessão, mas não são
evidência permanente disponível em outro checkout. Não foi criada uma cópia
alternativa de registros históricos nem executada busca nesses registros.

## Execuções e resultados

Primeira execução dos 19 testes: **exit 1**, dez erros e nove sucessos.
`ValidatorTests.setUp` criava diretórios sob `.codex/skills`, mas tentava gravar os
arquivos sob `.agents/skills`; `FileNotFoundError` impedia os dez testes dessa
classe. Achado devolvido à coordenação, sem edição pelo verificador. A revisão
também identificou a necessidade de inverter os papéis atual/legado das fixtures,
retirar `.agents` da linha `find` do guia e corrigir a asserção de ausência do
snapshot para `.codex`. Os três ajustes foram inspecionados após a correção.

Execução final dos mesmos 19 testes: **exit 0**, `Ran 19 tests in 0.575s`, `OK`.
Comando executado, a partir da raiz:

```bash
PYTHONPATH=sdd/tools/tests:tools/governance/tests:scripts/tests python3 -B -m unittest -v \
  test_validate.ValidatorTests.test_valid_task_passes \
  test_validate.ValidatorTests.test_rejects_missing_prompt_skill_record \
  test_validate.ValidatorTests.test_rejects_item_without_valid_skill \
  test_validate.ValidatorTests.test_current_legacy_and_mixed_skill_records_validate_in_both_routes \
  test_validate.ValidatorTests.test_revised_read_skills_accept_new_identity_without_rewriting_base \
  test_validate.ValidatorTests.test_skill_paths_require_full_identity_and_cannot_satisfy_prompt_by_substring \
  test_validate.ValidatorTests.test_only_new_physical_source_can_satisfy_item_skill \
  test_validate.ValidatorTests.test_legacy_evidence_path_is_missing_despite_identical_new_skill_bytes \
  test_validate.ValidatorTests.test_existing_evidence_hash_is_not_renewed_after_new_skill_changes \
  test_validate.ValidatorTests.test_local_route_skips_plan_tables_but_keeps_prompt_skill \
  test_check_ox.SkillMapTests \
  test_instruction_routes.InstructionRoutes.test_routes_separate_known_coordination_from_material_risk \
  test_instruction_routes.InstructionRoutes.test_triage_assigns_all_four_cases_and_escalates_new_risk \
  test_instruction_routes.InstructionRoutes.test_skill_catalog_preserves_inventory_and_selection_boundaries \
  test_defaults.DefaultParityTests.test_generated_inputs_are_excluded_and_sources_remain \
  test_defaults.DefaultParityTests.test_skill_source_snapshot_rejects_symlinked_parent_and_root
```

A seleção foi inspecionada antes da execução: o validador usa raízes temporárias
e copia somente o workflow real; SkillMapTests usa raízes temporárias e lê o
parser permitido; os três testes de instruções leem somente o workflow e a árvore
de skills; os dois snapshots percorrem somente árvores sintéticas sob `/tmp`.
Não foram executados `test_real_task_record_passes`, `RealRepositoryTests`,
plan-only no checkout real, validadores globais, scanners nativos ou suíte completa.

Inventário e comparação integral: **exit 0**. O manifesto atual foi efetivamente
recomposto dos bytes atuais e comparado ao original; não se verificou apenas a
contagem ou o hash de um artefato arquivado. Comando executado:

```bash
python3 -B - <<'PY'
from pathlib import Path
import hashlib, json, os, stat
root=Path.cwd()
base=json.loads((root/'sdd/tasks/FLUXO-SDD-20261130/r3-baseline.json').read_text())['skills']
source=root/'.codex/skills'
assert not source.is_symlink() and not os.path.lexists(root/'.agents/skills')
after={}
for directory, dirs, files in os.walk(source, followlinks=False):
 for name in dirs:
  assert not (Path(directory)/name).is_symlink()
 for name in files:
  path=Path(directory)/name; info=path.lstat(); assert stat.S_ISREG(info.st_mode)
  data=path.read_bytes(); after[path.relative_to(source).as_posix()]={'sha256':hashlib.sha256(data).hexdigest(),'size':len(data),'mode':stat.S_IMODE(info.st_mode)}
assert len(after)==186 and after==base
assert sum(p.endswith('/SKILL.md') and p.count('/')==1 for p in after)==31
output=root/'sdd/tasks/FLUXO-SDD-20261130/r3-after.json'
with output.open('x') as stream:
 stream.write(json.dumps(after,ensure_ascii=False,indent=2,sort_keys=True)+'\n')
print('186/186 arquivos idênticos por caminho, sha256, tamanho e modo; 31 skills; .agents/skills ausente; manifesto atual recomposto e gravado:',output.relative_to(root))
PY
```

O comando cria o artefato uma única vez; sua repetição literal recusa sobrescrita.
Os 186 caminhos relativos e todos os campos SHA-256/tamanho/modo correspondem
integralmente à baseline. Nenhum symlink ou arquivo não regular foi aceito.

Revisão dos 18 consumidores contra as cópias anteriores: **exit 0** nas
asserções de integridade da baseline, modos atuais e substituições normativas.
Workflow, constituição, AGENTS e template correspondem exatamente ao baseline
com a substituição `.agents/skills` → `.codex/skills`. Os outros deltas foram
inspecionados por `difflib.unified_diff`; ADR/project/spec registram a correção sem
alegar nova descoberta. A remoção do tratamento especial de `.agents/skills` no
snapshot conserva a inclusão normal de `.codex` e a rejeição genérica de symlinks,
observadas nas duas fixtures. O guia já não percorre `.agents` na limpeza.

## Vereditos por critério

| AC | Estado | Método, resultado e limites |
|---|---|---|
| AC-01 | APPROVED | Reobservação estática atual: os dois testes de rotas/triagem passaram; workflow difere da baseline somente no caminho de skills. Consulta e Local ficam na raiz; coordenação conhecida sem risco material usa normal; risco material/novo exige alta. Não constitui execução de agentes desses perfis. |
| AC-02 | APPROVED — histórico r2 mantido | Nenhum cliente CLI/IDE reexecutado nesta revisão. A observação anterior e seus limites permanecem; este parecer não produz nova prova de descoberta. |
| AC-03 | APPROVED | Fonte física `.codex/skills`, `.agents/skills` ausente, catálogo bijetivo de 31 skills; 19 testes focados passaram. Consumidores ativos enumerados conferidos. Fixtures aceitam identidades atuais/legadas/mistas nas duas rotas, recusam identidades malformadas e fallback físico legado, mantêm input histórico ausente e não renovam hash stale. Não afirma validação de todos os históricos reais ou aprovação de checks globais. |
| AC-04 | INCONCLUSIVE | Workflow e guia atuais inspecionados no delta pertinente, conservando leitura comum e links. O requisito de checks globais com exit 0 continua não demonstrado pela limitação anterior; não foi repetido nem aprovado por estes testes focados. |
| AC-05 | APPROVED | Manifesto atual recomposto e comparado integralmente à baseline: 186/186 caminhos, bytes por SHA-256, tamanhos e modos correspondem; 31 skills e nenhuma árvore antiga. Prova o estado final observado, não todos os estados intermediários do movimento. |

## Revisão estrita dos quatro fontes pinados

Os bytes anteriores de cada fonte foram conferidos contra a baseline antes da
comparação. Aprovada a atualização estrita dos quatro pins abaixo:

| Fonte | SHA-256 aprovado | Delta revisado |
|---|---|---|
| `sdd/tools/validate.py` | `1b84cb367e705f711dd485f9f36e29f6d97369f0f4303d7388095e107a7757e2` | Duas referências físicas passam para `.codex/skills`; reconhecimento estrutural dos dois caminhos permanece. |
| `sdd/tools/tests/test_validate.py` | `9cd348f4b4b9e523d24b239fd75177ce71bdcdfe320e157cbd5ccc0fa6dffcce` | Fixture física codex; nomes/papéis atual e legado corrigidos; evidência continua literal e sem renovação de hash. |
| `tools/governance/tests/test_check_ox.py` | `4e1f1cce505950b317cf3e160ed75bbd36929e04b3b4a97737179d291a7f4304` | Skills atuais sob codex, fallback legado agents recusado; fixture de inspeção externa acompanha o caminho atual. |
| `tools/governance/tests/test_instruction_routes.py` | `9e42a9c07cd69cdd2f40962c3ce65b8b39026b5f61e7999c79bdc3a2347ff24c` | Somente caminho da skill Git e fonte do inventário mudam para codex. |

Esta aprovação cobre o delta de caminhos e regressões selecionadas; não alega
execução de scanners nativos, inspeção global ou renovação de aprovação histórica
de ferramentas. A conferência da configuração após o repin é uma observação
separada. O escritor do registro calcula os hashes SDD e integra este parecer.

Conferência final da configuração após o repin: **exit 0**. Comparação JSON
integral contra o baseline, admitindo exclusivamente a remoção de
`.agents/skills` das raízes, os quatro pins da tabela e o acréscimo da justificativa
r3; nenhuma outra diferença encontrada. Os quatro pins correspondem aos bytes
atuais das fontes e a justificativa anterior permanece como prefixo integral.
Não foi necessário repetir testes: o repin não alterou implementação ou fixtures.
