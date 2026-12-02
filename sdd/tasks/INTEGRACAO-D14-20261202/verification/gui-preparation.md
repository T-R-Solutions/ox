# Preparação da revisão gráfica

Matriz final em execução pela raiz; nenhum Cargo ou teste iniciado por este
verificador. Root nominal entregue: `/tmp/oxd14-b312rdio`. Leitura de raw fica
restrita aos paths explícitos do manifesto final sob esse root.

`matrix_replay.py` foi adaptado ao esquema de `gui/native-round.py`: confere
originais manifestados, cópias retidas completas, artefato/frozen/launcher,
PID/geometria/tempo, resposta/frame/RSS/CPU. Não usa o campo `passed` do coletor
como oráculo. A execução final aguarda as doze células e o manifesto/summary
completos. Não houve aceitação antecipada de AC-03.

A raiz confirmou a conclusão das seis células X11 e autorizou sua leitura
nominal arquivada. A redução própria leve está em
`matrix-x11-partial-independent.json`: seis células passam; 120 medidas,
18 aquecimentos e 18 janelas ociosas; máximos de resposta 98,351768 ms,
frame 68,863963 ms e RSS 40764 KiB. Os vínculos globais permanecem pendentes.

Jornadas finais devem vir de `gui/journeys`; `journeys_control` não aprova o
produto final. A seleção atual anunciada tem as três jornadas originais e três
testes X11 adicionais: Explorer, fechamento nativo e toggle/saída. O produtor
deve reter a seleção, os seis logs e os respectivos bindings, conservando o
launcher exato da matriz. O root nominal de raw das jornadas ainda será entregue.
Retorno de foco será comparado por todos os pixels dos dois PPMs manifestados,
sem tolerância nova, com conferência das cópias PNG quando disponíveis.

`clause-successor.md` foi revisto e concorda com os estados técnicos não gráficos.
Parecer técnico e aceite registrado permanecem distintos. O literal de output
no parecer foi restaurado para `/tmp/oxd14-v-raster`; a normalização anterior
também havia separado vírgulas decimais, corrigidas pontualmente. Identificadores
e codepaths não serão submetidos a nova substituição global de espaçamento.
