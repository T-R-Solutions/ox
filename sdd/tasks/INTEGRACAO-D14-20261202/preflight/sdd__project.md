# Ox — estado do projeto

Estado atual apenas. Autorizações anteriores não renovam permissões; o pedido vigente
e a política do [workflow](workflow.md#operações-git-e-permissões) delimitam a execução.

## Identidade e fase

- Produto: Ox — aplicativo desktop agent-first, local-first e extensível.
- Fase: `implementation-foundation`. Estado do aplicativo: `bootstrap-implemented`.

## Escopo autorizado vigente

| Data | Task | Escopo | Exclusões |
|---|---|---|---|
| 2026-12-01 | [FECHAMENTO-F0-20261201](tasks/FECHAMENTO-F0-20261201.md) | Revalidação da fundação no envelope F0 e correção experimental de raster e latência usando a fonte já adquirida de `iced_tiny_skia 0.14.0` | Conteúdo vedado pela POL-11, ampliação do envelope, promoção ao produto, stage/commit, novos downloads e verificação completa |
| 2026-12-01 | [PREFLIGHT-PERSISTENCIA-20261201](tasks/PREFLIGHT-PERSISTENCIA-20261201.md) | Revisão offline dos pré-requisitos da comparação SQLite e snapshots versionados | Ensaios dependem do F0 e da revisão prévia, D5/D6 dependem de decisões próprias |

Pedidos novos definem seu próprio escopo; o pedido original é o limite de permissão.
As autorizações de AUDITORIA-KIT-20261124 e MIGRACAO-AUDITOR-20260822 são históricas,
substituídas para este trabalho; não autorizam manutenção, acesso ao kit ou reinstalação
do lançador.

## Auditoria independente

Desde 2026-11-30, o Codex atua no checkout canônico sem lançador isolado. A separação
por instruções está adotada no [ADR de coesão](decisions/coesao-governanca-separacao-instrucoes.md).
Custódia e vedação: [regra constitucional](constitution.md#integridade-evidência-e-autorização).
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

- `f0-gate`: aberto. Controles da fundação e jornadas em Wayland e X11 via Xwayland
  foram revalidados em sessões descartáveis. A matriz original teve 6/6 células Wayland
  e 4/6 X11 dentro dos limites. Em cópia diagnóstica, redesenhar uma região que cobre
  os danos agrupados atendeu aos limites nas duas células X11 que falharam. A r2
  verificou a identidade do pacote `iced_tiny_skia 0.14.1` e revisou os advisories
  transitivos dos 213 pacotes do grafo Linux de referência. O aviso de pacote sem
  manutenção de `ttf-parser 0.25.1` continua coberto pela exceção vigente do F0.
  Q10 segue inconclusivo pelo notice do renderizador canônico. A r3 verificou
  a origem e o notice da `0.14.0`. A r4 corrigiu, em cópia descartável,
  o recorte afim, o dano quando mudam metadados de texto e a diferença de
  pixels no retorno de foco X11. Testes de renderização e jornadas X11 e
  Wayland passaram. Na matriz, o candidato passou em 11 das 12 células
  (5/6 X11 e 6/6 Wayland). X11 a 200% e 900×700 atingiu 135,396 ms de
  resposta contra 120 ms, com 101,196 ms de frame. Na r5, o candidato
  experimental D14 executa preenchimentos opacos elegíveis sobre a interseção
  exata do retângulo e da máscara validada. A matriz passou nas 12 células.
  A resposta máxima da célula crítica caiu para 102,327 ms e o frame máximo
  para 69,313 ms. O corpus de raster e as jornadas passaram, com zero pixels
  diferentes no retorno de foco X11. A eventual integração depende de decisão
  própria. Q08 e Q10 seguem pendentes no produto canônico.
  [Task F0](tasks/FECHAMENTO-F0-20261201.md#revisão-r5--2026-12-01)
- `local-persistence`: AC-01–07 UNVERIFIED. A [preparação da comparação](tasks/PREFLIGHT-PERSISTENCIA-20261201.md)
  recompôs 83 payloads, mapeou 54 variantes, resolveu 159 dependências Linux,
  passou no Cargo check offline e verificou seis casos neutros e o limite de admissão.
  Plano aprovado. Congelamento e prontidão pré-ensaio INCONCLUSIVE por ausência do
  notice aplicável à revisão exata de `iced_tiny_skia 0.14.1`. Ensaios aguardam
  revisão desse insumo e fechamento do F0. D5/D6 permanecem pendentes.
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
