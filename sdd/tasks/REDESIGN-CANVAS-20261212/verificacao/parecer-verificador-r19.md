**Parecer global: INCONCLUSIVE.** AC-01 a AC-08 estão **APPROVED**. AC-09 permanece **INCONCLUSIVE** por uma falha reproduzível no verificador de escopo. Não constatei reversão não autorizada nos 19 arquivos preexistentes fornecidos.

Trabalhei somente no pacote, sem rede, edição ou compilação do projeto. Examinei as 39 capturas nativas e comparei as superfícies pertinentes com nove renders do canvas.

**Matriz pedido → critério → observação**

| Parte do pedido / especificação | Critério | Observação |
|---|---|---|
| Refazer S01, Plugins e seis páginas de Configurações conforme o canvas; REQ-02 | AC-01 | Regiões, ordem, textos, ícones e proporções correspondem, consideradas as adaptações registradas. |
| Chrome: título, dez menus, ferramentas, trilho, abas e status; REQ-01 | AC-02, AC-06 | Composição conferida nas capturas e dimensões confirmadas no código; destinos continuam disponíveis. |
| Nenhuma informação fictícia no uso normal; REQ-03 | AC-03 | Dados do canvas condicionados à demonstração; demais superfícies mostram dados reais, fontes embutidas identificadas ou indisponibilidade com motivo. |
| Demonstração explícita, separada e rotulada; REQ-04 | AC-04 | Ativação exige exatamente `OX_DEMO=1`; histórico e operações em pastas reais são bloqueados; rótulo nas superfícies. |
| S02, painel de ferramentas, três temas e largura mínima; REQ-05 | AC-05 | Estrutura e legibilidade conferidas; conteúdo longo usa rolagem. |
| Teclado, ordem visual e alcance; REQ-06 | AC-06 | Predicados de disponibilidade correspondem aos controles operáveis nos estados examinados. |
| Geração, formatação, lint e testes; REQ-07 | AC-07 | Logs apresentam exit 0; ensaios X11 estão ignorados no teste comum do workspace. |
| Cores por tokens e arte do canvas; SVG sem texto; REQ-08 | AC-08 | Busca sem ocorrências proibidas; geração reproduz exatamente os arquivos entregues. |
| Preservação, dependências, escopo, ações vedadas e documentos; REQ-09 | AC-09 | Preservação e manifest do ox-ui conferidos; o gate aceita indevidamente nomes que apenas começam com um arquivo autorizado. |
| Analisar e refazer até corresponder | AC-01, AC-02, AC-05 | A comparação independente atende à análise final solicitada. Não encontrei requisito funcional ou visual do pedido sem critério. |

**Comandos e exits**

Os comandos abaixo constam dos logs fornecidos; não os reexecutei no repositório original.

| Log | Comando registrado | Exit |
|---|---|---:|
| `build-design.log` | `python3 tools/build_design.py --check` | 0 |
| `fmt.log` | `cargo fmt --all --check` | 0 |
| `clippy.log` | `env CLIPPY_CONF_DIR=~/Projetos/ox/scripts/config/native/clippy cargo clippy --workspace --all-targets --locked --offline -- -W clippy::all -W clippy::pedantic -W clippy::nursery -W clippy::cargo -D warnings` | 0 |
| `test.log` | `cargo test --workspace --locked --offline` | 0 |
| `contrast.log` | `python3 tools/check_contrast.py` | 0 |
| `canvas-icons.log` | `python3 tools/build_canvas_icons.py --check` | 0 |
| `restricoes.log` | `python3 sdd/tasks/REDESIGN-CANVAS-20261212/verificacao/restricoes.py` | 0 |
| `sdd-matrix.log` | `python3 sdd/tools/validate.py --root . --task REDESIGN-CANVAS-20261212 --matrix` | 0 |

Observações próprias executadas somente sobre o pacote:

| Comando / operação | Resultado | Exit |
|---|---|---:|
| `rg -n 'from_rgb\|from_rgba\|Color::new\|#[0-9a-fA-F]{3,8}\b' material/ox-ui/desktop.rs material/ox-ui/desktop --glob '*.rs' --glob '!canvas_icons.rs'` | Nenhuma ocorrência | 1¹ |
| `rg -n '<(text\|tspan)\b' material/identity material/ox-ui/desktop/canvas_icons.rs` | Nenhuma ocorrência | 1¹ |
| `python3 -B -` — geração em memória com os geradores fornecidos | Tokens e 110 símbolos reproduzem exatamente os arquivos entregues | 0 |
| `python3 -B -` — classificação dos bytes HEAD/base/atual e comparação das autorizações | Totais iguais ao log; nenhuma autorização faltante ou excedente | 0 |
| `python3 -B -` — 12 casos adicionais em bytes | Casos de preservação, perda, restauração, reescrita, espaços, linhas vazias, CRLF, LF final e bytes não UTF-8 passaram | 0 |
| `python3 -B -` — preservação de `hint.rs` | Todas as linhas da base preservadas na ordem; nove linhas acrescentadas | 0 |
| `cmp` entre base e atual de `examples/f0_measure.rs` | Arquivos idênticos | 0 |
| `python3 -B -` — predicado de escopo extraído do script | Aceita `desktop.rs.extra`, indevidamente | 0 |

¹ Em `rg`, exit 1 significa ausência de correspondências.

**AC-01 — APPROVED**

Método: comparação visual por região, na mesma largura, confrontando capturas, renders, fontes HTML e adaptações.

Inputs: `oraculo/render/{Main,Plugins,CfgGeral,CfgTeclado,CfgModelos,CfgAgentes,CfgPermissoes,CfgVerificacao}.png`, respectivos `.dc.html`, capturas correspondentes de `capturas/demo-1600x1000/` e `adaptacoes-e-capturas.md`. Inspeção de imagem não tem exit de processo.

Observado: S01 conserva cabeçalho, faixa de boas-vindas, grade agrupada e inspetor; S12 conserva as três regiões e suas subdivisões; as seis páginas de S13 conservam árvore, hierarquia, tabelas e formulários. As diferenças de assinatura, atalhos reais, opções efetivamente disponíveis, foco, rótulo de demonstração e gráficos já estabilizados estão registradas.

Esperado: correspondência ao canvas, salvo adaptações documentadas, sem achado médio ou superior. Não identifiquei divergência visual nessa severidade.

**AC-02 — APPROVED**

Método: comparação do chrome em Plugins, Plugins com painel e Tarefas; inspeção das constantes e da composição compartilhada.

Inputs: `oraculo/render/{Plugins,Tarefas}.png`, capturas `*-s12.png`, `*-s12-dock.png`, `*-tarefas.png`, `chrome.rs` e `dock.rs`.

Observado: título 38, ferramentas 34, trilho 46 e abas 30, com réguas separadas. Ordem dos dez menus e controles compatível com o canvas; status escuro preservado. Evidências: `material/ox-ui/desktop/chrome.rs:18` e `material/ox-ui/desktop/dock.rs:93`.

Esperado: medidas e composição do canvas em todas as superfícies da bancada. A implementação compartilha esses componentes.

**AC-03 — APPROVED**

Método: inspeção dos caminhos de renderização e origem dos valores, confrontada com capturas reais e testes registrados.

Inputs: `desktop.rs`, `start.rs`, `plugins.rs`, `settings.rs`, `views.rs`, `project_facts.rs`, `project_store.rs`, `shell.rs`, `workbench.rs`, capturas reais e `logs/test.log`.

Observado:

- Sem demonstração, Plugins, provedores, agentes, sessões, consumo, regras e permissões não recebem os valores do canvas.
- Datas e fixação vêm do histórico; branch e linguagens vêm da leitura limitada.
- Editor mostra fontes efetivamente embutidas e identificadas como referência. O mapa documental identifica sua origem nos manifests; não afirma representar o projeto aberto.
- Revisão fictícia depende de `self.demo` (`material/ox-ui/desktop/views.rs:895`).
- Falhas ao ler diretório, entrada, tipo, metadados ou nome não UTF-8 marcam `unreadable`; não se convertem em tamanho zero (`material/ox-ui/desktop/project_facts.rs:166`, `:180`, `:185`, `:191`, `:212`).
- Limite e ilegibilidade são causas separadas. A mensagem distingue limite, entradas ilegíveis ou ambos, inclusive quando nenhuma linguagem foi encontrada (`material/ox-ui/desktop/start.rs:34`, `:1493`).
- Leituras de HEAD e do histórico propagam erro; não fabricam resultado vazio para erro de leitura.

Esperado: informação real ou estado vazio/indisponível com motivo. Atendido nos caminhos examinados. Exclusões deliberadas da política de varredura — como diretórios de build e links — não foram confundidas com falhas de leitura.

**AC-04 — APPROVED**

Método: rastreamento da inicialização, persistência, operações de domínio e composição dos rótulos; conferência dos testes e capturas.

Inputs: `demo.rs`, `desktop.rs`, `start.rs`, `chrome.rs`, `settings.rs`, capturas de demonstração e `logs/test.log`.

Observado:

- O único predicado de ativação exige igualdade com `"1"` (`material/ox-ui/desktop/demo.rs:9`), usado pela inicialização em `desktop.rs:619`.
- Histórico retorna antes de qualquer leitura ou escrita na demonstração (`desktop.rs:631`).
- Abrir/criar projeto e escolher pasta retornam antes do trabalho real (`desktop.rs:753`, `:1288`); executar/verificar também é bloqueado em `desktop.rs:1341`.
- O rótulo aparece no rodapé de entrada, status da bancada e cabeçalho de Configurações; o título também incorpora a indicação.
- Os testes correspondentes constam como aprovados no log.

Esperado: fixture exclusivamente explícito, rótulo visível e histórico intocado. A inspeção não encontrou caminho alcançável que permita à demonstração abrir, criar ou executar numa pasta real.

**AC-05 — APPROVED**

Método: revisão visual das capturas reais nos três temas e das seis cenas mínimas, com inspeção do layout responsivo e do log de contraste.

Inputs: todas as capturas pertinentes de `real-1600x1000/` e `real-1024x768/`, S02 e painel em demonstração, `DESIGN.md`, adaptações e `logs/contrast.log`.

Observado: S02 utiliza o cabeçalho de entrada e os campos da linguagem do canvas. Painel de ferramentas mantém abas e estados vazios com motivo. A 1024×768, Plugins reorganiza os painéis; Configurações e o inspetor usam rolagem. Não identifiquei sobreposição ou truncamento sem acesso ao conteúdo. Temas Escuro e Alto contraste permanecem legíveis nas cenas fornecidas.

Esperado: linguagem consistente, legibilidade e conteúdo alcançável na largura mínima. Atendido.

**AC-06 — APPROVED**

Método: cruzamento entre `controls()`, callbacks de mouse, predicados de disponibilidade e ordem renderizada; inspeção dos testes aprovados.

Inputs: `desktop.rs`, `start.rs`, `views.rs`, `plugins.rs`, `settings.rs`, `chrome.rs`, `dock.rs`, `workbench.rs` e `logs/test.log`.

Observado:

- S01 usa os mesmos predicados para habilitar filtros e incluí-los no foco (`desktop.rs:585`, `:590`; `start.rs:694`, `:746`).
- Sem recentes, filtros ficam indisponíveis e fora da ordem. Com filtro de linguagem residual e recentes presentes, o controle continua alcançável para limpar a seleção.
- Em operação, fechamento ou atividade do histórico, controles de projeto são retirados e desabilitados de forma correspondente.
- S02 mantém correspondência entre campos, Escolher, Criar e Cancelar e sua ordem de foco (`desktop.rs:1107`; `views.rs:432`).
- Confirmação de redefinição inclui os dois controles somente enquanto visíveis; Cancelar usa o mesmo predicado de disponibilidade.
- Em S01, filtros precedem avisos de histórico, confirmação e linhas (`desktop.rs:1172`).
- Hover das linhas só é conectado enquanto elas participam da ordem de foco (`start.rs:1023`).
- Busca de Plugins participa do foco também no modo real; linhas filtradas deixam a ordem (`plugins.rs:44`).
- Paleta percorre **Fechar → pesquisa → resultados** (`desktop.rs:977`).
- Tab e Shift+Tab retornam com segurança quando o menu não tem ações (`desktop.rs:1887`); as setas também verificam lista vazia.
- Os 27 destinos permanecem disponíveis pela composição de menus, explorador e paleta.

Esperado: controles operáveis acessíveis pelo teclado, ordem visual e destinos preservados. Atendido por inspeção e pelos resultados registrados; não houve nova jornada interativa nesta verificação.

**AC-07 — APPROVED**

Método: inspeção dos comandos, resultados e exits dos logs.

Inputs: `logs/{build-design,fmt,clippy,test}.log`.

Observado: geração, fmt, clippy estrito e testes terminam em exit 0. Para `ox-ui`, o resultado principal é **106 aprovados, nenhum falho e um ignorado** (`logs/test.log:292`). Os 11 ensaios gráficos de `ox-app` foram ignorados no comando comum.

Esperado: checks do workspace aprovados. Atendido. O exit 0 não foi tratado como execução dos ensaios gráficos ignorados.

**AC-08 — APPROVED**

Método: busca própria de cores literais e texto SVG; reprodução em memória dos geradores; inspeção da aplicação das cores.

Inputs: fontes de `material/ox-ui/`, `tokens.json`, `tokens.rs`, `canvas_icons.rs`, `identity/*.svg`, geradores, fontes do canvas e logs correspondentes.

Observado: nenhuma ocorrência proibida na busca; transparência é usada para ausência de tinta. `tokens.json` gera exatamente `tokens.rs`; os 110 símbolos arquivados geram exatamente `canvas_icons.rs`. SVGs não contêm `<text>` ou `<tspan>`. Ícones monocromáticos recebem a cor por papel; arte multicolorida conserva as cores do canvas (`material/ox-ui/desktop/kit.rs:47`).

Esperado: cores originadas dos tokens ou da arte permitida, sem texto SVG. Atendido.

**AC-09 — INCONCLUSIVE**

Método: inspeção do script e log; comparação em bytes dos 19 arquivos preexistentes; execução isolada do classificador e do predicado de escopo; conferência de manifests, hashes e documentos.

Inputs: `material/tools/restricoes.py`, listas autorizadas, `material/preexistentes/{head,base,atual}/`, manifests, proveniência, documentos e `logs/restricoes.log`.

A parte de preservação foi sustentada pelos bytes:

| Classificação | Trechos |
|---|---:|
| Mantidos | 165 |
| Preservados com acréscimos | 18 |
| Reescritos | 40 |
| Revertidos em parte | 15 |
| Revertidos ao HEAD | 3 |

As três reversões totais correspondem a `glyphs.rs`, `panes.rs` e `mod glyphs;`. A quarta exceção original, relativa a `hint.rs`, foi retirada pelo esclarecimento posterior do contrato. **`hint.rs` preserva integralmente todas as linhas da base, inclusive terminadores, e acrescenta nove linhas.**

Os 15 trechos classificados atualmente como reversão parcial são:

| Arquivo, relativo a `application/crates/` | Linhas da base |
|---|---|
| `ox-app/tests/desktop.rs` | 1444 |
| `ox-ui/src/desktop.rs` | 577, 1033, 1099, 1119 |
| `ox-ui/src/desktop/charts.rs` | 1 |
| `ox-ui/src/desktop/chrome.rs` | 52, 509 |
| `ox-ui/src/desktop/plugins.rs` | 1 |
| `ox-ui/src/desktop/settings.rs` | 1 |
| `ox-ui/src/desktop/start.rs` | 1 |
| `ox-ui/src/desktop/views.rs` | 403, 443, 527, 1211 |

As listas efetivas coincidem com as autorizações vigentes: três reversões totais e **55 trechos alterados** — 15 pontos iniciais, mais um da rodada 13 e 39 da rodada 14. Não há autorização obsoleta ou alteração não autorizada nesse conjunto.

A comparação usa bytes com terminadores, sem normalização. Para trechos com linhas acrescentadas, a dispensa exige apenas inserções na janela; para exclusões preexistentes, impede reinserir linhas retiradas. Perdas ou restaurações agrupadas com mudanças vizinhas deixam de ser dispensadas. Evidência: `material/tools/restricoes.py:199`, `:251`, `:405`, `:419`. Os rótulos textuais não constituem julgamento semântico; reescrita e reversão parcial exigem igualmente autorização.

Também conferem o manifest do ox-ui contra a base, os quatro hashes da proveniência e as âncoras documentais. `f0_measure.rs` permanece idêntico à base.

**Achado F-01 — severidade média: o gate de escopo aceita arquivos não autorizados.**

Evidência: [restricoes.py:29](/tmp/claude-1000/s/722254500643/scratchpad/verificador-r19/material/tools/restricoes.py:29), [restricoes.py:135](/tmp/claude-1000/s/722254500643/scratchpad/verificador-r19/material/tools/restricoes.py:135) e a mesma lógica para remoções em `:148`.

Observado na execução isolada do predicado:

```text
application/crates/ox-app/tests/desktop.rs.extra → aceito
application/tools/check_contrast.py.extra      → aceito
application/tools/build_canvas_icons.py.extra  → aceito
```

Esperado: arquivos autorizados individualmente devem corresponder ao nome exato; somente diretórios autorizados devem aceitar descendentes.

Impacto: o PASS de escopo pode conter falsos positivos. O log informa 1042 caminhos alterados sem enumerá-los, e o pacote não contém esse inventário completo. **Não há evidência de que esses caminhos exemplificados existam na entrega**, mas também não é possível excluir essa classe de alteração usando o material disponível. Por isso, a preservação examinada está sustentada, enquanto o aceite integral de AC-09 permanece inconclusivo.

**Cobertura e lacunas**

Não identifiquei achado visual médio ou superior, vazamento do fixture para o modo real, operação real permitida na demonstração ou reversão não autorizada nos bytes fornecidos.

Permanecem estes limites:

- Para resolver F-01, falta o inventário completo dos caminhos alterados/removidos, confrontado com nomes exatos e diretórios autorizados, ou saída de um gate corrigido.
- O arquivo integral do instantâneo-base, o índice e o repositório original não estão no pacote; a auditoria global desses estados depende do log fornecido.
- Fora do instantâneo, o script usa `mtime` como aproximação de preservação (`restricoes.py:87`). Isso não equivale a comparação histórica de conteúdo.
- HEAD atual, índice vazio e reflogs demonstram estados e rastros locais; não demonstram ausência histórica de toda operação possível.
- O próprio script declara publicação não observável e ausência de rastro próprio para remedição F0/Q08 (`restricoes.py:8`).
- Há capturas e código dos ensaios nativos, mas não um log bruto separado de sua execução nesta rodada. As capturas sustentam a observação visual; os testes ignorados não acrescentam prova de execução nativa.