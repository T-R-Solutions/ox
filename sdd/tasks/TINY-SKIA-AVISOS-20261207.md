# TINY-SKIA-AVISOS-20261207 — Corrigir avisos do tiny-skia no build de desenvolvimento

- Data de abertura: 2026-12-07
- Rota: Local — ajuste mecânico e reversível em um fork, com o mesmo build de consumo.
- Revisão atual: r1
- Spec(s): NOT APPLICABLE — correção de diagnóstico sem mudança de capacidade.
- Estado: incompleta

## 1. Prompt

Pedido original (literal, primeira linha): "corrija esse erros".
O log fornecido executa `cargo run --color=always --locked -p ox-app --bin ox --profile dev`,
lista oito avisos do `tiny-skia` e informa exit 0.

### 1 - Objetivos

Eliminar os oito avisos do `tiny-skia 0.11.4` no build de desenvolvimento do Ox.

### 2 - Requisitos

- Remover o reexport interno sem uso e explicitar os lifetimes já determinados pelas assinaturas.

### 3 - Restrições

- Preservar a lógica de rasterização, o lockfile e as alterações anteriores no fork. Usar os lints vigentes.
- Permissões: edição local e verificação focada offline, sob POL-05 e POL-11.

### 4 - Critérios de Aceitação

- AC-01: os oito avisos deixam de ser emitidos para o fork no perfil de desenvolvimento do Ox | método: build do binário com Cargo e compilação independente da biblioteca com as features efetivas e os dois lints em nível `deny`, com inspeção dos usos e assinaturas | esperado: exit 0, ausência dos oito diagnósticos e preservação dos lifetimes de entrada e saída.

### 5 - Entrega

- Arquivos/saídas: fontes e notice do fork `application/vendor/tiny-skia-0.11.4` e registro SDD.
- Regra de conclusão: a task está concluída quando AC-01…AC-n estiverem APPROVED
  ou NOT APPLICABLE e a seção 9 estiver preenchida.

## 2. Esclarecimentos

| Q | Pergunta | Resposta do usuário | AC/etapa afetados |
|---|---|---|---|

Suposições: nenhuma. O próprio log registra os diagnósticos como avisos.

## 3. Especificação

NOT APPLICABLE — rota Local

## 4. Plano

Skills lidas:

| SKILL.md | Motivo | Contribuição |
|---|---|---|
| `.codex/skills/prompt/SKILL.md` | etapas 1–2 | Critério focado na saída do build fornecido. |
| `.codex/skills/rust/SKILL.md` | etapa 7 | Manter o vínculo dos empréstimos e corrigir os diagnósticos na fonte. |
| `.codex/skills/software-testing/SKILL.md` | etapa 8 | Usar compilação focada como oráculo dos lints em contexto independente. |

## 5. Itens de trabalho

NOT APPLICABLE — rota Local

## 6. Coerência

NOT APPLICABLE — rota Local

## 7. Execução

| Item | Arquivos alterados | Teste executado | Exit | Observação |
|---|---|---|---|---|
| Correção dos oito avisos | `edge_builder.rs`, `pixmap.rs`, `shaders/pattern.rs`, `wide/mod.rs` e `OX-NOTICE.md` do fork | `cargo build --locked --offline -p ox-app --bin ox --profile dev` | 0 | `tiny-skia` e `ox-app` recompilados sem avisos. |
| Conferência do escopo | mesmos arquivos | `git diff --check` delimitado a esses cinco arquivos e `sha256sum application/Cargo.lock` antes e depois | 0 | Whitespace válido e lockfile com o mesmo SHA-256. A edição em `pixmap.rs` preservou a mudança anterior do decoder PNG. |

Falhas e tentativas abandonadas: a primeira consulta a `git status` foi ampla. A conferência subsequente usou caminhos explícitos.

## 8. Validação

| Input | Caminho ou saída | Papel | SHA-256 |
|---|---|---|---|
| I-01 | `application/vendor/tiny-skia-0.11.4/src/edge_builder.rs` | material | `e23933f317606d6fdf1e9e45988c9c8a1dadd2bc7c7658083ebcae4046d0f042` |
| I-02 | `application/vendor/tiny-skia-0.11.4/src/pixmap.rs` | material | `00a96aa288937b2528bef4a16561fbe6cd5ee1ad68e854630017d53d593dfc5b` |
| I-03 | `application/vendor/tiny-skia-0.11.4/src/shaders/pattern.rs` | material | `d23c035de948bd8698d59a4f39f8212fe81cb1f390da61da7e93f85e5eede1c3` |
| I-04 | `application/vendor/tiny-skia-0.11.4/src/wide/mod.rs` | material | `f95c286387209e201c1fa66a01071da88758fc881d8d6bcd80cf55d0be3b73b5` |
| I-05 | `application/vendor/tiny-skia-0.11.4/src/scan/hairline.rs` | material | `aa50d030fc207e198d0b106b9792dd9fc606bd6ccc11384327ce768d879ab5b1` |
| I-06 | `application/vendor/tiny-skia-0.11.4/Cargo.toml` | configuração | `5344008ace96a4632b8e2fdc495e31a35147cbbfbfa47f2aea285db18a533bee` |
| I-07 | `application/Cargo.toml` | configuração | `f41642ae09554fe80d90f03f66ae0e2cdd8d247790e09a987ca9574a849779c2` |
| I-08 | `application/Cargo.lock` | configuração | `64977ca2abcc18087303a582e8b5d035e08d86398e865484313ea4ea393c71d9` |
| I-09 | `application/rust-toolchain.toml` | configuração | `d13306be0ecda81ce779baa290ffb417380d525928477f16200884b5169cca33` |
| I-10 | `sdd/tasks/TINY-SKIA-AVISOS-20261207/verificacao.md` | oráculo | `1bae194d5228e0b84b22078000642ba4934fd7545378b615091fe421c7a7193e` |

| AC | Critério (SHA-256) | Método executado | Inputs | Resultado observado | Estado |
|---|---|---|---|---|---|
| AC-01 | `b353ee6e2504bb92e1e9a5a49d66945495bde0d454f9a4bc35f3a38f4e780176` | `rustc` com HIR tipado e os dois lints em `deny`, mais inspeção das assinaturas e consumidores locais | I-01, I-02, I-03, I-04, I-05, I-06, I-07, I-08, I-09, I-10 | Biblioteca com exit 0 e sem diagnósticos. Vínculos de lifetime e uso de `f32x2` conferidos. Build integrado com exit 0 na execução, ainda sem repetição no contexto independente. | INCONCLUSIVE |

Contexto do validador: ver [protocolo e comandos](TINY-SKIA-AVISOS-20261207/verificacao.md).

Cobertura do pedido e pendências: os oito pontos foram observados no fork. O parecer
independente cobre a biblioteca. Falta repetir o build integrado nesse contexto.

## 9. Fechamento

- Documentação: `application/vendor/tiny-skia-0.11.4/OX-NOTICE.md` registra a alteração local.
- `sdd/project.md`: sem mudança. O ajuste de diagnóstico preserva o estado das capacidades, a versão do fork e a configuração do build.
- Inputs da seção 8 alterados no fechamento: nenhum.
- Checks de governança: `python3 sdd/tools/validate.py --root . --task TINY-SKIA-AVISOS-20261207` (exit 0) e `python3 sdd/tools/sddtask.py evidence --task TINY-SKIA-AVISOS-20261207 --check --require-all` (exit 0), ambos focados neste registro e seus inputs. A POL-11 exige limitar o alcance aos caminhos permitidos.
- Pendências: repetir o build integrado em contexto independente com destinos de escrita autorizados. A auditoria independente posterior aguarda o aceite da task.
- Estado final: incompleta.
