**Parecer: aceite integral REJECTED.** AC-01…AC-07 e AC-09 estão APPROVED nos métodos definidos. AC-08 está REJECTED porque a busca exigida pelo contrato encontra `Color::from_rgb` fora dos arquivos excepcionados. A mistura encontrada deriva dos tokens; a reprovação é pela condição literal “nenhuma ocorrência”.

Examinei os arquivos locais, as 39 capturas nativas e os renders pertinentes. Não compilei, não alterei arquivos e não usei rede.

A matriz pedido → critério → observação ficou assim:

| Parte do pedido | Critério | Observação própria |
|---|---|---|
| S01, S12 e seis páginas de Configurações iguais ao canvas | REQ-02 / AC-01 | Composição, regiões, ordem, textos e proporções correspondem, consideradas as adaptações registradas. |
| Chrome, dimensões e destinos preservados | REQ-01 / AC-02, AC-06 | Chrome compartilhado, dimensões declaradas e composição observada correspondem; destinos permanecem na navegação, menus ou paleta. |
| Sem dados fictícios no uso normal | REQ-03 / AC-03 | Fixtures protegidos pelo modo de demonstração; superfícies reais mostram dados lidos ou indisponibilidade com motivo. |
| Demonstração explícita, separada e sem histórico | REQ-04 / AC-04 | Ativação exige valor exatamente `"1"`; histórico e operações em pastas reais são bloqueados; rótulo presente. |
| S02, painel, três temas e largura mínima | REQ-05 / AC-05 | Capturas legíveis; conteúdo excedente usa rolagem. |
| Teclado e ordem visual dos controles | REQ-06 / AC-06 | Predicados de disponibilidade correspondem entre views e `controls()` nos estados examinados. |
| Formatação, geração, lint e testes | REQ-07 / AC-07 | Logs registram exit 0 nos quatro checks exigidos. |
| Tokens, arte do canvas e SVG sem texto | REQ-08 / AC-08 | Geração e SVGs conferem; busca literal não fica vazia. |
| Preservação, dependências, escopo e documentação | REQ-09 / AC-09 | Comparação dos 19 arquivos reproduz os totais; alterações encontradas correspondem exatamente às autorizações vigentes. |
| Análise criteriosa e repetição até corresponder | AC-01, AC-02, AC-05 e regra de conclusão | Comparação independente realizada; a condição global de conclusão permanece insatisfeita por AC-08. |

Não identifiquei requisito material do pedido sem critério correspondente.

Os comandos registrados nos logs são evidência recebida, não execuções minhas:

| ID | Comando registrado | Exit |
|---|---|---:|
| C1 | `python3 tools/build_design.py --check` | 0 |
| C2 | `cargo fmt --all --check` | 0 |
| C3 | `env CLIPPY_CONF_DIR=~/Projetos/ox/scripts/config/native/clippy cargo clippy --workspace --all-targets --locked --offline -- -W clippy::all -W clippy::pedantic -W clippy::nursery -W clippy::cargo -D warnings` | 0 |
| C4 | `cargo test --workspace --locked --offline` | 0 |
| C5 | `python3 tools/build_canvas_icons.py --check` | 0 |
| C6 | `python3 tools/check_contrast.py` | 0 |
| C7 | `python3 sdd/tasks/REDESIGN-CANVAS-20261212/verificacao/restricoes.py` | 0 |
| C8 | `python3 sdd/tools/validate.py --root . --task REDESIGN-CANVAS-20261212 --matrix` | 0 |

Executei também verificações locais somente de leitura:

| ID | Comando/método | Resultado / exit |
|---|---|---|
| O1 | `rg -n 'Color::from_rgb\|Color::new' material/ox-ui/desktop.rs material/ox-ui/desktop --glob '!canvas_icons.rs'` | Ocorrência em `kit.rs:990`; exit 0 |
| O2 | `python3 -B` via stdin: funções dos geradores extraídas por AST, entradas locais e comparação dos bytes gerados | Tokens e 110 ícones idênticos; SVGs sem `<text>`; exit 0 |
| O3 | `python3 -B` via stdin: classificador extraído por AST, aplicado a `preexistentes/{head,base,atual}`, com comparação das listas autorizadas | Totais e autorizações exatos; exit 0 |
| O4 | `python3 -B` via stdin: comparação independente base→atual de `hint.rs`, manifests, hashes e cópias dos fontes | Conferências aprovadas; exit 0 |
| O5 | Inspeção das imagens com `view_image` | 39 capturas examinadas; exit de processo não aplicável |

**AC-01 — APPROVED.** Método: comparação visual independente, região por região. Inputs: `oraculo/canvas/`, renders Main, Plugins e seis Cfg; capturas correspondentes em `capturas/demo-1600x1000/`; `adaptacoes-e-capturas.md`. Comandos: O5 e leitura dos fontes, sem execução nativa adicional.

Esperado: mesmas regiões, ordem, textos, ícones, cores e proporções, descontadas somente as adaptações registradas. Observado: cabeçalhos, grade e inspetor de S01; três painéis de Plugins; árvore, formulários, tabelas e rodapés das seis páginas de Configurações correspondem. As diferenças de assinatura, foco, opções realmente disponíveis, atalhos e rodapé estão registradas. As diferenças dos gráficos são compatíveis com os renders capturados durante animação. Não encontrei achado visual de severidade média ou superior.

**AC-02 — APPROVED.** Método: inspeção do chrome compartilhado e comparação de S12 com/sem painel e de Tarefas. Inputs: `desktop/chrome.rs`, `desktop/dock.rs`, `desktop/views.rs`, oráculos Plugins/Tarefas e capturas correspondentes. Comandos: O5 e inspeção textual, exit 0.

Esperado: título 38, ferramentas 34, abas 30, trilho 46, status escuro e ordem do canvas. Observado: constantes em `chrome.rs:18–21`, composição e separadores coerentes nas capturas. O mesmo chrome envolve os documentos da bancada. A segunda aba demonstrativa corresponde à adaptação registrada.

**AC-03 — APPROVED.** Método: inspeção dos caminhos de dados e das superfícies alcançáveis, confrontada com testes e capturas reais. Inputs: `desktop.rs`, `start.rs`, `plugins.rs`, `settings.rs`, `views.rs`, `project_facts.rs`, `project_store.rs`, `shell.rs`, `workbench.rs` e `logs/test.log`. Comandos: C4, O5 e inspeção textual; exits 0.

Esperado: informação real ou vazia/indisponível com motivo, sem fixture demonstrativo. Observado:

- Recentes, fixação e datas vêm do histórico; branch e linguagens vêm da leitura limitada da pasta.
- Plugins, agentes, provedores, sessões, consumo, permissões aplicadas e medianas aparecem indisponíveis quando não integrados.
- Revisão demonstrativa fica protegida por `self.demo`.
- Editor e mapa arquitetural identificam suas fontes incorporadas/documentais; não se apresentam como leitura do projeto selecionado.
- Erros de diretório, entrada, tipo ou metadados marcam a leitura parcial; falha de metadados não acrescenta tamanho zero.
- Nomes não UTF-8 marcam `unreadable`, em `project_facts.rs:189–194`.
- `partial_reason()` distingue limite, entradas ilegíveis e ambos; a causa também aparece quando não há linguagens, em `start.rs:1493–1502`.

As pastas-fixture das capturas reais são entradas locais do ensaio, como documentado; não são os valores de `demo::RECENTS`.

**AC-04 — APPROVED.** Método: inspeção dos bloqueios, testes registrados e presença do rótulo. Inputs: `demo.rs`, `desktop.rs`, `chrome.rs`, `start.rs`, `settings.rs`, capturas demonstrativas e `logs/test.log`. Comandos: C4, O5 e inspeção textual; exits 0.

Esperado: ativação somente com `OX_DEMO=1`, identificação visível e histórico intocado. Observado: `demo.rs:10` compara exatamente com `"1"`; `history()` retorna antes de iniciar IO no modo demonstrativo. `open_project()`, `choose_folder()` e `launch()` bloqueiam abertura, criação e execução em pastas reais antes dos respectivos efeitos. O título e os componentes compartilhados exibem “Demonstração”, incluindo Configurações e a paleta.

**AC-05 — APPROVED.** Método: inspeção visual das capturas de S02, painel, temas e largura mínima. Inputs: os três diretórios de `capturas/`, DESIGN, adaptações e fontes dos layouts. Comandos: O5; C6 como apoio, exit 0.

Esperado: linguagem visual correspondente, legibilidade e ausência de corte operacional ou sobreposição. Observado: campos, botões e cabeçalhos mantêm a composição; temas Escuro e Alto contraste são legíveis. Nas seis capturas a 1024×768, Plugins reorganiza os painéis e S01/Configurações permitem rolar o conteúdo excedente. Não encontrei controle essencial perdido por sobreposição. Em S13, as capturas dos temas alternativos cobrem Geral; as seis páginas estão capturadas no tema Claro.

**AC-06 — APPROVED.** Método: confronto entre ações das views, predicados de disponibilidade, `controls()`, ativação e testes. Inputs: `desktop.rs`, `start.rs`, `plugins.rs`, `settings.rs`, `chrome.rs`, `views.rs`, `dock.rs` e `logs/test.log`. Comandos: C4 e inspeção textual, exits 0.

Esperado: controles operáveis pelo mouse na ordem de foco, sem destinos perdidos. Observado:

| Estado/superfície | Correspondência examinada |
|---|---|
| S01 ocupado, fechando, seletor aberto ou histórico em operação | Controles do projeto e inspeção pelo ponteiro ficam indisponíveis conforme `project_available()`. Cabeçalho usa os mesmos predicados da ordem de foco. |
| S02 nos mesmos estados | Nome, destino, Escolher e Criar usam `project_available()`; Cancelar e Plugins usam o mesmo predicado na view e na ordem. |
| Confirmação de redefinição | Ações 282/283 aparecem na ordem quando a confirmação está visível e operável. |
| Aviso de histórico | Filtros do cabeçalho precedem aviso, confirmação e linhas. |
| Sem histórico ou com filtro residual | Campo e filtro de linguagem seguem `recent_filter_enabled()` / `language_filter_enabled()` nas duas representações. |
| Plugins pesquisados | Renderização e foco compartilham `visible_plugins()`; busca permanece alcançável. |
| Paleta | Ordem: Fechar → pesquisa → resultados. |
| Menu sem ações | Tab e Shift+Tab retornam antes do cálculo modular quando a lista está vazia. |
| Barra de ferramentas real | Comandos e combos sem ação ficam rebaixados e têm motivo no hint. |

O bloqueio de hover está em `start.rs:1023–1028`; a proteção para lista de foco vazia, em `desktop.rs:1890`. Menus, explorador e paleta conservam os destinos; o teste em `desktop.rs:3230` confronta o conjunto com `Surface::ALL`.

**AC-07 — APPROVED.** Método: inspeção dos comandos e resultados brutos. Inputs: `logs/build-design.log`, `fmt.log`, `clippy.log`, `test.log` e gerador de tokens. Comandos: C1–C4, todos exit 0; O2 também exit 0.

Esperado: checks aprovados. Observado: formatação, geração, clippy estrito e testes do workspace terminam com sucesso. O log registra **106 testes aprovados e um ignorado** no grupo de ox-ui. Os **11 ensaios desktop nativos estão ignorados** nessa execução; portanto, C4 não comprova sua execução gráfica.

**AC-08 — REJECTED.** Método: busca exigida, inspeção das ocorrências, regeneração em memória e análise XML. Inputs: `tokens.json`, `tokens.rs`, `kit.rs`, `design.rs`, `canvas_icons.rs`, geradores, fontes do canvas e dois SVGs de identidade. Comandos: C5, O1 e O2, exits 0.

Esperado literal: nenhuma ocorrência fora das exceções, ícones tingidos por papel e arte sem texto. Observado:

- Tokens e os 110 ícones gerados conferem byte a byte.
- Os 110 SVGs do canvas e os dois de identidade examinados não contêm `<text>`.
- Ícones monocromáticos recebem papel da paleta.
- **A busca retorna `desktop/kit.rs:990`, fora das exceções de AC-08.** A função calcula a mistura dos canais de dois tokens. Há cálculo semelhante em `design.rs:367`, adicionalmente ao escopo estrito da busca.

A origem nos tokens está sustentada; o resultado vazio exigido pelo oráculo não está.

**AC-09 — APPROVED, nos limites expressos do método.** Método: inspeção do script e log, comparação dos manifests e recomputação da classificação sobre os bytes fornecidos. Inputs: `restricoes.py`, lista r14, os 19 conjuntos `preexistentes/{head,base,atual}`, manifests/proveniência, documentos e logs. Comandos: C7, C8, O3 e O4, todos exit 0.

Esperado: PASS/exit 0 e alterações preexistentes somente dentro das exceções vigentes. Observado:

| Classificação recalculada | Trechos |
|---|---:|
| Mantidos | 165 |
| Preservados com acréscimos | 18 |
| Reescritos | 40 |
| Revertidos totalmente | 3 |
| Revertidos em parte | 15 |

Os totais reproduzem `logs/restricoes.log:9`. As três reversões totais são exatamente `glyphs.rs:1`, `panes.rs:1` e `desktop.rs:19`. Os bytes mostram HEAD e atual vazios para os dois arquivos removidos.

A antiga quarta reversão, de `hint.rs`, não permanece: **base→atual contém somente três inserções; todas as linhas da base permanecem byte a byte e na mesma ordem**, incluindo `hover` e `Focus`.

As 55 regiões alteradas coincidem exatamente com as autorizações vigentes: 16 pontos das exceções anteriores e 39 da rodada 14. Isso incorpora as emendas do contrato, além da formulação histórica “três reversões e quinze parciais”.

O classificador recebe bytes com terminadores, sem decodificação ou normalização. A dispensa para preservação exige somente inserções na janela quando havia linhas acrescentadas; exclusões preexistentes não podem ter suas linhas reinseridas. Perdas/restaurações e reescritas exigem autorização exata. Seus 23 autotestes passam. A distinção semântica entre reescrita e reversão parcial permanece um limite declarado; ambas exigem a mesma autorização.

O manifest ox-ui atual é idêntico à base. Os hashes dos manifests do workspace conferem com a proveniência. As âncoras documentais estão presentes. O log sustenta HEAD, índice, refs remotas e perfil de verificação nos termos do script.

Os achados são:

| ID | Severidade | Evidência | Efeito |
|---|---|---|---|
| F-01 | **Baixa; bloqueia por condição obrigatória** | [kit.rs:990](/tmp/claude-1000/s/722254500643/scratchpad/verificador-r18/material/ox-ui/desktop/kit.rs:990), [contrato.md:75](/tmp/claude-1000/s/722254500643/scratchpad/verificador-r18/contrato.md:75) | AC-08 exige busca sem ocorrências; existe construção de cor fora das exceções. A adaptação registrada explica a mistura, mas o critério não a excepciona. |
| F-02 | **Baixa; diagnóstico** | [restricoes.py:436](/tmp/claude-1000/s/722254500643/scratchpad/verificador-r18/material/tools/restricoes.py:436), [restricoes.log:14](/tmp/claude-1000/s/722254500643/scratchpad/verificador-r18/logs/restricoes.log:14) | O script imprime “reversão parcial autorizada” para toda a lista autorizada, incluindo regiões classificadas como reescritas. Os totais e a lista de reescritos estão corretos; essas linhas INFO não representam as 15 parciais efetivamente detectadas. |

A cobertura inclui as 39 capturas, os oito pares visuais principais, os estados especiais de foco solicitados por inspeção de código, a origem dos dados e a comparação dos 19 arquivos preexistentes. Não encontrei reversão não autorizada nos bytes fornecidos.

Permanecem estes limites de evidência:

- Não executei sessão nativa ou testes Rust. Estados transitórios de erro, fechamento e histórico foram examinados no código e nos testes registrados.
- O pacote não contém os arquivos originais do tar/diff-base para eu recalcular todos os hashes de integridade; esse ponto depende do log recebido.
- Fora do instantâneo, o script usa `mtime`; isso não equivale a comparação histórica de conteúdo.
- Índice vazio e HEAD atual não provam ausência de ações temporárias posteriormente desfeitas. Reflogs e registros locais também têm alcance limitado.
- Remedição F0/Q08 e publicação não são demonstráveis pelo repositório, como o próprio script declara.
- A seção final de encerramento do registro não integra este pacote; seu preenchimento permanece **UNVERIFIED**.