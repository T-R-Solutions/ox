<!-- Relatório final do revisor visual independente, rodada 10, transcrito sem edição. -->

# Parecer de revisão visual, rodada 10

Trabalhei só com os arquivos da pasta `revisao-visual-r10/`. Comparei cada captura com o oráculo na mesma largura (1600×1000, escala 1). Usei recortes ampliados de 2× a 8×, mapas de diferença pixel a pixel, perfis de cor por linha e coluna para medir as faixas do chrome, e cálculo de contraste WCAG por região. Os arquivos de rascunho estão em `/tmp/claude-1000/s/722254500643/scratchpad/revisao-visual-r10/trab/`.

## Resumo

- **AC-01:** REJECTED. A falha é por regra, não por severidade: uma diferença de cor e traço de ícone não registrada.
- **AC-02:** APPROVED, com limites de cobertura.
- **AC-03:** REJECTED, pelo achado 2: o modo real de Agentes omite as linhas do canvas que surfaces.md manda manter.
- **AC-05:** REJECTED, pelos achados 3 e 4: no Alto contraste, comandos indisponíveis não se distinguem dos disponíveis.

---

## AC-01 — S01, S12 e as seis páginas de S13 em demonstração iguais ao canvas

**Método:** comparei captura e oráculo lado a lado, região por região: barra de título, cabeçalho ou faixa, filtros, grade, inspetor, painéis, gráficos, rodapé e barra de status. Usei o mapa de diferença para achar desvios e amostrei cores de ícones e texto.

**Insumos (oráculo ↔ captura):**
- `oraculo/Main.png` ↔ `capturas/demo-1600x1000/1600x1000-s01.png`
- `Plugins.png` ↔ `1600x1000-s12.png` e `1600x1000-s12-dock.png`
- `CfgGeral.png` ↔ `1600x1000-s13.png`
- `CfgTeclado.png` ↔ `1600x1000-s13-teclado.png`
- `CfgModelos.png` ↔ `1600x1000-s13-modelos.png`
- `CfgAgentes.png` ↔ `1600x1000-s13-agentes.png`
- `CfgPermissoes.png` ↔ `1600x1000-s13-permissoes.png`
- `CfgVerificacao.png` ↔ `1600x1000-s13-execucao.png`

**Cobertura e limites:** só o tema Claro e só o estado estático capturado. Hover, hints e comportamento não foram observados. Nos gráficos do oráculo, que estão em animação, comparei moldura, linhas de grade, eixos e posições, não as barras (adaptação 17). Medi as linhas de grade de Sessões (S01), Memória e Latência (S12) e Consumo (Modelos): ficam nas mesmas coordenadas y do oráculo.

**Regra:** "mesmas regiões, ordem, textos, ícones, cores e proporções; diferenças só nas adaptações registradas; nenhum achado de severidade média ou superior."

**Observado:**
- Regiões, ordem, textos, dimensões e cores coincidem em todas as telas.
- As diferenças de texto ficam em ≤1 px vertical e ≤2 px horizontal acumulado (adaptações 19 e 27).
- As demais diferenças batem com adaptações registradas, nas quais me apoiei:
  - 2 e 12: textos de S01.
  - 3: placeholders sem Alt+F e sem Ctrl+E.
  - 4: "Em breve" esmaecido; sem "Seguir o sistema"; Densidade com 2 opções; cor de destaque única; legenda de Animações; ausência do marcador "Alterado" e do ponto na árvore; rodapé "As preferências valem somente nesta sessão." no lugar de "1 alteração não aplicada" ou "Salvo em ~/.config/…"; Aplicar e "Restaurar esta página" esmaecidos; tabela de atalhos reais; coluna Quando com 130.
  - 7: rótulos de grupo sem espaçamento entre letras.
  - 8: prévia do cartão Alto contraste.
  - 11: assinatura no lugar de "OX".
  - 13: aba "T-128" ou "Plugins".
  - 20: anel de foco no campo Pesquisar e no item da árvore.
  - 21: "Demonstração" na barra de status e chip no cabeçalho de S13.
  - 22, 28 e 30: tabela sem linha selecionada, marca de seleção do Ox e linha "não há conflitos".
  - 33: marca "TS" desenhada por traço.
  - 34: amostra de cor 3 px à direita.
- Fora das adaptações, encontrei o **achado 1** (cor e traço de ícones monocromáticos).

**Estado: REJECTED.** O achado 1 é Baixa, então não aciona o gate de severidade. Mas a própria AC exige "diferenças só nas adaptações registradas", e essa diferença não está registrada. Pela régua "igual ao canvas", não aprovo. Se o critério de decisão for só a severidade, o resultado seria APPROVED com um achado Baixa.

---

## AC-02 — chrome da bancada

**Método:** medi as faixas com perfil de cor (coluna x=1400, linha y=800, coluna x=300 no rodapé) e comparei ordem de menus e controles.

**Insumos:**
- `oraculo/Plugins.png` e `oraculo/Tarefas.png`
- `demo-1600x1000/1600x1000-s12.png`, `1600x1000-s12-dock.png` e `1600x1000-tarefas.png`
- `real-1600x1000/1600x1000-tarefas.png`, `1600x1000-s12.png` e `1600x1000-s12-dock.png`

**Cobertura e limites:** só S12 e Tarefas. As outras superfícies da bancada não foram capturadas. Menus abertos, hover e hints não foram observados.

**Regra:** barra de título 38, barra de ferramentas 34, abas 30 e trilho 46 (cada um mais a borda de 1), barra de status escura, menus e controles na ordem do canvas.

**Observado:**

| Faixa | Oráculo | Captura |
|---|---|---|
| Barra de título | y 0–37 | idem |
| Barra de ferramentas | 38–71, borda em 72 | idem |
| Abas | 73–102, borda em 103 | idem |
| Trilho | x 0–45, borda em 46 | idem |
| Barra de status | y 976–999, cor (36,60,89) | idem |

- Nas capturas de demonstração, os valores batem pixel a pixel com Plugins e com Tarefas.
- Menus (Arquivo → Ajuda), seletor de projeto, branch, Pesquisar com Ctrl+K, agentes, engrenagem e iniciais estão na ordem do canvas.
- Barra de ferramentas: Voltar/Avançar | Salvar, Desfazer | dev, alvo | Executar tarefa, Verificar, ◻ | Nova sessão. Mesma ordem.
- No modo real Claro, os comandos indisponíveis usam o papel fraco (6,9:1 para Voltar contra 3,8:1 para os demais) e os combos ficam rebaixados sem borda (adaptação 32).
- A barra de status desloca itens por causa de "Demonstração" (adaptação 21).

**Estado: APPROVED**, sem achados na geometria nem na ordem. A falha do chrome no Alto contraste está registrada em AC-05 (achado 3).

---

## AC-03 — sem demonstração, nenhum dado fictício; o que não existe aparece vazio ou indisponível com motivo

**Método:** inspecionei cada captura real, verifiquei os estados vazios e a presença do motivo, e conferi se as páginas mantêm as linhas do canvas como surfaces.md exige.

**Insumos:**
- `real-1600x1000/`: s01, s01-vazio, s02, s12, s12-dock, tarefas, e s13, s13-teclado, s13-modelos, s13-agentes, s13-permissoes, s13-execucao.
- `real-1024x768/`: todos.

**Cobertura e limites:**
- Não consigo verificar pela imagem que "RB" vem da conta do sistema (adaptação 6). As iniciais coincidem com as da demonstração.
- Também não consigo verificar que "x86_64-linux", "Rust 1.99" e "X11" são lidos do ambiente.
- Hints com motivo não foram observados.

**Regras:**
- AC-03.
- POL-09 ("desconhecido não é zero").
- RQ-02.
- surfaces.md: "Models, Agents, Permissions (including Pedidos) and Execution keep the canvas rows; without a demonstration each integration value reads unavailable with its reason."

**Observado:**
- **S01:** só dados das fixtures. "Sem tarefa registrada", "Sem Git", cartão "Sem registro" (adaptação 25), "Histórico de sessões indisponível nesta versão" dentro da moldura de grade, Nova janela esmaecida, status "Plugin Host não conectado" e "Nenhum provedor de IA conectado". s01-vazio tem estado vazio com glifo e motivo.
- **S12:** listas vazias com motivo, ações rebaixadas com "Disponível quando o Plugin Host estiver conectado", propriedades "Indisponível · …".
- **S13:** Modelos, Permissões e Execução mantêm as linhas com "Indisponível · motivo" ou "Não aplicada". Geral e Teclado mostram valores reais.
- Não encontrei número inventado.
- Encontrei os **achados 2 e 5**.

**Estado: REJECTED**, pelo achado 2: não conformidade com regra de surfaces.md, que classifiquei como Média.

---

## AC-05 — S02 e painel de ferramentas na linguagem do canvas; três temas legíveis, inclusive a 1024×768

**Método:** inspeção visual, medição de contraste WCAG (pico do texto contra o fundo local) e comparação da distinção entre comandos disponíveis e indisponíveis em cada tema.

**Insumos:**
- `demo/1600x1000-s02.png`, `demo/1600x1000-s12-dock.png`
- `real-1600x1000/`: s02, s02-escuro, s02-contraste, s12-dock, s12-dock-escuro, s12-dock-contraste, s12-escuro, s12-contraste, s13-escuro, s13-contraste, tema-escuro, tema-contraste.
- `real-1024x768/`: s01, s02, s12, s13, s13-teclado, s13-permissoes.

**Cobertura e limites:**
- Escuro e Alto contraste só no modo real, nas páginas Geral de S13, S12, S01 e S02.
- Não há captura de Teclado, Modelos ou Permissões em Escuro ou Alto contraste.
- Não há S12 com painel de ferramentas a 1024.
- Sem teste com tecnologia assistiva.

**Regras:**
- AC-05.
- Adaptações 8, 9, 15, 26 e 32.
- surfaces.md: "Unavailable buttons share one recessed, borderless look"; "half transparent in high contrast".
- DESIGN.md §14: "unreadable essential text, clipped critical action".

**Observado:**
- **Linguagem do canvas:** S02 segue o cabeçalho de S01 e os campos do canvas. O painel de ferramentas tem abas sublinhadas e estado vazio com glifo e motivo (adaptação 9).
- **Legibilidade:** os textos secundários medem 5,2 a 7,3:1 no Escuro e cerca de 13:1 no Alto contraste.
- **1024×768:** não vi corte nem sobreposição. A barra de título omite o indicador de agentes (adaptação 15). O inspetor de S01 e o conteúdo de S13 rolam, com barra de rolagem visível. Permissões cai a coluna de capacidade para 176 e tira o cadeado dos chips "Somente você", que continuam inteiros.
- **Distinção de indisponível no Alto contraste:** falha. Ver **achados 3 e 4**, e o achado 6 (Baixa).

**Estado: REJECTED** (achados 3 e 4, de severidade Média).

---

## Achados

1. **Ícones monocromáticos com cor e traço diferentes do canvas**
   - **Onde:** S12 demonstração (Visão geral › Permissões) e S13 Permissões demonstração (matriz).
   - **Evidência:**
     - S12: `oraculo/Plugins.png` contra `demo/1600x1000-s12.png`, ícone de "Acesso à rede" em cerca de (436,531). O canvas é verde-azulado #2F8C8A; a captura é ardósia #43566E, com traço mais grosso.
     - S13 Permissões: `oraculo/CfgPermissoes.png` contra `demo/1600x1000-s13-permissoes.png`, ícones da coluna Capacidade em cerca de (316,320) "Acesso à rede", (316,355) "Git: commit" e (316,390) "Git: push". O canvas é #2F8C8A; a captura é #263548, traço mais pesado.
     - Os outros ícones da coluna (Ler workspace, Escrever, Executar, Aceitar) coincidem em cor.
   - **Impacto:** quebra a codificação por cor do canvas. Não está nas adaptações.
   - **Severidade:** Baixa. Faz AC-01 falhar pela cláusula "diferenças só nas adaptações registradas".

2. **Agentes no modo real sem as linhas do formulário do canvas**
   - **Onde:** S13 Agentes, modo real.
   - **Evidência:** `real-1600x1000/1600x1000-s13-agentes.png`. Abaixo dos botões em cerca de (297,303) a página termina. Toda a seção do agente que `oraculo/CfgAgentes.png` mostra em y 380–750 não existe: Nome, Instruções do papel, Modo de operação, Skills disponíveis, Prazo por tentativa, Tentativas automáticas, Ferramentas de plugins.
   - **Contraste com as páginas irmãs:** Modelos, Permissões (com Pedidos) e Execução mantêm suas linhas como "Indisponível · motivo".
   - **Impacto:** o usuário não vê quais configurações de agente existirão. É estrutura do canvas omitida em vez de "indisponível com motivo". Contraria a frase de surfaces.md "Models, Agents … keep the canvas rows".
   - **Leitura contrária:** surfaces.md diz "In a demonstration, Agentes shows the selected agent's form", o que poderia justificar a omissão. Mesmo assim, a regra geral de manter as linhas cita Agents explicitamente.
   - **Severidade:** Média (não conformidade com regra).

3. **Alto contraste: comandos indisponíveis da barra de ferramentas indistinguíveis dos disponíveis**
   - **Onde:** chrome da bancada, tema Alto contraste, modo real.
   - **Evidência:** `real-1600x1000/1600x1000-s12-contraste.png` e `1600x1000-s12-dock-contraste.png`, barra de ferramentas y 38–72.
     - Contraste dos ícones: Voltar (disponível) 13,6:1; Avançar, Salvar, Desfazer e os ícones ✓ e ✧ (indisponíveis) 10,8:1; ◻ Cancelar 6,6:1.
     - Só os rótulos de Executar, Verificar e Nova sessão ficam semitransparentes (3,6:1). Os ícones desses comandos continuam brancos.
     - No Claro e no Escuro a distinção funciona: 6,9 contra 3,8 e 8,7 contra 5,3.
   - **Impacto:** os comandos só com ícone (Avançar, Salvar, Desfazer, Cancelar) parecem habilitados no Alto contraste. O usuário clica e nada acontece; o motivo só aparece no hint. Contraria a adaptação 32 e surfaces.md: "half transparent in high contrast" vale para o comando inteiro.
   - **Severidade:** Média.

4. **Alto contraste: Importar e Exportar desabilitados parecem habilitados**
   - **Onde:** rodapé da árvore de S13, modo real.
   - **Evidência:** `real-1600x1000/1600x1000-s13-contraste.png`, cerca de (28–165, 953–989).
     - Alto contraste: 12,4:1 contra 16,9:1 de um item normal da árvore. Os dois parecem brancos, e não há outra pista de forma.
     - Claro: 5,5 contra 11,5. Escuro: 6,9 contra 12,9. Nesses temas a distinção funciona.
   - **Impacto:** a adaptação 29 exige que fiquem esmaecidos. No Alto contraste não se distinguem de links ativos, e o motivo fica só no hint.
   - **Severidade:** Média.

5. **Modelos no modo real: região de consumo perde a moldura do gráfico**
   - **Onde:** S13 Modelos, modo real.
   - **Evidência:** `real-1600x1000/1600x1000-s13-modelos.png`, cerca de (968–1576, 665–710). Ficam só o título, uma régua e a frase. No oráculo, `CfgModelos.png` (968–1576, 650–850), há eixos de categoria e cinco linhas de grade.
   - **Comparação:** o S01 real, em Sessões · 14 dias, mantém as linhas de grade com a frase dentro.
   - **Impacto:** a adaptação 31 e surfaces.md dizem "keeps its frame". A região encolhe para cerca de 40 px e a proporção da seção Limites e consumo muda.
   - **Severidade:** Baixa.

6. **Botões indisponíveis de S12 sem aparência única**
   - **Onde:** S12 Detalhes, modo real, todos os temas.
   - **Evidência:** `real-1600x1000/1600x1000-s12*.png`, cerca de (684–977, 280–310). "Instalar" está em seminegrito, enquanto "Ativar" e "Desinstalar" estão em peso regular. A cor é a mesma: 5,0, 6,2 e 9,2:1 por tema. No Alto contraste, "Instalar" em seminegrito branco sugere uma ação primária disponível.
   - **Impacto:** contraria "Unavailable buttons share one recessed, borderless look" e o critério de rótulo sem negrito da adaptação 32.
   - **Severidade:** Baixa.

### Observações que não são achados (limites)

- O botão "Criar e abrir" de S02 aparece habilitado com os campos vazios, em todos os temas. A imagem não mostra se a validação acontece ao clicar.
- Em s13-escuro e s13-contraste, o botão OK tem um anel claro ou amarelo, embora a adaptação 20 ponha o foco na árvore. A causa não é determinável pela imagem.
- A página Tarefas real e a de demonstração têm conteúdo fora do escopo; comparei só o chrome.
