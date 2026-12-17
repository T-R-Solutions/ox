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

A [correção da varredura](tasks/VARREDURA-20261204.md) permanece incompleta.
A execução publicada em 6 de dezembro, `ox-run-qCD9L5Gl`, registrou 24 checks
legados, agregado 1 e falhas em `ox`, `governance-tests` e `bandit`. Os outros
checks passaram ou foram registrados naquela execução, com `history` observado
somente pelo agregado público.

Os 107 links reportados foram corrigidos, preservando os 31 documentos históricos.
A projeção de 291 bytes foi recuperada exatamente pela receita preservada. O
diagnóstico de rejeição de symlink também foi corrigido. O parecer independente r17
aprovou os subgates do teste, diagnóstico e candidato B404; a promoção restrita
ocorreu na r18. A coleta nominal atual conserva 445 ocorrências Bandit: 329 médias
e 116 baixas, sem disposição coletiva dos temporários ou subprocessos restantes.

As duas exceções Gitleaks foram aplicadas somente aos campos comprovados como
digests, após julgamento dos bytes integrais. A correção do ambiente do harness
também foi aplicada com seu pin específico. A coleta r21 terminou sem drift:
Ruff, Gitleaks, Opengrep e YARA passaram; Bandit conserva os445achados.

A validação independente da entrega aplicada confirmou as identidades atuais,
os controles Gitleaks, os107links e o comportamento do ambiente. AC-11/13/14
foram aprovados nos seus limites; AC-03 foi rejeitado pelos achados Bandit
remanescentes. AC-01/04/10 seguem inconclusivos e os demais não verificados.
O pedido está incompleto, com aprovações históricas preservadas sem renovação.

A revisão r22 trata oito detecções introduzidas pela representação do inventário
retido. Os mesmos4361pares agora têm campos separados e recompõem exatamente
o bruto original, sem nova exceção. A conferência nativa posterior passou nos
115artefatos/documentos positivos. A prova independente confirmou os bytes e
o resultado nativo, mas identificou limites no helper e no procedimento. O
sucessor r23 exige pins externos e validação estrita inclusive em Python -O;
passou pelos controles e foi aprovado por nova observação independente, com
procedimento conforme. Essa aprovação estreita não resolve os445achados nem
as condições restantes de cobertura integral.

A pesquisa documental permitida não forneceu diagnóstico atual suficiente dos
quatro itens protegidos de governança. Os 53 roots históricos nominados continuam
ausentes. A verificação completa estabilizada, a cobertura integral e as demais
condições materiais seguem exigidas. Cada pendência reparável retorna à análise,
ao planejamento, à execução, aos testes e a nova validação antes do fechamento.

A r24 retoma as três falhas de `ox-run-eVMVOoQr`. O ajuste de ambiente do teste Gitleaks foi aprovado em nova observação, promovido com seu único pin e passou nos sete métodos nativos focados, além de Ruff e contratos mockados. A mensagem de governança também foi aprovada e aplicada; cinco verificações e dez casos de streams passaram sobre o canônico. As preimagens foram preservadas. Esses reparos não estabelecem a causa do run perdido.

A observação Bandit aprovou contextualmente 13 B108 em 12 fontes, mas rejeitou o controle de fonte ausente. O sucessor exige presença somente da coorte explicitamente obrigatória, conservando os outros pins opcionais. Schema, catálogo, guard e fixture permanecem candidatos; nenhuma baseline foi promovida. O conjunto de artefatos r24 também recebeu pendências: retenção de recording e tipo exato do nome de observação estão no ciclo de correção e nova validação, com versões anteriores preservadas. Classes sem prova continuam abertas.

O run original não foi encontrado nos locais nominalmente pesquisados. O Gitleaks local usado nos testes está disponível neste checkout, sem prova no ambiente original; filtrar ambiente não resolve executável ausente. As 53 raízes históricas nominadas continuam ausentes; o cruzamento por coordenada liga 246 B108 atuais a esse inventário, sem classificação de risco. Diagnósticos qualificados, cobertura integral, recibo completo estabilizado e auditoria posterior continuam necessários. A task permanece incompleta.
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

Verificação completa: [workflow](workflow.md#verificação-completa).
Automação Bash: [scripts/README.md](../scripts/README.md).

## Decisões pendentes

[docs/decisions/open-questions.md](../docs/decisions/open-questions.md) (RQ-03).
