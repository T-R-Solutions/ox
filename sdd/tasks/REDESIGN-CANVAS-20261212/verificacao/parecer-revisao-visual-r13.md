<!-- Relatório final do revisor visual independente, rodada 13, transcrito sem edição. -->

Revisão visual, rodada 13. Usei só os arquivos da pasta revisao-visual-r13; os arquivos de trabalho estão em `_rev/` dentro dela.

**Resultado:** não encontrei nenhum achado de severidade Média ou superior. Os quatro ACs ficam APPROVED. Há três achados de severidade Baixa (lista no fim).

**Método geral:** comparei cada captura com o oráculo na mesma largura (1600). Usei recortes lado a lado ampliados de 2× a 4×, varredura de pixels por coluna e por linha (alturas, bordas, linhas de grade), extensão horizontal dos textos (menus, barra de ferramentas, rodapés) e um diff por blocos de 40 px que tolera 1 px de deslocamento. Também medi a razão de contraste WCAG por elemento nos três temas.

**Limites que valem para todos os ACs:**
- Só capturas estáticas. Teclado, foco real, hover e tecnologias assistivas não foram avaliados.
- Escuro e Alto contraste de S13 só existem para "Geral e aparência".
- As capturas a 1024×768 existem só no tema Claro.

---

## AC-01: S01, S12 e as seis páginas de S13 na demonstração correspondem ao canvas

**Inputs:**

| Oráculo | Captura (demo-1600x1000) |
|---|---|
| oraculo/Main.png | 1600x1000-s01.png |
| oraculo/Plugins.png | 1600x1000-s12.png |
| oraculo/CfgGeral.png | 1600x1000-s13.png |
| oraculo/CfgTeclado.png | 1600x1000-s13-teclado.png |
| oraculo/CfgModelos.png | 1600x1000-s13-modelos.png |
| oraculo/CfgAgentes.png | 1600x1000-s13-agentes.png |
| oraculo/CfgPermissoes.png | 1600x1000-s13-permissoes.png |
| oraculo/CfgVerificacao.png | 1600x1000-s13-execucao.png |

**Cobertura:** as 8 páginas, região por região:
- barra de título e cabeçalho;
- faixa de boas-vindas;
- grade de recentes;
- inspetor;
- painéis de S12;
- árvore, cabeçalho e trilha de navegação de S13;
- seções;
- tabelas;
- gráficos;
- rodapé;
- barra de status.

**Limites:** os gráficos do oráculo estão em animação (adaptação 17), então comparei moldura, eixos e grade.

**Regra:** AC-01 exige mesmas regiões, ordem, textos, ícones, cores e proporções, com diferenças só nas adaptações registradas.

**Observado:**
- **Geometria idêntica ao pixel:**
  - colunas de S12: lista até x=401, separadores em 402 a 409, detalhe de 410 a 1250, lateral de 1259 a 1592;
  - linhas de grade da latência (575, 593, 628, 663, 698, 733) e de consumo em Modelos (691 a 849);
  - grade de Sessões de S01 (546 a 616);
  - item selecionado da árvore de S13: marcador lateral x 0–1, linhas y 112–139;
  - alturas do cabeçalho de S01 (40 + 94) e do cabeçalho e rodapé de S13 (36; rodapé a partir de y=947);
  - cores da barra de status idênticas, por exemplo texto (220,230,241) sobre (36,60,89).
- **O diff por blocos só acusa áreas cobertas por adaptações:**
  - assinatura (11);
  - chip e marcador "Demonstração" (21);
  - "Em breve" na árvore (4);
  - cartão Alto contraste e "Seguir o sistema" omitido (4 e 8);
  - Densidade com dois valores e cor de destaque única (4 e 34);
  - rodapé sem "1 alteração não aplicada" e sem "Salvo em…" (4);
  - tabela de Teclado com atalhos reais, coluna Quando de 130, linha de "sem conflitos" no lugar da faixa e nenhuma linha selecionada (4, 22, 30);
  - área de instruções sem alça (4);
  - marcas de seleção (28);
  - placeholders sem atalho (3);
  - legenda "Pasta vazia no destino escolhido" (12);
  - gráficos animados no oráculo (17).
- **Desvios de texto:** 1 a 2 px, dentro das adaptações 19 e 27. Exemplos: "development" na barra de título em 743–821 contra 741–818 no canvas; "Importar configurações" 1 px à esquerda.
- **Desvio fora de adaptação:** só o separador da barra de ferramentas (achado 1, Baixa).

**Estado:** APPROVED.

## AC-02: chrome da bancada

**Inputs:**
- Oráculo: oraculo/Plugins.png e oraculo/Tarefas.png.
- Demo: 1600x1000-s12.png, 1600x1000-s12-dock.png e 1600x1000-tarefas.png.
- Real: 1600x1000-s12.png, 1600x1000-s12-dock.png e 1600x1000-tarefas.png.

**Cobertura:** alturas e larguras medidas por varredura (x=900 e y=800), extensão horizontal dos menus e da barra de ferramentas, abas, trilho e barra de status.

**Limites:** o conteúdo de Tarefas está fora do escopo. A segunda aba "Plugins" segue a adaptação 13.

**Regra:** barra de título 38, barra de ferramentas 34, abas 30 e trilho 46 (cada um mais 1 de borda), barra de status escura, ordem do canvas.

**Observado:**
- Medidas idênticas ao oráculo:

  | Elemento | Faixa medida | Borda |
  |---|---|---|
  | Barra de título | y 0–37 | sem borda, igual ao oráculo |
  | Barra de ferramentas | y 38–71 | y 72 |
  | Abas | y 73–102 | y 103 |
  | Trilho | x 0–45 | x 46 |

- Barra de status (36,60,89) igual à do canvas.
- Menus, seletor de projeto, branch, campo Pesquisar e indicador de agentes estão na ordem do canvas, com desvio de até 2 px (adaptação 19).
- O anel de foco no campo Pesquisar segue a adaptação 20.
- O modo real segue as adaptações 32 e 15.

**Estado:** APPROVED, com o achado 1 (Baixa).

## AC-03, parte visual: sem dados fictícios fora da demonstração

**Inputs:** todas as capturas real-1600x1000 e real-1024x768, incluindo s01-vazio.

**Cobertura:** todos os textos de valor em S01, S02, S12, nas seis páginas de S13, em Tarefas, na barra de título, na barra de ferramentas e na barra de status.

**Regra:** RQ-02, POL-09 e as adaptações 1, 25, 31, 35 e 36.

**Observado:**
- **Barras de título e de status com fatos reais ou ausências declaradas:** "Nenhum projeto", "Nenhum agente", "Plugin Host não conectado", "Nenhum provedor de IA conectado", "X11", "Rust 1.99", "Nenhum projeto aberto".
- **S01:** projetos-fixture com idade relativa (adaptação 24), "Sem tarefa registrada", "Sem Git", cartão "Sem registro" com fatos lidos, e Sessões com a frase de indisponibilidade dentro da grade, sem encostar em linha (texto em y 785–795 em Modelos; linha em 798).
- **S12:** três estados vazios com glifo e motivo; ações rebaixadas com o motivo "Disponível quando o Plugin Host…".
- **S13:**
  - Modelos, Agentes, Permissões e Execução mantêm as linhas do canvas com "Indisponível · motivo";
  - matriz de permissões com "Não aplicada";
  - cartões de perfil tracejados com o texto "Perfil não configurado".

Nenhum valor da demonstração aparece no modo real.

**Estado:** APPROVED.

## AC-05: S02, painel de ferramentas, três temas e largura mínima

**Inputs:**
- real-1600x1000: s02, s02-escuro, s02-contraste, s12-dock, s12-dock-escuro, s12-dock-contraste, s12-escuro, s12-contraste, s13-escuro, s13-contraste, tema-escuro, tema-contraste.
- real-1024x768: s01, s02, s12, s13, s13-teclado, s13-permissoes.
- Demo: s02 e s12-dock.

**Cobertura:** linguagem visual (cabeçalho, campos, botões, abas sublinhadas, estado vazio com glifo), corte e sobreposição, e contraste medido por elemento em Claro, Escuro e Alto contraste.

**Limites:**
- Escuro e Alto contraste de S13 só em Geral.
- 1024×768 só no Claro.
- Não há toggle desligado e disponível nas capturas para comparar com os toggles indisponíveis de S13 ("Retomar sessão", "Mostrar custos", "Acordes"). Esse ponto fica inconclusivo.

**Regra:** AC-05, DESIGN §14 (texto essencial legível, ação crítica sem corte) e as adaptações 2, 5, 9, 15, 26, 32, 37, 39 e 40.

**Observado:**
- **S02** segue o cabeçalho de S01 e os campos do canvas. Placeholders legíveis: 5,98:1 no Claro, 7,29 no Escuro, 5,86 no Alto contraste.
- **Painel de ferramentas:** abas sublinhadas e estado vazio com glifo e motivo. Texto ≥ 5,6:1 nos três temas.
- **1024×768:**
  - S12 empilha Plugin Host e Sugeridos (adaptação 5);
  - o indicador de agentes é omitido (adaptação 15);
  - caminhos elididos no meio;
  - a matriz de permissões cabe sem o cadeado;
  - a tabela de atalhos cabe ("Fechar menu, paleta ou configurações sem salvar" termina antes da coluna Atalho);
  - não vi corte nem sobreposição; regiões roláveis cortam no limite com barra de rolagem.
- **Comandos indisponíveis da barra de ferramentas:**

  | Tema | Indisponível | Disponível |
  |---|---|---|
  | Claro | 3,75:1 | 6,94:1 |
  | Escuro | 5,31:1 | 8,68:1 |
  | Alto contraste | 3,62:1 | 13,64:1 |

  São distinguíveis nos três temas, além do peso regular.

**Estado:** APPROVED, com os achados 2 e 3 (Baixa).

---

## Achados

**1. Separador da barra de ferramentas borrado (meio pixel)**
- **Superfície:** barra de ferramentas da bancada, entre Cancelar (■) e "Nova sessão do agente", em todos os modos e temas.
- **Evidência:**
  - demo s12, s12-dock e tarefas: x=607 (236,240,244) e x=608 (220,228,236), y 46–63;
  - real s12: x 613–614, mesmo padrão;
  - oraculo/Plugins.png: 1 px nítido em x=608 (213,222,232).
  - Os separadores em x=74, 147 e 360 coincidem com o canvas.
- **Impacto:** o divisor fica mais fraco e difuso que no canvas e que os outros divisores da mesma barra. Não está coberto pelas adaptações 19 e 27, que tratam de texto.
- **Severidade:** Baixa.

**2. Combos Perfil e alvo indisponíveis com contraste baixo no Alto contraste**
- **Superfície:** barra de ferramentas da bancada, combos Perfil e alvo sem ação, tema Alto contraste.
- **Evidência:** real 1600x1000-s12-contraste.png, s12-dock-contraste.png e tarefas.
  - Rótulo "Perfil" (x 180–213, y 45–65): (98,114,133) sobre o fundo rebaixado (24,50,74), 2,68:1.
  - Ícone do alvo (x≈250–268): 2,38:1.
  - No Claro, o mesmo rótulo tem 3,42:1; no Escuro, 4,79:1.
- **Impacto:** é o texto de menor contraste da bancada e o único abaixo de 3:1. A adaptação 32 manda misturar pela metade os comandos, mas para os combos só define "rebaixados e sem borda", então a combinação mistura + fundo rebaixado não está registrada. O texto continua legível com esforço; o motivo está no hint.
- **Severidade:** Baixa.

**3. Cartão "Clonar repositório" não esmaecido no Alto contraste**
- **Superfície:** S01, cartão "Clonar repositório" (indisponível), tema Alto contraste.
- **Evidência:** real 1600x1000-tema-contraste.png, cartão em x 1236–1583, y 805–864.
  - O título e a legenda usam (202,217,235) sobre (11,19,32), 12,97:1, praticamente o mesmo papel dos cartões disponíveis ("Novo projeto": título 15,72, legenda 11,58).
  - No Claro e no Escuro o mesmo cartão usa o papel esmaecido (5,67 e 7,04, contra 12,46 e 13,73 dos títulos disponíveis).
- **Impacto:** no Alto contraste, a indisponibilidade fica só na borda tracejada e no chip "Em breve". A adaptação 37 cobre botões rebaixados e o "Em breve" da árvore, não este cartão.
- **Severidade:** Baixa.

---

**Observações que não são achados:**
- Em S02 real, "Criar e abrir" aparece habilitado com os campos vazios. Captura estática não mostra o resultado do clique.
- No Escuro e no Alto contraste, "Restaurar esta página" aparece como link porque o tema escolhido difere do padrão. Isso é coerente com a adaptação 4.
