**Parecer: a rodada não pode ser aceita. AC-06 está REJECTED por divergência entre os controles operáveis pelo mouse e pelo teclado durante a abertura de projeto. Os demais oito ACs estão APPROVED, com os limites de evidência descritos abaixo.**

Examinei somente o pacote fornecido, sem rede, compilação ou alteração de arquivos. Inspecionei as 39 capturas: 11 de demonstração, 22 reais em 1600×1000 e seis reais em 1024×768.

**Matriz pedido → critério → observação**

| Parte do pedido / requisito | Critério | Observação independente |
|---|---|---|
| Reproduzir o canvas e comparar antes de concluir; REQ-02 | AC-01 | S01, S12 e as seis páginas de S13 comparadas com os respectivos renders e fontes. Sem divergência visual média ou superior identificada, consideradas as adaptações registradas. |
| Chrome: título, dez menus, projeto, branch, pesquisa, agentes, perfil, ferramentas, trilho, abas e status; REQ-01 | AC-02 | Composição e dimensões declaradas presentes no código compartilhado e nas capturas de Plugins e Tarefas. |
| Dados reais ou indisponibilidade fundamentada; REQ-03 | AC-03 | Fixture condicionado à demonstração; recentes, datas, fixação, branch e linguagens têm caminhos de leitura identificáveis. Integrações ausentes mostram motivos. |
| Demonstração explícita, separada e rotulada; REQ-04 | AC-04 | Ativação exige exatamente `OX_DEMO=1`; histórico bloqueado; rótulos presentes nas três composições de janela. |
| S02, painel de ferramentas, três temas e largura mínima; REQ-05 | AC-05 | Capturas legíveis; reorganização de S12 e rolagem preservam conteúdo na largura mínima. |
| Controles pelo teclado e preservação dos destinos; REQ-06 | AC-06 | Destinos preservados, mas “Plugins” permanece ativável pelo teclado em S01 enquanto sua ação de mouse está desabilitada. |
| Geração, formatação, lint e testes; REQ-07 | AC-07 | Logs terminam em exit 0. Ensaios nativos ignorados são distinguidos dos testes executados. |
| Cores exclusivamente de tokens ou arte autorizada; REQ-08 | AC-08 | Igualdade dos arquivos gerados confirmada em memória; nenhuma cor literal executável encontrada fora das exceções; 112 SVGs examinados sem elementos de texto. |
| Sem dependências/features novas, preservar base e alterações preexistentes; REQ-09 | AC-09 | Manifest do ox-ui idêntico à base. Script e log sustentam o aceite pelo método contratado, sujeito aos limites abaixo. |
| Escopo autorizado; sem full, remedição, stage, commit, push ou publicação | AC-09 | Todas as linhas do verificador são PASS; algumas proibições têm apenas observabilidade local limitada, explicitamente declarada. |
| Código, tokens, ensaio e documentação entregues | AC-08 e AC-09 | Fontes, gerados, ensaio e âncoras documentais presentes. |
| Concluir somente com todos os ACs aprovados | Regra de conclusão | Não satisfeita: AC-06 rejeitado. |

Não identifiquei requisito do pedido sem associação a critério. Isso não torna todos os oráculos igualmente fortes: AC-09 tem limites relevantes de cobertura.

**Comandos, exits e natureza da evidência**

Os comandos abaixo foram **lidos nos logs fornecidos**, não reexecutados:

| ID | Comando registrado | Log | Exit |
|---|---|---|---|
| C1 | `python3 tools/build_design.py --check` | `logs/build-design.log` | 0 |
| C2 | `cargo fmt --all --check` | `logs/fmt.log` | 0 |
| C3 | `env CLIPPY_CONF_DIR=~/Projetos/ox/scripts/config/native/clippy cargo clippy --workspace --all-targets --locked --offline -- -W clippy::all -W clippy::pedantic -W clippy::nursery -W clippy::cargo -D warnings` | `logs/clippy.log` | 0 |
| C4 | `cargo test --workspace --locked --offline` | `logs/test.log` | 0 |
| C5 | `python3 tools/build_canvas_icons.py --check` | `logs/canvas-icons.log` | 0 |
| C6 | `python3 tools/check_contrast.py` | `logs/contrast.log` | 0 |
| C7 | `python3 sdd/tasks/REDESIGN-CANVAS-20261212/verificacao/restricoes.py` | `logs/restricoes.log` | 0 |
| C8 | `python3 sdd/tools/validate.py --root . --task REDESIGN-CANVAS-20261212 --matrix` | `logs/sdd-matrix.log` | 0 |

Na observação própria, executei leituras com `rg`, `nl -ba` e `sed`; os comandos compostos retornaram 0. Executei dois scripts `python3 -B - <<'PY'`, ambos com exit 0, que:

- carregaram as funções dos geradores e compararam seus resultados em memória com os arquivos entregues;
- analisaram XML dos ícones e assinaturas;
- buscaram cores literais executáveis fora das exceções;
- conferiram hashes disponíveis, dimensões PNG e os 144 resultados de contraste.

As imagens foram abertas com `view_image`, com sucesso; essa ferramenta não fornece exit de processo.

**Avaliação por AC**

**AC-01 — APPROVED**

- **Método e inputs:** comparação visual própria entre `capturas/demo-1600x1000/` e `oraculo/render/{Main,Plugins,CfgGeral,CfgTeclado,CfgModelos,CfgAgentes,CfgPermissoes,CfgVerificacao}.png`; fontes correspondentes em `oraculo/canvas/`; adaptações como lista de exceções admitidas.
- **Comandos/exits:** leitura de imagens, sem exit aplicável; inspeções textuais retornaram 0.
- **Esperado:** mesmas regiões, ordem, textos, ícones, cores e proporções, excetuadas adaptações registradas.
- **Observado:** S01 conserva cabeçalho, faixa de boas-vindas, grade agrupada, inspetor e cartões. S12 conserva lista, detalhe e coluna lateral. As seis páginas de S13 conservam árvore, cabeçalho, seções, tabelas e rodapé. As diferenças substanciais encontradas — opções realmente implementadas, atalhos reais, marcação de demonstração e ausência de alterações pendentes simuladas — estão registradas.
- **Limite:** os gráficos do oráculo estão em animação. Comparei molduras, eixos, posições e valores declarados, sem tratar as barras parciais do render como estado final esperado.

**AC-02 — APPROVED**

- **Método e inputs:** capturas de S12 com/sem dock e Tarefas, em ambos os modos; `desktop/chrome.rs`, `desktop/dock.rs` e composição compartilhada em `desktop/views.rs`.
- **Comandos/exits:** inspeção textual 0; imagens abertas com sucesso.
- **Esperado:** título 38, ferramentas 34, abas 30, trilho 46, status escuro e ordem do canvas.
- **Observado:** constantes em `material/ox-ui/desktop/chrome.rs:18` e faixa de abas em `material/ox-ui/desktop/dock.rs:93` sustentam as dimensões. Menus, seletor, pesquisa, indicadores e destinos seguem a composição de referência. A estrutura é compartilhada pelas superfícies da bancada.
- **Limite:** a demonstração acrescenta rótulos e usa a adaptação registrada para o segundo documento. O conteúdo de Tarefas não foi julgado contra o artboard, conforme o escopo.

**AC-03 — APPROVED**

- **Método e inputs:** inspeção das views, defaults, chrome, configurações, scanner e histórico; capturas reais; testes e resultados C4.
- **Comandos/exits:** inspeções 0; C4 registrado com exit 0.
- **Esperado:** nenhum dado fictício em uso normal; desconhecido identificado como indisponível; dados de projeto derivados de leitura/histórico.
- **Observado:** agentes, provedores, plugins, sessões e métricas sem integração aparecem vazios ou indisponíveis com explicação. O diff fictício está protegido por `self.demo` em `material/ox-ui/desktop/views.rs:880`. Os arquivos do editor são fontes reais embutidas, explicitamente identificadas como distintas do projeto selecionado (`views.rs:744`).
- **Leitura parcial:** falhas de `read_dir`, entradas, tipo e metadados marcam `partial`; tamanho ilegível não vira contribuição de zero bytes. Nomes não UTF-8 também marcam parcial: `material/ox-ui/desktop/project_facts.rs:157`, `:171`, `:176`, `:182` e `:203`.
- **Distinção necessária:** nem toda exclusão marca parcial. Diretórios ocultos/build, links, extensões não reconhecidas e participações de zero bytes seguem o recorte documentado da leitura. Não são equivalentes a erros silenciosamente convertidos em zero.
- **Limites:** o teste de nome não UTF-8 permite retorno antecipado se o sistema de arquivos rejeitar sua criação (`project_facts.rs:453`); o log “ok” isolado não comprova que esse ramo foi exercitado. A implementação do tratamento, entretanto, está presente.

**AC-04 — APPROVED**

- **Método e inputs:** gate de inicialização, bloqueios de efeitos, composição dos rótulos, capturas demo e testes registrados em C4.
- **Comandos/exits:** inspeções 0; C4 registrado com exit 0.
- **Esperado:** demonstração somente com `OX_DEMO=1`, rotulada e sem alterar recentes.
- **Observado:** `material/ox-ui/desktop/demo.rs:10` exige igualdade exata com `"1"`; `desktop.rs:618` usa esse resultado na inicialização. `desktop.rs:631` retorna antes de qualquer leitura ou escrita de histórico em demonstração.
- **Pastas reais:** abrir/criar são bloqueados antes do worker em `desktop.rs:756`; seletor em `:1288`; executar/verificar/atualizar em `:1338`. Os caminhos de seleção manual e abertura convergem nesses bloqueios.
- **Rótulos:** S01/S02 mostram o marcador no rodapé (`desktop/start.rs:396`); a bancada no status (`desktop/chrome.rs:1190`); configurações no cabeçalho (`desktop/settings.rs:305`). O título da janela também recebe o rótulo.
- **Limite:** os testes de histórico verificam que a operação nem é agendada; não fornecem comparação externa de um arquivo de recentes antes/depois. O retorno antecipado no código sustenta a ausência de I/O.

**AC-05 — APPROVED**

- **Método e inputs:** todas as capturas de S02 e dock; S01/S02/S12/S13 nos temas Escuro e Alto contraste; seis capturas em 1024×768; DESIGN, adaptações e C6.
- **Comandos/exits:** imagens abertas com sucesso; C6 registrado com exit 0; conferência própria dos resultados, exit 0.
- **Esperado:** linguagem visual consistente, sem sobreposição, corte impeditivo ou ilegibilidade.
- **Observado:** campos, botões, cabeçalhos, seleção e painéis mantêm a linguagem do canvas. Em 1024 px, S12 reorganiza a coluna lateral abaixo do detalhe. S01 e configurações oferecem rolagem quando necessária. Não identifiquei perda impeditiva de conteúdo nas capturas.
- **Limite:** os 144 pares de contraste aprovados verificam combinações opacas de tokens; não constituem teste completo de rasterização ou acessibilidade. Os temas alternativos mostram S13 Geral, sem capturas de todas as seis páginas nesses temas.

**AC-06 — REJECTED**

- **Método e inputs:** comparação entre `controls()`, construção dos widgets, despacho de ativação, menus, filtros e navegação; testes correspondentes de C4.
- **Comandos/exits:** inspeções 0; C4 registrado com exit 0. Não houve reprodução nativa nesta observação.
- **Esperado:** ordem de foco formada exatamente pelos controles visíveis e operáveis, com ações equivalentes entre mouse e teclado; destinos preservados.
- **Observado favorável:** busca de Plugins integra o foco; linhas filtradas usam a mesma seleção para renderização e traversal (`desktop/plugins.rs:36`). Os filtros de recentes/linguagem compartilham predicados entre view e foco, inclusive sem histórico, com filtro residual e durante operação de histórico (`desktop.rs:584`; `desktop/start.rs:679` e `:724`). “Mais ações” também respeita disponibilidade.
- **Menus sem ações:** `desktop.rs:1883` protege Tab/Shift+Tab contra lista vazia; o teste correspondente consta como aprovado.
- **Destinos:** a paleta enumera `Surface::ALL`; menus, trilho e explorador preservam os destinos. Há teste específico em `desktop.rs:3220`.
- **Falha:** o controle “Plugins” de S01 não usa o mesmo predicado para mouse e teclado. O achado abaixo impede aprovação.

**AC-07 — APPROVED**

- **Método e inputs:** leitura dos logs C1–C4 e exame crítico dos testes entregues.
- **Comandos/exits:** todos registrados com exit 0; clippy inclui os grupos estritos e `-D warnings`.
- **Esperado:** geração, fmt, clippy e testes aprovados.
- **Observado:** não há falha registrada nesses checks. A suíte de ox-ui informa **104 aprovados, zero falhas e um ignorado** em `logs/test.log:290`.
- **Limite:** os **11 testes nativos de desktop foram ignorados**, conforme `logs/test.log:45`. Portanto, o sucesso de `cargo test` não comprova execução da jornada gráfica, das capturas ou de todos os estados de teclado. As capturas foram examinadas como evidência separada.

**AC-08 — APPROVED**

- **Método e inputs:** busca em todos os fontes fornecidos, geradores, `tokens.json`, `tokens.rs`, fontes do canvas, ícones gerados e duas assinaturas.
- **Comandos/exits:** C1/C5 registrados com exit 0; comparação própria em memória e análise XML, exit 0.
- **Esperado:** cores de interface originadas em tokens; marcas multicoloridas provenientes da arte; SVG sem texto.
- **Observado:** `tokens.rs` coincide integralmente com a saída do gerador. `canvas_icons.rs` coincide integralmente com a geração dos **110 símbolos** arquivados. Os **112 SVGs**, contando as assinaturas, não contêm elementos `text`, `tspan` ou `foreignObject`.
- **Cores:** nenhuma ocorrência executável de construção RGB/hexadecimal examinada fora das exceções. As ocorrências hexadecimais em comentários não introduzem cores. `desktop/kit.rs:48` aplica tinta aos monocromáticos; `:57` mantém as cores da arte multicolorida.
- **Limite:** a verificação confirma a derivação das fontes entregues, sem autenticar externamente a versão do artifact.

**AC-09 — APPROVED pelo método e pelos limites contratados**

- **Método e inputs:** código de `restricoes.py`, C7/C8, manifests, dados da base, proveniência e documentos entregues.
- **Comandos/exits:** C7/C8 registrados com exit 0; conferências próprias de conteúdo/hashes disponíveis, exit 0.
- **Esperado:** todas as verificações PASS e exit 0.
- **Observado:** C7 registra integridade da base, 350 diferenças autorizadas, sete remoções autorizadas/preexistentes, manifest do ox-ui idêntico, manifests antigos, HEAD preservado, índice vazio, ausência de atualização remota, ausência de perfil full detectado e âncoras documentais. Conferi diretamente a igualdade do manifest do ox-ui e os hashes atuais informados na proveniência.
- **Limites do próprio verificador:** fora do snapshot, preservação depende de `mtime`, inclusive do diretório-pai para remoções ([restricoes.py](/tmp/claude-1000/s/722254500643/scratchpad/verificador-r6/material/tools/restricoes.py:85)). Remedição F0/Q08 e publicação não têm rastro local próprio (`:8`). HEAD, índice e reflogs descrevem estados/rastros observáveis, sem provar ausência absoluta de ações transitórias.
- **Limites adicionais:** o pacote não contém `base-working-tree.tar.gz` nem `diff-head.patch`; seus hashes são sustentados pelo log, sem reprodução independente aqui. A checagem documental procura âncoras, e a matriz valida coerência declarada, não comportamento. A aprovação deste AC não amplia essas garantias.

**Achado impeditivo**

**F-01 — Média — S01 mantém ação de teclado para “Plugins” durante abertura de projeto.**

A view desabilita a ação de mouse quando `busy` ou `closing` em [start.rs:271](/tmp/claude-1000/s/722254500643/scratchpad/verificador-r6/material/ox-ui/desktop/start.rs:271). Entretanto, a ordem de S01 inclui incondicionalmente `(275, Navigate(Tools))` em [desktop.rs:1125](/tmp/claude-1000/s/722254500643/scratchpad/verificador-r6/material/ox-ui/desktop.rs:1125).

Ao iniciar uma abertura, `open_project()` coloca `busy = true` (`desktop.rs:765`). Enquanto a abertura está pendente, Tab ainda pode alcançar 275 e a ativação executa sua mensagem (`desktop.rs:1948`). A navegação sinaliza cancelamento da solicitação pendente (`desktop.rs:1436`).

**Impacto:** o teclado consegue navegar e interferir na abertura por um controle cuja ação de mouse está desabilitada. Há recuperação disponível, mas a equivalência de operação e a composição exata do foco exigidas por AC-06 falham.

**Esperado:** aplicar o mesmo predicado de disponibilidade à construção do botão e à inclusão na ordem de foco. O teste existente de estado ocupado verifica a exclusão de 273, mas não de 275 (`desktop.rs:2661`).

**Cobertura e lacunas**

A revisão cobriu os nove ACs, as 39 capturas, os oito renders principais e o chrome de Tarefas, além dos caminhos de dados, demonstração, foco, cores e restrições relevantes.

Para encerrar AC-06, falta corrigir a divergência identificada e verificar S01 durante uma abertura pendente, incluindo Tab, Shift+Tab e ativação de “Plugins”. Não há no pacote log de execução nativa que cubra esse estado.

Permanecem fora da comprovação independente: execução integral dos ensaios gráficos, vínculo por hash entre binário/capturas/fontes, reconstrução completa da comparação com a base e proibições sem observabilidade local. Essas lacunas não foram convertidas em afirmações de execução ou ausência de efeitos.