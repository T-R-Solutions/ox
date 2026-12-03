# Ox — estado do projeto

Estado atual apenas. Autorizações anteriores não renovam permissões; o pedido vigente
e a política do [workflow](workflow.md#operações-git-e-permissões) delimitam a execução.

## Identidade e fase

- Produto: Ox — aplicativo desktop agent-first, local-first e extensível.
- Fase: `implementation-foundation`. Estado do aplicativo: `bootstrap-implemented`.

## Escopo autorizado vigente

| Data | Task | Escopo | Exclusões |
|---|---|---|---|
| 2026-12-02 | [INTEGRACAO-D14-20261202](tasks/INTEGRACAO-D14-20261202.md) | Decisão, integração local e aceite de Q08/Q10 no build do produto, com reavaliação do F0 | Conteúdo vedado pela POL-11, ampliação do F0, persistência, publicação, stage/commit e verificação completa |
| 2026-12-01 | [FECHAMENTO-F0-20261201](tasks/FECHAMENTO-F0-20261201.md) | Revalidação da fundação no envelope F0 e correção experimental de raster e latência usando a fonte já adquirida de `iced_tiny_skia 0.14.0` | Conteúdo vedado pela POL-11, ampliação do envelope, promoção ao produto, stage/commit, novos downloads e verificação completa |
| 2026-12-01 | [PREFLIGHT-PERSISTENCIA-20261201](tasks/PREFLIGHT-PERSISTENCIA-20261201.md) | Revisão offline dos pré-requisitos da comparação SQLite e snapshots versionados | Ensaios dependem do F0 e da revisão prévia, D5/D6 dependem de decisões próprias |

Pedidos novos definem seu próprio escopo; o pedido original é o limite de permissão.
As autorizações de AUDITORIA-KIT-20261124 e MIGRACAO-AUDITOR-20260822 são históricas,
substituídas para este trabalho; não autorizam manutenção, acesso ao kit ou reinstalação
do lançador.

## Auditoria independente

Desde 2026-11-30, o Codex atua no checkout canônico sem lançador isolado. A separação
por instruções está adotada no [ADR de coesão](decisions/coesao-governanca-separacao-instrucoes.md).
Custódia, vedação e exceção de commits: [regra constitucional](constitution.md#integridade-evidência-e-autorização).
Resposta ao parecer: [workflow](workflow.md#evidência-e-retomada).

## Stack e organização

- Produto: Rust 1.99.1 (pinado), edition 2024, Iced 0.14.0; workspace virtual em
  `application/` com 16 crates (`application/crates/<crate>/src|tests`). Linux x86_64.
- Governança: Python 3.11+ stdlib em `sdd/tools/` e `tools/governance/`. Não valida o
  produto Rust.
- Visual: [DESIGN.md](../DESIGN.md) e [surfaces](../docs/design/surfaces.md), baseline RQ-01. Revisão de
  layout conforme [papel revisor visual](workflow.md#papel-revisor-visual).

## Estado das capacidades

Specs vivas em [specs/](specs/README.md). As 10 migradas em 2026-11-23 têm ACs `(herdado)`:
o estado vem do modelo anterior e a evidência bruta foi removida. Limites conhecidos:

- `f0-gate`: fechado no envelope adotado. O D14 está integrado no build
  dev Linux x86_64 com forks locais de `iced_tiny_skia 0.14.0` e `tiny-skia 0.11.4`.
  Q08 foi aprovado nas 12 células da matriz nativa. Os máximos de resposta e frame
  foram 98,352 ms e 68,864 ms em X11 via Xwayland e 68,527 ms e 48,122 ms em
  Wayland. RSS e CPU ociosa passaram em todas as células. Seis jornadas X11 e
  a jornada Wayland passaram no executável normal, com retorno de foco X11
  idêntico em RGB. Q10 foi aprovado no grafo efetivo e no snapshot RustSec de
  2026-12-01. O aviso de `ttf-parser 0.25.1` segue a exceção vigente. O perfil
  SVG do Ox preserva os assets embutidos e exclui o processamento de texto
  SVG e a compilação de `rustybuzz`. Os resultados anteriores ficam na
  [revalidação do F0](tasks/FECHAMENTO-F0-20261201.md#revisão-r5--2026-12-01).
  [Integração do D14](tasks/INTEGRACAO-D14-20261202.md) · [Matriz nativa](tasks/INTEGRACAO-D14-20261202/gui/matrix-report.md)
- `local-persistence`: AC-01–07 UNVERIFIED. A [preparação da comparação](tasks/PREFLIGHT-PERSISTENCIA-20261201.md)
  recompôs 83 payloads, mapeou 54 variantes, resolveu 159 dependências Linux,
  passou no Cargo check offline e verificou seis casos neutros e o limite de admissão.
  Plano aprovado. Congelamento e prontidão pré-ensaio INCONCLUSIVE por ausência do
  notice aplicável à revisão exata de `iced_tiny_skia 0.14.1` no pacote do
  experimento. Ensaios aguardam a revisão do congelamento e o aceite da
  preparação no grafo que será ensaiado. D5/D6 permanecem pendentes.
- `ide-shell`: AC-02, AC-03, AC-07 e AC-08 APPROVED. AC-01 e AC-04–06 INCONCLUSIVE.
  A seleção troca a tela da bancada e a assinatura usa os SVGs originais.
  [Navegação e marca](tasks/NAVEGACAO-MARCA-20261201.md)
- `bootstrap` AC-02 e `local-task-ui` AC-05 APPROVED; os demais ACs de produto INCONCLUSIVE
  ou UNVERIFIED.
- Agentes reais, grafo e persistência de tarefas: não implementados.

## Fluxo de trabalho

Fonte de skills: `.codex/skills`, com descoberta CLI/IDE qualificada na
[transição](../docs/decisions/skills-agents-discovery.md). Correção de localização registrada na r3 de
[FLUXO-SDD-20261130](tasks/FLUXO-SDD-20261130.md). Coesão atual e evidência:
[spec do fluxo](specs/fluxo-sdd.md) e [task de coesão concluída](tasks/COESAO-SDD-20261201.md).

## Comandos

Do SDD: no [workflow](workflow.md). Do produto, em `application/`:

```bash
cargo test --workspace --locked --offline
cargo clippy --workspace --all-targets --locked --offline -- -D warnings
cargo run -p ox-app --bin ox
```

Verificação completa: [workflow](workflow.md#verificação-completa).
Automação Bash: [scripts/README.md](../scripts/README.md).

## Decisões pendentes

[docs/decisions/open-questions.md](../docs/decisions/open-questions.md) (RQ-03).
