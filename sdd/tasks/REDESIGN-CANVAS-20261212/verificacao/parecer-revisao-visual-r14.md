<!-- Relatório final do revisor visual independente, rodada 14, transcrito sem edição. -->

# Parecer da revisão visual, rodada 14

Trabalhei só com os arquivos de `/tmp/claude-1000/s/722254500643/scratchpad/revisao-visual-r14/`. Os recortes, sobreposições de diferença e medições estão em `/tmp/claude-1000/s/722254500643/scratchpad/revisao-visual-r14/_scratch/`.

**Resultado:** AC-01 e AC-02 aprovados. AC-03 aprovado. AC-05 rejeitado por uma única não conformidade com o contrato de surfaces.md e com a adaptação 32 (achado 1). Esse achado é de severidade Baixa, e não encontrei nenhum achado Médio ou superior.

No modo de demonstração a fidelidade é muito alta. A sobreposição pixel a pixel mostra molduras, réguas, grades, faixas e colunas coincidentes entre captura e oráculo. As diferenças restantes são o deslocamento de texto de 1 px (adaptação 27) e itens cobertos pelas adaptações registradas.

## AC-01: S01, S12 e as seis páginas de S13 (demo, 1600×1000, tema Claro) — **APPROVED**

- **Método:** comparei cada captura com o render do oráculo lado a lado, região por região. Usei ampliação de 2 a 12× e uma máscara de diferença por pixel (limiar ΔRGB 40). Medi bordas e linhas de grade por varredura de pixels.
- **Entradas:**
  - Main ↔ `demo-1600x1000/1600x1000-s01.png`
  - Plugins ↔ `s12.png`
  - CfgGeral ↔ `s13.png`
  - CfgTeclado ↔ `s13-teclado.png`
  - CfgModelos ↔ `s13-modelos.png`
  - CfgAgentes ↔ `s13-agentes.png`
  - CfgPermissoes ↔ `s13-permissoes.png`
  - CfgVerificacao ↔ `s13-execucao.png`
- **Cobertura e limites:**
  - Só imagens estáticas. Hover, hints com motivo e ordem de Tab não foram verificados.
  - Os gráficos do oráculo estão em animação (sessões de S01, idiomas, memória e latência de S12, consumo de Modelos, medianas de Execução). Confirmei moldura, eixos, grade e posições, todos idênticos ao pixel: S01 com grade em y=546/563/581/598/616; Modelos com grade em 691/709/744/779/814/849. Os valores das barras não podem ser conferidos contra o oráculo.
- **Regra citada:** AC-01, adaptações registradas, DESIGN.md e surfaces.md (Canvas v3 fidelity).
- **Observado:**
  - Regiões, ordem, textos, ícones, cores e proporções coincidem.
  - Diferenças que aceitei por estarem cobertas por adaptação:
    - Assinatura em vez de "OX" (11).
    - Placeholders sem Alt+F e Ctrl+E (3).
    - Rótulos de grupo sem espaçamento entre letras (7).
    - Marcador "Demonstração" na barra de status e chip em S13 (21).
    - Anel de foco no Pesquisar e no item da árvore (20).
    - Em S13 (4): densidade com 2 opções, cor única, sem "Seguir o sistema", legenda de Animações, "Em breve", rodapé sem "1 alteração não aplicada", Aplicar e Restaurar esmaecidos, sem marcador "Alterado".
    - Prévia do cartão Alto contraste em azul-marinho em vez de preto e amarelo (8).
    - Teclado com atalhos reais, linha sem conflito e coluna Quando de 130 (4, 22, 30).
    - Seminegrito em vez de negrito (18).
    - Menus com até 2 px de deslocamento (19).
    - Combo "Todas as linguagens" e botões do inspetor 1 px mais estreitos (27).
    - Sem a alça de redimensionar em "Instruções do papel" (4).
    - Cartão Novo projeto com o texto da adaptação 12.
  - Único achado: o 5 (Baixa).

## AC-02: chrome da bancada — **APPROVED**

- **Método:** medi as faixas por varredura vertical em x=1000 e horizontal em y=500. Comparei menus, barra de ferramentas, abas, trilho e status contra o oráculo.
- **Entradas:** `oraculo/Plugins.png`, `oraculo/Tarefas.png`, `demo/…-s12.png`, `…-s12-dock.png`, `…-tarefas.png`, `real-1600x1000/…-tarefas.png`, `…-s12.png`.
- **Cobertura e limites:** tema Claro a 1600. O conteúdo de Tarefas não foi avaliado (fora do escopo).
- **Regra citada:** AC-02, surfaces.md (Workbench chrome), adaptações 10, 13, 14, 15, 32 e 41.
- **Observado:** valores idênticos no oráculo e nas capturas.

| Elemento | Posição medida | Esperado |
|---|---|---|
| Barra de título | y 0–37 | 38 |
| Barra de ferramentas | y 38–71, borda em 72 | 34+1 |
| Abas | y 73–102, borda em 103 | 30+1 |
| Trilho | x 0–45, borda em 46 | 46+1 |
| Barra de status | y 976–999, cor (36,60,89), escura | 24 |

  - A ordem dos menus de Arquivo a Ajuda, o seletor de projeto, a branch, o Ir para…, os agentes, as configurações e o perfil coincidem.
  - A barra de ferramentas segue a ordem do canvas. O separador antes de "Nova sessão" fica 1 px antes do canvas (41).
  - O trilho tem os mesmos 9 ícones mais Settings no pé, com o estado ativo idêntico em Plugins e Tarefas.
  - A segunda aba muda conforme a adaptação 13. O divisor da aba T-128 fica 1 px à direita (27).
  - Com o painel de ferramentas aberto, o chrome fica intacto.
  - No modo real, os comandos indisponíveis aparecem no papel fraco (32).

## AC-03: sem demonstração não há dado fictício; o que não existe aparece com motivo — **APPROVED**

- **Método:** inspeção de todas as capturas `real-*` em busca de dados do canvas e de estados vazios ou indisponíveis sem motivo.
- **Entradas:**
  - `real-1600x1000/*`: s01, s01-vazio, s02, s12, s12-dock, as seis páginas de S13, tarefas e os temas.
  - `real-1024x768/*`.
- **Cobertura e limites:** pela imagem não dá para confirmar que os valores exibidos (por exemplo "Arquivos 5", "Rust 76%", "RB", "x86_64-linux") são lidos do sistema. Confirmei apenas que nenhum dado do canvas aparece fora da demonstração.
- **Regra citada:** RQ-02, POL-09, surfaces.md e adaptações 1, 2, 6, 24, 25, 29, 31, 35, 36 e 38.
- **Observado:**
  - S01 traz só os 3 projetos-fixture, "Sem tarefa registrada", "Sem registro", sessões indisponíveis com frase e status bar honesta.
  - S12 mostra todos os painéis vazios com motivo e ações rebaixadas com motivo.
  - Nas páginas de S13 todas as linhas do canvas são mantidas como "Indisponível · motivo":
    - Modelos: faixa, régua e grade vazia com motivo.
    - Agentes: linhas do formulário mantidas.
    - Execução: cartões tracejados e medianas ausentes.
  - O chrome mostra "Nenhum projeto" e "Nenhum agente".
  - Não encontrei nenhum dado do canvas no modo real.

## AC-05: S02, painel de ferramentas, temas e largura mínima — **REJECTED**

- **Método:**
  - Inspeção visual das capturas.
  - Contraste de tinta contra o fundo dominante, medido por região.
  - Verificação de corte, sobreposição e nitidez de bordas a 1024.
- **Entradas:**
  - `demo/real …-s02.png`, `…-s12-dock*.png`.
  - Temas: `…-s02-escuro/contraste`, `…-s12-escuro/contraste`, `…-s12-dock-escuro/contraste`, `…-s13-escuro/contraste`, `…-tema-escuro/contraste`.
  - `real-1024x768/*`.
- **Cobertura e limites:**
  - S13 nos temas Escuro e Alto contraste só foi capturado na página Geral.
  - A 1024 só há modo real.
  - Não há artboard para S02 nem para o painel; julguei pela linguagem de S01 e S12 (adaptação 9).
- **Regra citada:** AC-05, surfaces.md ("the profile and target combos without an action are borderless and recessed (in high contrast without the recessed fill)"), adaptações 8, 26, 32, 37, 39 e 40, e DESIGN.md (indisponível distinguível do disponível).
- **Observado:**
  - S02 e o painel seguem a linguagem do canvas.
  - Não há corte nem sobreposição em 1024 nem nos temas.
  - Textos legíveis:
    - Escuro: tinta de 5,3 a 13,7:1.
    - Alto contraste, textos ativos: 10,9 a 15,7:1.
    - Alto contraste, indisponíveis misturados pela metade: 3,1 a 4,4:1, conforme as adaptações 32 e 37.
  - Motivo da rejeição: o achado 1 descumpre uma regra explícita de surfaces.md. Pela regra do objetivo ("não conformidade com regra obrigatória ⇒ REJECTED"), o AC fica rejeitado mesmo com severidade Baixa. Se você considerar essa cláusula não obrigatória, o AC passaria com achados Baixos.

## Achados

1. **S12 e bancada, tema Alto contraste, modo real (barra de ferramentas)**
   - **Evidência:** `real-1600x1000/1600x1000-s12-contraste.png` e `…-s12-dock-contraste.png`. Nos combos "Perfil" (x≈155–236) e "x86_64-linux" (x≈244–370), y≈43–66, há preenchimento rebaixado (16,31,50) sobre a barra (11,24,42). A tinta fica a 3,37:1, contra 3,62:1 sem o preenchimento.
   - **Impacto:** contradiz a adaptação 32 e surfaces.md, que mandam tirar o preenchimento no Alto contraste justamente para não perder contraste. Leitura um pouco pior.
   - **Severidade:** Baixa, mas é não conformidade de contrato.
2. **S12 real a 1024×768 (bordas internas dos painéis)**
   - **Evidência:** `real-1024x768/1024x768-s12.png`. As bordas entre Detalhes e Plugin Host/Sugeridos (y=482 e 489: (221,228,236) e (220,227,235)) e entre Plugin Host e Sugeridos (x=684–685 e 691–692: tons mesclados (234,238,243)/(229,235,241)) estão borradas, em vez do traço nítido (213,222,232) que aparece no resto. Indica layout em coordenada fracionária.
   - **Impacto:** separadores visivelmente mais fracos e difusos que os demais (DESIGN.md e adaptação 41 pedem separadores nítidos).
   - **Severidade:** Baixa.
3. **S12 a 1024×768 (largura da lista)**
   - **Evidência:** mesmo arquivo. O painel da lista mede 300 (x 53–352), contra 350 em surfaces.md ("list 350"). A adaptação 5 só cobre o reposicionamento de Plugin Host e Sugeridos abaixo de 1100.
   - **Impacto:** proporção diferente do contrato, sem adaptação registrada. Não há corte.
   - **Severidade:** Baixa.
4. **S13 real (toggles indisponíveis), todos os temas**
   - **Evidência:**
     - `real-1600x1000/1600x1000-s13.png`: "Retomar sessão de agente" (≈661–697, 705–723) e "Mostrar custos estimados" (≈661–697, 846–864).
     - `…-s13-teclado.png`: "Acordes" (≈661–697, 177–195).
     - No Claro, o trilho (203,216,230) com botão branco é praticamente igual ao toggle desligado disponível do canvas (210,217,223) em Plugins (Java/Maven).
     - No Escuro (`…-s13-escuro.png`), o trilho (58,66,80) sobre (27,30,35) tem cerca de 1,9:1.
   - **Impacto:** só a frase ao lado distingue o indisponível de um "desligado" disponível. Os botões mudam de forma; os toggles não. Não há nas capturas um toggle disponível desligado para confirmar a diferença.
   - **Severidade:** Baixa.
5. **S01 (zona "Arraste uma pasta"), demo e real**
   - **Evidência:** `demo-1600x1000/1600x1000-s01.png`, cantos ≈(14,772), (1203,772), (14,923), (1203,923). No oráculo os cantos são arredondados e tracejados. Na captura os traços param antes do canto e sobra um ponto isolado dentro do canto (≈(17,776)). O ritmo do tracejado também difere. O mesmo ocorre em `real-1600x1000/1600x1000-s01.png`.
   - **Impacto:** defeito de acabamento localizado; difere do canvas.
   - **Severidade:** Baixa.
6. **S13 real (valores fixos com tratamentos diferentes)**
   - **Evidência:**
     - `real-1600x1000/1600x1000-s13.png`: Fontes em caixas rebaixadas (adaptação 38), mas "Zoom da interface" (≈661–865, 530) e "Projetos recentes" (≈661–805, 663) como texto solto.
     - `…-s13-execucao.png`: "Prazo padrão: 10 segundos · fixo nesta versão" (≈661–830, 537), também texto solto.
   - **Impacto:** o mesmo estado (valor fixo) aparece com duas linguagens visuais. As linhas do canvas e o motivo estão mantidos.
   - **Severidade:** Baixa.
