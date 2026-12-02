# Matriz nativa do candidato D14

O candidato experimental D14 passou nas 12 configurações do F0. A resposta
máxima da célula X11 a 200% e 900×700 caiu de 135,395624 ms na r4 para
102,326516 ms na r5, com limite de 120 ms. Nessa célula, o frame máximo
caiu de 101,195720 ms para 69,312662 ms. A sonda separada do mesmo binário
registrou 99,350330 ms de resposta e 66,389477 ms de frame.

| Backend | Células no orçamento | Resposta máxima | Frame cliente máximo | RSS máximo | CPU ociosa máxima |
|---|---:|---:|---:|---:|---:|
| X11 via Xwayland | 6/6 | 102,326516 ms | 69,312662 ms | 40.528 KiB | 0% |
| Wayland | 6/6 | 67,986930 ms | 48,765254 ms | 55.548 KiB | 0% |
| Limites | 12/12 | 120 ms | 125 ms | 65.536 KiB | 5% de um núcleo |

A [matriz por célula](final-matrix/summary.json) inclui as 240 respostas
medidas. Cada célula teve três aquecimentos, vinte amostras e três janelas
ociosas. As 36 janelas registraram 0% na resolução do contador de CPU do
processo. Ambos os lançamentos retornaram exit 0. A recomposição Wayland
confirmou os limites em todas as células. Os intervalos da célula crítica
foram [recompostos por amostra](final-matrix/x11-critical-decomposition.json).

As sessões privadas rodaram em sequência, X11 via Xwayland e Wayland em
Mutter com PipeWire, sem compilação concorrente. A carga de início e fim
foi preservada. O protocolo observa a mudança de pixels na sessão virtual.
Os 40 arquivos brutos ou metadados da coleta estão vinculados no
[manifesto da matriz](final-matrix/manifest.json). Aplicativo de matriz e de
jornada compartilham o SHA-256
`9897fc4adba2fe36d5eb12518618b213c26557db65e8455d311bdaa40b00677c`.
A configuração e os binários do coletor estão no
[artefato D14](../implementation/D14-artifact.json).

As três jornadas X11 de tarefa, cancelamento e teclado e a jornada Wayland
de teclado, tarefa, invalidação de evidência e cancelamento retornaram exit 0.
O retorno de foco X11 após Shift+Tab teve zero pixels diferentes em 1280×820.
Os dois [PNGs](final-journeys/focus/manifest.json) preservam os pixels dos PPMs.
A jornada Wayland registrou ambas as transições de foco, a preservação do
arquivo `sentinel` e o encerramento do produtor controlado. A captura integra 17
[imagens vinculadas](final-journeys/wayland-captures.json).

A primeira tentativa de jornada foi interrompida por restrição de escrita
em `/tmp`. O teste X11 de tarefa registrou `EDQUOT` e a captura Wayland
morreu com `SIGBUS`. Os [lançamentos interrompidos](quota-interrupted-journeys/summary.json)
permanecem arquivados. Para retomar, o cache mutável de compilação de 2,9 GiB
foi transferido com autorização para `application/target/ox-f0-r5-relocated-build`,
com link simbólico no endereço experimental original. As jornadas passaram
na retomada com os mesmos binários e instrumentos. As medições finais foram
iniciadas em novos diretórios após os checks offline.

O resultado qualifica este candidato no envelope experimental. A decisão
sobre integração e o fechamento do F0 pertencem ao fluxo do produto.
