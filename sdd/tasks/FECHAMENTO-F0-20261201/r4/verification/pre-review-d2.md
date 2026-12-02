# Sucessor parcial T-27 — D2 e observações GUI de D

Sucede a inspeção da falha de dano de texto do `pre-review.md`, sem apagar o
primeiro D ou seus diagnósticos negativos. Não é parecer final de D3. Retomada
autorizada pela coordenação somente para leitura/recomposição leve, sem Cargo,
replay ou benchmark concorrente com T24/perfil/GUI.

## D2: correção, oráculo e recomposição

Foram lidos Layer::damage D2 real e fixture D2-f0_text_damage.rs, os manifests
nominais, logs negativos/corrigidos e metadata. A callback agora compara
transformação e clip dos Item; se mudam, concatena bounds efetivos antigos e
novos, cada qual com sua própria transformação e clip. Quando metadata é igual,
a função interna usa essa transformação comum. Isso corrige o caminho exato
identificado na primeira inspeção D.

O fixture cria texto Group/Cached e altera somente transformação ou clip, com
quatro escalas, oráculo pré-transformado por aritmética explícita e exigência
de damage não vazio e RGBA idêntico após repaint incremental. São dezesseis
combinações. `d2.py` foi executado, exit 0, gerando `D2-independent.json`:

- Confrontou todos os dezesseis registros negativos e sucessores: antes groups=0
  e 432–3872 pixels divergentes; depois groups=1/2 e zero pixels divergentes.
  É inspeção/redução dos logs, não reexecução nem recomposição dos pixels desses
  dezesseis casos, pois o fixture não exporta seus buffers. Replay ainda pendente.
- Reabriu RGBA D2 do fixture afim fixo e calculou pixels por buffer inteiro:
  grouped/full, flattened/full e union/full têm zero diferenças nas quatro escalas.
- Reconstruiu o grafo a partir das duas saídas Cargo metadata: 213 nós Linux,
  mesmas arestas/kinds/targets/features e licenças de B, excluindo apenas paths.
  Isso recompõe metadata arquivada; não executa Cargo metadata.
- Conferiu os 198 inputs nominais D2 contra seus bytes atuais, sem divergência.

Os logs de checks/workspace/fmt são observações do produtor; não foram reexecutados.
O fmt herdado falho não foi convertido em sucesso. D2 não possui GUI frozen;
jornadas D não lhe são transferidas. A correção e a regressão sustentam avanço,
mas o aceite agregado depende de sucessor frozen e replay seletivo coordenado.

## D: jornadas, foco e métricas preservadas

`d_gui.py`, exit 0, produziu `D-gui-independent.json`. Conferiu quarenta pares
bruto/arquivo versionável byte a byte usando somente o manifesto D-observations.
Decodificou os dois PPM de foco X11 1280×820 e comparou RGB integral: zero pixels
diferentes, delta máximo zero. Logs das três jornadas X11 têm resultado pass;
o de teclado confirma Shift físico ativo e liberado. Asserções de Tab,
Shift+Tab, projeto/sentinel, tarefa, invalidação e cancelamento Wayland foram
inspecionadas no log do launcher; suas capturas não foram recompostas aqui.

Os dois diagnósticos X11 arquivados foram novamente reduzidos e coincidem com
o resultado anterior. O diagnóstico Wayland 200%/900×700 foi reduzido dos samples
e client.log por parser próprio: resposta máxima 120,020911 ms (falha), frame
100,178163 ms, RSS máximo 55508 KiB. Há três warmups, vinte respostas com vinte
intervalos de frames correlacionados por PID/geometria/tempo e três janelas CPU
de pelo menos 10 s (ticks=0 em cada). Nenhuma linha malformada no frame observer.
A amostra que excede 120 ms foi mantida. Três células diagnósticas não substituem
matriz integral; observações são do executável frozen D.

## Estado e próxima observação

O primeiro D continua reprovado na transição de texto e nos diagnósticos de
desempenho. D2 corrige o caminho de texto inspecionado; nenhum AC agregado de
D3 é aprovado por essa correção, por logs ou por binds de fontes isoladamente.
AC-15/16 do sucessor aguardam replay e integração; AC-17 aguarda candidato final
e matriz de doze células; AC-18 aguarda binding, checks e gates finais.

A hipótese adicional D3 foi lida em engine.rs, por autorização nominal: somente
fill retangular de cor sólida e raio zero com máscara Some restringe o path
físico ao clip floor/ceil ±2 pixels. Mantém paint/fill_path/AA e argumentos de
border/shadow. Não foi executada nem aceita nesta etapa. Solicitados casos com
fundo não uniforme, clipping em bordas/cantos, frações, transparência, escalas,
subpixel, border/shadow e fallbacks raio/gradiente. Fontes e artefatos frozen
finais serão inputs novos, com observação própria.
