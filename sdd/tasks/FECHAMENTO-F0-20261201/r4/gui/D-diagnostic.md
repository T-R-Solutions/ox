# Variante D — diagnóstico e jornadas

O binário congelado D manteve as regiões de dano originais. A correção de
recorte e o reaproveitamento de máscaras foram exercitados em sessões privadas
Mutter, Xwayland e Wayland nativo com os coletores canônicos da rodada anterior.
Os três casos X11 passaram, assim como a jornada Wayland de teclado, tarefa,
invalidação e cancelamento. A volta ao foco de Arquivo após Shift+Tab coincidiu
pixel a pixel no X11. As duas capturas PNG preservam os pixels RGB dos PPM
da sessão original.

| Backend e configuração | Resposta máxima | Frame cliente máximo |
|---|---:|---:|
| X11 150%, 900×700 | 124,386879 ms | 109,761521 ms |
| X11 200%, 900×700 | 196,188147 ms | 160,485349 ms |
| Wayland 200%, 900×700 | 120,020911 ms | 100,178163 ms |

Todos os casos excederam a resposta de 120 ms. O segundo caso X11 também
excedeu os 125 ms de frame. O lançador X11 retornou 0 pela coleta diagnóstica
completa, com orçamento explicitamente reprovado nos dados. A sonda Wayland
retornou 1 pelo julgamento de orçamento, com 20 respostas e 20 frames válidos.
Os valores publicados preservam os excedentes sem arredondar o veredito.

Os [resumos](D-observations/summary.json) e o
[manifesto](D-observations/manifest.json) vinculam os brutos em
`/tmp/ox-f0-r4-gui-ncSJzZ52`. Os PPM acima de 1 MiB ficam identificados por
SHA-256 nesse manifesto. O diagnóstico abrange três configurações críticas.
