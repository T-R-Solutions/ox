# Pré-parecer independente T-27 — primeiro candidato D

Observação parcial para liberar a vaga de execução coordenada; não é aceite
final da r4. Fontes do primeiro D e diagnóstico estão preservados pelo produtor
e pela raiz. Não executar Cargo/replay até nova janela. Implementação, critérios,
registro da task e entradas dos gates não foram editados por este verificador.

## Evidência efetivamente recomposta

- `r3_controls.py` → `r3-controls-independent.json`, exit 0: RGBA r3 completos
  comparados por pixels, sem tolerância/máscara. Negativos afins B/C:
  2542/5096/7207/13130 pixels em 100/125/150/200%; grouped/full B e C(raw grouped)
  divergem 108 pixels a 125%; union/full coincide. Não reexecutei o renderer r3.
- `origin.py` → `origin-independent.json`, exit 0: archive exato contra índice;
  11 fontes Rust e manifesto original contra blobs oficiais; dez dependências
  e features normalizadas contra publicação; herança workspace e notice MIT.
  A árvore completa e assinatura não foram recompostas nesta r4. São respostas
  preservadas; não houve rede. Origem não prova comportamento nem promoção.
- `raster.py` → `raster-independent.json`, exit 0: D grouped/full,
  union/full e flattened/full coincidem integralmente nas quatro escalas.
  D flattened difere de A r3 flattened em 123/179/210/358 pixels: todos estão
  à direita do limite literal do clip textual e todos viraram background em D.
  É efeito consistente com o respeito ao clip Cached, antes ignorado; não há
  alegação de que D coincide com a referência antiga. Não reexecutei renderer D.
- `x11_metrics.py` → `D-x11-diagnostic-independent.json`, exit 0: parser próprio
  sobre brutos nominais `/tmp/ox-f0-r4-gui-ncSJzZ52/D-x11-diagnostic/x11-diagnostic`.
  Ambas as células têm 3 warmups, 20 medidas, 20 correlações PID/geometria/tempo,
  três janelas CPU de ao menos 10 s e nenhum registro malformado. A 150%,
  900×700: resposta máxima 124,386879 ms, frame 109,761521 ms, RSS 35176 KiB.
  A 200%: resposta 196,188147 ms, frame 160,485349 ms, RSS 40808 KiB. CPU=0 nas
  seis janelas recompostas por ticks/Hz/wall. Resposta falha nas duas; frame
  falha a 200%. Diagnóstico de duas células não substitui matriz de doze.

## Inspeção real, distinta de execução

Lidos lib/layer/engine/compositor D e módulos f0_offscreen/f0_mask nominais,
location/source-copy, artifact e pre-build-inputs; também o damage.rs de
iced_graphics 0.14.0 identificado na metadata B. Invariantes e achado estão em
`preparation.md`. O estado único ClipState cobre chamadas de texto e reinicia
a cada draw. O compositor mantém damage::group sem união. Os logs inspecionados
registram cinco testes focados aprovados; não alego sua reexecução independente.

Achado bloqueante no primeiro D: Layer::damage compara só os Text internos,
ignorando transformação/clip do Item Group/Cached. Mesmos Text e só transformação
ou clip de grupo alterados retornam dano vazio; present pode manter pixels
anteriores. Quando Text muda, bounds de ambos os lados usam transformação do
item antigo. damage::diff real confirma que essa callback governa os pares.
Os testes existentes movem primitivas; não cobrem a transição de grupo de texto.
Solicitada regressão transform-only/clip-only Group e Cached em quatro escalas,
fail-before/pass-after e igualdade incremental/full, conservando primeiro D.
Isso foi constatado por código, sem execução do cenário nesta etapa.

O fixture D usa coordenadas literais para texto pré-transformado; a álgebra
conferida é bounds=(115.5,110.25,110,27.5), size=16.5, line_height=19.8,
clip=(115.775,110.8,77.55,20.075). Caminho primitivo usa matriz literal
(1.125,0,0,1.125,93.25,67.5). O teste de transição de Primitive Group/Cached usa
coordenadas literais de caminho/clip. A máscara compara buffer integral contra
o adjust original em doze casos, três ciclos e quatro tamanhos, com sentinel
137 e begin-frame; esse oráculo foi lido, sua execução própria ainda aguarda.

## Estado parcial por AC

| AC | Resultado observado no primeiro D | Estado parcial |
|---|---|---|
| AC-15 | Corpus afim fixo coincide nas quatro escalas; transições de texto/cache têm lacuna real e regressão pendente | INCONCLUSIVE |
| AC-16 | Máscara e raster fixo têm evidência positiva, mas mudança de transformação/clip de grupo de texto pode produzir dano vazio | REJECTED no primeiro D por inspeção do caminho real |
| AC-17 | Dois diagnósticos X11 excedem resposta e 200% excede frame; matriz integral sucessora ainda não fornecida | REJECTED no primeiro D |
| AC-18 | Origem atribuível; bindings finais, grafo, reexecução seletiva, backend/histórico e integração dos gates ainda dependentes | UNVERIFIED |

Nenhum resultado experimental é transferido ao produto. F0 continua aberto.
Os estados acima pertencem ao primeiro D observado; um sucessor exige novos
inputs/observações e preservação desses negativos. Writer calcula hashes.

## Retomada necessária

1. Receber correção/sucessor nominal, fontes e patches frozen com origem e
   instrumentação separadas; observar regressão de dano de texto e qualquer
   otimização adicional de raster/clip.
2. Em janela sem GUI cronometrada, reexecutar seletivamente o teste renderer
   frozen com outputs próprios e confrontar RGBA; repetir metadata offline
   somente se coordenado. Não houve Cargo ou benchmark neste turno.
3. Conferir grafo/locks/features, notice, bindings pré/pós, logs regressivos
   offline e impacto backend/histórico com fontes nominais.
4. Recalcular brutos da matriz sucessora de doze células, jornadas X11/Wayland
   e foco exato, preservando todas as amostras válidas e diagnósticos falhos.
5. Parecer final por AC-15–18 após esses inputs; integração e gates focados
   continuam responsabilidade do escritor do registro.

Limites de medição: sessão aninhada, overhead de observador/input/captura,
RSS amostrado e client present-return; não scanout físico. Nenhum acesso global,
conteúdo POL-11, download, Git mutável ou verificação completa foi executado.
