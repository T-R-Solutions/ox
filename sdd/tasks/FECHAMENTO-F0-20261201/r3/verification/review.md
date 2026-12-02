# Parecer técnico independente r3 — T-20

O candidato C é inapto na equivalência observada: a união recompõe o repaint
completo do próprio C, mas mantém a falha de transformação/clipping da versão
0.14.0. A baseline A coincide exatamente com o oráculo afim. O resultado não
promove versão, patch ou medição ao produto canônico. C também falha no orçamento
em uma das doze células. A entrega técnica sustenta recomendação de
**INAPTO**, com fonte experimental atribuível, equivalência e orçamento
reprovados. Os controles foram concluídos; a gravação dos hashes e os últimos
gates de integração pertencem ao escritor, conforme etapa 8, passo 2, e seção 9.

## Método e independência

Verificador em contexto independente do implementador; sem subdelegação,
alteração de implementação/registro/critérios ou operação de display. Escopo
restrito às autoridades e caminhos nomeados desta task e às cópias experimentais
permitidas. Nenhum acesso global, histórico Git, conteúdo POL-11, instalação,
download, publicação ou verificação completa. Skills e leituras estão em
`preparation.md`; métodos próprios foram escritos em `verification/`.

Não foram usados os scripts do produtor como oráculo único. A observação
independente recompôs objetos Git, intervalos de advisories, comparações de
pixels, diferenças de foco e métricas brutas das dezesseis células observadas;
também reexecutou os três testes de renderer e Cargo metadata. Os métodos estão separados
dos materiais observados. A distinção entre replay, recomposição e inspeção
de bytes é detalhada abaixo. Hashes de aceite ficam a cargo do escritor.

## Inputs e papéis

| Grupo | Material | Oráculo | Configuração relevante |
|---|---|---|---|
| Mapa/estado | `../clause-successor.md`, mapa inicial preservado, spec e decisões abertas | ADR F0, constituição e workflow | task r3 e estado do projeto |
| Origem | archive externo 0.14.0 identificado; respostas oficiais em `../origin/` | checksum da publicação, formato de objetos Git e declaração de licença herdada | índice oficial congelado, commit/árvore exatos |
| Grafo/risco | `../candidate/{A,B,C}-metadata.log`, `../dependencies/`, seleção/corpos oficiais RustSec r2 | seleção oficial e intervalos TOML reavaliados por método próprio | manifests, locks/features/target e toolchain de cada clone |
| Patch/build | compositor real A/B/C, `../candidate/runtime-compositor.diff`, logs de checks e bindings | invariantes de group/union, consumidores Renderer.draw e contratos F0 | perfil dev comum, instrumentação comum e executáveis frozen |
| Raster/foco | RGBA `../equivalence/{A,B,C}/`, seis PNG em `../gui/focus/` e logs das jornadas | repaint completo do mesmo estado; transformação afim explícita; oráculo exato de retorno do foco | fixture `../equivalence/offscreen.rs`, fonte identificada, escalas e wrappers cfg(test) |
| Orçamento | brutos do lote externo GUI nomeado e resumos arquivados pela raiz | limites adotados no ADR e AC-04 | binário frozen, sessão privada, tamanho/escala/backend, três warmups/vinte amostras/três janelas de dez segundos |
| Backend/histórico | `../backend-history/impact.json` e 161 fontes nomeadas | análise dos caminhos realmente exercitados e corpus anterior | fontes canônicas/baseline/A/B/C e grafo ativo |

## Observações substanciais

Origem: `reobserve_origin.py` recomputou checksum do archive contra índice,
211 objetos de árvore sobre 786 entradas e 14 blobs (11 fontes Rust, manifesto
original, workspace e LICENSE). Conferiu dez dependências e features normalizadas
contra publicação. Não executou `verify_origin.py` nem tomou bindings do produtor
como oráculo. O archive tem 15 membros sem LICENSE; o texto MIT é atribuível à
revisão exata pela herança do workspace. A assinatura do commit não foi verificada
localmente e nenhuma conclusão de distribuição/adoção é inferida.

Advisories: `reobserve_advisories.py` recompôs seleção de 31 arquivos oficiais,
verificou seus blobs Git e reanalisou TOML com comparador próprio restrito às
versões release presentes. As 33 comparações deram 30 patched, duas unaffected
e um aviso unmaintained de ttf-parser sob disposição F0 existente. Não foi
reexecutada coleta de rede nem ampliada a exceção. A leitura independente da
metadata preservada confirmou 213 nós e igualdade de arestas/kinds/features
Linux após normalizar apenas a identidade do renderer. Posteriormente,
`replay_metadata.py` reexecutou Cargo metadata locked/offline nas três cópias:
as três saídas coincidiram byte a byte com as arquivadas e os locks ficaram
inalterados. Isso recompõe o comando derivado, sem alegar rebuild dos aplicativos.

Patch: a união vem depois de `damage::group`, que recorta no viewport e elimina
regiões menores que uma unidade. Zero/uma região passam intactas; múltiplas viram
seu bounding rectangle. `Renderer.draw` limpa a região e redesenha as layers em
ordem, preservando a sequência de present e o histórico de buffers. União pode
redesenhar gaps; contenção geométrica sozinha não prova alfa/clip. O fixture
offscreen final usa o helper real de C via wrapper apenas cfg(test).

A→B altera `layer.rs` (bounds de cache transformados) e `lib.rs` (clip de grupo
transformado e ordem entre transformação e escala de primitivas/texto). Na cena
independente, a matriz literal aplica x'=1,125x+93,25 e y'=1,125y+67,5 ao caminho
e transforma bounds/clip; a leitura de Transformation e engine::into_transform
confirma essa equivalência geométrica. A coincide com o oráculo em todas as
escalas; B/C não. Os resultados foram recompostos diretamente dos RGBA, sem
máscara ou tolerância:

| Escala | A grouped vs full | B grouped vs full | C helper real/union vs full | C full vs oráculo afim |
|---|---:|---:|---:|---:|
| 100% | 0 px | 0 px | 0 px | 2542 px |
| 125% | 0 px | 108 px | 0 px | 5096 px |
| 150% | 0 px | 0 px | 0 px | 7207 px |
| 200% | 0 px | 0 px | 0 px | 13130 px |

B full e C full são byte a byte iguais; os três resultados flattened são iguais
e coincidem com A full. A diferença a 100% ocupa [94,68]–[155,108] inclusive;
não é um score global nem desvio só de um pixel. A cena inclui movimento/remoção,
gaps com alfa, primitivas/texto em cache, clipping fracionário e quatro escalas.
Não cobre toda a API de renderização e não renova o parecer visual de layout.

Foco: `reobserve_focus.py` reabriu seis PNG nativos e recomputou RGB. A/B têm zero
pixels diferentes; C tem 490, máximo uma unidade por canal e bbox exclusivo
[34,8,248,762]. O log mostra Shift físico confirmado e liberado. O teste existente
falha na igualdade, antes da ativação final do menu. Essa pequena diferença
isoladamente não demonstra perda semântica de foco ou severidade visual percebida.
O bloqueio robusto de composição é o caso afim acima.

Builds/checks foram inspecionados nos logs: A/B/C têm build, check, Clippy e
testes workspace exit 0, 106 testes aprovados e sete gráficos ignorados por
variante. Esses ignores não aprovam a jornada; ela foi operada pela raiz.
`cargo fmt --all -- --check` saiu 1 nas três cópias no mesmo trecho herdado de
geometria instrumental. Formato focado passa; nenhuma passagem global é alegada.
O teste offscreen bound retorna A=0, B=101, C=0; sucesso C não verifica o
oráculo afim, cujos contadores negativos permanecem explícitos.

Após a janela GUI, `replay_renderer.py` copiou e identificou os três executáveis
de teste existentes em área própria e os executou diretamente: A=0, B=101, C=0.
Os sessenta RGBA novos coincidiram byte a byte com os arquivados. Houve execução
real independente dos testes, com fonte, estratégia e diretório de saída
explícitos; não houve rebuild independente desses executáveis. O fracasso de B
é preservado, mesmo sendo esperado pelo runner de observação.

`reobserve_candidate.py` reconferiu os executáveis frozen, locks, features,
diferenças nativas e textos LICENSE/notice de B/C. B é a fonte do archive com
anexos de teste posteriores; seu compositor de produção foi comparado ao original
após normalização de formatação por rustfmt. A comparação dos quinze membros
identifica os dois arquivos com anexos cfg(test), sem chamar o estado final de
B inteiramente byte a byte igual ao archive. As alterações funcionais de C
permanecem restritas à união revisada.

Os anexos offscreen/wrappers, ajuste de expectativa do teste geométrico e
formatação vieram depois do build frozen. São inputs de teste separados dos
binários originais; não se afirma que o estado final inteiro é byte a byte o
input de build. O seletor `OX_F0_BINARY` só existe no instrumento nativo e usa
o executável frozen e suas fixtures vizinhas.

Backend/histórico: `reobserve_impact.py` reconferiu 161 fontes nomeadas em
canônico/baseline/A/B/C. O exemplo history_measure usa ox_verification/std; o
f0_measure usa Controller/EvidenceState, runtime e verificação, sem loop de
renderer. A não repetição do corpus é adequada à opção de análise de não impacto
de T-19, preservando os resultados anteriores. Não há nova medição de tempo/RSS
nem identidade provada dos executáveis antigos desse corpus.

Orçamento C: recomposição independente dos brutos X11 e Wayland confirmou
11/12 células dentro dos limites. Wayland 200%, 900×700 tem resposta máxima
120,925719 ms, superior a 120 ms; frame 99,174054 ms e RSS 55.620 KiB. Nas seis
Wayland foram conferidos timestamps monotônicos, vinte intervalos de frames
por PID/geometria, RSS máximo dos samples e CPU a partir de ticks/Hz/wall.
As três janelas de CPU por célula têm pelo menos dez segundos. A amostra válida
não foi descartada ou substituída. O resultado rejeita AC-09/13 mesmo antes de
considerar a falha de equivalência. Os quatro controles A/B críticos também
foram recompostos: respostas 150% A/B/C=122,087471/133,768501/63,664884 ms;
200% A/B/C=212,148060/208,393763/94,834116 ms. A/B falham nas duas respostas e
no frame a 200%. A ordem foi C X11, C Wayland, A crítico e B crítico, sem
alternância completa; o ganho descritivo X11 não é uma estimativa universal.
São 240 respostas medidas, 36 warmups e 36 janelas ociosas em C, mais oitenta
respostas dos controles. Nenhuma coleta foi repetida para remover a falha.

O parser final foi repetido sobre o arquivo versionável `../gui/measurements/`,
com os mesmos resultados dos brutos externos. `reobserve_archives.py` reabriu e
comparou os 64 pares bruto/arquivo de medição, 21 pares de logs das jornadas e
cinco respostas oficiais de origem. São conferências de bytes, distintas das
recomposições e reexecuções acima.

## Estados por critério

| AC | Método/inputs com papel | Resultado e limites | Estado observado/proposto |
|---|---|---|---|
| AC-01 | Inspeção mapa/sucessor (material), ADR/contratos (oráculo) | As sete P e treze Q conservam condição e sucessão; aprovação do mapa não aprova cláusulas | APPROVED preservado |
| AC-02 | Binding de fontes/locks canônicos (configuração/material), contratos e observação anterior (oráculo) | Produto não alterado; novas provas A/B/C não substituem os controles canônicos anteriores | APPROVED preservado |
| AC-03 | Preservação de produto e da observação nativa anterior (material/oráculo), bindings (configuração) | Jornada canônica permanece na observação anterior; candidato C avaliado separadamente | APPROVED preservado |
| AC-04 | Inspeção do resultado baseline preservado (material), ADR/AC-04 (oráculo) | Duas células X11 baseline continuam falhas; nenhum resultado C lhes é transferido | REJECTED preservado |
| AC-05 | Revisão das vinte cláusulas e documentos sucessores (material), GOV-05/workflow/ADR (oráculo) | Produto mantém Q08 reprovado e Q10 inconclusivo; experimento tem falha própria de equivalência | REJECTED sucessor |
| AC-06 | Origem canônica r2 (material), publicação/notice exatos (oráculo), lock canônico (configuração) | Notice de 0.14.0 não resolve notice de 0.14.1 | INCONCLUSIVE preservado |
| AC-07 | Grafo/advisories r2 e recomposição candidato (material), RustSec/ADR (oráculo), locks/features (configuração) | Revisão transitiva existe; Q10 agregado canônico continua limitado pelo notice | INCONCLUSIVE preservado |
| AC-08 | Raster/jornadas A/B/C (material), repaint/oráculo afim/foco (oráculo), variantes congeladas (configuração) | C herda clipping/transformação incorretos; igualdade de foco X11 também falha | REJECTED sucessor |
| AC-09 | Matriz candidata (material), ADR (oráculo), executáveis/células (configuração) | C 11/12: Wayland 200%900×700 responde em 120,925719 ms, acima de 120 ms | REJECTED sucessor |
| AC-10 | Mapa sucessor/documentos (material), GOV-05/ADR (oráculo), gates focados (configuração) | Conjunto obrigatório do produto não satisfeito; recomendação negativa não fecha F0 | REJECTED sucessor |
| AC-11 | Origem/grafo/notice (material), índice/objetos Git/advisories (oráculo), locks/features/patch (configuração) | Procedência experimental atribuível; freezes/notices conferidos e Cargo metadata reexecutada com igualdade exata A/B/C | APPROVED experimental |
| AC-12 | Código/testes/raster/jornadas (material), repaint/oráculo afim/foco (oráculo), A/B/C (configuração) | Falha de composição B/C comprovada por pixels e mecanismo; união não a resolve | REJECTED |
| AC-13 | Brutos/matriz/impacto (material), ADR (oráculo), corpus e freezes (configuração) | Doze células C e quatro controles A/B recompostos; onze C passam e a resposta Wayland excede limite | REJECTED |
| AC-14 | Este parecer, sucessor/spec/estado (material), GOV-05/workflow (oráculo), gates focados (configuração) | Recomendação negativa adequada, integração técnica/documental inspecionada; escritor registra hashes e últimos gates na seção 9 | APPROVED para entrega experimental negativa |

## Comandos e exits observados

Os caminhos abaixo são relativos à raiz do projeto. Métodos próprios usam
prefixo `sdd/tasks/FECHAMENTO-F0-20261201/r3/verification/`.

| Comando/método | Execução independente ou inspeção | Exit/resultado |
|---|---|---|
| `python3 reobserve_origin.py /tmp/ox-f0-r3-origin-iN6qcGOQ` | executado; objetos/bytes recompostos | 0 |
| `python3 reobserve_advisories.py` | executado; seleção/TOML/intervalos recompostos | 0 |
| `python3 reobserve_raster.py` | executado; contagens/bboxes de RGBA recompostas | 0 com regressão observada |
| `python3 reobserve_focus.py` | executado; PNG decodificados e RGB comparado | 0 com falha exata C observada |
| `python3 -B reobserve_impact.py` | executado; 161 fontes reconferidas | 0 |
| `python3 -B reobserve_candidate.py` | executado; freezes/notice/diffs/locks/features conferidos | 0 |
| `python3 -B replay_renderer.py` | executado; três testes reais e sessenta saídas novas | runner 0; testes A=0/B=101/C=0 |
| `python3 -B replay_metadata.py` | executado; Cargo metadata locked/offline A/B/C e locks pré/pós | 0/0/0; saídas byte a byte iguais |
| `python3 -B reobserve_archives.py` | executado; 64 medições, 21 logs de jornada e cinco respostas oficiais | 0 |
| `python3 -B reobserve_measurements.py sdd/tasks/FECHAMENTO-F0-20261201/r3/gui/measurements` | executado; parser próprio sobre arquivo persistente | 0; C 11/12 e quatro controles A/B reprovados |
| `x11_cell` de `reobserve_measurements.py` nas seis células C estáveis | executado por runpy, sem import de produtor | 0; 6/6 passam |
| `wayland_cell` de `reobserve_measurements.py` nas seis células C estáveis | executado por runpy, sem import de produtor | 0; 5/6 passam |
| `python3 sdd/tools/validate.py --root . --task FECHAMENTO-F0-20261201 --matrix` | executado após inspeção do alcance focal | 0 preliminar |
| Chamada direta `validate.spec_errors(Path("sdd/specs/f0-gate.md"))` sob `python3 -B` | executado; uma spec nomeada, sem enumeração de outras | 0 |
| Cargo update/build/check/Clippy/test workspace A/B/C, com locked/offline onde aplicável | logs preservados inspecionados; não repetidos pelo verificador | 0 |
| Cargo fmt all/check A/B/C | logs preservados inspecionados | 1/1/1, trecho instrumental herdado |
| Cargo offscreen bound A/B/C | logs preservados inspecionados | 0/101/0 |
| Cargo geometria C final e Clippy vendor C | código/logs preservados inspecionados | 0/0 |

As primeiras tentativas próprias de origem (título literal da licença) e de
nome de célula X11/arquivo individual de summary falharam por pressupostos do
método, corrigidos contra os inputs reais (o summary agregado persistente contém
os registros individuais); não foram falhas de produto. Uma advertência Python
de argumento posicional foi corrigida no parser próprio antes do replay final.
A primeira expectativa geométrica
do implementador também falhou e foi corrigida só em cfg(test). Os brutos e
limites dessas tentativas não são promovidos a passagem.

## Limites e conclusão

O archive e executáveis são descartáveis em caminhos externos identificados.
Reprodução futura depende de preservá-los ou de reaquisição/rebuild autorizados;
não se afirma reprodução offline inteira só do checkout. Metadados congelados,
assinatura e hashes não provam build hermético, segurança desconhecida, scanout
físico ou adequação universal de oráculos. Revisão visual anterior mantém seu
recorte, sem renovação por comparação técnica de raster.

A integração técnica da etapa 8 foi inspecionada: estados, papéis de inputs,
replays e limites coincidem com este parecer; spec, decisões abertas, sucessor
das vinte cláusulas e project atuais refletem as falhas. Q10 inicial é sucedido
por r2/r3 e não continua descrito como ausência de revisão transitiva. Q03 não
transfere a cobertura de produto próprio para patch terceiro ou fixtures.

O parecer está congelado para o escritor calcular os hashes e executar os
últimos gates de evidência/matriz, registrando comandos, exits e qualquer falha
na seção 9 da task. A conferência posterior desses resultados é comunicada sem
reescrever este input congelado; problema exige nova observação, sem renovar
hash silenciosamente. O gate estrutural preliminar e a spec focada já passaram,
mas não são apresentados como execução antecipada dos últimos gates.

Recomendação experimental: **INAPTO** por equivalência e orçamento. Nenhuma
correção adicional, promoção ou redução de critério foi executada. F0 permanece
incompleto e sujeito à auditoria posterior independente do mantenedor.
