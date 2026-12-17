<!-- Relatório final do revisor visual independente, rodada 17, transcrito sem edição. -->

# Parecer de revisão visual, rodada 17

Trabalhei só com os arquivos da pasta `/tmp/claude-1000/s/722254500643/scratchpad/revisao-visual-r17/`. Os arquivos de rascunho (scripts de medição, recortes lado a lado e mapas de diferença) estão na subpasta nova `analise/` dessa mesma pasta.

**Resultado:** os quatro ACs saem APROVADOS. Há dois achados, ambos de severidade Baixa. Não encontrei nenhum achado Média, Alta ou Crítica.

**Método comum a todos os ACs:**
- Li objetivo.md, design-review-SKILL.md, surfaces.md e as seções pertinentes de DESIGN.md (autoridade, §12, §14 e os sucessores de 2026-12-12).
- Comparei captura e oráculo na mesma resolução (1600×1000, escala 1) de três formas:
  - inspeção lado a lado com ampliação de 2× a 4×;
  - mapa de diferença por pixel, com limiar de 40;
  - medições com PIL: altura das faixas por varredura de coluna, posição das bordas de painel e réguas horizontais, caixa de tinta dos textos e razão de contraste WCAG nas capturas de tema.

---

## AC-01: S01, S12 e as seis páginas de S13 em modo de demonstração conferem com o canvas

- **Insumos:**
  - oraculo/Main.png ↔ demo s01
  - oraculo/Plugins.png ↔ demo s12 e s12-dock
  - CfgGeral ↔ s13
  - CfgTeclado ↔ s13-teclado
  - CfgModelos ↔ s13-modelos
  - CfgAgentes ↔ s13-agentes
  - CfgPermissoes ↔ s13-permissoes
  - CfgVerificacao ↔ s13-execucao
- **Cobertura:** todas as regiões, a saber:
  - barra de título ou contexto
  - faixa de boas-vindas
  - cabeçalhos de painel
  - grade de recentes com grupos
  - inspetor (Linguagens, Última sessão, Sessões, Começar)
  - zona de soltar
  - lista de plugins, detalhe com abas e gráficos, Plugin Host e Sugeridos
  - árvore de S13, cabeçalho "Aplicando em", trilha, seções régua | controle, tabelas e matriz
  - rodapés e barra de status
- **Limites:**
  - Os gráficos do oráculo estão em animação (adaptação 17), então só conferi moldura, eixos, grade e posição das barras e dos rótulos, não os valores desenhados.
  - Apenas tema Claro, como pede o AC.
- **Regra:** AC-01, mais as adaptações 3, 4, 7, 11, 12, 13, 17, 18, 19, 20, 21, 22, 27, 28, 30 e 34.
- **Observado:**
  - Geometria idêntica ao pixel:
    - bordas de painel de S12 em x = 46, 53, 402, 409, 1251, 1258 e 1593 nos dois arquivos;
    - réguas horizontais de todas as páginas de S13 nas mesmas ordenadas, com uma exceção (achado 1);
    - réguas e linhas da grade de S01 iguais (186, 213, 242, 328, 385…).
  - O mapa de diferença mostra quase só o deslocamento de texto de 1 px (adaptação 27).
  - Ícones, cores de chips, toggles, estrelas e marcas de linguagem conferem.
  - Diferenças que confirmei estar cobertas por adaptações registradas:
    - assinatura (11);
    - placeholders sem atalho (3);
    - "Pasta vazia no destino escolhido" (12);
    - rótulos de grupo sem espaçamento entre letras (7);
    - marcador "Demonstração" na barra de status e chip no cabeçalho de S13 (21);
    - em S13 (4): "Em breve" na árvore, tema "Seguir o sistema" ausente, cor de destaque única, Densidade com Compacta e Confortável, legenda de Animações, rodapé "As preferências valem somente nesta sessão." com Aplicar rebaixado, ausência do ponto e do marcador "Alterado", Restaurar esmaecido;
    - amostra de cor com anel interno (34);
    - Teclado com os atalhos reais, coluna Quando com 130 px e linha de "não há conflitos" no lugar da faixa (4, 22, 30);
    - área de Instruções sem alça de redimensionar (4);
    - prévia do cartão Alto contraste com o tema real (8);
    - Ctrl+K na busca da bancada 2 px à direita, dentro do anel de foco (20).
- **Estado: APPROVED.** Só há o achado Baixa nº 1.

## AC-02: chrome da bancada

- **Insumos:**
  - oraculo/Plugins.png e oraculo/Tarefas.png;
  - demo s12, s12-dock e tarefas;
  - real s12, s12-dock e tarefas.
- **Cobertura:** barra de título, barra de ferramentas, faixa de abas, trilho, barra de status e painel de ferramentas (dock).
- **Limites:** o conteúdo de Tarefas fica fora do escopo (adaptação 13).
- **Regra:** AC-02, surfaces.md ("Canvas v3 fidelity", item "Workbench chrome") e as adaptações 10, 13, 15, 19, 20, 32 e 41.
- **Observado (medido na coluna x=300 e na linha y=500):**
  - barra de título y 0–37 (38);
  - barra de ferramentas 38–71 (34), borda em 72;
  - abas 73–102 (30), borda em 103;
  - trilho x 0–45 (46), borda em 46;
  - barra de status 976–999, escura, igual ao oráculo.
  - Em demo s12-dock, a régua do dock fica em y=714 e as abas sublinhadas em 715–744.
  - A ordem dos menus (Arquivo … Ajuda), do seletor de projeto, do branch, da busca, do indicador de agentes, da engrenagem e do perfil confere. A barra de ferramentas também (←, →, Salvar, Desfazer, dev, x86_64-linux, Executar tarefa, Verificar, Cancelar, Nova sessão do agente).
  - Os textos dos menus ficam a até 2 px (adaptação 19).
  - Os ícones do trilho conferem um a um, inclusive o ativo com cartão.
  - No modo real, os comandos indisponíveis aparecem no papel fraco com peso regular e os combos aparecem rebaixados e sem borda (adaptação 32).
- **Estado: APPROVED.**

## AC-03 (parte visual): sem dados fictícios fora da demonstração

- **Insumos:**
  - real-1600x1000: s01, s01-vazio, s02, s12, s12-dock, as seis páginas de S13 e tarefas;
  - real-1024x768: tudo.
- **Cobertura:** todos os valores visíveis nas superfícies do escopo, no modo real.
- **Limites:**
  - Não consigo verificar pela imagem se as iniciais "RB" vêm da conta do sistema (adaptação 6).
  - Os projetos são fixtures locais declaradas no objetivo.
  - Não verifico comportamento.
- **Regra:** AC-03, RQ-02, POL-09 ("desconhecido não é zero"), surfaces.md (Models, Agents, Permissions e Execution mantêm as linhas do canvas) e as adaptações 1, 2, 24, 25, 29, 31, 35, 36, 38 e 42.
- **Observado:**
  - S01 real:
    - grupos por tempo; "Sem tarefa registrada"; idade relativa;
    - "Última sessão" com "Sem registro" e fatos da pasta;
    - "Histórico de sessões indisponível nesta versão" dentro da grade, sem sobrepor a linha (tinta em y 549–559, linhas em 545 e 562);
    - "Nova janela" rebaixada;
    - barra de status com "Plugin Host não conectado" e "Nenhum provedor de IA conectado".
  - S01 vazio: estados vazios com motivo, filtros indisponíveis.
  - S12 real: listas vazias com motivo; "Indisponível · …" no Plugin Host; ações rebaixadas com o motivo abaixo.
  - S13 real: cada página mantém as linhas do canvas, com "Indisponível · motivo":
    - Modelos com faixa, régua e grade vazias e a frase de indisponibilidade;
    - Agentes com as sete linhas do formulário;
    - Execução com três cartões tracejados "Perfil não configurado";
    - Permissões com "Não aplicada" e "Nenhuma regra salva";
    - valores fixos rebaixados com motivo;
    - interruptores indisponíveis com trilho rebaixado.
  - Nenhum valor do canvas vaza para o modo real: sem provedores, agentes, plugins, métricas, Wayland ou Rust 1.99.1.
- **Estado: APPROVED**, com o limite registrado acima.

## AC-05: S02, painel de ferramentas, três temas e largura mínima

- **Insumos:**
  - S02: demo e real em Claro, real em Escuro e em Alto contraste;
  - s12-dock: demo, real, Escuro e Alto contraste;
  - tema-escuro e tema-contraste (S01);
  - s12-escuro, s12-contraste, s13-escuro, s13-contraste;
  - real-1024x768 (s01, s02, s12, s13, s13-teclado, s13-permissoes).
- **Cobertura:**
  - legibilidade, corte e sobreposição;
  - distinção entre controle disponível e indisponível;
  - contraste medido nos textos-chave.
- **Limites:**
  - Não há S02 nem dock no oráculo (adaptação 9).
  - Escuro e Alto contraste usam valores derivados (adaptação 8).
  - Captura não prova acessibilidade nem foco.
- **Regra:** AC-05, DESIGN.md §14 (texto essencial ilegível, ação crítica cortada) e as adaptações 2, 5, 8, 9, 15, 26, 32, 37, 39 e 40.
- **Observado:**
  - **S02:** segue o cabeçalho de S01 e os campos e botões do canvas.
  - **Dock:** abas sublinhadas e estado vazio com glifo e motivo.
  - **Contraste do texto, Escuro:** texto comum de 6,2 a 11,7:1.
  - **Contraste do texto, Alto contraste:** texto comum de 4,0 a 13,6:1. Os indisponíveis ficam em 3,09 a 3,62:1, o que é coberto pelas adaptações 32 e 37.
  - **Disponível × indisponível:** distinguíveis em todos os temas.
    - Disponível tem borda. Indisponível fica rebaixado, sem borda e com tinta fraca.
    - Exemplos: ← a 13,64:1 contra → a 3,62:1 no Alto contraste; "⋯" contra "Nova janela"; Restaurar azul no Escuro e no Alto contraste (o tema difere do padrão) contra cinza no Claro.
  - **Barras de status no Alto contraste:** têm régua superior (adaptação 8).
  - **A 1024×768:**
    - sem corte de texto essencial;
    - indicador de agentes omitido e busca compacta (adaptação 15);
    - Plugin Host e Sugeridos lado a lado sob o detalhe (adaptação 5);
    - sessões só com a frase (adaptação 2);
    - matriz de permissões sem cadeado nos chips, que cabem;
    - Teclado cabe, com o motivo do Esquema quebrado em duas linhas;
    - o conteúdo além da dobra está em regiões com barra de rolagem visível (S01 inspetor, S13 Geral e Permissões).
- **Estado: APPROVED.** Só há o achado Baixa nº 2.

---

## Achados

**1. S13 Execução e verificação (demonstração, Claro): todo o bloco abaixo das barras de medianas fica 1 px mais baixo que no canvas.**
- **Evidência:** capturas/demo-1600x1000/1600x1000-s13-execucao.png comparada com oraculo/CfgVerificacao.png, coluna x=1000 (e também x=600 e x=1560).
  - Os cartões estão iguais (borda em y=230–231).
  - As barras estão em y≈252/274/296 contra 251/273/295.
  - As réguas seguintes estão todas deslocadas +1: 330/385/436/470/513/540/603/646/683/734 contra 329/384/435/469/512/539/602/645/682/733.
- **Explicação:** a folga entre os cartões e as barras é 1 px maior. Nenhuma adaptação cobre isso: a 27 trata da métrica de texto, não da geometria de bloco. É a única página de S13 com réguas fora da posição do canvas.
- **Impacto:** defeito localizado de alinhamento. Não afeta leitura nem operação.
- **Severidade: Baixa.**

**2. Barra e legenda de Linguagens em S01 (real, temas Escuro e Alto contraste): Rust e TOML ficam quase com a mesma cor.**
- **Evidência:** capturas/real-1600x1000/1600x1000-tema-contraste.png e 1600x1000-tema-escuro.png, barra em y≈296–297, segmento Rust em x≈1300 e segmento TOML em x≈1578, mais os pontos da legenda em y≈315.

  | Tema | Rust | TOML | Contraste entre os dois |
  |---|---|---|---|
  | Alto contraste | (255,154,102) | (240,160,122) | 1,01:1 |
  | Escuro | (224,122,72) | (200,105,63) | 1,27:1 |
  | Claro, referência | (222,106,51) | (156,66,33) | 1,93:1, com tom distinto |

- **Explicação:** a derivação dos temas (adaptação 8) permite valores próprios, mas não cobre colapsar duas categorias do gráfico numa mesma cor.
- **Impacto:**
  - No Alto contraste os dois segmentos e os dois pontos da legenda ficam indistinguíveis pela cor; no Escuro, quase.
  - A identificação depende do rótulo de texto e da ordem.
  - A leitura se recupera pela legenda textual com percentuais, e não se trata de status.
- **Severidade: Baixa.**

---

## Fora do que a captura permite julgar

Estes pontos não são achados:
- Os comportamentos: hint com motivo, filtros, cliques que informam motivo na demonstração e o anel de foco como foco real.
- Os valores desenhados dos gráficos, já que o oráculo está em animação.
- A origem das iniciais "RB" no modo real.
- "Criar e abrir" em S02 aparece habilitado com os campos vazios. Pela imagem não dá para saber se a validação acontece no clique.
