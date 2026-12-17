**Parecer: a rodada não pode ser aceita.** AC-03 e AC-06 estão **REJECTED**; AC-09 está **INCONCLUSIVE**. A composição visual examinada sustenta AC-01, AC-02 e AC-05.

Trabalhei somente neste diretório, sem rede, compilação, alteração de arquivos ou execução do aplicativo. Examinei as 39 capturas nativas, nove renders pertinentes, fontes, geradores e logs.

| Pedido / requisito | Critério | Observação |
|---|---|---|
| S01, Plugins e seis páginas de Configurações iguais ao canvas — REQ-02 | AC-01 | Composição compatível nas capturas; diferenças principais cobertas pelas adaptações registradas. |
| Chrome com menus, ferramentas, trilho, abas e status — REQ-01 | AC-02 | Ordem e geometria consistentes entre código, canvas e capturas de Plugins/Tarefas. |
| Somente informação real ou indisponível com motivo — REQ-03 | AC-03 | Não encontrei vazamento do fixture; encontrei erro de leitura convertido silenciosamente em zero. |
| Demonstração explícita, separada e sem histórico — REQ-04 | AC-04 | Ativação exige exatamente `OX_DEMO=1`; operações reais e histórico têm bloqueios anteriores aos efeitos. |
| S02, painel de ferramentas, temas e largura mínima — REQ-05 | AC-05 | Capturas legíveis, com reorganização e rolagem nas superfícies estreitas. |
| Teclado e preservação dos destinos — REQ-06 | AC-06 | Destinos preservados; ordem de foco diverge dos controles apresentados em dois estados. |
| Geração, formatação, lint e testes — REQ-07 | AC-07 | Logs exigidos registram exit 0; ensaios nativos estão ignorados no teste do workspace. |
| Cores por tokens/arte autorizada; SVG sem texto — REQ-08 | AC-08 | Recomputação exata dos geradores; busca cromática sem ocorrências; 112 SVGs sem elementos `text`. |
| Escopo, base, dependências, ações proibidas e documentos — REQ-09 | AC-09 | Script registra PASS, mas possui limites de comprovação; observação documental dependente interrompida. |
| Análise criteriosa e repetição até atender ao pedido | AC-01/02/05 e regra de conclusão | A revisão independente encontrou não conformidades que exigem correção e nova observação. |
| Registro, revisão visual e preenchimento da seção 9 | Etapas 7–9; sem cobertura completa nos ACs | O fechamento não é verificado por `restricoes.py`; lacuna de cobertura. |

**Achados**

1. **F1 — Média — AC-03: falha de metadados vira zero sem aviso.**  
   Em [project_facts.rs:197](/tmp/claude-1000/s/722254500643/scratchpad/verificador-r4/material/ox-ui/desktop/project_facts.rs:197), `entry.metadata().map_or(0, …)` transforma erro em tamanho zero, sem marcar `partial`. Depois, as linguagens com zero bytes são removidas. A apresentação calcula percentuais e só informa leitura parcial quando esse sinal está ativo: [start.rs:1450](/tmp/claude-1000/s/722254500643/scratchpad/verificador-r4/material/ox-ui/desktop/start.rs:1450).

   Assim, uma falha de metadados durante a varredura pode omitir uma linguagem e apresentar percentuais aparentemente completos. É uma conclusão estática sobre esse caminho de erro; não reproduzi a falha no sistema de arquivos. O esperado é preservar a condição desconhecida e informar leitura parcial/indisponível com motivo. Contraria POL-04 e POL-09: “desconhecido não é zero”.

2. **F2 — Média — AC-06: a busca de Plugins deixa destinos invisíveis no Tab.**  
   A renderização filtra as linhas por `plugin_query`: [plugins.rs:300](/tmp/claude-1000/s/722254500643/scratchpad/verificador-r4/material/ox-ui/desktop/plugins.rs:300). Porém, `plugin_controls()` inclui incondicionalmente os oito plugins quando a aba Instalados está aberta em demonstração: [plugins.rs:40](/tmp/claude-1000/s/722254500643/scratchpad/verificador-r4/material/ox-ui/desktop/plugins.rs:40).

   Com uma busca sem resultados, nenhuma linha aparece, mas os IDs 800–807 continuam na ordem de foco. Tab atravessa controles invisíveis, e a ativação pode selecionar um plugin oculto. O teste existente de ordem usa a consulta vazia: [desktop.rs:3940](/tmp/claude-1000/s/722254500643/scratchpad/verificador-r4/material/ox-ui/desktop.rs:3940). O esperado é derivar renderização e foco da mesma lista filtrada.

3. **F3 — Baixa, com descumprimento obrigatório — AC-06: campo ativo fora do Tab no S01 vazio.**  
   “Filtrar recentes” mantém `.on_input(Message::RecentFilter)` mesmo sem histórico: [start.rs:655](/tmp/claude-1000/s/722254500643/scratchpad/verificador-r4/material/ox-ui/desktop/start.rs:655). A ordem de foco só inclui o ID 284 quando existem recentes: [desktop.rs:1167](/tmp/claude-1000/s/722254500643/scratchpad/verificador-r4/material/ox-ui/desktop.rs:1167).

   O campo também está apresentado na captura `real-1600x1000/1600x1000-s01-vazio.png`, no cabeçalho de recentes. É operável pelo mouse e omitido do percurso de teclado. Deve participar do Tab ou ser efetivamente desabilitado nesse estado.

4. **F4 — Média — cobertura do fechamento incompleta.**  
   [contrato.md:63](/tmp/claude-1000/s/722254500643/scratchpad/verificador-r4/contrato.md:63) exige seção 9 preenchida; o esclarecimento Q-3 também exige registro e revisão. O verificador documental testa somente presença de âncoras: [restricoes.py:187](/tmp/claude-1000/s/722254500643/scratchpad/verificador-r4/material/tools/restricoes.py:187). Não há critério que comprove integralmente esse fechamento. Isso impede declarar a tarefa concluída, conforme o contrato do papel.

Os três primeiros achados são de inspeção própria do código. Não foram inferidos de pareceres anteriores.

Os comandos registrados no pacote são:

| ID | Comando registrado | Input/evidência | Exit |
|---|---|---|---|
| C1 | `python3 tools/build_design.py --check` | `logs/build-design.log` | 0 |
| C2 | `cargo fmt --all --check` | `logs/fmt.log` | 0 |
| C3 | `cargo clippy --workspace --all-targets --locked --offline -- -W clippy::all -W clippy::pedantic -W clippy::nursery -W clippy::cargo -D warnings`, com `CLIPPY_CONF_DIR` registrado | `logs/clippy.log` | 0 |
| C4 | `cargo test --workspace --locked --offline` | `logs/test.log` | 0 |
| C5 | `python3 tools/check_contrast.py` | `logs/contrast.log` | 0 |
| C6 | `python3 tools/build_canvas_icons.py --check` | `logs/canvas-icons.log` | 0 |
| C7 | `python3 sdd/tasks/REDESIGN-CANVAS-20261212/verificacao/restricoes.py` | `logs/restricoes.log` | 0 |

Esses comandos foram **examinados nos logs**, não reexecutados.

Executei leituras com `rg`, `sed`, `nl`, `cat`, `wc`, `head` e `tail`, com exit 0, e scripts `python3 -B` exclusivamente em memória. A verificação consolidada terminou com exit 0 e confirmou:

- igualdade exata entre `tokens.json` e a geração de `tokens.rs`;
- igualdade exata entre os símbolos locais do canvas e `canvas_icons.rs`;
- 110 SVGs gerados e duas assinaturas válidos, sem elementos `text`;
- nenhuma ocorrência cromática literal na busca examinada, excluída a arte gerada;
- manifest atual do ox-ui idêntico à base;
- divergência estática entre linhas visíveis e IDs de foco na busca sem resultados.

Uma primeira busca auxiliar terminou com exit 1 por confundir assinaturas `-> Color {` com construção literal de cor. Corrigida a expressão, a busca terminou com exit 0; isso não foi tratado como falha do produto. A inspeção de imagens usou `view_image`, sem exit de shell.

A avaliação individual dos critérios é:

1. **AC-01 — APPROVED.**  
   **Método e inputs:** comparação visual por regiões entre `oraculo/render/{Main,Plugins,CfgGeral,CfgTeclado,CfgModelos,CfgAgentes,CfgPermissoes,CfgVerificacao}.png`, fontes HTML correspondentes e capturas equivalentes em `demo-1600x1000`; adaptações como referência normativa. Comando: inspeção por `view_image`, sem exit de shell.

   **Esperado:** mesmas regiões, ordem, textos, ícones, cores e proporções, ressalvadas as adaptações. **Observado:** correspondência de cabeçalhos, painéis, tabelas, árvore, campos, ações e rodapés. As diferenças de opções reais, atalhos, assinatura, rótulo de demonstração e alterações pendentes estão registradas. Desconsiderei o preenchimento transitório dos gráficos do oráculo, conforme instruído. Não identifiquei defeito visual médio ou superior nessas cenas.

2. **AC-02 — APPROVED.**  
   **Método e inputs:** canvas de Plugins/Tarefas; capturas demonstrativas de Plugins com/sem painel e Tarefas; `chrome.rs` e `dock.rs`. Leituras: exit 0; imagens sem exit de shell.

   **Esperado:** título 38, ferramentas 34, abas 30, trilho 46, status escuro e controles na ordem do canvas. **Observado:** constantes e composição sustentam as dimensões; capturas mostram alinhamento consistente entre as superfícies, dez menus, seletor, branch, pesquisa, agentes, configurações e perfil. Tarefas foi comparada somente quanto ao chrome, conforme o escopo.

3. **AC-03 — REJECTED.**  
   **Método e inputs:** rastreamento das views e estados em `desktop.rs`, `start.rs`, `plugins.rs`, `settings.rs`, `views.rs`, `project_facts.rs` e `project_store.rs`; capturas reais e C4.

   **Esperado:** nenhum valor fictício; origem real ou indisponibilidade com motivo. **Observado:** não encontrei caminho de apresentação do fixture do canvas no modo real. Plugins, provedores, agentes e métricas de integração aparecem vazios/indisponíveis; branch, datas e fixação têm fontes reais. Editor e arquitetura identificam suas referências embutidas como fontes do Ox, sem atribuí-las ao projeto selecionado. Entretanto, **F1** viola o tratamento honesto de informação desconhecida e impede aprovação.

4. **AC-04 — APPROVED.**  
   **Método e inputs:** inspeção da inicialização, histórico, efeitos e rotulagem; capturas demonstrativas; testes pertinentes em C4.

   **Esperado:** ativação somente com `OX_DEMO=1`, identificação visível e histórico intocado. **Observado:** [demo.rs:9](/tmp/claude-1000/s/722254500643/scratchpad/verificador-r4/material/ox-ui/desktop/demo.rs:9) exige igualdade exata com `"1"`; [desktop.rs:618](/tmp/claude-1000/s/722254500643/scratchpad/verificador-r4/material/ox-ui/desktop.rs:618) bloqueia leitura e escrita do histórico em demonstração. As capturas mostram “Demonstração” em S01/S02, bancada e Configurações; o título também recebe o rótulo.

   **Abrir, criar e executar em pasta real:** os caminhos convergem para bloqueios anteriores aos workers: `open_project()` em [desktop.rs:740](/tmp/claude-1000/s/722254500643/scratchpad/verificador-r4/material/ox-ui/desktop.rs:740), `choose_folder()` em 1270 e `launch()` em 1323. A criação usa o mesmo bloqueio de `open_project()`. Não encontrei desvio alcançável que autorize essas operações na demonstração. Não houve medição própria de um arquivo de histórico em execução.

5. **AC-05 — APPROVED.**  
   **Método e inputs:** capturas de S02 e painel; S01/S02/S12/S13 nos temas Escuro e Alto contraste; seis capturas a 1024×768; fontes de layout, adaptações e C5.

   **Esperado:** linguagem visual coerente e conteúdo legível sem sobreposição ou perda de acesso. **Observado:** campos, botões e painéis coerentes; reorganização de Plugins na largura mínima; conteúdo longo de Configurações e S01 em regiões roláveis, com rodapés preservados. Não identifiquei corte irrecuperável ou texto ilegível nas capturas. C5 registra 144 pares de contraste aprovados; isso cobre os pares opacos definidos pelo script, não uma certificação integral do raster ou de acessibilidade.

6. **AC-06 — REJECTED.**  
   **Método e inputs:** confronto entre callbacks de mouse, `controls()`, despacho e renderização; `chrome.rs`, `dock.rs`, `start.rs`, `settings.rs`, `plugins.rs`, `views.rs`, `workbench.rs`; testes e C4.

   **Esperado:** controles acionáveis incluídos no teclado, ordem visual e destinos preservados. **Observado:** **F2 e F3** contradizem o requisito. Os 27 destinos permanecem representados em `Surface::ALL` e alcançáveis pela paleta, com encaminhamento próprio dos painéis: [desktop.rs:1243](/tmp/claude-1000/s/722254500643/scratchpad/verificador-r4/material/ox-ui/desktop.rs:1243).

   **Menus sem ações:** Tab/Shift+Tab são seguros no código: o vetor vazio retorna antes de índices ou módulo em [desktop.rs:1866](/tmp/claude-1000/s/722254500643/scratchpad/verificador-r4/material/ox-ui/desktop.rs:1866). Há proteção equivalente para setas, fechamento por Escape e teste específico aprovado no log. Não encontrei panic nesse caso.

7. **AC-07 — APPROVED.**  
   **Método e inputs:** inspeção de C1–C4, seus comandos, resultados e exits.

   **Esperado:** exit 0 nos checks obrigatórios. **Observado:** todos registram exit 0; o clippy executado inclui os grupos estritos do projeto. O ox-ui registra 101 testes aprovados e um auxiliar ignorado.

   **Limite:** os 11 ensaios nativos estão explicitamente ignorados em [test.log:47](/tmp/claude-1000/s/722254500643/scratchpad/verificador-r4/logs/test.log:47). Portanto, C4 sustenta o check do workspace, mas não comprova que esses ensaios nativos foram executados separadamente. As capturas foram avaliadas como evidência visual própria.

8. **AC-08 — APPROVED.**  
   **Método e inputs:** busca cromática, recomputação dos geradores em memória, análise XML, `tokens.json`, `tokens.rs`, `canvas_icons.rs`, fontes locais do canvas e assinaturas; C1 e C6.

   **Esperado:** cores por tokens ou arte autorizada, monocromáticos tingidos por papel e SVG sem texto. **Observado:** geração exata, nenhuma ocorrência cromática literal encontrada fora das exceções, ícones monocromáticos recebem cor por papel e os 112 SVGs examinados não contêm elementos `text`. Transparência não foi tratada como nova cor cromática.

9. **AC-09 — INCONCLUSIVE.**  
   **Método e inputs:** código de `restricoes.py`, C7, manifests atual/base, hashes, `head.txt`, `SHA256SUMS` e `proveniencia.txt`; leituras e conferência local com exit 0.

   **Esperado:** todas as linhas PASS, exit 0, com restrições e entregáveis sustentados. **Observado:** C7 atende ao oráculo textual: registra integridade da base, 246 alterações autorizadas, sete remoções autorizadas/preexistentes, 5.787 arquivos externos preexistentes preservados, manifests, HEAD, índice, refs, perfis e âncoras. Confirmei diretamente a igualdade do manifest ox-ui e os hashes fornecidos para os manifests.

   A conclusão permanece limitada porque:

   - preservação fora do instantâneo e manifests do workspace dependem de `mtime`; remoções usam o diretório ancestral;
   - mudanças em caminhos autorizados são aceitas pelo escopo, sem comprovar semanticamente que nenhuma edição preexistente dentro deles foi revertida;
   - HEAD/índice comprovam o estado observado, não toda a sequência histórica de ações;
   - refs e perfil `full` dependem dos reflogs e arquivos de resultados consultados;
   - remedição F0/Q08 e publicação são limites declarados pelo próprio script;
   - âncoras documentais comprovam presença de texto, não adequação do conteúdo nem preenchimento da seção 9.

   O pacote não inclui o tar completo da base, o patch e o estado Git necessários para recomputar integralmente C7. Além disso, a observação documental dependente foi interrompida pelo limite de entrada descrito abaixo.

Todos os REQ-01…REQ-09 possuem mapeamento nominal para ACs. A lacuna identificada é o fechamento obrigatório das etapas e da seção 9. Também falta evidência de execução explícita dos ensaios nativos ignorados; capturas estáticas não comprovam todas as transições de foco, erro e persistência. A RQ-03 está truncada em `regras.md:8`, impedindo avaliar qualquer obrigação além do trecho fornecido.

Houve contato incidental com conteúdo excluído pelo contrato em `material/docs/ide-shell.md`. Esse conteúdo não foi usado para aceite nem reproduzido aqui. Conforme [papel-verificador.md:26](/tmp/claude-1000/s/722254500643/scratchpad/verificador-r4/papel-verificador.md:26), a observação documental dependente exige nova rodada com o material recortado.