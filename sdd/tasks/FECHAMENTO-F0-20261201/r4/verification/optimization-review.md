# Inspeções independentes dos sucessores de desempenho

Observações técnicas parciais. Não aprovam candidato, matriz ou produto. Escrita
somente do verificador; nenhum código de implementação alterado. Replays ainda
suspensos pela coordenação para serializar Cargo e GUI cronometrada.

## D3 — fill retangular restringido

Fontes reais D3 identificadas pela allowlist D2 e pelos manifests de optimization
foram lidas. O fill altera somente path/fill_transform quando há máscara Some,
cor sólida e raio zero; border/shadow e demais parâmetros permanecem originais.
Helper transforma o path físico e restringe ao clip floor/ceil ±2 pixels.
O corpo de draw_quad_reference foi extraído com método próprio e comparado ao
draw_quad D2 real: os 10018 bytes coincidem integralmente.

Fixture final lido: 8 bounds ×6 clips ×4 cores ×5 variantes ×4 escalas =3840
combinações, três draws por combinação, fundo premultiplicado não uniforme;
quatro casos de gradiente adicionais. Logs finais são do produtor. Foi copiado
o executável exato nomeado no log para `/tmp/ox-f0-r4-verify-renderer/renderer-test`,
com igualdade pre/cópia/pós e identificação em renderer-replay-input.json; o
binário de 16,9 MB permanece externo. Ainda não foi executado e não houve rebuild
independente. Sucessores não podem ser atribuídos a esse executável D3.

O renderer tiny-skia original rejeita path físico cujo bounds excede
SCALAR_MAX×0.25 antes do raster. Por leitura, o crop D3 pode converter retângulo
gigante rejeitado em pequeno path válido. Isso está fora do envelope F0, mas
limita qualquer alegação de equivalência geral. A coordenação foi avisada;
sucessores preservam path original e adicionam regressão de rejeição extrema.

`diagnostics.py` foi executado, exit 0, e recompôs D3-diagnostics-independent.json
a partir dos arquivos arquivados D3-observations: X11 200%/900×700 responde em
178,052802 ms e frame 153,006884 ms, ambos falhos; Wayland na mesma célula tem
68,089491 ms/46,364329 ms, RSS 55744 KiB e passa os limites observados. Vinte
respostas por célula foram correlacionadas por PID/geometria/tempo, três warmups
e três janelas ociosas de pelo menos 10 s conferidos. O diagnóstico não renova
o critério da matriz integral e nenhuma amostra válida falha foi retirada.

## D4 — recorte na entrada do scanner

Fontes engine/painter reais e demais arquivos nominais tiny-skia 0.11.4 foram
autorizados. O default fill_path delega com raster_clip=None; API opt-in calcula
interseção ScreenIntRect sem mudar pixmap/shader/mask. Tiler usa fallback padrão.
Helper valida finitude de x/y/w/h/right/bottom, dimensões positivas, clamp antes
de conversão inteira, checked_sub e try_from. is_too_big e transformação do path
permanecem antes do raster; não há crop do path D3 nesse desenho.

O corpus inicial falhou em rounded a 125%, bounds=(33.499,29.501,30.001,25.999),
clip=(31.25,21.75,17.5,19.25), radius=7.25, conforme resultado comunicado pela
coordenação. A leitura independente explica a classe de falha: path_aa usa o
clip tanto na construção do SuperBlitter quanto em path::fill_path_impl, que
alimenta BasicEdgeBuilder. Alterar clip também altera corte/construção de curvas
e decisões de quantização, apesar de conter o mesmo suporte geométrico. D4 não
foi congelado/aceito pelo verificador nem seu corpus foi reexecutado aqui.

## Requisitos para avaliar D5 pós-coverage

Proposta da coordenação: manter scanner/EdgeBuilder/SuperBlitter e limitar só
as chamadas de RasterPipelineBlitter após coverage. Fontes D5 ainda serão inputs
novos. Inspeção das fontes blitter/pipeline D4 estabelece os riscos seguintes:

- blit_anti_h deve preservar leitura e avanço de runs/aa e current_coverage;
  limitar só o retângulo enviado ao pipeline, sem reescrever alpharuns.
- blit_mask deve preservar AAMaskCtx shift/stride e a origem da pequena imagem.
- pixmap, shader, máscara e coordenadas absolutas permanecem originais.
- O domínio que permite omitir máscara zero é SourceOver; Source/Clear,
  new_mask e memset precisam de fallback ou contrato específico, sem transferir
  a prova do caminho SourceOver a todos os modos de blend.
- Se alinhar SIMD para preservar avaliação idêntica, usar fase relativa ao x
  do run original, não múltiplo global: highp usa 8 lanes e lowp 16. Testar
  posições com resíduos mod16 e larguras 1/7/8/9/15/16/17/31/32/33, fundo não
  uniforme, gradiente e AA parcial. Rejeição de extremos e tiler preservados.

Esses pontos foram enviados à coordenação como revisão de invariantes e casos,
sem alteração de implementação. A aceitação exige código final e observação
real contra oráculo independente, com freeze/grafo/notice/bindings próprios.

## D5 — recorte pós-coverage observado

Foram lidos os fontes reais painter/blitter/engine D5. O clip do scanner voltou
ao original. device_clip é instalado só no blitter sem tiler; o opt-in retorna
ao default para mask=None, blend diferente de SourceOver ou tiler. O recorte
dos três destinos de pipeline usa fase relativa ao rect.left original e blocos
de 16 pixels, compatível com highp8/lowp16 e posição do tail mantido. O avanço
de alpharuns/aa e current_coverage fica original; AAMaskCtx shift/stride também.
new_mask permanece device_clip=None. Nenhum defeito conclusivo nos caminhos lidos.

`d5_source.py`, exit 0 final, recompôs os 190 membros do archive tiny-skia0.11.4
contra checksum do lock D2 qualificado e conferiu o LICENSE BSD-3-Clause exato.
Somente painter.rs e pipeline/blitter.rs diferem do archive. O corpo do scanner,
normalizando exclusivamente setter e encadeamento da recursão, coincide com
fill_path original; referência quad coincide byte a byte com D2. O primeiro
ensaio do extrator selecionou a facade Pixmap e falhou; foi corrigido para
selecionar a implementação pela branch is_too_big, sem alterar os inputs.

O corpus adicional lido tem 5120 casos (16 fases×10 larguras×HQ/LP×4 topologias
×AA on/off×2 fill rules), incluindo holes/cúbicas e um tiler8192×8. Seu log é
do produtor; reexecução independente preparada e suspensa pela coordenação.
O piloto foi sucedido antes desse replay por falha de desempenho comunicada
pela raiz. Não se alega nova observação de runtime por ter lido o log.

`journeys.py`, exit 0, recompôs D5-journeys-independent.json: dezoito pares de
arquivo/bruto idênticos, foco X11 1280×820 com zero diferenças RGB/delta zero,
três testes X11 passando nos logs e Shift físico confirmado. Wayland foi
inspecionado pelas asserções do launcher. Não houve operação/replay GUI.

## D6 — eliminação de fill transparente

Na fonte real D6, a única alteração de produção sobre D2 lida é omitir o fill
de cor sólida com alpha==0 após construir Paint/into_color, preservando validação,
path compartilhado, bordas/sombras e ordem. Paint tem SourceOver default; -0 válido
também é zero, NaN não atende ao guard e gradientes seguem o original. Não há
patch tiny-skia/D3/D5 ativo no código D6. Manifest e lock foram comparados byte a
byte a D2, e draw_quad_reference extraído coincide integralmente com draw_quad
D2. Resultado em D6-source-independent.json.

Fixture lido amplia para 4800 combinações (cinco cores, incluindo -0) e três
draws em cada, mantendo afim/cache/texto/máscara/metadados e extremos. Os scripts
replay_d6.py e metadata_d6.py foram preparados com output externo próprio e
não executados. A raiz comunicou outro diagnóstico de desempenho falho, sucedido
pela proposta D7; esse número não foi recomposto pelo verificador nesta etapa.
Nenhum desses pilotos tem aceite independente final, nem seus scripts preparados
contam como comandos executados.
