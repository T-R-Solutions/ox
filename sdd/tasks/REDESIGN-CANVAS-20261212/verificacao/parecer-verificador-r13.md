**Parecer: aceite impedido por AC-09.** AC-01…AC-08 estão APPROVED no alcance das evidências fornecidas; AC-09 está REJECTED por uma falha reproduzível na detecção de reversões parciais. Não constatei, com essa reprodução, uma reversão adicional nos fontes atuais.

Trabalhei somente neste diretório, sem rede, compilação ou alterações. Inspecionei as 39 capturas nativas, os nove renders pertinentes, código, logs e os três instantâneos dos 19 arquivos preexistentes.

**Matriz pedido → critério → observação**

| Parte do pedido / requisito | Critério | Observação |
|---|---|---|
| Refazer S01, Plugins e seis páginas de Configurações conforme canvas; analisar novamente | REQ-02 → AC-01 | Comparação visual própria: composição, textos, ícones e proporções coerentes, consideradas as adaptações registradas. |
| Chrome: título, dez menus, ferramentas, trilho, abas e status | REQ-01 → AC-02 | Dimensões e ordem sustentadas pelo código e pelas capturas de Plugins e Tarefas. |
| Sem demonstração, somente informação real ou indisponibilidade justificada | REQ-03 → AC-03 | Fixtures condicionados; recentes e fatos vêm do histórico/leitura; integrações ausentes mostram motivo. |
| Demonstração explícita, separada, sem histórico | REQ-04 → AC-04 | `OX_DEMO=1` exato; rótulos nas três composições de janela; bloqueios antes de abrir, criar ou executar. |
| S02, painel de ferramentas, três temas e largura mínima | REQ-05 → AC-05 | Capturas legíveis; conteúdo extenso usa rolagem; nenhuma sobreposição relevante observada. |
| Teclado e alcance de destinos | REQ-06 → AC-06 | Predicados dos controles de S01/S02 correspondem aos da renderização; filtros, menus e paleta examinados. |
| Geração, formatação, lint e testes | REQ-07 → AC-07 | Logs registram exit 0; testes gráficos ignorados estão discriminados abaixo. |
| Cores em tokens; arte do canvas; SVG sem texto | REQ-08 → AC-08 | Geração reproduzida em memória; 110 símbolos coincidem; nenhum nó SVG de texto. Misturas de cores usam exclusivamente papéis dos tokens. |
| Dependências, preservação da base, ações vedadas e documentação | REQ-09 → AC-09 | Manifest e âncoras conferem; contagens de preservação reproduzidas. Classificador tem falso negativo demonstrado. |

Não identifiquei requisito funcional ou visual sem associação a AC. Há, porém, uma insuficiência no oráculo de preservação de AC-09.

**Comandos e exits**

Os comandos abaixo são os **registrados nos logs**, não reexecutados por mim:

| Log | Comando registrado | Exit |
|---|---|---:|
| `build-design.log` | `python3 tools/build_design.py --check` | 0 |
| `fmt.log` | `cargo fmt --all --check` | 0 |
| `clippy.log` | `cargo clippy --workspace --all-targets --locked --offline -- -W clippy::all -W clippy::pedantic -W clippy::nursery -W clippy::cargo -D warnings`, com `CLIPPY_CONF_DIR` registrado | 0 |
| `test.log` | `cargo test --workspace --locked --offline` | 0 |
| `contrast.log` | `python3 tools/check_contrast.py` | 0 |
| `canvas-icons.log` | `python3 tools/build_canvas_icons.py --check` | 0 |
| `restricoes.log` | `python3 sdd/tasks/REDESIGN-CANVAS-20261212/verificacao/restricoes.py` | 0 |
| `sdd-matrix.log` | `python3 sdd/tools/validate.py --root . --task REDESIGN-CANVAS-20261212 --matrix` | 0 |

Minhas observações usaram `rg`, `nl`, `sed`, `cat` e scripts `python3 -B` em memória. As inspeções e scripts concluíram com exit 0. A visualização das imagens não fornece exit de processo. Não executei `restricoes.py` integralmente: seus caminhos exigem o repositório original, fora do alcance autorizado.

**AC-01 — APPROVED**

Método e inputs: comparação visual própria entre `oraculo/render/{Main,Plugins,CfgGeral,CfgTeclado,CfgModelos,CfgAgentes,CfgPermissoes,CfgVerificacao}.png`, suas fontes HTML e as capturas correspondentes de `capturas/demo-1600x1000/`. Comandos: leitura das fontes e visualização das imagens; exit de shell 0, imagens sem exit aplicável.

Esperado: regiões, ordem, textos, ícones, cores e proporções do canvas, admitidas somente as adaptações registradas.

Observado: cabeçalhos, grade de recentes, inspetor, três painéis de Plugins, árvore de Configurações, formulários e tabelas correspondem ao oráculo. Diferenças observadas — assinatura, rótulo de demonstração, atalhos reais, controles disponíveis, densidade, fontes e gráficos já concluídos — estão registradas nas adaptações. Considerei a animação incompleta dos renders. Não encontrei achado visual de severidade média ou superior.

**AC-02 — APPROVED**

Método e inputs: inspeção de `desktop/chrome.rs`, `desktop/dock.rs`, `desktop/views.rs`; comparação de Plugins com/sem painel e Tarefas contra o chrome do canvas. Comandos de leitura: exit 0; imagens sem exit aplicável.

Esperado: título 38, ferramentas 34, abas 30, trilho 46, status escuro e controles na ordem do canvas.

Observado: constantes em `material/ox-ui/desktop/chrome.rs:18`; faixa de abas em `material/ox-ui/desktop/dock.rs:93`; capturas confirmam a composição. As bordas de uma unidade estão previstas nas adaptações. O chrome se mantém nas superfícies de documento; S01/S02 e Configurações usam suas composições próprias, conforme o canvas.

**AC-03 — APPROVED**

Método e inputs: rastreamento de dados nas views, chrome, Plugins, Configurações, histórico e leitor de fatos; capturas reais e testes existentes. Comandos: buscas e inspeção, exit 0. Log pertinente: `cargo test`, exit 0.

Esperado: nenhuma informação fictícia fora da demonstração; desconhecido não apresentado como zero.

Observado:

- Fixtures de recentes, agentes, plugins, provedores, consumo e sessões ficam condicionados a `self.demo`.
- Revisão real apresenta “Nada para revisar”; o diff fictício fica atrás da condição de demonstração em `material/ox-ui/desktop/views.rs:895`.
- Editor mostra fontes reais embutidos e identifica sua origem, sem apresentá-los como arquivos do projeto.
- Arquitetura identifica o mapa como documental da fundação; métricas sem coletor aparecem indisponíveis.
- Datas e fixação vêm do histórico; branch e linguagens vêm da leitura.

A leitura marca `unreadable` em falhas de diretório, entrada, tipo, nome não UTF-8 e metadados; não substitui tamanho desconhecido por zero. Evidência: [project_facts.rs:166](/tmp/claude-1000/s/722254500643/scratchpad/verificador-r13/material/ox-ui/desktop/project_facts.rs:166), especialmente linhas 180, 185, 191 e 212.

As causas de leitura parcial distinguem limite, entradas ilegíveis e ambos em `material/ox-ui/desktop/start.rs:34`; o aviso também aparece quando não há linguagens, em `start.rs:1493`. O contador de arquivos recebe indicação de leitura parcial em `start.rs:1639`.

Exclusões deliberadas do universo de leitura — diretórios ocultos/de build, links e extensões não reconhecidas — estão descritas no leitor. Não são tratadas como falhas de leitura.

**AC-04 — APPROVED**

Método e inputs: `desktop/demo.rs`, inicialização, histórico, abertura/criação, seletor e execução; capturas de demonstração; testes existentes. Comandos de inspeção: exit 0; `test.log`: exit 0.

Esperado: fixture somente com `OX_DEMO=1`, rótulo visível e histórico do usuário intocado.

Observado:

- `demo::requested()` exige exatamente o valor `"1"`; `desktop.rs:619` aplica isso na inicialização.
- `history()` retorna antes de qualquer I/O na demonstração: [desktop.rs:631](/tmp/claude-1000/s/722254500643/scratchpad/verificador-r13/material/ox-ui/desktop.rs:631).
- Abrir/criar retorna antes do worker em `desktop.rs:757`; escolher pasta retorna antes do seletor em `desktop.rs:1292`; executar retorna antes do worker em `desktop.rs:1342`.
- S01/S02 exibem o rótulo no rodapé, a bancada na barra de status e Configurações no cabeçalho. As capturas confirmam.
- Não há seletor externo alcançável na demonstração que possa mostrar dados sem o rótulo.

A separação está sustentada pelo fluxo do código; não recebi uma comparação independente do arquivo de recentes antes/depois do ensaio nativo.

**AC-05 — APPROVED**

Método e inputs: todas as capturas pertinentes de S02, Plugins com painel, S01/S02/S12/S13 nos temas Escuro e Alto contraste e as seis capturas a 1024×768; `DESIGN.md`, adaptações e estilos. Visualização sem exit aplicável; leituras exit 0; contraste registrado com exit 0.

Esperado: linguagem do canvas e legibilidade, sem corte ou sobreposição indevida.

Observado: campos, botões, cabeçalhos e divisórias seguem a composição registrada. Na largura mínima, Plugins reposiciona os painéis e S01/Configurações usam rolagem para conteúdo extenso. Não observei perda de leitura necessária nem sobreposição. Controles indisponíveis estão visualmente rebaixados; mensagens de indisponibilidade permanecem legíveis.

**AC-06 — APPROVED**

Método e inputs: comparação entre `controls()`/`entry_controls()`, predicados e widgets de S01/S02, Plugins, Configurações, menus, paleta, trilho e painel; testes existentes. Inspeção: exit 0; testes registrados: exit 0.

Esperado: controles operáveis pelo mouse na ordem de foco, sem controles indisponíveis indevidamente ativáveis; destinos alcançáveis; Tab seguindo a disposição visual.

Observado nos pontos solicitados:

| Estado/superfície | Correspondência observada |
|---|---|
| S01 sem histórico | Busca de recentes e filtro de linguagem indisponíveis e fora de `controls()`. |
| Filtro de linguagem residual | Continua operável quando há recentes, mesmo sem linguagens medidas; permite sair do filtro. |
| S01 ocupado, fechando ou histórico em operação | Ações de projeto/inspetor, filtros e avisos usam `project_available()`; Plugins usa o mesmo predicado visual e de foco. |
| Confirmação de redefinição | Tentar, Redefinir…, Confirmar e Cancelar aparecem na ordem e disponibilidade correspondentes. |
| Aviso de histórico | Filtros do cabeçalho precedem avisos, confirmação e linhas. |
| Inspetor e menu “Mais ações” | Abrir, Fixar, Reler e Remover entram conforme disponibilidade e presença de fatos. |
| Ponteiro sobre recentes | `on_enter` só existe quando as linhas participam do foco; o handler real também exige disponibilidade. |
| S02 | Nome, destino, Escolher e Criar usam `project_available()`; Cancelar e Plugins compartilham seus respectivos predicados entre view e foco. |
| Plugins | Busca sempre incluída; linhas filtradas compartilham a mesma seleção de visibilidade com o foco. |
| Menus sem ações | Tab/Shift+Tab retorna sem indexação ou módulo por zero. |
| Paleta | Ordem explícita: Fechar → pesquisa → resultados. |

Evidências centrais: [desktop.rs:1107](/tmp/claude-1000/s/722254500643/scratchpad/verificador-r13/material/ox-ui/desktop.rs:1107), `start.rs:883`, `start.rs:1024`, `views.rs:432`, `plugins.rs:44`, `desktop.rs:1887` e `desktop.rs:977`.

Todos os destinos de `Surface::ALL` permanecem acessíveis pela paleta; menus, explorador, trilho e painel oferecem os acessos adicionais. Não executei interação nativa nesta rodada.

**AC-07 — APPROVED**

Método e inputs: exame dos logs brutos de geração, fmt, clippy e testes. Esperado: exit 0; observado: todos terminam em exit 0, sem ressalva de clippy necessária.

O log de ox-ui registra **106 testes aprovados e um helper ignorado**. Os **11 testes gráficos de desktop estão ignorados** na execução padrão, em `logs/test.log:47`. Portanto, esse comando sustenta o check do workspace, mas não comprova execução dos ensaios nativos. As capturas foram avaliadas separadamente.

**AC-08 — APPROVED**

Método e inputs: busca de cores em todos os fontes fornecidos, inspeção dos construtores, execução em memória das funções dos geradores contra `material/tokens.json` e `oraculo/canvas/`, parsing dos SVGs e logs. Script independente: exit 0; geradores registrados: exit 0.

Esperado: cores originadas em tokens ou arte gerada; monocromáticos tingidos por papel; SVG sem texto.

Observado:

- `tokens.rs` coincide exatamente com a saída reproduzida do gerador.
- Os **110 símbolos** reproduzem exatamente `canvas_icons.rs`.
- SVGs gerados e assinaturas não contêm `text`, `tspan` ou `foreignObject`.
- `kit::icon` aplica a cor recebida; `kit::art` preserva a arte gerada.

A busca textual bruta **não é vazia**: há hexadecimais em comentários e `Color::from_rgb` em `kit.rs:993`. Esse construtor recebe somente médias dos canais de dois papéis dos tokens, conforme adaptação 32; não introduz uma tripla RGB literal independente. O tratamento de placeholder em `design.rs:367` também deriva exclusivamente dos tokens. A aprovação considera a origem das cores, após inspecionar essas ocorrências.

**AC-09 — REJECTED**

Método e inputs: código e saída de `restricoes.py`, manifests/proveniência, documentos e `material/preexistentes/{head,base,atual}`. Reprodução em memória do classificador e comparação dos instantâneos: exit 0. Log original do verificador: exit 0.

Esperado: restrições demonstradas, preservação corretamente classificada e somente exceções autorizadas aceitas.

Partes sustentadas:

- Manifest atual do ox-ui idêntico, byte a byte, ao manifest-base.
- Hashes dos manifests de workspace coincidem com a proveniência fornecida.
- Âncoras documentais presentes.
- Totais reproduzidos: **165 mantidos, 58 reescritos, 3 revertidos e 15 revertidos em parte**.
- As três reversões totais correspondem a `glyphs.rs`, `panes.rs` e `mod glyphs;`.
- A quarta exceção histórica, referente a `hint.rs`, não consta mais da lista vigente. A diferença base→atual de `hint.rs` contém somente acréscimos: `hover`, `Focus` e a implementação preexistente permanecem.

Conferi os quinze identificadores parciais contra os instantâneos:

| Localização na base | Evidência identificada pela comparação |
|---|---|
| `ox-app/tests/desktop.rs:1444` | Remoção do passo antigo de Enter, base:1617. |
| `desktop.rs:577` | Remoção do tratamento antigo de `PIN_BASE`. |
| `desktop.rs:1033` | Reorganização do foco antigo do inspetor. |
| `desktop.rs:1099` | Substituição da chamada antiga de hint. |
| `desktop.rs:1119` | Remoção dos argumentos antigos do hint. |
| `desktop/charts.rs:1` | Remoção de `stacked_bar` e auxiliares antigos. |
| `desktop/chrome.rs:322` | Correspondência sintática de fechamento no bloco reescrito. |
| `desktop/chrome.rs:481` | Correspondência de linhas antigas de cor no bloco reescrito. |
| `desktop/chrome.rs:509` | Remoção do comentário antigo de sombra. |
| `desktop/plugins.rs:1` | Remoção do cabeçalho antigo. |
| `desktop/settings.rs:1` | Remoção de descrição e composição antigas. |
| `desktop/start.rs:1` | Remoções de `PIN_BASE` e composição antiga. |
| `desktop/views.rs:403` | Remoção da declaração antiga de `action_tile`. |
| `desktop/views.rs:443` | Remoção de `panes::shaped`. |
| `desktop/views.rs:1211` | Correspondências com argumentos antigos do trilho. |

A lista de exceções implementada coincide com a lista contratual. **Reproduzir essa lista e suas contagens não valida a correção do detector.**

**Achado F-01 — severidade média — falso negativo na classificação de reversão parcial**

Evidência: [restricoes.py:232](/tmp/claude-1000/s/722254500643/scratchpad/verificador-r13/material/tools/restricoes.py:232) e [restricoes.py:295](/tmp/claude-1000/s/722254500643/scratchpad/verificador-r13/material/tools/restricoes.py:295).

A detecção de restauração exige que o bloco `insert/replace` **comece dentro** do trecho preexistente. Quando a substituição começa antes dele, por incluir uma edição vizinha, a restauração pode passar como `reescrito`. Essa categoria não é confrontada com as autorizações.

Executei as próprias funções `pre_hunks`, `touches` e `classify`, extraídas por AST, sem executar `main()`:

| HEAD | Base | Atual | Retorno observado | Esperado |
|---|---|---|---|---|
| `a, deleted, b, c` | `a, b, c` | `A, deleted, b, c` | `reescrito` | Detectar restauração da exclusão preexistente. |
| `a, old1, old2, b` | `a, new1, new2, b` | `A, old1, new2, b` | `reescrito` | Detectar reversão parcial: `old1` voltou, `new2` permaneceu. |

O comando Python concluiu com exit 0 e imprimiu ambos os resultados. Trata-se de falha textual/posicional, anterior a qualquer julgamento semântico. O limite declarado de “reescrita não julgada semanticamente” não cobre esse falso negativo.

Impacto: uma reversão não autorizada pode escapar da lista de proibições sob a classificação `reescrito`. Isso impede considerar o PASS como demonstração suficiente da preservação exigida em c8–c12. **Não atribuo esses exemplos sintéticos aos arquivos atuais.**

**Cobertura e lacunas**

- Os pontos de dados reais, demonstração, foco, leitura parcial, nomes não UTF-8, paleta, hover e indisponibilidade da barra de ferramentas foram examinados no código. Comandos e combos sem ação real recebem aparência indisponível e motivo em `chrome.rs:751`, `:815`, `:867` e `:937`.
- As 39 capturas foram observadas diretamente; nove renders pertinentes serviram à comparação. Não fiz nova captura nem execução nativa.
- Não recebi log separado da execução explícita dos testes gráficos ignorados.
- A integridade do arquivo-base compactado, índice, HEAD, reflogs e execuções do automate dependem do log fornecido; os respectivos repositório e arquivos integrais não estão neste pacote.
- O script reconhece limites por mtime fora do instantâneo, ausência de rastro próprio de F0/Q08 e impossibilidade de observar publicação. Esses limites permanecem; o log não prova ausência absoluta dessas ações.
- A ausência de reversões adicionais entre os **58 trechos classificados como reescritos** não fica demonstrada pelo classificador atual. Falta corrigir o caso de substituição abrangente e repetir a conferência dos instantâneos para sustentar AC-09.