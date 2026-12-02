# Revalidação do F0 após integração do D14

Este mapa sucede a observação do produto registrada na r5 de
`FECHAMENTO-F0-20261201`. As condições e os oráculos das vinte cláusulas estão
preservados no `clause-map.md` daquela task e no ADR de fronteira. A nova
observação usa o produto atual, incluindo a navegação e o SVG integrados na task
`NAVEGACAO-MARCA-20261201`.

A leitura nominal de 129 fontes/configurações da baseline original e 97 entradas
próprias do D14 está em `preflight/prior-source-bindings.json` e
`preflight/candidate-source-bindings.json`. As mudanças preexistentes incluem
manifest/lock, teste desktop e composição de navegação/marca. As fontes atuais
são a base da integração. Os resultados experimentais anteriores conservam seus
inputs e limites históricos.

Este mapa consolida os pareceres técnicos atuais. O aceite formal é o da seção 8
da task; a conclusão exige os gates focados registrados na seção 9. As condições,
oráculos e limites do contrato recuperado e do ADR F0 permanecem inalterados.
`verification/review.md` fornece o julgamento técnico; o parecer dos gates é
registrado separadamente para conservar seus bytes e a sequência de observação.

| Cláusula | Inputs e método atuais | Resultado e limites | Parecer técnico |
|---|---|---|---|
| F0-P01 | Fontes/toolchain, checks, coverage_replay, bridge, renderer e jornadas/matriz atuais | Build dev identificado; checks, cobertura alterada e controles/jornadas passam; doze células dentro dos limites | APPROVED |
| F0-P02 | ADR de risco, controls_replay e revisão Q10 atual | Efeitos negados e riscos de dependência observados/dispostos no envelope Linux de fixtures confiáveis; sem sandbox presumido | APPROVED |
| F0-P03 | Host/protocol/Runtime atuais e controls-independent.json | Host 5 e Runtime 4 próprios passaram: grants, framing/correlação, timeout, cancelamento, recolhimento e socket | APPROVED |
| F0-P04 | ADR F0-D2, Engine/Controller/UI/RecentStore e controles atuais | Reinício sem aprovação e adiamento durável observados; projetos recentes persistidos permanecem separados do histórico/aceite de tarefa | APPROVED |
| F0-P05 | Engine/Controller, controles próprios, mapa e vínculos de material/oráculo/configuração | Cinco estados, rejeição stale e precedentes preservados; registro final e gates da task completam a integração | APPROVED |
| F0-P06 | ADR de integração/versões, notices, sucessor documental e gates focados | Origem, manutenção e retorno revistos; observações anteriores preservadas. Distribuição e critérios documentais herdados não são reaceitos por este lote | APPROVED |
| F0-P07 | ADR F0-D3 e replay dos contratos locais atuais | Adiamentos explícitos e contratos limitados observados; sem aprovação de SDK, distribuição ou promessa de zero redesign | APPROVED |
| Q01 | Sete comandos em checks-*.json; checks-independent.json e bridge | Todos exit 0; oito warnings upstream atribuídos. Sete ignores desktop cobertos por seis jornadas e matriz; helper subprocess exercitado pelo pai. Inspeção Cargo distinta dos replays próprios | APPROVED |
| Q02 | renderer_replay, controls_replay e checks-tiny-skia | 21 renderer e 27 controles executados independentemente; 61 tiny-skia no log inspecionado. Sucesso/rejeição/cancelamento/recuperação e negativos preservados | APPROVED |
| Q03 | coverage_replay, dois LCOVs, pristine próprio e jornadas finais | 646/767 linhas alteradas (84,224%); produção 3536/5232. Convenções amplas e 121 mapeamentos sem hit explicitados; superfícies/texto críticos observados em GUI, sem alegar perfis gráficos | APPROVED |
| Q04 | Replay renderer, controles D12/D2, negativos D13 e foco atual | 20 RGBA,12 controles D2,16 metadados e12 SVG exatos. Guard/clip/dano/cor/fallback exercitados; retorno de foco zero e orçamento atual aprovado | APPROVED |
| Q05 | Fonte atual, parecer NAV no recorte Claro, SVG 12 e seis jornadas atuais | Explorer, estados/ações e marca atual observados; nenhum layout novo nesta integração. Não amplia o recorte visual anterior | APPROVED |
| Q06 | Matriz 12, jornadas X11/Wayland, teclado/foco e PPM/PNG integrais | Seis casos X11 e jornada Wayland passam; foco 1280×820 zero pixels RGB diferentes, PNGs iguais aos PPMs. Sem alegação de AT/WCAG ou plataformas externas | APPROVED |
| Q07 | Runtime/Host/Controller, controles de PID/reap/stale e jornadas atuais | Cancelamento real, recolhimento dos filhos diretos e integração gráfica observados. I/O cooperante; sem garantia sobre descendentes arbitrários | APPROVED |
| Q08 | backend_replay, matrix_replay e bridge dev | Backend/histórico passam. GUI 12/12:240 medidas,36 aquecimentos,36 janelas; X11 máx 98,351768 ms/68,863963 ms/40764 KiB; Wayland 68,526899 ms/48,122479 ms/55516 KiB; CPU 0% à resolução do contador | APPROVED |
| Q09 | Modelo de ameaças retido e controls_replay | Grants sem CALL, sentinela/marker, FIFO e preservação exercitados. Prova de efeitos negados no contrato de API; não é isolamento do SO | APPROVED |
| Q10 | graph/advisories/notices/inherited-notices/zune replays | Metadata 239;181 identidades/210 units;33 corpos/35 comparações;414 registros de notices. ttf-parser sob disposição F0 e rustybuzz inativo. Snapshot 2026-12-01, sem clearance de distribuição ou prova de soundness | APPROVED |
| Q11 | Host/protocolo/fixtures e controles atuais | Compatibilidade, autorização, correlação, cancelamento e cleanup observados; sem extrapolação a SDK geral | APPROVED |
| Q12 | Engine/Controller/UI e replay de reinício/limites | Histórico/aceite de tarefas voláteis comunicados; projetos recentes persistidos não são evidência durável de tarefa; novo Engine sem aprovação | APPROVED |
| Q13 | Parecer independente, replays/recomposições e vínculos/gates focados | Oráculos atuais adequados e negativos conservados; o parecer de gates e a seção 8 da task identificam o aceite registrado | APPROVED |

A matriz final mantém os limites 120 ms/125 ms/64 MiB/5%, com os mesmos aquecimentos,
amostras e janelas. A ponte dev foi recomposta por fonte, perfil, features e
binários; não se transfere o experimento r5. O harness nativo corrigido mudou
somente a seleção do executável/fixtures de cancelamento. Apps e coletor foram
copiados byte-idênticos. As jornadas anteriores permanecem como predecessoras,
sem aprovar o cancelamento canônico pelo vínculo compile-time insuficiente.

Q10 usa o snapshot RustSec retido. A cobertura de produção total não tem limiar
de 80%; o alvo alterado não substitui os controles críticos. As três convenções
são produção DA 3536/5232, DA com testes inline 5110/6811 e JSON histórico atual
5239/7034 versus 5318/7156 antes; não constituem comparação controlada de regressão.
Auditoria externa permanece sob custódia do mantenedor.
