# Parecer visual independente

Os três critérios visuais foram aprovados nos estados capturados. A revisão
comparou os recortes de pixels nativos com os contratos da navegação e do foco
reunidos no [protocolo](protocolo.md), usando a skill `design-review` e sua
referência de qualidade visual.

| AC | Material | Observado | Estado |
|---|---|---|---|
| AC-01 | [Tooltip superior](tooltip-superior.png) | Tooltip ausente em repouso, legível no hover e ausente após Ctrl+B com o ponteiro sobre o acionador. | APPROVED |
| AC-02 | [Estados da navegação](estados.png) | Barra expandida com rótulos inline em hover e foco. Barra retraída com “Tarefas” legível em hover e foco, tooltip ausente após a saída. Contorno de foco e marcador de seleção visualmente distintos. | APPROVED |
| AC-03 | [Posições da navegação](posicoes.png) | Centros dos ícones, altura e ritmo das linhas e posição da marca de seleção visualmente coincidentes nos pares do topo e da região com rolagem. O espaço dos grupos mantém os destinos alinhados. | APPROVED |

A revisão não encontrou não conformidade nos estados apresentados. Os recortes
cobrem tema Claro, densidade confortável, escala 100% e X11 via Xwayland. A
sequência de eventos e a operação do teclado são avaliadas no ensaio técnico.
