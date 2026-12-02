# Diagnósticos de desempenho durante a correção

Todas as observações da tabela usam a célula crítica de 200% e
900×700 e os coletores existentes do F0 em sessões descartáveis.
Os valores são máximos observados em cada execução. As variantes correram
em sequência, em horários diferentes, e não constituem um ensaio
alternado de controle de variabilidade.

| Variante | Resposta X11 | Frame X11 | Resposta Wayland | Frame Wayland |
|---|---:|---:|---:|---:|
| [D — recorte e máscara](D-observations/summary.json) | 196,188147 ms | 160,485349 ms | 120,020911 ms | 100,178163 ms |
| [D3 — preenchimento retangular restrito](D3-observations/summary.json) | 178,052802 ms | 153,006884 ms | 68,089491 ms | 46,364329 ms |
| [D5 — escrita recortada após cobertura](D5-observations/summary.json) | 173,947055 ms | 144,298206 ms | 69,865609 ms | 47,409224 ms |
| [D6 — eliminação de preenchimento transparente](D6-observations/summary.json) | 188,289904 ms | 155,417148 ms | 115,304119 ms | 94,502918 ms |
| [D8 — lote com cobertura disjunta](D8-observations/summary.json) | 188,709122 ms | 159,664994 ms | 116,099185 ms | 92,532048 ms |
| [D10 — preenchimentos sobrescritos](D10-observations/summary.json) | 164,511439 ms | 135,259959 ms | 120,219710 ms | 98,846407 ms |
| [D11 — escrita podada por trechos sobrescritos](D11-observations/summary.json) | 136,978174 ms | 108,334136 ms | 186,770483 ms | 165,891941 ms |

Os limites são 120 ms de resposta e 125 ms de frame. Nenhuma variante
da tabela passou no diagnóstico X11. As [jornadas D5](D5-journeys/summary.json)
passaram, com zero pixels diferentes no retorno de foco X11.

O [perfil por etapa](P-observations/P1-x11-diagnostic/x11-diagnostic/x11-2-900x700/app-stderr.log)
localizou o custo no preenchimento dos quadriláteros. A primeira tentativa
de lançamento ocorreu enquanto o manifesto ainda não tinha o hash do
aplicativo. Terminou com exit 1 antes de iniciar o compositor. O manifesto
completo permitiu repetir sob novo diretório e preservar as duas tentativas.
O [perfil de topologia](D9-observations/D9-x11-diagnostic/x11-diagnostic/x11-2-900x700/app-stderr.log)
mostrou seis regiões sobrepostas no caso crítico. A área de efeito de um
preenchimento anterior pode ser total ou parcialmente sobrescrita por uma
limpeza posterior. A instrumentação desses perfis pertence a seus binários
diagnósticos e fica fora dos binários candidatos.
