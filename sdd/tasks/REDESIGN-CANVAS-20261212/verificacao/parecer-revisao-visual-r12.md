<!-- Relatório final do revisor visual independente, rodada 12, transcrito sem edição. -->

## Parecer de revisão visual, rodada 12

Trabalhei só com os arquivos da pasta `revisao-visual-r12/`. Cada captura foi comparada com o render do oráculo na mesma largura (1600×1000), região por região: barra de título, cabeçalhos, listas e tabelas, painéis laterais, rodapés e barra de status. Para isso montei recortes lado a lado com ampliação de 1,2 a 4×, mapas de diferença por blocos de 50 px e medições de pixel com PIL: transições de cor em colunas e linhas fixas, caixas delimitadoras de texto e razão de contraste. Os arquivos de trabalho estão em `/tmp/claude-1000/s/722254500643/scratchpad/revisao-visual-r12/_rev/`.

**Resultado geral:** os quatro critérios ficam **APPROVED**. Não há achado de severidade Média ou superior. Encontrei 4 achados de severidade Baixa e uma observação, listados no fim.

### AC-01: S01, S12 e S13 (seis páginas) em modo demonstração

- **Método:** captura nativa a 1600×1000, tema Claro, lado a lado com o oráculo. Mapa de diferença por blocos; geometria medida por transições de pixel; texto medido por caixa delimitadora.
- **Inputs:**
  - `oraculo/Main.png` ↔ `demo/1600x1000-s01.png`
  - `oraculo/Plugins.png` ↔ `demo/1600x1000-s12.png`
  - `CfgGeral` ↔ `s13`, `CfgTeclado` ↔ `s13-teclado`, `CfgModelos` ↔ `s13-modelos`, `CfgAgentes` ↔ `s13-agentes`, `CfgPermissoes` ↔ `s13-permissoes`, `CfgVerificacao` ↔ `s13-execucao`
- **Cobertura e limites:**
  - Cobre as 8 superfícies do critério, todas as regiões.
  - Os gráficos do oráculo estão em animação: Linguagens e Sessões em S01, Memória e Latência em S12, Consumo em Modelos. Comparei só moldura, eixos e posição; os valores das barras não são verificáveis contra o render (adaptações 17 e 7).
  - Hover, foco e teclado não se estabelecem por captura.
- **Regras citadas:** objetivo.md AC-01; surfaces.md "Canvas v3 fidelity"; DESIGN.md "Canvas v3 fidelity successor".
- **Observado — geometria idêntica ao pixel:**
  - S12: trilho 0–45 com borda em 46; colunas com bordas em 53/54, 402/403, 409/410, 1251/1252, 1258/1259 e 1593.
  - Faixas do chrome: título 0–37, ferramentas 38–71 com borda em 72, abas 73–102 com borda em 103.
  - S13: árvore com 260; rodapé com borda em 947.
  - Tabela de Agentes: linhas em 141, 176, 211, 246, 281, 316 e 380, iguais às do oráculo.
- **Observado — textos, ícones, chips, cores e ordem:** coincidem. As diferenças restantes estão todas cobertas por adaptações registradas, nas quais me apoiei:
  - 3: placeholders sem atalho.
  - 4: "Em breve", tema "Seguir o sistema" omitido, cor de destaque única, Densidade com duas opções, legenda de Animações, rodapé e marcador "Alterado" só com mudanças reais, atalhos reais e linha sem conflito, "Restaurar esta página" esmaecido, sem alça de redimensionamento.
  - 7: rótulos de grupo sem espaçamento entre letras.
  - 8: prévia do cartão Alto contraste.
  - 11: assinatura no lugar de "OX".
  - 12: texto do cartão "Novo projeto".
  - 13: segundo documento na faixa de abas.
  - 20: anel de foco no Pesquisar e na árvore; conferi que preenchimento #dceaf8 e marcador lateral #28679f continuam por baixo do anel.
  - 21: marcador "Demonstração".
  - 22: tabela de atalhos sem linha selecionada.
  - 27: texto 1 px acima. Linha de base medida −1 px; o topo das minúsculas nos cabeçalhos de tabela chega a −2 px porque a altura-x fica 1 px maior.
  - 33: letras "TS" desenhadas por traço.
  - 34: amostra de cor de destaque.
- **Estado: APPROVED**, com o achado Baixa 1.

### AC-02: chrome da bancada

- **Método:** medição das faixas por transições de pixel e recortes ampliados do chrome e do trilho.
- **Inputs:**
  - `oraculo/Plugins.png` e `oraculo/Tarefas.png` (só o chrome).
  - `demo/s12`, `demo/s12-dock`, `demo/tarefas`.
  - `real-1600x1000/s12`, `s12-dock`, `tarefas`.
- **Cobertura e limites:** S12 com e sem painel de ferramentas, e Tarefas. Menus abertos e paleta não foram capturados.
- **Regras citadas:** AC-02; surfaces.md "Workbench chrome"; adaptações 10, 13, 15, 19, 21 e 32.
- **Observado:**
  - Alturas exatas: título 38, ferramentas 34+1, abas 30+1, trilho 46+1.
  - Barra de status escura.
  - Menus Arquivo…Ajuda, seletor de projeto, branch, Ir para… com Ctrl+K, agentes, engrenagem e RB na ordem do canvas. A deriva dos menus é de até 2 px (adaptação 19).
  - Ícones da barra de ferramentas com as cores do canvas. Os ícones do trilho são iguais, com o destaque correto em Tarefas e em Plugins.
  - No modo real, os comandos sem ação ficam no papel fraco e Perfil/alvo ficam rebaixados (adaptação 32). Contraste medido no Claro: habilitado 6,94:1, indisponível 3,75:1.
- **Estado: APPROVED.**

### AC-03 (parte visível em captura): modo real sem dados fictícios

- **Método:** inspeção de todas as capturas sem demonstração.
- **Inputs:**
  - `real-1600x1000/`: s01, s01-vazio, s02, s12, s12-dock, as seis páginas de s13, tarefas.
  - `real-1024x768/*`.
- **Cobertura e limites:** não consigo confirmar por imagem a origem de "x86_64-linux", "RB" e "Rust 1.99"; os três são plausíveis e coerentes com a adaptação 6. O comportamento dos hints com motivo não aparece nas capturas.
- **Regras citadas:** RQ-02; POL-09; surfaces.md ("Models, Agents, Permissions… keep the canvas rows"); adaptações 1, 2, 24, 25, 29, 31, 35 e 36.
- **Observado:**
  - Não vi nenhum dado do canvas fora da demonstração.
  - S12: listas vazias com glifo e motivo ("Plugin Host ainda não está conectado…"); valores "Indisponível · host não iniciado"; ações rebaixadas.
  - S13: Modelos, Agentes, Permissões e Execução mantêm todas as linhas do canvas com "Indisponível · motivo". Modelos mantém grade vazia com a frase. Execução mostra três cartões tracejados "Perfil não configurado". Permissões usa "Não aplicada" com a nota do cabeçalho e "Nenhuma regra salva".
  - S01: grupos por tempo, "Sem tarefa registrada", "Sem registro", "Reabrir último projeto"; o estado vazio tem motivo.
  - Barra de status honesta: "Plugin Host não conectado", "Nenhum provedor de IA conectado", "X11".
- **Estado: APPROVED**, com o achado Baixa 2.

### AC-05: S02, painel de ferramentas, temas e largura mínima

- **Método:** inspeção visual, razão de contraste (WCAG) entre a cor dominante e a cor de maior contraste em cada caixa, e verificação de corte e sobreposição.
- **Inputs:**
  - `demo/s02`, `real/s02`, `demo/s12-dock`, `real/s12-dock`.
  - Escuro e Alto contraste: `tema-*`, `s02-*`, `s12-*`, `s12-dock-*`, `s13-*`.
  - 1024×768: s01, s02, s12, s13, s13-teclado, s13-permissoes.
- **Cobertura e limites:**
  - Escuro e Alto contraste só existem a 1600, e em S13 só para Geral e aparência; a 1024 só há o tema Claro.
  - Não há captura de um interruptor habilitado e desligado, então não consigo comparar com os interruptores indisponíveis.
  - Contraste calculado sobre pixels opacos não estabelece conformidade (DESIGN §10).
- **Regras citadas:** AC-05; DESIGN §10 e §14; adaptações 8, 9, 26, 32 e 37.
- **Observado:**
  - S02 segue o cabeçalho de S01, com rótulos persistentes, campos com borda, botão primário azul e caixa "Destino completo" (adaptação 9).
  - O painel de ferramentas tem abas sublinhadas e estado vazio com glifo e motivo.
  - A 1024 não há corte nem sobreposição: S12 em duas colunas mais uma linha (adaptação 5), indicador de agentes omitido (adaptação 15), coluna de capacidade de Permissões sem cadeado, inspetor de S01 e S13 com barra de rolagem visível, Sessões só com a frase (adaptação 2).
  - Texto essencial com contraste de 5,3 a 16,9:1 nos três temas.
  - Indisponíveis distinguíveis por forma (rebaixado, sem borda) e por cor.
- **Estado: APPROVED**, com os achados Baixa 3 e 4 e a observação 5.

### Achados

1. **Regras de 1 px em posição fracionária, desfocadas em duas linhas** (demo, Claro). Severidade: **Baixa**.
   - Evidência em `demo/1600x1000-s01.png`, grade "Última sessão" (x 1236–1583): as regras caem em y 416–417, 443–444 e 470–471, com #f2f4f7 e #fafbfc. No oráculo são linhas nítidas #eef1f5 em 417, 444 e 471, e as linhas ficam deslocadas cerca de 0,5 px.
   - Mesma evidência em `demo/1600x1000-s13.png`, separador do rodapé da árvore (x 0–259): y 941–942 com #ecf0f4 e #dce4ec, contra #d5dee8 nítido em 941 no oráculo.
   - Impacto: divisórias mais fracas que no canvas, só cosmético.
2. **Valores não configuráveis desenhados como campos com borda, iguais a campos ativos** (modo real, todos os temas). Severidade: **Baixa**.
   - Evidência em `real/s13.png`, Fontes, Interface (661–860 × 440–464) e Editor e terminal (661–860 × 481–505); também em `s13-escuro` e `s13-contraste`.
   - Mesma evidência em `real/s13-teclado.png`, Esquema "Ox (padrão)" (661–860 × 123–147).
   - São caixas brancas com borda, como o campo ativo "Pesquisar configurações", mas sem ação. A regra de DESIGN ("unavailable… drop their outline") e a adaptação 32 pedem forma diferente para o que não tem ação.
   - Impacto: parecem editáveis. O motivo ao lado ("embutida, não configurável", "Outros esquemas ainda não estão disponíveis") reduz a confusão.
3. **Alto contraste: a grade vazia de "Sessões · 14 dias" desaparece.** Severidade: **Baixa**.
   - Evidência em `real-1600x1000/1600x1000-tema-contraste.png`, x 1235–1583 e y 510–597: só a linha de base em y 598 (#3d5d80) e a frase.
   - No Claro (`real/s01`) as linhas de grade aparecem em 527, 544, 562 e 579; no Escuro aparecem bem fracas (#15181c sobre #1e2126).
   - Impacto: a 1600 a moldura de gráfico vazio deixa de ser legível no Alto contraste, sem perda de informação, porque a frase de indisponibilidade continua visível.
4. **Alto contraste: o texto de exemplo dos campos é quase tão claro quanto o texto normal.** Severidade: **Baixa** (risco).
   - Evidência em `real/1600x1000-s02-contraste.png`, "meu-projeto" (507–580 × 238–256) e "/caminho/da/pasta" (505–645 × 303–321): #cad9eb sobre #101f32 (11,6:1), a mesma cor do texto secundário.
   - Impacto: pode ser lido como valor já preenchido. Os rótulos persistentes e o cursor no início (adaptação 23) atenuam o risco.
5. **Observação, sem severidade:** no Alto contraste, o combo "Perfil" indisponível fica com 2,68:1 (`real/s12-contraste.png`, 180–215 × 45–66) e os botões Instalar, Ativar e Aplicar com 3,09:1. É o efeito declarado nas adaptações 32 e 37 (mistura pela metade). Controles inativos são isentos na WCAG, mas a leitura nesse tema fica no limite.

**Não verificável por captura:** foco e teclado, hints com motivo, rolagem efetiva dos painéis e valores de gráfico do canvas, que no oráculo estão em animação.

Cada critério foi julgado pela regra do objetivo.md (só achado Média ou superior reprova). Pela régua "igual ao canvas", os achados 1 e 2 seriam os primeiros a corrigir: o 1 é a única diferença de pixel no modo demonstração fora das adaptações, e o 2 contraria a regra de forma diferente para o que não tem ação.
