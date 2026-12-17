<!-- Relatório final do revisor visual independente, rodada 19, transcrito sem edição. -->

## Parecer de revisão visual, rodada 19

**Resultado:** os quatro critérios estão aprovados. AC-01, AC-02, AC-03 (parte visual) e AC-05 estão APPROVED. Não encontrei nenhum achado de severidade Média ou superior. Ficam três achados Baixa e uma observação inconclusiva.

Em modo de demonstração, as superfícies coincidem com o canvas no nível de pixel estrutural: réguas, linhas de tabela, bordas de painel e alturas de faixa estão nas mesmas coordenadas. As diferenças que sobram são texto até 1 px acima, os gráficos (o oráculo está em animação) e itens cobertos por adaptação registrada.

Usei só os arquivos da pasta de revisão. Os scripts de medição ficaram em `/tmp/claude-1000/s/722254500643/scratchpad/revisao-visual-r19/_rev/`.

---

### Método comum
- Comparação lado a lado de cada captura com o oráculo na mesma largura, com recortes ampliados (2–6×).
- Diferença por pixel com limiar e diferença por blocos de 20×20 que tolera deslocamento de ±1 px na vertical e ±2 px na horizontal.
- Varredura de transições de cor em colunas e linhas fixas, para conferir alturas, larguras e réguas.
- Amostragem de cor em controles para separar disponível de indisponível em cada tema.

---

### AC-01 — S01, S12 e as seis páginas de S13 em demonstração correspondem ao canvas
- **Entradas:**
  - `oraculo/Main.png` ↔ `capturas/demo-1600x1000/1600x1000-s01.png`
  - `oraculo/Plugins.png` ↔ `capturas/demo-1600x1000/1600x1000-s12.png`
  - `oraculo/CfgGeral.png` ↔ `capturas/demo-1600x1000/1600x1000-s13.png`
  - `oraculo/CfgTeclado.png` ↔ `capturas/demo-1600x1000/1600x1000-s13-teclado.png`
  - `oraculo/CfgModelos.png` ↔ `capturas/demo-1600x1000/1600x1000-s13-modelos.png`
  - `oraculo/CfgAgentes.png` ↔ `capturas/demo-1600x1000/1600x1000-s13-agentes.png`
  - `oraculo/CfgPermissoes.png` ↔ `capturas/demo-1600x1000/1600x1000-s13-permissoes.png`
  - `oraculo/CfgVerificacao.png` ↔ `capturas/demo-1600x1000/1600x1000-s13-execucao.png`
- **Regra:** AC-01, que exige mesmas regiões, ordem, textos, ícones, cores e proporções, com diferenças só nas adaptações registradas e nenhum achado ≥ Média.
- **Cobertura e limites:**
  - Cobre as 8 telas em Claro, escala 1, a 1600×1000.
  - Os gráficos do oráculo estão em animação. Neles comparei moldura, grade, eixos, posições e proporções declaradas (adaptação 17).
  - Hint, ordem de Tab e comportamento não se estabelecem por captura.
- **Observado:**
  - **S01:**
    - Cabeçalho, faixa de boas-vindas e grade "Abrir recente" estão nas mesmas coordenadas. Todas as linhas e grupos coincidem (y 186/213/242/299/328/385…757).
    - Inspetor, Linguagens, Última sessão, Sessões · 14 dias, Começar e barra de status também coincidem.
    - Os dados declarados conferem: a barra de linguagens tem 36/33/25/3/3 %, o progresso 3 de 5 mede cerca de 60 %, e o gráfico tem grade nas mesmas cinco linhas (y 546/563/581/598/616).
  - **S12:**
    - Os painéis têm bordas idênticas (x 46/53/402/409/1251/1258/1593), e a lista, os detalhes, Plugin Host e Sugeridos estão no mesmo lugar.
    - A grade de latência coincide (y 593/628/663/698/733).
  - **S13 (seis páginas):**
    - Todas as réguas de seção e linhas coincidem nas seis páginas: Geral até y 893, Teclado até 629, Modelos até 850, Agentes até 751, Permissões até 765, Execução até 733.
    - O título tem 36, a árvore 260 e o rodapé também coincide.
    - Barras de Execução: 1,8/6,2/24 min → 31/100/386 px, proporcional.
- **Adaptações em que me apoiei:**
  - 3: placeholders sem atalho.
  - 4: "Em breve", sem "Seguir o sistema", destaque único, Compacta/Confortável, legenda de Animações, rodapé "As preferências valem somente nesta sessão.", sem marcador "Alterado", Aplicar rebaixado, Restaurar esmaecido, coluna Quando com 130.
  - 7: rótulos de grupo sem espaçamento.
  - 8: prévia do Alto contraste em navy, igual ao tema real.
  - 11: assinatura.
  - 12: "Pasta vazia no destino escolhido".
  - 17: gráficos do oráculo em animação.
  - 19 e 41: menus e barra de ferramentas até 2 px.
  - 20: anel de foco no campo Pesquisar e no item da árvore.
  - 21: "Demonstração" na barra de status e chip em S13.
  - 22: tabela de atalhos sem linha selecionada.
  - 27: texto 1 px acima e segmentados ±1 px.
  - 28: marca da caixa de seleção.
  - 30: linha "não há conflitos".
  - 33: letras TS/R desenhadas por traço.
  - 34: amostra de destaque.
- **Estado: APPROVED.** Só há os achados 2 e 3, ambos Baixa.

### AC-02 — chrome da bancada
- **Entradas:**
  - `oraculo/Plugins.png` e `oraculo/Tarefas.png` (chrome).
  - Em `capturas/demo-1600x1000/`: `1600x1000-s12.png`, `1600x1000-s12-dock.png`, `1600x1000-tarefas.png`.
  - Em `capturas/real-1600x1000/`: `1600x1000-tarefas.png`, `1600x1000-s12.png`, `1600x1000-s12-dock.png`.
- **Regra:** AC-02 (barra de título 38, barra de ferramentas 34, abas 30 e trilho 46, cada um mais a borda de 1; barra de status escura; ordem do canvas) e surfaces.md "Workbench chrome".
- **Medido (demo e real, idêntico ao oráculo):**
  - Barra de título: y 0–37.
  - Barra de ferramentas: y 38–71, borda em 72.
  - Abas: y 73–102, borda em 103.
  - Trilho: x 0–45, borda em 46.
  - Barra de status: (36,60,89) a partir de y 976.
  - Menus Arquivo…Ajuda na ordem do canvas, com deslocamento acumulado de no máximo 2 px (adaptação 19).
  - Seletor de projeto, branch, Ir para… com Ctrl+K, indicador de agentes, engrenagem e RB.
  - Barra de ferramentas: Voltar/Avançar | Salvar, Desfazer | dev, x86_64-linux | Executar tarefa, Verificar, Parar | Nova sessão do agente. Combo e separador ficam a 1 px (adaptação 41).
  - Trilho com os nove ícones do canvas na mesma ordem e estado ativo.
- **Adaptações:**
  - 10: o painel abre por Exibir ou Ctrl+J.
  - 13: só duas abas em Tarefas.
  - 20: anel de foco no campo Pesquisar.
  - 21: "Demonstração" desloca os itens de status.
  - 32: modo real com comandos no papel fraco e combos rebaixados.
- **Limite:** o conteúdo de Tarefas está fora do escopo.
- **Estado: APPROVED.**

### AC-03 (parte observável) — sem demonstração, nenhum dado fictício; o ausente aparece vazio ou indisponível com motivo
- **Entradas:** todos os arquivos de `capturas/real-1600x1000/` e `capturas/real-1024x768/`.
- **Regra:** AC-03, RQ-02, POL-09 e surfaces.md (as páginas reais mantêm as linhas do canvas com motivo).
- **Observado:**
  - **S01:** com fixtures locais, "Sem tarefa registrada", idade relativa (adaptação 24) e Última sessão "Sem registro" com fatos lidos (adaptação 25). Sessões tem a grade vazia com a frase de indisponibilidade, e só a frase a 1024 (adaptação 2). "Reabrir último projeto" aparece (adaptação 2). Sem histórico, mostra estado vazio e o inspetor "Nenhum projeto selecionado".
  - **S12:** todas as listas têm estado vazio com motivo, e Plugin Host aparece como "Não conectado/Indisponível ·…".
  - **S13:**
    - Modelos, Agentes, Permissões e Execução mantêm as linhas do canvas com "Indisponível · motivo" (adaptações 31, 35, 36 e 38).
    - Teclado mostra atalhos reais.
    - Status: "Plugin Host não conectado" e "Nenhum provedor de IA conectado".
  - Não aparece "Demonstração" nem dado do canvas no modo real.
- **Limite:** a veracidade de valores como "Rust 1.99", "x86_64-linux", "RB" ou o tamanho dos arquivos não se verifica por imagem.
- **Estado: APPROVED.** Ver o achado 1, Baixa.

### AC-05 — S02, painel de ferramentas, três temas e 1024×768
- **Entradas:**
  - S02 demo/real; `s12-dock` demo/real.
  - Em Escuro e Alto contraste: `tema-*`, `s02-*`, `s12-*`, `s12-dock-*`, `s13-*`.
  - Em `capturas/real-1024x768/`: s01, s02, s12, s13, s13-teclado, s13-permissoes.
- **Regra:** AC-05, adaptações 5, 8, 9, 15, 26, 32, 37, 39, 40 e 42, e surfaces.md (Tool panel e High contrast).
- **Observado:**
  - S02 segue o cabeçalho de S01, painel com cabeçalho 32, rótulos, campos e botões do canvas.
  - O painel de ferramentas tem abas sublinhadas e estado vazio com glifo e motivo.
  - Escuro e Alto contraste estão legíveis, sem sobreposição. A faixa do Alto contraste tem régua e a barra de status tem borda superior. O indisponível é distinguível do disponível:
    - Barra de ferramentas: Voltar (67,86,110) contra (110,128,147) no Claro, (186,193,203) contra (140,151,165) no Escuro e (211,227,245) contra (98,114,133) no Alto contraste.
    - Rodapé da árvore, "Em breve" e interruptores indisponíveis com trilho rebaixado.
  - A 1024:
    - S12 empilha Plugin Host e Sugeridos e omite os agentes.
    - Permissões sem cadeado.
    - Caminhos elididos no meio.
    - O corte só ocorre em regiões com rolagem e barra visível.
- **Limite:** a distinção da barra de ferramentas no Claro e no Escuro é só tonal, sem diferença de forma. A adaptação 32 cobre isso, mas a diferença é sutil.
- **Estado: APPROVED.**

---

### Achados
1. **Baixa — S12 real, todos os temas e 1024.**
   - **Evidência:** `capturas/real-1600x1000/1600x1000-s12.png`. O campo "Pesquisar instalados" (x 60–363, y 179–203) tem fundo #FFFFFF com borda, e o botão de filtro (x 373–389, y 183–199) está na tinta normal, idênticos à demonstração. A lista logo abaixo diz "Instalados · indisponível". Em `1600x1000-s01-vazio.png` o par equivalente (filtro x 776–1033 e linguagens, y 147–173) está rebaixado, com fundo (232,236,239).
   - **Impacto:** um controle parece utilizável numa lista que não pode existir, e o estado indisponível é inconsistente entre superfícies. Pela imagem não dá para saber se o campo tem ação.
2. **Baixa — S01 demo, combo "Todas as linguagens".**
   - **Evidência:** termina em x 1203 contra x 1204 no oráculo (y 148–172), ou seja, 1 px mais estreito.
   - **Impacto:** nulo na prática. O rótulo é regular, e a adaptação 27 fala de seminegrito, por isso registro.
3. **Baixa — bordas tracejadas.**
   - **Evidência:** zona de soltar de S01 (x 14–1204, y 772 e 923) e cartão "Clonar repositório" (x 1235–1584, y 823–883). Padrão de 3 px de traço com intervalos alternando 2 e 3 px, contra 3/3 regular no canvas.
   - **Impacto:** nulo na leitura.

**Observação inconclusiva (não contada):** em `real-1600x1000/1600x1000-s12*.png`, o botão de atualizar do Plugin Host (x 1566–1581, y 118–133) aparece como disponível nos três temas com o host "Não conectado". Se ele não tiver ação real, viola "indisponível distinguível". A captura não permite decidir.

**Não são achados:**
- Em `demo/s12-dock`, o gráfico de latência é cortado no limite do painel (y ≈ 707, rótulo "24 ms" pela metade). É região rolável com barra visível, coberta pela adaptação 5.
- A 1024, no S12, as linhas do Plugin Host quebram em duas, mas continuam legíveis.
