# Contrato de configuração e barreiras para revisão

Este contrato reúne o desenho histórico exato em
`historical/configuration.md`, sua revisão em
`historical/successor/review.md` e os oráculos preservados do pacote T009.
`configuration-origin.json` identifica o blob histórico por conteúdo.
O conjunto segue para revisão independente junto com as fixtures neutras.

A preparação congela o contrato, os oráculos e os pontos de observação planejados.
A implementação experimental vinculará esses pontos às operações reais e
observará os valores efetivos antes dos ensaios dependentes. A revisão de
prontidão considera as condições que podem ser demonstradas nesta etapa.

O protocolo histórico define o lease de escritor pelo inode permanente de
`writer.lock`, comparação integral de payload para IDs repetidos, observações
imutáveis, validação de referências, recuperação preservando bytes, rejeição de
schema incompatível, migração recuperável e backup de um corte lógico fixado.
As duas alternativas usam os mesmos IDs, corpus, limites, expectativas e
contadores externos.

Para SQLite, o desenho mantém payloads dentro da transação, constraints de
identidade/referência, BEGIN IMMEDIATE/COMMIT, DELETE/FULL, foreign_keys=ON,
busy_timeout=0 e loading de extensões desabilitado. A implementação observará
versão/source_id, compile_options e PRAGMAs antes de admitir efeitos. O check
offline atual demonstra compilabilidade do conjunto pinado.

Para snapshots, o formato v1 preserva JSON canônico sem chaves duplicadas,
gerações imutáveis, payloads com tamanho/hash, seletores CURRENT/PREVIOUS e
staging próprio. A publicação valida e sincroniza arquivos e diretório da geração.
Ao mover a geração de staging para generations, sincroniza **os dois diretórios
pais**, conforme a correção da revisão sucessora. PREVIOUS e CURRENT usam arquivo
temporário, sync, rename no mesmo diretório e sync do diretório raiz antes da
resposta. Essa ordem integra o desenho a ser implementado e observado.

| Corte lógico E02 | SQLite planejado | Snapshots planejados | Oráculo externo |
|---|---|---|---|
| B0 | Antes de admitir transação de intent | Antes de publicar geração de intent | Intent novo 0, observação nova 0, efeito 0. |
| B1 | Após intent COMMIT e confirmação observada | Após seleção durável da geração de intent e confirmação observada | Intent 1, observação 0, efeito 0; retomada não relança efeito. |
| B2 | Depois do efeito real, antes da observação | Depois do efeito real, antes da geração de observação | Intent 1, efeito 1, observação 0; supervisor já conferiu o efeito. |
| B3 | Imediatamente antes de COMMIT da observação | Antes da publicação final do seletor da observação | Observação completa 0 ou 1; efeito permanece 1. |
| B4 | COMMIT da observação retornou sucesso, resposta ainda retida | Publicação e sync final do seletor retornaram sucesso, resposta ainda retida | Observação completa 1, confirmação externa de observação 0, efeito 1. |
| B5 | Resposta de observação recebida e registrada pelo supervisor | Resposta de observação recebida e registrada pelo supervisor | Observação completa 1, confirmação externa 1, efeito 1. |

Em B4 prevalece a fronteira concreta de sucesso interno descrita no JSON de
expectativas. A prosa histórica mais ampla está preservada e sua divergência
consta em `report.md`. Falha ou resultado incerto do próprio
commit deve receber o corte correspondente, evitando rotular uma tentativa
inconclusiva como B4.

O supervisor neutro observa READY antes de ADMIT e EFFECT após o arquivo real.
Ele demonstra o transporte das barreiras de efeito e o contador externo. As
barreiras de intent/observação serão ligadas ao candidato experimental. A
confirmação de efeito observada pela fixture permanece distinta da confirmação
de commit.

| Família | Pontos a ligar à implementação antes dos ensaios |
|---|---|
| E03 | SQLite nas operações físicas controladas de escrita; snapshots em escrita, sync e seleção. Corrupção/truncamento atingem estruturas lógicas correspondentes em cópias próprias. |
| E05 | Antes do backup de migração, durante escrita do destino, antes da publicação e depois da publicação antes da resposta. |
| E06 | Fixação do corte e pausa após o primeiro trecho copiado, permitindo avanço do escritor antes da restauração em processo novo. |
| E07 | Admissão e erro antes de efeito, incluindo os dois vetores concretos de 128 MiB/128 MiB+1. Readback/configuração, deadlines e shell gráfico seguem o contrato comum. |
| E08 | Duas requisições simultâneas de lease, morte do dono, repetição do ID/payload, conflito e consulta após perda de resposta. |

As 54 variantes e condições por corpus permanecem em `cases.json`. O mapa
registra as células ainda sem execução. E01 e E04 usam as entidades e tabelas
independentes já preservadas. A revisão confrontará o corpus atual com o binário
neutro e seus manifestos. Mudanças nas interfaces, corpus ou oráculos exigem
revisão dos inputs afetados antes dos ensaios.

A condição material atual inclui obter notice aplicável a iced_tiny_skia
0.14.1. O fechamento F0 e a revisão prévia do pacote condicionam o início dos
ensaios. As observações de hooks físicos e configurações efetivas integrarão a
execução experimental posterior.
