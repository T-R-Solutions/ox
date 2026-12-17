<!-- Relatório final do revisor visual independente, rodada 15, transcrito sem edição. -->

**Parecer da revisão visual, rodada 15: os quatro critérios estão APROVADOS, com 4 achados de severidade Baixa e nenhum de severidade Média ou superior.**

Trabalhei só com os arquivos de `/tmp/claude-1000/s/722254500643/scratchpad/revisao-visual-r15/`. Os arquivos temporários (scripts de corte, diferença e contraste, mais as ampliações) estão na subpasta `_rev/` dessa pasta.

O método foi o mesmo em tudo: captura e oráculo lado a lado na mesma largura, região por região, com ampliação 2–3× e uma imagem de diferença por pixel. Medi também perfis de cor por linha e coluna (alturas, bordas, posição de réguas e chips) e a razão de contraste WCAG entre texto e fundo.

---

## AC-01: modo de demonstração igual ao canvas (S01, S12 e as seis páginas de S13)

- **Inputs:**
  - `oraculo/Main.png` comparado com `capturas/demo-1600x1000/1600x1000-s01.png`.
  - `oraculo/Plugins.png` comparado com `1600x1000-s12.png` e `1600x1000-s12-dock.png`.
  - `oraculo/CfgGeral`, `CfgTeclado`, `CfgModelos`, `CfgAgentes`, `CfgPermissoes` e `CfgVerificacao` comparados com `s13`, `s13-teclado`, `s13-modelos`, `s13-agentes`, `s13-permissoes` e `s13-execucao`.
- **Cobertura e limites:**
  - Cobri todas as regiões: barra de título, faixa de boas-vindas, filtro e grade, inspetor, barra de status; chrome da bancada e os três painéis de S12; e, em S13, cabeçalho, árvore, breadcrumb, seções e rodapé.
  - Gráficos do oráculo estão em animação (adaptação 17): comparei moldura, eixos e posição.
  - Captura não prova foco nem comportamento.
- **Regra citada:** AC-01, que exige mesmas regiões, ordem, textos, ícones, cores e proporções, com diferenças só nas adaptações registradas.
- **Observado:**
  - **Geometria idêntica ao pixel.**
    - S01: cabeçalho 40, faixa até y=134, régua da grade em 186/213, linhas de grupo e de projeto nas mesmas posições, zona de soltar 772–921, status 976–999.
    - S13: cabeçalho 36, breadcrumb até 72, árvore 0–259 com régua em 260, rodapé com régua em 947. As réguas das seis páginas, medidas em x=1560, coincidem com o oráculo linha a linha.
  - **Textos:** o texto nativo fica 1 px acima (adaptação 27). Os menus acumulam até +2 px e o seletor de projeto fica +2 px (adaptação 19).
  - **Diferenças cobertas por adaptações registradas:**
    - Assinatura no lugar de "OX" (11).
    - Placeholders sem atalho (3).
    - "Pasta vazia no destino escolhido" (12).
    - Sem espaçamento entre letras nos rótulos de grupo (7).
    - S13 Geral: "Seguir o sistema" omitido, cor de destaque única, Compacta/Confortável, legenda de Animações, prévia do Alto contraste com o tema real (4, 8, 34).
    - Categorias sem página esmaecidas com "Em breve" (4).
    - Sem marcador "Alterado" nem ponto na árvore; rodapé "As preferências valem somente nesta sessão." com Aplicar e "Restaurar esta página" esmaecidos (4). O canvas mostra "1 alteração não aplicada" e, em Teclado e Permissões, "Salvo em ~/.config/ox/settings.toml". Considero coberto pelas adaptações 4 e 29: o produto não grava esse arquivo.
    - Teclado: atalhos reais, sem faixa de conflito e sem linha selecionada (4, 22, 30).
    - Textarea sem alça (4); caixas de seleção com a marca do Ox (28).
    - Chip "Demonstração" em S13 e marcador na barra de status (21).
    - Foco no item da árvore e no campo Pesquisar (20).
    - Letras "TS" e "R" desenhadas por traço (33).
    - Painel de ferramentas: os três painéis rolam e o gráfico de latência fica cortado na borda de rolagem, com barra de rolagem visível (5, 9).
- **Estado: APPROVED.** Há só achados de severidade Baixa (1 e 2 abaixo).

## AC-02: chrome da bancada

- **Inputs:**
  - `oraculo/Plugins.png` e `oraculo/Tarefas.png`.
  - `demo-1600x1000`: `s12`, `s12-dock` e `tarefas`.
  - `real-1600x1000`: `s12`, `s12-dock` e `tarefas`.
  - `real-1024x768/1024x768-s12.png`.
- **Cobertura e limites:** alturas e larguras medidas por perfil de pixel; ordem de menus e controles; cores. O conteúdo de Tarefas está fora do escopo.
- **Regra citada:** AC-02 (título 38, ferramentas 34, abas 30, trilho 46, cada um mais 1 de borda; status escura; ordem do canvas) e surfaces.md "Workbench chrome".
- **Observado:**
  - **Medidas idênticas ao oráculo nas três capturas de 1600:**
    - Título y 0–37, com cor (24,37,53). Não há borda própria entre título e ferramentas, nem no oráculo nem na captura.
    - Ferramentas 38–71, borda em 72.
    - Abas 73–102, borda em 103.
    - Trilho x 0–45, borda em 46.
    - Status 976–999, com cor (36,60,89).
  - **Ordem:** menus Arquivo…Ajuda, seletor de projeto, branch, Ir para… com Ctrl+K, indicador de agentes, configurações e iniciais, igual ao canvas. Barra de ferramentas Voltar/Avançar | Salvar, Desfazer | Perfil, alvo | Executar, Verificar, Cancelar | Nova sessão, também igual.
  - **Diferenças cobertas:** separador antes de "Nova sessão" 1 px antes (41); faixa de abas com T-128/Plugins (13); a 1024 o indicador de agentes é omitido (15). No modo real, comandos sem ação ficam no papel fraco e os combos rebaixados sem borda (32).
- **Estado: APPROVED.**

## AC-03 (parte visual): sem dados fictícios fora da demonstração; ausências com motivo

- **Inputs:** todas as capturas de `real-1600x1000` e `real-1024x768`.
- **Cobertura e limites:**
  - A captura não prova a origem dos valores.
  - As iniciais "RB" (adaptação 6) e o alvo "x86_64-linux" (combo rebaixado) são plausíveis como dados do sistema, mas não verificáveis pela imagem.
  - Os mesmos dois valores aparecem na demonstração.
- **Regra citada:** RQ-02, POL-09, adaptações 1, 2, 25, 31, 35, 36 e 38, e surfaces.md ("Models, Agents, Permissions… keep the canvas rows").
- **Observado:**
  - S01 real:
    - Mostra só os 3 fixtures, com "Sem tarefa registrada", idade relativa e cartão "Última sessão" com "Sem registro" e fatos lidos.
    - Sessões aparecem como grade vazia com a frase de indisponibilidade; a 1024, só a frase.
    - Status com "Plugin Host não conectado" e "Nenhum provedor de IA conectado"; `s01-vazio` tem estados vazios honestos e campos de filtro rebaixados.
  - S12 real:
    - Todas as listas vazias com glifo e motivo; tabela do Plugin Host com "Indisponível · motivo"; ações rebaixadas com a razão.
    - Painel: "Sem provedor de diagnósticos… Ausência de dados não significa ausência de problemas".
  - S13 real:
    - As seis páginas mantêm as linhas do canvas, com "Indisponível · motivo".
    - Matriz "Não aplicada", "Nenhuma regra salva", cartões de perfil tracejados "Perfil não configurado", grade de consumo vazia com motivo.
    - Valores fixos rebaixados com motivo; interruptores indisponíveis com trilho rebaixado.
  - Nenhum valor do canvas aparece fora da demonstração.
- **Estado: APPROVED**, com os limites acima.

## AC-05: S02, painel de ferramentas, três temas e largura mínima

- **Inputs:**
  - `real-1600x1000`: `s02`, `s12-dock`, `tema-escuro`, `tema-contraste`, `s02-escuro`, `s02-contraste`, `s12-escuro`, `s12-contraste`, `s12-dock-escuro`, `s12-dock-contraste`, `s13-escuro` e `s13-contraste`.
  - `real-1024x768`: `s01`, `s02`, `s12`, `s13`, `s13-teclado` e `s13-permissoes`.
  - `demo-1600x1000/1600x1000-s02.png`.
- **Cobertura e limites:**
  - Não há artboard para S02 nem para o painel (adaptação 9).
  - Escuro e Alto contraste de S13 só foram capturados em Geral.
  - Contraste medido nos elementos indisponíveis e secundários.
- **Regra citada:** AC-05, adaptações 8, 26, 32, 37, 39, 40 e 42, e DESIGN.md (indisponível sem contorno, diferente por forma e cor).
- **Observado:**
  - **Linguagem do canvas:** S02 segue o cabeçalho de S01, com cartão de painel, rótulos seminegrito, campo mono e botões primário/contorno. O painel tem abas sublinhadas e estado vazio com glifo.
  - **Contrastes:**
    - Claro: texto secundário 5,5–6,0:1; comando indisponível 3,75:1.
    - Escuro: secundário 7,3:1; indisponível 5,3–6,2:1.
    - Alto contraste: texto 11–16:1; indisponível 3,1–4,4:1, misturado à página conforme as adaptações 32 e 37.
    - Botão "Criar e abrir" 5,3–11,3:1 nos três temas.
  - **Bordas no Alto contraste:** régua superior na barra de status (y=975) e régua entre faixa e página (adaptações 8 e 26).
  - **Indisponível × disponível:** distinguível em todos os temas pela ausência de contorno e pelo preenchimento rebaixado.
  - **1024×768:** sem corte nem sobreposição.
    - Inspetor de S01 rola, com barra visível.
    - Em S12, Plugin Host e Sugeridos ficam lado a lado e os valores longos quebram em 2 linhas.
    - Em S13 Permissões, os chips sem cadeado cabem em 900–988 dentro da tabela, que vai até 999.
    - Os motivos de Teclado quebram de forma legível.
- **Estado: APPROVED.** Há só achados de severidade Baixa (3 e 4 abaixo).

---

## Achados

1. **S13 Permissões, demonstração: chips da matriz 1–2 px mais estreitos que o canvas e duas colunas 1 px à esquerda.**
   - Evidência em `demo-1600x1000/1600x1000-s13-permissoes.png` contra `oraculo/CfgPermissoes.png`:
     - Linha y=243: "Negar" Planejador x 504–579 (76 px) contra 504–581 (78 px).
     - Linha y=418: "Somente você" 504–622 (119 px) contra 504–624 (121 px).
     - Colunas Verificador e Plugins começam em 934 e 1365, contra 935 e 1366.
   - A adaptação 27 só admite seminegrito até 1 px mais largo; aqui é mais estreito, então não há cobertura.
   - Impacto: proporção levemente diferente, sem efeito em leitura ou operação.
   - **Severidade: Baixa.**

2. **S13 Agentes, demonstração: texto dos campos Nome e "Instruções do papel" 1 px à esquerda do canvas.**
   - Evidência em `demo-1600x1000/1600x1000-s13-agentes.png`:
     - "Implementador" começa em x≈667, contra 668 no oráculo (região 661–935, y 401–427).
     - O texto da textarea começa em x≈669, contra 670 (região 661–1239, y 444–530).
   - Não coberto: a adaptação 27 trata do eixo vertical e da largura de seminegrito.
   - Impacto: recuo interno do campo diferente em 1 px.
   - **Severidade: Baixa.**

3. **S13 Modelos, modo real: frase de indisponibilidade quase encostada numa linha da grade de consumo.**
   - Evidência em `real-1600x1000/1600x1000-s13-modelos.png`, região x 968–1576, y 700–870:
     - Linhas da grade em y=710, 728, 763, 798, 833 e 868.
     - O texto "Indisponível · nenhum provedor…" ocupa y 785–795, ou seja, 3 px acima da linha 798.
   - Em S01 a frase equivalente fica centrada entre duas linhas (549–559, entre 544 e 562).
   - Impacto: a frase parece pousada sobre a régua; leitura preservada.
   - **Severidade: Baixa.**

4. **Modo real: o papel "indisponível" usa tons diferentes entre a barra de ferramentas e o rodapé da árvore de S13 e os botões rebaixados.**
   - Claro:
     - Ferramentas: "Executar tarefa", "Verificar" e "Nova sessão" em (110,128,147), 3,75:1 (`real-1600x1000/1600x1000-s12.png`, y 46–64).
     - "Importar/Exportar configurações…" em (82,101,124), 5,5:1 (`real-1600x1000/1600x1000-s13.png`, x 25–166, y 953–990).
     - Botão "Instalar" indisponível também em (82,101,124).
   - Escuro: (140,151,165) nas ferramentas contra (164,172,183) no restante.
   - Nos dois temas, o tom do rodapé e dos botões é idêntico ao do texto secundário comum.
   - A adaptação 32 diz que "o mesmo vale para Importar e Exportar". O texto é ambíguo: pode se referir só à mistura do Alto contraste, onde os valores ficam próximos, (98,114,133) contra (107,121,139).
   - Impacto: inconsistência do papel indisponível entre superfícies. A distinção de disponível continua garantida por forma e cor.
   - **Severidade: Baixa.** Peço que a adaptação 32 seja esclarecida ou que os tons sejam unificados.

## Observações sem severidade (fora do que a captura comprova)

- **S02:** "Criar e abrir" aparece como primário habilitado com os dois campos vazios, em Claro, Escuro, Alto contraste e a 1024. A captura não mostra o que acontece ao acionar; vale confirmar que a validação é visível.
- **S13 Escuro e Alto contraste:** "Restaurar esta página" aparece habilitado enquanto o rodapé não indica alteração pendente. Isso é coerente se o tema já foi aplicado antes da captura, mas não dá para confirmar pela imagem.

**Conclusão:** AC-01, AC-02, AC-03 (parte visual) e AC-05 estão APPROVED, com os 4 achados de severidade Baixa acima. Pelo critério "igual ao canvas", a diferença que resta, fora das adaptações registradas, é de 1–2 px (achados 1 e 2), mais a inconsistência do papel indisponível (achado 4) e um posicionamento de frase (achado 3).
