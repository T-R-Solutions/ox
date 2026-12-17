<!-- Relatório final do revisor visual independente, rodada 16, transcrito sem edição. -->

Parecer de revisão visual, rodada 16. Usei só a pasta `revisao-visual-r16/`. As medições foram feitas com PIL. Os recortes e as sobreposições de diferença estão em `/tmp/claude-1000/s/722254500643/scratchpad/revisao-visual-r16/_rev/`.

**Resultado:** nenhum achado Média ou superior. O AC-01 fica REJECTED pela leitura estrita do "esperado" (só diferenças registradas), por causa de três diferenças Baixa não registradas. AC-02, AC-03 e AC-05 ficam APPROVED.

## AC-01: S01, S12 e S13 (seis páginas) na demonstração correspondem ao canvas

- **Método:**
  - Comparei cada captura com o render do oráculo a 1600×1000, região por região: barra de título, faixa de boas-vindas, cabeçalhos, grades, painéis laterais, rodapés e barra de status.
  - Gerei um mapa de diferença por pixel (limiar 40).
  - Medi bordas de controles por colunas de pixels e verifiquei a geometria das bandas.
- **Inputs:**
  - `oraculo/Main.png` ↔ `capturas/demo-1600x1000/1600x1000-s01.png`.
  - `oraculo/Plugins.png` ↔ `capturas/demo-1600x1000/1600x1000-s12.png` e `capturas/demo-1600x1000/1600x1000-s12-dock.png`.
  - `oraculo/CfgGeral.png` ↔ `capturas/demo-1600x1000/1600x1000-s13.png`.
  - Teclado, Modelos, Agentes e Permissões ↔ `s13-teclado`, `s13-modelos`, `s13-agentes`, `s13-permissoes`, na mesma pasta.
  - `oraculo/CfgVerificacao.png` ↔ `capturas/demo-1600x1000/1600x1000-s13-execucao.png`.
- **Cobertura e limites:**
  - Oito pares, só inspeção visual estática.
  - Não observei hover, teclado nem comportamento.
  - Os gráficos do oráculo estão em animação (adaptação 17). Comparei só moldura, grade, eixos e posições.
- **Regra citada:** "mesmas regiões, ordem, textos, ícones, cores e proporções; diferenças só nas adaptações registradas; nenhum achado de severidade média ou superior".
- **Observado:**
  - A geometria estrutural é idêntica ao pixel:
    - S13: cabeçalho 0–35, régua 72, árvore 0–259 com borda em 260, rodapé com régua em 947.
    - S12: painéis 54–402, 410–1251 e 1259–1593.
    - Marcador lateral da seleção da árvore com 2 px na mesma cor.
  - As grades do gráfico de sessões de S01 caem nas mesmas linhas (546, 563, 581, 598, 616, 631).
  - Quase toda a diferença restante é texto deslocado 1 px no eixo vertical (adaptação 27).
  - Diferenças cobertas por adaptações, nas quais me apoiei:
    - Assinatura em vez de "OX" (11).
    - Marcador e chip "Demonstração" (21).
    - Placeholders sem atalho (3).
    - "Em breve" na árvore, tema "Seguir o sistema" omitido, densidade com duas opções, cor de destaque única, legenda de Animações, ausência do marcador "Alterado" e do ponto azul, rodapé sem "1 alteração não aplicada", Aplicar rebaixado, "Restaurar esta página" esmaecido (4).
    - Prévia de Alto contraste com o tema real (8).
    - Rótulos sem espaçamento entre letras (7).
    - Tabela de atalhos real, sem linha selecionada e com frase de ausência de conflito (4, 22, 30).
    - Coluna Quando com 130 px (4).
    - Sem alça na área de instruções (4).
    - Cartão "Pasta vazia no destino escolhido" (12).
    - Abas "T-128" e "Plugins" (13).
    - Anel de foco no Pesquisar e no item da árvore (20).
    - Seminegrito no lugar do negrito (18).
    - Divisórias de controles segmentados deslocadas 1 px (27).
    - Combo x86_64-linux 1 px mais estreito (41).
    - Texto "As preferências valem somente nesta sessão." no rodapé. Interpretei como consequência da adaptação 4: o rodapé reflete só alterações reais.
  - Três diferenças não estão registradas: achados 1, 2 e 3.
- **Estado: REJECTED.** O "esperado" exige que as diferenças estejam só nas adaptações registradas, e há três que não estão. Todas são Baixa. Se o critério aplicado for só a escala de severidade, o resultado seria aprovado com achados Baixa.

## AC-02: chrome da bancada corresponde ao canvas

- **Método:**
  - Medi perfis de cor ao longo de colunas (x=1000 e x=1350) e de linhas (y=500) para obter a altura de cada banda.
  - Comparei a ordem dos menus e dos controles.
- **Inputs:**
  - Oráculo: `oraculo/Plugins.png` e `oraculo/Tarefas.png`.
  - Demonstração: `capturas/demo-1600x1000/1600x1000-s12.png`, `1600x1000-s12-dock.png` e `1600x1000-tarefas.png`.
  - Modo real: `capturas/real-1600x1000/1600x1000-s12.png`, `s12-dock`, `tarefas`, `s12-escuro` e `s12-contraste`.
  - Largura mínima: `capturas/real-1024x768/1024x768-s12.png`.
- **Cobertura e limites:** chrome estático. Não testei menus abertos, hover nem a paleta.
- **Regra citada:** barra de título 38, barra de ferramentas 34, abas 30 e trilho 46, cada um mais 1 de borda; barra de status escura; menus e controles na ordem do canvas.
- **Observado:**
  - Medidas iguais ao oráculo em todas as capturas, inclusive Escuro e Alto contraste:
    - Barra de título y 0–37.
    - Barra de ferramentas 38–71, borda em 72.
    - Abas 73–102, borda em 103.
    - Trilho x 0–45, borda em 46.
    - Status 976–999, escura (36,60,89).
  - A ordem bate com o canvas:
    - Menus: Arquivo · Editar · Exibir · Git · Projeto · Tarefa · Agente · Ferramentas · Janela · Ajuda.
    - Depois o seletor de projeto, a branch e o campo Ir para… centralizado com Ctrl+K.
    - Indicador de agentes, configurações e iniciais.
    - Barra de ferramentas: Voltar/Avançar | Salvar, Desfazer | Perfil, alvo | Executar tarefa, Verificar, Cancelar | Nova sessão do agente.
  - Diferenças registradas, nas quais me apoiei:
    - No modo real, comandos sem ação no papel fraco e combos rebaixados (32).
    - A 1024, sem o indicador de agentes (15).
    - Borda superior da status no Alto contraste (8).
  - Sem achados.
- **Estado: APPROVED.**

## AC-03 (parte visual): sem demonstração, nenhum dado fictício

- **Método:** inspeção de todas as capturas sem demonstração, procurando dado inventado e verificando se cada ausência aparece com motivo.
- **Inputs:**
  - `capturas/real-1600x1000/`: todas as capturas.
  - `capturas/real-1024x768/`: todas as capturas.
- **Cobertura e limites:**
  - Não consigo confirmar pela imagem a veracidade de fatos do ambiente (Rust 1.99, X11, x86_64-linux, iniciais RB). Parecem coerentes: as capturas foram feitas em X11 e as iniciais seguem a adaptação 6.
- **Regra citada:** RQ-02, POL-09 ("desconhecido não é zero") e surfaces.md (páginas reais mantêm as linhas do canvas como indisponíveis com motivo).
- **Observado:**
  - Os estados vazios e indisponíveis têm glifo e motivo:
    - S01 com "Sem tarefa registrada", "Sem registro" e "Histórico de sessões indisponível nesta versão".
    - S12 com "Nenhum plugin instalado", Plugin Host "Não conectado" e "Indisponível · host não iniciado".
    - Painel de ferramentas com "Sem provedor de diagnósticos" e a ressalva de que ausência de dados não significa ausência de problemas.
  - As páginas de S13 mantêm as linhas do canvas:
    - Modelos mantém título, régua, grade vazia e motivo dentro da grade.
    - Agentes mantém as linhas do formulário indisponíveis.
    - Permissões mostra a matriz com "Não aplicada" e "Somente você", e as regras vazias com motivo.
    - Execução mostra três cartões tracejados "Perfil não configurado" e "Medianas indisponíveis".
  - Valores fixos aparecem rebaixados, com motivo ao lado.
  - A tela S01 sem histórico é honesta.
  - Não encontrei dado fictício.
- **Estado: APPROVED.**

## AC-05: S02 e o painel de ferramentas na linguagem do canvas, três temas legíveis, inclusive a 1024

- **Método:** inspeção visual. Medi a tinta de controles disponíveis e indisponíveis em cada tema, com contraste WCAG.
- **Inputs:**
  - S02: `capturas/demo-1600x1000/1600x1000-s02.png`, e `s02`, `s02-escuro` e `s02-contraste` em `capturas/real-1600x1000/`.
  - Painel de ferramentas e S12: `s12-dock`, `s12-dock-escuro` e `s12-dock-contraste`.
  - Temas: `tema-escuro`, `tema-contraste`, `s12-escuro`, `s12-contraste`, `s13-escuro` e `s13-contraste`.
  - Largura mínima: as seis capturas de `capturas/real-1024x768/`.
- **Cobertura e limites:**
  - Não há artboard de S02 nem do painel (adaptação 9).
  - Não fiz verificação com tecnologia assistiva.
  - Nos temas, Teclado, Modelos e as demais páginas de S13 só têm captura em Claro, como previsto.
- **Regra citada:** campos, botões, cabeçalhos e cores do canvas; sem corte, sobreposição ou texto ilegível; controles indisponíveis distinguíveis em todos os temas (adaptações 32, 37 e 42).
- **Observado:**
  - S02 segue o cabeçalho de S01 e os campos do canvas.
  - O painel tem abas sublinhadas e estado vazio com glifo e motivo.
  - A 1024:
    - Caminhos são encurtados no meio.
    - Coluna de capacidade com 176 px, sem cadeado.
    - Plugin Host e Sugeridos ficam lado a lado.
    - As regiões roláveis mostram barra, sem corte de ação crítica.
  - Disponível e indisponível se distinguem pela forma (contorno contra preenchimento rebaixado sem borda) e pela tinta.
    - Rodapé de S13, Cancelar contra Aplicar:
      - Claro: 12,5:1 contra 5,0:1.
      - Escuro: 13,7:1 contra 6,2:1.
      - Alto contraste: 15,7:1 contra 3,1:1.
    - O interruptor indisponível tem trilho rebaixado e botão cinza.
  - A exceção é o achado 4.
- **Estado: APPROVED.** O achado 4 é Baixa e precisa de confirmação.

## Achados

1. **S13, todas as seis páginas, nos dois modos e nos três temas: botões do rodapé 2 px mais baixos.**
   - Evidência:
     - Em `oraculo/CfgGeral.png`, Cancelar (x≈1384–1458) e OK (x≈1541–1583) têm bordas em y=958 e y=989, ou seja, 32 px de altura.
     - Em `capturas/demo-1600x1000/1600x1000-s13.png` e nas demais capturas de S13, as bordas estão em y=959 e y=988: 30 px, com 1 px a menos em cima e embaixo.
     - A 1024 a altura também é 30 (y 727–756).
   - Impacto: proporção diferente do canvas num controle recorrente da janela de Configurações. Não afeta a operação.
   - Não registrado nas adaptações.
   - **Severidade: Baixa.**

2. **S13 Teclado e atalhos (demonstração e real): filtro "Todas as categorias" 2 px mais alto, e a fileira desalinhada.**
   - Evidência:
     - Oráculo `oraculo/CfgTeclado.png`, filtro em x≈808–967: bordas em y=255 e y=278, ou seja, 24 px, mais baixo que "Gravar atalho" (y 255–280).
     - Captura `capturas/demo-1600x1000/1600x1000-s13-teclado.png`, filtro em x≈808–968: y=256 e y=281, ou seja, 26 px e 1 px mais baixo.
     - "Gravar atalho" também desce 1 px (y 256–281). O campo de busca continua em 255–282.
   - Recorte comparativo: `/tmp/claude-1000/s/722254500643/scratchpad/revisao-visual-r16/_rev/t1.png`.
   - Impacto: a fileira de busca, gravação e filtro perde o alinhamento e a hierarquia de alturas do canvas. Em S01, o mesmo componente "Todas as linguagens" tem 24 px, igual ao canvas.
   - Não registrado.
   - **Severidade: Baixa.**

3. **S13 Execução e verificação (demonstração): borda do cartão de perfil selecionado "Padrão" 1 px para dentro e borrada.**
   - Evidência:
     - Oráculo `oraculo/CfgVerificacao.png`: borda de 2 px na cor (40,103,159) em y=113–114 (x=900) e em x=726–727 (y=170).
     - Captura `capturas/demo-1600x1000/1600x1000-s13-execucao.png`: y=114–115 e, na vertical, x=726–728 com suavização (201,217,231), (40,103,159), (93,141,183). O canto superior esquerdo fica visivelmente mais macio.
   - Recorte: `/tmp/claude-1000/s/722254500643/scratchpad/revisao-visual-r16/_rev/e2.png`.
   - Impacto: a borda de seleção fica menos nítida que no canvas. Defeito localizado.
   - Não registrado.
   - **Severidade: Baixa.**

4. **S12 real, Alto contraste: o link "Marketplace" no cabeçalho de "Sugeridos para este projeto" não recebe o tratamento de indisponível.**
   - Evidência, região x≈1512–1582, y≈293–309:
     - Na demonstração Clara (`capturas/demo-1600x1000/1600x1000-s12.png`) é um link azul (40,103,159).
     - No real Claro (`capturas/real-1600x1000/1600x1000-s12.png`) aparece na tinta esmaecida (82,101,124), a mesma de "Instalar" indisponível.
     - No real Alto contraste (`capturas/real-1600x1000/1600x1000-s12-contraste.png` e `s12-dock-contraste`) aparece quase branco (202,217,235). Não está misturado pela metade ao fundo como "Instalar", "Ativar" e "Desinstalar" (109,124,143).
   - Impacto: no Alto contraste, um elemento que no Claro é desenhado como indisponível parece texto ou ação comum, o que fere a coerência das adaptações 32 e 37.
   - A captura não permite confirmar se o elemento é uma ação indisponível ou só um rótulo. Precisa de confirmação.
   - **Severidade: Baixa.**

Fora dos AC (sem severidade, só observação): no S02, real e demonstração, "Criar e abrir" aparece habilitado com os dois campos vazios. A captura não mostra se há validação ao enviar.
