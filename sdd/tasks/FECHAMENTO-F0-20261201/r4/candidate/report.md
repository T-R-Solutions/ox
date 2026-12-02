# Implementação r4 — D e D2

D corrigiu geometria afim e preparação da máscara em cópia descartável. D2 acrescentou invalidação de grupos/cache de texto quando somente transformação ou clip mudam. Nenhuma versão foi promovida ao produto. T24 exige continuação pelo implementador de esforço extra alto, pois o diagnóstico nativo D não atende ao orçamento; D2 não é candidato GUI congelado.

## Origem e bindings

- `location.json` e `source-copy.json`: D em `/tmp/ox-f0-r4-candidate-D`, fontes da aplicação e iced_winit copiadas pela lista nominal B. Hashes antes/cópia/depois conferidos; sem cópia de target/cache/Git.
- Renderer reconstruído do archive 0.14.0 `fe0acf8b75a3bc914aff5f2329fdffc1b36eeaea29dda0e4bd232f1c62e9cc3d`; LICENSE qualificada da r3 copiada literalmente. `../dependencies/notice-binding.json` registra atribuição. Patch próprio derivado do contrato geométrico; nenhum transplante de 0.14.1.
- `pre-build-inputs.json`, `post-build-bindings.json`, `D-artifact.json`: fontes, perfil, lock, app, fixtures, teste nativo com `OX_F0_BINARY` e coletor legado conferidos. Bytes pre/pós build iguais. D frozen preservado em `/tmp/ox-f0-r4-candidate-D/frozen`.
- D teve oito membros do archive alterados: três módulos editados e cinco mudanças somente de rustfmt, inclusive compositor. Não houve mudança lógica de damage::group, regiões ou ordem. D2 restaura os cinco módulos a bytes pristine.
- `D2-location.json`, `D2-source-inputs.json` e `handoff.json`: cópia nominal D2, estado pós-regressões e lista exata para sucessor D3. Nenhuma mudança em D/D2 depois desse handoff. D2 não tem binário GUI frozen.

## Mudanças

`lib.rs` compõe escala antes da transformação do grupo, aplica clip de texto de grupo e inicia o estado da máscara a cada draw. `layer.rs` conserva bounds de primitivos em coordenadas locais, transforma uma vez tanto no desenho quanto no dano e, em D2, invalida a união das listas de bounds efetivos antigos/novos para metadata de texto alterada. `engine.rs` respeita o clip local de Cached text e centraliza toda mutação da máscara, inclusive Paragraph/Editor/Cached/Raw. O estado frame-local reutiliza bounds idênticos e limpa somente o suporte conservador anterior antes de chamar o mesmo fill_path. O início de draw limpa qualquer resíduo do chamador; estado não sobrevive a resize/reuso de frame.

## Verificação executada

Todos os Cargo usaram toolchain pinado 1.99.1, `--locked --offline`, CARGO_HOME qualificado e target anterior compartilhado, serialmente. Perfil dev e tiny-skia opt-level=3 foram mantidos. Sem downloads.

| Registro | Exit | Observação |
|---|---|---|
| `offscreen-initial.json` | 101 | Erro de visibilidade do helper original de máscara no teste; corrigido sem afetar runtime |
| `offscreen-second.json` | 0 | D: três testes; afim/cache/texto e grouped/full exatos nas quatro escalas |
| `offscreen-expanded.json` | 0 | D: cinco testes; Group/Cached com transform alterada e sequência texto→restauração→quad |
| `build.json`, `native-compile.json` | 0 | D: bins e teste nativo congelados com hashes |
| `D2-metadata-negative.json` | 101 | D layer: dezesseis casos de metadata texto sem dano e com 432–3872 pixels divergentes |
| `D2-metadata-corrected.json` | 0 | D2: seis testes; todos os dezesseis casos corrigidos sem divergência |
| `D2-metadata.json` | 0 | 213 pacotes; grafo ativo e licenças iguais a B |
| `D2-check.json`, `D2-clippy.json`, `D2-test.json` | 0 | Workspace all-targets check/clippy e testes offline |
| `D2-fmt.json` | 1 | Instrumentação B de OX_F0_WIDTH/HEIGHT em linha única em ox-ui/src/desktop.rs:1480; formatar no sucessor, sem mudar lógica |

Comparações medem buffer RGBA inteiro, sem tolerância. O corpus inclui escalas 100/125/150/200%, cache e texto contra geometria explícita, reconstrução incremental/full, Group/Cached com transform alterada, texto transform-only/clip-only, repetição de clips, grande→pequeno, disjuntos, negativos, fracionários, vazios, bordas, resize e resíduo externo. `../equivalence/summary.json` liga os logs e fontes. Os controles negativos r3 permanecem preservados.

O microteste de 600 ajustes de máscara 1800×1400 observou 15,619830 ms no original e 0,998612 ms em D2 no run corrigido. Isso mede preparação de máscara, não resposta GUI. Os diagnósticos nativos D fornecidos pela raiz ainda falham; não se recomenda aptidão com base nesse microteste.

## Continuação e limites

T24: diagnóstico informado pela raiz atribuiu 119,794 ms/544 chamadas a draw_quad e mostrou células X11 críticas fora do orçamento após D. Eliminar redundância de raster requer prova adicional para overlaps, ordem, fast path mask None, sombra sem máscara e transparência; a dificuldade foi devolvida ao orquestrador para escala de esforço somente desse item. Sucessor D3 e `r4/optimization/` têm outro dono. Nenhuma edição deles foi feita aqui.

T25/T26: jornadas e matriz de doze células pertencem à raiz; resultados locais não aprovam foco/Shift+Tab nem orçamento. O relatório de backend/histórico é análise de impacto de fonte/grafo e fixtures, sem alegação de novo benchmark. O parecer independente e os estados AC pertencem ao verificador/escritor.

## Skills lidas

`rust`, `software-design`, `performance-engineering`, `software-testing` e `command-monitor`. Referências lidas: `software-design/references/algorithm-decisions.md`, `performance-engineering/references/measurement-and-diagnosis.md`, `performance-engineering/references/changes-and-comparisons.md`, `software-testing/references/visual-regression.md`. Contribuição: contratos locais/ownership, estado único da máscara, microteste causal limitado e oráculos explícitos com negativos preservados. Command-monitor aplicado pelo fallback nativo para workspace-write; nenhum monitor de Full access utilizado.
