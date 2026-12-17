**Parecer: aceite impedido nesta rodada.** AC-02 e AC-09 estão **REJECTED**; os outros sete critérios estão **APPROVED**, nos limites da evidência fornecida.

Examinei os arquivos exclusivamente deste diretório, incluindo as 39 capturas nativas. Não compilei, não executei o aplicativo, não alterei arquivos e não usei rede. As aprovações de comportamento combinam inspeção própria do código com os resultados registrados; não representam uma nova execução nativa.

A matriz pedido → critério → observação é:

| Parte do pedido | Requisito / critério | Observação |
|---|---|---|
| Reproduzir S01 e S12 | REQ-02 / AC-01 | Regiões, composição, textos e proporções correspondem ao canvas, consideradas as adaptações registradas. |
| Reproduzir as seis páginas de S13/S14 | REQ-02 / AC-01 | Todas comparadas individualmente; diferenças principais estão registradas como adaptações. |
| Chrome com menus, ferramentas, trilho, abas e status | REQ-01 / AC-02 | Geometria e ordem conferem. Dois seletores sem ação não explicam sua indisponibilidade — achado F1. |
| Dados reais ou estados honestamente indisponíveis | REQ-03 / AC-03 | Não encontrei vazamento dos valores fictícios do canvas para o modo real. Leitura parcial e indisponibilidade permanecem distintas de zero. |
| Demonstração explícita, separada e sem histórico | REQ-04 / AC-04 | Entrada condicionada exatamente a `OX_DEMO=1`, rótulos presentes e caminhos de efeitos reais bloqueados. |
| S02, painel e três temas, inclusive largura mínima | REQ-05 / AC-05 | Capturas examinadas sem sobreposição ou corte impeditivo; conteúdo excedente usa rolagem. |
| Teclado e alcance dos destinos | REQ-06 / AC-06 | Ordem e disponibilidade coerentes nos estados solicitados; paleta e menus tratados com segurança. |
| Geração, formatação, lint e testes | REQ-07 / AC-07 | Logs registram exit 0; os ensaios gráficos ignorados não foram considerados executados. |
| Tokens, arte do canvas e SVG sem texto | REQ-08 / AC-08 | Regeneração independente coincide; nenhuma cor literal executável encontrada fora das exceções; 112 SVGs sem elementos de texto. |
| Preservação, escopo, dependências e documentos | REQ-09 / AC-09 | Entregáveis e manifests sustentados. O script aceita quatro reversões mediante lista interna, contrariando a proibição literal — achado F2. |

Não identifiquei requisito funcional do pedido original sem AC correspondente. Existe, porém, uma divergência entre a restrição de preservação e o que o oráculo de AC-09 efetivamente aceita.

Os comandos registrados no pacote apresentam estes resultados:

| Evidência | Comando registrado | Exit |
|---|---|---:|
| `logs/build-design.log` | `python3 tools/build_design.py --check` | 0 |
| `logs/fmt.log` | `cargo fmt --all --check` | 0 |
| `logs/clippy.log` | `env CLIPPY_CONF_DIR=~/Projetos/ox/scripts/config/native/clippy cargo clippy --workspace --all-targets --locked --offline -- -W clippy::all -W clippy::pedantic -W clippy::nursery -W clippy::cargo -D warnings` | 0 |
| `logs/test.log` | `cargo test --workspace --locked --offline` | 0 |
| `logs/contrast.log` | `python3 tools/check_contrast.py` | 0 |
| `logs/canvas-icons.log` | `python3 tools/build_canvas_icons.py --check` | 0 |
| `logs/restricoes.log` | `python3 sdd/tasks/REDESIGN-CANVAS-20261212/verificacao/restricoes.py` | 0 |
| `logs/sdd-matrix.log` | `python3 sdd/tools/validate.py --root . --task REDESIGN-CANVAS-20261212 --matrix` | 0 |

Minha observação usou `rg`, `cat`, `sed`, `nl`, `head`, `tail` e `wc`, com exit 0. Executei também scripts somente em memória por `python3 -B -`, todos com exit 0, para:

- comparar a saída dos geradores com `tokens.rs` e `canvas_icons.rs`;
- analisar os SVGs, procurar cores literais e conferir hashes;
- executar isoladamente o classificador posicional sobre os três estados fornecidos;
- conferir dimensões das capturas e interpretar o log de contraste.

A abertura das imagens por `view_image` concluiu normalmente; essa ferramenta não fornece exit de processo. Não executei `restricoes.py` integralmente: ele depende do repositório original, ausente deste pacote.

**AC-01 — APPROVED.** Método: comparação visual independente, região por região, na mesma largura. Inputs: `oraculo/render/{Main,Plugins,CfgGeral,CfgTeclado,CfgModelos,CfgAgentes,CfgPermissoes,CfgVerificacao}.png`, respectivas fontes HTML e capturas de demonstração. Comandos: leitura e abertura das imagens; sem comando de build.

Esperado: composição, ordem, conteúdo, ícones, cores e proporções equivalentes, com diferenças limitadas às adaptações. Observado:

| Tela | Observação própria |
|---|---|
| S01 | Cabeçalho, boas-vindas, grade, grupos, inspetor e cartões nas posições esperadas. |
| S12 | Lista, detalhe e coluna lateral preservam a composição do canvas. |
| Geral | Aparência, densidade, destaque, animação, fontes e inicialização mantêm a hierarquia; opções reduzidas estão registradas. |
| Teclado | Mantém a estrutura da tabela; atalhos reais e retirada do conflito fictício são adaptações explícitas. |
| Modelos | Tabela, modelos por papel, limites e consumo preservados. |
| Agentes | Tabela e formulário do Implementador correspondem à referência. |
| Permissões | Aviso, matriz, regras e pedidos correspondem à composição. |
| Execução | Perfis, durações, evidência e execução mantêm a disposição esperada. |

Não identifiquei divergência visual média ou superior nessas oito comparações. Desconsiderei corretamente o preenchimento transitório dos gráficos nos renders do oráculo.

**AC-02 — REJECTED.** Método: inspeção do chrome compartilhado e comparação de S12 com/sem painel e Tarefas. Inputs: `desktop/chrome.rs`, `desktop/dock.rs`, `desktop/views.rs`, capturas correspondentes e oráculos Plugins/Tarefas. Comandos: inspeção textual, exit 0; abertura de imagens.

Esperado: alturas 38/34/30, trilho 46, status escuro e controles coerentes com o canvas e suas adaptações. Observado: as constantes de título, ferramentas e trilho conferem em `material/ox-ui/desktop/chrome.rs:18`; abas e status também correspondem visualmente. Entretanto, os seletores de perfil e plataforma permanecem contornados, com chevron e sem motivo de indisponibilidade, embora não tenham ação. Isso descumpre a adaptação 32. Ver F1.

**AC-03 — APPROVED.** Método: rastreamento dos ramos de demonstração e das fontes dos dados, inspeção das superfícies alcançáveis e leitura crítica dos testes registrados. Inputs: `desktop.rs`, `start.rs`, `project_facts.rs`, `project_store.rs`, `plugins.rs`, `settings.rs`, `views.rs`, `shell.rs`, `workbench.rs`, capturas reais e `logs/test.log`. Comandos: inspeção textual, exit 0; imagens abertas normalmente.

Esperado: nenhuma informação fictícia apresentada como dado do usuário; ausência e falha explicitadas. Observado:

- Recentes, fixação e acesso vêm do histórico; branch e linguagens vêm da leitura local.
- Agentes, provedores, plugins, consumo e sessões ficam vazios ou indisponíveis com explicação.
- O editor embutido informa sua origem no build e que não corresponde ao diretório selecionado (`views.rs:760`). O mapa documental também identifica sua origem nos manifests (`views.rs:807`). São fontes reais identificadas.
- Erros de diretório, entrada, tipo, tamanho e nome não UTF-8 marcam `unreadable`; limites marcam `limited` (`project_facts.rs:166`, `:180`, `:185`, `:191`, `:212`).
- Falha ao obter tamanho não acrescenta zero à distribuição. A leitura conserva os resultados disponíveis e informa que é parcial.
- `partial_reason()` distingue limite, entradas ilegíveis e ambas as causas (`start.rs:34`). A mensagem aparece também quando não há linguagens (`start.rs:1479`).
- Falha na leitura de HEAD resulta em branch indisponível, com motivo; não inventa uma branch nem um valor zero (`project_facts.rs:259`).

Os filtros intencionais de diretórios ocultos/build e as extensões não reconhecidas fazem parte do escopo declarado da varredura. A aprovação não equivale a uma varredura completa de toda pasta.

**AC-04 — APPROVED.** Método: inspeção da inicialização, das barreiras anteriores aos efeitos e dos rótulos, confrontada com testes registrados e capturas. Inputs: `demo.rs`, `desktop.rs`, `chrome.rs`, `start.rs`, `settings.rs`, `views.rs` e `logs/test.log`. Comandos: inspeção textual, exit 0; imagens abertas normalmente.

Esperado: fixture somente com `OX_DEMO=1`, identificação em todas as superfícies que o exibem e histórico intocado. Observado:

- `demo::requested()` exige exatamente `"1"` (`demo.rs:9`).
- A inicialização carrega essa condição; `history()` retorna antes de qualquer acesso ao armazenamento quando `demo` está ativo (`desktop.rs:619`, `:632`).
- Abrir/criar e escolher pasta retornam antes dos efeitos reais; executar também é bloqueado (`desktop.rs:753`, `:1288`, `:1341`).
- O rótulo aparece nos rodapés de S01/S02 e bancada e no cabeçalho de Configurações.
- Os testes registrados verificam isolamento do histórico, rótulos e recusa de pastas/execução.

Não há um diff externo do arquivo de recentes antes/depois da sessão nativa. A conclusão sobre ausência de gravação é sustentada pelas barreiras no código e pelos testes registrados.

**AC-05 — APPROVED.** Método: revisão visual das capturas em Claro, Escuro e Alto contraste e da matriz 1024×768. Inputs: os três diretórios de `capturas/`, `DESIGN.md`, adaptações e componentes de S02/painel. Comandos: abertura de imagens; conferência das dimensões por Python, exit 0.

Esperado: linguagem visual consistente e leitura sem corte ou sobreposição impeditiva. Observado: S02 mantém formulário legível; o painel usa abas e estados vazios coerentes; S12 reorganiza a coluna lateral na largura mínima. S13 usa rolagem para o conteúdo excedente e mantém o rodapé acessível. Os temas conservam contraste e distinção de foco nas capturas. O log registra **144 pares de contraste, zero falhas**, o que complementa, sem substituir, a observação visual.

**AC-06 — APPROVED.** Método: confronto próprio entre os predicados de ação dos widgets, `controls()`, despacho de mensagens e ordem visual; leitura crítica dos testes registrados. Inputs: `desktop.rs`, `start.rs`, `plugins.rs`, `settings.rs`, `chrome.rs`, `dock.rs`, `views.rs`, `workbench.rs` e `logs/test.log`. Comandos: inspeção textual, exit 0. Não houve nova execução de teclado.

Esperado: controles operáveis incluídos, controles indisponíveis excluídos, ordem visual e destinos preservados. Observado nos pontos especialmente solicitados:

| Estado/superfície | Resultado |
|---|---|
| Busca de Plugins | Campo sempre operável e presente em `plugin_controls()`; linhas filtradas usam a mesma lista da renderização. |
| S01 sem histórico | Busca e linguagem indisponíveis e fora de Tab. |
| Linguagem residual | Com recentes, continua alcançável para limpar o filtro; sem recentes, fica indisponível e fora de Tab. |
| S01 ocupado/histórico em operação | Filtros, linhas, cartões e ações do inspetor usam `project_available()` tanto na view quanto na ordem de foco. |
| S01 fechando | Ações condicionadas são removidas/desabilitadas; `resume_action()` retorna `None`. |
| S02 ocupado/fechando | Campos, escolha e criação são desabilitados e excluídos; Cancelar segue o mesmo predicado na view e em Tab. |
| S02 durante histórico | Campos/criação indisponíveis; Cancelar continua disponível em ambos os caminhos. |
| Confirmação de redefinição | Confirmar/Cancelar entram somente quando exibidos e disponíveis. |
| Aviso de histórico em S01 | Filtros precedem aviso, confirmação e linhas. |
| Inspeção pelo ponteiro | `on_enter` só é instalado quando as linhas participam da ordem de foco; o despacho real também verifica disponibilidade. |
| Menus sem ações | Tab/Shift+Tab retornam antes do cálculo modular quando a lista está vazia. |
| Paleta | Ordem: **Fechar → pesquisa → resultados**. |
| Destinos | `Surface::ALL` continua alimentando a paleta; menus/explorador e dock preservam o alcance. |

Evidências centrais: `desktop.rs:968`, `:1107`, `:1172`, `:1261`, `:1887`; `plugins.rs:44`; `start.rs:694`, `:738`, `:872`, `:1013`; `views.rs:432`.

Os dois seletores citados em F1 não têm ação por mouse e estão corretamente fora de Tab. O defeito deles é a apresentação inexplicada da indisponibilidade.

**AC-07 — APPROVED.** Método: exame dos comandos, exits e resultados brutos. Inputs: logs de geração, fmt, clippy e testes. Esperado: exit 0, com exceções preexistentes explicitadas se necessárias. Observado: todos registram exit 0, inclusive o clippy estrito do projeto, sem necessidade de exceção.

Limite relevante: `logs/test.log:45` registra **11 testes gráficos ignorados**; portanto, esse comando não comprova execução dos ensaios nativos. Para `ox-ui`, registra 106 aprovados e um helper ignorado. As capturas constituem evidência visual adicional, mas não transformam os testes ignorados em testes executados.

**AC-08 — APPROVED.** Método: busca própria de literais, regeneração em memória e análise XML. Inputs: todos os fontes de `material/ox-ui`, `tokens.json`, geradores, fontes do canvas e SVGs de identidade. Comandos: `rg` e scripts por `python3 -B -`, exit 0; logs dos geradores também com exit 0.

Esperado: cores provenientes de tokens/arte permitida e SVG sem texto. Observado:

- Os tokens dos temas `light`, `dark` e `hc` regeneram exatamente `tokens.rs`.
- Os **110 ícones** regeneram exatamente `canvas_icons.rs`.
- Os **112 SVGs**, contando as duas assinaturas, não contêm `text`, `tspan` ou `foreignObject`.
- Nenhuma ocorrência executável de `from_rgb`, `Color::new` ou hexadecimal foi encontrada fora dos arquivos permitidos.
- A busca textual encontra quatro hexadecimais apenas em comentários; não são cores introduzidas na interface.
- `kit::icon()` aplica a cor recebida da paleta; `kit::art()` preserva a arte embutida (`kit.rs:47`, `:57`).

**AC-09 — REJECTED.** Método: exame do script e de sua saída, comparação dos manifests/hashes e classificação independente dos bytes HEAD/base/atual. Inputs: `restricoes.py`, `logs/restricoes.log`, `material/manifests/`, `material/preexistentes/` e documentos entregues. Comandos próprios: scripts em memória por `python3 -B -`, exit 0. O comando original registrado tem exit 0.

Esperado: restrições preservadas e entregáveis presentes. Observado: manifests e âncoras conferem; os hashes atuais coincidem com a proveniência fornecida. Entretanto, a preservação literal não é demonstrada: o script aceita explicitamente quatro reversões. Ver F2.

Na comparação dos **16 trios fornecidos**, reproduzi **97 trechos mantidos, 75 reescritos e quatro revertidos**. O log considera 19 arquivos e 162 trechos mantidos; os trios fornecidos cobrem apenas os arquivos preexistentes também alterados pela task, portanto não reproduzi integralmente essa contagem maior.

| Reversão declarada | O que os bytes mostram |
|---|---|
| `desktop.rs:19` | `mod glyphs;` foi acrescentado entre HEAD e base e removido no atual. |
| `desktop/glyphs.rs:1` | HEAD vazio, base com 407 linhas e representação atual vazia; o módulo atual foi removido. |
| `desktop/panes.rs:1` | HEAD vazio, base com 246 linhas e representação atual vazia; o módulo atual foi removido. |
| `desktop/hint.rs:39` | O campo `hover: bool` foi acrescentado na base e removido no atual. |

O classificador reconheceu corretamente, nos casos controlados executados, tanto a restauração de uma exclusão preexistente quanto a remoção de um acréscimo preexistente como `revertido`; uma substituição diferente foi classificada como `reescrito`. Isso sustenta a classificação posicional examinada, sem provar preservação semântica das reescritas.

Os achados são:

1. **F1 — Média — seletores sem ação não explicam indisponibilidade; AC-02.**  
   Em modo real, Perfil e plataforma são desenhados por [`chrome.rs:751`](/tmp/claude-1000/s/722254500643/scratchpad/verificador-r9/material/ox-ui/desktop/chrome.rs:751), sem ação e sem wrapper de hint. As entradas correspondentes são `None` em [`chrome.rs:880`](/tmp/claude-1000/s/722254500643/scratchpad/verificador-r9/material/ox-ui/desktop/chrome.rs:880). As capturas reais de S12 mostram os contornos e chevrons preservados. Esperado: estado indisponível com motivo, conforme [`adaptacoes-e-capturas.md:144`](/tmp/claude-1000/s/722254500643/scratchpad/verificador-r9/adaptacoes-e-capturas.md:144). Impacto: o usuário não consegue descobrir por que esses controles não operam.

2. **F2 — Média, impeditiva por restrição obrigatória — o gate aceita reversões mediante exceção interna; AC-09.**  
   O contrato proíbe reverter alterações preexistentes em [`contrato.md:36`](/tmp/claude-1000/s/722254500643/scratchpad/verificador-r9/contrato.md:36). O script mantém uma lista de reversões e aprova quando elas coincidem com essa lista, em [`restricoes.py:204`](/tmp/claude-1000/s/722254500643/scratchpad/verificador-r9/material/tools/restricoes.py:204) e [`restricoes.py:235`](/tmp/claude-1000/s/722254500643/scratchpad/verificador-r9/material/tools/restricoes.py:235). Os esclarecimentos fornecidos não contêm exceção à proibição. As substituições podem preservar funcionalidades; isso não foi demonstrado pela comparação posicional, nem autoriza concluir “nenhuma edição preexistente revertida”.

3. **F3 — Baixa — justificativa de uma reversão não descreve precisamente a mudança.**  
   “Campo `hover` substituído por `Activation`” é impreciso: `Activation` já existia na base, em [`hint.rs:17`](/tmp/claude-1000/s/722254500643/scratchpad/verificador-r9/material/preexistentes/base/application/crates/ox-ui/src/desktop/hint.rs:17). O atual remove `hover` e a variante `Focus`. A reversão do campo está corretamente identificada; sua explicação precisa distinguir a estrutura já existente da alteração efetiva.

A cobertura e as lacunas restantes são:

- **Visual:** cobertas as oito comparações de AC-01, chrome de S12/Tarefas, S02, painel, três temas e matriz mínima solicitada. Não avaliei as demais telas do canvas como entregáveis, conforme o esclarecimento de escopo.
- **Interação:** os estados especiais solicitados foram examinados no código e confrontados com os testes registrados. Falta uma nova execução nativa desses estados pelo verificador.
- **Preservação:** os arquivos `base-working-tree.tar.gz` e `diff-head.patch` não estão no pacote. Conferi os hashes de `head.txt` e `git-status.txt`; a integridade dos dois arquivos ausentes depende do log.
- **Limites de `restricoes.py`:** fora do instantâneo, usa mtime; nas reescritas, não julga semântica. Publicação e remedição F0/Q08 são expressamente não observáveis integralmente. HEAD, índice, reflogs e logs do automate comprovam os estados/rastros consultados, não toda a sequência histórica de ações.
- **Registro:** `validate.py --matrix` sustenta estrutura e coerência declarada, como o próprio log ressalva. A seção final de conclusão não foi fornecida para exame.

O pacote sustenta a maior parte da implementação visual e comportamental, mas **não sustenta a conclusão contratual enquanto F1 e F2 permanecerem**.