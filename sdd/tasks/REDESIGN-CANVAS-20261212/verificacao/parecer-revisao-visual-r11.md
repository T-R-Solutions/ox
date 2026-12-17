<!-- Relatório final do revisor visual independente, rodada 11, transcrito sem edição. -->

# Revisão visual independente, rodada 11

Trabalhei só com os arquivos de `/tmp/claude-1000/s/722254500643/scratchpad/revisao-visual-r11/`. As medições auxiliares ficaram em `/tmp/claude-1000/s/722254500643/scratchpad/revisao-visual-r11/_rev/` (scripts, recortes lado a lado e mapas de diferença).

**Resultado:** os quatro ACs saem APROVADOS (APPROVED) no limiar definido em `objetivo.md`. Não encontrei achado Médio, Alto ou Crítico.

Mesmo assim, a régua "igual ao canvas" não é atingida ao pé da letra. Ficam 7 diferenças de severidade Baixa sem adaptação registrada, listadas no fim.

## Método comum

- **Comparação com o oráculo:** cada captura nativa foi comparada com o render do oráculo na mesma largura (1600×1000).
- **Mapas de diferença:** limiar de 40 em luminância, com os pixels divergentes marcados em vermelho.
- **Recortes ampliados:** de 2× a 10×, região por região — barra de título, faixa, cabeçalhos, listas e tabelas, colunas laterais, rodapés e barra de status.
- **Medições:** sequências de pixels para obter alturas e larguras exatas, posição horizontal de textos e ícones, e cores dominantes.
- **Contraste:** razão WCAG entre o texto e o fundo, com os valores amostrados das capturas.
- **Adaptações em que me apoiei:** 2, 3, 4, 5, 6, 7, 8, 10, 13, 15, 18, 19, 20, 21, 22, 23, 25, 27, 28, 29, 30, 31, 32, 33 e 34. Cada uma é citada no AC onde pesou.

## AC-01 — demonstração de S01, S12 e das seis páginas de S13 em relação ao canvas

**Inputs:**
- `oraculo/Main.png` ↔ `capturas/demo-1600x1000/1600x1000-s01.png`
- `oraculo/Plugins.png` ↔ `capturas/demo-1600x1000/1600x1000-s12.png`
- `oraculo/CfgGeral.png` ↔ `capturas/demo-1600x1000/1600x1000-s13.png`
- `oraculo/CfgTeclado.png` ↔ `capturas/demo-1600x1000/1600x1000-s13-teclado.png`
- `oraculo/CfgModelos.png` ↔ `capturas/demo-1600x1000/1600x1000-s13-modelos.png`
- `oraculo/CfgAgentes.png` ↔ `capturas/demo-1600x1000/1600x1000-s13-agentes.png`
- `oraculo/CfgPermissoes.png` ↔ `capturas/demo-1600x1000/1600x1000-s13-permissoes.png`
- `oraculo/CfgVerificacao.png` ↔ `capturas/demo-1600x1000/1600x1000-s13-execucao.png`

**Cobertura e limites:**
- Cobertos: as 8 telas, inteiras, no tema Claro, em escala 1.
- Os gráficos do oráculo estão em animação. Neles comparei só moldura, eixos, rótulos e valores declarados (adaptação 17).
- Comportamento (hover, dicas, ordem de Tab) não é observável em captura estática.

**Regra:** "mesmas regiões, ordem, textos, ícones, cores e proporções; diferenças só nas adaptações registradas; nenhum achado de severidade média ou superior."

**Observado:**
- **Geometria idêntica ao pixel:**
  - colunas de S12: 348 | 841 | 334, com bordas em x=53/402/409/1251/1258/1593;
  - faixa de boas-vindas de S01, grade, inspetor e rodapés de S13 nas mesmas coordenadas.
- **Textos:** chegam a ficar 1 px acima do canvas (adaptação 27). Os menus acumulam até 2 px (adaptação 19).
- **Diferenças cobertas por adaptação:**
  - assinatura no lugar de "OX" (11);
  - marcador e chip "Demonstração" (21);
  - foco no campo Pesquisar e no item da árvore (20);
  - "Em breve", Densidade com 2 opções, cor única, sem "Seguir o sistema", rodapé "As preferências valem somente nesta sessão." e Aplicar esmaecido (4);
  - prévia de Alto contraste (8);
  - tabela de atalhos real, coluna Quando com 130, sem linha selecionada e linha de "sem conflitos" (4, 22, 30);
  - marca de seleção das caixas (28);
  - marcas TS/R desenhadas por traço (33);
  - negrito trocado por seminegrito (18);
  - placeholders sem atalho e em cor de token (3, 4).
- **Rodapé de Teclado e Permissões:** o canvas diz "Salvo em ~/.config/ox/settings.toml" e a captura mostra o rodapé de sessão. Aceitei pela adaptação 4 (rodapé reflete o estado real) combinada com a 29.
- **Restam três diferenças sem adaptação:** achados 1, 2 e 3, todos Baixos.

**Estado: APPROVED** (apenas achados Baixos).

## AC-02 — chrome da bancada

**Inputs:**
- `oraculo/Plugins.png` e `oraculo/Tarefas.png`.
- Demonstração: `1600x1000-s12.png`, `1600x1000-s12-dock.png`, `1600x1000-tarefas.png`.
- Real: `1600x1000-s12.png`, `1600x1000-s12-dock.png`, `1600x1000-tarefas.png`, `1600x1000-s12-escuro.png`, `1600x1000-s12-contraste.png`.
- Largura mínima: `real-1024x768/1024x768-s12.png`.

**Cobertura e limites:**
- Medi a geometria por faixas de pixels em x=900/1400 e y=800, em todos os temas.
- O conteúdo de Tarefas fica fora do escopo (só o chrome foi comparado).
- Menus suspensos e a paleta não aparecem nas capturas.

**Regra:** barra de título 38, barra de ferramentas 34+1, abas 30+1, trilho 46+1, barra de status escura, menus e controles na ordem do canvas.

**Observado:**
- **Medidas idênticas ao oráculo:** título y 0–37; ferramentas 38–71 com borda em 72; abas 73–102 com borda em 103; trilho x 0–45 com borda em 46; respiro de 6 px até os painéis.
- **Barra de status:** escura, (36,60,89) como no canvas.
- **Ordem dos elementos:**
  - menus Arquivo…Ajuda;
  - seletor de projeto, branch, Ir para… com Ctrl+K, agentes, engrenagem e perfil;
  - na barra de ferramentas: Voltar/Avançar, Salvar, Desfazer, Perfil, alvo, Executar tarefa, Verificar, Cancelar, Nova sessão do agente;
  - ícones do trilho idênticos, inclusive o estado ativo de Tarefas e de Plugins.
- **Cores de demonstração (Verificar, Executar):** conferem.
- **Temas Escuro e Alto contraste:** mantêm a mesma geometria.
- **1024 px:** o indicador de agentes é omitido (adaptação 15).
- **Segundo documento na faixa de abas:** diferença coberta pela adaptação 13.
- **Faixa de abas:** sem botão de painel, igual ao canvas. O texto de `surfaces.md` contradiz isso (achado 7, documental).

**Estado: APPROVED.**

## AC-03 — modo real (parte observável)

**Inputs:** todas as capturas de `capturas/real-1600x1000/` e `capturas/real-1024x768/`.

**Cobertura e limites:**
- Cobertos: S01 com e sem histórico, S02, S12 com e sem painel, as seis páginas de S13, Tarefas e os temas.
- Uma captura não prova a origem dos valores. Julguei pela coerência interna:
  - "Prazo 10 segundos" aparece igual em Tarefas e em S13;
  - limite 20 do histórico;
  - "Somente você" e "Sempre · regra da constituição" são regras do produto;
  - o alvo "x86_64-linux" bate com o host, e "X11" com a captura via Xwayland.

**Regra:** AC-03, RQ-02 e POL-09. Além disso, `surfaces.md`: "Models, Agents, Permissions (including Pedidos) and Execution keep the canvas rows; without a demonstration each integration value reads unavailable with its reason."

**Observado:**
- Nenhum dado do canvas aparece fora da demonstração. Agentes, provedores, plugins, regras, sessões e métricas aparecem vazios ou "Indisponível · motivo".
- Modelos mantém a moldura do gráfico com o motivo (adaptação 31). Agentes mantém as linhas do formulário (adaptação 35). Permissões mantém a matriz com "Não aplicada" e os Pedidos.
- S01 usa os grupos por tempo e "Reabrir último projeto" (adaptação 2). O cartão "Sem registro" está coberto pela adaptação 25.
- Ações sem efeito ficam rebaixadas e trazem motivo visível ("Disponível quando o Plugin Host estiver conectado ao desktop").
- **Exceção estrutural:** Execução real troca os cartões de perfil e as medianas por um único estado vazio (achado 6, Baixo).

**Estado: APPROVED.** O critério literal é cumprido; o achado 6 é estrutural, não de veracidade.

## AC-05 — S02, painel de ferramentas, três temas e largura mínima

**Inputs:**
- S02: `demo-1600x1000/1600x1000-s02.png`, `real-1600x1000/1600x1000-s02.png`, `1600x1000-s02-escuro.png`, `1600x1000-s02-contraste.png`.
- Painel de ferramentas: `1600x1000-s12-dock.png` (demonstração e real), `1600x1000-s12-dock-escuro.png`, `1600x1000-s12-dock-contraste.png`.
- Temas: `1600x1000-tema-escuro.png`, `1600x1000-tema-contraste.png`, `1600x1000-s12-escuro.png`, `1600x1000-s12-contraste.png`, `1600x1000-s13-escuro.png`, `1600x1000-s13-contraste.png`.
- 1024×768: `1024x768-s01.png`, `1024x768-s02.png`, `1024x768-s12.png`, `1024x768-s13.png`, `1024x768-s13-teclado.png`, `1024x768-s13-permissoes.png`.

**Cobertura e limites:**
- Nos temas Escuro e Alto contraste, S13 só tem a página Geral capturada.
- Não há captura do painel de ferramentas a 1024 px.
- Sem tecnologia assistiva nem hover, então as dicas com motivo não foram vistas.

**Regra:** campos, botões, cabeçalhos e cores do canvas; sem corte, sobreposição ou texto ilegível. Também: comandos indisponíveis distinguíveis dos disponíveis em todos os temas (adaptação 32 e DESIGN: "differ from enabled ones by shape as well as color").

**Observado:**
- S02 segue o cabeçalho de S01 e os campos do canvas (adaptação 9).
- O painel de ferramentas usa abas sublinhadas e estado vazio com glifo e motivo.
- **Contraste medido** (os textos esmaecidos ficam em 5,0–7,3:1 nos três temas):

| Elemento | Claro | Escuro | Alto contraste |
|---|---|---|---|
| Caminho de projeto em S01 | 5,98:1 | 7,29:1 | 11,58:1 |
| Comando indisponível na barra de ferramentas | 3,75:1 | 5,31:1 | 3,62:1 |
| Comando disponível na barra de ferramentas | 6,94:1 | 8,68:1 | 13,64:1 |

- A 1024 px não há corte nem sobreposição. As colunas laterais rolam com barra visível e os caminhos são abreviados no meio. Em S13 Permissões, abaixo de 1280 px, o cadeado sai dos chips, como manda `surfaces.md`.
- Barra de status com régua superior no Alto contraste (y=975).
- **Restam dois defeitos:** achados 4 e 5, Baixos.

**Estado: APPROVED** (apenas achados Baixos).

## Achados

1. **S13, demonstração — tabelas de Teclado, Modelos, Agentes e Regras salvas de Permissões. Baixa.**
   - **Evidência — divisórias do cabeçalho:** na captura elas ocupam a altura total do cabeçalho (26 px). Em `1600x1000-s13-teclado.png`, x=397/1094/1284/1414, y=292–317. No canvas são traços curtos centrados, de 15 px: `CfgTeclado.png` x=397/1094/1284/1384, y=298–312. O mesmo vale para Modelos (y=115–140 na captura; no oráculo nenhum traço em y+16) e Permissões (y=488–513).
   - **Evidência — régua extra:** a captura acrescenta uma régua em x=1574, colada à borda da tabela em x=1575, em Teclado, Modelos e Permissões. A borda direita do cabeçalho fica com 2 px; no canvas não existe essa régua.
   - **Impacto:** detalhe de proporção e acabamento, repetido em todas as tabelas de S13. Não afeta a leitura.

2. **S13 Teclado e atalhos (demonstração e real) — campo "Pesquisar comando ou atalho". Baixa.**
   - **Evidência:** o placeholder começa em x=325; no canvas, em x=328 (`CfgTeclado.png` × `1600x1000-s13-teclado.png`, y≈262–277). A lupa fica igual, em x=308–316, então o espaço entre ícone e texto cai de 11 para 8 px.
   - **Contexto:** os outros campos de busca conferem (S13 árvore x=41, S01 x=807). O campo não está focado, então a adaptação 23 não se aplica.
   - **Impacto:** desalinhamento localizado.

3. **S12 demonstração — campo "Pesquisar instalados" e botão de filtro. Baixa.**
   - **Evidência (`Plugins.png` × `1600x1000-s12.png`, y≈184–200):**

| Elemento | Canvas | Captura |
|---|---|---|
| Lupa | x=68–76 | x=70–78 (+2) |
| Início do texto | x=88 | x=87 |
| Borda direita do campo | x=362 | x=363 |
| Ícone de filtro | x=379–383 | x=381–384 |

   - **Impacto:** deslocamentos de 1–2 px num único controle.

4. **S12 com painel de ferramentas — demonstração e real, nos três temas. Baixa.**
   - **Evidência:** com o painel aberto, os separadores horizontais caem em posição subpixel:
     - a borda inferior dos painéis aparece em y=707–708 como duas linhas a meia intensidade, (229,234,240) e (233,238,243), contra (213,222,232) nítido sem o painel (y=969);
     - o topo do painel fica em y=714–715;
     - o sublinhado da aba Problemas se espalha por 3 linhas (y=743–745: (142,175,204), (40,103,159), (177,198,218)) em vez de 2 linhas sólidas;
     - os cantos não fecham com as bordas verticais, que continuam nítidas (recorte em x≈380–440).
     - No Alto contraste o padrão se repete: y=706–707 e 713–714.
   - **Impacto:** separadores borrados e mais fracos em toda a largura da bancada sempre que o painel está aberto.

5. **Alto contraste — estado indisponível de botões e categorias "Em breve" diferenciado quase só pela forma. Baixa.**
   - **Evidência:**
     - `1600x1000-s13-contraste.png`, Aplicar desabilitado (x≈1468–1532, y≈960–988): texto (202,217,235) a 9,2:1, contra 15,7:1 do Cancelar habilitado. O fundo "rebaixado" (24,50,74) é mais claro que a página (11,24,42), o que dá aparência de botão elevado.
     - O mesmo acontece em "Nova janela" (`1600x1000-tema-contraste.png`, x≈1316–1428, y≈211–241), em Instalar/Ativar/Desinstalar (`1600x1000-s12-contraste.png`, x≈686–975, y≈280–309) e nas categorias "Em breve" da árvore de S13 (12,4:1 contra 16,9:1).
     - Nos temas Claro e Escuro a diferença é de 2,2–2,5× (Aplicar 5,0:1 contra 12,5:1; 6,2:1 contra 13,7:1). No Alto contraste cai para 1,7×.
   - **Avaliação:** cumpre a letra da adaptação 32 (botões rebaixados sem borda). Mesmo assim, enfraquece o "shape as well as color" de DESIGN, e o próprio produto já mistura a cor pela metade no Alto contraste para a barra de ferramentas e para Importar/Exportar.
   - **Impacto:** risco de ler botão indisponível como disponível no Alto contraste. Há recuperação: motivo visível em S12, dica e rótulo "Em breve".

6. **S13 Execução e verificação, modo real. Baixa.**
   - **Evidência:** a seção "Perfis de verificação" troca os 3 cartões e as 3 linhas de medianas (Rápido, Padrão, Completo — canvas e demonstração em y≈114–300) por um único estado vazio, "Nenhum perfil configurado" (`real-1600x1000/1600x1000-s13-execucao.png`, y≈140–220). "Oráculo e evidência" sobe de y=329 para y=274.
   - **Avaliação:** nenhuma adaptação registra isso. Em Modelos, a adaptação 31 mantém faixa, régua e grade vazias com o motivo dentro; aqui a estrutura do canvas desaparece.
   - **Impacto:** não há dado falso. O desvio é contra "mesma estrutura do canvas" pedido pelo usuário e contra a linha de `surfaces.md` que manda manter as linhas do canvas.

7. **Contrato documental — `surfaces.md`, "Canvas v3 fidelity", Workbench chrome. Baixa.**
   - **Evidência:** o texto diz "document tab strip 30 with the current document, close (= Voltar) and the tool-dock toggle". Nenhuma captura tem controle na faixa de abas: varri x=240–1600, y=75–101 em s12 demonstração, s12 real e s12-dock, e não há nada. O canvas também não tem, e a adaptação 10 diz que o painel abre só por Exibir e Ctrl+J.
   - **Impacto:** a implementação está correta frente ao oráculo, mas o contrato contradiz a adaptação e a captura. É uma falha de registro (RQ-01), não visual.

## Pontos que não são achados

- **Gráfico de Desempenho em s12-dock:** o corte do gráfico (rótulo "24 ms" em y≈703–706) acontece dentro de um painel rolável com barra visível (adaptação 5).
- **Cartão "Clonar repositório" a 1024 px:** fica abaixo da dobra na coluna lateral de S01 1024, que rola.
- **"Tela inicial" no título de S01:** pode ter traço levemente mais fino que o canvas (cerca de 7% menos tinta). A evidência é inconclusiva (antialiasing), por isso não registrei achado.
- **Não verificável por captura:** dicas com motivo, ordem de foco, o fato de botões desenhados "como o canvas" na demonstração não terem ação, e o comportamento de "Criar e abrir" com campos vazios em S02.
