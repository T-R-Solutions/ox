# Matriz nativa do build integrado

A variante instrumental do build integrado passou nas doze configurações do
contrato F0 em sessões descartáveis no host Linux x86_64. Cada backend cobriu
100%, 150% e 200% em 640×480 e 900×700 lógicos. Cada célula teve três
aquecimentos, vinte respostas medidas e três janelas ociosas de 10 s. A
compilação permaneceu pausada durante as medições. Os dois lançamentos e o
wrapper retornaram exit 0. [Protocolo adotado](../../../../docs/decisions/f0-boundary-20261102.md#gui-contract-adoption--2026-11-03) · [Resumo das células](matrix/summary.json)

| Backend | Células | Resposta visual máxima | Frame máximo | RSS máximo amostrado | CPU ociosa máxima |
|---|---:|---:|---:|---:|---:|
| X11 via Xwayland | 6/6 | 98,351768 ms | 68,863963 ms | 40.764 KiB | 0% |
| Wayland nativo | 6/6 | 68,526899 ms | 48,122479 ms | 55.516 KiB | 0% |
| Limites adotados | 12/12 | 120 ms | 125 ms | 65.536 KiB | 5% de um núcleo |

A célula X11 a 200% e 900×700 lógicos registrou os máximos X11 de
resposta, frame e RSS. Os 36 valores de CPU ociosa foram zero na resolução
do contador do processo. A medição observa entrada e mudança de pixels na
sessão virtual, retorno de apresentação do cliente e RSS amostrado. O
manifesto vincula os registros por célula, comandos, saídas e hashes.
[Manifesto de coleta](matrix/manifest.json)

O executável instrumental tem SHA-256
`46b8e8e207c566088041adfe08f35a6f7fba13b02dc40d5cd2c781cf8256322e`.
A ponte de build identifica as mesmas features, perfis e fontes do
renderizador, com a geometria de ensaio e o timer de cliente do protocolo
aplicados na cópia instrumental. O wrapper executado a partir de
`gui/native-round.py` tem SHA-256
`ee872f2c7fcb7b0bd66bf55e5ce65e11b5dd109f5779be77fb169fcf1d9e59d7`.
Os bytes dessa versão foram preservados após a coleta para que a matriz
permaneça reproduzível após a extensão das jornadas.
[Ponte de build](../verification/bridge-independent.json) · [Execução](matrix-execution.json) · [Wrapper da matriz](matrix-runner.py)
