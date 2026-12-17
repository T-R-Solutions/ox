**O aceite desta rodada está impedido:** 6 critérios APPROVED, 2 REJECTED e 1 INCONCLUSIVE. Os bloqueios são a navegação por teclado, a separação entre demonstração e projeto real e a insuficiência da evidência de restrições.

Trabalhei somente com o pacote deste diretório, sem rede, compilação ou alterações. As falhas funcionais abaixo foram identificadas por inspeção do código; não foram reproduzidas executando o aplicativo.

**Matriz pedido → critério → observação**

| Parte do pedido / especificação | Critério | Observação |
|---|---|---|
| Reproduzir S01, S12 e seis páginas de S13/S14 com os dados do canvas — REQ-02 | AC-01 | Composição visual correspondente nas capturas, consideradas as adaptações registradas. |
| Reproduzir título, dez menus, ferramentas, trilho, abas e status — REQ-01 | AC-02 | Geometria e ordem correspondem; comportamento do teclado tem problemas separados em AC-06. |
| Preservar todos os destinos — REQ-01 | AC-06 | Os 27 destinos permanecem representados na navegação/paleta; há falha que interrompe a navegação em menus. |
| Sem demonstração, apresentar somente informação real ou indisponibilidade explicada — REQ-03 | AC-03 | Não identifiquei vazamento dos dados fictícios do canvas para o modo real. |
| Demonstração explícita, separada, rotulada e sem histórico — REQ-04 | AC-04 | Ativação, rótulos e proteção do histórico estão implementados; a separação falha ao abrir um diretório real durante a demonstração. |
| S02, painel de ferramentas, três temas e largura mínima — REQ-05 | AC-05 | Linguagem visual consistente e legível nas condições capturadas. |
| Controles de mouse também acessíveis pelo teclado — REQ-06 | AC-06 | Rejeitado: menu sem ações provoca acesso a lista vazia; “Mais ações” pode continuar clicável fora da ordem de foco. |
| Geração, formatação, lint e testes — REQ-07 | AC-07 | Logs sustentam os exits exigidos. Ensaios gráficos estão ignorados nesse comando de testes. |
| Cores provenientes dos tokens/arte autorizada; SVG sem texto — REQ-08 | AC-08 | Comparação independente passou: tokens, 110 ícones gerados e ausência de texto SVG renderizável. |
| Dependências/features, preservação da base, caminhos autorizados e entregáveis — REQ-09 | AC-09 | Manifest do ox-ui idêntico à base; documentos presentes. Preservação e alcance das alterações não estão suficientemente demonstrados. |
| Não executar verificação completa, F0/Q08, push ou publicação | Cobertura pretendida por AC-09 | Sem verificação específica no método/script fornecido. Lacuna operacional de cobertura. |
| Analisar criteriosamente e refazer até corresponder | AC-01/02/05 e regra de conclusão | A análise foi realizada; os bloqueios impedem declarar conclusão. Refatoração não pertence ao papel deste verificador. |

**Métodos, comandos e exits**

As inspeções próprias usaram `rg --files -g '*'`, `rg -n`, `nl -ba` e `sed`, com chamadas concluídas em exit 0. As imagens foram abertas com `view_image`, sem exit de processo aplicável.

Executei também `python3 -B -`, com script recebido por stdin, **exit 0**, exclusivamente para comparar em memória:

- `build_design.render(tokens.json)` com `tokens.rs`;
- `build_canvas_icons.render(collect(oraculo/canvas))` com `canvas_icons.rs`;
- os SVGs gerados e os dois SVGs de identidade, procurando elementos de texto renderizável;
- cores literais nas fontes desktop;
- os manifests atual e base do ox-ui;
- os resultados registrados de contraste e a presença de `proveniencia.txt`.

Não executei novamente os comandos de projeto abaixo; examinei suas saídas fornecidas:

| Comando registrado | Evidência | Exit |
|---|---|---:|
| `python3 tools/build_design.py --check` | [build-design.log](/tmp/claude-1000/s/722254500643/scratchpad/verificador-r3/logs/build-design.log:1) | 0 |
| `cargo fmt --all --check` | [fmt.log](/tmp/claude-1000/s/722254500643/scratchpad/verificador-r3/logs/fmt.log:1) | 0 |
| Clippy do workspace, todos os alvos, locked/offline, `all`, `pedantic`, `nursery`, `cargo` e `-D warnings`, com `CLIPPY_CONF_DIR` registrado | [clippy.log](/tmp/claude-1000/s/722254500643/scratchpad/verificador-r3/logs/clippy.log:1) | 0 |
| `cargo test --workspace --locked --offline` | [test.log](/tmp/claude-1000/s/722254500643/scratchpad/verificador-r3/logs/test.log:1) | 0 |
| `python3 tools/build_canvas_icons.py --check` | [canvas-icons.log](/tmp/claude-1000/s/722254500643/scratchpad/verificador-r3/logs/canvas-icons.log:1) | 0 |
| `python3 tools/check_contrast.py` | [contrast.log](/tmp/claude-1000/s/722254500643/scratchpad/verificador-r3/logs/contrast.log:1) | 0 |
| `python3 sdd/tasks/REDESIGN-CANVAS-20261212/verificacao/restricoes.py` | [restricoes.log](/tmp/claude-1000/s/722254500643/scratchpad/verificador-r3/logs/restricoes.log:1) | 0 |

**AC-01 — APPROVED**

**Método e inputs:** comparação visual independente, região por região, dos renders `Main`, `Plugins` e das seis `Cfg*.png` pertinentes em `oraculo/render/`, contra as oito capturas correspondentes em `capturas/demo-1600x1000/`; consulta às fontes `.dc.html`, `start.rs`, `plugins.rs`, `settings.rs` e às adaptações.

**Comandos/exits:** leitura e abertura de imagens descritas acima; nenhuma execução nativa nesta verificação.

**Observado:** S01 preserva cabeçalho, faixa de boas-vindas, grade de recentes, inspetor e cartões; S12 preserva lista, detalhe e coluna lateral; S13 preserva árvore, cabeçalho, seções, tabelas e rodapé nas seis páginas. As mudanças de opções, atalhos, indisponibilidades, assinatura e alterações pendentes estão registradas nas adaptações. Desconsiderei o preenchimento transitório dos gráficos do oráculo, conforme orientação expressa.

**Esperado:** mesmas regiões, ordem, textos, ícones, cores e proporções, consideradas as adaptações. Não identifiquei divergência visual de severidade média ou superior nas comparações realizadas.

**AC-02 — APPROVED**

**Método e inputs:** comparação do chrome de `Plugins.png` e `Tarefas.png` com `1600x1000-s12.png`, `1600x1000-s12-dock.png` e `1600x1000-tarefas.png` da demonstração; inspeção de `chrome.rs` e `dock.rs`.

**Comandos/exits:** leituras, exit 0; imagens abertas com sucesso.

**Observado:** título 38, ferramentas 34, abas 30 e trilho 46, com as bordas registradas; barra de status escura; dez menus e controles na ordem esperada. As dimensões estão declaradas em [chrome.rs:18](/tmp/claude-1000/s/722254500643/scratchpad/verificador-r3/material/ox-ui/desktop/chrome.rs:18), e as abas usam altura 30 em [dock.rs:90](/tmp/claude-1000/s/722254500643/scratchpad/verificador-r3/material/ox-ui/desktop/dock.rs:90).

**Esperado:** correspondência da composição do chrome. A aprovação visual não abrange os defeitos de interação de AC-06.

**AC-03 — APPROVED**

**Método e inputs:** inspeção das ramificações real/demonstração em `desktop.rs`, `start.rs`, `plugins.rs`, `settings.rs`, `views.rs`, das origens em `project_facts.rs` e `project_store.rs`, dos testes de renderização e das capturas reais, incluindo S01 vazio e as seis páginas de S13.

**Comandos/exits:** leituras, exit 0; testes correspondentes registrados como aprovados em [test.log:281](/tmp/claude-1000/s/722254500643/scratchpad/verificador-r3/logs/test.log:281); sem nova execução de testes.

**Observado:** plugins, agentes, provedores, sessões, consumo e regras aparecem vazios ou indisponíveis com motivo no modo real. Branch e linguagens vêm da leitura; datas e fixação, do histórico. A plataforma da ferramenta vem de `std::env::consts`, não do fixture.

Examinei também as superfícies alcançáveis além das telas redesenhadas. O editor mostra fontes efetivamente embutidas, com origem e limite explícitos em [views.rs:667](/tmp/claude-1000/s/722254500643/scratchpad/verificador-r3/material/ox-ui/desktop/views.rs:667); o mapa arquitetural se identifica como documental; observabilidade informa indisponibilidade; o diff fictício fica condicionado à demonstração.

**Esperado:** nenhuma informação fictícia apresentada como dado real. Não identifiquei caminho que exiba os dados fictícios do canvas com demonstração desativada. Os projetos-fixture das capturas reais são entradas locais do ensaio, não a carga de `demo::RECENTS`.

**AC-04 — REJECTED**

**Método e inputs:** inspeção da inicialização, dos rótulos, de todas as chamadas de histórico e do caminho de abertura/execução de projeto; capturas de demonstração e testes pertinentes.

**Comandos/exits:** leituras, exit 0; testes registrados em [test.log:282](/tmp/claude-1000/s/722254500643/scratchpad/verificador-r3/logs/test.log:282). O caminho de mistura descrito abaixo não foi executado.

**Observado:**

- A ativação exige exatamente `OX_DEMO=1`: [demo.rs:9](/tmp/claude-1000/s/722254500643/scratchpad/verificador-r3/material/ox-ui/desktop/demo.rs:9).
- Título, status e cabeçalho de configurações identificam a demonstração.
- `history()` retorna antes do acesso ao armazenamento quando `self.demo`; a gravação após abertura também possui guarda: [desktop.rs:614](/tmp/claude-1000/s/722254500643/scratchpad/verificador-r3/material/ox-ui/desktop.rs:614) e [desktop.rs:801](/tmp/claude-1000/s/722254500643/scratchpad/verificador-r3/material/ox-ui/desktop.rs:801).
- Entretanto, a demonstração permite validar um diretório real, mantê-lo no Controller e executar nele enquanto o chrome continua exibindo dados do fixture. Ver achado A2.

**Esperado:** demonstração separada dos dados do usuário, rotulada e sem gravar recentes. Rótulo e proteção dos recentes estão sustentados; a separação integral não está.

**AC-05 — APPROVED**

**Método e inputs:** inspeção das capturas de S02 e S12 com painel; S01/S02/S12/S13 em Escuro e Alto contraste; todas as seis capturas reais de 1024×768; comparação com canvas, `DESIGN.md` e adaptações.

**Comandos/exits:** abertura das imagens; leitura do log de contraste, exit registrado 0. A análise própria encontrou 144 pares registrados, todos aprovados.

**Observado:** campos, botões, cabeçalhos e painéis mantêm a linguagem visual; textos e foco permanecem legíveis nas capturas. Em 1024×768, S12 reorganiza Host/Sugeridos abaixo do detalhe; S13 mantém rolagem e rodapé acessível. Conteúdo abaixo da área visível em contêiner rolável não foi tratado como perda de conteúdo.

**Esperado:** ausência de cortes irrecuperáveis, sobreposição ou texto ilegível nas condições exigidas. Nenhum achado visual médio ou superior identificado.

**AC-06 — REJECTED**

**Método e inputs:** confronto entre controles com ação de mouse e `controls()`, ativação, menus, ordem visual, navegação e testes existentes em `desktop.rs`, `chrome.rs`, `start.rs`, `settings.rs`, `plugins.rs` e `dock.rs`.

**Comandos/exits:** leituras, exit 0; testes de alcance e ordem registrados como aprovados no `test.log`; sem reprodução nativa das falhas.

**Observado:** destinos permanecem enumerados na paleta e no explorador; trilho, abas, ferramentas e controles principais têm ações de teclado. Isso não cobre todos os estados:

- Editar/Git podem produzir `controls()` vazio; Tab tenta acessar essa lista.
- Em S01 real, “Mais ações” permanece clicável durante estados que retiram esse controle da ordem de foco.

**Esperado:** todo controle acionável por mouse participa da ordem de foco, e a navegação permanece operacional. Achados A1 e A3 contradizem esse resultado.

**AC-07 — APPROVED**

**Método e inputs:** exame dos comandos completos, saídas e exits em `build-design.log`, `fmt.log`, `clippy.log` e `test.log`.

**Comandos/exits:** os quatro checks exigidos registram exit 0, conforme tabela anterior. O clippy registrado inclui os grupos estritos do projeto e `-D warnings`.

**Observado:** geração consistente, formatação e lint aprovados; suíte do workspace sem falhas registradas. O bloco do ox-ui apresenta 98 aprovados e um ignorado em [test.log:286](/tmp/claude-1000/s/722254500643/scratchpad/verificador-r3/logs/test.log:286).

**Esperado:** exit 0 dos checks. Atendido. Os 11 testes gráficos de ox-app estão ignorados em [test.log:47](/tmp/claude-1000/s/722254500643/scratchpad/verificador-r3/logs/test.log:47); portanto, esse log não comprova execução das jornadas gráficas nem elimina os defeitos encontrados por inspeção.

**AC-08 — APPROVED**

**Método e inputs:** busca independente nas fontes `desktop.rs`/`desktop/*.rs`, excluído o arquivo gerado; regeneração em memória usando as fontes locais do canvas; inspeção XML dos SVGs e do tingimento em `kit.rs`/`icons.rs`.

**Comandos/exits:** `python3 -B -`, exit 0; `build_canvas_icons.py --check` fornecido, exit 0.

**Observado:** nenhuma cor literal encontrada nas fontes desktop examinadas. `tokens.rs` corresponde exatamente à geração de `tokens.json`; os 110 ícones correspondem exatamente à geração das fontes locais. Ícones monocromáticos recebem cor pelo estilo em [kit.rs:47](/tmp/claude-1000/s/722254500643/scratchpad/verificador-r3/material/ox-ui/desktop/kit.rs:47); os ícones nativos herdam a cor de texto.

Os 110 SVGs gerados e os dois SVGs de assinatura não contêm `text`, `tspan`, `textPath` ou `foreignObject`. O `<title>` da assinatura é metadado, sem texto desenhado.

**Esperado:** cores por tokens ou arte autorizada, monocromáticos tingidos e SVG sem texto renderizável. Atendido.

**AC-09 — INCONCLUSIVE**

**Método e inputs:** leitura crítica de `restricoes.py` e de sua saída; comparação dos manifests fornecidos; inspeção das âncoras e conteúdo dos quatro documentos entregues.

**Comandos/exits:** script de restrições fornecido registra todas as linhas PASS e exit 0; comparação própria dos manifests, exit 0. Não executei `restricoes.py`, pois exige arquivos e estado Git do repositório original ausentes no pacote.

**Observado:** manifest do ox-ui atual idêntico, byte a byte, ao instantâneo-base fornecido; documentos contêm as atualizações esperadas. O log registra HEAD preservado e índice vazio.

Entretanto, o script não compara alterações preexistentes com o estado atual, ignora arquivos removidos e usa `mtime` para inferir alterações e preservação de manifests. O pacote também não contém o `proveniencia.txt` anunciado nem os artefatos completos da base usados pelo script.

**Esperado:** cumprimento sustentado das restrições e entregáveis. O resultado nominal do script está presente, mas não sustenta integralmente preservação e escopo. Não há evidência suficiente para afirmar violação efetiva desses pontos, tampouco para aprová-los.

**Achados com severidade e evidência**

| ID | Severidade / AC | Evidência e impacto |
|---|---|---|
| **A1** | **Alta — AC-06** | Editar só contém ações `None` em [chrome.rs:255](/tmp/claude-1000/s/722254500643/scratchpad/verificador-r3/material/ox-ui/desktop/chrome.rs:255); Git também, em [chrome.rs:306](/tmp/claude-1000/s/722254500643/scratchpad/verificador-r3/material/ox-ui/desktop/chrome.rs:306). `controls()` remove todos esses itens em [desktop.rs:946](/tmp/claude-1000/s/722254500643/scratchpad/verificador-r3/material/ox-ui/desktop.rs:946). Tab gera `Message::Focus`, cujo tratamento acessa `controls[next]` sem verificar lista vazia em [desktop.rs:1850](/tmp/claude-1000/s/722254500643/scratchpad/verificador-r3/material/ox-ui/desktop.rs:1850). O caminho determina panic ao percorrer um desses menus. |
| **A2** | **Alta — AC-04** | `Select` chama abertura real sem excluir demonstração em [desktop.rs:2004](/tmp/claude-1000/s/722254500643/scratchpad/verificador-r3/material/ox-ui/desktop.rs:2004); a abertura chama `controller.select` em [desktop.rs:795](/tmp/claude-1000/s/722254500643/scratchpad/verificador-r3/material/ox-ui/desktop.rs:795) e conserva o caminho canônico em [desktop.rs:1792](/tmp/claude-1000/s/722254500643/scratchpad/verificador-r3/material/ox-ui/desktop.rs:1792). O modo continua demo, com “Tentativa #3 em execução” e contagens fictícias em [chrome.rs:1135](/tmp/claude-1000/s/722254500643/scratchpad/verificador-r3/material/ox-ui/desktop/chrome.rs:1135). A execução disponível pode criar arquivos no diretório selecionado, conforme [local_task.rs:69](/tmp/claude-1000/s/722254500643/scratchpad/verificador-r3/material/ox-ui/local_task.rs:69). Mistura estado real e fixture na mesma sessão. |
| **A3** | **Média — AC-06** | “Mais ações” possui `.on_press(Message::StartMore)` incondicional em [start.rs:1226](/tmp/claude-1000/s/722254500643/scratchpad/verificador-r3/material/ox-ui/desktop/start.rs:1226). Com recente selecionado e operação/histórico ocupado, o inspetor continua desenhado, mas `entry_controls()` retorna antes de incluir esse controle em [desktop.rs:1142](/tmp/claude-1000/s/722254500643/scratchpad/verificador-r3/material/ox-ui/desktop.rs:1142). Existe ação por mouse ausente da ordem de foco nesse estado. |
| **A4** | **Média — evidência de AC-09** | [restricoes.py:65](/tmp/claude-1000/s/722254500643/scratchpad/verificador-r3/material/tools/restricoes.py:65) verifica integridade dos arquivos de base, não preservação das edições no produto. [restricoes.py:75](/tmp/claude-1000/s/722254500643/scratchpad/verificador-r3/material/tools/restricoes.py:75) só considera arquivos existentes com `mtime` posterior; remoções ficam fora. [restricoes.py:91](/tmp/claude-1000/s/722254500643/scratchpad/verificador-r3/material/tools/restricoes.py:91) verifica manifests do workspace apenas por data. Os PASS não bastam para a conclusão ampla de preservação. |
| **A5** | **Média — cobertura contratual** | A proibição de verificação completa, F0/Q08, push e publicação está em [contrato.md:38](/tmp/claude-1000/s/722254500643/scratchpad/verificador-r3/contrato.md:38), mas não possui observação específica nos métodos de AC-09 nem no script. É lacuna de aceite; não é afirmação de que essas ações ocorreram. |

**Cobertura e evidência faltante**

Todos os REQ-01…REQ-09 possuem AC nominal. A cobertura operacional de REQ-09 é incompleta nos pontos A4/A5; pelo contrato do verificador, essa lacuna impede aceite.

Para resolver os bloqueios, falta evidência de:

- tratamento seguro de Tab/Shift+Tab em menus sem ações e correspondência mouse/foco nos estados ocupados;
- isolamento da demonstração quando se tenta abrir ou executar sobre um diretório real;
- comparação completa entre base e entrega, incluindo remoções e preservação das alterações preexistentes;
- proveniência anunciada e elementos necessários para conferir os resultados de restrições;
- cumprimento das proibições operacionais sem método específico no pacote.

As aprovações visuais se limitam às capturas fornecidas e à configuração declarada de Xwayland/tiny-skia, escala 1. Não houve observação nativa nova, comprovação independente da vinculação do binário capturado a estas fontes, nem verificação da seção 9 de encerramento, que não integra o pacote.