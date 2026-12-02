# T-27 — preparação da verificação independente r4

Contexto independente do implementador. Escrita somente em `r4/verification/`.
Sem subdelegação, operação GUI, Cargo ou benchmark até coordenação. Sem alterar
fontes, entradas do gate, critérios ou registro da task. Escopo de leitura:
autoridades e skills nomeadas pela coordenação; artefatos r3 candidate,
equivalence, verification, gui, origin, dependencies, measurements e
backend-history; fontes/binários/inputs externos somente após identificação
nominal nos respectivos manifestos. Sem enumeração global, histórico Git,
downloads ou acesso direto/indireto a material POL-11. Limites por instrução,
sem alegação de sandbox técnico.

Lidos: AGENTS.md; constitution/workflow/project; task (r4 e sucessão r3);
spec f0-gate; ADR f0-boundary-20261102; skills software-testing, rust e
performance-engineering. Referências aplicadas: case-design,
visual-regression e changes-and-comparisons. A seção 6 da r4 registra matriz
exit 0 antes da implementação; isso não é aprovação do candidato.

## Oráculos e riscos prioritários

1. AC-15: geometria esperada independente da transformação corrigida. A r3
   usa matriz literal para o caminho, mas o texto flattened usa operadores
   Rectangle/scale_factor. Conferir a álgebra e coordenadas esperadas, cache,
   clip e texto nas quatro escalas. Full igual a incremental de um renderer
   errado não aprova transformação. Preservar os RGBA negativos A/B/C r3.
2. AC-16: raster integral, sem tolerância, máscaras completas e estado anterior.
   Cobrir repetição, grande→pequena, disjuntas, coordenadas negativas e
   fracionárias, vazia, bordas, resize e reset. Limpeza local deve remover
   resíduos fora da nova área; máscara deve manter o arredondamento do
   fill_path. A r3 B grouped/full divergia 108 pixels a 125%; reobservar após
   correção afim. Jornadas X11/Wayland e retorno de foco exigem observação real,
   separada do offscreen; teste ignorado não serve como aprovação nativa.
3. AC-17: doze células (duas sessões, três escalas, dois tamanhos), 3 warmups,
   20 respostas e 3 janelas de pelo menos 10 s por célula. Recalcular máximos
   dos brutos, correlação PID/geometria/tempo, RSS amostrado e CPU ticks/Hz/wall.
   Conservar toda amostra válida, inclusive falhas. Diagnóstico dirigido e
   microbenchmark não substituem matriz. Registrar limites: sessão aninhada,
   observer overhead, client present-return, sem scanout físico.
4. AC-18: partir do archive exato e separar patch de produção dos anexos
   instrumentais. Conferir fontes realmente compiladas, freezes e fixtures,
   manifests/lock/features, grafo Linux e notice. Binding por digest sozinho
   não prova equivalência; reexecução seletiva e recomposição têm papéis
   distintos. Mudança pós-build relevante invalida a observação dependente.

## Situação inicial

AC-15–18 UNVERIFIED para o candidato r4 ainda não fornecido. Parecer r3 foi
inspecionado como observação anterior, sem transferir aprovação ou usar relato
do implementador como oráculo. T-27 devolverá método executado, inputs com papel,
resultado, limites e estado por AC, sem hashes; o escritor calcula os bindings
do registro e integra gates. Sem promoção ao produto e sem fechamento de F0 por
mera recomendação experimental positiva ou negativa.

## Observação inicial do código D (antes dos testes finais)

Coordenação autorizou nominalmente a cópia `/tmp/ox-f0-r4-candidate-D`,
location/source-copy e fontes renderer lib/layer/engine/compositor. Foram lidos
os métodos reais de desenho, ajuste de máscara, damage e present. O compositor
conserva `damage::group` sem união. Bounds de primitivas Group/Cached passam
a locais e são transformados no consumidor; Layer::damage de Group transforma
o clip ao intersectar, Cached transforma bounds uma vez. Renderer compõe escala
antes da transformação de grupo para primitivas/texto. Texto passa por clip de
grupo e Cached intersecta seu clip local no engine.

O risco de estado de máscara invisível entre texto e Renderer foi comunicado
antes da leitura D. Na D observada, engine mantém o único ClipState e chamadas
de texto usam o mesmo adjust; begin_clip_frame limpa a máscara e reseta estado
em todo draw. Adjust retorna cedo para bounds iguais; em mudança limpa o
suporte anterior com padding de um pixel e chama o fill_path anterior. Essa
leitura identifica invariantes e pontos de teste; não prova integralmente o
suporte conservador nem aprova raster, geometria ou custo. Nenhum comando de
renderer/Cargo/benchmark foi executado nesta etapa.

## Achado no primeiro candidato congelado: dano de texto

Após inspeção do fixture expandido, foi conferido o caminho real de
`Layer::damage` contra `iced_graphics 0.14.0/src/damage.rs` (path nominal
derivado da metadata B e autorizado pela coordenação). `damage::diff` sempre
compara os pares; o callback da lista de texto D só compara os Text internos,
sem comparar transformação/clip dos Item Group/Cached. Com os mesmos Text e
apenas transformação/clip do Item diferentes, o callback retorna dano vazio.
Além disso, a função de bounds interna aplica transformação do item antigo a
ambos os lados quando o Text muda. `present` recebe dano vazio e pode preservar
o frame anterior. O achado foi comunicado à coordenação, sem editar o candidato.

O corpus expandido observado ainda só move primitivas Group/Cached; o teste
text_clip_then_primitive_reuse testa mutação/reset de máscara, sem transição
de grupo de texto. Isso não cobre o caminho acima. Regressão solicitada:
texto Group/Cached com transformação e clip como únicas diferenças, nas quatro
escalas; exigir regiões antigas e novas e incremental exatamente igual ao full.
Primeiro frozen e caso negativo devem permanecer identificáveis. Achado por
inspeção real; ainda sem execução deste novo cenário no momento deste registro.
