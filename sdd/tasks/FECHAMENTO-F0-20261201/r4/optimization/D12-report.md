# T24 — entrega final D12

D12 preservou o raster nos oráculos exercitados e passou nas jornadas nativas informadas pela raiz. O orçamento X11 permanece aberto: o diagnóstico válido do frozen mediu resposta de 131,866483 ms, acima de 120 ms, e frame de 101,236672 ms, dentro de 125 ms. Wayland mediu 75,805542/49,156658 ms. A matriz completa é coordenada pela raiz; seus resultados não apagam o diagnóstico negativo nem autorizam inferir robustez. Nenhuma versão foi promovida ao produto.

O candidato final está em `/tmp/ox-f0-r4-candidate-D12`. Não houve escrita em fontes canônicas, D/D2 ou frozen anteriores. O trabalho desta delegação se limita às cópias nominais e a `r4/optimization/`. Não houve Git, download, verificação global, operação GUI pelo implementador ou acesso a material vedado pela POL-11.

## Composição final

A implementação conserva as seis regiões, sua ordem, os clears Source, os caminhos, a cobertura AA, as máscaras, a escolha None/Some e os shaders originais. A correção de transformação e metadados D2 permanece em lib/layer/engine. Sobre essa base:

1. O suporte de cada clear futuro é medido pelo mesmo Mask.fill_path sem AA. Não se reimplementa o arredondamento fixed-point. A sonda de bordas cai no caminho original quando o suporte é pequeno, vazio ou não demonstrado. Cento e trinta e três máscaras foram conferidas byte a byte.
2. Um fill de quad inteiro pode ser omitido somente quando seu alcance conservador, limitado pelo suporte real da máscara quando Some, está integralmente coberto por clears posteriores. None usa os bounds do caminho transformado com halo físico; não é recortado pelos bounds lógicos.
3. No tiny-skia 0.11.4 local, a API opt-in limita apenas a escrita depois de a cobertura já ter sido calculada. O scanner, ScreenIntRect de scan, EdgeBuilder, SuperBlitter e decisões de overflow/AA permanecem originais. Os três destinos de blitter preservam a pipeline original e o memset de cores opacas.
4. O suporte conservador da máscara corrente, somente em Some/SourceOver, limita trabalho invisível. Os limites são expandidos para blocos de 16 relativos à origem do run original. A poda futura usa alinhamento para dentro dos mesmos blocos. Isso conserva HQ8, LP16, a fase e o tail dos pixels sobreviventes.
5. Bandas Y e intervalos X substituem a varredura de cada bloco em cada linha. Há capacidade fixa de 32 exclusões e 66 limites Y, com try_push e fallback antes da primeira escrita. Para 33 exclusões não se poda por clears futuros. Os intervalos são ordenados/mesclados sem repetir blends.
6. Cor sólida com alfa exatamente zero omite apenas o fill após construir e validar Paint. Path, bordas e sombras continuam originais. Gradientes, NaN e alfa pequeno não entram nesse guard.

Não há snapshot de framebuffer, nova versão, feature ou pacote. O mesmo pacote tiny-skia 0.11.4 muda registry→path para aplicar o patch local; a licença e o notice foram preservados. O toolchain, Cargo locked/offline, perfil dev, tiny-skia opt-level=3 e instrumentos adotados não foram alterados.

## Evidência local e seus limites

O corpus final teve 13 testes, exit 0:

- Seis oráculos D2 de afim, cache, texto, metadados e máscaras, com quatro escalas.
- O caso AA fracionário que reprovou D7: 41 pixels diferentes no snapshot, zero no candidato final.
- Topologia real de seis regiões, nas quatro escalas e em ordem normal/reversa, mais full-primeiro/fracionário-último e sua reversão: RGBA inteiro igual. O guard de fill inteiro foi exercitado 44 vezes nessas cenas. A referência draw_grouped isola a poda futura, mas compartilha Engine corrente; por isso não é usada sozinha para aprovar a composição.
- O teste independente de pipeline compara fill_path padrão com a API composta, incluindo clip corrente e clears futuros no mesmo draw. Foram 7.680 casos: HQ/LP, AA on/off, None/Some, duas FillRules, quatro formas distribuídas pelas fases, opaco/memset, translúcido e gradiente, origens módulo 16 e larguras 1/7/8/9/15/16/17/31/32/33. Em 7.488 casos o buffer intermediário mudou, demonstrando poda efetiva; após os clears posteriores, todos os buffers inteiros coincidiram. Há fallback de tiling 8192×8.
- Quarenta e oito casos com o corpo integral D2 de draw_quad como referência independente verificaram alfa zero, zero negativo, alfa 0,0039, Some/None, borda e sombra nas quatro escalas.
- Os limites de 32 e 33 exclusões foram exercitados. O caso 33 também conserva o buffer antes do clear. Validação de cor NaN continua rejeitando o input antes do guard de poda.

Formatação, check, Clippy e testes workspace, build de bins, compilação de native-desktop e renderer-test tiveram exit 0. Cargo metadata final locked/offline também teve exit 0. Os JSONs e logs brutos preservam comandos, ambiente, duração e exits; os panics capturados do teste de validação são esperados, não falhas ocultadas.

O verificador independente informou replay dos 13 testes e metadata exit 0. A raiz informou jornadas X11 (três testes e foco 0 pixels/0 delta) e Wayland de teclado/tarefa/invalidação/reap exit 0. Os pareceres e observações nativas pertencem aos respectivos donos em verification/gui. Esses resultados não aprovam o orçamento que falhou.

## Negativos preservados

| Candidato | Observação que orientou a continuação |
|---|---|
| D/D2 | Máscara mais barata, mas X11 e Wayland ainda fora do orçamento; bug de metadados de texto corrigido em D2 com negativo próprio |
| D3 | Restrição geométrica de fill retangular passou no corpus, mas X11 178,052802/153,006884 ms falhou |
| D4 | Mudar o clip do scanner alterou pixels de curva a 125%; fonte e bruto externo identificados foram preservados |
| D5 | Clip de escrita após cobertura passou nos testes, mas X11 173,947055/144,298206 ms falhou |
| D6 | Skip transparente teve ganho micro, mas X11 188,289904/155,417148 ms falhou; micro não foi promovido a aceite |
| D7 | Snapshot/restauração fora da máscara de limpeza apagou 41 pixels AA que o original alterava; rejeitado antes de frozen |
| D8 | OR exato e disjunção passaram localmente, mas a jornada real acionou fallback: seus seis danos se sobrepõem |
| D9 | Diagnóstico revelou a topologia efetiva; nenhuma conclusão de orçamento usou o binário instrumentado |
| D10 | Poda de fills inteiros reduziu trabalho, mas X11 164,511439/135,259959 ms e resposta Wayland 120,219710 ms falharam |
| D11 | Poda por spans preservou pixels, mas o loop por linha/bloco regrediu Wayland para 186,770483/165,891941 ms; negativo mantido |
| D12 | Composição e bandas recuperaram Wayland, mas resposta X11 131,866483 ms ainda excede 120 ms |

Erros de compilação intermediários e a substituição incompleta do clip D4 no primeiro D5 também permanecem em seus logs; foram corrigidos e reexecutados, sem apagar saídas ou retirar amostras válidas.

## Reproduzir e revisar

`D12-rebuild.json` identifica archives, hashes, configurações, quatro módulos de teste, fonte, notice e fonte de font fixture. Os cinco diffs CONSOLIDADOS contra pristine são:

- D12-pristine-renderer-src_lib.rs.diff
- D12-pristine-renderer-src_layer.rs.diff
- D12-pristine-renderer-src_engine.rs.diff
- D12-tiny-skia-src_painter.rs.diff
- D12-tiny-skia-src_pipeline_blitter.rs.diff

Os diffs incluem as correções anteriores necessárias; não são apenas o delta D11→D12. A reconstrução depende dos 389 inputs exatos da aplicação/vendor/winit/renderer e do cache offline qualificado, identificados no manifesto. Deve usar uma raiz nominal nova, os mesmos pins/perfil e frozen próprio. Os arquivos de teste e as configurações são material de rebuild, não substitutos do archive.

`D12-pre-build-inputs.json` e `D12-post-build-bindings.json` concordam em 389 entradas. D12-artifact.json vincula app, seis fixtures, coletor, native-desktop e renderer-test, com OX_F0_BINARY apontando ao app congelado. App SHA-256: `7f35b42b4605f02469675a5b0df3753b69b7dcacc2caaa8ec1f44b2e908dd395`. Renderer-test: `4d5201017d18a66d02a2b4a9a04d0ee953e64d1f1656659046e297947b5d8627`.

O grafo final recomposto tem 213 pacotes. Nomes/versões, features, edges/kind/target e strings de licença coincidem com D2; só a identidade de fonte de tiny-skia muda para path. D12-graph-summary.json registra essa distinção. Não é uma atualização de advisories.

D12-backend-impact.json compara 129 fontes e seis fixtures congeladas: todas as seis fixtures têm os mesmos bytes da baseline qualificada; 126 fontes coincidem, e os três deltas são Cargo.toml/Cargo.lock pelo patch local e desktop.rs pela formatação anterior. Os exemplos reais f0_measure.rs e history_measure.rs são idênticos. O primeiro mede Controller/Runtime/Engine sem instanciar renderer naquele loop; o segundo mede admissão/histórico sem GUI. O relatório justifica preservar o corpus anterior por impacto, sem alegar nova medição ou ausência universal de efeitos de build/linker.

A entrega T24 está implementada e revisável. O estado de aceitação por AC, a matriz final e a decisão de fechamento pertencem ao orquestrador. A limitação de desempenho X11 continua explícita.
