# Protocolo de revisão visual

A revisão usa contexto novo, sem histórico herdado. A entrada autorizada é este
protocolo, as três capturas recortadas, os objetivos e critérios enviados à parte,
a skill `design-review` e sua referência de qualidade visual. O revisor pode abrir
somente esses arquivos e devolver o parecer por critério. Checkout, fontes de
implementação, diffs, histórico, transcrições e ambiente interativo ficam fora do
escopo. A separação é por instruções.

Oráculo visual, trechos de `DESIGN.md` revisão 5.0, baseline Visual Studio 2026
Enterprise, seções “Desktop navigation successor” e “Focus, selection and contrast”
e de `docs/design/surfaces.md`, parágrafo “Desktop navigation successor”:

- Navegação agrupada com ordem de teclado alinhada. Marcador de seleção distinto
  do foco. O rail de 52 unidades mantém os destinos e seus rótulos contextuais.
- Barra expandida ajustável, com largura preferida restaurada na expansão. Chrome
  com ícones de linha de 16 unidades, contexto e comandos compactos. Rótulos de
  foco suplementares quando o ícone precisa de identificação.
- Pelo pedido atual, opções com rótulo inline dispensam indicação contextual.
  Retrair e expandir conserva o lugar dos destinos e do marcador selecionado.

Da referência visual foram adotados o chrome compacto, a hierarquia plana de
grupos, os ícones semânticos e o foco distinto da seleção. O Ox adapta a navegação
com um trilho que reserva as alturas dos cabeçalhos e usa separadores. Workloads
especializados e outras superfícies da referência ficam fora desta revisão.

Capturas atuais do Ox em tema Claro e densidade confortável, 1.280 × 820 unidades
lógicas a 100%, X11 via Xwayland em Mutter privado. Janela e conteúdo são de fixture
descartável. Os recortes preservam pixels nativos e removem áreas fora do critério.

- `posicoes.png` apresenta quatro recortes a partir de x=0 e y=48. Da esquerda para
  a direita, expandido e retraído no topo, depois expandido e retraído com rolagem.
- `estados.png` apresenta três linhas. Primeira, expandida em hover sobre Visão do
  projeto. Segunda, expandida com foco visível em Tarefas. Terceira, retraída em
  hover sobre Tarefas, em foco de teclado e depois da saída do ponteiro.
- `tooltip-superior.png` apresenta da esquerda para a direita repouso, hover e
  estado após Ctrl+B mantendo o ponteiro sobre o acionador.

As capturas permitem revisar posição, hierarquia, legibilidade, visibilidade de
tooltip e geometria de foco/seleção. A matriz de eventos pertence à validação
técnica. Outros temas, escalas e backends ficam fora deste parecer visual.
