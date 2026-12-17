# PREFLIGHT-PERSISTENCIA-20261201 — Revisar a preparação do experimento de persistência

- Data de abertura: 2026-12-01
- Rota: Completa — integridade de dados, dependências nativas, recuperação e decisão condicionada à evidência
- Revisão atual: r2
- Spec(s): `sdd/specs/local-persistence.md`
- Estado: incompleta

## 1. Prompt

Pedido original (literal): "ok, efetue esas etapas. planeja e execute, com critérios bem definidos"

### 1 - Objetivos

Revisar a prontidão da comparação descartável de SQLite e snapshots versionados, retomando o pacote T009. Preparar insumos e estabelecer o limite preciso para iniciar ensaios depois do F0.

### 2 - Requisitos

- Inspecionar as decisões D1–D4/D4-deps, o protocolo e os artefatos históricos de produto, confrontando com o ambiente e as autoridades atuais.
- Revalidar o contrato e os oráculos comuns para os casos E01–E08. Conferir a disponibilidade offline e identidade das dependências isoladas e a prontidão para congelamento e revisão do pacote.
- Registrar cada condição atendida, evidência ausente, condição de retomada e decisões reservadas a resultados futuros.

### 3 - Restrições

- NÃO acessar material vedado por POL-11, direta ou indiretamente. Usar caminhos, objetos históricos de produto e caches de dependências com origem confirmada. Tratar programas históricos como dados até inspecionar sua abrangência.
- NÃO executar candidatos antes do F0 e da revisão prévia prevista no ADR. Valem as configurações e permissões de falha adotadas. Resolução e preparação de dependências permanecem offline; consulta textual de notices nas fontes primárias exatas foi admitida pela raiz durante esta execução. Aquisição de pacotes, alteração de dependências do produto, efeitos sobre stores reais, D5 e D6 têm escopos próprios.
- Permissões: inspeção e preparação da retomada, materialização de insumos em área própria XFS quando necessária e checks offline focados de prontidão.

### 4 - Critérios de Aceitação

- AC-01: O plano de revisão cobre E01–E08 e as condições do pacote T009 | método: inspeção do mapa protocolo → fixture → oráculo → falha → efeito esperado, oráculo: ADR D2–D4 e protocolo comum versionado | esperado: todos os casos, cortes, variantes aplicáveis, limites e exclusões rastreáveis, com impeditivos e responsável indicados.
- AC-02: Os insumos isolados do experimento podem ser congelados | método: checar fixtures, manifestos, lockfile, checksums de dependências, licenças do alvo e ambiente local, oráculo: pacote T009 e ADR D4/D4-deps | esperado: bytes e versões exatos disponíveis em modo offline, XFS e espaço adequados ao limite de execução de 4 GiB, oráculos independentes dos candidatos, lacunas históricas resolvidas ou observadas como impeditivas.
- AC-03: A prontidão pré-ensaio está decidida por revisão independente | método: avaliar a evidência de AC-01/02 e as condições de revisão documentadas, oráculo: ADR D3/D4-deps e spec local-persistence | esperado: pacote congelado e revisado para os ensaios, com comparabilidade e risco residual explícitos; uma falta obrigatória impede marcar a preparação pronta.

### 5 - Entrega

- Arquivos/saídas: relatório focado de prontidão, identificação dos insumos, checks reproduzíveis e spec viva atualizada.
- Regra de conclusão: AC-01–03 APPROVED ou NOT APPLICABLE justificado, evidência atual e seção 9 preenchida. F0 fechado e pacote revisado são pré-condições para task posterior de comparação. D5 requer evidência comparável e revisão de risco. D6 requer autorização separada e critérios integrados AC-01–07.

## 2. Esclarecimentos

| Q | Pergunta | Resposta do usuário | AC/etapa afetados |
|---|---|---|---|

Suposições: SUPOSIÇÃO: preparação e levantamento sem execução de candidatos podem avançar durante o F0. A ordem adotada para os ensaios e entrega da persistência permanece pós-F0.

## 3. Especificação

Motivação: reobservar a preparação histórica com oráculos e material atuais, identificando as condições de execução do experimento. Planejamento independente recebido de `/root/persistence/planner`.

- REQ-01: Rastrear E01–E08 e suas 54 variantes, fixtures, oráculos, falhas, resultados esperados, exclusões e responsáveis.
- REQ-02: Demonstrar disponibilidade offline dos insumos exatos Linux x86_64, incluindo corpus, manifestos, fontes, lockfile, dependências, licenças e ambiente XFS.
- REQ-03: Obter revisão independente da preparação, com impeditivos, comparabilidade, riscos residuais e retomada após F0.
- AC-01 → REQ-01
- AC-02 → REQ-02
- AC-03 → REQ-03

Cenários rejeitados: corpus incompleto marcado como congelado; oráculo derivado de candidato; falta de crate de outro alvo automaticamente tratada como bloqueio Linux; licença presumida; ensaio anterior aos gates; aceite de produto por resultado da preparação.

## 4. Plano

| Decisão | REQ | Escolha | Alternativa descartada e motivo |
|---|---|---|---|
| D-01 | REQ-01 | Mapa por variante, fixture, oráculo, barreira e resultado esperado. | Checklist apenas por título esconde cortes e lacunas. |
| D-02 | REQ-02 | Pacote descartável offline com identidades históricas e resolução específica Linux; registrar compilabilidade e licença observadas. | Restauração cega ou exigência de crates exclusivos de outros alvos produz conclusões indevidas. |
| D-03 | REQ-01, REQ-02, REQ-03 | Revisão independente do material identificado e decisão explícita de prontidão ou impedimento. | Autodeclaração documental não demonstra o critério. |

Skills lidas:

| SKILL.md | Motivo | Contribuição |
|---|---|---|
| `.codex/skills/prompt/SKILL.md` | etapas 1–2 | Critérios com oráculo e conclusão separada para a revisão pré-ensaio. |
| `.codex/skills/database-engineering/SKILL.md` | delimitação técnica | Identidade, atomicidade, incerteza no commit e migração recuperável. |
| `.codex/skills/software-testing/SKILL.md` | delimitação de evidência | Oráculos independentes e distinção entre análise, simulação e observação de persistência real. |
| `.codex/skills/rust/SKILL.md` | T-04, compilação e fixture | Rust std seguro, edição/toolchain, pacote isolado e limites da compilação nativa. Referências lidas `service-engineering` pelo implementador e `advanced-boundaries` pela coordenação. |
| `.codex/skills/agent-runtime-engineering/SKILL.md` | T-04, supervisão | Barreiras de processo, leitura de stdout/stderr, cancelamento e recolhimento do filho próprio. Referência `process-supervision` lida pelo implementador. |

ADR: `docs/decisions/local-persistence-experiment-20261105.md`.

## 5. Itens de trabalho

| Item | D | Arquivos (dono) | Depende de | Teste | Pronto quando | Skill |
|---|---|---|---|---|---|---|
| T-01 | D-01 | Mapa `sdd/tasks/PREFLIGHT-PERSISTENCIA-20261201/cases.json` e relatório — implementador; registro — orquestrador | — | Inspeção das 54 variantes E01–E08 com fixtures, oráculos, barreiras, exclusões e responsável; AC-01 | Toda variante rastreável ou com impedimento explícito | `database-engineering`, `software-testing` |
| T-02 | D-02 | `.local/build/persistence-experiment-preflight-20261201/` e artefatos da task — implementador | T-01 | Recomposição de bytes, referências, resolução/build Linux offline e licenças; AC-02 | Cada insumo obrigatório identificado e disponível, ou falta material registrada | `database-engineering`, `software-testing` |
| T-03 | D-03 | Parecer — verificador sem edição; registro e `sdd/specs/local-persistence.md` — orquestrador; `sdd/project.md` — raiz | T-01, T-02, T-04 | Revisão independente por AC-01, AC-02, AC-03, matriz e atualidade do SDD | Vereditos vinculados ao material e retomada concreta de toda pendência | `software-testing`, `database-engineering` |
| T-04 | D-02 | Fontes neutras `sdd/tasks/PREFLIGHT-PERSISTENCIA-20261201/neutral/` e área de build própria — implementador; `cargo-check.log/json` — coordenação | T-01, T-02 | Compilação offline do pacote vazio, outcomes reais 0/17, cancelamento antes/depois de efeito, log externo de efeitos/acks e manifestação de 128 MiB/128 MiB+1; AC-02 | Material neutro executável e inputs de admissão identificados por bytes, com limites de cobertura do Engine/candidatos explícitos | `software-testing`, `database-engineering`, `rust`, `agent-runtime-engineering` |

## 6. Coerência

Matriz (`python3 sdd/tools/validate.py --root . --task PREFLIGHT-PERSISTENCIA-20261201 --matrix`): exit 0 após integração. Primeira tentativa exit 1 porque a notação AC-01–03 não enumerava os identificadores para o parser e D-03 precisava atender os três REQs revisados; ambos foram explicitados sem mudar critérios.

Conflitos com POL/GOV/RQ: nenhum identificado pelo planejador. Todas as operações são delimitadas aos materiais da task, referências de produto e caches específicos de dependências.

## 7. Execução

| Item | Arquivos alterados | Teste executado | Exit | Observação |
|---|---|---|---|---|
| T-01 | `cases.json`, `historical-inputs.json`, `historical/`, `references.json` no diretório da task | `python3 sdd/tasks/PREFLIGHT-PERSISTENCIA-20261201/prepare.py` e `check.py` | 0 | 21 blobs exatos e 54 variantes rastreadas, com oráculos, responsáveis, barreiras e lacunas. |
| T-02 | `raw-binding.json`, ledgers de dependências/fontes/licenças, relatórios e área de build própria | preparação, `dependencies.py`, `finish.py` e `check.py`; Cargo metadata Linux offline locked | 0 | 83 payloads e 126130608 bytes iguais ao histórico; 159 dependências registry alcançáveis Linux disponíveis; oito ausências do lock pertencem a outros alvos. |
| T-02 | `report.md`, `linux-resolved.json`, `license-checks.json` | inspeção do pacote e notices aplicáveis | 0 | Dez notices Iced pendentes de revisão, sete com candidato do mesmo commit; compilação nativa, hooks físicos, efeitos/acks e admissão concreta ainda sem observação. |
| T-02 (fontes) | `notice-review.md`, `notice-sources/` | consultas web/curl às revisões primárias exatas e confronto com manifests herdados | 0/22 | Nove notices sustentados por origem e revisão exatas. LICENSE da revisão iced_tiny_skia retorna HTTP 404 e API do commit HTTP 422. |
| T-03 (primeira observação) | `parecer-preparacao.md`, `metadata-linux.json`, ledgers corrigidos e spec | revisão independente e `python3 -B sdd/tasks/PREFLIGHT-PERSISTENCIA-20261201/check.py` | 0 | AC-01 APPROVED, AC-02/AC-03 INCONCLUSIVE. O verificador corrigiu a classificação de tamanho da metadata, reobservou o arquivo versionável e manteve as lacunas de execução. |
| T-04 | `neutral/` fontes, logs, observações e manifesto de admissão | `python3 -B sdd/tasks/PREFLIGHT-PERSISTENCIA-20261201/neutral/execute.py --phase neutral --observation neutral-20261201-01` e `neutral/inspect.py` | 0 | Rust std compilado; seis casos de processo com exits 0/17/130/-9/130/-9 e efeitos 1/1/0/0/1/1; 128 MiB/128 MiB+1 materializados e cobrados por ocorrência. |
| T-04 (dependências) | `cargo-check.log`, `cargo-check.json` | `cargo +1.99.1 check --offline --locked --target x86_64-unknown-linux-gnu --jobs 2` no pacote vazio isolado, após reobservação das configurações | 0 | 22,45 s observados, identidades de Rust/Cargo/cc/ld/pkg-config capturadas, lock preservado. Área própria observada após ambos os lotes com 432194933 bytes, abaixo de 4 GiB. |
| T-01 (contrato) | `historical/configuration.md`, `configuration-origin.json`, `candidate-contract.md` | inspeção do contrato histórico e da correção de publicação da revisão sucessora | 0 | Desenho v1 e mapeamento planejado de barreiras para revisão. Hooks físicos e valores efetivos serão observados depois da implementação experimental; essa observação não condiciona a escrita prévia do candidato. |

Falhas e tentativas abandonadas: integração inicial da matriz exit 1 corrigida na etapa 6; primeiro mapa sobrescrevia o campo histórico `corpora`, detectado pelo check e corrigido em campo separado `corpus_coverage`; primeira reprodução recusou ordem divergente de bytes JSON, corrigida mantendo o mapa anterior em área própria. Relatório registra essas tentativas. Uma leitura auxiliar da coordenação procurou `check-result.json`, que não existe; os resultados são a saída dos comandos e o relatório.

Escrita adicional autorizada pela coordenação para a extração normal das dependências exatas e locks incidentais em `.cache/ox/cargo-home/`, após conferir as configurações Cargo ancestrais. Metadata observou o alvo Linux sem aquisição de rede. O verificador identificou que a saída integral tem 790175 bytes e cabe no limite de 1 MiB. Seus bytes foram arquivados em `sdd/tasks/PREFLIGHT-PERSISTENCIA-20261201/metadata-linux.json`, mantendo a cópia original no build e os ledgers anteriores. `linux-resolved.json` e `cargo-commands.json` agora apontam para a cópia versionável. O verificador inspecionou a saída integral e refez a alcançabilidade, sem recompor Cargo metadata ou Cargo check.

## 8. Validação

| Input | Caminho ou saída | Papel | SHA-256 |
|---|---|---|---|
| I-01 | `sdd/tasks/PREFLIGHT-PERSISTENCIA-20261201/cases.json` | material | `e92f6ff7b212f6578f6fb4c08702edc6cc77439636acbae1aa7e8ba766bc176c` |
| I-02 | `sdd/tasks/PREFLIGHT-PERSISTENCIA-20261201/historical/experiment-protocol.md` | oráculo | `2ed78fb91e87a2df3d053645ed3aea105f6e0451bd1125d375cb08e929b4d3bb` |
| I-03 | `sdd/tasks/PREFLIGHT-PERSISTENCIA-20261201/candidate-contract.md` | material | `a925445d92101979290d364ed7073708dad17357a47184a9e8ee712534bd7156` |
| I-04 | `sdd/tasks/PREFLIGHT-PERSISTENCIA-20261201/historical/configuration.md` | configuração | `16d418fa9b191f6c1f9c2abbcb7aff7c89de450990da6afc7adf59887d24a99b` |
| I-05 | `sdd/tasks/PREFLIGHT-PERSISTENCIA-20261201/historical/successor/review.md` | oráculo | `19d0cae464646bc81249e56ea3089a6e1a123ee4cdf081c323a585e0019987d2` |
| I-06 | `sdd/tasks/PREFLIGHT-PERSISTENCIA-20261201/raw-binding.json` | material | `2f4308dffbd1dcf45c7f7c15c45c84846541594fbd6ffceca20aca70fc06216f` |
| I-07 | `sdd/tasks/PREFLIGHT-PERSISTENCIA-20261201/metadata-linux.json` | material | `e6524e21ed0e3b5d3c29eb904e466c9a5bb4bf10d7a3d05b3b4d336bf942a7c3` |
| I-08 | `sdd/tasks/PREFLIGHT-PERSISTENCIA-20261201/linux-resolved.json` | material | `a4ce5b0bbaee0dc81da87770176fe15c9b0f0f4fc4d26e4abffb0fb1a1c90e61` |
| I-09 | `sdd/tasks/PREFLIGHT-PERSISTENCIA-20261201/historical/Cargo.lock` | configuração | `21c161d8dc4e38ae617c2df9a0d300ab91f5ac0d3299f7c9d132604e04da5207` |
| I-10 | `sdd/tasks/PREFLIGHT-PERSISTENCIA-20261201/historical/Cargo.toml` | configuração | `7df18a3e328e0078cb3a58ca913ebd135602a63119f53a58a578b6e9b504ea45` |
| I-11 | `sdd/tasks/PREFLIGHT-PERSISTENCIA-20261201/notice-review.md` | material | `53c5cf8242665930efb261ad435195d4c230d53f5b3099551a6f135bb70807c2` |
| I-12 | `sdd/tasks/PREFLIGHT-PERSISTENCIA-20261201/notice-sources/observations.json` | material | `f1cf08cf63ff50ddd30685ac9e8057484951467bc57efa139e4e1b08f6af07bf` |
| I-13 | `sdd/tasks/PREFLIGHT-PERSISTENCIA-20261201/notice-sources/manifest-inheritance.json` | material | `c6a528c55648e159cc4559dde8a14182eed9267e1d11e4b0e5e966ada7d2e8a3` |
| I-14 | `sdd/tasks/PREFLIGHT-PERSISTENCIA-20261201/notice-sources/tiny-skia-source-recheck.json` | material | `27b6eeb15d9e71c2915bdfc06bc522cf6cdfb0cf766e3b9855efdbd934a529d2` |
| I-15 | `sdd/tasks/PREFLIGHT-PERSISTENCIA-20261201/cargo-check.json` | material | `43f1c1cf1228f11d87c0a15a1dff8b8b42f04237dcc83d86f9867727ae93585c` |
| I-16 | `sdd/tasks/PREFLIGHT-PERSISTENCIA-20261201/cargo-check.log` | material | `63a9891399532e4fad88e62c1c4cf4cf8431d125eb6c85e0c32a9ddca95c5ff6` |
| I-17 | `sdd/tasks/PREFLIGHT-PERSISTENCIA-20261201/neutral/fixture.rs` | material | `7571d06dcd33b26e93347b40ca42fe4c0880273de5c417251852750a22b73c86` |
| I-18 | `sdd/tasks/PREFLIGHT-PERSISTENCIA-20261201/neutral/supervisor.py` | material | `d9b104cb53370b9ae06de9e229ebd8be1af3a2de7436529da55338f8a108dc51` |
| I-19 | `sdd/tasks/PREFLIGHT-PERSISTENCIA-20261201/neutral/admission.py` | material | `690ef6db6ea332ab7eab4662414383d696dd45b0ec2476d9b36265a522610b89` |
| I-20 | `sdd/tasks/PREFLIGHT-PERSISTENCIA-20261201/neutral/admission-manifest.json` | material | `4c93e886e1cf8d6a798594ec5907a9b5915ac3bb2390e7c8dd4b43c9996222ee` |
| I-21 | `sdd/tasks/PREFLIGHT-PERSISTENCIA-20261201/neutral/observations/neutral-20261201-01/results.json` | material | `944c5244e14128285a414f5a430aff13a5bb33ad3d9ec4cc0e13f15b368d2d07` |
| I-22 | `sdd/tasks/PREFLIGHT-PERSISTENCIA-20261201/neutral/observations/neutral-20261201-01/inspection.json` | material | `db19b9d36079325ac02ab147460316dd435170a1170b5fa09b7bd641b2e83df0` |
| I-23 | `sdd/tasks/PREFLIGHT-PERSISTENCIA-20261201/neutral/observations/neutral-20261201-01/configuration.json` | configuração | `e28f861e341ac634ec72691c02779fa5ad395186dfa0d49766d831af3c4d83da` |
| I-24 | `sdd/tasks/PREFLIGHT-PERSISTENCIA-20261201/parecer-preparacao.md` | material | `ae21bdaa2923f46489382b6d502cee8dd2a389bacb7e3815445edf45a8af5651` |
| I-25 | `sdd/tasks/PREFLIGHT-PERSISTENCIA-20261201/parecer-final.md` | material | `bf774bfa5881139ca633de884eb7fe3ceca7404d0339b32a8b6ea2f5b4258bfc` |
| I-26 | `docs/decisions/local-persistence-experiment-20261105.md` | oráculo | `2a8c36bc281e44205e275eb7be2bbf63641cc56e814d9dd802316c770ff63081` |
| I-27 | `sdd/specs/local-persistence.md` | oráculo | `f886eb35e36ab44cde8c73029fe1896d0478f712df168951c39cd078a96f3ee3` |
| I-28 | `sdd/tasks/PREFLIGHT-PERSISTENCIA-20261201/check.py` | oráculo | `f571834f8f949c355642e719c3fff2638bb2dce2b416ced432f7707abcb033ba` |

| AC | Critério (SHA-256) | Método executado | Inputs | Resultado observado | Estado |
|---|---|---|---|---|---|
| AC-01 | `ac952d0ef5882a69291be41ab8097d712b9e323bb61e1f36b12779a223e369af` | Inspeção independente do mapa e deltas do contrato contra protocolo e ADR | I-01, I-02, I-03, I-04, I-05, I-24, I-25, I-26 | 54 variantes rastreadas; sync dos dois pais e barreiras planejadas consistentes; B4 preserva resultado completo antes de resposta | APPROVED |
| AC-02 | `70434723be9f2bdfa4446763a1cf6ff235fb9b38bf52c0e2b819b9a4fa1eadc5` | Reobservação independente de corpus, grafo, fontes/logs/efeitos neutros e bytes/contas de admissão; inspeção de Cargo e notices sem recompor build | I-02, I-06, I-07, I-08, I-09, I-10, I-11, I-12, I-13, I-14, I-15, I-16, I-17, I-18, I-19, I-20, I-21, I-22, I-23, I-24, I-25, I-26, I-28 | 83 payloads, 159 deps Linux, seis casos neutros e limites 128 MiB/128 MiB+1 sustentados; notice iced_tiny_skia 0.14.1 exato ausente impede congelamento pronto | INCONCLUSIVE |
| AC-03 | `b9be921a831c7d68f9d0e0f4290cdf03d54276bcbde352199e3016606987c67a` | Revisão independente conjunta das condições D3/D4-deps e distinção preparação/experimento | I-03, I-11, I-24, I-25, I-26, I-27 | Prontidão não aprovada por notice material restante; revisão concluída, F0 e observações dos candidatos pertencem à etapa posterior | INCONCLUSIVE |

Contexto do validador: independente — `/root/persistence/verifier`, sem edição. Parecer inicial preservado e reobservação final em `parecer-final.md`. A coordenação apenas integra resultados e hashes.

### Primeira revisão independente (histórica)

O parecer em `sdd/tasks/PREFLIGHT-PERSISTENCIA-20261201/parecer-preparacao.md`
registra AC-01 APPROVED e AC-02/AC-03 INCONCLUSIVE, com material, métodos,
limites e a correção da retenção da metadata. O comando Cargo foi observado
pelo implementador; o verificador inspecionou sua saída integral e refez a
alcançabilidade do grafo, sem recompô-lo. Uma inspeção inicial do verificador
falhou por interpretação de estados estruturados e foi corrigida.

A raiz determinou prosseguimento com compilação neutra e materialização de
fixtures de efeitos/acks e admissão concreta. O lote foi executado após o fim da janela de medição GUI e recebeu a reobservação final independente registrada abaixo.

O item T-04 detalha essa continuação de D-02/REQ-02. Os outcomes e as contagens
esperadas vêm do protocolo E01/E02/E07/E08; o teste neutro observa a fixture e o
supervisor. A integração dos candidatos com as barreiras físicas terá observação
própria no experimento posterior.

O contrato de configuração histórico foi recuperado como input adicional. A raiz
confirmou a distinção entre congelar desenho/oráculos/mapeamento planejado nesta
preparação e observar hooks/configurações efetivos depois de implementar os
candidatos. A revisão prévia e o notice material permanecem condições reais.

### Reobservação final

`parecer-final.md` registra a revisão de T-04 e do contrato: AC-01 APPROVED,
AC-02/03 INCONCLUSIVE pelo notice restante. Os vetores, fontes, logs e efeitos
foram reconferidos com expectativas próprias sem importar a tabela CASES do
supervisor. Não foram recompostos Cargo metadata, Cargo check ou processos da
fixture. A revisão não demonstra link final, PRAGMAs carregados, admissão pelo
Engine nem comportamento dos candidatos. Os bytes grandes permanecem na área
isolada, identificados nos manifestos; saídas e logs pequenos estão arquivados.
A revisão não encontrou outro impeditivo material prévio.

## 9. Fechamento

- Documentação: `sdd/specs/local-persistence.md`, relatórios, contrato, ledgers e fontes/logs neutros em `sdd/tasks/PREFLIGHT-PERSISTENCIA-20261201/` atualizados.
- `sdd/project.md`: atualizado pela raiz com resultados e impedimento preciso em 2026-12-01.
- Inputs da seção 8 alterados no fechamento: nenhum após integração do parecer final e atualização da spec; hashes gravados depois dessa integração.
- Checks de governança: validação focada da task/matriz, spec nomeada e evidência com `--check --require-all`; resultados finais registrados abaixo. Escopo inspecionado previamente: registro nomeado, inputs explícitos, spec e regras do workflow. Checks globais excluídos por POL-11; não se declara verificação completa. Revisão visual NOT APPLICABLE — nenhuma superfície/layout alterado.
- Pendências: notice material de `iced_tiny_skia 0.14.1` na revisão exata → pacote ainda não pronto → obter fonte aplicável com proveniência, integrar congelamento e reobservar AC-02/03. Ensaios aguardam também fechamento F0 e as condições D3/D4-deps; D5/D6 permanecem para rodadas próprias. Auditoria externa independente posterior pendente.
- Estado final: incompleta — AC-02/03 INCONCLUSIVE; checks de integridade atuais não aprovam prontidão nem persistência operacional.

Checks finais observados em 2026-12-01:

- `python3 sdd/tools/validate.py --root . --task PREFLIGHT-PERSISTENCIA-20261201 --matrix`: exit 0, estrutura e matriz de uma task.
- Chamada direta `validate.spec_errors(Path('sdd/specs/local-persistence.md'))`, com import restrito de `sdd/tools`: exit 0, lista de erros vazia.
- `python3 sdd/tools/sddtask.py evidence --task PREFLIGHT-PERSISTENCIA-20261201 --write`: exit 0, 31 células preenchidas.
- `python3 sdd/tools/sddtask.py evidence --task PREFLIGHT-PERSISTENCIA-20261201 --check --require-all`: exit 0, zero problemas em 31 verificações; repetido após este registro de fechamento.

## Revisão r2 — 2026-12-04

Motivo: scripts referenciados pelas observações efetivas receberam correções de qualidade na revisão r3 de `VARREDURA-20261204`. A dependência foi mapeada por caminho e os originais foram preservados antes das edições; esta revisão registra a retomada sem renovar a observação histórica.

### 7. Execução

O mapa dos inputs efetivos identifica 1 critérios dependentes dos scripts alterados. Para cada dependência, o SHA-256 dos bytes da transcrição original preservada foi comparado com o hash histórico registrado, com igualdade, e a fonte atual foi constatada diferente. Nenhum caminho ou hash histórico deste registro foi reescrito.

A proveniência está em `sdd/tasks/VARREDURA-20261204/r3/scripts/originals-receipt.json`; cada campo `path` identifica a fonte e `original` identifica a transcrição byte-idêntica em `r3/scripts/originals/`. A correspondência deste registro está em `sdd/tasks/VARREDURA-20261204/r3/governance/script-dependent-retomada.json`. Essas referências documentam preservação; não constituem novo aceite dos critérios.

### 8. Validação

#### Observações vigentes da retomada

| AC | Critério (SHA-256) | Método executado | Inputs | Resultado observado | Estado |
|---|---|---|---|---|---|
| AC-02 | `70434723be9f2bdfa4446763a1cf6ff235fb9b38bf52c0e2b819b9a4fa1eadc5` | Retomada documental pelo mapa nominal de scripts alterados e conferência dos originais preservados; nenhuma reobservação funcional | — | Scripts históricos I-18, I-19, I-28 mudaram; seus bytes originais conferem com os hashes registrados e permanecem em VARREDURA r3. Reobservar o critério sobre as fontes atuais antes de decidir novamente | UNVERIFIED |

As linhas UNVERIFIED registram ausência de reobservação sobre as fontes atuais. As reprovações e aprovações anteriores continuam preservadas com seu domínio e seus inputs originais. Critérios sem dependência identificada conservam suas observações e limites anteriores.

#### Observações substituídas por alteração de scripts (obsoletas)

Cópias literais das linhas anteriormente efetivas, conservadas também nas camadas de origem. A preservação dos bytes anteriores não recompõe os comandos nem renova suas conclusões.

| AC | Critério (SHA-256) | Método executado | Inputs | Resultado observado | Estado |
|---|---|---|---|---|---|
| AC-02 | `70434723be9f2bdfa4446763a1cf6ff235fb9b38bf52c0e2b819b9a4fa1eadc5` | Reobservação independente de corpus, grafo, fontes/logs/efeitos neutros e bytes/contas de admissão; inspeção de Cargo e notices sem recompor build | I-02, I-06, I-07, I-08, I-09, I-10, I-11, I-12, I-13, I-14, I-15, I-16, I-17, I-18, I-19, I-20, I-21, I-22, I-23, I-24, I-25, I-26, I-28 | 83 payloads, 159 deps Linux, seis casos neutros e limites 128 MiB/128 MiB+1 sustentados; notice iced_tiny_skia 0.14.1 exato ausente impede congelamento pronto | INCONCLUSIVE |

### 9. Fechamento

- Documentação: retomada dos critérios dependentes registrada; evidências, caminhos, hashes e critérios anteriores preservados.
- `sdd/project.md`: integração do estado atual a cargo do escritor de VARREDURA; esta revisão não executa novo aceite funcional.
- Inputs da seção 8 alterados no fechamento: nenhum hash ou caminho histórico renovado; observações dependentes sucedidas por UNVERIFIED sem novos inputs de aceitação.
- Checks de governança: conferência de originais, mapeamento de dependências e integridade do prefixo histórico passaram; `validate.py --root . --task PREFLIGHT-PERSISTENCIA-20261201 --matrix` e `sddtask.py evidence --root . --task PREFLIGHT-PERSISTENCIA-20261201 --check --require-all` passaram com exit 0. A conferência nominal registra formato, critérios e hashes vigentes; não recompõe comandos nem aprova critérios UNVERIFIED. Nenhum check global ou nova sessão independente foi iniciado nesta revisão.
- Pendências: executar reobservação independente qualificada dos critérios UNVERIFIED com fontes atuais, oráculos e configuração identificados; conservar as limitações funcionais e a auditoria externa pendentes.
- Estado final: incompleta — retomada documental aplicada; não há nova conclusão funcional.
