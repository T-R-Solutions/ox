**Parecer: AC-01…AC-08 APPROVED; AC-09 REJECTED.** Há um achado de severidade média no verificador de preservação: a comparação pode ocultar reversões de terminadores de linha. **Não encontrei reversão não autorizada nos 19 arquivos efetivamente fornecidos.**

Examinei os fontes, logs, 39 capturas nativas e nove renders pertinentes do canvas. Trabalhei somente neste diretório, sem rede, alterações ou compilação Rust.

A quantidade de exceções considerada foi a do contrato vigente: **três reversões totais, 16 parciais e 39 trechos alterados autorizados**. A referência a quatro reversões e quinze parciais está superada pelos esclarecimentos posteriores registrados no próprio contrato.

A matriz pedido → critério → observação é:

| Parte do pedido | Requisito → critério | Observação independente | Estado |
|---|---|---|---|
| S01, Plugins e seis páginas de Configurações iguais ao canvas com os mesmos dados | REQ-02 → AC-01 | Composição, conteúdo, ícones, cores e proporções correspondem, consideradas as adaptações registradas. | APPROVED |
| Chrome da bancada e destinos preservados | REQ-01 → AC-02; alcance também em AC-06 | Barras, trilho, abas e status correspondem ao canvas nas superfícies examinadas. | APPROVED |
| Uso normal com dados reais ou indisponibilidade explícita | REQ-03 → AC-03 | Fixture condicionado à demonstração; fatos reais têm origem no histórico, leitura da pasta, aplicação ou Controller. | APPROVED |
| Demonstração explícita, separada e sem histórico | REQ-04 → AC-04 | Ativação exclusivamente por `OX_DEMO=1`; rótulos presentes; operações reais recusadas. | APPROVED |
| S02, ferramentas, temas e largura mínima | REQ-05 → AC-05 | Capturas legíveis; conteúdo excedente usa rolagem; sem sobreposição impeditiva observada. | APPROVED |
| Mouse, teclado e todos os destinos | REQ-06 → AC-06 | Predicados de operação e foco correspondem nos estados solicitados; paleta e menus preservam alcance. | APPROVED |
| Formatação, geração, lint e testes | REQ-07 → AC-07 | Comandos registrados com exit 0; testes gráficos ignorados explicitamente. | APPROVED |
| Cores por tokens/arte e SVG sem texto | REQ-08 → AC-08 | Geração conferida em memória; nenhuma cor literal nova executável identificada. | APPROVED |
| Restrições, preservação e entregáveis | REQ-09 → AC-09 | Logs passam e os bytes atuais correspondem às exceções; o classificador, porém, não garante comparação exata. | **REJECTED** |

**AC-01 — APPROVED.** Método: comparação visual independente, região por região, entre capturas Claro, 1600×1000, e renders da mesma largura. Inputs: `capturas/demo-1600x1000/`, `oraculo/render/`, respectivas fontes em `oraculo/canvas/` e `adaptacoes-e-capturas.md`. Observação por `view_image`, sem exit de processo aplicável.

Esperado: mesmas regiões, ordem, textos, ícones, cores e proporções, ressalvadas as adaptações registradas. Observei correspondência em S01, S12 e Geral, Teclado, Modelos, Agentes, Permissões e Execução. As diferenças de gráficos são compatíveis com o registro de animação dos renders. Alterações de atalhos, controles indisponíveis, assinatura, marcador de demonstração e preferências da sessão estão documentadas. Não identifiquei achado visual médio ou superior.

**AC-02 — APPROVED.** Método: comparação das capturas de Plugins com e sem ferramentas e do chrome de Tarefas, complementada pela inspeção de `desktop/chrome.rs` e `desktop/views.rs`. Inputs visuais: `1600x1000-s12.png`, `1600x1000-s12-dock.png`, `1600x1000-tarefas.png`, `Plugins.png` e `Tarefas.png`.

Esperado: título 38, ferramentas 34, abas 30, trilho 46, status escuro e ordem do canvas. As constantes estão em [chrome.rs:18](/tmp/claude-1000/s/722254500643/scratchpad/verificador-r16/material/ox-ui/desktop/chrome.rs:18); código e imagens sustentam essas medidas, consideradas as bordas registradas. Menus, projeto, pesquisa, agentes, configurações e perfil mantêm a composição esperada. O conteúdo interno de Tarefas foi excluído da comparação, conforme o escopo.

**AC-03 — APPROVED.** Método: inspeção dos ramos de renderização, origem dos valores, leitura de arquivos e testes registrados. Inputs: `desktop.rs`, `desktop/{start,chrome,plugins,settings,views,project_facts,project_store}.rs`, capturas reais e `logs/test.log`. Comandos de inspeção: `rg`, `nl`, `sed` e Python somente em memória, exit 0.

Esperado: nenhuma informação fictícia fora da demonstração; desconhecido distinguível de zero. Observei:

- Plugins, agentes, provedores, sessões, regras e métricas sem integração aparecem vazios ou indisponíveis com motivo.
- Branch, linguagens, tamanho, contagem, data e fixação provêm da leitura ou do histórico. As capturas reais usam pastas de ensaio efetivamente criadas pelo teste; sua construção está em `material/ox-app-tests/desktop.rs:1468`.
- O editor alcançável mostra fontes incorporados do próprio Ox, identificando sua origem e declarando que não correspondem ao diretório selecionado (`desktop/views.rs:694–776`). Isso não apresenta arquivos fictícios como arquivos do usuário.
- Revisão fictícia fica atrás de `self.demo` (`desktop/views.rs:895`).
- Falhas de diretório, entrada, tipo e metadados marcam `unreadable`; limites marcam `limited`; nomes não UTF-8 também marcam leitura parcial. Evidência: [project_facts.rs:166](/tmp/claude-1000/s/722254500643/scratchpad/verificador-r16/material/ox-ui/desktop/project_facts.rs:166).
- `partial_reason()` distingue limite, entradas ilegíveis e ambos. A explicação também aparece quando nenhuma linguagem foi encontrada (`desktop/start.rs:34`, `:1493`, `:1540`).

Ocultos, diretórios de build, links e extensões não reconhecidas são exclusões do escopo declarado da leitura; não são tratados como falhas de acesso.

**AC-04 — APPROVED.** Método: inspeção dos pontos de ativação e efeitos, capturas e testes registrados. Inputs: `desktop/demo.rs`, `desktop.rs`, cabeçalhos/status de S01/S02/bancada/Configurações e `logs/test.log`.

Esperado: somente `OX_DEMO=1`, rótulo visível, histórico intocado e separação de pastas reais. [demo.rs:9](/tmp/claude-1000/s/722254500643/scratchpad/verificador-r16/material/ox-ui/desktop/demo.rs:9) exige exatamente `"1"`. `history()` retorna antes de iniciar leitura ou escrita quando `self.demo` está ativo (`desktop.rs:631`). Abertura/criação, seletor de pasta e execução têm barreiras anteriores ao trabalho, respectivamente em `:757`, `:1292` e `:1342`.

As capturas exibem “Demonstração” no status ou cabeçalho; o título da janela também recebe o marcador (`desktop/chrome.rs:483`). Os testes correspondentes constam aprovados no log. Não executei uma nova instância da aplicação.

**AC-05 — APPROVED.** Método: inspeção visual de S02, ferramentas e temas, inclusive seis capturas 1024×768; inspeção dos estilos e da estrutura de rolagem. Inputs: as três pastas de `capturas/`, DESIGN, adaptações e `logs/contrast.log`.

Esperado: linguagem do canvas e legibilidade sem corte impeditivo, sobreposição ou texto ilegível. Observei campos, botões, cabeçalhos e ferramentas coerentes nos três temas. Em 1024×768, Configurações e o inspetor de S01 continuam por rolagem; Plugins reorganiza Host e Sugeridos abaixo do detalhe. O log de contraste contém **144 pares aprovados**, exit 0. Esse check mede pares de papéis, não todos os pixels renderizados.

**AC-06 — APPROVED.** Método: confronto entre `controls()`, construção das views, predicados de habilitação e testes registrados; inspeção das capturas para disposição visual. Inputs principais: [desktop.rs:968](/tmp/claude-1000/s/722254500643/scratchpad/verificador-r16/material/ox-ui/desktop.rs:968), `desktop/start.rs`, `plugins.rs`, `settings.rs`, `views.rs` e `logs/test.log`. Inspeções com exit 0; os testes pertinentes aparecem `ok`.

Esperado: correspondência entre controles operáveis pelo mouse e ordem de foco, ordem visual e destinos alcançáveis. O cruzamento solicitado resultou em:

| Estado/controle | Observado |
|---|---|
| Busca de Plugins | Sempre operável e presente no foco; linhas filtradas compartilham `visible_plugins()` com a renderização (`plugins.rs:36`, `:44`, `:274`). |
| Filtro de recentes sem histórico | Desabilitado e ausente da ordem de foco. |
| Linguagem residual | Com recentes, permanece alcançável para limpar o filtro; sem recentes, fica desabilitado e fora do foco. |
| Histórico em operação, ocupado, fechando ou seletor aberto | `project_available()` retira as ações de projeto do foco e desabilita os controles correspondentes. |
| Cabeçalho de S01/S02 | Plugins segue `!busy && !closing` nas duas representações; pesquisa e Configurações permanecem disponíveis. |
| Confirmação de redefinição | Confirmar/Cancelar existem no foco somente quando visíveis e operáveis. |
| Aviso de histórico em S01 | Filtros precedem Tentar novamente, Redefinir, confirmação e linhas. |
| Inspetor e “Mais ações” | Abrir, fixar, reler e remover seguem disponibilidade, seleção e presença dos fatos. |
| Inspeção pelo ponteiro | `grid_row()` só instala `on_enter` quando as linhas participam do foco (`start.rs:1023`); o dispatcher também protege a operação real (`desktop.rs:1608`). |
| Paleta | Ordem **Fechar → pesquisa → resultados**, igual à disposição visual (`desktop.rs:977`; `views.rs:1200`). |
| Menu sem ações | Tab e Shift+Tab retornam antes de calcular índices; não há módulo por zero ou subtração de lista vazia (`desktop.rs:1887`). |
| Destinos | Trilho, menus, explorador e paleta preservam o alcance; o teste de todos os destinos consta aprovado. |

S02 mantém nome, destino, Escolher, Criar e Cancelar na mesma ordem da view. Durante indisponibilidade, os mesmos predicados retiram/desabilitam os controles.

Na barra de ferramentas real, comandos sem ação usam tinta indisponível e explicação; Perfil e alvo ficam rebaixados, sem borda e com motivo no hint (`desktop/chrome.rs:755`, `:829`, `:898`, `:1013`). O aspecto habilitado de controles demonstrativos sem integração é uma adaptação explicitamente registrada.

**AC-07 — APPROVED.** Método: leitura dos comandos e resultados brutos. Inputs: os logs abaixo. Esperado e observado: exit 0 em todos.

| Log | Comando registrado | Exit |
|---|---|---:|
| `build-design.log` | `python3 tools/build_design.py --check` | 0 |
| `fmt.log` | `cargo fmt --all --check` | 0 |
| `clippy.log` | `env CLIPPY_CONF_DIR=~/Projetos/ox/scripts/config/native/clippy cargo clippy --workspace --all-targets --locked --offline -- -W clippy::all -W clippy::pedantic -W clippy::nursery -W clippy::cargo -D warnings` | 0 |
| `test.log` | `cargo test --workspace --locked --offline` | 0 |
| `canvas-icons.log` | `python3 tools/build_canvas_icons.py --check` | 0 |
| `contrast.log` | `python3 tools/check_contrast.py` | 0 |
| `restricoes.log` | `python3 sdd/tasks/REDESIGN-CANVAS-20261212/verificacao/restricoes.py` | 0 |
| `sdd-matrix.log` | `python3 sdd/tools/validate.py --root . --task REDESIGN-CANVAS-20261212 --matrix` | 0 |

A biblioteca `ox-ui` registra **106 aprovados, zero falhas e um auxiliar ignorado**. Os **11 testes gráficos estão ignorados** no comando padrão, conforme [test.log:47](/tmp/claude-1000/s/722254500643/scratchpad/verificador-r16/logs/test.log:47). Portanto, esse log não comprova execução dos ensaios gráficos; a observação visual deste parecer usa as capturas fornecidas.

**AC-08 — APPROVED.** Método: busca de cores, inspeção das derivações, geração em memória e exame dos SVGs. Inputs: fontes de `ox-ui`, `tokens.json`, geradores, fontes do canvas, tabela gerada e assinaturas.

Executei `python3 -B - <<'PY' … PY`, carregando somente as funções dos geradores e comparando seus resultados em memória: **exit 0**, `tokens.rs` exato e **110 símbolos** iguais à tabela entregue. Nenhum símbolo gerado nem assinatura contém `<text>`. Ícones monocromáticos recebem cor de papel em `desktop/kit.rs:48`.

A busca textual **não é vazia**: [kit.rs:990](/tmp/claude-1000/s/722254500643/scratchpad/verificador-r16/material/ox-ui/desktop/kit.rs:990) usa `Color::from_rgb` para misturar dois papéis dos tokens em Alto contraste. `design.rs:367` deriva a tinta do placeholder de modo semelhante. São derivações registradas, sem constantes RGB novas. Assim, a origem cromática atende ao requisito; o esperado textual “nenhuma ocorrência” é mais amplo que “nenhuma cor literal”.

**AC-09 — REJECTED.** Método: inspeção do script e documentos, leitura do log, comparação dos 19 triplos HEAD/base/atual, listas de exceções, manifests e contraprovas em memória. Inputs: `material/tools/restricoes.py`, lista autorizada, `material/preexistentes/`, `material/manifests/`, documentos e logs.

Esperado: preservação exata ou autorização específica para toda alteração da edição preexistente. O log registra todos os checks como PASS e exit 0, mas o achado F1 abaixo impede aceitar essa garantia.

As observações positivas são:

- Reproduzi **165 mantidos, 18 preservados com acréscimos, 39 reescritos, três revertidos e 16 parcialmente revertidos**.
- Repeti a classificação com **bytes e terminadores preservados**: os resultados dos 19 arquivos atuais coincidiram.
- As listas encontradas correspondem exatamente às exceções vigentes, sem entradas excedentes ou ausentes.
- As três reversões totais são `glyphs.rs:1`, `panes.rs:1` e a declaração `mod glyphs;` em `desktop.rs:19`, nas coordenadas da base.
- `hint.rs` preserva integralmente as linhas da base: o diff base→atual contém somente inserções. `hover` e `Focus` permanecem em [hint.rs:18](/tmp/claude-1000/s/722254500643/scratchpad/verificador-r16/material/ox-ui/desktop/hint.rs:18) e `:44`.
- O manifest atual do `ox-ui` é byte a byte igual à base. `f0_measure.rs` também permanece igual à base.
- As âncoras dos quatro entregáveis documentais existem. O log sustenta HEAD, índice, refs remotas e execuções registradas do automate nos limites do método.

O script não demonstra “nenhuma reversão”: há reversões autorizadas. Para os bytes deste pacote, a observação sustenta **nenhuma reversão não autorizada encontrada**.

**F1 — Média — comparação não exata pode ocultar reversões. Afeta AC-09 e c12.**

Evidência: [restricoes.py:401](/tmp/claude-1000/s/722254500643/scratchpad/verificador-r16/material/tools/restricoes.py:401). Antes da classificação, as três entradas passam por:

```python
decode(errors="replace").splitlines()
```

Isso remove terminadores e pode substituir bytes inválidos. Reproduzi dois falsos negativos usando as funções reais extraídas do script, sem executar seu `main()` ou alterar arquivos:

| HEAD | Base preexistente | Atual | Resultado usado pelo script | Esperado exato |
|---|---|---|---|---|
| `b"a\nb\n"` | `b"a\r\nb\r\n"` | `b"a\nb\n"` | `[]` | Reversão total |
| `b"a\nb\n"` | `b"a\nb"` | `b"a\nb\n"` | `[]` | Reversão total |

Comando: `python3 -B - <<'PY' … PY`, extração por AST de `pre_hunks`, `touches` e `classify`, comparação entre a transformação usada pelo script e `bytes.splitlines(keepends=True)`. **Exit 0: os dois falsos negativos foram confirmados por assertions.**

Impacto: uma edição preexistente desfeita pode não produzir trecho algum para consultar na lista autorizada. Portanto, PASS não garante a comparação exata exigida. O defeito está no verificador; não constitui evidência de que essas reversões ocorreram nos arquivos atuais.

Na lógica de linhas já transformadas, os controles reforçados estão presentes: preservação com acréscimos exige somente inserções na janela, e exclusões preexistentes não admitem reinserção das linhas retiradas (`restricoes.py:254–270`). Os 21 autotestes passam. Nas contraprovas adicionais, perda de linha vazia, restauração de exclusão com bloco anterior e alteração parcial não receberam dispensa de autorização.

Os rótulos “reescrito” e “revertido em parte” continuam informativos: certas perdas agrupadas são classificadas como reescrita. Pelo esclarecimento da rodada 14, ambos exigem a mesma autorização exata; isso não abriu uma dispensa nos bytes examinados.

A cobertura e as lacunas são:

- **Pedido coberto:** os nove requisitos têm critérios; não encontrei parte substantiva do pedido sem AC. SVG sem texto está coberto pela inspeção de AC-08; restrições e entregáveis, por AC-09.
- **Cobertura observada:** 39 capturas, nove renders pertinentes, seis páginas de S13 em demonstração e uso real, três temas, largura mínima e 19 triplos de preservação.
- **Execução nativa:** faltam logs brutos da invocação gráfica separada. As imagens permitem avaliação visual; não comprovam todos os estados transitórios por interação real. Para esses estados, o parecer se apoia no código e nos testes registrados.
- **Integridade da base:** os hashes de `head.txt` e `git-status.txt` foram recalculados. O tar e `diff-head.patch` não estão no pacote; sua integridade é sustentada pelo log, sem nova conferência direta.
- **Limites de AC-09:** mtime é evidência limitada para alterações fora do instantâneo e manifests do workspace. Reflogs locais e resultados do automate não são auditoria universal de ações. Publicação e remedição F0/Q08 permanecem **UNVERIFIED diretamente**, como o próprio script declara.
- **Governança:** o pacote recortado não permite verificar o preenchimento da seção final de conclusão nem registrar aceite humano.

Para novo aceite de AC-09, falta eliminar a transformação que perde diferenças de bytes e verificar os dois contraexemplos, mantendo a conferência das exceções atuais.