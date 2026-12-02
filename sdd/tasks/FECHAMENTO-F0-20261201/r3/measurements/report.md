# Recomposição das medições r3

As execuções GUI pertencem à raiz. Este diretório recompõe os marcadores quantitativos e seus hashes; não realiza GUI nem concede aceite. As falhas funcionais/visuais de AC-12 continuam independentes de um tempo favorável.

`python3 -B summarize.py C-x11 /tmp/ox-f0-r3-gui-bFCjJJtX/C-x11-matrix/x11-matrix/summary.json`: exit 0. `C-x11-summary.json` vincula cada raw.log/app-stderr.log estável por SHA-256, correlaciona frames por PID/janela temporal e confere máximos com o summary original.

| Lote | Células | Medições por célula | Resposta máxima | Frame cliente máximo | RSS máximo | CPU por janela |
|---|---:|---|---:|---:|---:|---:|
| C X11 | 6 | 3 warmups + 20 amostras + 3 janelas de 10s | 94,834116 ms | 61,087881 ms | 40672 KiB | 0% |
| C Wayland | 6 | 3 warmups + 20 amostras + 3 janelas de 10s | **120,925719 ms** | 99,174054 ms | 55620 KiB | 0% |

Os limites quantitativos conferidos passam nas seis células C X11 e em cinco Wayland: **11/12 células**. A observação válida Wayland 200%/900×700 tem 20 respostas e 20 correlações de frame, mas a resposta máxima **120,925719 ms excede 120 ms**. A célula não foi omitida, substituída ou invalidada por reprovar. A coleta Wayland terminou exit 0 e seu sumarizador de orçamento retornou 1; a recomposição `summarize_wayland.py` retorna 0 por concluir o cálculo e grava `passed=false` em `C-wayland-summary.json`.

`python3 -B summarize_wayland.py /tmp/ox-f0-r3-gui-bFCjJJtX/C-wayland-budget.json /tmp/ox-f0-r3-gui-bFCjJJtX/C-wayland-matrix/wayland-matrix`: exit 0. A recomposição usa os timestamps monotônicos de samples.json, frames de client.log por PID/janela temporal, amostras RSS e ticks/janelas CPU; os valores coincidem com o orçamento da raiz.

Após o arquivo da raiz, os quatro sumarizadores foram repetidos sobre os caminhos canônicos `../gui/measurements/`, com os mesmos resultados. Os JSONs deste diretório vinculam agora esses arquivos arquivados por SHA-256. `aggregate.py` confere os 64 membros nomeados no manifesto da raiz, sem descoberta de outros caminhos, e grava `final-summary.json`.

Controles contemporâneos, mesma instrumentação/perfil, três warmups e vinte amostras em cada célula crítica:

| Célula X11 | A resposta / frame | B resposta / frame | C resposta / frame |
|---|---:|---:|---:|
| 150% 900×700 | 122,087471 / 105,705764 ms | 133,768501 / 116,684642 ms | 63,664884 / 41,689518 ms |
| 200% 900×700 | 212,148060 / 186,072476 ms | 208,393763 / 174,495697 ms | 94,834116 / 61,087881 ms |

As coletas A/B encerraram exit 0, mas ambas excedem o orçamento nas duas células críticas. Todos os controles mantiveram RSS≤64MiB e CPU≤5% nas três janelas por célula. C melhora os tempos observados nessas células, porém sua matriz completa contém a falha Wayland acima. C tem 240 amostras medidas, 36 warmups e 36 janelas ociosas, sem célula ausente. Os controles somam outras 80 amostras e não substituem a matriz de C. A ordem sequencial evita concorrência de builds; uma rodada por célula com essas repetições não fundamenta um intervalo de confiança nem ganho universal.

T-18 concluído como entrega de **resultado negativo**: os limites GUI completos não passam. Além disso, as falhas afins/offscreen e de teclado reportadas pela raiz impedem equivalência, mesmo diante do ganho quantitativo X11. O candidato não é apto à promoção; o produto canônico permanece sem alteração.

O script é independente do parser do coletor, mas usa seus marcadores brutos de instrumentação; não reavalia sozinho geometria/input/capturas, sobrecarga instrumental nem equivalência funcional. O timer de frame termina no retorno do desenho/apresentação cliente; não mede apresentação física do compositor.
