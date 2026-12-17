**Parecer: aceite impedido. AC-01…AC-08 APPROVED; AC-09 REJECTED por falha reproduzível no classificador de preservação.** Não identifiquei reversão adicional não autorizada nos arquivos entregues; identifiquei que o script pode deixar de detectá-la.

A observação ficou restrita ao pacote deste diretório, sem rede, alterações ou compilação do produto.

**Matriz pedido → critério → observação**

| Parte do pedido | Critério | Observação própria | Estado |
|---|---|---|---|
| S01, Plugins e seis páginas de Configurações iguais ao canvas com os mesmos dados — REQ-02 | AC-01 | Comparei capturas e renders. Regiões, ordem, textos, ícones e proporções correspondem, consideradas as adaptações registradas e as animações dos gráficos. | APPROVED |
| Chrome: título, dez menus, ferramentas, trilho, abas e status — REQ-01 | AC-02 | Composição e dimensões sustentadas pelas imagens e constantes do código. Conferidos Plugins com/sem painel e Tarefas. | APPROVED |
| Dados reais ou indisponibilidade explícita fora da demonstração — REQ-03 | AC-03 | Não encontrei fixture apresentado como dado real. Leitura parcial distingue limite e entradas ilegíveis. | APPROVED |
| Demonstração exclusiva, rotulada e sem histórico — REQ-04 | AC-04 | Entrada exige exatamente `OX_DEMO=1`; abertura, criação e execução reais são bloqueadas; histórico é protegido antes de iniciar IO. | APPROVED |
| S02, painel, três temas e largura mínima — REQ-05 | AC-05 | Capturas examinadas permanecem legíveis; áreas maiores têm rolagem, sem sobreposição identificada. | APPROVED |
| Teclado e destinos preservados — REQ-06 | AC-06 | Predicados de disponibilidade coincidem entre renderização e foco nos estados examinados; paleta e menus vazios tratados corretamente. | APPROVED |
| Geração, formatação, lint e testes — REQ-07 | AC-07 | Logs brutos registram sucesso em todos os comandos exigidos. | APPROVED |
| Cores provenientes dos tokens; arte do canvas; SVG sem texto — REQ-08 | AC-08 | Regeneração em memória coincide integralmente com os arquivos entregues; 110 símbolos e assinaturas sem elementos de texto. | APPROVED |
| Preservação, escopo, dependências, ações vedadas e documentos — REQ-09 | AC-09 | Logs passam e contagens são reproduzíveis, mas o classificador tem falsos negativos para acréscimos preexistentes removidos junto de outra alteração. | REJECTED |

Não identifiquei requisito substantivo do pedido original sem correspondência nos ACs. A exigência de comparar e refazer está operacionalizada principalmente por AC-01, AC-02 e AC-05.

**Comandos e resultados**

Os comandos abaixo são **os registrados nos logs**, não reexecutados neste ambiente:

| Comando registrado | Input de evidência | Exit |
|---|---|---:|
| `python3 tools/build_design.py --check` | `logs/build-design.log` | 0 |
| `python3 tools/build_canvas_icons.py --check` | `logs/canvas-icons.log` | 0 |
| `python3 tools/check_contrast.py` | `logs/contrast.log` | 0 |
| `cargo fmt --all --check` | `logs/fmt.log` | 0 |
| `env CLIPPY_CONF_DIR=~/Projetos/ox/scripts/config/native/clippy cargo clippy --workspace --all-targets --locked --offline -- -W clippy::all -W clippy::pedantic -W clippy::nursery -W clippy::cargo -D warnings` | `logs/clippy.log` | 0 |
| `cargo test --workspace --locked --offline` | `logs/test.log` | 0 |
| `python3 sdd/tasks/REDESIGN-CANVAS-20261212/verificacao/restricoes.py` | `logs/restricoes.log` | 0 |
| `python3 sdd/tools/validate.py --root . --task REDESIGN-CANVAS-20261212 --matrix` | `logs/sdd-matrix.log` | 0 |

Na observação independente executei `rg`, `nl`, `sed` e programas `python3 -B` via stdin para comparar conteúdo, examinar XML SVG, recalcular geração e exercitar o classificador isolado em memória. As verificações de igualdade e contagem terminaram com **exit 0**. O ensaio adicional de classificação terminou com **exit 1: dois contraexemplos falharam**. A visualização de imagens não possui exit de processo aplicável.

**AC-01 — APPROVED**

Método: comparação visual direta de `capturas/demo-1600x1000/` com `oraculo/render/`, usando também as fontes correspondentes em `oraculo/canvas/` como oráculo. Inputs: S01, S12 e Geral, Teclado, Modelos, Agentes, Permissões e Execução de S13; adaptações em `adaptacoes-e-capturas.md`. Comandos: visualização das imagens e leitura das fontes, sem execução do aplicativo.

Esperado: correspondência visual, ressalvadas adaptações registradas, sem achado médio ou superior. Observado: estrutura, alinhamento das principais regiões, tabelas e hierarquia correspondentes. As diferenças mais evidentes — assinatura, rótulo de demonstração, atalhos reais, opções efetivamente disponíveis e gráficos completos — estão registradas. Não encontrei divergência visual média ou superior.

**AC-02 — APPROVED**

Método: imagens de S12 com/sem painel e Tarefas, cruzadas com `chrome.rs`, `dock.rs` e `views.rs`. Inputs: capturas demo dessas três cenas e renders Plugins/Tarefas. Comandos: visualização e inspeção textual, exit 0 nas leituras.

Esperado: título 38, ferramentas 34, abas 30, trilho 46, status escuro e composição do canvas. Observado: constantes em `material/ox-ui/desktop/chrome.rs:18` e faixa de abas em `material/ox-ui/desktop/dock.rs:93`; imagens coerentes com essas medidas, incluindo as bordas registradas. O conteúdo central de Tarefas foi excluído da comparação conforme o contrato.

**AC-03 — APPROVED**

Método: inspeção dos caminhos de renderização alcançáveis, scanner, histórico, testes existentes e capturas reais. Inputs: `desktop.rs`, `start.rs`, `plugins.rs`, `settings.rs`, `views.rs`, `project_facts.rs`, `project_store.rs`, `shell.rs`, `workbench.rs` e `logs/test.log`. Comandos: inspeção com `rg`/`nl` e conferência de logs, exit 0.

Esperado: dados reais ou ausência explicada; desconhecido não apresentado como zero. Observado:

- Plugins, agentes, provedores, sessões e métricas não integrados mostram ausência ou indisponibilidade com motivo.
- Arquivos embutidos do editor têm origem declarada no build e aviso de que não representam o projeto selecionado (`views.rs:759`).
- Falhas de enumeração, tipo, nome UTF-8 e metadados marcam `unreadable`; tamanho ilegível não vira zero (`project_facts.rs:166`, `:180`, `:185`, `:191`, `:212`).
- Limites e entradas ilegíveis são causas separadas; a mensagem contempla limite, ilegibilidade ou ambos (`start.rs:34`), inclusive quando nenhuma linguagem foi encontrada (`start.rs:1493`).
- Contagem de arquivos parcial é rotulada; falha completa mostra “Indisponível” (`start.rs:1639`).

Links, diretórios ocultos/de build e extensões não reconhecidas são exclusões declaradas do escopo da leitura, não erros silenciosamente convertidos em métricas completas.

**AC-04 — APPROVED**

Método: inspeção dos guardas antes de IO/execução, testes existentes e rótulos nas capturas. Inputs: `demo.rs`, `desktop.rs`, cabeçalhos/status em `start.rs`, `chrome.rs`, `settings.rs` e `logs/test.log`. Comandos: inspeção textual, exit 0; testes registrados no comando do workspace, exit 0.

Esperado: fixture somente com `OX_DEMO=1`, rótulo em todas as superfícies com dados fictícios e histórico intocado. Observado: comparação exata em `demo.rs:9`; inicialização em `desktop.rs:619`; retorno antes do worker de histórico em `desktop.rs:632`. Abertura/criação, seletor de pasta e execução são bloqueados em `desktop.rs:757`, `:1292` e `:1342`.

O rótulo aparece nas janelas de entrada, bancada, Configurações e título nativo. Os testes verificam não início das operações de histórico e recusa de pastas/execução reais (`desktop.rs:3811` e `:3956`). Não há medição independente antes/depois do arquivo de recentes neste pacote; a conclusão também se apoia nos guardas examinados.

**AC-05 — APPROVED**

Método: revisão das capturas demo/real de S02 e painel; S01/S02/S12/S13 em Escuro e Alto contraste; seis capturas a 1024×768. Inputs: as três pastas de `capturas/`, `DESIGN.md`, adaptações e log de contraste. Comandos: visualização das imagens; conferência do log com Python, exit 0.

Esperado: linguagem do canvas, legibilidade e ausência de cortes que impeçam uso. Observado: campos, botões, avisos e painéis coerentes; composição estreita de Plugins acomoda Host/Sugeridos abaixo do detalhe; conteúdo vertical extenso usa rolagem. O log contém **144 verificações de contraste, nenhuma falha**. A largura mínima foi observada nas cenas fornecidas, sem ampliar a conclusão para combinações não capturadas.

**AC-06 — APPROVED**

Método: comparação dos predicados da renderização com `controls()`, mensagens de ativação, modalização, alcance e testes existentes. Inputs: `desktop.rs`, `start.rs`, `plugins.rs`, `settings.rs`, `chrome.rs`, `dock.rs`, `views.rs`, teste nativo e log. Comandos: inspeção textual, exit 0; testes registrados, exit 0.

Esperado: controles operáveis por mouse presentes na ordem de foco, sem destinos perdidos. Observado:

- S01/S02 usam os mesmos predicados para campos, botões e foco nos estados ocupado, fechando, histórico em operação e confirmação de redefinição (`desktop.rs:1107`; `views.rs:434`; `start.rs:884`).
- Busca de Plugins integra o foco; linhas filtradas compartilham a mesma lista entre renderização e teclado (`plugins.rs:36`, `:44`, `:283`).
- Filtros de S01, inclusive linguagem residual, compartilham disponibilidade (`desktop.rs:585`).
- Filtros precedem avisos de histórico e linhas (`desktop.rs:1172`).
- Inspeção por ponteiro só é instalada quando as linhas podem participar do foco (`start.rs:1023`).
- Paleta segue **Fechar → pesquisa → resultados** (`desktop.rs:977`).
- Tab/Shift+Tab retornam sem indexar uma lista vazia em menus sem ações (`desktop.rs:1887`).
- Os 27 destinos constam da navegação/paleta; há teste de alcance (`desktop.rs:3230`).

Na barra de ferramentas real, comandos e combos sem ação ficam rebaixados e recebem motivo no hint (`chrome.rs:799`, `:835`, `:904`, `:1008`). Em demonstração, a aparência habilitada sem ação segue a adaptação registrada.

**AC-07 — APPROVED**

Método: exame crítico dos logs brutos e dos testes relevantes aos critérios. Inputs: logs de geração, fmt, clippy e testes; fontes dos testes. Comandos e exits: tabela acima.

Esperado: exit 0 nos checks exigidos. Observado: todos passam; o clippy registrado inclui os grupos estritos do projeto e `-D warnings`. O conjunto de testes de `ox-ui` registra **106 aprovados e um helper ignorado**, sem falha. Não reexecutei a suíte.

**AC-08 — APPROVED**

Método: busca de construções de cor; regeneração em memória; análise XML dos SVGs. Inputs: fontes atuais, `tokens.json`, geradores, `canvas_icons.rs`, canvas e `identity/*.svg`. Comandos: `rg` e `python3 -B` via stdin, exit 0; geradores registrados com `--check`, exit 0.

Esperado: cores originadas em tokens ou arte gerada, monocromáticos tingidos por papel e SVG sem texto. Observado: igualdade integral dos tokens gerados e dos **110 símbolos** gerados. Nenhum `text`/`tspan` encontrado nos símbolos resultantes ou assinaturas.

A busca encontra `Color::from_rgb` em misturas calculadas de papéis existentes (`kit.rs:993` e `design.rs:367`), correspondentes às adaptações de contraste. Não são cores literais independentes. Os hexadecimais restantes fora da arte gerada são comentários.

**AC-09 — REJECTED**

Método: inspeção do script/log, comparação em três vias dos 19 arquivos e ensaios independentes do classificador em memória. Inputs: `material/preexistentes/{head,base,atual}`, manifests/proveniência, documentos e `logs/restricoes.log`. Comandos: comparação Python, exit 0; ensaio adicional de classificação, **exit 1**.

Esperado: restrições sustentadas por evidência e reversões aceitas somente nas exceções autorizadas.

Observado favorável:

- Reproduzi **165 trechos mantidos, 57 reescritos, três revertidos e dezesseis parcialmente revertidos**.
- As três reversões totais correspondem a `glyphs.rs`, `panes.rs` e `mod glyphs;`.
- A antiga quarta reversão de `hint.rs` não permanece: base→atual contém somente três inserções; nenhuma linha da base foi removida ou substituída. `hover` e `Focus` estão preservados.
- Os dezesseis pontos parciais coincidem com a lista vigente: os quinze anteriores mais `views.rs:527`, autorizado expressamente em `contrato.md:50`.
- Manifest do ox-ui idêntico à base; hashes dos manifests do workspace coincidem com a proveniência.
- Âncoras documentais presentes; logs registram HEAD, índice, refs e execuções do automate conforme o esperado.

**Achado F-01 — severidade Média; bloqueia AC-09.** O classificador reconhece perda de acréscimos somente quando o alinhamento produz `delete`. Quando a exclusão é agrupada com alteração anterior em um `replace`, ela pode ser classificada como “reescrito” e escapar da lista de reversões. Evidência: [restricoes.py:219](/tmp/claude-1000/s/722254500643/scratchpad/verificador-r14/material/tools/restricoes.py:219), [restricoes.py:244](/tmp/claude-1000/s/722254500643/scratchpad/verificador-r14/material/tools/restricoes.py:244) e filtragem de exceções em `material/tools/restricoes.py:329`.

Contraexemplos executados contra as funções extraídas do próprio script:

| HEAD | Base | Atual | Observado | Esperado para a edição preexistente |
|---|---|---|---|---|
| `a,b,c` | `a,x,b,c` | `A,b,c` | reescrito | reversão total do acréscimo `x` |
| `a,b` | `a,x,y,b` | `A,y,b` | reescrito | reversão parcial: `x` removido, `y` preservado |

Confirmei também o mecanismo usando bytes reais de `project_store.rs`, **somente em memória**: remover o import preexistente da linha 13 da base e reordenar o import anterior resulta em “reescrito”. Nos arquivos efetivamente entregues, esse trecho está preservado; base e atual são iguais.

Assim, a coincidência das contagens com o log não demonstra, por si só, ausência de reversões adicionais entre os 57 trechos classificados como reescritos.

**Cobertura e lacunas**

Foram cobertos os nove requisitos, os nove ACs e os pontos especiais sobre isolamento, foco, leitura parcial, SVGs, indisponibilidade e preservação. Não encontrei outro achado médio ou superior nas superfícies examinadas.

Permanecem estes limites de evidência:

- Publicação e remedição F0/Q08 não são integralmente observáveis localmente, como o script declara em `restricoes.py:8`.
- Preservação fora do instantâneo e manifests do workspace usam também `mtime`; reescritas não recebem julgamento semântico pelo script (`restricoes.py:87` e `:165`).
- O pacote não contém o arquivo completo do instantâneo-base nem o repositório original para repetir integralmente AC-09; sua integridade global depende do log fornecido.
- Estados interativos foram examinados por código e resultados existentes; não houve nova jornada nativa nesta verificação.
- A seção final de conclusão do registro não foi fornecida para observação.