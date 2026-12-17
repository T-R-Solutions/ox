<!-- Relatório final do revisor visual independente, rodada 8, transcrito sem edição. -->

## Parecer de revisão visual, rodada 8

**Resultado: AC-01, AC-02 e AC-05 APROVADOS. AC-03 REPROVADO por um achado de severidade Média.** O defeito está no modo real da bancada: na barra de ferramentas, um comando indisponível tem praticamente a mesma aparência de um disponível e não mostra o motivo.

Trabalhei somente sobre os arquivos de `/tmp/claude-1000/s/722254500643/scratchpad/revisao-visual-r8/`.
- **Inspeção visual:** cada captura foi comparada com o render do oráculo na mesma largura, com recortes ampliados lado a lado e mapas de diferença.
- **Medições com PIL:** fronteiras das barras, deslocamento por região (busca do melhor dx/dy), posição de bordas e razão de contraste do texto.
- **Arquivos auxiliares:** estão na subpasta `_scratch/` da pasta de revisão.
- **Fora do alcance de uma captura:** teclado, hover, hints, rolagem e tecnologia assistiva.

---

### AC-01: S01, S12 e as seis páginas de S13 na demonstração correspondem ao canvas → **APPROVED** (só achados Baixa: 3 a 6)

- **Método:** comparação região por região a 1600×1000 (barra de título e chrome, cabeçalhos, listas e grades, painéis laterais, gráficos, rodapés e barra de status), com mapa de diferença e estimativa de deslocamento por região.
- **Entradas (oráculo ↔ captura de demonstração):**
  - `oraculo/Main.png` ↔ `capturas/demo-1600x1000/1600x1000-s01.png`
  - `oraculo/Plugins.png` ↔ `1600x1000-s12.png` e `1600x1000-s12-dock.png`
  - `oraculo/CfgGeral.png` ↔ `1600x1000-s13.png`
  - `oraculo/CfgTeclado.png` ↔ `1600x1000-s13-teclado.png`
  - `oraculo/CfgModelos.png` ↔ `1600x1000-s13-modelos.png`
  - `oraculo/CfgAgentes.png` ↔ `1600x1000-s13-agentes.png`
  - `oraculo/CfgPermissoes.png` ↔ `1600x1000-s13-permissoes.png`
  - `oraculo/CfgVerificacao.png` ↔ `1600x1000-s13-execucao.png`
- **Cobertura e limites:**
  - Os gráficos do oráculo estão em animação: Linguagens e Sessões em S01, Memória e Latência em S12, Consumo em Modelos e medianas em Execução. Por isso comparei só moldura, eixos, grade e posições.
  - As linhas de grade coincidem ao pixel: S01 em y 546/563/581/598/616; S12 em 349/384/419/454 e 575/593/628/663/698/733; Modelos em 691/709/744/779/814/849.
  - Não consigo confirmar no render os valores e cores das séries declarados no canvas. As proporções desenhadas são coerentes com os rótulos: 1240k/610k/380k/95k em Modelos e 1,8/6,2/24 min em Execução.
- **Regras aplicadas:** AC-01 ("diferenças só nas adaptações registradas; nenhum achado de severidade média ou superior"), RQ-01 e surfaces.md (seção "Canvas v3 fidelity").
- **Observado:**
  - Regiões, ordem, textos, ícones, cores e proporções conferem.
  - O deslocamento dominante é texto 1 px acima, coberto pela adaptação 27.
  - As adaptações aplicadas, que portanto não viraram achados:
    - 4: S13 com "Em breve", sem "Seguir o sistema", cor única, duas densidades, legenda de Animações, rodapé e marcador "Alterado" sem alteração simulada, Restaurar esmaecido, tabela de atalhos reais com Quando=130, sem a alça na área de instruções.
    - 3: placeholders.
    - 7: rótulos de grupo sem espaçamento entre letras.
    - 8: prévia do cartão Alto contraste.
    - 11: assinatura no lugar do texto "OX".
    - 12: "Pasta vazia no destino escolhido".
    - 13: aba T-128 e aba Plugins.
    - 17: gráficos.
    - 19: menus +2 px.
    - 20: anel de foco no Pesquisar e no item da árvore. Medi o marcador lateral em x 0–1 junto com o perímetro.
    - 21: "Demonstração" na barra de status e chip no cabeçalho de S13.
    - 22, 23 e 28: sem linha selecionada, cursor sobre o placeholder, marca de seleção do Ox.
  - Restam desvios pequenos não cobertos (achados 3 a 6).

### AC-02: chrome da bancada → **APPROVED**

- **Método:** medição das transições de cor em x=1400 (vertical), y=600 (horizontal) e x=5 (barra de status), mais o deslocamento estimado dos menus, da barra de ferramentas, das abas e do trilho.
- **Entradas:**
  - Oráculo: `oraculo/Plugins.png` e `oraculo/Tarefas.png`.
  - Demonstração: `1600x1000-s12.png`, `1600x1000-s12-dock.png` e `1600x1000-tarefas.png`.
  - Modo real: `real-1600x1000/1600x1000-s12.png`, `1600x1000-s12-dock.png` e `1600x1000-tarefas.png`.
- **Regras aplicadas:** AC-02 (38/34/30/46 mais a borda de 1, barra de status escura, ordem do canvas) e surfaces.md ("Workbench chrome").
- **Observado (idêntico ao oráculo em todas as capturas):**
  - Barra de título em y 0–37 (38 px).
  - Barra de ferramentas em y 38–71 (34 px), borda em 72.
  - Abas em y 73–102 (30 px), borda em 103.
  - Trilho em x 0–45 (46 px), borda em 46.
  - Barra de status em y 976–999, cor (36,60,89).
  - Ícones do trilho com erro médio de 0,2.
  - A ordem dos menus e dos controles confere. Menus e seletor de projeto estão +2 px (adaptação 19).
  - Painel de ferramentas: abas sublinhadas e estado vazio com glifo e motivo (adaptações 9 e 10).
- **Ressalva:** o achado 1 aparece neste chrome no modo real, mas classifiquei-o em AC-03, porque o canvas só mostra o estado habilitado.

### AC-03: sem demonstração, nenhum dado fictício e indisponível com motivo → **REJECTED** (achado 1, Média; achado 2, Baixa)

- **Método:** leitura de todas as capturas do modo real, conferindo se algum dado do canvas escapa para fora da demonstração e se os estados de indisponibilidade são legíveis. Medi a cor de cada comando da barra de ferramentas nos três temas.
- **Entradas:**
  - Todas as capturas de `capturas/real-1600x1000/`, incluindo s01-vazio e as seis páginas de S13.
  - Todas as capturas de `capturas/real-1024x768/`.
- **Regras aplicadas:** AC-03, RQ-02, POL-09 ("desconhecido não é zero"), surfaces.md ("Models, Agents, Permissions… keep the canvas rows; … unavailable with its reason"; "Unavailable buttons share one recessed, borderless look") e DESIGN.md §9 ("Unimplemented effects stay disabled with an explanation").
- **Observado:**
  - **Nenhum dado fictício fora da demonstração.** Projetos, branches, idades e linguagens são reais. A demais informação aparece como "Sem registro", "Não conectado", "Indisponível · motivo", "Não aplicada" ou estados vazios com glifo.
  - As linhas do canvas foram mantidas em Modelos, Permissões (incluindo Pedidos) e Execução.
  - Em Agentes o formulário só existe na demonstração, como surfaces.md prevê.
  - **Falha:** comandos indisponíveis da barra de ferramentas não se distinguem dos disponíveis (achado 1).
  - A região de consumo de Modelos some sem estado de indisponível (achado 2).

### AC-05: S02, painel de ferramentas, temas e largura mínima → **APPROVED**

- **Método:** inspeção de corte, sobreposição e legibilidade, mais razão de contraste medida.
- **Entradas:**
  - S02: `real-1600x1000/1600x1000-s02.png`, `-s02-escuro.png` e `-s02-contraste.png`, além de `demo-1600x1000/1600x1000-s02.png`.
  - S12 com painel: `s12-dock`, `s12-dock-escuro` e `s12-dock-contraste`. Também `s12-escuro` e `s12-contraste`, que só diferem das versões com painel na área do painel.
  - S13 nos temas: `s13-escuro` e `s13-contraste`. S01 nos temas: `tema-escuro` e `tema-contraste`.
  - Largura mínima: `real-1024x768/` com s01, s02, s12, s13, s13-teclado e s13-permissoes.
- **Regras aplicadas:** AC-05 e as adaptações 2, 8, 9, 15, 26 e 29, além de surfaces.md (coluna de capacidade com 176 px e sem cadeado abaixo de 1280).
- **Observado:**
  - **Sem corte nem sobreposição.** A 1024 px:
    - S01 rola o inspetor, que tem barra de rolagem visível, e Sessões vira só a frase de indisponibilidade.
    - S12 empilha Plugin Host e Sugeridos e omite o indicador de agentes.
    - S13 quebra textos longos em duas linhas e põe os chips "Somente você" sem cadeado.
  - **Contraste do texto:**
    - Claro: secundário de 5,52 a 5,98:1. Os rótulos de grupo da árvore ficam em 4,37:1, mas é a mesma cor do canvas (99,117,137), então não registrei como achado.
    - Escuro: de 6,2 a 13,7:1.
    - Alto contraste: de 9,2 a 15,7:1.
  - S02 e o painel de ferramentas seguem a linguagem do canvas.
  - O achado 1 se repete no Escuro e no Alto contraste.

---

### Achados

**1. Média: comandos indisponíveis da barra de ferramentas parecem disponíveis, sem motivo visível**
- **Onde:** modo real, toda a bancada (S12 e Tarefas), nos três temas e também a 1024 px.
- **Evidência:** `real-1600x1000/1600x1000-s12.png` e `1600x1000-tarefas.png`, barra de ferramentas em y≈46–64.
  - Comparei Voltar (x≈12–32), que está habilitado, com os comandos de cor esmaecida: Avançar (x≈44–64), Salvar, Desfazer, Executar tarefa (x≈390–492), Verificar, Cancelar e Nova sessão do agente (x≈632–776).

    | Tema | Voltar | Esmaecidos |
    |---|---|---|
    | Claro | (67,86,110), 6,94:1 | (82,101,124), 5,52:1 |
    | Escuro (`s12-escuro`) | (186,193,203) | (164,172,183) |
    | Alto contraste (`s12-contraste`) | (211,227,245) | (202,217,235) |

  - No recorte ampliado (`_scratch/tb_real_zoom.png`), Voltar e Avançar são indistinguíveis. Executar tarefa e Nova sessão continuam em seminegrito escuro e se leem como habilitados.
  - Os outros botões indisponíveis do produto usam o fundo rebaixado: Instalar, Ativar e Desinstalar em S12 (x≈684–976, y≈280–309), Nova janela em S01 e Gravar atalho em S13.
- **Impacto:** a pessoa não vê o que está disponível (por exemplo, "Nova sessão do agente" sem agentes) nem por quê. Descobre só clicando e vendo que nada acontece.
- **Regras violadas:**
  - DESIGN.md §9: "Unimplemented effects stay disabled with an explanation".
  - DESIGN.md, 2026-12-12: "Unavailable buttons … differ from enabled ones by shape as well as color".
  - surfaces.md: "Unavailable buttons share one recessed, borderless look".
  - AC-03.

**2. Baixa: Modelos e provedores perde a região de consumo sem dizer que ela não existe**
- **Onde:** S13, Modelos e provedores, modo real.
- **Evidência:**
  - No oráculo (`oraculo/CfgModelos.png`, x≈968–1576, y≈645–850) existe a região "Consumo em dezembro (mil tokens)".
  - Em `real-1600x1000/1600x1000-s13-modelos.png` (y≈640–780) ela desaparece e "Limites e consumo" vira coluna única. Não há moldura nem frase de indisponibilidade.
  - O caso contrário existe no próprio produto: em S01 real, Sessões · 14 dias mantém a moldura com "Histórico de sessões indisponível nesta versão".
- **Impacto:** perde-se a estrutura do canvas e a indicação de que a medição de consumo não existe. Só a linha "sem período medido" dá uma pista.
- **Regras:** AC-03 e a adaptação 1. surfaces.md só diz que o gráfico existe na demonstração; não registra omitir a região.

**3. Baixa: Teclado e atalhos tem uma linha que o canvas não tem**
- **Onde:** S13, Teclado e atalhos, nos dois modos.
- **Evidência:** `demo-1600x1000/1600x1000-s13-teclado.png` e `real-1600x1000/1600x1000-s13-teclado.png`, x≈297–722, y≈645: "A tabela lista os atalhos reconhecidos nesta versão; não há conflitos entre eles."
- **Impacto:** é texto extra no lugar onde o canvas tem a faixa de conflito. A adaptação 4 registra só a ausência da faixa, não a frase nova.
- **Regra:** AC-01, que exige diferenças só nas adaptações registradas.

**4. Baixa: título do gráfico de Memória 2 px acima do oráculo**
- **Onde:** S12, demonstração.
- **Evidência:** "Memória nas últimas 24 h" em `1600x1000-s12.png` tem topo em y≈332; no oráculo, y≈334 (dy estimado −2).
- **Impacto:** desalinhamento local com o eixo. Passa do 1 px que a adaptação 27 admite.

**5. Baixa: deslocamentos horizontais de 1 a 2 px não cobertos por adaptação**
- **Onde:** S01 e as seis páginas de S13, demonstração.
- **Evidência:**
  - **Placeholders de busca, cerca de 2 px à esquerda:** "Pesquisar configurações" começa em x 38 (oráculo, 40); "Filtrar recentes" em S01, em x 804 (oráculo, 806).
  - **Conteúdo de combos:** em IBM Plex Sans, IBM Plex Mono e Esquema, o texto está em x 689 (oráculo, 691) e o ícone em x 670–671 (oráculo, 672).
  - **Breadcrumb:** o nome da página atual está +1 a 2 px nas seis páginas. Exemplo: "Modelos e provedores" em x≈367 (oráculo, 365).
  - **Controles segmentados, 1 px mais largos por segmento:** "Ao abrir o Ox" tem divisórias em 742/840/927 (oráculo, 741/839/926); "Ao atingir o limite", em 796/907 (oráculo, 795/906).
  - **Cartão Clonar repositório em S01:** conteúdo 1 px à esquerda (x≈1249–1295, y≈825–880).
- **Impacto:** imperceptível isoladamente, mas é diferença em relação ao canvas. A adaptação 19 cobre só os menus da barra de título e a 27, só o deslocamento vertical do texto.

**6. Baixa: parte inferior da árvore de S13 desce 1 px**
- **Onde:** árvore de categorias de S13, demonstração, nas seis páginas.
- **Evidência:** a partir do grupo PROJETO, itens e rótulos estão 1 px abaixo, medidos pelo topo do ícone em `1600x1000-s13*.png`:
  - Execução e verificação: 448 (oráculo, 447).
  - Controle de versão: 476 (oráculo, 475).
  - Especificações SDD: 504 (oráculo, 503).
  - EXTENSÕES e Plugins: 558 (oráculo, 557).
- **Impacto:** deriva de espaçamento entre grupos. É geometria, não métrica de fonte, então a adaptação 27 não cobre.

**O que um próximo passo deveria fazer:**
- **Achado 1 (para fechar AC-03):** desenhar os comandos indisponíveis da barra de ferramentas com o estilo rebaixado sem borda já usado no resto do produto e expor o motivo.
- **Achado 2:** manter a moldura de "Consumo em dezembro" com uma frase de indisponibilidade, como em S01.
- **Achados 3 a 6:** só se o padrão continuar sendo "igual ao canvas" ao pixel.
