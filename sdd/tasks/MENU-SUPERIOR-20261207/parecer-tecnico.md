# Verificação técnica dos menus

A sessão independente do Codex CLI 0.172.0 foi efêmera, iniciada fora do
checkout em modo somente leitura. Apps, plugins, subagentes, hooks, memória,
busca web e descoberta de instruções do projeto foram desativados. A entrada
continha o pedido, os ACs, o recorte do papel verificador, as skills pertinentes,
o fonte do chrome, o teste sem resultados e os quadros nativos sanitizados.
A nova rodada também recebeu trechos com linhas de origem sobre foco, mapa de
eventos e dispatch em `desktop.rs`, e fonte e estilo em `design.rs`. A resposta
foi capturada pelo canal JSONL do cliente.

O oráculo geométrico mede a extensão do fundo ativo e o início do painel. O
oráculo cromático compara os pixels RGB de seis quadros por menu com Pillow.
Os testes independentes são somente leitura. A sessão usa os quadros fornecidos
como material e recompõe as medições. O replay do aplicativo em Xwayland foi
executado na etapa 7.

| Menu | Início do acionador | Largura | Diferença vertical no primeiro hover | Diferença vertical no segundo hover |
|---|---:|---:|---|---|
| Arquivo | 184 px | 101 px | linhas 52–79 | linhas 84–111 |
| Exibir | 287 px | 101 px | linhas 52–79 | linhas 84–111 |
| Ferramentas | 390 px | 101 px | linhas 52–79 | linhas 92–119 |

Mover o ponteiro dentro da mesma linha mantém o quadro idêntico em todos os
pares. Ao sair, o quadro volta a ser idêntico ao repouso nos três menus.

Na rodada final, os três painéis começaram no mesmo x de seus respectivos
acionadores. As caixas de tinta dos rótulos mediram 48, 34 e 79 px e couberam no
espaço interno de 81 px. A passagem direta entre opções restaurou a primeira
linha e alterou somente a união das duas linhas. Um controle em memória com
alteração de um pixel demonstrou a sensibilidade do comparador. As quatro
análises `python3 -B -` com Pillow saíram com código 0. As leituras `sed -n`
saíram com código 0. Uma pesquisa `rg -n` saiu com 2 por regex inválida e foi
feita de novo com saída 0.

O recorte de teclado confirmou Tab, Shift+Tab, setas verticais, Enter e Escape
vinculados à seleção e ao despacho existentes. A borda de foco da primeira linha
preservou RGB `(40,103,159)` nos seis estados. O verificador registrou `APPROVED`
para AC-01 e AC-02, sem achados nos estados cobertos e sem exposição a material
indevido. A observação independente se limita aos quadros amostrados e à leitura
das ligações do teclado. A configuração gráfica foi declarada no pacote.

## Primeira observação (obsoleta)

O verificador aprovou AC-01 com 101 px e alinhamento exato. Em AC-02, as 33
verificações de pixels e geometria passam, incluindo zero diferença fora do
item. O verificador manteve AC-02 `INCONCLUSIVE` porque o recorte não continha
o fluxo de teclado. Também identificou que o teste comparava faixas horizontais
inteiras e admitia 8 px extras na faixa da segunda opção de Ferramentas.

A retomada acrescentou os consumidores de teclado ao pacote e tornou a prova
nativa mais estrita. Cada diferença precisa pertencer ao retângulo da opção
apontada. A repetição nativa no compositor isolado passou com exit 0. Os 18
quadros sanitizados coincidem byte a byte em RGB com as pranchas da revisão visual.
