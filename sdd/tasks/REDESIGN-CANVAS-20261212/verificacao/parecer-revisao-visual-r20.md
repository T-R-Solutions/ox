<!-- Relatório final do revisor visual independente, rodada 20, transcrito sem edição. -->

## Revisão visual independente, rodada 20

Trabalhei só com os arquivos da pasta `/tmp/claude-1000/s/722254500643/scratchpad/revisao-visual-r20/`. Os arquivos de rascunho (scripts de comparação e mapas de diferença) estão em `/tmp/claude-1000/s/722254500643/scratchpad/revisao-visual-r20/_rev/`.

**Método comum a todos os AC:** cada captura foi lida lado a lado com o oráculo, na mesma largura. Gerei mapas de diferença por pixel em duas versões: estrita e com tolerância de deslocamento de ±1 px na vertical e ±2 px na horizontal (adaptações 19 e 27). Fiz ampliações de 2× a 12× por região. Medi as bordas das faixas por varredura de colunas. Calculei o contraste WCAG da tinta mais forte sobre o fundo predominante de cada região.

**Resultado em uma linha:** AC-01, AC-02, AC-03 (parte visual) e AC-05 estão APROVADOS. Há 3 achados de severidade Baixa e nenhum Médio ou acima.

---

### AC-01: S01, S12 e as seis páginas de S13 no modo de demonstração correspondem ao canvas

- **Entradas:**
  - `oraculo/Main.png` comparado com `demo/1600x1000-s01.png`
  - `oraculo/Plugins.png` comparado com `demo/…-s12.png`
  - `oraculo/CfgGeral.png` comparado com `s13.png`
  - `CfgTeclado` com `s13-teclado`; `CfgModelos` com `s13-modelos`; `CfgAgentes` com `s13-agentes`; `CfgPermissoes` com `s13-permissoes`; `CfgVerificacao` com `s13-execucao`
- **Cobertura:** todas as regiões, ou seja: barra de título ou cabeçalho, faixa de boas-vindas, filtros, grade com grupos, inspetor, Linguagens, Última sessão, Sessões, Começar, zona de soltar, barra de status, três painéis de S12, abas internas, gráficos, árvore de S13, trilha de navegação, seções, tabelas, matriz e rodapé.
- **Limites:**
  - O render do oráculo foi feito no meio das animações. Nos gráficos, comparei só moldura, grade e posições (adaptação 17).
  - Não consigo conferir os valores das barras contra o canvas declarado.
- **Regra:** AC-01. O esperado são as mesmas regiões, ordem, textos, ícones, cores e proporções, com diferenças só nas adaptações registradas.
- **Observado:**
  - **Estrutura geométrica idêntica ao pixel.**
    - Nas seis páginas de S13, as bordas horizontais em x=300 e em x=1590 coincidem linha a linha: cabeçalho 36, trilha de navegação 72/73, linhas de 51 e 35, rodapé 947/948.
    - Em S12, as bordas das linhas dos três painéis coincidem: lista 236/282/328…, detalhe 283/316…, Plugin Host 141/169/196….
    - Em S01, colunas, grupos e linhas coincidem.
  - **O que sobra nos mapas de diferença** é texto deslocado 1 px para cima ou com ±1 a 2 px de largura (adaptações 19 e 27). Exemplos:
    - botão "Atualizar para 0.9.3" 1 px mais estreito;
    - combo "Todas as linguagens" 1 px mais estreito;
    - divisórias dos segmentados deslocadas 1 px.
  - **Diferenças que aceitei por estarem registradas:**
    - Assinatura do Ox (11) e placeholders sem atalho (3).
    - Em S13 (adaptação 4): "Em breve", sem "Seguir o sistema", cor única, Densidade Compacta/Confortável, legenda de Animações, sem marcador "Alterado" na árvore nem na linha, rodapé sem alteração pendente, Aplicar rebaixado e "Restaurar esta página" esmaecido. Também por 4: tabela de atalhos reais com Quando=130 e sem área de redimensionar em Instruções.
    - Linha em vez da faixa de conflito (30) e tabela sem seleção (22).
    - Prévia do Alto contraste com o tema real (8).
    - Anel de foco na árvore e no campo Pesquisar (20).
    - Marcador "Demonstração" na barra de status e chip em S13 (21).
    - Caixa alta sem espaçamento entre letras (7) e amostra de destaque deslocada 4 (34).
    - "Pasta vazia no destino escolhido" (12).
    - Coluna lateral 336 (5).
  - **Conferências de detalhe que deram iguais:** estrelas de avaliação (incluindo a 5ª vazia), alternadores de 32×18, trilho de ícones idêntico, chips de estado, cores dos ícones de linguagem e grade do gráfico de latência e de consumo (691/709/744/779/814/849 iguais).
  - **Sobram três diferenças não registradas, todas Baixa** (achados 1 a 3).
- **Estado: APROVADO.** Nenhum achado é Médio ou acima, mas o critério "igual ao canvas" fica com as 3 ressalvas Baixa.

### AC-02: chrome da bancada

- **Entradas:**
  - `oraculo/Plugins.png` e `oraculo/Tarefas.png` (só o chrome)
  - `demo/…-s12.png`, `demo/…-s12-dock.png`, `demo/…-tarefas.png`
  - `real-1600x1000/…-tarefas.png`, `…-s12.png`, `…-s12-dock.png`
- **Cobertura:** barra de título, barra de ferramentas, faixa de abas, trilho e barra de status.
- **Limites:** o painel de ferramentas não tem artboard.
- **Regra:** AC-02. Barra de título 38, barra de ferramentas 34+1, abas 30+1, trilho 46+1, barra de status escura, ordem do canvas.
- **Observado:**
  - **Medidas por varredura, iguais no oráculo e em todas as capturas:**
    - barra de título y 0–37;
    - barra de ferramentas 38–71 com borda em 72;
    - abas 73–102 com borda em 103;
    - trilho x 0–45 com borda em 46;
    - barra de status a partir de y 976, cor (36,60,89).
  - **Menus:** na ordem do canvas. Desvio acumulado de no máximo 2 px em Janela e Ajuda, e de 2 px no seletor de projeto (adaptação 19).
  - **Barra de ferramentas:** ordem idêntica, com Voltar/Avançar | Salvar/Desfazer | dev | alvo | Executar tarefa | Verificar | ■ | Nova sessão do agente. Cores e pesos iguais na demonstração.
  - **Trilho:** idêntico ao canvas.
  - **Modo real:**
    - Comandos sem ação ficam no papel fraco com contraste 3,75:1, e Voltar fica disponível com 6,94:1 (adaptação 32).
    - Perfil e alvo ficam rebaixados e sem borda.
    - Aparecem "Nenhum projeto" e "Nenhum agente", e uma única aba "Tarefas" (13).
  - **Com o painel de ferramentas aberto:** status e trilho intactos, e os painéis rolam (adaptação 5).
- **Estado: APROVADO.**

### AC-03 (parte visual): sem dados fictícios fora da demonstração; o que não existe aparece vazio ou indisponível com motivo

- **Entradas:** todas as capturas de `real-1600x1000/` e `real-1024x768/`.
- **Cobertura:** S01 (com e sem histórico), S02, S12 (com e sem painel), Tarefas, seis páginas de S13 e temas.
- **Limites:**
  - Os motivos que só aparecem no hint ao passar o mouse não aparecem em captura. Isso vale para comandos da barra de ferramentas, Perfil e alvo, Importar/Exportar (adaptações 29 e 32), e não está evidenciado.
  - Não consigo confirmar pela imagem se Salvar, Desfazer, "Projeto" no seletor de escopo e "Sempre · regra da constituição" refletem o estado real.
- **Regra:** AC-03, RQ-02 e POL-09.
- **Observado:**
  - **Nenhum dado do canvas aparece fora da demonstração.** Os valores mostrados são do ambiente real: "Rust 1.99", "X11", "x86_64-linux", caminhos das fixtures, "há 5 min", "Arquivos 5" e "Sem tarefa registrada".
  - **Estados vazios ou indisponíveis com motivo:**
    - Plugins: "Nenhum plugin instalado / O Plugin Host ainda não está conectado…".
    - Plugin Host: "Indisponível · host não iniciado".
    - Modelos, Agentes, Pedidos e Execução: as linhas do canvas são mantidas, cada uma com "Indisponível · motivo" (adaptações 31, 35 e 36).
    - Matriz de permissões: "Não aplicada".
    - S01: "Histórico de sessões indisponível nesta versão" dentro da grade, e "Sem registro" em Última sessão (adaptação 25).
    - s01-vazio: "Nenhum projeto recente" e "Nenhum projeto selecionado".
  - O marcador "Demonstração" está ausente em todas as capturas reais, como deve ser.
- **Estado: APROVADO** para a parte observável em captura, com o limite dos hints anotado.

### AC-05: S02 e painel de ferramentas na linguagem do canvas; três temas legíveis, também a 1024×768

- **Entradas:**
  - `demo/…-s02.png` e `real/…-s02*.png`
  - `…-s12-dock*.png`
  - `tema-escuro`, `tema-contraste`, `s02/s12/s12-dock/s13-escuro|contraste`
  - `real-1024x768/` (s01, s02, s12, s13, s13-teclado, s13-permissoes)
- **Cobertura:** as superfícies pedidas nos três temas e na largura mínima.
- **Limites:**
  - Escuro e Alto contraste têm valores derivados, sem oráculo (adaptação 8).
  - Captura não permite avaliar foco nem tecnologia assistiva.
- **Regra:** AC-05 e DESIGN §14 ("unreadable essential text, clipped critical action").
- **Observado:**
  - **S02:** segue o cabeçalho de S01, painel com cabeçalho, rótulos em seminegrito, campo focado, botão primário e botão contornado (adaptação 9).
  - **Painel de ferramentas:** abas sublinhadas e estado vazio com glifo e motivo.
  - **1024×768:**
    - Nada cortado nem sobreposto.
    - S01 com caminhos elididos no meio e sessões só como frase (adaptação 2). A coluna lateral rola, e o cartão Clonar fica abaixo da dobra dentro da área de rolagem.
    - S12 com Plugin Host e Sugeridos sob o detalhe (5) e sem o indicador de agentes (15).
    - Permissões com coluna de 176 e chips sem cadeado.
    - Teclado cabe por inteiro.
  - **Contraste do texto essencial:**
    - Escuro: entre 5,25 e 9,9:1.
    - Alto contraste: entre 6 e 16:1.
    - Claro: entre 4,89 e 12,7:1.
  - **Indisponível distinguível do disponível em todos os temas:**
    - Botões rebaixados e sem borda contra botões contornados.
    - Interruptor indisponível com trilho rebaixado e botão na tinta indisponível (adaptação 42).
    - "Em breve" na árvore e tracejado no cartão Clonar.
    - No Alto contraste: barra de status com régua superior (95,134,179), e faixa separada por régua (26).
- **Estado: APROVADO.** Ressalvas sem severidade estão nas observações abaixo.

---

### Achados

1. **S01, cabeçalho "Tela inicial" (demonstração e real, todos os temas) — peso tipográfico abaixo do canvas.**
   - **Evidência:** `oraculo/Main.png` comparado com `demo/1600x1000-s01.png`, região x 98–170, y 8–32.
     - A cor é a mesma, (246,250,254).
     - A massa de tinta do canvas é 1240 contra 968 no nativo, 22% a menos. No canvas as hastes têm 2 px de espessura; no nativo, 1 px.
     - O canvas usa peso médio. O nativo desenha regular.
     - Para comparação, "Configurações" em S13 confere: 1399 contra 1458, regular nos dois.
   - **Por que é achado:** a adaptação 18 cobre só o peso 700 do canvas.
   - **Impacto:** o título do contexto fica um pouco mais fraco na hierarquia do cabeçalho.
   - **Severidade: Baixa.**

2. **S13 demonstração, rodapé da árvore (todas as seis páginas) — ícone de "Importar configurações…" borrado e claro.**
   - **Evidência:** por exemplo `demo/…-s13-modelos.png` comparado com `oraculo/CfgModelos.png`, região x 9–22, y 953–968.
     - A haste da seta cai entre dois pixels. A tinta máxima é (95,132,166), com contraste 3,6:1.
     - No canvas a tinta é (33,86,131), com 7,1:1.
     - O ícone de Exportar confere: 6,4 contra 6,3.
   - **Impacto:** na demonstração uma ação desenhada como disponível fica com cara de esmaecida, perto do visual de indisponível do modo real.
   - **Severidade: Baixa.**

3. **S13 demonstração, rodapé de Teclado e Permissões — texto diferente do canvas.**
   - **Evidência:** `oraculo/CfgTeclado.png` e `oraculo/CfgPermissoes.png` comparados com `demo/…-s13-teclado.png` e `…-s13-permissoes.png`, região x 278–560, y 966–982.
     - O canvas diz "Salvo em ~/.config/ox/settings.toml".
     - A captura diz "As preferências valem somente nesta sessão."
   - **Por que é achado:** a adaptação 4 só registra a troca do texto de alteração pendente. O texto de persistência não está listado, embora seja coerente com a adaptação 29 e seja verdadeiro. Falta registro, não é defeito de produto.
   - **Impacto:** pequena divergência de texto na comparação 1:1.
   - **Severidade: Baixa.**

### Observações sem severidade (riscos e limites; não classifiquei como achados)

- **Importar/Exportar indisponíveis no Claro (modo real).** Diferem do disponível só pela cor do texto: azul de link (32,84,131) contra cinza esmaecido (82,101,124). O contraste entre os dois estados é de cerca de 1,3:1, e o motivo só aparece no hint. Está registrado nas adaptações 29 e 32, mas a distinção é fraca.
- **Alto contraste, textos indisponíveis abaixo de 4,5:1:**
  - "Em breve" na árvore, 4,18:1 em `s13-contraste` x 200–255, y 175–188;
  - Importar, 4,02:1;
  - Clonar, 4,37:1 em `tema-contraste`.

  A WCAG isenta componentes inativos, a adaptação 37 está registrada, e o texto continua legível.
- **Rótulos indisponíveis da barra de ferramentas.** No Claro ficam em 3,75:1 e no Alto contraste em 3,62:1. Registrado (adaptação 32).
- **S02, botão "Criar e abrir".** Aparece como primário habilitado com os campos vazios. O comportamento não é visível em captura.
- **Seletor "Aplicando em" no modo real.** Não dá para afirmar pela imagem se o segmento "Projeto" está disponível sem projeto aberto.
