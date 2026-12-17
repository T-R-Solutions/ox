**Parecer da rodada: REJECTED.** Há falhas comprovadas nos AC-01 e AC-06, além de lacunas que impedem concluir o AC-03 globalmente. Os logs sustentam o AC-07.

Trabalhei somente com o pacote deste diretório, por leitura. Não compilei, executei o aplicativo, alterei arquivos nem acessei a rede.

| AC | Estado |
|---|---|
| AC-01 | **REJECTED** |
| AC-02 | **APPROVED** |
| AC-03 | **INCONCLUSIVE** |
| AC-04 | **APPROVED** |
| AC-05 | **APPROVED**, no recorte expresso do critério |
| AC-06 | **REJECTED** |
| AC-07 | **APPROVED**, pelos logs fornecidos |
| AC-08 | **APPROVED**, pelo método definido |

Os aceites acima se referem aos critérios observados. Não constituem aceite integral da tarefa.

**Matriz pedido → critério → observação**

| Parte do pedido/contrato | Critério | Observação independente |
|---|---|---|
| Reproduzir S01 com os mesmos dados | REQ-02 / AC-01 | Composição, tabela, inspetor, marcas e agrupamentos correspondem substancialmente ao canvas. Considerei as adaptações de assinatura, filtro e cartão Novo projeto. |
| Reproduzir S12 | REQ-02 / AC-01 | Três painéis, lista, detalhe, permissões e gráficos correspondem substancialmente. Não tratei os gráficos ainda animados do oráculo como valores finais. |
| Reproduzir as seis páginas de S13/S14 | REQ-02 / AC-01 | As seis foram comparadas. Geral e aparência apresenta valores diferentes do canvas sem adaptação registrada correspondente; achado F-01. |
| Chrome: título, dez menus, seletor, branch, pesquisa, agentes, configurações e perfil | REQ-01 / AC-02 | Ordem e composição confirmadas em S12 e Tarefas. Código compartilhado sustenta as demais superfícies da bancada. |
| Alturas 38/34/30, trilho 46 e status escuro | REQ-01 / AC-02 | Dimensões declaradas e regiões das capturas correspondem ao HTML, incluindo os separadores existentes no oráculo. |
| Todos os destinos alcançáveis | REQ-01 / AC-06 | A paleta enumera `Surface::ALL`; menus, explorador e dock oferecem caminhos adicionais. Isso não elimina as falhas de foco encontradas. |
| Nenhum valor fictício no uso normal | REQ-03 / AC-03 | Não identifiquei vazamento do fixture nas superfícies fornecidas e examinadas. Falta material para concluir a afirmação sobre **qualquer** superfície alcançável. |
| Demonstração somente com `OX_DEMO=1` | REQ-04 / AC-04 | Comparação textual exata no carregamento; valor padrão é `false`. |
| Demonstração separada, rotulada e sem histórico | REQ-04 / AC-04 | Guardas nas duas entradas de histórico identificadas; rótulo nos três layouts de janela e no título. |
| S02 e painel de ferramentas na linguagem do canvas | REQ-05 / AC-05 | Campos, ações, cabeçalhos, abas e estados vazios coerentes nas capturas exigidas. |
| Três temas legíveis | REQ-05 / AC-05 | S02 e S12, incluindo dock, legíveis nos três temas fornecidos. A evidência anunciada de S01 nos temas derivados está incorreta; F-04. |
| Ações de mouse também acessíveis por teclado | REQ-06 / AC-06 | Falha com a paleta aberta e no caminho manual de abertura em demonstração; F-02 e F-03. |
| Geração, fmt, clippy e testes aprovados | REQ-07 / AC-07 | Quatro comandos exigidos registrados com exit 0. Ensaios nativos estão ignorados nesse teste do workspace. |
| Cores exclusivamente em tokens/arte permitida | REQ-08 / AC-08 | Nenhuma ocorrência na busca ampliada; tokens e tabela de ícones reproduzidos exatamente em memória. |
| Não adicionar dependências/features do Iced | **Sem AC explícito** | Manifest do ox-ui atual é idêntico ao instantâneo-base. Hashes atuais conferem com a proveniência. Falta comparação independente das bases de todos os manifests. |
| SVG sem texto | Parcialmente AC-08 | Os 110 símbolos gerados passam pela transformação sem `<text>`. SVGs da assinatura não foram incluídos. |
| Preservar alterações preexistentes | **Sem AC explícito** | Sem base/diff dos fontes, não verificável. |
| Respeitar caminhos autorizados e proibições de execução/publicação | **Sem AC explícito** | O pacote não permite auditar integralmente as ações anteriores. Esta verificação respeitou o limite somente leitura. |
| Entregar spec, DESIGN.md, surfaces.md, SDD e seção 9 | **Sem AC explícito** | Documentos/resultados de entrega não estão disponíveis para conferência integral. |
| Analisar e refazer até corresponder | AC-01/02/05 e regra de conclusão | Ainda há divergências e falhas; a condição de conclusão não foi atingida. |

A ausência de critérios para restrições e entregáveis é uma lacuna de cobertura impeditiva pelo próprio [papel-verificador.md:19](/tmp/claude-1000/s/722254500643/scratchpad/verificador-r2/papel-verificador.md:19).

**Comandos e exits**

Estes são os comandos registrados nos logs; não os executei novamente:

| Input | Comando registrado | Exit |
|---|---|---:|
| `logs/build-design.log` | `python3 tools/build_design.py --check` | 0 |
| `logs/fmt.log` | `cargo fmt --all --check` | 0 |
| `logs/clippy.log` | `env CLIPPY_CONF_DIR=/home/rodrigo/Projetos/ox/scripts/config/native/clippy cargo clippy --workspace --all-targets --locked --offline -- -W clippy::all -W clippy::pedantic -W clippy::nursery -W clippy::cargo -D warnings` | 0 |
| `logs/test.log` | `cargo test --workspace --locked --offline` | 0 |
| `logs/canvas-icons.log` | `python3 tools/build_canvas_icons.py --check` | 0 |
| `logs/contrast.log` | `python3 tools/check_contrast.py` | 0 |

Minha observação utilizou `rg --files`, buscas com `rg -n`, leituras com `nl -ba … | sed -n …`, visualização dos PNGs e scripts `python3 -B -` somente em memória. Os comandos de auditoria retornaram exit 0. As sondas próprias produziram:

- `tokens_match=True`;
- `icons_count=110`, `icons_match=True`;
- `literal_color_hits=[]`;
- hashes dos quatro manifests conferentes;
- 144 pares de contraste aprovados, distribuídos nos três temas;
- 39 capturas nativas com as dimensões anunciadas: 33 de 1600×1000 e seis de 1024×768.

Os geradores têm caminhos fixos referentes ao repositório original. Para evitar acesso fora do pacote, carreguei suas funções e comparei seus resultados **em memória**, usando explicitamente `material/tokens.json`, `oraculo/canvas/` e os arquivos gerados fornecidos.

**Verificação por AC**

1. **AC-01 — REJECTED**

   **Método e inputs:** comparação visual própria de S01, S12 e das seis páginas de S13 em `capturas/demo-1600x1000/` com `Main`, `Plugins` e `Cfg*.png`; inspeção dos respectivos HTMLs, `settings.rs` e adaptações registradas. Comandos de leitura/sondas: exit 0; visualização de imagens: concluída.

   **Esperado:** mesmas regiões, textos, ícones, cores, proporções e dados; diferenças limitadas às adaptações registradas.

   **Observado:** boa correspondência estrutural nas oito telas. Entretanto, Geral e aparência usa `20` recentes, retomada desligada e custos desligados, enquanto o canvas apresenta `12` e os dois switches ligados. Esses estados também aparecem na captura de demonstração. A adaptação 4 determina que controles de integração na demonstração mostrem os valores do canvas, sem ação; não registra essas substituições. Ver F-01.

2. **AC-02 — APPROVED**

   **Método e inputs:** comparação de S12 com/sem dock e Tarefas; `oraculo/canvas/Plugins.dc.html`, `Tarefas.dc.html`, `chrome.rs` e `dock.rs`. Leituras: exit 0.

   **Esperado:** composição e medidas do chrome do canvas, menus e controles na mesma ordem.

   **Observado:** título 38, toolbar 34, faixa de abas 30 e trilho 46 declarados no código; separadores e status escuro correspondem às capturas. Dez menus na ordem esperada. A assinatura original e a quantidade de documentos seguem adaptações registradas. O conteúdo de Tarefas foi considerado somente para examinar o chrome.

3. **AC-03 — INCONCLUSIVE**

   **Método e inputs:** inspeção das ramificações real/demo em `desktop.rs`, `start.rs`, `plugins.rs`, `settings.rs`, `views.rs`, `project_facts.rs` e `project_store.rs`; capturas reais; testes e resultados em `logs/test.log`. Leituras: exit 0.

   **Esperado:** toda informação alcançável real ou explicitamente vazia/indisponível, com origem e limites.

   **Observado:** recents, datas e fixação vêm do histórico; linguagens e branch vêm da leitura do projeto. Plugins, provedores, agentes e métricas apresentam estados vazios ou indisponíveis. Revisão real evita o diff fictício. Não interpretei o nome do projeto local `ox-demo` como vazamento: ele é um projeto de ensaio lido pelo caminho real.

   **Lacuna impeditiva:** as superfícies também apresentam textos de `Surface::summary()`, `backend()` e `dependency()` e incluem fontes embutidas de `shell.rs`/`workbench.rs`, ausentes do pacote: `material/ox-ui/desktop/views.rs:669`, `:733` e `:999`. Os testes de ausência de fixture cobrem principalmente as superfícies redesenhadas e uma seleção de strings, não todas as superfícies e estados alcançáveis.

   Falta fornecer esses fontes e evidência de cobertura global, incluindo os estados após abertura/execução de tarefa. Não há base para afirmar vazamento comprovado, tampouco ausência global comprovada.

4. **AC-04 — APPROVED**

   **Método e inputs:** rastreamento do carregamento, das entradas de histórico e dos layouts; capturas demo; testes registrados. Leituras: exit 0.

   **Esperado:** somente `OX_DEMO=1`, rótulo nas janelas com dados demonstrativos e histórico do usuário intocado.

   **Observado:** `demo.rs:10` aceita exclusivamente `"1"`; `desktop.rs:604` aplica essa condição. `history()` retorna antes de acessar o store quando `demo=true` (`desktop.rs:615`); a gravação na abertura também exige `!demo` (`:801`). S01/S02, bancada e Configurações exibem o rótulo; o título também o inclui.

   Os testes correspondentes aparecem aprovados em `logs/test.log:281` e `:282`. A conclusão sobre histórico decorre das guardas examinadas; não há neste pacote medição antes/depois do arquivo de recentes. O seletor externo não apresenta dados do fixture e, por isso, sua ausência de rótulo não foi tratada como violação.

5. **AC-05 — APPROVED no recorte expresso**

   **Método e inputs:** capturas de S02, S12 e S12 com dock em Claro, Escuro e Alto contraste; `start.rs`, `plugins.rs`, `dock.rs`, tokens e log de contraste. Leituras/sondas: exit 0.

   **Esperado:** linguagem visual coerente e ausência de corte, sobreposição ou texto ilegível nas superfícies exigidas.

   **Observado:** campos, botões, cabeçalhos, abas e estados vazios permanecem legíveis nesse recorte. O log cobre 144 pares de papéis, todos aprovados; isso não equivale a uma auditoria de todos os pixels.

   **Limites:** `DESIGN.md` não foi fornecido. A aprovação não abrange todos os estados/tamanhos da aplicação. Há corte comprovado em S13 Permissões a 1024×768, fora da matriz expressa de AC-01/AC-05, e as imagens anunciadas como S01 nos temas derivados mostram S02. Ver F-04 e F-05.

6. **AC-06 — REJECTED**

   **Método e inputs:** cruzamento entre ações renderizadas e `controls()`, ativação, roteamento, menus, paleta, entradas e dock; testes de alcance/foco e ensaio nativo fornecido. Leituras: exit 0.

   **Esperado:** todo controle com ação de mouse participa da ordem de foco; ativação por teclado e todos os destinos alcançáveis.

   **Observado:** a enumeração da paleta e os caminhos dos menus sustentam o alcance dos destinos. Entretanto:
   
   - com a paleta aberta, ações do chrome continuam disponíveis ao mouse e ficam fora de `controls()`;
   - em demonstração, o fallback manual exibe campo e botão ativos, mas o retorno antecipado da ordem de foco os exclui.

   Os testes aprovados não cobrem essas combinações. Os ensaios nativos aparecem ignorados no log do workspace. Ver F-02 e F-03.

7. **AC-07 — APPROVED pelos logs**

   **Método e inputs:** inspeção dos comandos, resultados e término dos seis logs. Leituras: exit 0.

   **Esperado:** geração de tokens, fmt, clippy e testes do workspace com exit 0.

   **Observado:** os quatro checks exigidos atendem ao esperado. Clippy registra também os grupos adicionais de lint e termina sem avisos.

   **Limite:** `logs/test.log:47` registra 11 ensaios desktop, todos ignorados; `:285` registra 97 testes ox-ui aprovados e um ignorado. Portanto, exit 0 sustenta o check do workspace, **não** uma execução bem-sucedida dos ensaios nativos. Não foram fornecidos logs brutos de execução desses ensaios com os ignorados habilitados.

8. **AC-08 — APPROVED pelo método definido**

   **Método e inputs:** busca ampliada em `desktop.rs` e `desktop/*.rs`, exceto `canvas_icons.rs`; inspeção de `kit.rs`, `icons.rs`, geradores, `tokens.json` e `tokens.rs`; reprodução em memória. Sondas: exit 0.

   **Esperado:** nenhuma cor literal no código pesquisado; monocromáticos tingidos por papel; arte multicolorida gerada do canvas e sem texto.

   **Observado:** nenhuma ocorrência de `from_rgb`, `from_rgba`, `Color::new`, hexadecimais, `Color::BLACK/WHITE` ou `color!`. Tokens gerados coincidem exatamente. Os 110 símbolos gerados coincidem exatamente com o gerador aplicado ao canvas fornecido. `kit::icon()` aplica a cor recebida por papel; os ícones nativos herdam a cor do estilo.

   **Limite:** os dois SVGs da assinatura referenciados por `identity.rs` não foram incluídos; sua restrição “SVG sem texto” permanece sem verificação própria.

**Achados**

| ID | Severidade | Evidência e impacto |
|---|---|---|
| **F-01** | **Média — AC-01** | Geral em demonstração não reproduz os estados do canvas. [settings.rs:1284](/tmp/claude-1000/s/722254500643/scratchpad/verificador-r2/material/ox-ui/desktop/settings.rs:1284), `:1290` e `:1314` fixam 20/desligado/desligado sem condição demo. Oráculo: `oraculo/canvas/CfgGeral.dc.html:64`, com 12/ligado/ligado. Confirmado em `capturas/demo-1600x1000/1600x1000-s13.png`. Prejudica a comparação com os mesmos dados e contradiz a adaptação registrada em `adaptacoes-e-capturas.md:75`. |
| **F-02** | **Média — AC-06** | A paleta restringe a ordem a campo, fechar e resultados em [desktop.rs:952](/tmp/claude-1000/s/722254500643/scratchpad/verificador-r2/material/ox-ui/desktop.rs:952). Porém `views.rs:1288` conserva chrome/toolbar; `chrome.rs:667` mantém Configurações acionável e `:610` mantém o seletor acionável. Esses controles aceitam mouse, mas não entram no Tab nesse estado. |
| **F-03** | **Média — AC-06** | Na demonstração, o retorno em [desktop.rs:1126](/tmp/claude-1000/s/722254500643/scratchpad/verificador-r2/material/ox-ui/desktop.rs:1126) antecede a inclusão dos controles manuais em `:1177`. Erro do seletor habilita `manual_path` em `:1959`; `start.rs:1703` renderiza o campo e o botão “Abrir caminho” ativo. Após sair do foco inicialmente imposto ao campo, esses controles não são reencontrados pela ordem de Tab. |
| **F-04** | **Média — lacuna de evidência de temas** | `adaptacoes-e-capturas.md:55` descreve `tema-*` como S01. Ambas as imagens mostram **Novo projeto**, com `s01` digitado no campo de nome. O driver em [desktop.rs:1782](/tmp/claude-1000/s/722254500643/scratchpad/verificador-r2/material/ox-app-tests/desktop.rs:1782) presume foco no campo “Ir para”; o resultado contradiz essa presunção. Essas imagens não comprovam S01 nos temas derivados. |
| **F-05** | **Média — cobertura visual fora da matriz expressa** | Em `capturas/real-1024x768/1024x768-s13-permissoes.png`, os rótulos “Escrever arquivos”, “Executar processos” e “Aceitar entrega” são cortados. A tabela usa porções iguais em `settings.rs:2064`, células com `clip(true)` em [settings.rs:1374](/tmp/claude-1000/s/722254500643/scratchpad/verificador-r2/material/ox-ui/desktop/settings.rs:1374) e texto sem quebra em `:1396`. Não há mecanismo nessa célula para recuperar o texto cortado. O teste de limites externos não detecta a perda interna de glifos. |
| **F-06** | **Média — cobertura contratual** | Restrições de dependências/features, preservação da base, ações proibidas e parte dos entregáveis não possuem critério explícito. Evidência: `contrato.md:28`, `:55` e mapa de ACs em `:93`. A regra do papel determina que requisito omitido impede aceite. |

**Cobertura e evidência ainda necessária**

Examinei as 39 capturas nativas; as oito comparações centrais de AC-01 foram feitas com os renders correspondentes, além do chrome de Tarefas. Os gráficos animados do oráculo foram tratados conforme a ressalva registrada, sem exigir igualdade com um quadro intermediário da animação.

Permanecem necessários:

- correção das divergências de Geral em demonstração e das duas falhas de foco;
- fontes ausentes usados pelas superfícies alcançáveis, para fechar AC-03;
- captura efetiva de S01 em Escuro e Alto contraste;
- tratamento dos rótulos cortados em Permissões a 1024×768 e critério explícito para essa cobertura dimensional;
- SVGs da assinatura, documentos de entrega e base/diffs pertinentes às restrições ainda não verificadas;
- logs dos ensaios nativos, caso se pretenda declarar sua execução aprovada.

`capturas-r2.sha256` está ausente, conforme anunciado. Os hashes dos manifests conferem, mas não estabelecem vínculo entre fonte, binário e capturas. Essa proveniência permanece limitada ao pacote e às descrições fornecidas.