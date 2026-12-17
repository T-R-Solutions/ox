**Parecer da rodada: REJECTED.** AC-01…AC-08 estão APPROVED pelo material examinado. AC-09 está REJECTED: há remoção de uma adição preexistente além das quatro exceções autorizadas, e `restricoes.py` não a reprova.

Trabalhei exclusivamente neste diretório, sem rede, compilação ou alterações. Examinei as 39 capturas nativas, os nove renders pertinentes, fontes, logs e comparações HEAD/base/atual.

**Matriz pedido → critério → observação**

| Parte do pedido / especificação | Critério | Observação própria |
|---|---|---|
| S01, S12 e seis páginas de S13/S14 iguais ao canvas; REQ-02 | AC-01 | Composição, regiões, textos, proporções e ícones correspondem, consideradas as adaptações registradas. |
| Chrome: título, dez menus, ferramentas, trilho, abas e status; REQ-01 | AC-02 | Dimensões e sequência conferem no código e nas capturas de Plugins e Tarefas. |
| Somente dados reais ou indisponibilidade justificada; REQ-03 | AC-03 | Fixture condicionado ao modo de demonstração; estados reais explicam ausência de agentes, plugins, sessões e métricas. |
| Demonstração explícita, separada e sem histórico; REQ-04 | AC-04 | Predicado exato `OX_DEMO=1`, rótulos e bloqueios de histórico, abertura, criação e execução. |
| S02, painel, três temas e largura mínima; REQ-05 | AC-05 | Capturas legíveis; adaptação de painéis e rolagem preserva acesso ao conteúdo. |
| Teclado e destinos preservados; REQ-06 | AC-06 | Ordem e disponibilidade conferem nos estados solicitados; menus vazios têm guarda contra lista de foco vazia. |
| Geração, formatação, lint e testes; REQ-07 | AC-07 | Logs registram exit 0; testes nativos ignorados foram distinguidos dos executados. |
| Cores de tokens/arte do canvas e SVG sem texto; REQ-08 | AC-08 | Geração reproduz exatamente tokens e 110 símbolos; nenhuma cor literal funcional indevida encontrada. |
| Preservação, escopo, dependências, ações proibidas e documentos; REQ-09 | AC-09 | Manifests e âncoras sustentados; preservação falha no caso de `Activation::Focus`. |
| Analisar e refazer até corresponder ao pedido | AC-01, AC-02, AC-05 e regra de conclusão | A revisão visual foi realizada; AC-09 rejeitado impede declarar conclusão. |

Não identifiquei requisito original sem critério correspondente. Há limites de evidência em partes de AC-09, discriminados abaixo.

**Achados**

1. **Média — reversão preexistente adicional, fora da exceção contratual.**

   O [contrato.md:38](/tmp/claude-1000/s/722254500643/scratchpad/verificador-r10/contrato.md:38) autoriza exatamente: remover `glyphs.rs`, `panes.rs`, `mod glyphs;` e o campo `hover`.

   A variante `Activation::Focus(bool)` também era uma adição preexistente: está na [base de hint.rs:20](/tmp/claude-1000/s/722254500643/scratchpad/verificador-r10/material/preexistentes/base/application/crates/ox-ui/src/desktop/hint.rs:20), não existia no HEAD e desapareceu do [hint.rs atual:18](/tmp/claude-1000/s/722254500643/scratchpad/verificador-r10/material/ox-ui/desktop/hint.rs:18).

   A descrição em [restricoes.py:209](/tmp/claude-1000/s/722254500643/scratchpad/verificador-r10/material/tools/restricoes.py:209) acrescenta essa remoção à justificativa do campo `hover`, mas o contrato não amplia a autorização dessa forma. **Afeta AC-09.**

2. **Média — falso aceite no gate de preservação.**

   O [classificador:167](/tmp/claude-1000/s/722254500643/scratchpad/verificador-r10/material/tools/restricoes.py:167) acompanha blocos de diferenças. A remoção de `Focus(bool)` fica dentro do bloco preexistente iniciado na linha 8 e recebe **“reescrito”**, enquanto apenas o campo `hover` recebe **“revertido”**.

   O gate [restricoes.py:236](/tmp/claude-1000/s/722254500643/scratchpad/verificador-r10/material/tools/restricoes.py:236) verifica somente os trechos classificados como revertidos. Assim, aceita o material apesar da remoção adicional. A afirmação “exatamente as autorizadas” em [restricoes.log:8](/tmp/claude-1000/s/722254500643/scratchpad/verificador-r10/logs/restricoes.log:8) não é sustentada pelos bytes. **Afeta AC-09.**

**Estados e evidências por AC**

| AC | Estado | Método e inputs | Observado versus esperado |
|---|---|---|---|
| **AC-01** | **APPROVED** | Inspeção visual das capturas demo de S01, S12 e seis páginas de S13, confrontadas com `Main`, `Plugins` e `Cfg*` em `oraculo/render/` e respectivos HTMLs; consulta a `adaptacoes-e-capturas.md`. Visualização sem comando de compilação; exit não aplicável. | Regiões, hierarquia, geometria, textos e marcas correspondem. Diferenças de gráficos decorrem das animações documentadas; atalhos reais, preferências existentes, assinatura, foco e rótulo demo são adaptações registradas. Nenhum achado visual médio ou superior. |
| **AC-02** | **APPROVED** | Código `chrome.rs`, `dock.rs`, `views.rs`; capturas de S12 com/sem painel e Tarefas; oráculos Plugins/Tarefas. Inspeção por `nl -ba` e imagens. | Título 38, ferramentas 34, abas 30 e trilho 46, com réguas/bordas previstas; dez menus na sequência pedida, status escuro e configurações no pé do trilho. Mesmo chrome compartilhado pelas superfícies da bancada. |
| **AC-03** | **APPROVED** | Inspeção das views, `demo.rs`, `project_facts.rs`, `project_store.rs`, capturas reais e testes registrados em `logs/test.log` — exit 0. | Não encontrei valor fictício do fixture alcançável no modo real. Recentes, fixação e abertura vêm do histórico; linguagens/tamanhos e branch vêm da leitura. Integrações ausentes apresentam motivo. Arquivos embutidos do editor têm origem real explicitada e não se apresentam como arquivos do projeto. |
| **AC-04** | **APPROVED** | Inspeção de inicialização, guardas e rótulos; capturas demo; testes de separação em `desktop.rs`; `logs/test.log` — exit 0. | `demo::requested()` exige valor exatamente `"1"`. Histórico retorna antes de iniciar IO. Abertura, criação, seletor e execução recusam demonstração antes de iniciar trabalho real. Rótulos aparecem no título, rodapés da entrada/bancada e cabeçalho de Configurações. |
| **AC-05** | **APPROVED** | Todas as capturas de S02, S12/painel, temas Escuro/Alto contraste e as seis capturas a 1024×768; código de layout e log de contraste — exit 0. | Campos, botões e painéis mantêm a linguagem do canvas. Não observei sobreposição ou texto necessário ilegível. Conteúdo além da altura disponível usa rolagem; em largura mínima, Plugin Host e sugestões são reorganizados. |
| **AC-06** | **APPROVED** | Confronto entre `controls()`, predicados das views e despacho de mensagens; testes pertinentes em `desktop.rs` e `logs/test.log` — exit 0. | Correspondência entre controles operáveis e foco nos estados solicitados; filtros antes dos avisos/linhas; paleta em Fechar → pesquisa → resultados. Destinos permanecem disponíveis pela navegação/paleta/menus. Lista vazia de menu não produz módulo por zero nem subtração inválida. |
| **AC-07** | **APPROVED** | Leitura crítica de `fmt.log`, `clippy.log`, `test.log`, `build-design.log`; comandos abaixo, todos exit 0. | Checks exigidos concluídos sem falhas registradas. O clippy executado inclui os grupos estritos do projeto. A aprovação não transforma testes nativos ignorados em testes executados. |
| **AC-08** | **APPROVED** | Busca de cores, inspeção das funções de desenho, geração em memória usando os fontes fornecidos e análise XML dos SVGs; `canvas-icons.log` e `build-design.log` — exit 0. | Tokens gerados iguais byte a byte; 110 símbolos gerados iguais ao arquivo entregue; nenhuma tag textual nos símbolos ou nos dois SVGs da assinatura. Ocorrências hexadecimais restantes na busca são comentários ou formatação de cores provenientes da paleta. |
| **AC-09** | **REJECTED** | Inspeção de `restricoes.py`, saída bruta, manifests, proveniência, documentos e bytes HEAD/base/atual; execução isolada do classificador em memória — exit 0. Log original do gate — exit 0. | Manifests e âncoras conferem, mas o gate permite a remoção adicional de `Focus(bool)`. O esperado é preservar toda edição preexistente exceto as quatro expressamente autorizadas. Os achados acima impedem aprovação. |

**Conferências específicas solicitadas**

| Ponto | Resultado e evidência |
|---|---|
| **(a) Dados fictícios sem demonstração** | Nenhum vazamento identificado. S12 e as seis páginas reais de S13 mostram estados honestos; `review_view()` também separa o diff demonstrativo. |
| **(b), (c4), (c6), (c7) Mouse ↔ foco em S01/S02** | `project_available()` é compartilhado pelos controles dependentes e pela lista de foco. Plugins do cabeçalho e Cancelar de S02 usam seus próprios predicados idênticos entre view e foco. Avisos, confirmação, inspeção e ações de histórico seguem a mesma disponibilidade. Referências centrais: `desktop.rs:580`, `:1107`, `:1168`; `start.rs:883`; `views.rs:432`. |
| **Busca de Plugins** | Campo incluído em `plugin_controls()` e tratado como entrada de texto na transferência de foco: `plugins.rs:44`, `desktop.rs:1908`. |
| **Filtros de S01** | Sem histórico, filtro textual e filtro de linguagem ficam indisponíveis e fora de Tab. Filtro residual pode ser limpo quando há recentes; durante operação de histórico ambos ficam indisponíveis. `desktop.rs:585`; `start.rs:694`. |
| **Aviso de histórico** | Ordem: filtros → tentar novamente/redefinir → confirmação → linhas. Confere com a disposição renderizada: `desktop.rs:1173`. |
| **(c3) Demonstração em pasta real** | Abertura/criação bloqueadas em `desktop.rs:757`; seletor em `:1292`; execução em `:1342`. Essas guardas antecedem os workers e efeitos correspondentes. |
| **(c3) Tab/Shift+Tab em menu sem ações** | Guarda explícita de `controls.is_empty()` em `desktop.rs:1889`; teste específico em `:3935`. |
| **(c4), (c5), (c7) Leitura parcial** | Falhas de diretório, entrada, tipo, nome não UTF-8 e tamanho marcam `unreadable`; limites marcam `limited`. Não há conversão de erro de tamanho em zero. Causas são apresentadas separadamente ou juntas, inclusive sem linguagens: `project_facts.rs:166`, `:180`, `:185`, `:191`, `:212`; `start.rs:34`, `:1493`. |
| **Entradas deliberadamente excluídas** | Links, diretórios ocultos/de build e extensões não reconhecidas pertencem às exclusões documentadas da leitura; não são confundidos com erro de leitura. |
| **(c10) Inspeção pelo ponteiro** | Registro de `on_enter` condicionado à disponibilidade das linhas, com guarda adicional no despacho real: `start.rs:1023`, `desktop.rs:1608`. |
| **(c10) Paleta** | Ordem explícita Fechar, pesquisa, resultados: `desktop.rs:977`, correspondente a `views.rs:1203`. |
| **(c11) Ferramentas sem ação** | No modo real, comandos usam apresentação rebaixada e hint com motivo; combos Perfil/alvo ficam rebaixados, sem borda e com motivo. `chrome.rs:760`, `:815`, `:867`, `:911`. |
| **(c8)–(c12) Preservação e exceções** | **Não atendidos integralmente.** As quatro reversões contabilizadas existem, porém o desaparecimento adicional de `Focus(bool)` escapa como “reescrito”. |

**Comparação em três vias**

Executei apenas as funções `pre_hunks()` e `classify()`, extraídas por AST, sem executar `main()`, Git ou o gate completo.

Nos **16 arquivos do recorte fornecido**, obtive:

- 97 trechos mantidos;
- 75 reescritos;
- quatro classificados como revertidos: `glyphs.rs:1`, `panes.rs:1`, `desktop.rs:19` e `hint.rs:39`.

O log integral informa 19 arquivos e 162 trechos mantidos. O pacote recorta os arquivos preexistentes alterados pela task; portanto, essa diferença de população não foi tratada como falha.

Os casos simples de acréscimo integralmente desfeito e exclusão integralmente desfeita recebem “revertido”. Contudo:

| HEAD → base → atual | Classificação observada | Limite demonstrado |
|---|---|---|
| `A,X,Y,B` → `A,B` → `A,X,B` | `reescrito` | Uma exclusão preexistente parcialmente desfeita escapa da lista de reversões. |
| Base real de `hint.rs`, removendo somente `Focus(bool)` | `reescrito` no bloco iniciado em 8 | A remoção adicional concreta também escapa. |

Logo, o script reconhece reversões integrais simples, mas **não demonstra que somente as quatro exceções contratuais foram aceitas**.

**Comandos e exits**

Os seguintes comandos constam dos logs fornecidos; não os reexecutei:

| Comando registrado | Input | Exit |
|---|---|---:|
| `cargo fmt --all --check` | `logs/fmt.log` | 0 |
| `env CLIPPY_CONF_DIR=~/Projetos/ox/scripts/config/native/clippy cargo clippy --workspace --all-targets --locked --offline -- -W clippy::all -W clippy::pedantic -W clippy::nursery -W clippy::cargo -D warnings` | `logs/clippy.log` | 0 |
| `cargo test --workspace --locked --offline` | `logs/test.log` | 0 |
| `python3 tools/build_design.py --check` | `logs/build-design.log` | 0 |
| `python3 tools/check_contrast.py` | `logs/contrast.log` | 0 |
| `python3 tools/build_canvas_icons.py --check` | `logs/canvas-icons.log` | 0 |
| `python3 sdd/tasks/REDESIGN-CANVAS-20261212/verificacao/restricoes.py` | `logs/restricoes.log` | 0 |
| `python3 sdd/tools/validate.py --root . --task REDESIGN-CANVAS-20261212 --matrix` | `logs/sdd-matrix.log` | 0 |

Observações próprias adicionais, executadas com `python3 -B - <<'PY' … PY`, todas com **exit 0**: comparação dos geradores em memória, análise XML, hashes/manifests, dimensões PNG e classificação HEAD/base/atual. A comparação do manifest ox-ui com a base foi byte a byte; os hashes dos manifests atuais coincidem com `proveniencia.txt`.

**Cobertura e lacunas**

- A cobertura visual inclui **11 capturas demo, 22 reais a 1600×1000 e seis reais a 1024×768**. Não identifiquei achado visual médio ou superior.
- Os logs mostram **106 testes ox-ui aprovados**. Os **11 ensaios nativos** de `ox-app/tests/desktop.rs` estão ignorados no comando padrão; as imagens foram examinadas como evidência visual independente, sem atribuir execução desses testes ao log do workspace.
- Não há neste pacote o repositório completo nem o arquivo integral do instantâneo. Assim, os números de arquivos fora do escopo, integridade do arquivo compactado, índice e reflogs dependem do log fornecido e da proveniência.
- O script declara limites de **mtime** para preservação fora do instantâneo e ausência de julgamento semântico das reescritas. Também declara que publicação e remedição F0/Q08 não são integralmente observáveis localmente.
- Publicação, remedição e ausência histórica de ações posteriormente desfeitas permanecem **UNVERIFIED como subafirmações**. HEAD atual igual e índice vazio comprovam estado atual, sem provar toda a sequência histórica.
- Não houve nova execução nativa nem medição antes/depois do arquivo de recentes nesta observação; a separação da demonstração foi sustentada pelo fluxo de código, testes registrados e rótulos capturados.