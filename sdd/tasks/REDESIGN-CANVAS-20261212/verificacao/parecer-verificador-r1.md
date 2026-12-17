Vou ler o contrato do verificador e os documentos do pacote, depois cruzar os critérios com o código, os logs e as imagens disponíveis, sem compilar nem acessar arquivos externos.

O log da matriz contém material excluído pelo contrato do papel. Interrompi seu uso como evidência; a observação dependente desse conteúdo exige nova rodada com o log recortado. Vou continuar a inspeção independente do código, dos demais logs e das imagens.

A comparação já mostra diferenças não registradas nos gráficos de S01/S12. Também encontrei dados sintéticos em uma view sem condição de demonstração. Estou verificando o alcance desses caminhos, a rotulagem das configurações e a correspondência entre controles visíveis e ordem de foco.

Confirmei que o modo normal de S01/S12/S13 usa dados lidos ou estados indisponíveis, mas a tela de Revisão ainda exibe um diff sintético sem `OX_DEMO`. Nas seis páginas de Configurações da demonstração, o rótulo “Demonstração” não aparece na interface capturada. Em S12, há botões clicáveis ausentes de `controls()`. O texto “Marketplace” no tema Escuro tem contraste calculado de 2,968:1; esse par de cores não está coberto pelo log de contraste.

Concluí a inspeção das 26 capturas e dos oito renders. Os quatro logs exigidos sustentam AC-07, mas o teste de workspace ignorou os 11 ensaios nativos; ele não comprova a navegação pela interface. O parecer terá rejeições por dados sintéticos fora do modo demo, falta de rótulo, controles fora do foco e problemas visuais. AC-02 ficará inconclusivo pela ausência da captura de uma página dentro da bancada.

**Parecer: REJECTED — o pacote não sustenta o aceite da rodada.** Há violações observáveis em AC-01, AC-03, AC-04, AC-05 e AC-06. AC-02 está INCONCLUSIVE; AC-07 está APPROVED pelos logs fornecidos.

Trabalhei somente neste diretório, sem rede, compilação ou alterações. Inspecionei as 26 capturas nativas e os oito renders.

**Matriz pedido → critério → observação**

| Parte do pedido | Critério | Observação |
|---|---|---|
| Reproduzir S01, S12 e seis páginas de Configurações com os mesmos dados | REQ-02 / AC-01 | Composição geral próxima; há região omitida e diferenças não registradas. A captura de S01 seleciona outro projeto em relação ao oráculo. |
| Título, dez menus, ferramentas, trilho, abas e status | REQ-01 / AC-02 | Dimensões e sequência confirmadas em S12 e no código compartilhado. Falta captura de uma superfície de página **dentro da bancada**. |
| Preservar alcance de todos os destinos | REQ-01 / AC-02 e AC-06 | Trilho, explorador e paleta preservam caminhos de navegação no código. Não identifiquei destino perdido. |
| Sem demonstração, somente dados reais ou indisponíveis | REQ-03 / AC-03 | S01/S12/S13 têm ramificações adequadas; Revisão ainda mostra diff sintético incondicionalmente. |
| Demonstração exclusivamente com `OX_DEMO=1` | REQ-04 / AC-04 | Comparação exata implementada em `demo::requested()`. |
| Separação do histórico e rótulo de demonstração | REQ-04 / AC-04 | Leitura/escrita de recentes protegidas; rótulo ausente na interface das seis páginas de Configurações. |
| S02 e painel na linguagem do canvas | REQ-05 / AC-05 | Cabeçalhos, campos e botões coerentes nas capturas; existem problemas de contraste e corte em S12. |
| Três temas legíveis | REQ-05 / AC-05 | Texto “Marketplace” apresenta contraste insuficiente no Escuro. |
| Controles novos acessíveis pelo teclado | REQ-06 / AC-06 | Botões ativos de S12 não integram `controls()`. |
| Geração, formatação, lint e testes aprovados | REQ-07 / AC-07 | Quatro comandos exigidos registram exit 0. |
| Cores exclusivamente em tokens | **Sem AC explícito** | Violado: SVGs multicoloridos incorporam cores literais e são exibidos sem aplicação da paleta. |
| Não adicionar dependências/features do Iced | **Sem AC explícito** | UNVERIFIED: faltam manifests, lockfile e comparação com a base. |
| SVG sem texto | **Sem AC explícito** | Confirmado para os 110 ícones gerados; os ativos de identidade referenciados não integram o pacote. |
| Preservar alterações preexistentes | **Sem AC explícito** | UNVERIFIED: base e diff não fornecidos. |
| Não executar operações proibidas | Restrição de processo, sem AC | Os logs fornecidos não demonstram operação proibida; também não constituem trilha completa para provar sua ausência. |
| Entregar documentação, spec, registros e seção de conclusão | Entrega, sem AC de completude | UNVERIFIED: documentos e seção final exigidos não estão disponíveis. |
| Analisar e refazer até corresponder | AC-01/02/05 e regra de conclusão | Não concluído: permanecem rejeições e lacunas. |

Todos os REQ-01…REQ-07 têm associação declarada a AC. Isso não cobre integralmente as restrições e entregas do pedido; especialmente **“cores somente de tokens” ficou sem critério próprio**, embora seja condição obrigatória.

**Comandos, resultados e procedência**

Estes são resultados **registrados no pacote**, não execuções minhas:

| Input | Comando registrado | Exit |
|---|---|---:|
| `logs/build-design.log` | `python3 tools/build_design.py --check` | 0 |
| `logs/fmt.log` | `cargo fmt --all --check` | 0 |
| `logs/clippy.log` | `cargo clippy --workspace --all-targets --locked --offline -- -W clippy::all -W clippy::pedantic -W clippy::nursery -W clippy::cargo -D warnings`, com `CLIPPY_CONF_DIR` definido | 0 |
| `logs/test.log` | `cargo test --workspace --locked --offline` | 0 |
| `logs/canvas-icons.log` | `python3 tools/build_canvas_icons.py --check` | 0 |
| `logs/contrast.log` | `python3 tools/check_contrast.py` | 0 |

Na observação própria, usei `rg`, `nl`/`sed` e scripts `python3 -B` de leitura e cálculo. As inspeções terminaram com exit 0; `view_image` abriu todas as imagens examinadas, sem exit de processo aplicável.

Os cálculos próprios produziram:

| Verificação própria e inputs | Resultado | Exit |
|---|---|---:|
| Aplicar `render()` de `material/tools/build_design.py` a `material/tokens.json` e comparar com `material/ox-ui/tokens.rs` | Igualdade byte a byte | 0 |
| Aplicar gerador de ícones às fontes em `oraculo/canvas/` | Igualdade com `canvas_icons.rs`; 110 símbolos; nenhum elemento `<text>` | 0 |
| Calcular luminância de `action_bg` sobre `toolbar_bg`, tema Escuro | **2,968:1**, abaixo da referência de 4,5:1 usada para texto normal | 1 |
| Procurar cores hexadecimais em `canvas_icons.rs`, excluindo o preto-base monocromático | **52 cores literais distintas** | 1 |

**Resultado por AC**

**AC-01 — REJECTED**

- **Método e inputs:** comparação visual dos oito pares de `oraculo/render/` com S01, S12 e as seis páginas S13 em `capturas/demo-1600x1000/`; conferência das fontes HTML, `start.rs`, `plugins.rs` e `settings.rs`.
- **Comandos/exits:** inspeção `rg`/`nl`/`sed`: 0; abertura das imagens: sucesso. Nenhum ensaio nativo executado nesta rodada.
- **Esperado:** mesmas regiões, ordem, textos, ícones, cores e proporções, ressalvadas somente as adaptações registradas.
- **Observado:** Configurações/Permissões omite completamente a seção **“Pedidos”**, sem substituição informativa. A adaptação permite transformar controles não integrados em informação; não registra a retirada dessa região. Há também diferenças nos ícones dos agentes.
- **Limite:** S01 nativa seleciona `dashboard-web`; o oráculo seleciona `ox`. Essa dupla não comprova correspondência com o mesmo estado selecionado.

Comparação por região:

| Superfície | Observação |
|---|---|
| S01 | Cabeçalho, sete projetos, grupos, colunas, lateral e status presentes. Seleção diferente impede comparar diretamente o inspetor. |
| S12 | Lista, detalhe, permissões, gráficos, host e sugestões presentes; organização geral próxima. |
| Geral | Árvore, aparência, fontes, inicialização e privacidade presentes. O controle de densidade também difere do canvas. |
| Teclado | Substituição pelos atalhos reais corresponde à adaptação registrada. |
| Modelos | Provedores e papéis presentes; substituições informativas explicam parte das diferenças. |
| Agentes | Substituição do formulário registrada; todos os ícones dos papéis passam a usar a mesma arte roxa. |
| Permissões | Matriz e regras presentes; seção “Pedidos” ausente. |
| Execução | Perfis presentes; substituições dos demais controles contempladas pela adaptação. |

Os gráficos dos renders apresentam diferenças relacionadas às animações CSS. As fontes contêm animações de entrada, por exemplo `oraculo/canvas/Main.dc.html:19`. **Não usei a diferença entre um frame animado e o gráfico nativo estabilizado como defeito conclusivo.**

**AC-02 — INCONCLUSIVE**

- **Método e inputs:** S12 real/demo, com e sem painel; `oraculo/canvas/Plugins.dc.html`; `chrome.rs`, `dock.rs` e composição em `views.rs`.
- **Comandos/exits:** inspeção textual: 0; imagens: sucesso. Sem execução nativa própria.
- **Esperado:** título 38, ferramentas 34, abas 30, trilho 46, status escuro e sequência do canvas em todas as superfícies da bancada.
- **Observado:** dimensões declaradas correspondem ao esperado; capturas de S12 confirmam as faixas, menus, trilho, abas e status. Ver `chrome.rs:18` e `dock.rs:32`.
- **Falta:** captura de uma superfície de página dentro da bancada, exigida pelo método. S01/S02 e Configurações usam composições próprias; não substituem essa evidência.

**AC-03 — REJECTED**

- **Método e inputs:** rastreamento das views, ramificações `self.demo`, origem de recentes/fatos e capturas reais.
- **Comandos/exits:** inspeção textual: 0. Testes pertinentes constam em `logs/test.log`, cujo comando terminou com exit 0.
- **Esperado:** sem `OX_DEMO`, nenhuma informação fictícia; dados desconhecidos vazios ou indisponíveis com motivo.
- **Observado:** os dados do canvas em S01/S12/S13 estão condicionados à demonstração. Projeto, branch, linguagens e datas têm caminhos de leitura/histórico; host e métricas ausentes recebem mensagens explicativas. Entretanto, a view de Revisão mostra um **diff sintético sem condição de demonstração**.
- **Limite dos testes:** o teste `demonstration_never_touches_history_and_labels_its_data` examina principalmente S01 e não cobre esse contraexemplo.

**AC-04 — REJECTED**

- **Método e inputs:** `demo.rs`, inicialização e operações de histórico em `desktop.rs`; cabeçalhos/rodapés e capturas de demonstração.
- **Comandos/exits:** inspeção textual: 0; imagens: sucesso. Teste de demonstração registrado como aprovado no comando de testes, exit 0.
- **Esperado:** fixture somente com `OX_DEMO=1`, rótulo visível e recentes do usuário intocados.
- **Observado:** `demo.rs:10` aceita exatamente `"1"`. A inicialização usa essa função; `history()` retorna antes do acesso ao armazenamento em demonstração, e a gravação na abertura de projeto também está protegida. **As seis páginas de Configurações não exibem “Demonstração” na interface capturada.**
- **Limite:** o título de janela recebe o rótulo em `chrome.rs:470`, mas ele não aparece no cabeçalho desenhado de Configurações. Não há comparação de bytes/hash do arquivo de recentes antes/depois nem ensaio parametrizado do ambiente fornecido.

**AC-05 — REJECTED**

- **Método e inputs:** S02, S12 com painel, temas Claro/Escuro/Alto contraste e capturas 1024×768; `plugins.rs`, tokens e verificador de contraste.
- **Comandos/exits:** inspeção: 0; imagens: sucesso; cálculo próprio de contraste: **1**. Log geral de contraste: 0.
- **Esperado:** linguagem visual coerente, sem corte, sobreposição ou texto ilegível.
- **Observado:** S02 e o painel seguem a composição esperada. Porém, “Marketplace” no Escuro usa `action_bg` sobre `toolbar_bg`, com contraste **2,968:1**. Em S12 a 1024×768, o corpo de sugestões fica cortado, sem rolagem correspondente.
- **Limites:** `DESIGN.md` não foi fornecido. Os 126 resultados aprovados do log de contraste não incluem o par problemático.

**AC-06 — REJECTED**

- **Método e inputs:** confronto entre controles renderizados, `controls()`, `plugin_controls()`, ativação de foco, menus, trilho e painel; testes fornecidos.
- **Comandos/exits:** inspeção textual: 0. Testes de alcance, menus e trilho registrados como aprovados no comando de testes, exit 0.
- **Esperado:** controles novos na ordem visual de Tab e ativáveis; todos os destinos alcançáveis.
- **Observado:** trilho, menus, abas e painel têm registros de foco; os caminhos de navegação permanecem disponíveis. Entretanto, **Atualizar, Desativar, Desinstalar e os quatro botões Instalar das sugestões** recebem ação de mouse na demonstração e não constam em `plugin_controls()`.
- **Limite dos testes:** o teste de alcance agrega destinos declarados; não demonstra a travessia e ativação de cada controle novo na janela nativa.

**AC-07 — APPROVED, com alcance documental**

- **Método e inputs:** leitura dos quatro logs exigidos, conferência dos comandos e exits; reprodução em memória da geração de tokens sobre os arquivos do pacote.
- **Comandos/exits:** os quatro gates registram **0**; conferência própria dos tokens: **0**.
- **Esperado:** geração, formatação, lint e testes terminarem com exit 0.
- **Observado:** atende ao oráculo definido. Não encontrei falhas registradas no log de testes.
- **Limites:** o workspace registra **11 ensaios nativos ignorados** (`logs/test.log:46`). Portanto, AC-07 não comprova aceite visual ou navegação nativa. O pacote não contém vínculo por hash entre logs, código e binário capturado.

**Achados com severidade e evidência**

1. **Alta — demonstração sem identificação em Configurações.** As páginas exibem provedores conectados, agentes e políticas fictícias sem rótulo visível. O cabeçalho usa texto fixo e o rodapé informa apenas o escopo da sessão. Evidência: [settings.rs:273](/tmp/claude-1000/s/722254500643/scratchpad/verificador-r1/material/ox-ui/desktop/settings.rs:273), `settings.rs:1877` e todas as capturas demo `s13*`. Afeta AC-04 e a separação exigida por RQ-02.

2. **Média, bloqueante — dados sintéticos acessíveis sem `OX_DEMO`.** Revisão mostra duas linhas de diff inventadas incondicionalmente. O aviso de exemplo esclarece a origem, mas não atende à proibição de valores fictícios fora da demonstração. Evidência: [views.rs:864](/tmp/claude-1000/s/722254500643/scratchpad/verificador-r1/material/ox-ui/desktop/views.rs:864); encaminhamento em `views.rs:1006`. Afeta AC-03.

3. **Média, bloqueante — cores não derivam exclusivamente de tokens.** Ícones multicoloridos incorporam literais e `art()` os exibe sem tintura pela paleta. Exemplo: fundo `#D8A03D` no ícone de pasta. Evidência: [canvas_icons.rs:438](/tmp/claude-1000/s/722254500643/scratchpad/verificador-r1/material/ox-ui/desktop/canvas_icons.rs:438), [kit.rs:55](/tmp/claude-1000/s/722254500643/scratchpad/verificador-r1/material/ox-ui/desktop/kit.rs:55) e `build_canvas_icons.py:49`. A geração correta dos tokens não verifica essa restrição.

4. **Média — botões ativos fora do teclado.** As ações do detalhe e das sugestões usam `Message::DemoNotice`, mas a lista de foco contém somente abas, pesquisa e linhas. Evidência: [plugins.rs:31](/tmp/claude-1000/s/722254500643/scratchpad/verificador-r1/material/ox-ui/desktop/plugins.rs:31), `plugins.rs:468` e `plugins.rs:649`. Afeta AC-06.

5. **Média — contraste de texto no Escuro.** “Marketplace”, em 11,5 px, usa o papel de fundo de ação como cor de texto. Evidência: [plugins.rs:633](/tmp/claude-1000/s/722254500643/scratchpad/verificador-r1/material/ox-ui/desktop/plugins.rs:633), fundo em `kit.rs:367` e captura `real-1600x1000/1600x1000-s12-escuro.png`, cabeçalho de sugestões. O par não consta em `check_contrast.py:13`. Afeta AC-05.

6. **Média — região “Pedidos” removida de Permissões.** O canvas contém expiração, notificação e apresentação do comando antes da autorização; a implementação termina após “Regras salvas”. Evidência: [CfgPermissoes.dc.html:60](/tmp/claude-1000/s/722254500643/scratchpad/verificador-r1/oraculo/canvas/CfgPermissoes.dc.html:60) versus [settings.rs:1702](/tmp/claude-1000/s/722254500643/scratchpad/verificador-r1/material/ox-ui/desktop/settings.rs:1702), além do par de imagens correspondente. Afeta AC-01; não consta das adaptações.

7. **Média — conteúdo cortado em S12 a 1024×768.** O cabeçalho de sugestões aparece ao pé da área, mas seu conteúdo não fica acessível por rolagem nessa composição. Evidência: [plugins.rs:46](/tmp/claude-1000/s/722254500643/scratchpad/verificador-r1/material/ox-ui/desktop/plugins.rs:46), ausência de rolagem externa em `views.rs:1196` e captura `real-1024x768/1024x768-s12.png`, região inferior direita. Afeta AC-05.

8. **Baixa — diferenciação dos agentes reduzida.** Todos os cinco papéis usam `i-t-spark` roxo; o canvas diferencia suas cores. Evidência: [settings.rs:1494](/tmp/claude-1000/s/722254500643/scratchpad/verificador-r1/material/ox-ui/desktop/settings.rs:1494) e par `CfgAgentes.png`/`s13-agentes.png`. Diferença não registrada.

**Cobertura e lacunas**

A cobertura visual inclui todas as imagens fornecidas; a inspeção de código inclui seleção da demonstração, acesso ao histórico, renderização das superfícies, composição compartilhada, foco, ativação e geração dos recursos.

Para completar a evidência faltam: captura de página dentro da bancada; S01 comparável com a mesma seleção; renders com animações estabilizadas; execução nativa registrada para a travessia dos controles; evidência do arquivo de recentes antes/depois; manifests/base/diff; ativos de identidade e documentação exigida. Os checks aprovados não eliminam os contraexemplos encontrados.

O log da matriz continha material excluído pelo contrato do papel. Seu uso como evidência foi interrompido; a observação dependente desse conteúdo exige nova rodada com o arquivo recortado. Nenhuma conclusão acima depende dele.
