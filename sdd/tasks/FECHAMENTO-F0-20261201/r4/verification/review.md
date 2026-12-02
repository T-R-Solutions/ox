# Parecer técnico independente r4 — T-27

**Parecer final independente do recorte experimental D12.**

D12 preserva a composição e as funções nos cenários reobservados, mas é **INAPTO
para satisfazer o orçamento F0**: X11 200%/900×700 teve resposta máxima de
131,866483 ms no diagnóstico e 135,395624 ms na matriz, acima de 120 ms. As duas
observações válidas permanecem no resultado. A correção é experimental em cópia
descartável; não promove versão, patch ou resultados ao produto canônico.

## Independência, escopo e inputs

Contexto independente do implementador, sem subdelegação. Escrita exclusiva em
`r4/verification/` e diretórios externos nominais autorizados para replay. Não
foram alterados implementação, critérios, entradas do gate ou registro da task.
Nenhuma varredura global, conteúdo POL-11, download, Git mutável ou verificação
completa foi acionado. A separação é por instruções, sem alegação de sandbox.

Lidos AGENTS, constitution/workflow/project, task e critérios r4, spec f0-gate,
ADR F0, sucessão de cláusulas, decisões abertas e skills software-testing, rust
e performance-engineering. Método e evolução das inspeções estão em
preparation.md, pre-review.md, pre-review-d2.md, optimization-review.md e
pre-review-d8.md. Nenhum parecer visual de layout foi renovado.

| Grupo | Material | Oráculo/configuração |
|---|---|---|
| Origem | Archive 0.14.0 e respostas oficiais preservadas em r3/origin; archive tiny-skia 0.11.4 qualificado no lock | Índice, blobs Git, manifests e notices exatos; leitura offline, sem assinatura/rede nova |
| Fonte e entrega | D12-artifact, pre/post-build-inputs, delivery/rebuild, cinco diffs consolidados e fontes nominais D12 | Archives pristine, invariantes de composição, pins e perfil dev/tiny-skia opt-level=3 |
| Raster | Fixtures reais D2/D12, RGBA r3/D2/D12, binário renderer frozen e font fixture identificada | Geometria explícita, repaint original, buffers/máscaras integrais, sem tolerância |
| Grafo/impacto | Metadata D2 e replay próprio D12, 129 fontes, seis fixtures e exemplos reais | Nós/arestas/kinds/targets/features/licenças; caminhos efetivamente medidos |
| GUI | Brutos e arquivos D12 de diagnóstico, jornadas e matriz; PPM de foco | ADR F0, oráculos nativos existentes e igualdade exata de retorno de foco |
| Estado | r4/clause-successor, spec, open-questions e project | GOV-05/workflow; experimento separado do produto e dos gates do escritor |

## Observação do código e adequação dos oráculos

Foram examinados os fontes reais, seus consumidores e os testes; a aprovação
funcional não vem do relato do implementador ou de digests. A correção conserva
bounds locais de grupos/cache e aplica transformação/escala uma vez. O clip de
texto e a invalidação quando só transformação/clip do Item mudam são tratados.
A falha inicial de dano vazio foi identificada por inspeção independente;
dezesseis casos negativos registraram 432–3872 pixels divergentes e passaram
após a correção. Esses negativos e os afins r3 foram preservados.

O algoritmo final mantém as regiões, sua ordem, clears Source, escolha Some/None,
paths, shader, varredura e coverage. Omite apenas fills transparentes após validar
Paint, ou output comprovadamente sobrescrito por clear posterior. O suporte do
clear é medido pelo raster original; Some limita o alcance pela máscara real e
None usa bounds físicos do path com halo conservador. A cobertura de uniões é
verificada por subtração de retângulos, sem soma de áreas.

O opt-in tiny-skia atua após coverage nos três destinos do blitter; conserva
memset, AAMaskCtx shift/stride e origens absolutas. O clip atual só pode omitir
mask-zero em Some/SourceOver. Blocos sobreviventes mantêm fase relativa de 16
pixels, compatível com HQ8/LP16 e o tail original. A poda futura alinha para
dentro; bandas Y e intervalos X deixam complementos disjuntos. Capacidades
32/66 usam try_push e fallback antes da primeira escrita; 33 exclusões retêm
as escritas anteriores ao clear. Tiler conserva o caminho padrão.

A referência Renderer draw_grouped compartilha o Engine corrente e, portanto,
isola a poda futura. Ela não foi usada sozinha para aceitar a composição. O
oráculo direto compara fill_path padrão com a API composta, incluindo clip e
exclusões juntos; a referência de quad é o corpo D2 integral, conferido por
extração própria. A geometria pré-transformada usa coordenadas explícitas.

## Execuções e recomposições próprias

`replay_d12.py`, exit 0, executou o renderer-test **frozen D12** com font e
estratégia do artifact e output próprio `/tmp/ox-f0-r4-verify-D12/rendered`.
Treze testes passaram em aproximadamente 3,27 s:

- Afim/cache/texto nas quatro escalas e dezesseis transições de metadados.
- AA fracionário, oito topologias reais normal/reversa e dois casos de ordem
  full/fracionário, com igualdade do buffer inteiro e 44 fills inteiros podados.
- Cento e trinta e três suportes confrontados com cada byte da máscara.
- 7.680 casos conjugados de pipeline: HQ/LP, AA, duas FillRules, Some/None,
  shaders, formas, fases e larguras dirigidas. Em 7.488 casos os bytes antes
  dos clears mudam; depois deles todos coincidem. Tiler também foi exercitado.
- Quarenta e oito casos contra quad D2 com alpha 0/-0/0,0039, borda/sombra e
  Some/None; limites 32/33 e rejeição de cor NaN preservada.

Vinte novos RGBA coincidiram byte a byte com o arquivo D12. Nas quatro escalas,
full/grouped/flattened/union coincidem. Doze controles full/flattened/previous
também coincidem com os RGBA D2 preservados. O binário e a font fixture ficaram
idênticos antes/depois. Isso é replay real, **sem rebuild independente**.

`metadata_d12.py`, exit 0, reexecutou Cargo metadata Linux locked/offline:
213 pacotes, mesmas arestas/kinds/targets/features/licenças de D2, com as fontes
locais dos dois renderizadores identificadas. O lock ficou byte a byte igual
antes/depois. Não houve nova revisão online de advisories; a exceção ttf-parser
e os limites da seleção anterior permanecem.

`origin.py` recompôs archive 0.14.0 contra índice, onze fontes/manifesto contra
blobs oficiais, dez dependências/features e a herança do notice MIT. Nesta r4
não foram reconstruídas as árvores completas nem verificadas assinaturas.
`d12_source.py` conferiu os 190 membros tiny-skia contra archive/checksum do
lock qualificado e LICENSE BSD-3-Clause. Só painter.rs e pipeline/blitter.rs
diferem; o corpo do scanner default coincide após normalizar apenas setters e
encadeamento da recursão. O corpo de quad de referência coincide com D2.

`patches.py`, exit 0 final, verificou os 35 arquivos de delivery e aplicou por
parser próprio os cinco diffs consolidados aos archives, estritamente por
contexto e contagens de hunk, em memória. Os resultados coincidem integralmente
com lib/layer/engine e painter/blitter D12. Não houve extração, mutação ou build.
O primeiro ensaio corrigiu apenas a resolução de paths relativos do checker,
antes de qualquer leitura fora do escopo. O primeiro ensaio do extrator anterior
D5 selecionara a facade Pixmap; foi corrigido para a implementação real.

`final_bindings.py`, exit 0, conferiu 389 fontes pre/post/current e os executáveis
app/native/renderer/coletor e sete bins. Recomparou 129 pares de fontes de backend:
126 iguais; os três deltas são patch Cargo, lock e formatação já inspecionada de
width/height em desktop.rs. Seis fixtures são byte a byte iguais à baseline D.
Os exemplos f0_measure/history_measure reais foram lidos: o primeiro mede
Controller/Runtime/Engine sem instanciar renderer nesse loop; o segundo alcança
somente ox-verification no grafo. Isso justifica preservar o corpus anterior por
impacto, **sem novo benchmark e sem excluir todo efeito possível de build/linker**.

Build/fmt/check/Clippy/workspace/native-compile/renderer-compile foram inspecionados
nos JSONs/logs do produtor, todos exit 0; workspace registra 106 testes passando,
zero falhas e sete nativos ignorados. Esses ignores não aprovam as jornadas.
Não foram reexecutados esses comandos de compilação pelo verificador. Replays
efetivos foram D8 e D12; scripts preparados D5/D6/D10/D11 não foram executados.

## Jornadas e orçamento

`D12-journeys-independent.json` resulta de conferência própria de dezoito pares
arquivo/bruto, inspeção dos três testes X11 e da confirmação física de Shift.
Os dois PPM 1280×820 foram decodificados e comparados integralmente: **zero pixels
RGB diferentes, delta máximo zero**. As asserções Wayland de teclado, projeto,
sentinel, tarefa, invalidação e cancelamento/reap foram inspecionadas no launcher.
O verificador não operou a GUI nem recompôs essas imagens Wayland separadamente.

Os diagnósticos D12 foram recompostos dos brutos por parsers próprios:

| Célula crítica 200%, 900×700 | Resposta máxima | Frame máximo | RSS máximo |
|---|---:|---:|---:|
| X11 diagnóstico | 131,866483 ms | 101,236672 ms | 40712 KiB |
| Wayland diagnóstico | 75,805542 ms | 49,156658 ms | 55744 KiB |
| X11 matriz | 135,395624 ms | 101,195720 ms | 40708 KiB |
| Wayland matriz | 74,704720 ms | 52,551099 ms | 55852 KiB |

`D12-matrix-independent.json` recompõe as doze células: X11 5/6 e Wayland 6/6,
total **11/12**. São 240 medidas, 36 warmups, 36 janelas CPU ≥10 s e 240 intervalos
correlacionados. Todos os limites de frame, RSS e CPU passaram; a resposta X11
200%/900×700 falhou. Os seis coletores X11 saíram 0; seu launcher saiu 1 por limite.
O launcher Wayland saiu 0. Todos os frames correlacionados registram sucesso.
Duas linhas de startup Wayland não constituem amostras medidas e permanecem nos
brutos; nenhuma amostra válida foi descartada. Os quarenta pares de arquivos
brutos/arquivados coincidem integralmente em `D12-matrix-archive-independent.json`.

Os métodos próprios verificam contagens, identidade PID/geometria, correlação de
intervalos, máximos de resposta/frame/RSS e CPU por ticks/Hz/wall. Wayland também
tem resposta recomputada dos timestamps monotônicos. Não se trata de replay GUI
ou scanout físico: são sessões aninhadas, resposta inclui input/captura/observer,
RSS é amostrado e frame é retorno do cliente. Ganhos entre pilotos sequenciais
são descritivos, sem ensaio alternado de variabilidade ou alegação universal.

## Estados por critério

| AC | Método/material e resultado observado | Estado independente |
|---|---|---|
| AC-05 | Mapa/spec/estado contra ADR/workflow; Q08 e Q10 do produto continuam sem satisfação | REJECTED |
| AC-08 | Fonte/testes/raster/jornadas D12 contra geometria, baseline vinculada e contratos; preservação no recorte observado | APPROVED — sucessor experimental D12 |
| AC-09 | Brutos D12 contra limites ADR; resposta X11 excede 120 ms | REJECTED |
| AC-10 | Vinte cláusulas e documentos; critérios obrigatórios de produto não estão todos aprovados | REJECTED |
| AC-11 | Origem/notices/grafo/risco e patches próprios recompostos; sem promoção ou notice canônico inferido | APPROVED — experimental |
| AC-12 | Compilação inspecionada, replay e comparação D12/D2/negativos r3, jornadas atuais; preservação demonstrada nos cenários exercitados | APPROVED — sucessor D12 |
| AC-13 | Mesmo orçamento obrigatório, diagnóstico e matriz X11 reprovados | REJECTED |
| AC-14 | Entrega/patches/bindings, gates focados reexecutados e parecer independente sustentam recomendação negativa, distinguindo produto | APPROVED — entrega experimental negativa |
| AC-15 | Geometria explícita com cache/texto e RGBA exatos nas quatro escalas; negativos anteriores mantidos | APPROVED |
| AC-16 | Raster/máscaras/ordem, adversários AA, alpha e jornadas atuais; foco X11 exato | APPROVED |
| AC-17 | Candidato frozen excede resposta X11; não há substituição da falha por observações posteriores | REJECTED |
| AC-18 | Archives/notices, cinco patches reproduzidos, 389 bindings, grafo/replay, impacto, gates focados e parecer sustentam inaptidão orçamentária | APPROVED — entrega experimental negativa |

A/B/C e pilotos anteriores conservam seus resultados históricos; nenhuma linha
antiga foi convertida em aprovação. Critérios canônicos não reobservados conservam
seu recorte anterior. As aprovações funcionais acima valem para os inputs D12 e
seu corpus, sem porcentagem de cobertura nova ou aprovação integral do renderer/UI.

## Integração e limites de entrega

Spec, open-questions, clause-successor e project finais r4 foram confrontados com
as observações; não transferem aptidão ao produto nem relaxam limites. Preservam
F0 aberto, a falta de promoção e a pendência do notice canônico.

Após inspecionar os consumidores `sdd/tools/sddtask.py` e `sdd/tools/validate.py`,
foram reexecutados independentemente os três gates focados, todos exit 0:

- `sddtask.py evidence --root . --task FECHAMENTO-F0-20261201 --check --require-all`:
  zero problemas em 179 verificações, próximo input livre I-162.
- `validate.py --root . --task FECHAMENTO-F0-20261201 --matrix`: estrutura e
  coerência da task nomeada, dezoito requisitos mapeados.
- `validate.spec_errors(Path("sdd/specs/f0-gate.md"))`: lista de erros vazia.

Comandos, exits, escopo e logs estão em `gates-independent.json` e
`gate-{evidence,matrix,spec}-independent.log`. Só foram lidos a task nomeada,
seus inputs explicitamente referenciados, os caminhos estruturais exigidos e a
spec nomeada; nenhum modo global ou `evidence --write` foi executado pelo
verificador. O `git diff --check` limitado aos quatro documentos, exit 0, foi
inspecionado no registro do escritor, sem reexecução Git por este papel. Esses
gates verificam bytes e coerência declarada; as derivações de runtime foram
recompostas separadamente acima. A inserção do parecer como novo input e o
último check após a integração pertencem ao escritor; não são alegados como já
executados neste parecer.

Archives, binários grandes, cache e fontes externas são requisitos de reprodução
identificados em manifestos. Aplicar diffs e conferir bytes não equivale a novo
benchmark ou rebuild a partir somente do checkout. Nenhuma decisão de promoção,
distribuição, storage ou nova exceção foi tomada. F0 continua aberto.
