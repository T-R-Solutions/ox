# Ox — estado do projeto

Estado atual apenas. Autorizações anteriores não renovam permissões; o pedido vigente
e a política do [workflow](workflow.md#operações-git-e-permissões) delimitam a execução.

## Identidade e fase

- Produto: Ox — aplicativo desktop agent-first, local-first e extensível.
- Fase: `implementation-foundation`. Estado do aplicativo: `bootstrap-implemented`.

## Escopo autorizado vigente

| Data | Task | Escopo | Exclusões |
|---|---|---|---|
| 2026-12-12 | [REDESIGN-CANVAS-20261212](tasks/REDESIGN-CANVAS-20261212.md) | Chrome da bancada, S01, S02, S12 e S13/S14 fiéis ao canvas v3, papéis de cor e ícones gerados do canvas, modo de demonstração rotulado e ensaio nativo | Conteúdo vedado pela POL-11, dados fictícios fora da demonstração, dependências novas, verificação completa, remedição F0/Q08, stage/commit e publicação |
| 2026-12-12 | [REDESIGN-DESKTOP-20261212](tasks/REDESIGN-DESKTOP-20261212.md) | Composição desktop de S01, S12 e S13/S14 com dados reais, ícones SVG próprios, gráficos nativos, formato 2 dos recentes e ensaio nativo | Conteúdo vedado pela POL-11, dados fictícios, dependências novas, verificação completa, remedição F0, stage/commit e publicação |
| 2026-12-10 | [SDD-PROPORCIONAL-20261210](tasks/SDD-PROPORCIONAL-20261210.md) | Refatoração de AGENTS.md, `sdd/` e `scripts/` pela proposta de SDD proporcional, com encerramento da VARREDURA e migração de evidência após inventário | Conteúdo vedado pela POL-11, stage/commit, publicação, downloads, verificação completa e reescrita de histórico |
| 2026-12-04 | [VARREDURA-20261204](tasks/VARREDURA-20261204.md) | Correções locais da automação, scripts históricos operacionais, preservação dos originais, retomada de evidências e checks focados | Conteúdo vedado pela POL-11, bruto de history, novos downloads, stage/commit, publicação e verificação completa |
| 2026-12-03 | [VALIDACAO-CODEX-20261203](tasks/VALIDACAO-CODEX-20261203.md) | Contexto de validação Codex, cobertura do pedido, devolução à análise e qualificação focada | Conteúdo vedado pela POL-11, alteração do produto, publicação, stage/commit, downloads e verificação completa |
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

- `f0-gate`: o fechamento histórico no envelope adotado está preservado; a revisão
  r7 do F0 retoma os 22 critérios como UNVERIFIED porque os scripts de verificação
  foram corrigidos, com os originais conservados byte a byte. Isso exige nova
  observação dos inputs atuais e não declara regressão funcional do aplicativo.
  O D14 está integrado no build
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
  AC-11–13 APPROVED. Os tooltips da barra lateral aparecem no modo retraído e
  os destinos mantêm posição e rolagem ao alternar. Verificação em tema Claro,
  a 100%, via Xwayland. [Navegação lateral](tasks/NAVEGACAO-LATERAL-20261208.md)
  AC-14–16 APPROVED na r2. A largura é animada em 115 ms com curva senoidal e
  reversão a partir da posição visível. Exibir permite movimento reduzido na
  sessão. A revisão nativa cobriu tema Claro a 100% via Xwayland.
  [Animação lateral](tasks/ANIMACAO-LATERAL-20261208.md#revisão-r2--2026-12-08)
  AC-17–21 APPROVED. S01, S12 e S13/S14 seguem a composição desktop com dados reais,
  marcas de linguagem próprias, gráficos estáticos e recentes no formato 2 (data e
  fixação). Revisão nativa em três temas e duas larguras a 100% via Xwayland. Task
  incompleta só pela lacuna de evidência de POL-05 e pela auditoria independente.
  [Redesign desktop](tasks/REDESIGN-DESKTOP-20261212.md)
- `bootstrap` AC-02 e `local-task-ui` AC-05 APPROVED; os demais ACs de produto INCONCLUSIVE
  ou UNVERIFIED.
- Agentes reais, grafo e persistência de tarefas: não implementados.

## Fluxo de trabalho

Fonte de skills: `.codex/skills`, com descoberta CLI/IDE qualificada na
[transição](../docs/decisions/skills-agents-discovery.md). Correção de localização registrada na r3 de
[FLUXO-SDD-20261130](tasks/FLUXO-SDD-20261130.md). Coesão atual e evidência:
[spec do fluxo](specs/fluxo-sdd.md) e [task de coesão concluída](tasks/COESAO-SDD-20261201.md).

Validação Codex e retorno à análise em qualificação na
[VALIDACAO-CODEX-20261203](tasks/VALIDACAO-CODEX-20261203.md), com três critérios próprios
na spec do fluxo. A segunda validação Codex aprovou os três critérios após observar o
lançamento nas duas rotas, os casos fictícios e o retorno à análise. A auditoria
independente posterior segue pendente.

A [correção da varredura](tasks/VARREDURA-20261204.md) foi encerrada como incompleta na
r25 (2026-12-10), por convergência: AC-03 rejeitado pelas 445 ocorrências Bandit sem
disposição, AC-01/04/10 inconclusivos e os demais sem observação atual, com aprovações
anteriores preservadas. A retomada exige decisão expressa do usuário e task nova.
Esse relato é o do encerramento. As 445 foram tratadas depois, na
[SDD-PROPORCIONAL-20261210](tasks/SDD-PROPORCIONAL-20261210.md): 2 corrigidas no código e 443
mantidas na baseline por decisão do mantenedor em 2026-12-16 (r28, r30 e r31), junto com 52
posteriores, num total de 495. O AC-03 da varredura não foi reavaliado.

O [SDD proporcional](decisions/sdd-proporcional.md) está implementado na
[SDD-PROPORCIONAL-20261210](tasks/SDD-PROPORCIONAL-20261210.md).

**Ativação: registrada** em 2026-12-16 por decisão do mantenedor, que aceitou a task com a
auditoria externa r3 REPROVADA e as pendências listadas na r32 do registro. Encerra a
transição da GOV-11. O estado da task fica no registro.

### Moratória do processo

Estado: em vigor desde o aceite do pacote, em 2026-12-16, com revisão inicial em 2027-01-31
([ADR](decisions/sdd-proporcional.md), item 7). Linha de base das medições:
`sdd/tasks/SDD-PROPORCIONAL-20261210/baseline.json`.

### Atritos do processo

Lista única de atritos observados durante a moratória, uma linha por ocorrência
(data, rota, atrito, impacto); não abre task de governança por ocorrência.

- 2026-12-12, Completa: a base não commitada preexistente não foi copiada ao abrir a task;
  o verificador não pôde atestar POL-05 sobre arquivos já modificados → aceite integral
  impedido sem defeito observado.

## Comandos

Do SDD: no [workflow](workflow.md). Do produto, em `application/`:

```bash
cargo test --workspace --locked --offline
cargo clippy --workspace --all-targets --locked --offline -- -D warnings
cargo run -p ox-app --bin ox
```

Perfis Rápido e Padrão e verificação completa: [workflow](workflow.md#verificação).
Automação Bash: [scripts/README.md](../scripts/README.md).

## Decisões pendentes

[docs/decisions/open-questions.md](../docs/decisions/open-questions.md) (RQ-03).
