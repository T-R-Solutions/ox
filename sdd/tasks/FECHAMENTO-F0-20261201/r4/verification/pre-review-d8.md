# Sucessor parcial T-27 — D8 observado e reexecutado

D8 corrige o adversário de AA que rejeitou D7, mas permanece reprovado no
diagnóstico X11. Esses resultados não aprovam D9 nem fecham F0. Preservar todos
os negativos e os pareceres anteriores.

## Fonte e oráculos efetivamente lidos

Fontes D8 nominalmente autorizadas lib/engine/layer e f0_repaint foram examinadas.
O renderer mantém clear de cada região original. A travessia pode usar bounds
envolventes, mas adjust_clip_mask rasteriza a OR exata das interseções de cada
região original com o clip corrente. is_within_clip só dispensa a máscara quando
o objeto está contido no clip corrente e em uma região original; a condição foi
aplicada a quads, Fill/Stroke, Paragraph/Editor/Cached/Raw e imagens. O stencil é
fixo dentro do frame e begin_clip_frame reseta máscara/cache. Regiões físicas
inválidas ou suportes floor/ceil ±2 sobrepostos, sombras, Fill com blend diferente
de SourceOver e qualquer Stroke usam o caminho original. Esses fallbacks são por
semântica/geometria, sem escolha por backend ou resolução.

O teste AA da cópia D7 foi lido e seu log inspecionado: quad e damage iguais em
(5.75,5.75,20,20), background RGBA, outro dano disjunto. Snapshot/restauração por
clear-mask produzia 41 pixels diferentes. Em D8 o mesmo adversário dá zero. O
negativo de Source/Clear informou RGBA zero no cenário selecionado e falhou na
asserção de decisão do fallback; não é prova de uma divergência RGBA observada.

O corpus novo compara o buffer integral em 48 cenas (quatro escalas, seis
conjuntos de regiões e sombra presente/ausente), com quads alfa/rounded/borda,
cache de primitivas/texto e camada aninhada, coordenadas negativas/fracionárias,
danos sobrepostos/próximos e subpixel. Nas cenas elegíveis, contadores somente
cfg(test) conferem 128→64 chamadas de quad no total. A máscara é comparada byte
a byte à união por max das máscaras originais, em quatro escalas, dois tamanhos,
oito transições de clip e reset. Testes específicos cobrem os três fallbacks
Source/Clear/Stroke.

## Execução independente, janela CPU coordenada

`python3 -B .../verification/replay_d8.py`, exit 0: executou diretamente o
renderer-test frozen D8, usando font e estratégia do artifact e sobrescrevendo
apenas o output para `/tmp/ox-f0-r4-verify-D8/rendered`. Dez testes passaram em
aproximadamente 1,12 s. Incluem os dezesseis casos de metadata de texto corrigidos,
as 48 cenas de batch, AA adversário e máscaras integrais. Vinte novos RGBA foram
exportados, conferidos por tamanho e comparados byte a byte com D8-offscreen;
full/grouped/flattened/union coincidem nas quatro escalas. O executável e a fonte
de font permaneceram idênticos antes/depois. Não foi feito rebuild independente.
Inputs externos grandes permanecem nos paths nominais, com manifesto no JSON;
nenhum binário foi copiado ao repositório.

`python3 -B .../verification/metadata_d8.py`, exit 0: executou Cargo metadata
Linux locked/offline e reconstruiu o grafo com método próprio. São 213 pacotes,
com arestas/kinds/targets/features e licenças iguais a D2. tiny-skia 0.11.4 vem
do registry original e iced_tiny_skia 0.14.0 da cópia D8. Lock pre/pós idêntico.
Não houve download, compilação, nova consulta de advisory ou promoção de versão.

Resultados: D8-renderer-replay.json/log, D8-metadata-independent.json e metadata
bruta própria. São reexecuções reais; os scripts D5/D6 anteriores ficaram somente
preparados, sem execução.

## Recomposição independente dos diagnósticos

Os brutos arquivados D8-observations foram reduzidos pelos parsers próprios:

| Célula | Resposta máxima | Frame máximo | RSS amostrado máximo | Resultado |
|---|---:|---:|---:|---|
| X11 200%, 900×700 | 188,709122 ms | 159,664994 ms | 40736 KiB | resposta/frame reprovados |
| Wayland 200%, 900×700 | 116,099185 ms | 92,532048 ms | 55656 KiB | limites observados satisfeitos |

Cada célula tem três warmups, vinte medidas, vinte intervalos correlacionados
por PID/geometria/tempo e três janelas CPU de ao menos 10 s. Ticks=0 em todas;
nenhum registro malformado. A amostra falha é preservada. Diagnóstico de duas
células não substitui matriz de doze nem sustenta aptidão. Resultado próprio:
D8-diagnostics-independent.json. Sem replay GUI; limites de sessão aninhada,
observador, RSS amostrado e client-return sem scanout físico mantidos.

## Aceite ainda dependente

AC-15 tem evidência positiva atual do corpus D8 por leitura e replay. AC-16 tem
evidência técnica positiva D8, mas não recebe transferência automática de jornadas
e foco D/D5; o sucessor exige reobservação nativa. AC-17 D8 é REJECTED pelo X11
observado, independentemente da matriz ainda ausente. AC-18 agregado e vereditos
finais da r4 dependem do candidato sucessor, bindings, impacto backend/histórico,
matriz/jornadas e integração dos gates pelo escritor. Hashes do registro cabem
ao escritor; este parecer parcial não os redige.
