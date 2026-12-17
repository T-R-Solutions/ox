**Parecer: AC-01…AC-09 APPROVED nos métodos e limites do contrato vigente.** Não encontrei impedimento técnico ao aceite. Há uma ressalva de baixa severidade sobre os rótulos do classificador de preservação, detalhada abaixo; ela não permite alterações sem autorização.

Trabalhei exclusivamente neste diretório, sem rede, compilação, edição ou execução da suíte. Inspecionei as 39 capturas nativas, os renders pertinentes, fontes, logs e os bytes dos 19 arquivos preexistentes.

**Matriz pedido → critério → observação**

| Parte do pedido / requisito | Critério | Observação independente |
|---|---|---|
| Reproduzir S01, Plugins e seis páginas de Configurações — REQ-02 | AC-01 | Regiões, composição, textos, ícones e proporções compatíveis com o canvas, consideradas as adaptações registradas. |
| Refazer o chrome preservando destinos — REQ-01 | AC-02, AC-06 | Dimensões 38/34/30 e trilho 46 declaradas no código e compatíveis com as capturas; menus, explorador e paleta preservam acesso aos destinos. |
| Mostrar apenas informação real ou indisponibilidade justificada — REQ-03 | AC-03 | Não identifiquei valores fictícios apresentados como dados do projeto fora da demonstração. Leituras parciais informam suas causas. |
| Demonstração explícita e separada — REQ-04 | AC-04 | Ativação por igualdade exata com `OX_DEMO=1`; rótulos nas superfícies; histórico e operações em pastas reais bloqueados. |
| S02, painel de ferramentas, temas e largura mínima — REQ-05 | AC-05 | Capturas legíveis; conteúdo excedente usa rolagem. Estados indisponíveis conservam a linguagem visual. |
| Teclado e controles operáveis — REQ-06 | AC-06 | Condições de disponibilidade das views e de `controls()` correspondem nos estados solicitados de S01/S02. |
| Manter geração, formatação, lint e testes — REQ-07 | AC-07 | Logs registram exit 0, inclusive no clippy estrito. |
| Cores por tokens e arte gerada, SVG sem texto — REQ-08 | AC-08 | Busca sem ocorrências proibidas; regeneração em memória reproduziu tokens e 110 ícones exatamente. |
| Preservar base, dependências, escopo e entregáveis — REQ-09 | AC-09 | Alterações preexistentes conferidas contra as autorizações vigentes; manifests e âncoras conferidos; limites históricos explicitados. |
| Analisar criteriosamente e refazer divergências relevantes | AC-01, AC-02, AC-05 | A revisão visual independente não encontrou divergência de severidade média ou superior que exigisse refação. |

Não identifiquei requisito funcional ou visual do pedido sem critério correspondente. O preenchimento da seção 9, exigido para o encerramento administrativo, não consta deste pacote.

**Comandos e resultados disponíveis**

Os comandos abaixo foram **registrados nos logs fornecidos**, não executados novamente:

| ID | Comando registrado | Exit / evidência |
|---|---|---|
| L1 | `python3 tools/build_design.py --check` | **0**, `logs/build-design.log:3` |
| L2 | `cargo fmt --all --check` | **0**, `logs/fmt.log:2` |
| L3 | `env CLIPPY_CONF_DIR=~/Projetos/ox/scripts/config/native/clippy cargo clippy --workspace --all-targets --locked --offline -- -W clippy::all -W clippy::pedantic -W clippy::nursery -W clippy::cargo -D warnings` | **0**, `logs/clippy.log:3` |
| L4 | `cargo test --workspace --locked --offline` | **0**, `logs/test.log:488` |
| L5 | `python3 tools/build_canvas_icons.py --check` | **0**, `logs/canvas-icons.log:3` |
| L6 | `python3 tools/check_contrast.py` | **0**, `logs/contrast.log`; 144 pares aprovados nos três temas |
| L7 | `python3 sdd/tasks/REDESIGN-CANVAS-20261212/verificacao/restricoes.py` | **0**, todas as verificações PASS; `logs/restricoes.log:1183` |
| L8 | `python3 sdd/tools/validate.py --root . --task REDESIGN-CANVAS-20261212 --matrix` | **0**, `logs/sdd-matrix.log` |

Na observação própria:

- `rg -n 'from_rgb|Color::new|#[0-9a-fA-F]{3,8}\b|from_rgba|Color::(BLACK|WHITE)' material/ox-ui/desktop.rs material/ox-ui/desktop --glob '!canvas_icons.rs'`: **exit 1, nenhuma ocorrência**.
- `rg -n '<text\b|<tspan\b|foreignObject' material/identity material/ox-ui/desktop/canvas_icons.rs`: **exit 1, nenhuma ocorrência**.
- Análises com `python3 -B -`, somente em memória: **exit 0**. Extraí as funções pertinentes por AST, comparei a geração com os arquivos entregues e apliquei o classificador aos bytes de `head/base/atual`, usando `splitlines(keepends=True)`.
- Inspeção das imagens por `view_image`: concluída; exit de processo não se aplica.

**AC-01 — APPROVED.** Método: comparação visual independente, região por região, entre as oito telas de demonstração e seus oráculos a 1600 px. Inputs: `oraculo/{canvas,render}/Main`, `Plugins`, `CfgGeral`, `CfgTeclado`, `CfgModelos`, `CfgAgentes`, `CfgPermissoes`, `CfgVerificacao`; capturas correspondentes em `capturas/demo-1600x1000/`; adaptações registradas. Comando adicional: nenhum; imagens abertas com sucesso.

Esperado: correspondência visual, com diferenças restritas às adaptações e nenhum achado médio ou superior. Observado: composição, alinhamentos, painéis, tabelas, formulários, marcas e hierarquia compatíveis. Diferenças de assinatura, foco, opções realmente disponíveis e rodapé estão registradas. Nos gráficos, considerei a animação incompleta dos renders; não interpretei barras ausentes no oráculo como valores zero.

**AC-02 — APPROVED.** Método: capturas de Plugins com/sem painel e de Tarefas, mais inspeção das dimensões e composição. Inputs: `oraculo/render/{Plugins,Tarefas}.png`, capturas correspondentes, `material/ox-ui/desktop/{chrome,dock}.rs`. Comando: inspeção textual e visual, sem execução do aplicativo.

Esperado: título 38, ferramentas 34, abas 30, trilho 46, status escuro e ordem do canvas. Observado: constantes em `chrome.rs:18`, `:19`, `:20`; faixa de abas em `dock.rs:93`; composição consistente nas capturas. Considerei as réguas de um pixel registradas nas adaptações. O conteúdo de Tarefas permaneceu fora da comparação visual, conforme o escopo.

**AC-03 — APPROVED.** Método: inspeção dos caminhos de renderização e das fontes dos valores; confronto com capturas reais e L4. Inputs: `desktop.rs`, `desktop/{start,plugins,settings,project_facts,views,chrome}.rs`, `shell.rs`, `workbench.rs`, `local_task.rs`, capturas reais e `logs/test.log`.

Esperado: informação real ou estado vazio/indisponível com motivo, sem fixture do canvas. Observado:

- Agentes, provedores, plugins, métricas e sessões sem integração aparecem indisponíveis; o diff fictício está condicionado à demonstração em `views.rs:895`.
- O editor mostra fontes reais incorporadas no build, identificadas como tal, sem atribuí-las ao diretório selecionado: `views.rs:694` e `:762`.
- Branch, linguagens e recentes têm origem na leitura ou no histórico. Dados dos projetos locais usados nas capturas reais são fixtures de ensaio lidos pelo fluxo real, não carga do modo de demonstração.
- Falhas de diretório, entrada, tipo e tamanho marcam `unreadable`, em vez de contribuírem com um tamanho fictício zero: `project_facts.rs:166`, `:180`, `:185`, `:212`.
- Nomes não UTF-8 também marcam leitura parcial: `project_facts.rs:189`.
- As mensagens distinguem limite, entradas ilegíveis ou ambos, inclusive sem linguagens reconhecidas: `start.rs:34`, `:1493`, `:1540`.

O log registra aprovação dos testes de renderização real, limites e nome não UTF-8 em `logs/test.log:176`, `:210`, `:287` e `:290`.

**AC-04 — APPROVED.** Método: seguir inicialização, acesso ao histórico, operações de projeto e execução; observar rótulos e L4. Inputs: `desktop/demo.rs`, `desktop.rs`, `desktop/{start,chrome,settings}.rs`, capturas de demonstração.

Esperado: fixture apenas com `OX_DEMO=1`, todas as superfícies com dados demonstrativos rotuladas e histórico intocado. Observado:

- Comparação exata com `"1"` em `demo.rs:9`, usada pela inicialização em `desktop.rs:619`.
- Leitura e escrita do histórico retornam antes de iniciar trabalho em demonstração: `desktop.rs:631`.
- Abertura/criação, seletor de pasta e execução são bloqueados antes dos respectivos efeitos: `desktop.rs:753`, `:1288`, `:1341`.
- Rótulos constam no rodapé de entrada, status da bancada, cabeçalho de Configurações e título da janela: `start.rs:411`, `chrome.rs:1306`, `settings.rs:308`, `chrome.rs:483`.

Não encontrei caminho alcançável que permita à demonstração abrir, criar ou executar em pasta real. L4 registra os testes pertinentes em `logs/test.log:206`, `:288` e `:289`.

**AC-05 — APPROVED.** Método: revisão das capturas de S02 e painel; temas Escuro/Alto contraste; seis capturas de 1024×768; inspeção da rolagem e L6. Inputs: `capturas/real-{1600x1000,1024x768}/`, capturas de demonstração, `DESIGN.md`, `surfaces.md`, `views.rs`, `plugins.rs`, `settings.rs`.

Esperado: linguagem do canvas e leitura sem sobreposição ou corte impeditivo. Observado: campos, cabeçalhos, botões e estados vazios consistentes. Em 1024×768, o conteúdo excedente de Configurações e do inspetor de S01 tem rolagem; não encontrei sobreposição impeditiva. Plugins reorganiza Host/Sugeridos abaixo do detalhe na largura reduzida, conforme registrado. L6 aprova os 144 pares examinados; isso complementa a revisão visual, sem substituir a avaliação de layout.

**AC-06 — APPROVED.** Método: cruzar controles renderizados e ações com `controls()`, verificar mensagens de ativação e alcance, confrontar L4. Inputs: `desktop.rs`, `desktop/{start,views,plugins,settings,chrome,dock}.rs`, `workbench.rs`, testes e log.

Esperado: correspondência entre ações do mouse e foco, ordem visual e destinos alcançáveis. Observado:

- Plugins: busca real indisponível e excluída do foco; busca demonstrativa operável e incluída: `plugins.rs:44` e `:293`.
- S01: filtros usam os mesmos predicados na view e na ordem; o filtro residual de linguagem permanece operável quando há recentes e pode voltar a “Todas”: `desktop.rs:585`, `:590`; `start.rs:147`.
- A ordem é cabeçalho/filtros → avisos/confirmadores → linhas → inspetor/ações: `desktop.rs:1172`.
- Ocupado, fechando, histórico em operação e seletor pendente retiram as ações correspondentes de S01/S02 usando `project_available()`: `desktop.rs:580`, `:1107`; `views.rs:434`.
- Confirmar e cancelar redefinição usam a mesma disponibilidade da ordem: `start.rs:908`; `desktop.rs:1184`.
- Inspeção pelo ponteiro só é instalada com as linhas operáveis: `start.rs:1023`; o handler real também exige disponibilidade em `desktop.rs:1608`.
- Paleta: Fechar → pesquisa → resultados, em `desktop.rs:977`, correspondendo a `views.rs:1201`.
- Menus sem ações têm lista vazia tratada antes de indexação ou módulo: `desktop.rs:1887`; também há proteção nas setas em `:1728`.
- Comandos e combos sem ação da barra real aparecem indisponíveis e recebem motivo por hint: `chrome.rs:751`, `:829`, `:898`, `:968`. A aparência demonstrativa habilitada está entre as adaptações.

L4 registra testes de alcance, foco, menus e filtros aprovados. Os ensaios X11 estão ignorados nesse comando; não os tratei como executados.

**AC-07 — APPROVED.** Método: inspeção dos comandos, resultados e exits de L1–L4. Inputs: logs de geração, fmt, clippy e testes.

Esperado: exit 0, admitida a exceção contratual de lint preexistente. Observado: todos terminam com **0**; nenhuma exceção de clippy foi necessária. O bloco de `ox-ui` registra **106 aprovados e um helper ignorado**, em `logs/test.log:292`. Os **11 testes gráficos ignorados**, em `:45`, não constituem evidência de execução nativa. Nenhuma compilação foi feita nesta verificação.

**AC-08 — APPROVED.** Método: buscas próprias, inspeção de tintura, XML e regeneração em memória. Inputs: `tokens.json`, `tokens.rs`, `desktop/canvas_icons.rs`, `identity/*.svg`, geradores, fontes do canvas e L1/L5.

Esperado: cores de interface por tokens; arte multicolorida gerada do canvas; SVG sem texto. Observado: nenhuma ocorrência proibida na busca; geração exata de tokens e dos **110 ícones**; XML dos ícones e assinaturas sem `text`, `tspan` ou `foreignObject`. Monocromáticos recebem papel em `kit.rs:47`; arte multicolorida é carregada em `kit.rs:55`. Letras dos símbolos são convertidas em traços pelo gerador, em `build_canvas_icons.py:29`.

**AC-09 — APPROVED, com os limites expressos abaixo.** Método: revisão de L7/L8 e do script; comparação própria dos bytes dos 19 arquivos; confronto das listas autorizadas; hashes/manifests e âncoras documentais. Inputs: `material/tools/restricoes.py`, `alterados-autorizados-r14.txt`, `preexistentes/{head,base,atual}`, manifests, proveniência, documentos e logs.

Esperado: verificações PASS/exit 0, preservação das alterações sem autorização e entregáveis presentes. Observado:

- Reproduzi os totais: **165 mantidos, 18 preservados com acréscimos, 40 reescritos, três revertidos e quinze revertidos em parte**.
- Os **58 trechos alterados** coincidem exatamente com as autorizações; nenhuma alteração não autorizada ou autorização obsoleta apareceu.
- As cópias atuais dos fontes/ensaio coincidem com os respectivos bytes em `preexistentes/atual`.
- As três reversões totais são `glyphs.rs`, `panes.rs` e a declaração `mod glyphs;`.
- **Não há quarta reversão atual em `hint.rs`**: o diff base→atual contém somente inserções; `hover`, `Focus` e as demais linhas da base permanecem preservados.
- A comparação usa bytes e terminadores, sem decodificação, normalização de espaços ou descarte de linhas vazias: `restricoes.py:431`.
- Para trechos com linhas acrescentadas, a dispensa exige apenas inserções na janela; para exclusões preexistentes, impede reinserção das linhas retiradas: `restricoes.py:268`.
- Reescritas e reversões parciais exigem a mesma lista exata: `restricoes.py:445`.
- Manifest do ox-ui idêntico à base; hashes dos manifests atuais coincidem com a proveniência fornecida.
- Âncoras presentes em `ide-shell.md:46`, `surfaces.md:57`, `DESIGN.md:564` e `project-ancora.txt:1`.

Considerei todas as emendas de `contrato.md:43`: a lista vigente é composta pelas três reversões totais, pelos dezesseis pontos após a emenda da rodada 13 e pelos 39 pontos autorizados na rodada 14. A lista original de quinze pontos não é o contrato completo vigente.

**Achado de baixa severidade — precisão dos rótulos do classificador.** Em [restricoes.py](/tmp/claude-1000/s/722254500643/scratchpad/verificador-r20/material/tools/restricoes.py:254), a perda é detectada como reversão parcial pelo ramo `delete`; uma perda agrupada em `replace` pode receber “reescrito”.

Confirmei em memória:

```text
HEAD:  a, b
base:  a, x, y, b
atual: A, y, b
resultado: reescrito
```

Nos bytes entregues, o trecho `preexistentes/base/application/crates/ox-ui/src/desktop.rs:23` perde `mod panes;`, preservando `mod plugins;` e `mod project_facts;`, mas também recebe “reescrito”. Portanto, **os rótulos não constituem uma distinção completa entre perda parcial e reescrita**. Isso não dispensa autorização: ambos os estados entram no gate de `restricoes.py:448`. A emenda de `contrato.md:54` admite expressamente essa limitação e exige autorização para ambos; por isso o achado não reprova AC-09.

**Cobertura e lacunas.** A revisão cobriu todas as capturas fornecidas, os estados e casos especiais solicitados por inspeção estática, os logs dos checks e a preservação dos 19 arquivos. Não encontrei achado visual médio ou superior nem violação obrigatória comprovada.

Permanecem estes limites de evidência:

- Não executei o aplicativo nem reproduzi falhas de leitura ou estados transitórios nativamente; nesses casos, a evidência é código e testes registrados.
- O arquivo-base compactado e o patch-base não estão disponíveis para recalcular seus hashes; sua integridade é sustentada por L7.
- Fora do instantâneo, o script usa **mtime** como aproximação de preservação; manifests do workspace também recebem essa verificação temporal: `restricoes.py:95` e `:474`.
- HEAD atual, índice vazio, reflogs e logs do automate sustentam os estados observados; não provam ausência absoluta de ações históricas posteriormente desfeitas.
- Remedição F0/Q08 e publicação são explicitamente não observáveis por completo no repositório: `restricoes.py:8`.
- Não atesto preenchimento da seção 9 nem encerramento administrativo da tarefa.