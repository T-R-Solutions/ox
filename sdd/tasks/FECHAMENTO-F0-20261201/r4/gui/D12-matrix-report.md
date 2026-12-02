# Matriz nativa do candidato corrigido

As 12 configurações do F0 foram executadas sobre o aplicativo congelado
com SHA-256 `7f35b42b4605f02469675a5b0df3753b69b7dcacc2caaa8ec1f44b2e908dd395`.
As sessões privadas usaram o mesmo coletor e contrato da r3. Houve
três aquecimentos, 20 respostas medidas e três janelas de CPU ociosa
por célula. X11 rodou por Xwayland em monitor virtual. A observação
Wayland usou Mutter e PipeWire. A coleta não mede scanout físico.

| Backend | Células no orçamento | Resposta máxima | Frame cliente máximo | RSS máximo |
|---|---:|---:|---:|---:|
| X11 via Xwayland | 5/6 | 135,395624 ms | 101,195720 ms | 40.708 KiB |
| Wayland | 6/6 | 74,704720 ms | 52,551099 ms | 55.852 KiB |

O limite de resposta é 120 ms. A única falha foi X11 a 200% e
900×700, que também havia excedido o limite no diagnóstico separado
(131,866483 ms). O máximo de frame ficou dentro de 125 ms em todas
as células. RSS ficou dentro de 65.536 KiB, e as 36 janelas ficaram
dentro de 5% de um núcleo. O sampler registrou 0% de uso na resolução
do contador do processo. X11 retornou exit 1 por falha de orçamento
após a coleta completa. A execução Wayland retornou exit 0 e as seis
células passaram na recomposição de orçamento.

As jornadas X11 de tarefa, cancelamento e teclado e a jornada Wayland
de teclado, tarefa, invalidação e cancelamento retornaram exit 0.
As capturas X11 antes e depois do retorno de foco após Shift+Tab
coincidiram pixel a pixel. Os PNGs em
[D12-journeys/focus/](D12-journeys/focus/) preservam os pixels RGB do PPM.

Os [dados por célula](D12-matrix/summary.json) e o
[manifesto](D12-matrix/manifest.json) identificam 40 arquivos brutos
conferidos. Os lançamentos foram sequenciais, sem build concorrente,
com carga global de início e fim preservada. Os dados originais
permanecem em `/tmp/ox-f0-r4-gui-ncSJzZ52`.
O binário é experimental. A matriz reprova o orçamento do candidato.
