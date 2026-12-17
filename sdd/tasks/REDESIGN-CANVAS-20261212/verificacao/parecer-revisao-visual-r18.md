<!-- Relatório final do revisor visual independente, rodada 18, transcrito sem edição. -->

# Parecer de revisão visual, rodada 18

**Resumo:** AC-01, AC-02, AC-03 (parte visual) e AC-05 ficam APPROVED. Encontrei só um achado, de severidade Baixa, no tema Alto contraste. Toda diferença em relação ao oráculo que vi corresponde a uma adaptação registrada. Nenhuma ficou sem explicação.

**Método geral.** Li `objetivo.md`, `design-review-SKILL.md`, `surfaces.md` e as seções 12, 14 e as sucessoras de 2026-12-12 do `DESIGN.md`. Cada captura foi comparada com o render do oráculo na mesma largura de 1600, região por região, de três formas:
- recortes lado a lado ampliados de 1,3× a 2×;
- diferença de pixels absoluta e diferença tolerante a deslocamentos de até ±2 px (para separar o ±1 px das adaptações 19 e 27 de diferenças reais);
- medição de pixels em colunas e linhas para alturas de faixas, cores de tinta e razões de contraste WCAG.

Os scripts e recortes ficaram em `/tmp/claude-1000/s/722254500643/scratchpad/revisao-visual-r18/_rev/`. Não li nada fora da pasta.

**Limites gerais.**
- Só imagens estáticas. Não verifiquei hover, hints, ordem de Tab, comportamento nem tecnologia assistiva.
- O oráculo está em animação (adaptação 17). Nos gráficos verifiquei moldura, eixos, grade e a proporcionalidade dos valores declarados nas barras.
- S02, o painel de ferramentas e os temas Escuro e Alto contraste não têm artboard. Avaliei esses casos só contra a linguagem do canvas e as regras.
- Não consigo confirmar pela imagem que fatos do modo real (RB, Rust 1.99, X11, x86_64-linux, fixtures) vêm do sistema.

---

## AC-01: S01, S12 e as seis páginas de S13 em demonstração

- **Inputs:**
  - `oraculo/Main.png` ↔ `capturas/demo-1600x1000/1600x1000-s01.png`
  - `oraculo/Plugins.png` ↔ demo `s12.png`, `s12-dock.png`
  - `CfgGeral` ↔ `s13.png`
  - `CfgTeclado` ↔ `s13-teclado`
  - `CfgModelos` ↔ `s13-modelos`
  - `CfgAgentes` ↔ `s13-agentes`
  - `CfgPermissoes` ↔ `s13-permissoes`
  - `CfgVerificacao` ↔ `s13-execucao`
- **Cobertura:** as 8 de 8 superfícies e todas as regiões: chrome ou cabeçalho, faixa de boas-vindas, grade e grupos, inspetor, Começar, rodapé ou barra de status, os três painéis de S12, e árvore, breadcrumb, seções e rodapé de S13.
- **Regra:** AC-01 ("mesmas regiões, ordem, textos, ícones, cores e proporções; diferenças só nas adaptações").
- **Observado:**
  - **Geometria:** é idêntica ao pixel.
    - S01: cabeçalho 0–40, faixa até 134, cabeçalho da grade 186/213, barra de status a partir de 976.
    - S13: cabeçalho 36, breadcrumb 72, árvore 260, rodapé 947.
    - As cores de fundo, borda e texto amostradas coincidem com o oráculo, incluindo a grade do gráfico de sessões em y = 546/563/581/598.
  - **Resíduos após a diferença tolerante:** todos caem em adaptações registradas.
    - Assinatura no lugar de "OX": adaptação 11.
    - "Filtrar recentes" e "Pesquisar configurações": adaptação 3.
    - "Pasta vazia no destino escolhido": adaptação 12.
    - Marcador ⓘ "Demonstração" na barra de status e chip em S13: adaptação 21.
    - Árvore com "Em breve", tema "Seguir o sistema" omitido, cor única, Compacta/Confortável, legenda de Animações, rodapé sem "1 alteração não aplicada", marcador "Alterado" ausente e "Restaurar esta página" esmaecido: adaptação 4.
    - Prévia do cartão Alto contraste: adaptação 8.
    - Atalhos reais com coluna Quando de 130, sem linha selecionada e sem faixa de conflito: adaptações 4, 22 e 30.
    - Alça do textarea ausente em Agentes: adaptação 4.
    - Anel de foco no campo Pesquisar e no item da árvore: adaptação 20.
    - Rótulos de grupo sem espaçamento entre letras: adaptação 7.
    - Seminegrito: adaptação 18.
    - Deslocamentos de 1 a 2 px nos menus e nos divisores de segmentados: adaptações 19, 27 e 41.
    - Barras dos gráficos de S01, S12, Modelos e Execução: adaptação 17. As barras desenhadas são proporcionais aos valores rotulados (por exemplo, latência de 180 ms com 125 px e de 61 ms com 42 px; medianas 1,8/6,2/24 min com 8%, 26% e 100%).
- **Estado: APPROVED.** Sem achados.

## AC-02: chrome da bancada

- **Inputs:**
  - `oraculo/Plugins.png` e `oraculo/Tarefas.png` (só o chrome)
  - demo: `s12`, `s12-dock`, `tarefas`
  - real 1600: `s12`, `s12-dock`, `tarefas`, `s12-escuro`, `s12-contraste`, `s12-dock-*`
  - real 1024: `s12`
- **Regra:** AC-02 e o chrome descrito em `surfaces.md` ("Canvas v3 fidelity").
- **Observado:**
  - **Alturas medidas:** iguais ao oráculo, com barra de título 0–38, barra de ferramentas 38–72 mais borda, abas 73–103 mais borda e trilho 0–46 mais borda em x = 46.
  - **Barra de status:** escura, (36,60,89), igual ao oráculo. No Alto contraste tem a régua superior em y = 975 (adaptação 8).
  - **Ordem:** menus Arquivo…Ajuda, seletor de projeto, branch, Ir para… com Ctrl+K, indicador de agentes, engrenagem e iniciais, na mesma ordem do canvas.
  - **Barra de ferramentas, trilho e abas:** mesma ordem e mesmos ícones do canvas. As abas seguem a adaptação 13.
  - **Modo real:**
    - Comandos sem ação ficam no papel fraco (ícone (110,128,147) contra o disponível (67,86,110), contraste de 3,75:1 contra 6,94:1).
    - Os combos ficam rebaixados (adaptação 32).
    - A 1024 o indicador de agentes é omitido (adaptação 15).
- **Estado: APPROVED.**

## AC-03, parte observável: modo real sem dados fictícios

- **Inputs:** todas as capturas em `real-1600x1000/` e `real-1024x768/`.
- **Regras:** AC-03, RQ-02, POL-09, e em `surfaces.md` a regra de que as páginas reais mantêm as linhas do canvas.
- **Observado:**
  - **Nenhum dado de canvas no modo real.** Não aparecem T-128, provedores, plugins, agentes, regras nem métricas. O marcador "Demonstração" está ausente em todas as capturas reais e presente em todas as de demonstração.
  - **Estados vazios e indisponíveis com motivo:**
    - S12: "Nenhum plugin instalado", "Nenhum plugin selecionado" com o motivo do Plugin Host, Plugin Host "Não conectado/Indisponível", "Sem sugestões".
    - Painel de ferramentas: "Sem provedor de diagnósticos… Ausência de dados não significa ausência de problemas".
    - S01 vazio: "Nenhum projeto recente".
    - Sessões: "Histórico de sessões indisponível nesta versão".
    - Última sessão: "Sem registro" (adaptação 25).
  - **As páginas de S13 mantêm as linhas do canvas:**
    - Modelos: tabela vazia, as 5 linhas por papel, os 3 limites e o gráfico com faixa, régua e grade mais a frase (adaptação 31).
    - Agentes: as 7 linhas do formulário (adaptação 35).
    - Permissões: matriz "Não aplicada", Regras vazias e os 3 Pedidos.
    - Execução: 3 cartões tracejados mais motivo e medianas (adaptação 36).
    - Geral: valores fixos rebaixados com motivo (adaptação 38).
    - Interruptores indisponíveis com trilho rebaixado (adaptação 42).
- **Limite:** não consigo verificar pela imagem que RB, "Rust 1.99", "X11" e "x86_64-linux" vêm do sistema.
- **Estado: APPROVED** (só a parte visual).

## AC-05: S02, painel de ferramentas, três temas e 1024×768

- **Inputs:**
  - demo e real `s02`, `s02-escuro`, `s02-contraste`
  - `s12-dock*` nos três temas
  - `tema-escuro`, `tema-contraste` (S01)
  - `s13-escuro`, `s13-contraste`, `s12-escuro`, `s12-contraste`
  - 1024: `s01`, `s02`, `s12`, `s13`, `s13-teclado`, `s13-permissoes`
- **Regra:** AC-05 ("sem corte, sobreposição ou texto ilegível") e a seção 14 do DESIGN.md.
- **Observado:**
  - **S02:** segue o cabeçalho de S01 com Plugins, campos, botões e painel do canvas (adaptação 9).
  - **Painel de ferramentas:** abas sublinhadas e estado vazio com glifo e motivo.
  - **1024:**
    - Sem corte nem sobreposição. Os textos longos quebram linha, por exemplo "Indisponível · host não iniciado" e "Outros esquemas ainda não estão disponíveis".
    - A matriz de permissões usa 176 sem cadeado.
    - Plugin Host e Sugeridos ficam lado a lado (adaptação 5).
    - O conteúdo que passa da área visível fica sob rolagem com barra visível (S01, S13).
  - **Disponível e indisponível distinguíveis nos três temas.** Exemplo no rodapé de S13: Cancelar contornado, Aplicar rebaixado sem borda, OK preenchido.
  - **Contrastes medidos:**
    - Texto indisponível no Claro: 5,03:1.
    - No Escuro: 6,2:1.
    - No Alto contraste: 4,18:1 sobre a página e 3,09:1 sobre o preenchimento rebaixado (ver achado 1).
- **Estado: APPROVED.** Há um achado Baixa.

---

## Achados

1. **Alto contraste, botões indisponíveis rebaixados (modo real).** Severidade **Baixa**.
   - **Evidência:**
     - `real-1600x1000/1600x1000-s12-contraste.png` e `…-s12-dock-contraste.png`, botões Instalar, Ativar e Desinstalar (cerca de x 685–975, y 280–308): texto (109,124,143) sobre preenchimento (24,50,74), contraste de **3,09:1**.
     - `…-s13-contraste.png`, botão "Aplicar" (cerca de x 1467–1532, y 958–988): mesma combinação.
     - O mesmo papel de texto direto sobre a página (por exemplo os itens "Em breve" da árvore) dá 4,18:1.
   - **Impacto:** no tema escolhido para legibilidade máxima, os rótulos das ações indisponíveis ficam abaixo de 4,5:1 e abaixo do próprio texto indisponível sobre a página. Continuam legíveis, e o motivo ao lado está em texto claro, por isso não bloqueia nenhuma tarefa.
   - **Origem:** vem da combinação das adaptações 32 e 37 (botões no "estilo rebaixado" mais tinta misturada pela metade). A própria adaptação 32 tira o preenchimento rebaixado dos combos no Alto contraste justamente porque "a tinta já misturada perderia contraste sobre ele". O mesmo cuidado não foi aplicado aos botões.

**Observações que não são achados:**
- Em `demo s12-dock`, o painel de detalhe corta o rótulo "24 ms" na borda inferior (cerca de y 703–707). É rolagem normal do painel (adaptação 5).
- Em `s13-escuro` e `s13-contraste`, "Restaurar esta página" aparece ativo (azul) com o rodapé sem alteração pendente. Isso é coerente com o tema diferente do padrão.
- Em S02 real, "Criar e abrir" fica habilitado com os campos vazios. O comportamento ao clicar não dá para observar pela imagem.

## Estados finais

| Critério | Estado |
|---|---|
| AC-01 | APPROVED |
| AC-02 | APPROVED |
| AC-03 (parte visual) | APPROVED |
| AC-05 | APPROVED (1 achado Baixa) |
