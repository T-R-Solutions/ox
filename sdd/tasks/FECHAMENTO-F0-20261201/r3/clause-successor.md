# Sucessão das cláusulas F0 — revisão r3

Este documento sucede os resultados afetados de `../clause-map.md`, preservando
o mapa anterior, os contratos e as observações base/r1/r2. O produto continua com
`iced_tiny_skia 0.14.1`; A/B/C são cópias experimentais. Aprovação de fonte ou
medição do candidato não é aprovação do produto nem adoção da versão.

Oráculos: ADR `docs/decisions/f0-boundary-20261102.md`, contratos recuperados na
task e métodos independentes em `verification/`. Os estados da coluna produto
preservam os resultados vigentes e a sucessão textual r2 de Q10. As falhas novas
impedem recomendar o candidato C.

| Cláusula | Estado do produto | Observação r3 e alcance |
|---|---|---|
| F0-P01 | REJECTED | Fundação canônica preservada; candidato compila e executa testes, mas sua composição falha. Q08 do produto não recebe medição do clone como substituição. |
| F0-P02 | INCONCLUSIVE | Notice exato de 0.14.0 atribuído; não supre notice de 0.14.1. Riscos/fronteiras e exceção ttf-parser permanecem no envelope adotado. |
| F0-P03 | APPROVED | Contratos/controles anteriores preservados; código e fixtures de host não mudaram no experimento. Nenhum SDK ou isolamento adicional alegado. |
| F0-P04 | APPROVED | Persistência permanece adiada por decisão; fontes e honestidade do histórico volátil preservadas. Nenhum ensaio de persistência realizado. |
| F0-P05 | INCONCLUSIVE | Novas observações distinguem origem, autorização, execução e aceite; falhas de composição e orçamento do produto continuam impedindo fechamento. |
| F0-P06 | INCONCLUSIVE | Ciclo de versões aplicado como avaliação separada; sem promoção/distribuição, e Q10 canônico continua inconclusivo. |
| F0-P07 | APPROVED | Adiamentos e limites dos contratos de extensão preservados; nenhuma expansão de produto. |
| Q01 | APPROVED | Produto e pin originais intactos. A/B/C build/check/Clippy/test offline passam; fmt geral das cópias falha no mesmo trecho instrumental herdado, registrado sem alegar passagem. Fmt focado passa. |
| Q02 | APPROVED | Controles anteriores preservados; 106 testes passam por variante e sete testes gráficos ignorados no agregado são distinguidos das jornadas operadas. |
| Q03 | APPROVED | Denominador anterior de produto próprio preservado: nenhuma linha de produção canônica alterada. Patch de terceiro e fixtures têm casos próprios, sem nova porcentagem de cobertura ou alegação de cobertura integral baseada em geometria. |
| Q04 | APPROVED | Falhas e sucessores anteriores preservados. Oráculo afim detecta falha B/C e passa A; agrupamento B falha em 108 pixels a 125%, enquanto união C coincide com seu full repaint. Isso não remove a regressão da versão. |
| Q05 | APPROVED | Parecer anterior do produto mantém seu recorte. Jornadas A/B passam; C Wayland passa, C X11 passa fluxo/cancelamento e reprova igualdade de retorno de foco. Sem novo aceite visual de layout. |
| Q06 | APPROVED | Cobertura visual anterior do produto não transferida ao candidato. C mantém diferenças de clipping/transformação contra coordenadas explícitas; o teste de foco detecta desvio pequeno sem provar perda semântica de foco. |
| Q07 | APPROVED | Sucesso, reprovação, obsolescência e cancelamento/reap exercitados no candidato com sentinelas; sem ampliar garantia sobre descendentes ou I/O não cooperante. |
| Q08 | REJECTED | Matrizes do produto mantêm duas células X11 falhas. C passa seis X11 e cinco Wayland; Wayland 200%/900×700 registra 120,925719 ms contra limite 120 ms. Onze de doze células não aprovam a matriz. A medição experimental não substitui produto. |
| Q09 | APPROVED | Controles/fronteiras anteriores preservados. Sessões GUI próprias, fixtures confiáveis, sem alegar sandbox de produto ou isolamento técnico pela separação de instruções. |
| Q10 | INCONCLUSIVE | Sucede o UNVERIFIED do mapa inicial: r2 revisou advisories; r3 recompõe seleção de 31 advisories/33 comparações e qualifica 0.14.0, conservando 213 nós Linux. Notice 0.14.1 não resolvido. |
| Q11 | APPROVED | Fontes/fixtures de protocolo/host permanecem idênticas; exclusões de SDK/distribuição preservadas. |
| Q12 | APPROVED | Nenhuma alteração de persistência, recuperação ou publicidade do histórico; observações anteriores preservadas. |
| Q13 | INCONCLUSIVE | Evidência e parecer r3 vinculam candidato/oráculos; limitações de replay externo, fontes de teste pós-build e negativas permanecem explícitas. O conjunto de produto continua sem aceite integral. |

O corpus afim usa cena de 300×200 unidades lógicas, cache, texto, clipping,
movimento/remoção, alfa nos espaços entre danos e escalas 100/125/150/200%.
A coincide com a cena construída em coordenadas explícitas; B/C divergem em
2.542/5.096/7.207/13.130 pixels. C usa o helper real de união e coincide com o
redesenho completo de sua própria cena nas quatro escalas. Assim, o ensaio separa
um benefício incremental da união de uma regressão trazida pela versão 0.14.0.

No foco X11, A/B retornam pixels exatos; C difere em 490 pixels, máximo de uma
unidade por canal. Mantém-se a falha do oráculo exato, sem inferir que o delta
isolado cause perda de foco ou seja visualmente perceptível. A reprovação robusta
de equivalência decorre do clipping transformado.

Fontes de teste `cfg(test)` e formatação focal foram acrescentadas após o build
dos binários congelados. Seus bindings são separados; o postcheck confirma os
executáveis originais do experimento intactos. Backend/histórico não receberam
novas medições: fontes/arestas aplicáveis e fixtures foram confrontadas, e o
relatório de impacto declara esse limite. Archive externo e binários descartáveis
exigem preservação dos caminhos identificados ou reaquisição/rebuild autorizado
para replay futuro; não se afirma reprodução offline apenas do checkout.
