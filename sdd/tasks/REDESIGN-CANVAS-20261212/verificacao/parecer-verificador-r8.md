**A rodada ainda não reúne condições de aceite: AC-06 está REJECTED e AC-09 está INCONCLUSIVE.** Os demais critérios estão APPROVED dentro do alcance do pacote.

A observação ficou restrita a este diretório. Inspecionei código, logs, 39 capturas nativas e os nove renders pertinentes ao escopo. Executei apenas inspeções e verificações em memória, sem compilar, alterar arquivos ou acessar a rede.

**Matriz pedido → critério → observação**

| Parte do pedido/contrato | Critério | Observação independente |
|---|---|---|
| Refatorar as telas até corresponderem ao canvas | AC-01, AC-02, AC-05 | Composição visual conferida; diferenças observadas cobertas pelas adaptações registradas. |
| Chrome: título, dez menus, projeto, branch, pesquisa, agentes, configurações, perfil, ferramentas, trilho, abas e status | REQ-01 / AC-02 | Presentes na ordem esperada. Dimensões declaradas no código e compatíveis com as capturas. |
| S01, Plugins e seis páginas de Configurações | REQ-02 / AC-01 | Comparadas individualmente com os renders correspondentes. |
| Sem demonstração: dados reais ou indisponibilidade explicada | REQ-03 / AC-03 | Não encontrei vazamento dos valores do fixture nos caminhos de renderização examinados. Leitura parcial é identificada. |
| Demonstração explícita, separada e sem histórico | REQ-04 / AC-04 | Ativação exige valor exatamente `"1"`; histórico e operações em pastas reais são bloqueados. Rótulos presentes. |
| S02, painel de ferramentas, temas e largura mínima | REQ-05 / AC-05 | Capturas legíveis; conteúdo excedente usa rolagem. |
| Teclado e preservação dos destinos | REQ-06 / AC-06 | Destinos preservados, mas há divergências de paridade e ordem de foco descritas nos achados. |
| Geração, formatação, lint e testes | REQ-07 / AC-07 | Logs registram exit 0. Ensaios gráficos ignorados pelo teste comum são distinguidos abaixo. |
| Cores por tokens; arte multicolorida gerada; SVG sem texto | REQ-08 / AC-08 | Geração conferida em memória; nenhuma cor literal executável encontrada no escopo da busca. |
| Dependências/features, escopo, preservação, ações proibidas e documentos | REQ-09 / AC-09 | Há evidência positiva para vários itens; a preservação integral das edições preexistentes não está demonstrada. |
| Q-1: shell e telas existentes; Q-2: real + demonstração | AC-01…AC-06 | Aplicados à comparação e à inspeção; conteúdo das demais telas não foi cobrado como reprodução do canvas. |
| Análise criteriosa e condição de conclusão | AC-01…AC-09 e regra de entrega | Esta análise foi realizada; a condição de conclusão permanece insatisfeita. |

**Comandos e exits**

Os comandos abaixo são os registrados nos logs; não foram repetidos nesta verificação.

| ID | Comando registrado | Input/evidência | Exit |
|---|---|---|---:|
| L1 | `python3 tools/build_design.py --check` | `logs/build-design.log` | 0 |
| L2 | `cargo fmt --all --check` | `logs/fmt.log` | 0 |
| L3 | `env CLIPPY_CONF_DIR=~/Projetos/ox/scripts/config/native/clippy cargo clippy --workspace --all-targets --locked --offline -- -W clippy::all -W clippy::pedantic -W clippy::nursery -W clippy::cargo -D warnings` | `logs/clippy.log` | 0 |
| L4 | `cargo test --workspace --locked --offline` | `logs/test.log` | 0 |
| L5 | `python3 tools/build_canvas_icons.py --check` | `logs/canvas-icons.log` | 0 |
| L6 | `python3 tools/check_contrast.py` | `logs/contrast.log` | 0 |
| L7 | `python3 sdd/tasks/REDESIGN-CANVAS-20261212/verificacao/restricoes.py` | `logs/restricoes.log` | 0 |
| L8 | `python3 sdd/tools/validate.py --root . --task REDESIGN-CANVAS-20261212 --matrix` | `logs/sdd-matrix.log` | 0 |

Nesta observação executei `rg`, leituras com `nl`/`sed` e scripts inline com `python3 -B`, todos concluídos com exit 0. Os scripts conferiram geração, XML dos SVGs, hashes, dimensões das capturas e contraexemplos da classificação de preservação. A inspeção de imagens usou `view_image`, concluída com sucesso, sem código de saída de processo.

**Resultado por AC**

| AC / estado | Método e inputs | Comandos/exits | Observado versus esperado |
|---|---|---|---|
| **AC-01 — APPROVED** | Comparação visual independente: `capturas/demo-1600x1000/`, `oraculo/render/{Main,Plugins,Cfg*}.png`, fontes em `oraculo/canvas/`; adaptações como diferenças permitidas. | Leitura/inspeção: sucesso; imagens: sem exit aplicável. | S01, Plugins e as seis páginas mantêm regiões, hierarquia, textos, ícones e proporções. Assinatura, atalhos reais, opções disponíveis, rótulo de demonstração e gráficos completos correspondem às adaptações. Nenhum achado visual médio ou superior identificado. |
| **AC-02 — APPROVED** | Capturas de Plugins com/sem painel e Tarefas; `chrome.rs`, `dock.rs`; fontes Plugins/Tarefas do canvas. | Inspeção: exit 0. | Título 38, ferramentas 34, trilho 46 e abas 30, com bordas conforme adaptação. Menus, controles e status escuro preservados. Constantes em `material/ox-ui/desktop/chrome.rs:18`; abas em `desktop/dock.rs:93`. |
| **AC-03 — APPROVED** | Inspeção dos caminhos reais em `desktop.rs`, `start.rs`, `plugins.rs`, `settings.rs`, `views.rs`, `project_facts.rs`, `project_store.rs`; capturas reais; testes registrados. | Inspeção: exit 0; L4: 0. | Fixture condicionado a demonstração. Plugins, provedores, agentes, sessões e métricas indisponíveis apresentam motivo. Projetos, datas, fixação, branch e linguagens têm origem identificável. Erros de leitura não viram tamanho zero silencioso. |
| **AC-04 — APPROVED** | Fluxos de inicialização, histórico, abertura/criação/execução e rotulagem; `demo.rs`, `desktop.rs`, cabeçalhos/rodapés e capturas demo. | Inspeção: exit 0; L4: 0. | `demo::requested()` aceita somente `OX_DEMO=1`. Histórico retorna antes de I/O; abertura, criação, seletor e execução são recusados antes dos efeitos. Rótulo visível em S01/S02, bancada e Configurações; título também identifica a demonstração. |
| **AC-05 — APPROVED** | S02 e painel; capturas reais Claro/Escuro/Alto contraste; seis capturas 1024×768; `DESIGN.md`, tokens e layouts responsivos. | Inspeção: sucesso; L6: 0. | Campos, botões, cabeçalhos e estados vazios seguem a linguagem adotada. Não identifiquei sobreposição ou texto ilegível nas capturas. Conteúdo abaixo da área disponível tem rolagem. Contraste registrado: 144 pares aprovados. |
| **AC-06 — REJECTED** | Cruzamento entre `controls()`, handlers e widgets; `desktop.rs`, `start.rs`, `plugins.rs`, `settings.rs`, `chrome.rs`, `dock.rs`, `views.rs`, `workbench.rs`; testes registrados. | Inspeção: exit 0; L4: 0. | Destinos continuam enumerados e alcançáveis. Filtros e botões examinados têm predicados coerentes, mas permanecem ação de inspeção pelo ponteiro fora do foco em estados transitórios e inversão da ordem visual na paleta. Ver achados F1/F2. |
| **AC-07 — APPROVED** | Leitura crítica dos quatro logs obrigatórios. | L1–L4: todos 0. | Geração, fmt, clippy estrito e teste do workspace satisfazem os exits esperados. Isso não significa execução dos testes gráficos marcados `ignored`. |
| **AC-08 — APPROVED** | Busca de literais; regeneração em memória com os geradores fornecidos; comparação integral; XML dos ícones e assinaturas; inspeção da aplicação de tintas. | Verificação própria: 0; L1/L5: 0. | `tokens.rs` e `canvas_icons.rs` coincidem com a geração. São 110 ícones: 59 monocromáticos e 51 multicoloridos. Nenhum elemento de texto nos SVGs gerados nem nas duas assinaturas. Quatro hexadecimais encontrados estão somente em comentários. |
| **AC-09 — INCONCLUSIVE** | Inspeção de `restricoes.py`, log, manifests/base, proveniência e documentos; comparação própria do manifest e hashes; contraexemplos em memória. | Verificação própria: 0; L7/L8: 0. | Log apresenta PASS e documentos contêm as âncoras. Manifest ox-ui coincide com a base. Entretanto, o algoritmo não demonstra ausência de reversões preexistentes; faltam os conteúdos da base necessários à avaliação independente dos trechos reescritos. Ver F3. |

**Achados**

**F1 — Paridade de inspeção em S01 durante operações — severidade média — AC-06.**

Com `history_busy`, `busy` ou `closing`, `entry_controls()` retorna antes de incluir as linhas de recentes. Contudo, a área dessas linhas mantém `.on_enter(hover)`, e `SelectRecent` continua alterando o projeto inspecionado sem verificar disponibilidade.

Evidências:

- [desktop.rs:1167](/tmp/claude-1000/s/722254500643/scratchpad/verificador-r8/material/ox-ui/desktop.rs:1167): retirada das linhas da ordem de foco.
- [start.rs:1008](/tmp/claude-1000/s/722254500643/scratchpad/verificador-r8/material/ox-ui/desktop/start.rs:1008): ação de entrada do ponteiro permanece instalada.
- [desktop.rs:1607](/tmp/claude-1000/s/722254500643/scratchpad/verificador-r8/material/ox-ui/desktop.rs:1607): seleção aceita sem o predicado de disponibilidade.

Exemplo alcançável: durante a gravação de uma fixação no histórico, mover o ponteiro entre recentes muda o inspetor; Tab não oferece essas linhas. Os botões de abertura estão corretamente desabilitados, mas a ação de inspeção pelo mouse permanece. Esperado: paridade também para essa ação.

**F2 — Ordem de Tab da paleta diverge da disposição visual — severidade baixa — AC-06.**

A ordem programada é **pesquisa → Fechar → resultados**. A disposição vertical é **Fechar → pesquisa → resultados**.

Evidências: [desktop.rs:978](/tmp/claude-1000/s/722254500643/scratchpad/verificador-r8/material/ox-ui/desktop.rs:978) e [views.rs:1200](/tmp/claude-1000/s/722254500643/scratchpad/verificador-r8/material/ox-ui/desktop/views.rs:1200).

Ambos os controles são alcançáveis; a divergência é com a exigência expressa de que Tab siga a ordem visual.

**F3 — PASS de preservação admite reversões não detectadas — severidade média da evidência — AC-09.**

A classificação de `restricoes.py` apresenta falsos negativos verificáveis:

- Reversão de uma **exclusão preexistente**: `added_lines` vazio é classificado diretamente como “mantido”.
- Reversão de um **acréscimo preexistente**: pode virar apenas “reescrito”/INFO, sem incrementar reversões.
- Presença de linhas em outro ponto do arquivo pode satisfazer a comparação, pois ela descarta posição e contexto.

Evidência: [restricoes.py:176](/tmp/claude-1000/s/722254500643/scratchpad/verificador-r8/material/tools/restricoes.py:176), especialmente a condição da linha 188 e o tratamento da linha 195.

A reprodução em memória da classificação, com **arquivo atual exatamente igual ao HEAD**, produziu:

| Edição da base posteriormente desfeita | Resultado do algoritmo |
|---|---|
| Exclusão preexistente | 1 mantido; **0 revertidos** |
| Acréscimo preexistente | 1 reescrito; **0 revertidos** |

O [log:8](/tmp/claude-1000/s/722254500643/scratchpad/verificador-r8/logs/restricoes.log:8) registra 184 trechos mantidos, 57 reescritos e zero revertidos. **Isso não prova que nenhuma edição preexistente foi revertida.** Também não prova que ocorreu perda: a situação permanece inconclusiva.

Faltam `base-working-tree.tar.gz`, `diff-head.patch` e os conteúdos HEAD pertinentes para confrontar independentemente os trechos e sua preservação semântica.

**Cobertura dos pontos especiais**

| Ponto solicitado | Resultado |
|---|---|
| Demonstração abre, cria ou executa em pasta real? | Não pelos caminhos examinados. Guardas em `desktop.rs:752`, `:1287` e `:1340`; criação compartilha a guarda de abertura. |
| Tab/Shift+Tab em menu sem ações | Seguro: lista vazia retorna antes de índice/módulo, em `desktop.rs:1883`. Teste específico consta como aprovado no log. |
| Busca de Plugins | Renderização e foco compartilham `visible_plugins()`, em `plugins.rs:36`; linhas filtradas não permanecem no foco. |
| Filtro S01 sem histórico, linguagem residual e histórico em operação | Predicados compartilhados em `desktop.rs:585` e `:590`. Sem recentes, filtros ficam inoperáveis e fora do foco; havendo recentes, linguagem residual pode ser limpa. |
| Controles clicáveis de S01/S02 nos estados transitórios | Predicados de cabeçalho, formulário, avisos, confirmação e ações do inspetor correspondem à ordem examinada. A exceção de inspeção por entrada do ponteiro é F1. |
| Filtros antes dos avisos de histórico | Correto: filtros precedem tentar novamente, redefinir, confirmação e linhas em `desktop.rs:1171`. |
| Erros de leitura e nomes não UTF-8 | Diretório, entrada, tipo, nome e metadados ilegíveis marcam `unreadable`; tamanho ilegível é descartado com leitura parcial, em `project_facts.rs:166`, `:180`, `:185`, `:191` e `:212`. |
| Causa da leitura parcial, inclusive sem linguagens | Correto: distingue limite, entradas ilegíveis ou ambos em `start.rs:34`; mensagem aplicada também ao ramo sem linguagens em `start.rs:1478`. Exclusões deliberadas da varredura, como diretórios de build e links, são parte do escopo declarado. |
| Restrições e limites de `restricoes.py` | Escopo fora da base usa `mtime`; preservação usa heurística por linhas; execução `full` depende dos registros encontrados; publicação e remedição têm limites expressos. HEAD/índice atuais demonstram estado atual, sem provar toda a sequência histórica de ações. |
| Sustentação de AC-07 | Sim para os comandos exigidos. `logs/test.log:46` registra 11 ensaios gráficos ignorados; a unidade ox-ui registra 105 aprovados e um auxiliar ignorado, executado por testes-pai. |

Os nove REQs possuem correspondência nominal nos ACs; não identifiquei requisito funcional do pedido original sem critério. A condição administrativa de conclusão — seção 9 preenchida — não tem AC próprio e não está disponível neste recorte.

As capturas sustentam a observação visual, mas não substituem ensaio interativo dos estados transitórios. O log de matriz sustenta estrutura declarada, conforme seu próprio limite. Para fechar esta rodada, permanecem a correção das divergências de AC-06 e evidência suficiente de preservação para AC-09.