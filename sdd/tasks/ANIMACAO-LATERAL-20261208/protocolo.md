# Protocolo de revisão visual

A revisão usa um contexto novo sem histórico herdado, com leitura restrita a
este protocolo, às capturas aqui indicadas e à skill `design-review` com a
referência de qualidade visual. O revisor recebe o pedido e os critérios visuais
e devolve apenas o parecer. Checkout, código, Git, transcrições e ambiente
interativo ficam fora do escopo. A separação é por instruções.

Referência de composição: `DESIGN.md` revisão 5.0, baseline Visual Studio 2026
Enterprise. Seções “Desktop navigation successor”, “10. Accessibility” e
“11. Visual resilience and performance”. Aplicam-se a hierarquia agrupada,
os ícones semânticos, a distinção de foco e seleção e a proporção entre navegação
e bancada. O movimento é opcional, respeita a preferência de movimento reduzido
e mantém os comandos disponíveis. O Ox adapta a largura e a transição dos rótulos
ao rail de 52 unidades, com duração base de 230 ms de `docs/design/tokens.json`.
Outras superfícies da IDE de referência ficam fora da revisão.

Captura nativa em tema Claro, densidade confortável, janela lógica 1280 × 820 e
escala 100%, Mutter privado via Xwayland, com dados de fixture descartável.
Os recortes preservam pixels nativos. A extensão da faixa da bancada é a mesma
em cada recorte, de modo que a diferença de largura da barra fique visível.

- `transicao.png`: primeira fileira mostra a retração por Ctrl+B, com a borda
  do documento em x=262, 194, 129 e 53. A segunda mostra a expansão por clique,
  com x=53, 131, 182 e 262. Ordem cronológica da esquerda para a direita.
- `rolagem.png`: barra expandida, retraída e reaberta após rolar, da esquerda
  para a direita, com recortes a partir de x=0 e y=48.
- `preferencia.png`: trecho do menu Exibir com o comando focado, antes de ativar.

Julgar os estados visíveis, a distribuição e os sinais de foco/seleção. Quadros
separados permitem julgar a progressão espacial e os estados intermediários. A
continuidade temporal, a inversão e o efeito da preferência pertencem ao ensaio
técnico. Outros temas, escalas e backends ficam fora desta observação visual.
