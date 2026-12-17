# Escopo autorizado — SDD-PROPORCIONAL-20261210

Decisão do mantenedor de 2026-12-16, materializada a pedido dele pela sessão auditora. Define quais
bytes pertencem à task. **Não é parecer, não aprova critério e não autoriza ativação nem commit.** O
veredito da auditoria externa continua INCONCLUSIVA.

- Base Git: `d974b8930d78aa0d086645273f01ab332686f86f`. Registro: r24.
- Detalhe de máquina: [manifesto.json](manifesto.json), com hash de cada arquivo e de cada trecho.
- Qualquer mudança nos bytes listados invalida a entrada correspondente, que precisa ser refeita.
- Se o registro receber nova revisão, muda só o hash dele.

## Como usar um trecho

Cada trecho do grupo B traz as linhas no arquivo atual, o SHA-256 do texto acrescentado e o texto
removido. Trocar, de baixo para cima, cada intervalo atual pelo texto removido produz o arquivo sem esta
task, cujo hash está em `sha256_sem_trechos_da_task`. A troca foi conferida nos 17 arquivos. Em
`bandit-baseline.json` o texto removido é indicado por linhas da base anterior.

## Grupo A — arquivos inteiros

| Arquivo | Mudança | SHA-256 |
|---|---|---|
| `AGENTS.md` | alterado | `2038bad4b71e19a3…` |
| `README.md` | alterado | `c68b450f002eee11…` |
| `Ox_SDD_Proposta_Final.md` | criado | `fa9b96f12062e806…` |
| `docs/README.md` | alterado | `503fa17d9dbb993a…` |
| `docs/development/replicar-governanca.md` | alterado | `7a7676226c4ffe29…` |
| `sdd/constitution.md` | alterado | `bbf7a3707c1f388b…` |
| `sdd/decisions/sdd-proporcional.md` | criado | `99efe1cda7cf0472…` |
| `sdd/templates/task-local.md` | criado | `54412c4ba2599a81…` |
| `sdd/tools/validate.py` | alterado | `463d85596289dc32…` |
| `sdd/tools/sddtask.py` | alterado | `5a86ddbd1d6f527e…` |
| `sdd/tools/tests/test_format2.py` | criado | `e10484dcf5dbf6b3…` |
| `sdd/tools/tests/test_sddtask.py` | alterado | `f517a7d28b850681…` |
| `sdd/tools/tests/test_validate.py` | alterado | `2bb17ef516c77194…` |
| `sdd/tools/tests/fixtures/task-format1.md` | criado | `4e9786bb9c22fe1a…` |
| `scripts/automate.sh` | alterado | `fe800e7eb2ce93b3…` |
| `scripts/local.sh` | alterado | `65a68b5d4aea60b8…` |
| `scripts/lib/lifecycle.sh` | alterado | `47f533b3c2227ad8…` |
| `scripts/lib/logs.sh` | alterado | `0847b8d0446e6a7e…` |
| `scripts/lib/process.sh` | alterado | `cec379236f6dfbc1…` |
| `scripts/lib/profiles.sh` | criado | `7b2c9eaa65828688…` |
| `scripts/config/native/ruff/ruff.toml` | alterado | `6b484babf47c00a8…` |
| `scripts/tests/test_profiles.py` | criado | `2d726f9ce81486af…` |
| `scripts/tests/test_local_lifecycle.py` | alterado | `7f9aa10812c3fd40…` |
| `tools/governance/scripts/run-tests.py` | alterado | `bda104a64bccec54…` |
| `tools/governance/config/sealed-archives.json` | criado | `3d35d1ac2a0c7024…` |
| `tools/governance/tests/conclusion_rule.rs` | criado | `37033ac211c7973f…` |
| `.claude/skills/codex-task-audit/SKILL.md` | alterado | `0b256335370869c3…` |
| `.claude/skills/codex-task-audit/references/ox-governance.md` | alterado | `af808bd78a955c7c…` |
| `sdd/tasks/SDD-PROPORCIONAL-20261210.md` | criado | `919aa0db11c4d5bf…` |

Diretório: `sdd/tasks/SDD-PROPORCIONAL-20261210/`, 174 arquivos, sem contar este `escopo-autorizado/`.

## Grupo B — só os trechos desta task

| ID | Arquivo | Trechos | Linhas | Atual | Sem esta task | Trechos de outra origem |
|---|---|---|---|---|---|---|
| GB01 | `sdd/workflow.md` | 31 | +412/-437 | `298f3c6afc1a…` | `65ab3c696304…` | antes da abertura: VALIDACAO-CODEX-20261203 |
| GB02 | `sdd/project.md` | 6 | +20/-43 | `7272db11a0d2…` | `8f5d99ab4e55…` | antes da abertura: VARREDURA-20261204 e outras anteriores; l. 15–15: REDESIGN-CANVAS-20261212; l. 16–16: REDESIGN-DESKTOP-20261212; l. 83–87: REDESIGN-DESKTOP-20261212; l. 126–128: REDESIGN-DESKTOP-20261212 |
| GB03 | `sdd/templates/task.md` | 21 | +25/-63 | `4cc54caffed0…` | `4e9786bb9c22…` | antes da abertura: VALIDACAO-CODEX-20261203 |
| GB04 | `sdd/specs/fluxo-sdd.md` | 5 | +28/-6 | `8d699fece249…` | `1d39d0fc1b1a…` | antes da abertura: VALIDACAO-CODEX-20261203 |
| GB05 | `scripts/README.md` | 5 | +76/-4 | `9665355ae3fd…` | `8928fbecf284…` | antes da abertura: VARREDURA-20261204 |
| GB06 | `scripts/config/automation.json` | 8 | +204/-12 | `238154b7eed4…` | `097066ae87da…` | antes da abertura: VARREDURA-20261204 |
| GB07 | `scripts/config/native/bandit/bandit-baseline.json` | 2 | +44025/-5384 | `a3e74a613564…` | `aee670e6aee3…` | antes da abertura: VARREDURA-20261204 |
| GB08 | `scripts/config/native/gitleaks/gitleaks.toml` | 1 | +64/-0 | `7ac096a2a8d0…` | `47f7f6020a05…` | antes da abertura: VARREDURA-20261204 |
| GB09 | `scripts/lib/registry.sh` | 3 | +29/-2 | `fab85b70a907…` | `26a1ce6c3b9e…` | antes da abertura: VARREDURA-20261204 |
| GB10 | `scripts/tests/test_gitleaks_manifest_exceptions.py` | 6 | +18/-7 | `ffb00bee1f56…` | `8fad8dee0298…` | antes da abertura: VARREDURA-20261204 |
| GB11 | `scripts/tests/test_snapshots.py` | 2 | +2/-3 | `0830c29d59ab…` | `2964f7a59474…` | antes da abertura: VARREDURA-20261204 |
| GB12 | `tools/governance/config/link-origins.json` | 23 | +907/-22 | `f0ae30eae2f6…` | `ff8634b218b7…` | antes da abertura: VARREDURA-20261204 |
| GB13 | `tools/governance/scripts/check-ox.py` | 20 | +134/-13 | `de598dfe3b24…` | `0ceb57a4c7a3…` | antes da abertura: VARREDURA-20261204 |
| GB14 | `tools/governance/tests/test_check_ox.py` | 2 | +146/-0 | `4b9f706356d9…` | `71e97927993b…` | antes da abertura: VARREDURA-20261204 |
| GB15 | `tools/governance/tests/test_instruction_routes.py` | 36 | +151/-92 | `4ef0ef03db2b…` | `636f3d381826…` | antes da abertura: VARREDURA-20261204 |
| GB16 | `DESIGN.md` | 1 | +1/-1 | `c1ce46875743…` | `bc39264d0c50…` | l. 541–576: REDESIGN-DESKTOP-20261212 e REDESIGN-CANVAS-20261212 |
| GB17 | `docs/development/local-artifacts.md` | 1 | +4/-3 | `9422978f065b…` | `4b68bd4f26d9…` | l. 29–36: sem task identificada (2026-12-11) |

Em `sdd/project.md`, a linha de atrito de 2026-12-12 é da REDESIGN-DESKTOP, mas fica numa seção criada
por esta task. Ela entra depois.

## Grupo C — efeitos em outras tasks

Não integram o escopo principal. Cada item é integrado pela task proprietária.

| ID | Proprietária | Alteração | Local | Dependência |
|---|---|---|---|---|
| GC01 | VARREDURA-20261204 | Revisão r25 | `sdd/tasks/VARREDURA-20261204.md`, l. 3561–3586 | cita o registro e o ADR desta task |
| GC02 | REDESIGN-DESKTOP-20261212 | Revisão r2 | `sdd/tasks/REDESIGN-DESKTOP-20261212.md`, l. 306–349 | cita a decisão S5 desta task |
| GC03 | MIGRACAO-AUDITOR-20260822 | Revisão r2 | `sdd/tasks/MIGRACAO-AUDITOR-20260822.md`, l. 295–326 | cita a decisão S5 desta task |
| GC04 | VALIDADOR-PACOTE-20261214 | Revisão r3 | `sdd/tasks/VALIDADOR-PACOTE-20261214.md`, l. 350–364 | decisão S2 desta task |
| GC05 | VALIDADOR-PACOTE-20261214 | Revisão r4 | `sdd/tasks/VALIDADOR-PACOTE-20261214.md`, l. 365–391 | T-33 desta task e T-13 da própria |
| GC06 | VALIDADOR-PACOTE-20261214 | renomeado de mutate.py, mesmos bytes | `sdd/tasks/VALIDADOR-PACOTE-20261214/execucao/mutacao/mutate.py.txt` | GC04 |
| GC07 | VALIDADOR-PACOTE-20261214 | T-33 desta task = T-13 da r4 da dona | `tools/verifier-package/`, 19 arquivos | GC05 |

Nos registros com revisão nova, a linha `Revisão atual` do cabeçalho acompanha o trecho.

## Exclusões

Tudo o que mudou no checkout e não está em A, B ou C.

| Proprietária | Quantidade | Base da atribuição |
|---|---|---|
| mista: UI, TINY-SKIA-AVISOS-20261207 e VARREDURA-20261204 | 2 | registros |
| UI: MENU-SUPERIOR-20261207, NAVEGACAO-LATERAL-20261208, ANIMACAO-LATERAL-20261208, REDESIGN-DESKTOP-20261212, REDESIGN-CANVAS-20261212 | 25 | registros |
| não determinada | 1 | só citado por FECHAMENTO-F0-20261201 |
| não determinada | 39 | nenhum registro cita o caminho exato |
| TINY-SKIA-AVISOS-20261207 | 11 | registro, por diretório |
| VARREDURA-20261204 | 7 | registro |
| não determinada | 1 | citado por INTEGRACAO-D14 e FECHAMENTO-F0 |
| VARREDURA-20261204 (retomadas e correções em registros de outras) | 196 | registro |
| MIGRACAO-AUDITOR-20260822 | 1 | diretório da própria task |
| manutenção do kit | não enumerado | POL-11 |
| RUIDO-BUSCA-20261214 | 2 | registro |
| VALIDACAO-CODEX-20261203 | 1 | registro |
| ANIMACAO-LATERAL-20261208 | 12 | diretório da própria task |
| MENU-SUPERIOR-20261207 | 7 | diretório da própria task |
| NAVEGACAO-LATERAL-20261208 | 7 | diretório da própria task |
| REDESIGN-CANVAS-20261212 | 1078 | diretório da própria task |
| REDESIGN-DESKTOP-20261212 | 179 | diretório da própria task |
| RUIDO-BUSCA-20261214 | 134 | diretório da própria task |
| cópia publicada pelo kit; acompanha o registro, não é obra do executor | 1 | mantenedor |
| TELEMETRIA-AGENTES-20261214 | 40 | diretório da própria task |
| TINY-SKIA-AVISOS-20261207 | 2 | diretório da própria task |
| VALIDACAO-CODEX-20261203 | 13 | diretório da própria task |
| VALIDADOR-PACOTE-20261214 | 42 | diretório da própria task |
| VARREDURA-20261204 | 5247 | diretório da própria task |
| TELEMETRIA-AGENTES-20261214 | 22 | registro |
| VALIDADOR-PACOTE-20261214 (inclui o grupo C) | 25 | registro |

Quarenta e um arquivos não têm proprietária determinada: 39 em `application/vendor/`, `f0_measure.rs` e
`sdd/specs/f0-gate.md`. Ficam fora desta task e precisam de dona antes de serem integrados. Arquivos
que não mudaram em relação ao HEAD são dependências, não entregas.

## Ordem recomendada de integração

Só depois do aceite ou de decisão registrada, com autorização de commit própria.

1. VALIDACAO-CODEX e VARREDURA até a r24, com as retomadas em FECHAMENTO-F0, INTEGRACAO-D14,
   PREFLIGHT e FLUXO-SDD. As fontes fixadas por esta task estão ali.
2. TINY-SKIA-AVISOS, MENU-SUPERIOR, NAVEGACAO-LATERAL, ANIMACAO-LATERAL, REDESIGN-DESKTOP r1 e
   REDESIGN-CANVAS.
3. RUIDO-BUSCA, TELEMETRIA-AGENTES e VALIDADOR-PACOTE até a r2.
4. **Esta task:** grupos A e B e o diretório.
5. Grupo C e a linha de atrito, logo em seguida, pelas proprietárias.

Simulação em cópias temporárias, com os passos 1 a 3 tratados em conjunto:

| Estado | `check-ox.py` | `validate.py` global |
|---|---|---|
| depois do passo 3 | 198 falhas | 30 |
| depois do passo 4 | 28 | 28 |
| depois do passo 5 | 0 | 0 |

O repositório só fica verde no fim do passo 5. Os passos 4 e 5 devem ser feitos na mesma janela. A ordem
interna dos passos 1 a 3 não foi simulada.
