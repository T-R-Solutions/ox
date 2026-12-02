# T34 — observações independentes antes dos gates finais

Contexto independente do implementador. Escrita somente em verification/ e nos
outputs de replay nominais autorizados. Sem Git, downloads, promoção, persistência,
subdelegação ou acesso vedado. Separação por instruções, sem alegação de sandbox.

As observações abaixo já foram executadas. Gates documentais finais ainda não foram
executados pelo verificador; review.md será gravado após os gates do escritor.

| AC | Método e inputs com papel | Resultado observado | Estado atual |
|---|---|---|---|
| AC-19 | Material: controles D12/D12P/D13, fonte/frozen D14, contraste e diagnóstico arquivados. Oráculo: ADR F0, fonte dos guards e parsers próprios. Configuração: 389 inputs por candidato, pins/lock, perfil dev experimental e coletor baseline | Perfil isolado e AA isolado falharam. Diagnóstico recomposto localizou fills; source review confirma a redução SourceOver opaco→Source/memset somente após prova integral da máscara. D14 crítico 99,350330/66,389477 ms; matriz crítica 102,326516/69,312662 ms resposta/frame. Diferença de perfil explícita; nenhuma atribuição CPU exclusiva | APPROVED |
| AC-20 | Material: renderer frozen, vinte RGBA próprios, fontes/oráculos D2/D13, jornadas e logs Cargo. Oráculo: replay19, buffers inteiros, referência D2 para máscaras geradas e D13 literal para fallback arbitrário. Configuração: font/strategy/perfil e artifact atuais | Replay próprio exit0: dezenove testes, vinte RGBA iguais a D12 e doze controles D2, dezesseis metadados sem diferenças. Jornadas X11/Wayland exit0; foco X11 1280×820, zero pixels RGB e delta zero. fmt/check/Clippy/metadata e sucessor workspace exit0 inspecionados. Negativos de quota, TMPDIR e máscara adversarial preservados | APPROVED |
| AC-21 | Material: quarenta arquivos da matriz final. Oráculo: matrix_reduce.py/reduce_gui.py e limites ADR. Configuração: mesmo frozen, fixtures/instrumentos e doze células originais | Recomposição própria exit0: 12/12, 240 medidas, 36 aquecimentos, 36 janelas ociosas. Máximos X11 102,326516 ms/69,312662 ms/40528 KiB; Wayland 67,986930 ms/48,765254 ms/55548 KiB. CPU medida 0% em todas as janelas, à resolução do contador. Nenhuma medida válida descartada | APPROVED |
| AC-22 | Material: entrega69, reconstrução, patches, fontes/frozen, impacto, notices e documentos finais. Oráculo: parsers próprios, replay de patches, GOV-05/workflow e gates focados. Configuração: perfil experimental identificado | 389 inputs atuais, grafo213, 129 fontes backend e seis fixtures conferidos; notices iguais ao D12 qualificado. Cinco deltas em cadeia e três consolidados D12→D14 produzem bytes exatos, incluindo cfg(test). Entrega experimental fundamentada; fontes/binários canônicos inalterados. Falta somente integrar e observar gates finais | UNVERIFIED |
| AC-05 | Material: cláusulas r4/r5, spec, open-questions e project finais. Oráculo: ADR F0/GOV-05 | Documentos distinguem 12 células aprovadas do candidato e falhas/notice do produto canônico. Q08 produto REJECTED e Q10 INCONCLUSIVE continuam impedindo fechamento F0 | REJECTED |
| AC-10 | Mesmo material documental, com vereditos por cláusula | Conjunto obrigatório do produto continua insatisfeito; nenhum resultado experimental foi transferido ao produto ou à persistência | REJECTED |
| AC-14 | Material r4 preservado e sucessores documentais atuais. Oráculo: parecer r4 e workflow | Conteúdo documental coerente preserva a entrega experimental negativa r4. Aprovação histórica não foi apagada. Reobservação sucessora aguarda somente os gates atuais | UNVERIFIED |
| AC-18 | Mesmo material r4 e sucessores atuais, com patches/bindings r4 preservados | Entrega r4 e reprovação AC-17 permanecem atribuídas ao D12/perfil anterior; D14 não renova essa medição. Reobservação sucessora aguarda somente os gates atuais | UNVERIFIED |

## Métodos próprios executados

- bindings.py, candidate_sources.py D14: fontes nos caminhos explícitos dos manifests,
  pre/post, deltas e frozen atuais; seis fixtures e corpos de referência exatos.
- graph_profiles.py --variant D14: grafo Linux de metadata recomposto e perfis normais
  não-test da compilação nativa comparados com D12; renderer 0→3, tiny-skia3/app0.
  Não executei Cargo metadata nem rebuild independente.
- patch_replay.py: aplicação estrita em memória dos cinco diffs em cadeia e dos
  três consolidados D12→D14, com comparação de todos os bytes finais e snapshots.
- impact.py e delivery.py: 129 fontes, seis fixtures, notices e 69 arquivos da entrega
  confrontados com bytes atuais, no escopo nominal.
- contrast.py, diagnostic_reduce.py, critical.py, matrix_reduce.py: parsers próprios
  dos brutos, sem confiar inicialmente nos máximos dos resumos; confronto posterior
  com os resumos e os bindings. Todos os comandos finais saíram 0.
- replay_renderer.py --variant D14 --retry-home: execução direta do frozen, exit0,
  cerca de 3,92 s, fonte/font/binário conservados e outputs próprios abaixo de 1 MiB
  por arquivo. Original13 + dois testes D13 + quatro testes D14.
- journeys.py: quatorze arquivos arquivados conferidos, PPMs externos inteiros
  decodificados/comparados e assertions/identidades de jornadas inspecionadas, exit0.
- cargo_review.py: comandos/exits/logs e fonte do Host examinados, exit0. Cargo e GUI
  foram executados pelo implementador/raiz; não os apresento como replays próprios.

## Negativos, domínios e limites

A primeira versão do parser próprio falhou ao tratar timestamps epoch como o
stopwatch monotônico; foi corrigida sem alterar coleta ou amostras. O primeiro
replay próprio D14 terminou com wrapper exit1 por quota ao exportar RGBA em /tmp:
dezoito testes passaram e um export ficou incompleto. O returncode do subprocess
não foi persistido antes do assert e está indisponível. Log/parcial foram mantidos;
o replay no filesystem home passou. O primeiro patch replay também detectou diffs
D14 obsoletos; o implementador os recompôs e o replay atual é byte-exato.

O negativo externo mask[0]=255 é herdado: corpo literal D13 difere de D2 em um pixel,
D14 fallback coincide integralmente com D13 e o ramo novo não atua. Reexecutei esse
controle no frozen final. D2 continua obrigatório para máscaras geradas válidas.
O corpus preserva 390 negativos HQ, prova de fallback e comparação final inteira.
As 167484 diferenças intermediárias estão somente na união rasterizada exata de
clears futuros e desaparecem após esses clears; não há tolerância final nova.

O contraste é sequencial e o diagnóstico usa tempos wall-clock aninhados, sem
CPU exclusiva, ensaio randomizado ou inferência de significância. As 240 amostras
medidas definem os máximos; os 36 aquecimentos foram retidos e separados dessa
população pelo protocolo original. Frame é
retorno do cliente; RSS é amostrado. X11 conserva a tolerância preexistente de 2 ms
na correlação temporal. Não há observação de scanout físico ou suporte universal.

Não operei o GUI nem recompus pixels Wayland independentemente: inspecionei seus
brutos/assertions. Não renovei parecer de layout nem porcentagem de cobertura.
Backend/histórico mantêm seu recorte anterior por impacto; não foram medidos de novo.
Não houve nova revisão online de advisories ou parecer legal. O notice canônico
0.14.1, a decisão de promoção e o fechamento F0 continuam separados.
