# Matriz Wayland nativa

Ryzen 9 7900X, Linux x86_64, Rust 1.99.1, Iced e Tiny-Skia em build dev de medição. O monitor Meta-0 do Mutter 51.1 headless foi configurado a 2400×1800 físicos. A escala temporária foi escrita e relida no D-Bus próprio. O protocolo da janela confirma escala fracionária e tamanho lógico e o timer confirma dimensões e fator do cliente. O binário instrumental tem SHA-256 `596420a3776f7ac41651ddb8bfab9328a51f989b98d16a773da04d51788f8d1e`. A origem e a fronteira do instrumento estão registradas no relatório do cliente. [Contrato adotado](../contract-gui-decision-proposal.md) · [Instrumento](../client/client-report.md) · [Configuração de monitor do Mutter 51.1](https://raw.githubusercontent.com/GNOME/mutter/51.1/data/dbus-interfaces/org.gnome.Mutter.DisplayConfig.xml)

| Escala | Cliente lógico | Cliente físico | Resposta máxima ms | Desenho e apresentação do cliente ms | RSS KiB | CPU ociosa em % de um núcleo |
|---|---:|---:|---:|---:|---:|---:|
| 100% | 640×480 | 640×480 | 47,876 | 15,648 | 30.552 | 0 / 0 / 0 |
| 100% | 900×700 | 900×700 | 51,765 | 34,442 | 33.812 | 0 / 0 / 0 |
| 150% | 640×480 | 960×720 | 46,368 | 26,508 | 37.528 | 0 / 0 / 0 |
| 150% | 900×700 | 1350×1050 | 77,394 | 60,579 | 45.768 | 0 / 0 / 0 |
| 200% | 640×480 | 1280×960 | 69,340 | 49,773 | 42.572 | 0 / 0 / 0 |
| 200% | 900×700 | 1800×1400 | 114,737 | 96,822 | 55.652 | 0 / 0 / 0 |

Cada célula abre uma fixture própria pelo picker controlado e executa 3 aquecimentos e 20 repetições de Ctrl+B no workbench. O PipeWire fica aberto durante a interação, com teto de 60 Hz no monitor virtual. Captura-se a primeira amostra entregue com diferença de pixels em cinco linhas na área em que a barra lateral muda. O temporizador monotônico começa antes da injeção da tecla. O tempo de parede só correlaciona intervalo de input e frame cliente. Para cada repetição observada houve um ou mais eventos de frame bem sucedidos do mesmo PID, dimensão e escala. O resumo usa os máximos dos intervalos, preservando os eventos individuais nas pastas de célula.

O RSS foi amostrado a cada 50 ms em `/proc/<pid>/status`. Após parar a captura contínua e deixar a UI ociosa, a leitura de CPU usou ticks de processo em três janelas de dez segundos. Zero é ausência de delta na resolução dos ticks do kernel observados. As medições são da sessão virtual e do caminho Ctrl+B. A jornada funcional com cancelamento e verificação, observada separadamente em escala 100%, consta no relatório nativo. [Observações nativas](native-observations.md)

```bash
python3 /tmp/ox-f0-mutter-probe.py --wayland-matrix --resolution 2400x1800 --binary /tmp/ox-f0-client-20261201-nflmesyc/application/target/debug/ox
python3 sdd/tasks/FECHAMENTO-F0-20261201/gui/summarize-wayland.py sdd/tasks/FECHAMENTO-F0-20261201/gui/matrix-3650a321
```

Os dois comandos retornaram 0. A reprodução requer compositor, broker D-Bus, PipeWire e WirePlumber da fixture, plugins GStreamer de captura e as bibliotecas de introspecção Python. Os registros `samples.json` e `client.log` em cada célula preservam dados brutos, com logs identificados da aplicação e da captura. [Resumo recomponível](matrix-3650a321/summary.json)

A revisão independente encontrou duas linhas de frame entrelaçadas com o protocolo Wayland durante a inicialização da célula 640×480 a 150%. O resumo inicial deixou essas linhas de fora. O resumo sucessor identifica os dois registros rejeitados por linha e hash e localiza o frame válido seguinte antes do primeiro aquecimento. Os 20 intervalos medidos nessa célula conservam frames válidos nos registros brutos, com os mesmos máximos. [Resumo sucessor](matrix-3650a321/summary-revised.json)

## Efeito do temporizador e repetição visual

Uma repetição da célula 640×480 a 100% usou o mesmo binário SHA-256 `596420a3…`, compositor, viewport, três aquecimentos, 20 ações do mesmo atalho e três janelas de CPU, com `OX_F0_MEASURE=0`. Retornou 0. Com o timer ligado, a mediana e o máximo de resposta foram 31,185 e 47,876 ms, com RSS máximo de 30.552 KiB. Com o timer desligado, foram 46,698 e 62,346 ms, com RSS de 30.656 KiB. A CPU ociosa registrou zero ticks nas seis janelas. Ambos os modos ficaram dentro dos respectivos limites observáveis dessa célula. A diferença de dois lotes sequenciais contém variação de captura, compositor e ambiente e não isola um efeito causal do timer. [Timer ligado](matrix-3650a321/wayland-100-640x480/samples.json) · [Timer desligado](baseline-4f5a2047/wayland-100-640x480/samples.json)

O comando `--wayland-matrix --matrix-visual --resolution 2400x1800` com o mesmo binário retornou 0. As capturas nas seis pastas de `visual-6bee106a/` preservam pixels nativos da janela e borda do monitor, recortados do monitor virtual. Cada conjunto mostra o workbench antes e após Page Down, com uma captura após duas teclas e outra após três no tamanho pequeno, e uma tecla no grande. Os logs das células vinculam a escala e a geometria ao título da fixture. A captura e o corte são externos aos tempos da matriz. [Ações a 640×480 e 200%](visual-6bee106a/wayland-200-640x480/workbench-scroll-middle.png) · [Exemplo 900×700 a 200%](visual-6bee106a/wayland-200-900x700/workbench.png)
