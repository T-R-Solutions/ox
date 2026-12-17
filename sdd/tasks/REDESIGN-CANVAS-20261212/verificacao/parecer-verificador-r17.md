Não aprovo a conclusão da rodada: **AC-03 está REJECTED** por uma informação incorreta no motivo de indisponibilidade de **Verificar**. Os demais critérios estão **APPROVED**, nos limites de evidência descritos abaixo. Não encontrei divergência visual de severidade média ou superior.

Trabalhei somente neste diretório, sem rede, compilação ou alteração de arquivos. Inspecionei as **39 capturas**, os renders pertinentes, o código, os logs e os bytes HEAD/base/atual dos 19 arquivos preexistentes.

**Matriz pedido → critério → observação**

| Parte do pedido | Requisito / critério | Observação própria | Estado |
|---|---|---|---|
| Refazer S01, Plugins e as seis páginas de Configurações conforme o canvas | REQ-02 / AC-01 | Regiões, composição, textos, ícones e proporções correspondem, consideradas as adaptações registradas e as animações dos gráficos do oráculo. | APPROVED |
| Reproduzir o chrome da bancada | REQ-01 / AC-02 | Barras 38/34/30, trilho 46, menus, abas e status conferem no código e nas capturas. | APPROVED |
| Mostrar somente informação real ou indisponibilidade justificada | REQ-03 / AC-03 | Fixture protegido; leituras parciais identificadas. Entretanto, o hint de Verificar pode afirmar ausência de resultado quando existe resultado. | **REJECTED** |
| Demonstração explícita, separada e sem histórico | REQ-04 / AC-04 | Ativação exige exatamente `OX_DEMO=1`; rótulos presentes; histórico e operações em pasta real bloqueados. | APPROVED |
| S02, painel, temas e largura mínima legíveis | REQ-05 / AC-05 | Capturas claras, escuras, de alto contraste e 1024×768 mantêm leitura e controles; conteúdo longo usa rolagem. | APPROVED |
| Teclado e preservação dos destinos | REQ-06 / AC-06 | Predicados de operação e foco correspondem nos estados examinados; menus vazios são seguros; destinos permanecem acessíveis. | APPROVED |
| Manter geração, formatação, lint e testes | REQ-07 / AC-07 | Comandos registrados terminaram com exit 0. Há testes nativos explicitamente ignorados na suíte geral. | APPROVED |
| Tokens, arte do canvas e SVG sem texto | REQ-08 / AC-08 | Geração conferida independentemente: três temas e 110 ícones; SVGs dos ícones e assinaturas sem elementos de texto. | APPROVED |
| Preservação, escopo, dependências, ações proibidas e documentação | REQ-09 / AC-09 | Lista autorizada coincide com os 58 trechos alterados; nenhuma perda encontrada nos 183 trechos dispensados de autorização. Limites históricos e externos permanecem declarados. | APPROVED |
| Analisar criteriosamente e refazer quando necessário | AC-01, AC-02 e AC-05; contrato do verificador | Comparação independente realizada. O achado de AC-03 impede encerrar a rodada. | Coberto |

**Comandos e exits**

Os comandos abaixo foram **consultados nos logs**, sem reexecução de Cargo:

| Evidência | Comando registrado | Exit |
|---|---|---:|
| `logs/build-design.log` | `python3 tools/build_design.py --check` | 0 |
| `logs/fmt.log` | `cargo fmt --all --check` | 0 |
| `logs/clippy.log` | `cargo clippy --workspace --all-targets --locked --offline -- -W clippy::all -W clippy::pedantic -W clippy::nursery -W clippy::cargo -D warnings`, com `CLIPPY_CONF_DIR` registrado | 0 |
| `logs/test.log` | `cargo test --workspace --locked --offline` | 0 |
| `logs/contrast.log` | `python3 tools/check_contrast.py` | 0 |
| `logs/canvas-icons.log` | `python3 tools/build_canvas_icons.py --check` | 0 |
| `logs/restricoes.log` | `python3 sdd/tasks/REDESIGN-CANVAS-20261212/verificacao/restricoes.py` | 0 |
| `logs/sdd-matrix.log` | `python3 sdd/tools/validate.py --root . --task REDESIGN-CANVAS-20261212 --matrix` | 0 |

Executei buscas e leituras com `rg`, `nl`, `sed` e sondas `python3 -B -` somente em memória, todas concluídas com exit 0. As sondas extraíram funções por AST, sem executar os `main()` dos verificadores, para conferir geração, classificação, autorizações, hashes e comparação de bytes. A inspeção com `view_image` não tem exit de processo aplicável.

**AC-01 — APPROVED**

Método: comparação visual independente, por regiões, dos renders de Main, Plugins e das seis páginas Cfg com as capturas correspondentes de `capturas/demo-1600x1000/`; leitura das fontes em `oraculo/canvas/` e de `adaptacoes-e-capturas.md`.

Esperado: composição correspondente ao canvas, com diferenças restritas às adaptações e nenhum achado médio ou superior.

Observado: cabeçalhos, árvores, tabelas, cartões, formulários, divisórias e espaços principais correspondem. Assinatura, marcador Demonstração, atalhos reais, controles não implementados e preferências disponíveis seguem as adaptações registradas. Os gráficos nativos completos diferem dos renders capturados durante animação, conforme a ressalva do pacote. Não encontrei achado visual médio ou superior.

Comandos/exits: inspeção de imagens, sem exit aplicável; leituras de fontes, exit 0.

**AC-02 — APPROVED**

Método e inputs: capturas demo de S12 com e sem dock e de Tarefas, renders Plugins/Tarefas, `desktop/chrome.rs`, `desktop/dock.rs` e montagem em `desktop/views.rs`.

Esperado: barras 38/34/30, trilho 46, status escuro e ordem do canvas.

Observado: dimensões declaradas em [chrome.rs:18](/tmp/claude-1000/s/722254500643/scratchpad/verificador-r17/material/ox-ui/desktop/chrome.rs:18), faixa de abas em `dock.rs` e composição capturada correspondem. O conteúdo de Tarefas foi considerado apenas como suporte ao exame do chrome, conforme o escopo.

Comandos/exits: inspeção visual sem exit; buscas e leituras, exit 0.

**AC-03 — REJECTED**

Método e inputs: inspeção dos ramos de apresentação em `start.rs`, `plugins.rs`, `settings.rs`, `views.rs`, `chrome.rs`, leitura de `project_facts.rs`, capturas reais e testes pertinentes em `desktop.rs`/`logs/test.log`.

Esperado: dados reais ou estados vazios/indisponíveis com motivo verdadeiro.

Observado:

- Não encontrei exposição dos valores do fixture fora do modo demo nas superfícies alcançáveis examinadas.
- Editor mostra fontes efetivamente embutidas e explicita sua origem; o mapa arquitetural declara origem documental, sem apresentá-lo como extração do projeto selecionado.
- Falhas de leitura de diretório, entrada, tipo, tamanho e nome não UTF-8 marcam `unreadable`; limites marcam `limited`. Não há substituição de tamanho ilegível por zero.
- A mensagem de leitura parcial distingue limite, entradas ilegíveis ou ambos, inclusive sem linguagens reconhecidas: [start.rs:34](/tmp/claude-1000/s/722254500643/scratchpad/verificador-r17/material/ox-ui/desktop/start.rs:34) e `start.rs:1493`.
- Há, porém, o motivo incorreto de indisponibilidade descrito no achado F-01.

Comandos/exits: inspeção estática, exit 0; suíte registrada, exit 0. A rejeição decorre do caminho de estado encontrado no código, apesar dos testes aprovados.

**AC-04 — APPROVED**

Método e inputs: `demo.rs`, inicialização, `history()`, `open_project()`, `choose_folder()`, `launch()`, rótulos nas views e capturas demo; testes registrados sobre demonstração.

Esperado: somente `OX_DEMO=1`, identificação visível, histórico intocado e separação dos dados reais.

Observado: [demo.rs:9](/tmp/claude-1000/s/722254500643/scratchpad/verificador-r17/material/ox-ui/desktop/demo.rs:9) exige igualdade exata com `"1"`. `history()` retorna antes de iniciar I/O em demonstração: [desktop.rs:631](/tmp/claude-1000/s/722254500643/scratchpad/verificador-r17/material/ox-ui/desktop.rs:631). Abertura/criação, seletor e execução têm bloqueios antes dos efeitos reais, em `desktop.rs:757`, `:1292` e `:1342`.

O título da janela também recebe o marcador; S01/S02 e bancada o mostram no status, e Configurações no cabeçalho. Todos aparecem nas capturas pertinentes.

Comandos/exits: inspeção, exit 0; testes registrados, exit 0. Não executei uma nova sessão gráfica ou monitoração de arquivo de histórico.

**AC-05 — APPROVED**

Método e inputs: todas as capturas reais pertinentes, incluindo S02 e dock nos três temas e as seis capturas em 1024×768; `DESIGN.md`, adaptações e `logs/contrast.log`.

Esperado: linguagem visual consistente, sem sobreposição ou texto ilegível.

Observado: campos, botões, painéis, foco e hierarquia permanecem legíveis. Em Configurações na altura mínima, o conteúdo continua por rolagem, com rodapé separado. Plugins reorganiza os painéis inferiores na largura mínima. O log contém **144 verificações de contraste, todas aprovadas**.

Comandos/exits: inspeção visual sem exit; leitura e análise do JSON do log, exit 0; verificador de contraste registrado, exit 0.

**AC-06 — APPROVED**

Método e inputs: confronto entre `controls()`/`entry_controls()`/controles de Plugins, Configurações e dock e os callbacks das views; leitura dos testes de ativação, foco e alcance.

Esperado: controles operáveis no teclado, ordem correspondente à apresentação e destinos preservados.

Observado:

- S01 usa os mesmos predicados para filtros e foco. Sem recentes, os filtros ficam indisponíveis; um filtro de linguagem residual continua removível quando há recentes.
- Com aviso de histórico, filtros precedem retry/redefinição, confirmação e linhas.
- Nos estados ocupado, fechando, histórico em operação e confirmação, os controles de S01/S02 examinados correspondem às condições da ordem de foco. Plugins e Cancelar de S02 mantêm seus próprios predicados, que também estão na lista.
- Hover das linhas reais depende de `project_available()`: [start.rs:1023](/tmp/claude-1000/s/722254500643/scratchpad/verificador-r17/material/ox-ui/desktop/start.rs:1023).
- A busca de Plugins e as linhas filtradas compartilham a lista de visíveis com a ordem de foco.
- A paleta percorre **Fechar → pesquisa → resultados**.
- Tab e Shift+Tab retornam sem indexar uma lista vazia: [desktop.rs:1887](/tmp/claude-1000/s/722254500643/scratchpad/verificador-r17/material/ox-ui/desktop.rs:1887).
- Menus, explorador e paleta conservam o alcance de todos os destinos.
- Comandos e combos sem ação na toolbar ficam indisponíveis com hint. A inexatidão de um desses hints afeta AC-03, não sua disponibilidade ou foco.

Comandos/exits: inspeção, exit 0; testes correspondentes registrados como aprovados. Não executei interação nativa adicional.

**AC-07 — APPROVED**

Método e inputs: leitura dos comandos, resultados e exits dos quatro logs exigidos; conferência independente da geração de tokens.

Esperado: geração, fmt, clippy e testes com exit 0.

Observado: todos terminaram com exit 0, inclusive clippy com o conjunto estrito adicional do projeto. O resultado principal de ox-ui registra **106 aprovados e um helper ignorado**. Os **11 testes gráficos de desktop estão ignorados** na execução geral; esse log não prova sua execução nativa. As capturas foram examinadas separadamente como evidência visual.

**AC-08 — APPROVED**

Método e inputs: busca de construtores/hexadecimais, inspeção da origem dos argumentos, regeneração em memória usando os geradores fornecidos e análise XML dos SVGs.

Esperado: cores de tokens ou arte gerada do canvas, monocromáticos tingidos por papel e SVG sem texto.

Observado: tokens dos três temas correspondem exatamente à geração. Os **110 ícones** correspondem exatamente aos símbolos arquivados, após as transformações declaradas. Ícones e duas assinaturas não contêm `text`, `tspan`, `textPath` ou `foreignObject`.

A busca bruta encontra `Color::from_rgb` em [kit.rs:990](/tmp/claude-1000/s/722254500643/scratchpad/verificador-r17/material/ox-ui/desktop/kit.rs:990), mas seus argumentos são médias de papéis dos tokens, conforme a adaptação de alto contraste. Os hexadecimais restantes encontrados fora da arte estão em comentários. Portanto, **a busca não é vazia**, mas não identifiquei introdução de cor literal de interface.

Comandos/exits: buscas e sondas independentes, exit 0; geradores registrados, exit 0.

**AC-09 — APPROVED, dentro dos limites declarados**

Método e inputs: inspeção de `restricoes.py`, log, manifests/proveniência, âncoras documentais, listas autorizadas e bytes de `material/preexistentes/{head,base,atual}`.

Esperado: verificações PASS/exit 0 e preservação das alterações preexistentes, salvo exceções exatas autorizadas.

Observado independentemente:

| Classificação do script | Trechos |
|---|---:|
| Mantidos | 165 |
| Preservados com acréscimos | 18 |
| Reescritos | 39 |
| Revertidos totalmente | 3 |
| Revertidos em parte | 16 |

Os **58 trechos alterados coincidem exatamente com as autorizações**, sem entrada extra ou autorização obsoleta. Nos **183 mantidos/preservados**, a conferência independente não encontrou exclusão/substituição sobre acréscimos preexistentes nem restauração das exclusões no ponto acompanhado.

Não são quatro reversões totais na versão atual: são `glyphs.rs`, `panes.rs` e `mod glyphs;`. A edição preexistente de **`hint.rs` está integralmente preservada**; base→atual contém apenas acréscimos.

A dispensa de autorização usa linhas em bytes com terminadores e comparação exata. As nove sondas adicionais cobriram CRLF, LF final, linhas vazias, espaços, bytes não UTF-8, perda parcial e restauração agrupada com alteração anterior: todas exigiram autorização quando houve perda/restauração; inserção preservadora foi dispensada. Há uma ressalva sobre os rótulos diagnósticos, F-02.

O manifest do ox-ui é idêntico à base; hashes dos manifests/proveniência conferem. As âncoras documentais estão presentes. O log completo registra PASS e exit 0.

**Achados**

1. **F-01 — Baixa; AC-03; motivo incorreto em Verificar durante operação.**  
   A ação é desabilitada quando `busy || closing`, mesmo que `result == true`: [chrome.rs:936](/tmp/claude-1000/s/722254500643/scratchpad/verificador-r17/material/ox-ui/desktop/chrome.rs:936). O hint, entretanto, permanece “Indisponível: nenhum resultado a verificar”: [chrome.rs:1047](/tmp/claude-1000/s/722254500643/scratchpad/verificador-r17/material/ox-ui/desktop/chrome.rs:1047). Esse estado é alcançável porque `Verify` chama `launch()`, que marca `busy` sem apagar o resultado: [desktop.rs:1341](/tmp/claude-1000/s/722254500643/scratchpad/verificador-r17/material/ox-ui/desktop.rs:1341) e `desktop.rs:2056`.  
   Esperado: motivo de operação em andamento/encerramento. O impacto é localizado no hint; a rejeição decorre da exigência obrigatória de informação honesta, não de severidade visual média.

2. **F-02 — Baixa; diagnóstico de AC-09.**  
   A distinção entre “reescrito” e “revertido em parte” usa `strip()` e ignora linhas vazias em partes da classificação: [restricoes.py:228](/tmp/claude-1000/s/722254500643/scratchpad/verificador-r17/material/tools/restricoes.py:228), `:239` e `:245`. Por isso, esses rótulos **não constituem uma classificação exata de perdas/restaurações de bytes**. Nas sondas, perda ou restauração de linha vazia pôde receber “reescrito”.  
   A salvaguarda de autorização permanece correta nos casos examinados: ambos os rótulos exigem autorização, e a dispensa usa comparação exata em `restricoes.py:258`. A emenda contratual que autoriza todo trecho alterado impede que essa imprecisão diagnóstica dispense uma alteração observada.

**Cobertura e lacunas**

Todos os requisitos do pedido têm critério correspondente; não identifiquei requisito original sem AC.

A aprovação de AC-09 não prova ausência histórica de operações transitórias. HEAD igual e índice vazio demonstram o estado observado, não excluem, isoladamente, commit/reset ou stage posteriormente desfeito. O script também depende de mtime fora do instantâneo, dos reflogs e dos registros de execução disponíveis. Publicação e remedição F0/Q08 permanecem **UNVERIFIED** como eventos externos/históricos, conforme os limites declarados. O arquivo integral do instantâneo e o patch-base não estão neste pacote para nova conferência de seus hashes; essa parte é sustentada pelo log fornecido.

Não há ensaio novo desta inspeção para falhas reais de permissão, todos os estados transitórios ou rastreamento de escrita no histórico. Nesses pontos, as conclusões apoiam-se nos caminhos de código e nos resultados registrados, sem atribuir execução nativa adicional.