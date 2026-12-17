**Parecer: REJECTED.** AC-03 e AC-06 têm achados de severidade **Média** que impedem o encerramento. Os outros sete ACs estão APPROVED, com os limites de evidência descritos abaixo.

Trabalhei exclusivamente no diretório fornecido, sem rede, edição ou compilação. Inspecionei as 39 capturas nativas, os renders pertinentes, fontes, documentos e logs. Os achados abaixo resultam da inspeção do código; não foram reproduzidos executando a aplicação.

**Achados que impedem o aceite**

1. **Média — AC-03: nomes não UTF-8 podem produzir uma contagem zero indevida.**

   Em Unix, uma pasta com caminho UTF-8 pode conter um arquivo cujo nome tenha bytes não UTF-8, por exemplo `b'\xff.rs'`. O scanner descarta essa entrada em [project_facts.rs:181](/tmp/claude-1000/s/722254500643/scratchpad/verificador-r5/material/ox-ui/desktop/project_facts.rs:181), antes de incrementar `files`, sem marcar `partial`.

   Se esse for o único arquivo, o resultado pode ser `files=0`, linguagens vazias e `partial=false`. A interface apresenta a contagem sem ressalva em [start.rs:1585](/tmp/claude-1000/s/722254500643/scratchpad/verificador-r5/material/ox-ui/desktop/start.rs:1585).

   **Observado:** uma entrada descartada silenciosamente pode virar “Arquivos 0” com aparência de leitura completa.  
   **Esperado:** contar o arquivo conhecido ou declarar a limitação da leitura, preservando a distinção entre ausência e informação incompleta — AC-03/POL-04/POL-09.

2. **Média — AC-06: o filtro de linguagem pode continuar clicável fora da ordem de Tab.**

   Sequência alcançável no modo real: selecionar uma linguagem em S01 e remover o último projeto recente. `HistoryDone` substitui os recentes, mas preserva `language_filter`: [desktop.rs:1771](/tmp/claude-1000/s/722254500643/scratchpad/verificador-r5/material/ox-ui/desktop.rs:1771).

   Com a lista vazia, `entry_controls()` exclui o filtro porque sua inclusão depende de `!self.recent.is_empty()`: [desktop.rs:1167](/tmp/claude-1000/s/722254500643/scratchpad/verificador-r5/material/ox-ui/desktop.rs:1167). Entretanto, o botão continua ativo porque a renderização também aceita `self.language_filter.is_some()`: [start.rs:712](/tmp/claude-1000/s/722254500643/scratchpad/verificador-r5/material/ox-ui/desktop/start.rs:712).

   **Observado:** o mouse consegue limpar o filtro residual; Tab/Shift+Tab não alcançam esse controle. A mesma divergência de disponibilidade ocorre durante operações de histórico, quando `project_available()` é falso e o seletor continua ativo.  
   **Esperado:** renderização e travessia devem usar condições equivalentes para todos os controles operáveis.

A matriz pedido → critério → observação é:

| Parte do pedido / especificação | Critério | Observação |
|---|---|---|
| Refatorar e analisar até corresponder ao canvas; S01, S12 e seis páginas de S13 — REQ-02 | AC-01 | Comparação visual própria sustenta a correspondência, consideradas as adaptações registradas. |
| Chrome: dimensões, dez menus, projeto, pesquisa, agentes, ferramentas, trilho, abas e status — REQ-01 | AC-02 | Composição, ordem e dimensões declaradas correspondem ao canvas nas superfícies examinadas. |
| Somente informação real ou indisponível com motivo — REQ-03 | AC-03 | Fixture condicionado corretamente, mas existe a contagem indevida do achado 1. |
| Demonstração explícita, separada, rotulada e sem histórico — REQ-04 | AC-04 | Predicado exato `OX_DEMO=1`, rótulos e bloqueios de efeitos sustentados pelo código. |
| S02, painel de ferramentas, três temas e largura mínima — REQ-05 | AC-05 | Capturas legíveis; composição responsiva e rolagem previstas no código. |
| Teclado e preservação dos destinos — REQ-06 | AC-06 | Destinos preservados; equivalência entre mouse e foco falha no achado 2. |
| Geração, formatação, lint e testes — REQ-07 | AC-07 | Comandos exigidos registrados com exit 0. |
| Cores por tokens/arte gerada; SVG sem texto — REQ-08 | AC-08 | Conferência independente reproduziu tokens e 110 ícones; busca sem cores literais proibidas. |
| Dependências/features, preservação da base, escopo, ações proibidas e documentos — REQ-09 | AC-09 | Script e saída atendem ao método contratado, respeitados seus limites probatórios. |

Não identifiquei requisito funcional do pedido sem critério. A exigência de análise/refação está coberta pelos critérios visuais e pela regra de conclusão. O fechamento administrativo da seção 9 não é verificável neste recorte.

**Comandos e exits das evidências fornecidas**

Estes comandos constam dos logs; não os reexecutei:

| Evidência | Comando registrado | Exit |
|---|---|---:|
| `logs/build-design.log` | `python3 tools/build_design.py --check` | 0 |
| `logs/fmt.log` | `cargo fmt --all --check` | 0 |
| `logs/clippy.log` | `env CLIPPY_CONF_DIR=/home/rodrigo/Projetos/ox/scripts/config/native/clippy cargo clippy --workspace --all-targets --locked --offline -- -W clippy::all -W clippy::pedantic -W clippy::nursery -W clippy::cargo -D warnings` | 0 |
| `logs/test.log` | `cargo test --workspace --locked --offline` | 0 |
| `logs/canvas-icons.log` | `python3 tools/build_canvas_icons.py --check` | 0 |
| `logs/contrast.log` | `python3 tools/check_contrast.py` | 0 |
| `logs/restricoes.log` | `python3 sdd/tasks/REDESIGN-CANVAS-20261212/verificacao/restricoes.py` | 0 |
| `logs/sdd-matrix.log` | `python3 sdd/tools/validate.py --root . --task REDESIGN-CANVAS-20261212 --matrix` | 0 |

Minha inspeção utilizou `rg`, `nl -ba`, `sed -n` e scripts somente de leitura via `python3 -B -`, com exit 0 nas conferências citadas. A abertura das imagens por `view_image` teve sucesso; essa ferramenta não fornece exit de processo.

**AC-01 — APPROVED.** Método: comparação visual própria, região por região, entre capturas demo a 1600×1000 e os renders, conferida contra fontes e adaptações. Inputs: `capturas/demo-1600x1000/`, `oraculo/render/{Main,Plugins,Cfg*}.png`, fontes correspondentes em `oraculo/canvas/` e `adaptacoes-e-capturas.md`. Comando/exit: inspeção visual, sem comando de aplicação; abertura das imagens concluída.

Esperado: mesmas regiões, ordem, textos, ícones, cores e proporções, consideradas as adaptações. Observado: S01 mantém grade, agrupamentos e inspetor; S12 mantém os três painéis; S13 mantém árvore, cabeçalho, seções e rodapé nas seis páginas. As diferenças substanciais encontradas correspondem às adaptações registradas, como atalhos reais, opções disponíveis e ausência de alterações fictícias pendentes. Os gráficos foram avaliados considerando a animação incompleta dos renders. Não identifiquei desvio visual de severidade Média ou superior.

**AC-02 — APPROVED.** Método: inspeção das capturas de S12 com/sem painel e de Tarefas, mais conferência do código. Inputs: capturas demo e reais dessas cenas, `Plugins.dc.html`, `Tarefas.dc.html`, `chrome.rs`, `dock.rs` e composição de `views.rs`. Comandos/exits: leitura dos fontes, exit 0; imagens abertas com sucesso.

Esperado: alturas 38/34/30, trilho 46, status escuro e controles na ordem do canvas. Observado: constantes e composição correspondem; dez menus na ordem prevista, trilho com Configurações ao pé e painel inferior sem substituir o documento. Bordas e adaptações estreitas estão registradas.

**AC-03 — REJECTED.** Método: inspeção dos caminhos de renderização e obtenção de dados, capturas reais e exame crítico dos testes registrados. Inputs: `desktop.rs`, `start.rs`, `plugins.rs`, `settings.rs`, `views.rs`, `project_facts.rs`, `project_store.rs`, `shell.rs`, `workbench.rs`, capturas reais e `logs/test.log`. Comandos/exits: inspeção, exit 0; teste do workspace registrado com exit 0.

Esperado: informação real ou ausência/indisponibilidade explícita, sem valores fictícios. Observado: não encontrei exposição dos registros do fixture do canvas pelos caminhos normais sem demonstração; plugins, provedores, métricas e sessões mostram indisponibilidade. Editor/Foco identificam a origem dos fontes embutidos do próprio Ox.

Erros de `read_dir`, leitura de entradas, `file_type` e metadados marcam leitura parcial; erro de tamanho não é convertido diretamente em zero. Contudo, o descarte de nomes não UTF-8 constitui uma exceção silenciosa e permite o zero indevido descrito no achado 1. Os testes verdes não cobrem esse caso.

**AC-04 — APPROVED.** Método: rastreamento da inicialização, histórico, ações de projeto/execução e rótulos, apoiado pelos testes registrados. Inputs: `demo.rs`, `desktop.rs`, `start.rs`, `chrome.rs`, `settings.rs`, capturas demo e `logs/test.log`. Comandos/exits: inspeção, exit 0; teste do workspace registrado com exit 0.

Esperado: fixture somente com `OX_DEMO=1`, “Demonstração” visível e histórico intocado. Observado: `requested()` compara exatamente com `"1"`; o estado padrão é falso; `history()` retorna antes de iniciar I/O em demonstração. S01/S02, bancada e Configurações mostram o rótulo; o título da janela também o recebe.

`open_project()`, `choose_folder()` e `launch()` bloqueiam, respectivamente, abertura/criação, seletor e execução reais nesse modo. Arrastar uma pasta converge para o caminho de abertura bloqueado. Não identifiquei caminho habilitado que contorne esses bloqueios. Não há comparação física antes/depois do histórico nesta observação; a evidência é o fluxo do código e os testes fornecidos.

**AC-05 — APPROVED.** Método: revisão visual das cenas Claro/Escuro/Alto contraste e das seis capturas a 1024×768, com inspeção do layout e do verificador de contraste. Inputs: capturas reais, S02 demo, `DESIGN.md`, `start.rs`, `plugins.rs`, `settings.rs`, `dock.rs`, tokens e `logs/contrast.log`. Comandos/exits: inspeção, exit 0; `check_contrast.py`, exit registrado 0.

Esperado: linguagem do canvas, legibilidade e ausência de cortes/sobreposições indevidos. Observado: campos, ações e cabeçalhos são coerentes; S12 estreita reposiciona Host/Sugeridos; páginas longas de S13 têm rolagem com rodapé preservado. Não identifiquei defeito visual Médio ou superior nas capturas. O log contém **144 pares de contraste, zero falhas**; isso cobre os pares selecionados pelo script, sem constituir certificação de acessibilidade.

**AC-06 — REJECTED.** Método: comparação entre controles renderizados, `controls()`, condições de disponibilidade, ativação e alcance; exame dos testes registrados. Inputs: `desktop.rs`, `start.rs`, `plugins.rs`, `settings.rs`, `chrome.rs`, `dock.rs`, `views.rs`, `workbench.rs` e `logs/test.log`. Comandos/exits: inspeção, exit 0; teste do workspace registrado com exit 0.

Esperado: todo controle operável pelo mouse participa da travessia correspondente e todos os destinos permanecem alcançáveis. Observado: trilho, explorador, menus e paleta preservam o alcance dos destinos. A busca de Plugins compartilha `visible_plugins()` com a ordem de foco, excluindo linhas filtradas. O campo textual de S01 sem histórico fica desabilitado e fora da travessia.

Tab/Shift+Tab em menus sem ações é seguro: há retorno antecipado quando `controls()` está vazio, antes da aritmética de índices; o teste específico consta como aprovado no log. Entretanto, o seletor de linguagem residual continua operável fora de Tab, conforme o achado 2. Assim, a equivalência exigida não vale para todos os estados alcançáveis.

**AC-07 — APPROVED.** Método: inspeção dos comandos e resultados brutos. Inputs: logs de geração, fmt, clippy e testes; fontes dos testes pertinentes. Comandos/exits: os quatro exigidos estão na tabela acima, todos com exit 0. O clippy registrado inclui os grupos estritos do projeto.

Esperado e observado: geração consistente, formatação aceita, lint sem erro e suíte concluída com sucesso. O módulo `ox-ui` registra **102 testes aprovados** e um helper ignorado, executado por testes pais. Os **11 ensaios gráficos de desktop estão ignorados** nessa execução do workspace: seu sucesso nativo não pode ser inferido desse exit. As capturas fornecem evidência visual separada.

**AC-08 — APPROVED.** Método: busca de literais, reprodução em memória das funções dos geradores com entradas exclusivamente locais e análise XML dos SVGs. Inputs: `tokens.json`, `tokens.rs`, `desktop.rs`, `desktop/*.rs`, geradores, fontes do canvas, assinaturas e logs de geração. Comandos/exits: conferência própria via `python3 -B -`, exit 0; ambos os geradores têm exit registrado 0.

Esperado: cores por tokens ou arte permitida, monocromáticos tingidos por papel e SVG sem texto. Observado:

- Tokens reproduzidos sem divergência.
- **110 ícones** reproduzidos exatamente a partir das fontes locais do canvas.
- Nenhum literal proibido encontrado fora das exceções.
- Ícones monocromáticos recebem a cor por estilo em `kit::icon()`.
- SVGs gerados e as duas assinaturas não contêm nós `text`, `tspan` ou `foreignObject`.

**AC-09 — APPROVED, no alcance do método contratado.** Método: revisão do script e de sua saída, comparação local dos manifests, hashes disponíveis e conteúdo documental. Inputs: `restricoes.py`, `logs/restricoes.log`, `material/manifests/`, documentos entregues e `logs/sdd-matrix.log`. Comandos/exits: script registrado com exit 0; matriz registrada com exit 0; conferências locais via Python com exit 0.

Esperado: todas as verificações PASS e exit 0. Observado: a saída registra integridade da base, escopo/remoções, manifest do ox-ui idêntico, manifests do workspace sem alteração, HEAD preservado, índice vazio, ausência de atualização de refs remotas e nenhuma execução registrada do perfil completo. As âncoras documentais existem e o conteúdo pertinente foi atualizado. Confirmei independentemente a igualdade do manifest do ox-ui com sua cópia-base e os hashes atuais declarados na proveniência.

Os limites permanecem relevantes:

- Preservação fora do instantâneo e manifests do workspace usa **mtime**, conforme declarado no código.
- HEAD, índice e reflogs sustentam o estado/rastro observado; não reconstituem toda ação histórica possível.
- A busca de execução completa cobre os registros encontrados pelo script.
- Publicação não é observável localmente; remedição F0/Q08 tem a cobertura limitada declarada.
- O arquivo-base compactado e `diff-head.patch` não estão neste pacote: sua integridade e a comparação global dependem do log fornecido.
- A matriz valida estrutura e coerência declarada; sua própria saída esclarece que não prova comportamento.

A cobertura visual abrange as 39 capturas fornecidas, incluindo as oito telas demo comparáveis, temas e largura mínima. Permanecem sem evidência executada específica os dois casos dos achados, a falha de metadados sob condições reais e uma jornada nativa exaustiva comparando todos os controles clicáveis com Tab em estados transitórios. Essas lacunas não anulam as rejeições demonstradas pelo fluxo do código, nem permitem tratar a suíte verde como prova universal.