<!-- Relatório final do revisor visual independente, rodada 9, transcrito sem edição. -->

## Parecer de revisão visual, rodada 9

**Resultado:** AC-01 APPROVED, AC-02 APPROVED, AC-03 REJECTED, AC-05 APPROVED. São 5 achados: 1 de severidade Média e 4 de severidade Baixa.

**Como revisei.** Usei só os arquivos da pasta `/tmp/claude-1000/s/722254500643/scratchpad/revisao-visual-r9/`. Li `objetivo.md`, `design-review-SKILL.md` e `surfaces.md`, e em `DESIGN.md` as seções 5, 10, 12 e 14 e as de 12/12. A comparação com o oráculo foi feita na mesma largura (1600) e região por região, de três formas:
- inspeção visual com recortes lado a lado ampliados 2–3×;
- mapa de diferença por pixel (limiar 40);
- medições com PIL: alturas das faixas, larguras, linhas de grade e contraste WCAG de texto contra o fundo.

Os scripts e recortes estão em `/tmp/claude-1000/s/722254500643/scratchpad/revisao-visual-r9/_scratch/`.

**Limites que valem para todos os ACs:**
- Só capturas estáticas. Não observei hover/hint, ordem de Tab, comportamento nem tecnologia assistiva.
- Os gráficos do oráculo estão em animação (adaptação 17). Comparei moldura, eixos e linhas de grade, não valores.
- O canvas não tem Escuro nem Alto contraste. Nesses temas avaliei legibilidade e distinção de estados, não fidelidade.

---

### AC-01 — S01, S12 e as seis páginas de S13 em demonstração = canvas

- **Inputs:** os pares Main↔demo s01, Plugins↔demo s12, CfgGeral↔s13, CfgTeclado↔s13-teclado, CfgModelos↔s13-modelos, CfgAgentes↔s13-agentes, CfgPermissoes↔s13-permissoes e CfgVerificacao↔s13-execucao.
- **Cobertura:** 8 de 8 pares, todas as regiões (chrome/cabeçalho, faixa, grades, inspetor, painéis, rodapé, barra de status).
- **Regra:** AC-01 (mesmas regiões, ordem, textos, ícones, cores e proporções; nenhum achado Média ou superior), RQ-02 e `surfaces.md` (Canvas v3 fidelity).
- **O que bate exatamente com o canvas (medido):**
  - **Geometria de S13:** cabeçalho 36 px (0–35); árvore 260 px com borda em x=260; rodapé com borda em y=947.
  - **Gráficos:**
    - Sessões · 14 dias de S01: linhas de grade idênticas ao pixel (y=546, 563, 581, 598, eixo 616, régua 631).
    - Latência p95 de S12: grade idêntica (575, 593, 628, 663, 698, eixo 733).
    - Consumo de dezembro em Modelos: grade idêntica (691, 709, 744, 779, 814, eixo 849).
    - Barras das medianas em Execução proporcionais ao declarado: 1,8/24 dá cerca de 31 px; 6,2/24 dá 100 px de 386.
  - **Conteúdo:** regiões, ordem, textos, ícones e cores conferem em todas as páginas.
  - **Diferenças restantes:** deslocamentos de 1–2 px em texto e nos divisores dos controles segmentados (adaptações 19 e 27).
- **Diferenças que aceitei por adaptação registrada:**
  - Assinatura no lugar de "OX" (11).
  - Placeholders sem atalho (3).
  - Rótulos de grupo sem espaçamento entre letras (7).
  - Anel de foco na busca da bancada e no item ativo da árvore (20).
  - "Demonstração" na barra de status e no chip de S13 (21).
  - S13 (4): "Em breve" nas categorias sem página; "Seguir o sistema" omitido; Densidade com Compacta/Confortável; cor de destaque única; legenda de Animações; ausência do marcador "Alterado", do ponto na árvore e de "1 alteração não aplicada"; "Aplicar" rebaixado por não haver alteração; atalhos reais e coluna Quando com 130; área de Instruções sem a alça.
  - Rodapé "Salvo em ~/.config/ox/settings.toml" virou "As preferências valem somente nesta sessão" (4 e 29).
  - Linha "não há conflitos" no lugar da faixa de conflito (30); tabela sem linha selecionada (22).
  - Marca de seleção do conjunto Ox nas caixas de seleção (28).
  - Prévia do cartão Alto contraste com o tema real (8).
  - "Pasta vazia no destino escolhido" (12).
  - Seminegrito no lugar do negrito (18).
- **Achados:** 4 e 5, ambos Baixa. Nenhum Média ou superior.
- **Estado: APPROVED.**

### AC-02 — chrome da bancada

- **Inputs:** `oraculo/Plugins.png` e `oraculo/Tarefas.png` contra demo s12, s12-dock e tarefas; real s12, s12-dock e tarefas; 1024×768 s12.
- **Cobertura:** faixas medidas por varredura de pixels em 6 capturas; diff do topo e do trilho de Tarefas contra o oráculo.
- **Regra:** AC-02 (barra de título 38, barra de ferramentas 34, abas 30, trilho 46, cada um com borda de 1; barra de status escura; menus e controles na ordem do canvas) e `surfaces.md` (Workbench chrome).
- **Observado:**
  - Medidas iguais ao oráculo em todas as capturas:
    - barra de título y 0–37;
    - barra de ferramentas 38–71, borda em 72;
    - abas 73–102, borda em 103;
    - trilho x 0–45, borda em 46;
    - barra de status 24 px escura (36,60,89), a 1024 em y 744–767.
  - Menus de Arquivo a Ajuda na ordem do canvas. Na barra de ferramentas: Voltar/Avançar, Salvar, Desfazer, Perfil, alvo, Executar tarefa, Verificar, Cancelar, Nova sessão do agente.
  - Trilho sem diferença no diff.
  - Diferenças aceitas por adaptação:
    - segunda aba "Plugins"/"T-128" (13);
    - anel de foco na busca (20);
    - modo real com comandos sem ação no papel fraco e sem negrito (32);
    - indicador de agentes omitido a 1024 (15).
- **Estado: APPROVED.** A distinção dos comandos indisponíveis no Alto contraste está no achado 1, contado em AC-03.

### AC-03 — sem demonstração não há dado fictício; o que não existe aparece vazio ou indisponível com motivo

- **Inputs:** todas as capturas de `real-1600x1000/` e `real-1024x768/`.
- **Cobertura:** S01 (com e sem histórico), S02, S12 com e sem painel, Tarefas, as seis páginas de S13, nos três temas. Não pude ver o motivo exposto por hint.
- **Regra:** AC-03, POL-09 ("desconhecido não é zero"), RQ-02, `DESIGN.md` §14 (invented backend data) e `surfaces.md` ("each integration value reads unavailable with its reason").
- **Observado de positivo:**
  - Nenhum dado do canvas fora da demonstração.
  - Estados vazios com glifo e motivo em: plugins, sugestões, provedores, agentes, regras, perfis e Problemas.
  - Indicações honestas: "Plugin Host não conectado", "Nenhum projeto", "Nenhum agente", "Sem registro", "Histórico de sessões indisponível nesta versão".
  - As linhas do canvas permanecem em Modelos, Permissões (inclusive Pedidos) e Execução.
  - Interpretações em que me apoiei, não contadas como achado:
    - Agentes real não mostra o formulário do agente. Tomei como conforme porque `surfaces.md` diz "In a demonstration, Agentes shows the selected agent's form".
    - Execução real troca cartões e medianas por estado vazio.
- **Achados:** 1 (Média) e 2 (Baixa). O achado 2 descumpre literalmente o "com motivo" do critério.
- **Estado: REJECTED.**

### AC-05 — S02 e painel de ferramentas na linguagem do canvas; três temas legíveis, também a 1024×768

- **Inputs:**
  - demo e real s02, s12-dock;
  - tema-escuro/tema-contraste, s02-, s12-, s12-dock- e s13- em Escuro e Alto contraste;
  - 1024×768: s01, s02, s12, s13, s13-teclado, s13-permissoes.
- **Cobertura:** inspeção visual e contraste medido por amostragem.
- **Regra:** AC-05, `DESIGN.md` §10 (4,5:1 para texto normal) e §14, adaptações 8, 9, 15, 26.
- **Observado:**
  - **S02:** segue o cabeçalho e os campos de S01.
  - **Painel de ferramentas:** abas sublinhadas e estado vazio com glifo e motivo.
  - **Contrastes medidos:**
    - Escuro: textos secundários entre 6,6 e 8,9:1.
    - Alto contraste: entre 10,1 e 16,9:1.
    - Claro real: o menor é 4,73:1, em "3 projetos · mais recente primeiro".
  - **Bordas no Alto contraste:** borda superior nas barras de status (y=975) e régua sob a faixa (adaptações 8 e 26).
  - **1024×768:** sem corte nem sobreposição. Inspetor de S01 e corpo de S13 cortam no fim de uma região com barra de rolagem visível. Aside de S12 fica abaixo do detalhe (5). Caminhos elididos no meio. A matriz de Permissões fica com 176 de coluna e sem o cadeado.
- **Achados:** 3 (Baixa). O achado 1 também afeta a linguagem do Alto contraste, mas o texto está legível, então não o contei aqui.
- **Estado: APPROVED.**

---

### Achados

1. **Média — Alto contraste, barra de ferramentas da bancada (modo real): comandos indisponíveis quase não se distinguem dos disponíveis.**
   - **Evidência:** `real-1600x1000/1600x1000-s12-contraste.png` e `-s12-dock-contraste.png`, faixa y 46–64.
     - Indisponíveis: Executar tarefa (x 405–490), Verificar (505–570), Nova sessão do agente (628–770) e Salvar (88–104). Tinta (185,204,224), 10,8:1.
     - Disponível: Voltar (14–30), tinta (211,227,245), 13,6:1.
     - Combo Perfil: 11,6:1.
     - Todos no mesmo peso regular, sem outra pista de forma.
     - Comparação: a distância entre as duas tintas é cerca de 1,24× no Alto contraste, contra cerca de 1,85× no Claro (3,75 contra 6,94:1) e no Escuro (5,31 contra 8,68:1).
   - **Impacto:** quem usa Alto contraste não consegue ver que Executar, Verificar e Nova sessão não têm ação. Só descobre pelo hint ou clicando sem efeito. Fere a distinção de indisponível exigida em AC-03 e em `DESIGN.md` §8 e §12/12 ("differ … by shape as well as color").

2. **Baixa — S13 real: "Indisponível" sem motivo em três linhas.**
   - **Evidência:**
     - `real-1600x1000/1600x1000-s13-modelos.png`, linha "Limite mensal", valor em cerca de (661,719).
     - `real-1600x1000/1600x1000-s13-permissoes.png`, "Notificar pedidos" em cerca de (661,727) e "Mostrar comando completo antes de autorizar" em cerca de (661,761).
     - As linhas vizinhas trazem motivo, por exemplo "Indisponível · pedidos de permissão ainda não existem".
   - **Impacto:** o motivo só se deduz pela linha ao lado. Descumpre literalmente AC-03 e `surfaces.md` ("unavailable with its reason").

3. **Baixa — S01 real sem histórico: controles de filtro em estados incoerentes.**
   - **Evidência:** `real-1600x1000/1600x1000-s01-vazio.png`.
     - O campo "Filtrar recentes" (x 776–1033, y 147–173) está rebaixado como indisponível, com fundo (232,236,239).
     - O combo "Todas as linguagens" (x 1042–1202) está desenhado como disponível, com texto a 12,5:1, sem nenhum projeto a filtrar.
   - **Impacto:** sugere uma ação que não existe nesse estado. É localizado.

4. **Baixa — S13 Geral (demonstração e real): a amostra de "Cor de destaque" não tem o anel de selecionada do canvas.**
   - **Evidência:**
     - `oraculo/CfgGeral.png` em cerca de (659–683, 304–328): amostra com anel duplo, branco interno e azul.
     - `demo-1600x1000/1600x1000-s13.png` em cerca de (661–685, 304–328): amostra lisa.
     - A adaptação 4 cobre a cor ser única, mas não a remoção do estado selecionado.
   - **Impacto:** é polimento. O controle não comunica "selecionada" como no canvas.

5. **Baixa — S01 demonstração: marca TypeScript de dashboard-web diferente do canvas.**
   - **Evidência:** `oraculo/Main.png` contra `demo-1600x1000/1600x1000-s01.png`, ícone em cerca de (14–50, 511–547). As letras "TS" estão maiores e mais pesadas na captura.
   - **Impacto:** é polimento de arte do ícone. Não afeta leitura.

Os demais desvios de 1–2 px em texto e divisores estão cobertos pelas adaptações 19 e 27 e não foram contados como achado.
