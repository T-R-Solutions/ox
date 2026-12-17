Não concedo aceite integral nesta rodada: **AC-01…AC-08 APPROVED; AC-09 REJECTED**, por uma falha reproduzível na classificação de reversões parciais. **Não encontrei reversão não autorizada nos bytes atuais examinados.** O defeito está no verificador usado para sustentar essa garantia.

Trabalhei somente neste diretório, sem rede, compilação, escrita ou execução da suíte do projeto.

**Matriz pedido → critério → observação**

| Parte do pedido | Requisito / critério | Observação independente |
|---|---|---|
| Refazer S01 conforme o canvas | REQ-02 / AC-01 | Cabeçalho, boas-vindas, grade agrupada, inspetor e cartões correspondem à referência, consideradas as adaptações registradas. |
| Refazer Plugins | REQ-02 / AC-01 | Lista, detalhe, abas, permissões, gráficos e coluna lateral correspondem ao canvas. |
| Refazer as seis páginas de Configurações | REQ-02 / AC-01 | Geral, Teclado, Modelos, Agentes, Permissões e Execução conferidas individualmente. |
| Substituir o chrome mantendo os destinos | REQ-01 / AC-02, AC-06 | Dimensões e composição conferidas; menus, trilho, explorador e paleta conservam o alcance dos destinos. |
| S02 e painel de ferramentas na mesma linguagem | REQ-05 / AC-05 | Campos, botões, cabeçalhos e estados vazios coerentes; conteúdo excedente usa rolagem. |
| Somente informações reais no uso normal | REQ-03 / AC-03 | Fixture condicionado à demonstração; integrações ausentes aparecem indisponíveis com motivo. |
| Demonstração explícita, separada e sem persistência | REQ-04 / AC-04 | Ativação exige exatamente `OX_DEMO=1`; rótulos presentes; operações em pastas reais bloqueadas. |
| Teclado acompanha os controles operáveis | REQ-06 / AC-06 | Predicados de habilitação e foco coincidem nos estados de S01/S02 examinados; filtros, menus e paleta conferidos. |
| Cores por tokens; SVG sem texto | REQ-08 / AC-08 | Geração reproduzida em memória; 112 SVGs válidos sem elementos de texto. Há uma mistura de cores derivadas de tokens, detalhada abaixo. |
| Preservar alterações preexistentes e respeitar restrições | REQ-09 / AC-09 | Exceções atuais correspondem ao contrato; `hint.rs` preservado. O classificador apresenta erro na distinção entre reversão total e parcial. |
| Manter checks aprovados | REQ-07 / AC-07 | Logs registram exit 0 para geração, fmt, clippy estrito e testes. |
| Analisar criticamente e refazer até corresponder | AC-01, AC-02, AC-05 e contrato do verificador | Comparação independente realizada. O achado de AC-09 impede encerrar a rodada como integralmente aprovada. |

Não identifiquei parte substantiva do pedido sem critério. A verificação da seção de encerramento do registro não integra o recorte disponibilizado.

**Comandos e exits**

Os comandos abaixo são **evidência dos logs fornecidos**, não execuções realizadas por mim:

| Comando registrado | Input de evidência | Exit / resultado |
|---|---|---|
| `python3 tools/build_design.py --check` | `logs/build-design.log` | 0 |
| `cargo fmt --all --check` | `logs/fmt.log` | 0 |
| `env CLIPPY_CONF_DIR=… cargo clippy --workspace --all-targets --locked --offline -- -W clippy::all -W clippy::pedantic -W clippy::nursery -W clippy::cargo -D warnings` | `logs/clippy.log` | 0 |
| `cargo test --workspace --locked --offline` | `logs/test.log` | 0 |
| `python3 tools/check_contrast.py` | `logs/contrast.log` | 0; pares registrados aprovados |
| `python3 tools/build_canvas_icons.py --check` | `logs/canvas-icons.log` | 0 |
| `python3 sdd/tasks/REDESIGN-CANVAS-20261212/verificacao/restricoes.py` | `logs/restricoes.log` | 0; todas as verificações PASS |
| `python3 sdd/tools/validate.py --root . --task REDESIGN-CANVAS-20261212 --matrix` | `logs/sdd-matrix.log` | 0; coerência declarada, sem comprovação de comportamento |

Minha observação adicional utilizou:

| Comando / ferramenta | Inputs e finalidade | Resultado |
|---|---|---|
| `rg`, `nl -ba`, `sed`, `cat` | Contratos, fontes, geradores e logs | Leituras e buscas locais |
| `view_image` | 39 capturas nativas e nove renders pertinentes do oráculo | Inspeção visual concluída; ferramenta sem exit de processo |
| `python3 -B - <<'PY' … PY` | Funções puras dos geradores, tokens, canvas e SVGs | Exit 0; geração de tokens e ícones coincide com os arquivos atuais |
| `python3 -B - <<'PY' … PY` | Classificador extraído por AST e triplas HEAD/base/atual | Exit 0; reproduziu as três reversões totais e quinze parciais |
| `diff -u material/preexistentes/base/application/crates/ox-ui/src/desktop/hint.rs material/ox-ui/desktop/hint.rs` | Preservação de `hint.rs` | Exit 1 esperado: somente inserções |
| `python3 -B - <<'PY' … PY` | Contraexemplo em memória para o classificador | Exit 0; erro de classificação confirmado |

**Avaliação por AC**

**AC-01 — APPROVED.** Método: comparação visual por região, na mesma largura. Inputs: `oraculo/render/Main.png`, `Plugins.png`, os seis `Cfg*.png`, respectivas fontes HTML e capturas correspondentes em `capturas/demo-1600x1000/`. Esperado: regiões, ordem, textos, ícones, cores e proporções equivalentes, com diferenças limitadas às adaptações registradas. Observado: correspondência nessas propriedades; assinatura, rótulo de demonstração, opções efetivamente disponíveis e tabela de atalhos seguem as adaptações. Desconsiderei o preenchimento transitório dos gráficos no oráculo, conforme sua captura durante animação. Nenhum achado visual médio ou superior.

**AC-02 — APPROVED.** Método: capturas de Plugins com/sem painel e Tarefas, confrontadas com o canvas e as constantes de layout. Inputs: `desktop/chrome.rs`, `desktop/dock.rs` e capturas desses estados. Esperado: título 38, ferramentas 34, abas 30 e trilho 46, acrescidos das bordas registradas; status escuro e ordem do canvas. Observado: composição e dimensões sustentadas por código e imagens. As constantes estão em `material/ox-ui/desktop/chrome.rs:18`; a faixa de abas, em `desktop/dock.rs:93`.

**AC-03 — APPROVED.** Método: inspeção dos caminhos de renderização, dos leitores de fatos e das capturas reais; confronto com os testes registrados. Inputs: `desktop.rs`, `start.rs`, `plugins.rs`, `settings.rs`, `views.rs`, `project_facts.rs`, `project_store.rs` e `logs/test.log`. Esperado: origem real ou indisponibilidade explícita, sem fixture apresentado como informação do usuário. Observado:

- Plugins, agentes, provedores, permissões, sessões e consumo ausentes não recebem números fictícios.
- Revisão sem demonstração retorna “Nada para revisar” (`views.rs:895`).
- Editor/Foco exibem fontes reais incorporadas ao build, com origem explícita; não são arquivos fictícios atribuídos ao projeto (`views.rs:696`, `:762`).
- Falhas de diretório, entrada, tipo, tamanho e nome não UTF-8 marcam `unreadable`; limites marcam `limited` (`project_facts.rs:166`, `:180`, `:185`, `:191`, `:212`).
- A apresentação diferencia limite, entradas ilegíveis e ambos, inclusive sem linguagens reconhecidas (`start.rs:34`, `:1493`, `:1540`).

Não observei conversão silenciosa de erro de metadados em zero. Exclusões intencionais da varredura — como diretórios ocultos/de build e links não percorridos — pertencem ao escopo documentado da leitura limitada.

**AC-04 — APPROVED.** Método: inspeção dos pontos de inicialização, histórico e efeitos, mais capturas e testes registrados. Inputs: `demo.rs`, `desktop.rs`, `chrome.rs`, `start.rs`, `settings.rs`, capturas demo e `logs/test.log`. Esperado: somente `OX_DEMO=1`, rótulo em toda janela com fixture, histórico intocado. Observado:

- A comparação da variável é exatamente com `"1"` (`demo.rs:10`).
- O histórico retorna antes de qualquer IO na demonstração (`desktop.rs:632`).
- Abrir/criar projeto, escolher pasta e executar possuem bloqueios anteriores aos efeitos (`desktop.rs:757`, `:1292`, `:1342`).
- S01/S02 e bancada mostram o rótulo no status; Configurações, no cabeçalho; o título da janela também recebe o marcador (`chrome.rs:483`).
- Os testes pertinentes constam como aprovados no log.

A demonstração não consegue abrir, criar nem executar em pasta real pelos caminhos examinados.

**AC-05 — APPROVED.** Método: revisão visual das capturas reais nos três temas e nas duas dimensões. Inputs: S01/S02/S12/S13 a 1600×1000, Plugins com painel, e as seis capturas de 1024×768; `DESIGN.md` e adaptações. Esperado: linguagem visual consistente, sem sobreposição, corte impeditivo ou texto ilegível. Observado: controles e conteúdo legíveis; Plugins reorganiza os painéis na largura menor; Configurações e a lateral de S01 oferecem rolagem. A limitação vertical visível nessas regiões não representa conteúdo inacessível.

**AC-06 — APPROVED.** Método: confronto entre `controls()`, construção das views, predicados de habilitação, handlers e testes registrados. Inputs: `desktop.rs:968`, `:1107`, `start.rs`, `views.rs`, `plugins.rs`, `settings.rs`, `chrome.rs`, `dock.rs` e `logs/test.log`. Esperado: controles operáveis presentes no foco, controles indisponíveis excluídos, ordem visual e destinos alcançáveis. Observado:

- Busca de Plugins permanece no foco; resultados filtrados usam a mesma seleção na renderização e na travessia (`plugins.rs:36`, `:44`).
- Os filtros de S01 compartilham os predicados de habilitação com a ordem de foco (`desktop.rs:585`; `start.rs:694`, `:746`).
- Sem recentes, os filtros ficam indisponíveis; com filtro de linguagem residual e recentes, continua possível limpá-lo.
- Ocupação, fechamento, operação de histórico e confirmação de redefinição mantêm a correspondência entre S01/S02 e foco (`desktop.rs:1107`; `start.rs:884`, `:923`; `views.rs:434`, `:557`).
- A ordem de S01 coloca filtros antes dos avisos, confirmação e linhas (`desktop.rs:1172`).
- Hover dos recentes só é instalado quando as linhas podem participar do foco; o handler também bloqueia o estado indisponível (`start.rs:1023`; `desktop.rs:1608`).
- Paleta: Fechar → pesquisa → resultados (`desktop.rs:977`).
- Menus sem ações retornam antes de operações aritméticas sobre uma lista vazia (`desktop.rs:1887`).
- Destinos permanecem expostos por explorador, menus e paleta; o teste de alcance percorre `Surface::ALL` (`desktop.rs:3230`).

Na bancada real, comandos e combos sem ação recebem aparência indisponível e motivo em hint (`chrome.rs:751`, `:815`, `:867`, `:905`). A apresentação habilitada sem ação na demonstração é a adaptação visual registrada.

**AC-07 — APPROVED.** Método: inspeção dos comandos, resultados e término dos logs. Inputs: logs de geração, fmt, clippy e testes. Esperado: exits 0. Observado: todos 0, inclusive clippy com os grupos estritos do projeto. O conjunto de ox-ui registra 106 testes aprovados e um helper ignorado. **Os 11 ensaios gráficos estão ignorados nessa execução** (`logs/test.log:48`); portanto, esse log não demonstra execução deles. A evidência visual utilizada veio das capturas fornecidas.

**AC-08 — APPROVED.** Método: busca de construtores/literais, inspeção das origens e reprodução dos geradores em memória. Inputs: `tokens.json`, `tokens.rs`, fontes desktop, canvas, `canvas_icons.rs`, assinatura e geradores. Esperado: cores originadas nos tokens ou na arte gerada; SVG sem texto. Observado:

- Tokens e tabela de ícones coincidem exatamente com a geração reproduzida.
- Os 110 SVGs gerados e os dois da assinatura são XML válido, sem `text`, `tspan` ou `textPath`.
- Ícones monocromáticos recebem a cor do papel (`kit.rs:48`).
- A busca ampla encontra **uma** chamada `Color::from_rgb`, em `kit.rs:975`: ela calcula o ponto médio entre dois papéis dos tokens para controles indisponíveis no Alto contraste, conforme adaptação 32. Não contém componentes cromáticos literais.
- Hexadecimais encontrados em comentários não introduzem cores executáveis.

Assim, a propriedade de origem das cores está satisfeita; não seria correto relatar “zero ocorrências de `from_rgb`”.

**AC-09 — REJECTED.** Método: inspeção crítica do script e log, comparação dos manifests, hashes e triplas preexistentes, e experimento em memória. Inputs: `restricoes.py`, `logs/restricoes.log`, manifests, proveniência, documentos e `material/preexistentes/`. Esperado: restrições verificadas, exceções exatamente autorizadas e classificação correta das reversões totais/parciais.

O log contém todos os PASS e exit 0. A comparação atual confirma:

| Classificação atual | Pontos da base |
|---|---|
| Três reversões totais autorizadas | `desktop/glyphs.rs:1`; `desktop/panes.rs:1`; `desktop.rs:19` |
| Quinze parciais autorizadas | `ox-app/tests/desktop.rs:1444`; `desktop.rs:577`, `:1033`, `:1099`, `:1119`; `charts.rs:1`; `chrome.rs:322`, `:481`, `:509`; `plugins.rs:1`; `settings.rs:1`; `start.rs:1`; `views.rs:403`, `:443`, `:1211` |

A implementação exige coincidência das listas, rejeitando também autorizações não encontradas (`restricoes.py:275`). A antiga quarta exceção, de `hint.rs`, não permanece autorizada nem revertida: **todas as linhas da base estão preservadas em ordem**, com apenas três blocos de inserção.

Nas 16 triplas fornecidas, reproduzi 100 trechos mantidos, 58 reescritos, três revertidos e quinze parcialmente revertidos. O log cobre 19 arquivos e informa 165 mantidos; o pacote não traz as triplas dos três arquivos preexistentes não alterados pela task: `examples/f0_measure.rs`, `project_store.rs` e `splitter.rs`.

A reprovação decorre do achado abaixo, não de divergência dessas listas atuais.

**Achado F-01 — Média — classificador confunde reversão parcial com total**

Evidência: [restricoes.py:189](/tmp/claude-1000/s/722254500643/scratchpad/verificador-r12/material/tools/restricoes.py:189) e [restricoes.py:198](/tmp/claude-1000/s/722254500643/scratchpad/verificador-r12/material/tools/restricoes.py:198).

`substitute()` pode substituir um trecho preexistente maior que o intervalo alterado pela task, enquanto a comparação usa somente esse intervalo menor. Com isso, a classificação pode declarar reversão total quando parte do acréscimo continua presente.

Reprodução com os bytes fornecidos, sem alterar arquivos:

1. Ler HEAD e base de `desktop/hint.rs`.
2. Construir em memória um “atual experimental” igual à base, retirando **somente** a linha 156, `shell.invalidate_layout();`.
3. Chamar o próprio `classify()` extraído do script.
4. Resultado observado: `('revertido', 129)`, usando numeração humana.
5. Esperado: **revertido em parte**; 30 das 31 linhas do acréscimo iniciado na base em 129 continuam presentes.

O caso mínimo também falha:

```text
HEAD:   a, b
base:   a, x, y, b
atual:  a, y, b

observado: revertido
esperado:  revertido em parte
```

Isso é um erro estrutural de classificação, além do limite declarado de não julgar semanticamente reescritas. Como as autorizações distinguem reversões totais de parciais, o resultado compromete essa parte do oráculo. **O `hint.rs` entregue preserva integralmente a edição preexistente; o experimento acima é somente uma contraprova do classificador.**

**Cobertura e lacunas**

- Conferidas as 39 capturas nativas e os nove renders pertinentes; nenhuma divergência visual média ou superior encontrada.
- Conferidos especificamente os pontos (a)–(e), incluindo filtros residuais, estados de histórico, hover, menus vazios, paleta, toolbar, nomes não UTF-8 e causas de leitura parcial.
- Reproduzidos geração de tokens, geração de ícones, validade/ausência de texto dos SVGs e classificação das exceções atuais.
- `restricoes.py` **não demonstra ausência universal de reversão**: admite as exceções, deixa 58 trechos como reescritos sem julgamento semântico e apresenta F-01.
- O tar da base e o patch completo não estão no pacote; sua integridade integral é sustentada pelo log, sem reprodução independente aqui. Os manifests atuais coincidem com os hashes de proveniência e o manifest de ox-ui coincide com a base fornecida.
- Escopo externo depende parcialmente de mtime; publicação e remedição F0/Q08 não têm prova local completa, conforme limites do script. HEAD, índice e reflogs mostram estado local observado, não uma trilha completa de todas as ações anteriores.
- Não houve nova execução gráfica nem de testes nesta verificação. O preenchimento da seção final do registro permanece **UNVERIFIED** no recorte disponível.