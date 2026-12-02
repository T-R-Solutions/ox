# Matriz de desempenho do candidato

Executada em 2026-12-01 no Ryzen 9 7900X em Linux x86_64
`7.3.5-2-default`, com Mutter 51.1, Xwayland 24.1.14, PipeWire 1.6.12
e WirePlumber 0.5.19. Compositor privado com monitor virtual 2400×1800.
A janela foi reservada após a conclusão dos builds e as coletas correram
em sequência. A carga global antes e depois de cada coleta foi preservada.

C é a variante `0.14.0` com união de regiões de dano. O SHA-256 vinculado
às duas matrizes é
`22a1557e3f5d31251d0bcbe0fb54037073e8213d8224e97e787677fd9dfcad09`.
Cada célula tem três aquecimentos, 20 respostas medidas, frames do cliente
correlacionados, RSS amostrado e três janelas de CPU ociosa de dez segundos.

| Backend | Células no orçamento | Resposta máxima | Frame máximo | RSS máximo |
|---|---:|---:|---:|---:|
| X11 via Xwayland | 6/6 | 94,834116 ms | 61,087881 ms | 40.672 KiB |
| Wayland | 5/6 | 120,925719 ms | 99,174054 ms | 55.620 KiB |

Os limites são 120 ms para resposta, 125 ms para frame do cliente,
65.536 KiB para RSS e 5% de um núcleo por janela de CPU. Todas as
janelas de CPU registraram 0% na resolução do contador do processo.
Em Wayland, a célula de 200% e 900×700 excedeu o limite de resposta.
A sessão coletou a célula inteira e mostrou os 20 frames correlacionados.
O launcher Wayland retornou 0 pela coleta completa e o sumarizador
retornou 1 pela violação de orçamento.

## Controles X11

Nas duas configurações reprovadas pela referência histórica, o controle
A (`0.14.1`) e B (`0.14.0` sem a união) também excederam a resposta.
As três variantes usaram o mesmo coletor. As duas células A/B são
diagnósticas e não constituem matrizes completas dessas variantes.

| Variante | Resposta máxima 150%, 900×700 | Resposta máxima 200%, 900×700 |
|---|---:|---:|
| A | 122,087471 ms | 212,148060 ms |
| B | 133,768501 ms | 208,393763 ms |
| C | 63,664884 ms | 94,834116 ms |

O [resumo por célula](measurements/summary.json) preserva os limites efetivamente
observados. O [manifesto](measurements/manifest.json) vincula 64 arquivos
arquivados à coleta em `/tmp/ox-f0-r3-gui-bFCjJJtX`. Os arquivos são
resumidos por `archive_measurements.py`, com o sumarizador Wayland da rodada
original. Intervalos do cliente encerram no retorno da apresentação e o tempo
de resposta inclui a observação de pixels no coletor. A medição se restringe
às sessões privadas e não observa scanout físico.
