# Revisão visual — rodada 20

## Objetivo visual

Pedido do usuário (literal): "as telas devem ser assim - <canvas> e atualmente estão assim [imagens].
Refatore para ficar como deve ser. Após concluir, faça uma análise criteriosa, e se não estiver
igual, refaça, até ficar igual".

Esclarecimentos do usuário: escopo = shell (barra de título com menus, barra de ferramentas,
trilho de ícones, abas, barra de status) + telas existentes (Tela inicial S01, Novo projeto S02,
Plugins S12, Configurações S13/S14); as demais telas mantêm o conteúdo. Dados = somente reais no
uso normal, com a mesma estrutura do canvas e estados vazios/indisponíveis; um modo de
demonstração rotulado carrega os dados do canvas para comparação 1:1.

Oráculo: canvas "Ox — Redesign v3 (desktop)", versão `1797076554-866b`, renders em `oraculo/`
(1600 px de largura): Main = S01; Plugins = S12 (inclui o chrome da bancada); CfgGeral,
CfgTeclado, CfgModelos, CfgAgentes, CfgPermissoes, CfgVerificacao = páginas de S13 (Execução e
verificação = CfgVerificacao); Tarefas = outra superfície da bancada, usada só para o chrome (o
conteúdo de Tarefas está fora do escopo). S02 e o painel de ferramentas não têm artboard.
Os renders foram tirados durante animações de entrada: barras e linhas de gráficos e rótulos de
valor podem aparecer vazios ou parciais no oráculo; compare moldura, eixos e posição.

## Critérios

- AC-01: S01, S12 e S13 (seis páginas) em modo de demonstração correspondem ao canvas | método:
  capturas nativas a 1600×1000, tema Claro, escala 1, lado a lado com o render na mesma largura |
  esperado: mesmas regiões, ordem, textos, ícones, cores e proporções; diferenças só nas
  adaptações registradas abaixo; nenhum achado de severidade média ou superior.
- AC-02: chrome da bancada corresponde ao canvas em todas as superfícies da bancada | método:
  capturas de S12 com e sem o painel de ferramentas e de uma página (Tarefas) | oráculo:
  `oraculo/Plugins.png` e o chrome de `oraculo/Tarefas.png` | esperado: barra de título 38,
  barra de ferramentas 34, abas 30 e trilho 46 (cada um mais a borda de 1), barra de status
  escura, menus e controles na ordem do canvas.
- AC-03 (parte observável em captura): sem demonstração, nenhum dado fictício; o que não existe
  aparece vazio ou indisponível com motivo.
- AC-05: S02 e o painel de ferramentas usam a linguagem visual do canvas e os três temas
  permanecem legíveis, também na largura mínima | método: capturas de S02, S12 com painel,
  S01/S02/S12/S13 nos temas Escuro e Alto contraste e S01, S02, S12 e S13 (Geral, Teclado,
  Permissões) a 1024×768 | esperado: campos, botões, cabeçalhos e cores do canvas; sem corte,
  sobreposição ou texto ilegível.

Regras: RQ-01 — "Toda task visual registra fonte/versão, superfícies afetadas, o que foi
adotado/adaptado/adiado e a verificação nativa." RQ-02 — "Dados de demonstração ficam separados
dos dados do projeto do usuário e do aceite nativo." POL-09 — "desconhecido não é zero."
Composição e papéis visuais: `DESIGN.md`, `surfaces.md`.

## Capturas nativas (X11 via Xwayland em Mutter headless, escala 1, renderizador tiny-skia)

Conduzidas por teclado; o anel de foco visível é o foco de teclado atual. O ponteiro repousa na
barra de status; em S01 ele passa antes pela primeira linha (seleção do canvas).
- `capturas/demo-1600x1000/`: `OX_DEMO=1`, Claro: s01, s02, s12, s12-dock (painel em
  Problemas), s13 (Geral e aparência), s13-teclado, s13-modelos, s13-agentes, s13-permissoes,
  s13-execucao, tarefas.
- `capturas/real-1600x1000/`: sem demonstração; histórico com 3 projetos-fixture locais
  (ox-demo fixado, site, notes): s01, s01-vazio (sem histórico), s02, s12, s12-dock, as seis
  páginas de S13, tarefas; temas Escuro e Alto contraste: s13-*, s12-*, s12-dock-*, s02-* e
  tema-* (= S01).
- `capturas/real-1024x768/`: sem demonstração: s01, s02, s12, s13, s13-teclado, s13-permissoes.

## Adaptações registradas (diferenças esperadas)

1. Modo real: só dados reais; agentes, sessões, provedores, plugins, regras e métricas aparecem
   vazios ou indisponíveis com motivo. A comparação 1:1 é feita no modo de demonstração.
2. S01 real agrupa por tempo decorrido ("Fixados", "Últimas 24 horas", "Últimos 7 dias", "Mais
   antigos"); a demonstração usa os grupos do canvas. Sem sessão de tarefa registrada, a ação da
   faixa de boas-vindas diz "Reabrir último projeto" (reabre o recente mais novo). Abaixo de
   1280 px, o bloco de sessões do modo real é só a frase de indisponibilidade (sem gráfico vazio).
3. Placeholders sem atalhos inexistentes: "Filtrar recentes" (sem Alt+F), "Pesquisar
   configurações" (sem Ctrl+E).
4. S13: categorias sem página nesta versão ficam esmaecidas com "Em breve"; tema "Seguir o
   sistema" omitido; cor de destaque única ("Azul Ox · única nesta versão"); Densidade com as
   duas densidades que o produto tem (Compacta, Confortável); legenda de Animações descreve o que
   a opção controla (transição do painel lateral; o sistema não é consultado). Esses quatro são
   controles reais, por isso não exibem opções inexistentes nem na demonstração. O rodapé e o
   marcador "Alterado" refletem só alterações reais da sessão (a demonstração não simula
   alteração pendente; o canvas mostra "1 alteração não aplicada"). A página Teclado lista os
   atalhos reais da versão nos dois modos (a coluna de conflito existe vazia e não há faixa de
   conflito, porque não há conflitos); a busca e o filtro de categoria funcionam. No modo de
   demonstração os demais controles de integração mostram os valores do canvas sem ação, e
   botões sem ação são desenhados como no canvas (fora da ordem de Tab). O controle "Aplicando
   em" mostra "Esta sessão"/"Projeto" no modo real. No modo real, "Ao abrir o Ox" mostra só
   "Tela inicial" (único comportamento existente). Na tabela de atalhos, a coluna Quando tem 130
   (os escopos reais, como "Todas as janelas", são mais longos que os do canvas) e a coluna de
   conflito vazia fica com o restante. A área "Instruções do papel" da demonstração não é
   redimensionável, por isso não tem a alça do navegador. "Restaurar esta página" fica esmaecido
   quando não há o que restaurar. Placeholders usam a cor de texto esmaecido dos tokens (o render
   mostra o cinza padrão do navegador).
5. S12: coluna lateral com 336 px (largura renderizada do canvas). Abaixo de 1100 px úteis, Plugin
   Host e Sugeridos ficam lado a lado sob o detalhe. Com o painel de ferramentas aberto, os três
   painéis rolam.
6. Iniciais do perfil: "RB" na demonstração; no modo real, da conta do sistema.
7. Rótulos de grupo em caixa alta sem espaçamento entre letras (o toolkit não oferece).
8. O canvas só define o tema Claro; Escuro e Alto contraste usam valores derivados (a prévia do
   cartão Alto contraste mostra o tema real do produto). No Alto contraste as barras de status têm
   uma borda superior (a barra e a página são quase pretas).
9. S02 sem artboard: segue o cabeçalho de S01 (incluindo Plugins) e os campos do canvas. O painel
   de ferramentas sem artboard segue a linguagem de painel (abas sublinhadas, estado vazio com
   glifo e motivo).
10. Explorador rotulado recolhido por padrão (como no canvas) e reaberto pelo trilho; o painel de
    ferramentas abre por Exibir e Ctrl+J (o canvas não tem botão para ele na faixa de abas).
11. Barras de título mostram a assinatura original do Ox (DESIGN.md exige a arte da assinatura)
    em vez do texto "OX" do render.
12. S01, cartão "Novo projeto": "Pasta vazia no destino escolhido" (o produto não cria
    especificação inicial).
13. Demonstração: a faixa de abas tem o documento atual e um segundo documento ("T-128" nas
    páginas; "Plugins" ao lado de Tarefas); o conteúdo da página Tarefas está fora do escopo (só
    o chrome é comparado); só o projeto ox tem detalhes no inspetor de S01.
14. Na bancada a paleta Ir para… é modal: o chrome fica visível mas um clique fora fecha a paleta.
15. Abaixo de 1100 px, a barra de título da bancada omite o indicador de agentes para manter
    menus, projeto e busca sem corte.
16. A demonstração não abre, cria nem executa em pastas reais: ao tentar, informa o motivo.
17. Gráficos do oráculo estão em animação (barras e rótulos parciais); compare moldura, eixos,
    posições e valores declarados no canvas.
18. Títulos em negrito do canvas (`<b>`, peso 700) usam o seminegrito, único peso forte embutido.
19. Larguras de texto vêm do rasterizador nativo: posições que dependem de várias palavras em
    sequência (menus da barra de título) podem acumular até 2 px.
20. As capturas mostram o foco de teclado real (anel de perímetro completo, DESIGN.md) no
    controle focado ao abrir a cena: o campo Pesquisar da bancada e o item ativo da árvore de S13.
21. Marcador "Demonstração" (exigido por surfaces.md e RQ-02): na barra de status, ícone ⓘ e texto
    regular em todas as superfícies da demonstração, deslocando os itens seguintes para a esquerda;
    em S13, chip de aviso no cabeçalho.
22. A tabela de atalhos não tem linha selecionada: remapear atalhos não existe nesta versão, logo
    não há seleção a marcar.
23. Campos de texto focados e vazios mostram o cursor de texto no início, sobre o placeholder.
24. Modo real, coluna "Aberto" de S01: idade relativa exata ("há 5 min", "há 2 dias"); a hora e a
    data absolutas do canvas exigiriam o fuso local, indisponível sem dependência nova.
25. Modo real, cartão "Última sessão" de S01: sessões não existem nesta versão; o cartão mostra o
    rótulo "Sem registro" e os fatos efetivamente lidos da pasta (tarefa, branch, acesso,
    arquivos) em vez de Agente, Progresso e Pendências.
26. Alto contraste: barra de título, faixas e barra de ferramentas seguem a paleta própria do tema;
    a separação entre faixa e página é uma régua (S01 e S02).
27. Texto nativo pode ficar até 1 px acima do canvas (métrica vertical da fonte no rasterizador).
    No eixo horizontal, o Chromium arredonda o avanço de cada glifo e o rasterizador nativo usa
    avanço fracionário: rótulos podem ficar até 2 px mais largos ou mais estreitos (em seminegrito
    conforme as letras, por exemplo nos seletores da matriz de permissões; em regular, até 1 px, por
    exemplo nos combos medidos pelo texto), o que desloca
    em 1 px as divisórias depois do segmento ativo de um controle segmentado; colunas iguais de
    tabela podem começar 1 px antes pela partilha fracionária da largura.
28. Caixas de seleção usam a marca de seleção do conjunto de ícones do Ox no lugar do glifo nativo
    do Chromium (traço diferente; caixa e posição como no canvas).
29. Modo real, rodapé da árvore de S13: Importar e Exportar esmaecidos; o motivo ("as preferências
    desta versão não são gravadas em arquivo") aparece no hint ao passar o mouse.
30. Teclado e atalhos (S13): no lugar da faixa de conflito simulada do canvas, uma linha informa
    que a tabela lista os atalhos reconhecidos nesta versão e que não há conflitos entre eles.
31. Modo real, Modelos e provedores: a região de consumo mantém faixa de rótulos, régua e grade
    vazia ao lado dos limites, com o título "Consumo do mês (mil tokens)" e a frase de
    indisponibilidade dentro da grade, no lugar das barras.
32. Modo real, barra de ferramentas da bancada: comando sem ação real fica com ícone e rótulo no
    papel fraco e rótulo sem negrito (o canvas só mostra o estado habilitado); o motivo aparece no
    hint ao passar o mouse; no Alto contraste, onde todos os papéis de texto ficam perto do branco,
    a cor do comando indisponível (ícone e rótulo) é misturada pela metade ao fundo; essa mistura
    do Alto contraste vale também para Importar e Exportar no rodapé da árvore de S13. Fora do Alto
    contraste, a barra de ferramentas usa o papel fraco dos ícones (o canvas desenha a barra com
    ele), e o texto indisponível das demais superfícies (rodapé da árvore, botões rebaixados) usa o
    papel esmaecido de texto, que é o do canvas para texto secundário. Os combos Perfil e alvo sem ação ficam
    rebaixados e sem borda, com o motivo no hint; no Alto contraste ficam sem o preenchimento
    rebaixado (sobre o fundo da barra, só sem borda), porque a tinta já misturada perderia
    contraste sobre ele. Botões preenchidos e contornados seguem o estilo
    rebaixado sem borda.
33. Marcas com letras (TS, R): o canvas usa texto SVG; o renderizador embutido não aceita texto,
    então as letras são desenhadas por traço (forma e peso aproximados, mesma cor e posição).
34. Amostra de "Cor de destaque" (S13 Geral): o anel de selecionada (folga de 2 na cor da página e
    anel de 2 na cor de destaque) fica dentro do layout; a amostra começa 4 à direita do canvas,
    onde o anel é uma sombra fora da caixa.
35. Modo real, Agentes (S13): sem agente definido, a seção "Agente selecionado" mantém as linhas
    do formulário do canvas (Nome, Instruções do papel, Modo de operação, Skills disponíveis,
    Prazo por tentativa, Tentativas automáticas, Ferramentas de plugins) como indisponíveis com
    motivo, no lugar dos controles preenchidos.
36. Modo real, Execução e verificação (S13): sem perfis, os três cartões de perfil ficam como
    espaços tracejados indisponíveis ("Perfil não configurado"), e abaixo deles o motivo e a
    ausência de medianas, no lugar dos cartões preenchidos e das barras.
37. Alto contraste: textos de controles indisponíveis ("Em breve" da árvore, rodapé da árvore) usam
    o papel esmaecido misturado pela metade à página, como na adaptação 32; sobre o preenchimento
    rebaixado dos botões indisponíveis a tinta fica a um terço do preenchimento (acima de 4,5:1).
    Essas misturas são tokens próprios (`unavailable_tool`, `unavailable_tool_text`,
    `unavailable_text`, `unavailable_on_recessed`, `field_placeholder`), iguais ao papel de origem
    no Claro e no Escuro.
38. Modo real, valores fixos de S13 (fontes da interface e do editor, esquema de teclado, zoom,
    quantidade de recentes, prazo padrão): caixas rebaixadas e sem borda, sem chevron, com o
    motivo ao lado, no lugar do campo, controle deslizante ou seletor numérico do canvas.
39. Alto contraste: as linhas de grade de gráficos vazios usam a borda de painel, porque o papel
    claro da grade some contra a página nesse tema.
40. Alto contraste: o texto de exemplo dos campos fica um terço mais próximo do fundo (acima de
    4,5:1), para não parecer valor preenchido.
41. Larguras da barra de ferramentas em unidades inteiras (rótulo medido e arredondado), para os
    separadores ficarem nítidos; o separador antes de "Nova sessão" pode cair 1 unidade antes do
    canvas pela largura de texto (adaptação 27).
42. Modo real, interruptor indisponível (S13): trilho rebaixado e botão na tinta indisponível, para
    não se confundir com um interruptor disponível desligado (o canvas só mostra o disponível).
43. Bordas tracejadas (zona de soltar de S01, cartão Clonar): o Chromium espaça os traços de
    forma fracionária e suaviza as pontas; o desenho nativo distribui traços de 2,5 entre os cantos,
    de modo que o ritmo pode alternar intervalos de 2 e 3 px.

## Severidade (workflow)

Crítica — impede concluir a tarefa principal ou oculta informação essencial; Alta — compromete
ação essencial ou leitura necessária, com recuperação restrita; Média — prejudica leitura,
hierarquia ou operação de parte do fluxo, com recuperação disponível; Baixa — defeito localizado
com impacto limitado. Média ou superior, ou não conformidade com regra obrigatória ⇒ REJECTED no
AC afetado.

## Parecer esperado

Por AC: método, inputs, cobertura e limites, regra citada, observado e estado (APPROVED /
REJECTED / INCONCLUSIVE). Cada achado: superfície/estado, evidência (arquivo e região), impacto e
severidade. Compare região por região entre captura e oráculo na mesma largura.
