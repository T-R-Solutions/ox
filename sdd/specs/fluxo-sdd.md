# Spec — fluxo do SDD

## O quê

Evolução do fluxo de trabalho do mantenedor e dos agentes. O contrato normativo permanece no
[workflow](../workflow.md); esta spec relaciona objetivos e evidência sem duplicar suas regras.

## Por quê

Remover a lacuna de seleção de rota, qualificar a descoberta de skills antes da mudança de fonte
e reduzir repetição na entrada operacional, conforme GOV-02, GOV-04 e GOV-10.

## Atores e cenários

| Cenário | Ator | Pré-condição | Ação | Resultado esperado |
|---|---|---|---|---|
| Escolher rota | Raiz | Pedido delimitado | Aplicar [triagem](../workflow.md#triagem) | Perfil determinável por alcance e risco |
| Mudar fonte de skills | Mantenedor e agentes | Descoberta CLI e IDE observável | Qualificar descoberta antes do corte | Fonte única com histórico preservado |
| Replicar governança | Mantenedor | Autoridades disponíveis | Usar [guia](../../docs/development/replicar-governanca.md) | Procedimento ligado às autoridades atuais |
| Avaliar uma entrega | Validador Codex | Pacote autorizado disponível | Examinar o pedido e executar seus métodos | Cobertura explícita, achados e estado de aceite |
| Retomar uma entrega parcial | Controlador do fluxo | Pendência observada | Encaminhar à análise e percorrer as etapas aplicáveis | Nova entrega submetida a outra rodada de validação |

Cenários rejeitados: descoberta presumida não autoriza corte; alteração de fonte não autoriza
reescrita de evidência histórica; simplificação de leitura não elimina gates.

## Requisitos

- REQ-01: tornar a seleção de rota e perfil determinável nos cenários conhecidos e materiais.
- REQ-02: qualificar descoberta da fonte candidata nos dois clientes antes da migração.
- REQ-03: preservar fonte única e compatibilidade histórica no corte qualificado.
- REQ-04: concentrar entrada comum e apontar às autoridades sem cópias extensas.
- REQ-05: distinguir entrada, autoridade e método; Consulta isenta e Local proporcional
  mantêm os gates aplicáveis; permissões e política Git vivem somente no SDD.
- REQ-06: selecionar as 31 skills por responsabilidade, admitir critérios qualitativos
  observáveis e distinguir bytes conferidos de recomposição de saída derivada.
- REQ-07: fechar com verificações delimitadas quando o alcance global puder violar POL-11,
  registrando cobertura, limites e pendências, sem dispensa silenciosa.
- REQ-08: avaliar a entrega em contexto Codex próprio, com insumos restritos e limites de acesso observados.
- REQ-09: verificar o atendimento ao pedido mediante inspeção e testes do validador, inclusive lacunas na lista de critérios.
- REQ-10: conduzir achados de validação de volta à análise e repetir o trabalho necessário até o aceite sustentado por evidência atual.

## Critérios de aceitação

- AC-01 → REQ-01: cenários de triagem determináveis | método: exemplos e regressão | esperado: perfil por cenário e escalada por risco novo.
- AC-02 → REQ-02: descoberta automática CLI e IDE | método: sessões novas com marcadores distintos | esperado: observação por cliente antes do corte.
- AC-03 → REQ-03: fonte candidata única com histórico preservado | método: inventário e regressão | esperado: catálogo bijetivo e registros anteriores legíveis sem reescrita.
- AC-04 → REQ-04: leitura comum e guia canônicos | método: ordem, links e anti duplicação | esperado: detalhes alcançáveis e checks com exit 0.

- AC-05 → REQ-05: autoridade, rotas e política Git coerentes | método: inspeção das autoridades e cenários fictícios | esperado: precedência normativa explícita e gates aplicáveis por rota.
- AC-06 → REQ-06: método proporcional e evidência explícita | método: confrontar catálogo/frontmatters e regressões focadas | esperado: 31 skills alinhadas, oráculo qualitativo e limite de derivação declarado.
- AC-07 → REQ-07: fechamento seguro | método: inspeção de alcance e regressões selecionadas | esperado: caminho focado com task nomeada, escopo e lacunas registrados.
- AC-08 → REQ-08: validação Codex por rodada com pacote restrito | método: qualificar sessão nova e conferir contexto recebido | esperado: histórico e identidades operacionais da execução ausentes, com limites declarados.
- AC-09 → REQ-09: cobertura do pedido verificada pelo validador | método: casos de requisito omitido e entrega corrigida com testes próprios | esperado: omissão recusa aceite e atendimento aos requisitos enumerados permite aprovação.
- AC-10 → REQ-10: pendência percorre novamente o fluxo | método: observar rejeição, análise, planejamento aplicável, execução, testes e validação, incluindo impedimento externo | esperado: aceite exige evidência atual e impedimento conserva condição de retomada.

## Estado atual

| AC | Estado | Decidido por (task) | Data |
|---|---|---|---|
| AC-01 | UNVERIFIED | [FLUXO-SDD-20261130, r4](../tasks/FLUXO-SDD-20261130.md) | 2026-12-04 |
| AC-02 | APPROVED | [FLUXO-SDD-20261130, r2](../tasks/FLUXO-SDD-20261130.md) | 2026-11-30 |
| AC-03 | UNVERIFIED | [FLUXO-SDD-20261130, r4](../tasks/FLUXO-SDD-20261130.md) | 2026-12-04 |
| AC-04 | UNVERIFIED | [FLUXO-SDD-20261130, r4](../tasks/FLUXO-SDD-20261130.md) | 2026-12-04 |
| AC-05 | APPROVED | [COESAO-SDD-20261201](../tasks/COESAO-SDD-20261201.md) | 2026-12-01 |
| AC-06 | APPROVED | [COESAO-SDD-20261201](../tasks/COESAO-SDD-20261201.md) | 2026-12-01 |
| AC-07 | APPROVED | [COESAO-SDD-20261201](../tasks/COESAO-SDD-20261201.md) | 2026-12-01 |
| AC-08 | APPROVED | [VALIDACAO-CODEX-20261203](../tasks/VALIDACAO-CODEX-20261203.md) | 2026-12-03 |
| AC-09 | APPROVED | [VALIDACAO-CODEX-20261203](../tasks/VALIDACAO-CODEX-20261203.md) | 2026-12-03 |
| AC-10 | APPROVED | [VALIDACAO-CODEX-20261203](../tasks/VALIDACAO-CODEX-20261203.md) | 2026-12-03 |

## Limites e questões abertas

- A r4 de FLUXO-SDD retomou AC-01/03/04 por mudança dos inputs, preservando os
  pareceres e hashes anteriores. AC-02 conserva a observação de descoberta;
  AC-05–10 desta spec pertencem a observações posteriores de outras tasks e não
  foram invalidados por essa retomada. A conferência canônica de FLUXO permanece
  limitada pela origem ainda não qualificada de sete inputs efetivos.
- A [alteração da validação](../tasks/VALIDACAO-CODEX-20261203.md) qualifica o protocolo no
  [workflow](../workflow.md#papel-verificador). A qualificação cobriu a CLI, os dois cenários de lançamento, os casos fictícios de
  entrega e a retomada da própria task. A separação é por instruções e preparação do contexto.
- Fonte física corrigida para `.codex/skills` na r3 de FLUXO-SDD-20261130 por pedido expresso.
  A r2 havia migrado para `.agents/skills` após descoberta dos dois caminhos em CLI/IDE;
  essa observação histórica permanece preservada. Reconciliação de 31 skills e 186 arquivos
  e aceite da correção são registrados na r3, sem remapear evidência anterior.
- A separação por instruções é definida no [ADR vigente](../decisions/coesao-governanca-separacao-instrucoes.md)
  e na [spec de auditoria](auditoria-independente.md); esta capacidade cobre seus gates de execução.
- Os novos requisitos foram observados documentalmente na COESAO-SDD-20261201,
  com [parecer independente](../tasks/COESAO-SDD-20261201/parecer-verificador.md).
  Estados e resultados históricos anteriores permanecem preservados.
- Triagem e reorganização documental implementadas; gates integrais na cópia artificial acusam
  links históricos ausentes e não qualificam o checkout original.
