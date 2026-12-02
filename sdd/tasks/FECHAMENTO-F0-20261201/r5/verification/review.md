# Parecer técnico independente r5 — T34

**D14 está APTO no envelope experimental medido. AC-19–22 APPROVED.**
A falha X11 de resposta foi corrigida no candidato congelado: a célula 200% e
900×700 mediu 102,326516 ms contra 120 ms. Todas as doze células passaram.
Isso qualifica a cópia experimental; não promove a configuração nem fecha F0.

## Independência e alcance

Contexto independente do implementador, sem subdelegação. Escrita somente em
verification/ e outputs nominais de replay autorizados. Não alterei implementação,
critérios, entradas dos gates ou registro da task. Não executei Git, downloads,
verificação completa, persistência ou acesso/enumeração vedados pela POL-11.
A separação é por instruções; não afirmo sandbox ou auditoria externa do mantenedor.

Lidos AGENTS, constituição/workflow/project, task e r5, spec F0, ADR F0 e decisões
abertas. Skills: software-testing, software-delivery, performance-engineering,
rust e observability-and-diagnostics; referências pertinentes de build, medição,
comparação, sinais/hipóteses e regressão visual. Nenhum parecer de layout foi renovado.

## Critérios e inputs com papel

| AC | Método executado e inputs | Resultado | Estado |
|---|---|---|---|
| AC-19 | Material: D12/D12P/D13 e fontes/frozen D14, brutos A/B e diagnóstico. Oráculo: código real dos guards, D12, ADR e parsers próprios. Configuração: 389 inputs, lock/toolchain, perfil dev experimental e coletor baseline | Perfil isolado e AA isolado continuaram reprovados. Diagnóstico recomposto e fonte localizam o trabalho de fill. D14 conserva o perfil explicitado e usa Source/memset somente no subconjunto opaco com máscara integralmente comprovada. Redução observada em frame e ação→pixel, sem atribuição CPU exclusiva | APPROVED |
| AC-20 | Material: renderer frozen, RGBA próprios, fontes de oráculos D2/D13, jornadas/foco e logs Cargo. Oráculo: replay19 e comparação de buffers inteiros; D2 para máscaras geradas válidas, D13 literal para fallback arbitrário. Configuração: artifact/font/strategy atuais | Replay próprio exit 0; dezenove testes, vinte RGBA iguais a D12, doze controles D2 e dezesseis metadados exatos. Jornadas X11/Wayland exit 0, foco X11 zero pixels RGB/delta zero. Checks Cargo finais exit 0 inspecionados; falhas anteriores preservadas | APPROVED |
| AC-21 | Material: quarenta arquivos nominais da matriz final. Oráculo: matrix_reduce.py/reduce_gui.py e ADR. Configuração: mesmo frozen e instrumentos, matriz original | Recomposição própria exit 0: 12/12, 240 amostras medidas, 36 aquecimentos, 36 janelas ociosas, sem descarte de medida válida. Todos os limites de resposta/frame/RSS/CPU satisfeitos | APPROVED |
| AC-22 | Material: entrega de 69 arquivos, fontes/frozen, patches/rebuild, grafo/impacto/notices e documentos finais. Oráculo: replays/recomposições próprios, GOV-05/workflow e gates focados | 389 inputs atuais, grafo de 213 pacotes, impacto de 129 fontes e seis fixtures conferidos. Patches encadeados e consolidados produzem bytes exatos. Entrega atribuída e recomendação experimental fundamentada. Gates focados do escritor e próprios pré-parecer exit 0 | APPROVED |
| AC-05 | Material: cláusulas r4/r5, spec, open-questions e project finais. Oráculo: ADR F0/GOV-05 e evidência de produto preservada | Q08 do produto continua reprovado e Q10 inconclusivo. O experimento aprovado não satisfaz o conjunto obrigatório do produto | REJECTED |
| AC-10 | Mesmo material documental e mapa por cláusula | Documentos distinguem autorização, execução, candidato e produto; F0 continua aberto e não autoriza persistência | REJECTED |
| AC-14 | Material r4 e sucessores documentais atuais. Oráculo: parecer/gates r4 preservados e workflow | Entrega experimental negativa r4 permanece reproduzível e fundamentada. Documentos atuais preservam os negativos e os limites, com gates atuais exit 0 | APPROVED |
| AC-18 | Material D12/r4 preservado e sucessores atuais. Oráculo: parecer r4/workflow | Correção funcional e entrega negativa D12 conservam sua atribuição. AC-17 continua REJECTED no perfil anterior; a r5 não renova essa medição | APPROVED |

## Observação do código e adequação dos oráculos

Os 389 inputs D14 e seus pre/post bindings foram conferidos nos caminhos explícitos.
Dois arquivos diferem de D13: engine.rs e f0_repaint.rs. Os outros 387 são iguais.
Desde D12, somente Cargo.toml, engine.rs e f0_repaint.rs diferem. O perfil dev
experimental aumenta iced_tiny_skia de opt-level 0 para 3; tiny-skia mantém 3 e app 0.
As linhas compiler-artifact normais, test=false, confirmam esses perfis e as mesmas
features de X11/Wayland/xtest da compilação nativa do controle. O renderer-test usa
opt-level 3. O target mutável posteriormente realocado não é confundido com o frozen.

D13 desliga AA somente para Color validada, raios normalizados zero, máscara Some,
escala uniforme positiva/translação finitas e bordas inteiras tanto nos bounds
físicos como no path efetivamente transformado. D14 exige adicionalmente alfa 1 e
LP, identidade/dimensões/bounds atuais da máscara e conferência de todos os bytes:
interior 255 e exterior 0. A prova é refeita em cada uso; não há cache da validação.
Depois pinta a interseção exata do retângulo físico com esse suporte, conservando
Paint, EvenOdd e omissões futuras. Borda/sombra mantêm Paints próprios com AA.

Inspecionei também o tiny-skia corrente: a ausência da máscara permite reduzir
SourceOver opaco a Source/memset. UniformColorCtx LP e to_color_u8 quantizam pelo
mesmo cálculo; máscara 255 conserva os canais LP e alfa 255 elimina o destino.
Isso sustenta o subconjunto opaco real, não uma generalização para HQ ou qualquer
Paint. O corpus preserva 390 negativos HQ junto aos limiares de arredondamento e
exige o fallback correspondente.

Os treze testes anteriores permanecem intactos; D13 acrescenta dois e D14 quatro.
O corpo draw_quad_reference D2 ficou byte-exato. O corpo D13 usado como referência
adversarial também é literal, mudando só a assinatura cfg(test). A referência
downstream compartilha o raster original; por isso as comparações dirigidas de
AA, máscara, cor/fase e omissões não foram substituídas pela referência do Engine.

Reexecutei no frozen a prova que encontra um pixel divergente entre D2 e D13 quando
um teste injeta mask[0]=255 fora do suporte. D14 fallback coincide integralmente
com D13 e não executa o ramo opaco. O consumidor público Renderer limpa/regenera a
máscara no início do frame. A limitação adversarial herdada permanece documentada;
D2 continua obrigatório para as máscaras geradas válidas e o fastpath.

As 167484 diferenças intermediárias do corpus opaco estão somente na união EXATA
dos clears futuros rasterizados. Todos os bytes externos coincidem e o buffer
final inteiro coincide. Sem omissões e no fallback de 33, o intermediário inteiro já
coincide. A corrupção deliberada de um pixel externo é rejeitada pelo oráculo.
Não foi introduzida tolerância final ou redução do domínio observado.

## Execuções e recomposições próprias

- candidate_sources.py D14 e bindings.py: fontes/manifests/frozen, deltas, referências
  literais e seis fixtures verificados, exit 0.
- patch_replay.py: cinco diffs encadeados e três consolidados D12→D14 aplicados
  estritamente em memória, com todos os bytes/contextos/contagens e snapshots
  finais conferidos, exit 0. Inclui todo cfg(test); não é rebuild independente.
- graph_profiles.py --variant D14: grafo Linux de 213 pacotes recomposto de metadata arquivado,
  com nomes/versões/arestas/kinds/targets/features/licenças iguais a D12, e perfis
  normais da compilação real conferidos, exit 0. Não reexecutei Cargo metadata.
- impact.py e delivery.py: 129 fontes backend, seis fixtures, notices e 69 arquivos
  nominais atuais da entrega conferidos, exit 0. Só Cargo.toml difere de D12 nessa
  camada, pelo override declarado. Não executei novo benchmark backend/histórico.
- contrast.py, diagnostic_reduce.py e critical.py: brutos recompostos por parsers
  próprios, com confronto posterior dos resumos e bindings, exit 0. Diagnóstico:
  126 marcadores e vinte frames pesados correlacionados, contagens/tempos de classes
  reconciliados. Estágios aninhados não foram somados como CPU exclusiva.
- replay_renderer.py --variant D14 --retry-home: execução direta do renderer-test
  frozen, exit 0 em aproximadamente 3,92 s; dezenove testes, vinte RGBA iguais a D12,
  doze controles previous/full/flattened iguais a D2 e dezesseis metadados exatos.
  Passaram também 19200 pares AA, 133 máscaras, 7680 casos de spans, limites 32/33,
  2560 configurações opacas, 2295 limiares RGB, tiling e negativos/fallbacks.
- journeys.py: quatorze arquivos arquivados, lançamentos vinculados ao artifact
  atual, três testes nativos X11, assertions Wayland e dois PPMs externos inteiros
  1280×820 conferidos, exit 0; retorno de foco: 0 pixels/delta 0. Não operei o GUI e
  não recompus os pixels Wayland independentemente.
- cargo_review.py: comandos/logs/exits e fonte Host::start inspecionados, exit 0.
  fmt/check/Clippy/metadata e workspace final passaram. Cargo foi executado pelo
  implementador; não o apresento como replay próprio. Ignorados nativos/helper
  permanecem explícitos e não são contados como aprovados pelo agregado.
- matrix_reduce.py: quarenta arquivos arquivados conferidos, doze células
  recompostas de raw logs/samples, com PID/geometria/tempo/frame, RSS e ticks/Hz/wall,
  exit 0. Resumos só foram confrontados depois da própria redução.

| Backend | Células | Resposta máxima | Frame máximo | RSS amostrado máximo | CPU ociosa |
|---|---:|---:|---:|---:|---|
| X11 via Xwayland | 6/6 | 102,326516 ms | 69,312662 ms | 40528 KiB | 18 janelas dentro de 5% |
| Wayland nativo | 6/6 | 67,986930 ms | 48,765254 ms | 55548 KiB | 18 janelas dentro de 5% |

As 36 janelas registraram 0% à resolução do contador do processo. Os máximos usam
240 amostras medidas; os 36 aquecimentos foram retidos e separados dessa população
pelo protocolo original. A sonda crítica separada D14 mediu 99,350330/66,389477 ms.
D12P e D13 reprovados permanecem registrados, sem substituir amostras por reruns.

## Gates e recuperação

Depois da primeira integração do escritor, executei preflight de 168 inputs de
arquivo vigentes e os três gates focados, todos exit 0: validate.py --root . --task
FECHAMENTO-F0-20261201 --matrix; sddtask.py evidence --task FECHAMENTO-F0-20261201
--check --require-all; e spec_errors somente de sdd/specs/f0-gate.md. Comandos,
exits e logs próprios estão em gates-pre-independent.json. Esses gates provam
coerência/bytes; não substituem os métodos de produto acima.

A integração deste parecer recebe check final separado, sem alterar este arquivo.
O resultado próprio dessa repetição é entregue em gates-final-independent.json.

Falhas preservadas: o primeiro parser próprio confundiu timestamps epoch e
stopwatch monotônico; foi corrigido sem alterar coleta/amostras. O primeiro replay
próprio parou por quota ao exportar RGBA em /tmp, com 18 testes passados e um export
incompleto. Wrapper exit1; o returncode do subprocess não foi persistido antes do
assert e permanece indisponível. Log/parcial foram mantidos e o replay em home
passou. O primeiro patch replay detectou diffs de entrega D14 obsoletos; os diffs
atuais foram recompostos pelo implementador e aplicam exatamente.

As falhas Cargo de quota e cinco falhas Host com TMPDIR longo também permanecem.
Inspecionei a construção do endereço Unix em Host::start e o contraste do mesmo
comando/fonte/incremental desativado: com o prefixo de 86 bytes falha InvalidInput; com /tmp
os cinco casos passam no workspace completo. Não se corrigiu o Host nem se alegou
suporte ao TMPDIR longo. As primeiras jornadas interrompidas por quota/SIGBUS
foram preservadas pela raiz; os lançamentos finais usam os mesmos frozen.

## Limites e recomendação

O contraste é sequencial, sem ensaio randomizado ou inferência de significância.
Timings diagnósticos incluem escalonamento/instrumentação; não são CPU exclusiva.
X11 conserva a tolerância temporal preexistente de 2 ms. Frame é retorno do cliente,
RSS é amostrado e captura é em sessões privadas/nested; não há scanout físico,
garantia universal ou nova matriz de suporte. Não renovei revisão visual de layout.

Fontes/configuração/comandos são reproduzíveis no escopo conferido; não houve
rebuild independente byte-idêntico. Fontes/frozen/PPMs externos precisam conservar
os caminhos nominais. Conferir somente manifests não recompõe seus comandos nem
verifica automaticamente os bytes externos numa retomada. Materiais e oráculos
nominais estão identificados em inputs-essential.md e nos manifests próprios.

Notices do candidato são byte-iguais ao D12 qualificado; não fiz nova revisão online
de advisories ou parecer legal. O notice canônico 0.14.1 continua inconclusivo.
Recomendo aceitar a correção experimental D14 no envelope observado. Promoção,
fechamento F0, auditoria externa e ensaios de persistência continuam separados.
