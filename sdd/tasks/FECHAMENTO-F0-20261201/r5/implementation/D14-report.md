# T37 — entrega D14, preenchimento opaco com máscara integralmente comprovada

D14 está compilado e congelado, com os 19 testes renderer e checks focados concluídos. A raiz informou resposta máxima de 99,350330 ms e frame máximo de 66,389477 ms na sonda crítica; são observações nativas da raiz, posteriormente confirmadas pelo verificador. Essa sonda não substitui a matriz de doze células nem aprova isoladamente os ACs. D12P (perfil isolado) e D13 (AA ligado/desligado) continuam como negativos preservados de orçamento.

## Alteração final e controles

A cópia nominal é `/tmp/ox-f0-r5-candidate-D14`, criada desde os 389 inputs D13. Há dois deltas: runtime em `iced_tiny_skia-0.14.0/src/engine.rs` e corpus/oráculos cfg(test) em `src/f0_repaint.rs`; 387 inputs são byte-idênticos a D13. Desde D12, os três deltas são Cargo.toml, engine.rs e f0_repaint.rs; os outros 386 inputs conservam seus bytes. O perfil experimental dev acrescentado no D12P continua: tiny-skia opt3, iced_tiny_skia opt3, app opt0, Rust 1.99.1. Não mudam lockfile, features, notices, fixtures, instrumentos, orçamento ou configuração canônica.

O caminho D13 de AA false permanece restrito a Color, raios de fill normalizados zero, máscara Some, escala uniforme positiva e translação finitas sem skew, bordas físicas inteiras e bordas do path efetivamente transformado também inteiras. D14 acrescenta somente o subconjunto opaco, alpha exatamente 1, com Paint validado, AA false e `force_hq_pipeline=false`.

Para esse subconjunto, exige-se `clip_state.bounds == Some(clip_bounds)` e identidade de buffer/endereço e dimensões registrada na geração da máscara pelo Engine. Isso sozinho não basta: `binary_rect_support` apenas sonda bordas. D14 verifica todos os bytes imediatamente antes do uso — interior do suporte 255 e exterior 0 — e rejeita cobertura parcial, buraco interior, pixel extra exterior, máscara alheia, mudança de dimensões ou estado reiniciado. Não há cache da validação nem redesenho de ownership.

Com essa prova, intersecta-se o retângulo do path efetivamente transformado com o suporte exato e constrói-se um path retangular físico. O mesmo `fill_path_clipped_omitting` recebe o mesmo Paint, regra e omissões futuras, transformação identidade, máscara None e output_clip None. O tiny-skia já converte SourceOver opaco sem máscara em Source/memset; sua implementação não foi alterada. Borda, sombra, validação, descarte e todo fallback conservam os caminhos D13. O fallback de pintura também permanece para interseção vazia ou prova insuficiente. Não há união de draw calls, fill_rect, código por backend ou nova dependência.

## Cor, fases e oráculos

O caminho real usa Paint default LP. Na fonte tiny-skia já adquirida, a cor uniforme LP e `to_color_u8` do memset usam a mesma conversão `(channel * 255 + 0.5)`. MaskU8 com valor 255 conserva os canais quantizados via div255, e SourceOver com alpha 255 elimina a contribuição do destino. Por isso, o caminho novo não depende da origem do lote para a conversão de uma cor opaca constante. Essa atribuição é limitada ao Paint LP real, não à API de pintura em geral.

O corpus conservou 390 casos negativos contrafactuais em que forçar HQ e remover a máscara altera o arredondamento de RGB junto a meios tons. O código rejeita HQ explicitamente no caller e no helper; o controle de fallback HQ mantém path e máscara originais e coincide com a referência. Não se restringiram cores para ocultar esses negativos.

Os quatro testes D14 adicionados aos quinze anteriores exercitaram:

- Prova de máscara: geração válida aceita; mesma geometria/bytes em outro buffer, bounds diferentes, buracos, bytes 137/254, pixel exterior, reset e resize rejeitados.
- 2.560 configurações de fases/larguras/cores/omissões, das quais 1.120 têm interseção vazia e retornam fallback; mais 2.295 limiares RGB em três canais, abaixo/no/acima do meio tom, e dois casos de tiling 8192/8208. Os 3.735 casos não vazios e os dois tiled comparam o raster da composição opaca.
- Todos os bytes intermediários foram comparados. Sem omissões, e no fallback de 33 exclusões, o buffer inteiro já é igual. Com omissões houve 167.484 pixels intermediários diferentes, todos dentro da união EXATA dos clears futuros, rasterizada com os paths/modo não-AA originais. Fora dessa união os bytes coincidem; depois dos clears o buffer inteiro coincide. Um pixel deliberadamente corrompido fora da união é rejeitado pelo oráculo. Isso preserva a permissão intermediária do D12, sem nova tolerância raster.
- Quarenta casos de quad completo em quatro escalas: quatro execuções do caminho opaco e 36 fallbacks, todos iguais ao corpo literal D13. Os oito casos com máscaras geradas válidas também coincidem com D2. Borda/sombra permanecem ativas nesse controle. O corpus D13 anterior continua verificando seus 144 casos contra D2.

## Negativo adversarial preservado e ajuste explícito do oráculo

O primeiro corpus compilável reprovou ao comparar com D2 uma máscara modificada externamente (`mask[0]=255` fora do suporte), scale 1 e alpha 0,37. Esse alfa não entra no novo caminho opaco. A execução parou antes de build/freeze; fontes, manifesto e log foram arquivados em `D14-raster-negative-*`, `D14-negative-initial.json` e `D14-opaque-final.log/json`.

A prova separada `D14-inherited-proof.log/json` copiou literalmente o corpo D13 para um método cfg(test), mudando só a assinatura, com vínculo em `D14-D13-oracle.json`. Ela demonstrou exatamente um pixel diferente entre D2 e D13 no exterior e igualdade integral D14==D13, com zero execuções do ramo opaco. O output_clip herdado D13 assume a máscara produzida pelo renderer e não cobre essa mutação adversarial. A coordenação e a raiz autorizaram, após essa prova, exigir D14 fallback==D13 literal para máscaras arbitrárias e manter D2 para as máscaras geradas válidas. O código de runtime não mudou para alterar o resultado. O teste final conserva também oito casos adversariais D2/D13 diferentes e a prova negativa de um pixel, em vez de suprimir o achado.

O marcador do quad contém `original_D2_rgba_equal=true` para os casos gerados válidos; o mesmo marcador registra `inherited_D2_adversarial_different_cases=8`. Não significa igualdade D2 nos casos adversariais. Nenhuma fonte ou frozen D13 foi modificada. A premissa e a revisão do oráculo foram examinadas pelo verificador independente.

Antes desse negativo, uma primeira compilação do corpus falhou por lifetime elidido no parâmetro Paint. A assinatura foi corrigida para `Paint<'_>`; o erro inicial e seus inputs estão preservados. Não houve supressão de lint.

## Build, checks e limites de ambiente

Build dos bins, compilação native-desktop e compilação renderer-test locked/offline tiveram exit 0. O freeze segue a sequência D12 build→native→renderer→copy/hash. `D14-native-profile-effective.json` identifica renderer normal opt3, app opt0 e renderer-test opt3, com debug assertions/overflow checks ativos. App SHA-256: `9897fc4adba2fe36d5eb12518618b213c26557db65e8455d311bdaa40b00677c`. `D14-artifact.json` usa os wrappers/coletor baseline e não requer env adicional de diagnóstico.

O replay do frozen executou 19 testes, exit 0, incluindo os negativos esperados acima. Os vinte buffers exportados coincidiram byte a byte com D12 e os controles D2 pertinentes; os dezesseis casos de metadados tiveram zero divergência. Os oráculos anteriores de máscaras, AA, alfa, fases, omissões futuras e capacidade 32/33 também passaram. A saída bruta e o vínculo ao binário estão em `D14-renderer-replay.log/json`.

Fmt workspace, check workspace/all-targets, Clippy workspace/all-targets com `-D warnings` e metadata locked/offline tiveram exit 0. O teste workspace encontrou três condições registradas antes do sucesso:

1. Compilação interrompida com EDQUOT 122 ao escrever cache incremental. Não executou os testes afetados.
2. Repetição autorizada com `CARGO_INCREMENTAL=0` também interrompida com EDQUOT ao escrever invoked.timestamp. O sandbox chegou a falhar antes de um comando de diagnóstico, ao criar montagem sintética em /tmp. Não houve limpeza de caches.
3. A raiz moveu integralmente o target mutável de 2,9 GiB para `application/target/ox-f0-r5-relocated-build`, preservando seu conteúdo e criando symlink no caminho original. Com TMPDIR longo nesse diretório, a compilação funcionou, mas cinco testes de Host falharam com Io(InvalidInput) no bind dos sockets Unix. O caminho construído por host.rs:71/89 ficou longo; essa configuração de teste não foi mantida.

O comando final `cargo test --workspace --locked --offline`, com `CARGO_INCREMENTAL=0`, `TMPDIR=/tmp` e o target já realocado, passou com exit 0 em 11,89 s. `D14-test-relocated-short-temp.log/json` preserva comando, ambiente e resultado. As falhas anteriores continuam nos logs e não são resultados positivos. Os overrides foram usados somente para a verificação, sem alterar o perfil/fonte/binário congelado de aceite. Não se corrigiu o Host nem se alegou suporte ao TMPDIR longo nesta task. Jornadas GUI ignoradas no teste workspace e retorno de foco pertencem à raiz.

## Reprodução, impacto e entrega

Os 389 inputs finais e os controles D12/D12P/D13 foram conferidos em `D14-final-bindings.json`. `D14-source-deltas.json` vincula dois patches finais D13→D14 e três consolidados D12→D14, incluindo Cargo.toml. As primeiras versões dos diffs foram detectadas como obsoletas pelo replay independente e substituídas a partir das fontes reais antes da entrega; o negativo independente foi preservado. O replay independente dos cinco diffs finais teve exit 0. Nenhuma fonte/frozen foi alterada nesse reparo de entrega.

`D14-final-engine.rs`, `D14-final-f0_repaint.rs` e `rebuild_d14.py` permitem reconstruir os 389 inputs relativos finais em nova raiz. `D14-rebuild.json` também liga os cinco patches pristine D12, testes/configuração e proveniência/notice herdados a essa composição final. Isso entrega reprodução de fontes/configuração/comandos, sem afirmar um rebuild independente byte-idêntico do executável.

O grafo atual recomposto de metadata conserva 213 pacotes Linux, versões, features, arestas/tipos/targets e licenças de D12/D12P/D13; caminhos nominais são atribuídos separadamente. Os 129 inputs backend e os seis helpers congelados são iguais a D13. O corpus backend/history anterior é retido dentro de seus limites; não há nova medição desse corpus nem revisão online de advisories.

O implementador escreveu somente implementation/ e as novas cópias nominais/targets autorizados. A raiz executou a realocação do cache e controla GUI, jornadas e matriz. Não houve Git, download, promoção, mudança canônica, persistência, operação GUI pelo implementador ou acesso/enumeração de material vedado. O custo conservador de full scan foi mantido. Não há Cargo ativo após a liberação de CPU para a matriz. Critérios e aceite permanecem com coordenação/verificador; o experimento não fecha F0 nem promove a configuração ao produto.
