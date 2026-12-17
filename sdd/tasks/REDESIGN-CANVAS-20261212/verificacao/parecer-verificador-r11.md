**Aceite da rodada: INCONCLUSIVE por limite de entrada.** O log de validação da matriz contém informação excluída pelo contrato do verificador. Interrompi a observação dependente desse log, sem utilizá-lo como fundamento. [papel-verificador.md:13](/tmp/claude-1000/s/722254500643/scratchpad/verificador-r11/papel-verificador.md:13) e sua regra de contato incidental, na linha 26, exigem nova rodada com a entrada recortada.

As observações técnicas independentes abaixo sustentam **APPROVED nos nove ACs**, dentro dos métodos e limites explicitados. Não identifiquei defeito funcional ou visual impeditivo. Não compilei, alterei arquivos nem acessei rede ou arquivos externos ao pacote.

A matriz pedido → critério → observação, construída diretamente de `contrato.md`, é:

| Parte do pedido e restrições | Critério | Observação própria |
|---|---|---|
| S01, Plugins e seis páginas de Configurações iguais ao canvas, com os mesmos dados | REQ-02 → AC-01 | Comparação das oito superfícies em demonstração; composição, textos, painéis e proporções correspondentes, considerando as adaptações registradas. |
| Chrome: título, dez menus, ferramentas, trilho, abas e status; destinos preservados | REQ-01 → AC-02 e AC-06 | Geometria e ordem correspondentes nas capturas; navegação, paleta, menus e dock preservam os destinos. |
| Uso normal com dados reais ou indisponibilidade explicada | REQ-03 → AC-03 | Fixture condicionado à demonstração; fatos de pastas e histórico têm origem identificável; métricas desconhecidas não são apresentadas como zero. |
| Demonstração explícita, separada e rotulada | REQ-04 → AC-04 | Ativação somente pelo valor exato `OX_DEMO=1`; marcadores visíveis; bloqueios de histórico e operações em pastas reais. |
| S02, painel de ferramentas, temas e largura mínima | REQ-05 → AC-05 | Capturas legíveis nos três temas e a 1024×768; rolagem disponível nas regiões que excedem a altura. |
| Controles operáveis também pelo teclado, em ordem visual | REQ-06 → AC-06 | Condições de disponibilidade cotejadas entre `controls()` e views, incluindo os estados especiais solicitados. |
| Geração, formatação, lint e testes | REQ-07 → AC-07 | Logs registram exit 0 nos quatro checks exigidos. |
| Cores em tokens; arte do canvas; SVG sem texto | REQ-08 → AC-08 | Geração reproduzida em memória; 110 ícones e duas assinaturas sem `<text>`; nenhuma cor literal ativa fora das fontes autorizadas. |
| Dependências/features preservadas, escopo, edições preexistentes, ações vedadas e documentos | REQ-09 → AC-09 | Manifest do ox-ui idêntico à base; hashes conferidos; três reversões completas e quinze parciais reproduzidas nos bytes fornecidos, exatamente nos pontos autorizados. |
| “Analise e refaça até ficar igual” | AC-01, AC-02 e AC-05; regra de conclusão | Revisão independente realizada. Não surgiu correção de produto exigível nesta observação; o aceite processual permanece pendente pelo limite de entrada. |

Não encontrei parte material do pedido original sem critério, considerando os esclarecimentos que limitaram o escopo ao shell e às telas existentes.

**Resultados por AC**

| AC / estado | Método e inputs | Observado versus esperado |
|---|---|---|
| **AC-01 — APPROVED** | Inspeção visual das capturas `demo-1600x1000`, confrontadas com `Main`, `Plugins` e os seis `Cfg*` em `oraculo/render`, fontes HTML e adaptações. Ferramenta de imagem: sem exit de processo. | Regiões, hierarquia, ordem, textos, ícones e proporções correspondem. As diferenças observadas — assinatura, foco, estados funcionais de Configurações, rótulo de demonstração e gráficos já estabilizados — estão registradas. Nenhum achado visual médio ou superior. |
| **AC-02 — APPROVED** | Capturas de Plugins com/sem dock e Tarefas; inspeção de `chrome.rs`, `views.rs` e `dock.rs`. Leitura/buscas: exit 0. | Alturas 38/34/30, trilho 46 e status escuro, com as bordas registradas; dez menus e controles na ordem esperada. As constantes principais estão em [chrome.rs:18](/tmp/claude-1000/s/722254500643/scratchpad/verificador-r11/material/ox-ui/desktop/chrome.rs:18). |
| **AC-03 — APPROVED** | Inspeção das views alcançáveis, caminhos de dados em `desktop.rs`, `project_facts.rs`, `project_store.rs`, testes e capturas reais. Leitura/buscas: exit 0; testes fornecidos: exit 0. | Não encontrei exposição do fixture no uso normal. Agentes, provedores, plugins, sessões e consumo mostram ausência/indisponibilidade com motivo. Fontes embutidas no editor são arquivos reais do Ox, identificados como tal; não representam arquivos do projeto selecionado. |
| **AC-04 — APPROVED** | `demo.rs`, inicialização, histórico, abertura/criação, execução, cabeçalhos e rodapés; capturas em demonstração e testes registrados. Leitura: exit 0; testes fornecidos: exit 0. | A condição é exatamente `value == "1"`, em [demo.rs:9](/tmp/claude-1000/s/722254500643/scratchpad/verificador-r11/material/ox-ui/desktop/demo.rs:9). Histórico retorna antes do IO. Abrir, criar, escolher pasta e executar têm bloqueios anteriores aos efeitos. Todas as famílias de janela que mostram fixture apresentam “Demonstração”. |
| **AC-05 — APPROVED** | Todas as capturas pertinentes: S02, Plugins/dock, S01 e Configurações nos temas fornecidos; seis capturas a 1024×768; código responsivo e contraste. Ferramenta de imagem: sem exit; leituras: exit 0; contraste fornecido: exit 0. | Mesma linguagem visual; não observei corte horizontal, sobreposição ou texto ilegível. A rolagem de Configurações na altura mínima é coerente com o código. O log contém **144 pares de contraste, sem falhas**. |
| **AC-06 — APPROVED** | Cotejo de `controls()` com ações e inputs das views; menus, paleta, trilho, abas, Plugins, S01/S02 e Configurações; testes registrados. Leitura/buscas: exit 0; testes fornecidos: exit 0. | Controles acionáveis examinados têm destinos de foco correspondentes; indisponíveis ficam fora da ordem. Os estados e casos específicos estão detalhados abaixo. A paleta pesquisa `Surface::ALL`, preservando os 27 destinos. |
| **AC-07 — APPROVED** | Leitura dos logs brutos de geração, fmt, clippy estrito e testes. Comandos e exits abaixo. | Todos os comandos exigidos registram exit 0. Isso sustenta os checks automatizados exigidos, sem converter ensaios gráficos ignorados em testes executados. |
| **AC-08 — APPROVED** | Busca de construtores/hexadecimais; reconstrução dos dois geradores em memória usando os inputs locais; comparação exata e análise XML dos SVGs. Python próprio: exit 0; gerador fornecido: exit 0. | `tokens.rs` e `canvas_icons.rs` coincidem byte a byte com a geração. Os 110 ícones e as duas assinaturas não têm texto SVG. A única chamada ativa encontrada a `Color::from_rgb` mistura dois papéis dos tokens; não introduz cor literal. |
| **AC-09 — APPROVED**, nos limites do método contratado | Código e log de `restricoes.py`, manifests/proveniência, âncoras documentais e comparação `head/base/atual`. Log original: exit 0; auditorias Python locais: exit 0. | Todas as linhas de gate do log são PASS. Confirmadas as exceções autorizadas e a preservação de `hint.rs`. O script possui limites de observabilidade e de análise semântica, descritos abaixo; sua saída não é prova absoluta de ausência de qualquer ação histórica. |

Os comandos registrados nos logs, **não reexecutados nesta verificação**, são:

| Log | Comando registrado | Exit |
|---|---|---:|
| `build-design.log` | `python3 tools/build_design.py --check` | 0 |
| `fmt.log` | `cargo fmt --all --check` | 0 |
| `clippy.log` | `env CLIPPY_CONF_DIR=~/Projetos/ox/scripts/config/native/clippy cargo clippy --workspace --all-targets --locked --offline -- -W clippy::all -W clippy::pedantic -W clippy::nursery -W clippy::cargo -D warnings` | 0 |
| `test.log` | `cargo test --workspace --locked --offline` | 0 |
| `canvas-icons.log` | `python3 tools/build_canvas_icons.py --check` | 0 |
| `contrast.log` | `python3 tools/check_contrast.py` | 0 |
| `restricoes.log` | `python3 sdd/tasks/REDESIGN-CANVAS-20261212/verificacao/restricoes.py` | 0 |

Minhas verificações adicionais utilizaram `rg`, leituras com numeração de linhas e `python3 -B - <<'PY' … PY`, todos com exit 0. Os programas Python reconstruíram as saídas dos geradores em memória, analisaram XML, calcularam hashes e reproduziram o classificador sobre as três versões fornecidas. Não executei o `main()` de `restricoes.py`, pois depende do repositório completo ausente deste pacote.

**Pontos especiais solicitados**

| Ponto | Resultado e evidência |
|---|---|
| Fixture em qualquer superfície; isolamento e operações reais | As ramificações de apresentação separam demonstração e uso normal. O histórico é bloqueado em [desktop.rs:632](/tmp/claude-1000/s/722254500643/scratchpad/verificador-r11/material/ox-ui/desktop.rs:632); abertura/criação em `desktop.rs:757`; seletor em `:1292`; execução em `:1342`. O bloqueio ocorre antes de iniciar os respectivos efeitos. |
| Menus sem ações | `Focus` retorna quando a lista está vazia, antes de módulo ou subtração; mesmo cuidado no movimento por setas. Tab/Shift+Tab são seguros: [desktop.rs:1887](/tmp/claude-1000/s/722254500643/scratchpad/verificador-r11/material/ox-ui/desktop.rs:1887). |
| Busca de Plugins | Input sempre visível e presente no foco. Linhas renderizadas e foco usam `visible_plugins()`, retirando resultados filtrados da ordem: [plugins.rs:36](/tmp/claude-1000/s/722254500643/scratchpad/verificador-r11/material/ox-ui/desktop/plugins.rs:36). |
| Filtros de S01, inclusive filtro residual | View e foco usam `recent_filter_enabled()` e `language_filter_enabled()`. Sem recentes, os dois ficam inoperantes; com filtro residual e recentes, o combo permite sair do filtro; durante operação de histórico ficam indisponíveis: `desktop.rs:584` e `:1172`. |
| S01/S02 ocupado, fechando, histórico em operação e confirmação de redefinição | Campos e ações de projeto compartilham `project_available()`. Plugins no cabeçalho usa a mesma condição no foco e no mouse. Cancelar a redefinição também usa disponibilidade. Conferidos `desktop.rs:1107`, `views.rs:434`, `start.rs:883` e `:1753`. |
| Ordem visual com aviso de histórico | Filtro textual e filtro de linguagem antecedem tentar novamente/redefinir, confirmação e linhas de recentes: `desktop.rs:1172`. |
| Inspeção pelo ponteiro | O `on_enter` das linhas reais só é instalado com `project_available()`, a mesma condição que inclui as linhas no foco. O handler também verifica disponibilidade: [start.rs:1023](/tmp/claude-1000/s/722254500643/scratchpad/verificador-r11/material/ox-ui/desktop/start.rs:1023) e `desktop.rs:1608`. |
| Paleta | Ordem de Tab: **Fechar → pesquisa → resultados**, em `desktop.rs:977`; disposição correspondente em `views.rs:1203`. |
| Erros e nomes não UTF-8 | Falhas de diretório, entrada, tipo, nome e metadata marcam `unreadable`; falha de tamanho não recebe zero substituto: [project_facts.rs:165](/tmp/claude-1000/s/722254500643/scratchpad/verificador-r11/material/ox-ui/desktop/project_facts.rs:165). Exclusões deliberadas do escopo de varredura, como links e diretórios ignorados, continuam distintas desses erros. |
| Causa da leitura parcial | `limited` e `unreadable` são separados. A mensagem distingue limite, entradas ilegíveis ou ambos, inclusive quando nenhuma linguagem foi encontrada: `start.rs:34` e `:1493`. |
| Comandos/combos sem ação na bancada | No modo real recebem aparência indisponível e hint com motivo. Combos ficam rebaixados e sem borda; comandos ficam esmaecidos, sem negrito. Conferidos [chrome.rs:751](/tmp/claude-1000/s/722254500643/scratchpad/verificador-r11/material/ox-ui/desktop/chrome.rs:751), `:815`, `:867` e `:937`. |
| Origem das cores | A ocorrência em [kit.rs:958](/tmp/claude-1000/s/722254500643/scratchpad/verificador-r11/material/ox-ui/desktop/kit.rs:958) calcula o ponto médio entre papel e fundo dos tokens para Alto contraste, conforme adaptação 32. Hexadecimais restantes encontrados fora da arte gerada são comentários. Portanto, a busca bruta tem ocorrência, mas não há cor literal ativa adicional. |

**Preservação das edições preexistentes**

Nos **16 conjuntos de arquivos fornecidos**, a reprodução produziu **100 trechos mantidos, 58 reescritos, três revertidos e quinze parcialmente revertidos**. O log do repositório completo contabiliza 19 arquivos e 165 mantidos; não reproduzi os 65 trechos mantidos adicionais porque não estão nesses conjuntos.

As três reversões completas são exatamente:

- Remoção de `desktop/glyphs.rs`.
- Remoção de `desktop/panes.rs`.
- Remoção de `mod glyphs;`, no trecho iniciado na linha 19 da base de `desktop.rs`.

A referência a quatro reversões corresponde à autorização anterior. **Não existe quarta reversão no estado atual:** `hint.rs` conserva todas as linhas da base, na mesma sequência. Seu diff contém apenas acréscimos de atributos/derivação; não há exclusão nem substituição. Isso inclui o campo `hover` e a variante `Focus`.

As quinze classificações parciais coincidem com os pontos autorizados. Linhas abaixo são as do **instantâneo-base**:

| Ponto autorizado | Evidência encontrada nos bytes/alinhamento |
|---|---|
| `ox-app/tests/desktop.rs:1444` | Retirada de passo `press(... ENTER ...)` dentro do trecho. |
| `desktop.rs:577` | Retirada do tratamento antigo de `PIN_BASE`. |
| `desktop.rs:1033` | Retirada de parte da ordem antiga do inspetor. |
| `desktop.rs:1099` | Retirada de `hint::show(`. |
| `desktop.rs:1119` | Retirada dos argumentos antigos do hint. |
| `desktop/charts.rs:1` | Retirada de `stacked_bar` e auxiliares. |
| `desktop/chrome.rs:322` | Retorno de fechamento de estilo existente no HEAD. |
| `desktop/chrome.rs:481` | Retorno do ramo com `p.text_muted`. |
| `desktop/chrome.rs:509` | Retirada do comentário antigo da sombra. |
| `desktop/plugins.rs:1` | Retirada do cabeçalho antigo. |
| `desktop/settings.rs:1` | Retirada de `description` e partes do rodapé antigo. |
| `desktop/start.rs:1` | Retirada de `PIN_BASE`, glifos e trechos do aviso antigo. |
| `desktop/views.rs:403` | Retirada da declaração antiga de `action_tile`. |
| `desktop/views.rs:443` | Retirada do estilo `panes::shaped`. |
| `desktop/views.rs:1211` | Retorno de argumentos do trilho existentes no HEAD. |

O classificador reconheceu corretamente, nos casos examinados, tanto acréscimos preexistentes removidos quanto exclusões preexistentes restauradas. Também conferi casos mínimos desses dois sentidos.

A lista de permissões contém exatamente três pontos completos e quinze parciais; a comparação rejeita reversões classificadas fora dela e autorizações que não sejam encontradas: [restricoes.py:222](/tmp/claude-1000/s/722254500643/scratchpad/verificador-r11/material/tools/restricoes.py:222) e `:275`.

**Limite importante:** isso demonstra a correspondência posicional contratada. Não demonstra preservação semântica absoluta dos 58 trechos reescritos. O próprio script declara essa limitação em `restricoes.py:164`.

**Achados e lacunas**

| Severidade | Evidência | Impacto |
|---|---|---|
| **Alta processual — impeditiva do aceite global** | `logs/sdd-matrix.log`; regra em `papel-verificador.md:13` e `:26`. | Entrada não recortada segundo o papel. A observação dependente foi interrompida; é necessária nova rodada para essa parte. O conteúdo excluído não fundamenta este parecer. |
| **Sem achado impeditivo de produto** | Código, bytes, 39 capturas nativas e referências visuais examinadas. | Não observei desconformidade funcional ou visual média ou superior nas verificações realizadas. |

A cobertura visual compreendeu **11 capturas de demonstração, 22 reais a 1600×1000 e seis reais a 1024×768**. Os renders animados foram comparados pelas molduras, eixos, posições e valores declarados, conforme a adaptação registrada.

Permanecem estes limites de evidência:

- A suíte padrão registra **11 ensaios gráficos ignorados**; não há aqui log de sua execução nativa. As imagens foram observadas diretamente, mas não equivalem à execução desses ensaios.
- O pacote não permite repetir o gate completo sobre base arquivada, índice, refs e arquivos externos ao escopo. Esses resultados provêm do log fornecido; manifests e conjuntos de três vias tiveram conferência adicional local.
- Preservação fora do instantâneo e dos manifests do workspace usa também `mtime`; publicação e remedição F0/Q08 não são integralmente observáveis localmente. São limites declarados do script, não fatos comprovados pela ausência de falhas.
- Os checks e a comparação de código sustentam os ACs nos métodos contratados; não constituem exploração dinâmica de todas as combinações possíveis de estados.