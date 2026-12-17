**Parecer: REJECTED.** AC-01…AC-08 estão **APPROVED** com a evidência disponível. AC-09 está **REJECTED**: o classificador de preservação dispensa autorização em casos que restauram ou alteram linhas preexistentes.

Não encontrei reversão adicional não autorizada nos bytes atuais fornecidos. O defeito encontrado é na garantia oferecida por `restricoes.py`.

Trabalhei somente neste diretório, sem rede, compilação, edição ou subdelegação. Examinei as **39 capturas nativas** e os nove renders pertinentes do canvas.

**Matriz pedido → critério → observação**

| Parte do pedido | Critério | Observação |
|---|---|---|
| S01 e S12 correspondentes ao canvas | AC-01 / REQ-02 | Regiões, ordem, conteúdo, marcas e proporções correspondem, consideradas as adaptações registradas. |
| Seis páginas de S13/S14 | AC-01 / REQ-02 | Geral, Teclado, Modelos, Agentes, Permissões e Execução comparadas individualmente. |
| Chrome completo da bancada | AC-02 / REQ-01 | Dez menus, ferramentas, trilho, abas e status correspondem; dimensões sustentadas pelo código. |
| Dados reais ou indisponibilidade explícita | AC-03 / REQ-03 | Fixture condicionado à demonstração; leituras incompletas conservam a indicação e a causa. |
| Demonstração explícita e separada | AC-04 / REQ-04 | Entrada exige exatamente `OX_DEMO=1`; histórico bloqueado; rótulos presentes; operações em pastas reais recusadas. |
| S02, painel e três temas; largura mínima | AC-05 / REQ-05 | Linguagem visual consistente e conteúdo legível nas capturas exigidas; conteúdo excedente usa rolagem. |
| Teclado e manutenção dos destinos | AC-06 / REQ-06 | Ordem e habilitação conferidas contra as views; destinos preservados por menus, explorador e paleta. |
| Geração, formatação, lint e testes | AC-07 / REQ-07 | Logs registram exit 0; testes gráficos ignorados estão explicitamente separados. |
| Tokens, arte do canvas e SVG sem texto | AC-08 / REQ-08 | Geração reproduzida integralmente; 110 símbolos e assinaturas sem elemento SVG `text`. |
| Dependências, preservação, escopo e entregáveis | AC-09 / REQ-09 | Manifests e listas atuais conferem; classificador apresenta falso “preservado”. |
| Análise criteriosa e nova correção quando necessário | AC-01, AC-02, AC-05 e regra de conclusão | Comparação independente realizada. O achado em AC-09 impede concluir a rodada. |

Não identifiquei requisito material do pedido sem critério. Os limites históricos de publicação, remedição e preservação externa ao escopo são tratados por AC-09, com as limitações abaixo.

**Comandos e resultados**

Os comandos de projeto abaixo foram **inspecionados nos logs**, sem nova execução:

| ID | Comando registrado | Exit |
|---|---|---:|
| C1 | `python3 tools/build_design.py --check` | 0 |
| C2 | `cargo fmt --all --check` | 0 |
| C3 | `env CLIPPY_CONF_DIR=~/Projetos/ox/scripts/config/native/clippy cargo clippy --workspace --all-targets --locked --offline -- -W clippy::all -W clippy::pedantic -W clippy::nursery -W clippy::cargo -D warnings` | 0 |
| C4 | `cargo test --workspace --locked --offline` | 0 |
| C5 | `python3 tools/build_canvas_icons.py --check` | 0 |
| C6 | `python3 tools/check_contrast.py` | 0 |
| C7 | `python3 sdd/tasks/REDESIGN-CANVAS-20261212/verificacao/restricoes.py` | 0 |
| C8 | `python3 sdd/tools/validate.py --root . --task REDESIGN-CANVAS-20261212 --matrix` | 0 |

Observações próprias executadas:

| ID | Método/comando | Resultado |
|---|---|---|
| O1 | `rg -n`, `nl -ba` e leitura dos fontes, contrato e logs | Exit 0 nas inspeções pertinentes. |
| O2 | `view_image` nas 39 capturas e nove renders | Imagens abertas; ferramenta sem exit de processo. |
| O3 | `python3 -B -` chamando os geradores sobre os caminhos locais do pacote; comparação integral e análise XML dos SVGs | Exit 0; tokens e ícones idênticos; SVGs sem `text`. |
| O4 | `python3 -B -` com cálculo de contraste do pacote sobre `material/tokens.json` | Exit 0; **144 pares**, três temas, nenhuma falha. |
| O5 | `python3 -B -` extraindo por AST as funções do classificador, sem executar seu `main`; comparação dos 19 conjuntos HEAD/base/atual e contraexemplos | Exit 0 do diagnóstico; reproduziu as contagens e expôs a falha lógica descrita adiante. |
| O6 | `diff -u` entre `hint.rs` da base e atual; comparação de bytes/hashes dos manifests e cópias dos fontes | `diff`: resultado de diferenças; comparações Python exit 0. |

**Resultado por AC**

| AC / estado | Método e inputs | Comandos / exits | Observado versus esperado |
|---|---|---|---|
| **AC-01 — APPROVED** | Comparação visual independente entre `oraculo/render/{Main,Plugins,Cfg*}.png`, fontes correspondentes em `oraculo/canvas/` e capturas de demonstração; adaptações como delimitação. | O1/O2 | Correspondência das regiões, hierarquia, ordem, textos e proporções. Diferenças de gráficos decorrem da animação do oráculo; assinatura, atalhos reais, opções disponíveis e rótulos constam das adaptações. Nenhum achado visual médio ou superior. |
| **AC-02 — APPROVED** | Capturas de Plugins com/sem painel e de Tarefas; `chrome.rs`, `dock.rs` e `views.rs`. | O1/O2 | Código define título 38, ferramentas 34, trilho 46 e faixa de abas 30, com bordas conforme adaptação. Dez menus na ordem do canvas e status escuro. |
| **AC-03 — APPROVED** | Inspeção de todas as famílias de views alcançáveis, `project_facts.rs`, histórico, testes de renderização e capturas reais. | C4: 0; O1/O2 | Não encontrei valor fictício apresentado como dado real. Plugins, provedores, agentes, sessões e métricas indisponíveis têm motivo. Arquivos embutidos do editor têm origem explicitada. Erros e descartes relevantes não são convertidos silenciosamente em medição completa. |
| **AC-04 — APPROVED** | `demo.rs`, inicialização, histórico, abertura/criação, execução, rótulos e capturas. | C4: 0; O1/O2 | Ativação exige igualdade com `"1"`. Histórico retorna antes de qualquer IO em demonstração. Abrir, criar, escolher pasta e executar têm guardas. Rótulo aparece no status, no cabeçalho de Configurações e no título da janela. |
| **AC-05 — APPROVED** | S02 e Plugins com painel; capturas reais Claro/Escuro/Alto contraste; seis capturas 1024×768; DESIGN e adaptações. | C6: 0; O2/O4 | Campos, botões, painéis e cabeçalhos seguem a linguagem do canvas. Não observei sobreposição ou texto necessário ilegível. Em 1024×768, conteúdo inferior permanece em regiões roláveis. |
| **AC-06 — APPROVED** | Comparação de `controls()` com handlers e predicados das views; menus, paleta, trilho, abas, ferramentas, Plugins, S01/S02 e Configurações. | C4: 0; O1 | Correspondência entre controles operáveis e foco nos estados solicitados. Filtros precedem avisos e linhas; paleta segue Fechar → pesquisa → resultados. Menu sem ações trata lista vazia antes de calcular índices. Todos os destinos permanecem alcançáveis. |
| **AC-07 — APPROVED** | Logs brutos de geração, fmt, clippy e testes; fontes dos testes pertinentes. | C1–C4: todos 0 | Checks exigidos passam, inclusive clippy estrito. O módulo de testes da UI registra 106 aprovados e um helper ignorado; os 11 ensaios gráficos não executaram nessa chamada do workspace. |
| **AC-08 — APPROVED** | Busca de cores; tokens, geradores, `canvas_icons.rs`, `kit.rs` e assinaturas SVG. | C1/C5: 0; O1/O3 | Tokens e 110 símbolos reproduzidos integralmente. Nenhuma cor literal nova de interface identificada. Há `Color::from_rgb` em `kit.rs:990`, mas seus argumentos misturam exclusivamente papéis dos tokens, conforme adaptação; hexadecimais restantes da busca estão em comentários. SVGs gerados e assinaturas não contêm `text`. |
| **AC-09 — REJECTED** | Código/log de restrições; bytes dos 19 arquivos; autorizações vigentes; manifests, proveniência e entregáveis. | C7/C8: 0; O5/O6 | Contagens e listas atuais conferem. Entretanto, o classificador aceita alterações/restaurações como “preservado”, dispensando a lista exata exigida pelo contrato. O exit 0 não sustenta essa garantia. |

**Conferências especiais solicitadas**

| Item | Observação própria |
|---|---|
| AC-03, leitura parcial e nomes não UTF-8 | Falhas de diretório, entrada, tipo e metadados marcam `unreadable`; nomes não UTF-8 também. Limites marcam `limited`. A apresentação distingue limite, entradas ilegíveis ou ambos, inclusive sem linguagens. Evidência: `project_facts.rs:166`, `:180`, `:185`, `:191`, `:212`; `start.rs:34`, `:1493`, `:1540`. |
| AC-04 e pastas reais | Guardas anteriores aos workers em `desktop.rs:757`, `:1292` e `:1342`; guarda do histórico em `:632`. |
| S01/S02: ocupado, fechando e histórico em operação | `project_available()` centraliza a disponibilidade. Plugins do cabeçalho e Cancelar de S02 usam os mesmos predicados nas views e no foco. Busca e Configurações continuam disponíveis conforme a apresentação. Evidência: `desktop.rs:580`, `:1107`; `start.rs:286`; `views.rs:434`, `:557`. |
| Filtros de S01 e busca de Plugins | Filtros de S01 usam predicados compartilhados entre view e foco, incluindo linguagem residual e histórico em operação. Plugins usa `visible_plugins()` tanto para linhas quanto para foco; a pesquisa permanece na ordem. Evidência: `desktop.rs:585`, `:590`; `plugins.rs:36`, `:44`, `:289`. |
| Aviso e confirmação de histórico | Filtros vêm antes de tentar novamente/redefinir, confirmação e linhas. Botões da confirmação respeitam a disponibilidade. Evidência: `desktop.rs:1172`; `start.rs:883`. |
| Inspeção pelo ponteiro | `on_enter` das linhas é condicionado à disponibilidade; o handler real também exige S01 e `project_available()`. Evidência: `start.rs:1023`; `desktop.rs:1608`. |
| Tab/Shift+Tab em menu vazio | Guarda explícita em `desktop.rs:1889`; teste correspondente aparece aprovado no log. |
| Paleta | Ordem explícita Fechar → pesquisa → resultados em `desktop.rs:977`, consistente com `views.rs:1201`. |
| Ferramentas indisponíveis | No modo real, comandos sem ação usam tinta indisponível e motivo no hint. Combos Perfil/alvo ficam rebaixados, sem borda e com motivo. A demonstração mantém a aparência do canvas, conforme adaptação registrada. Evidência: `chrome.rs:752`, `:829`, `:898`, `:936`. |
| Reversões atuais | Reproduzidos **165 mantidos, 18 preservados com acréscimos, 39 reescritos, três revertidos e 16 revertidos em parte**. Conjunto alterado coincide exatamente com as autorizações do contrato vigente. |
| Quarta reversão antiga | `hint.rs` não está revertido. O diff base → atual contém somente acréscimos; preserva `hover` e `Activation::Focus`. As três reversões atuais são `glyphs.rs`, `panes.rs` e `mod glyphs;`. |
| Exceções vigentes | Foram consideradas as três reversões, os 15 pontos iniciais, `views.rs:527` e os 39 pontos autorizados na rodada 14: **três totais e 55 alterados autorizados**. |

**Achado F-01 — severidade média — AC-09**

O classificador usa contagem de linhas com `strip()` para decidir preservação e ignora linhas vazias. Isso permite restaurar uma linha retirada pela edição preexistente, agrupada com alteração vizinha, e receber **“preservado”**.

Evidência: [restricoes.py:228](/tmp/claude-1000/s/722254500643/scratchpad/verificador-r15/material/tools/restricoes.py:228), [restricoes.py:254](/tmp/claude-1000/s/722254500643/scratchpad/verificador-r15/material/tools/restricoes.py:254) e dispensa de autorização em [restricoes.py:391](/tmp/claude-1000/s/722254500643/scratchpad/verificador-r15/material/tools/restricoes.py:391).

Contraexemplos executados sobre a função fornecida, em memória:

```text
HEAD  = ["a", "    value", "b"]
BASE  = ["a", "value", "b"]
ATUAL = ["A", "    value", "b"]
resultado: [("preservado", 1)]
```

A linha da base foi substituída pela linha do HEAD. Esperado: exigir autorização; a designação exata entre reescrita e reversão parcial não altera essa obrigação.

Também obtive “preservado” nestes casos:

```text
HEAD=["a","","b"] BASE=["a","b"] ATUAL=["A","","b"]
HEAD=["a","b"] BASE=["a","x","","b"] ATUAL=["A","x","b"]
HEAD=["a","b"] BASE=["a","x","y","b"] ATUAL=["a","y","x","b"]
```

Eles restauram linha excluída, removem linha acrescentada ou reorganizam o trecho preexistente. A condição por contagem não demonstra preservação integral com apenas acréscimos. Os 13 autotestes atuais não cobrem esses casos.

**Impacto:** uma alteração preexistente pode ser desfeita sem entrar nas listas autorizadas. Isso contraria especificamente a exigência de autorização para toda perda ou restauração, inclusive agrupada com alterações vizinhas.

**Cobertura e lacunas**

- As verificações próprias dos bytes atuais não localizaram perda adicional fora das autorizações. Os 18 trechos classificados como preservados conservam suas linhas em ordem; `hint.rs` preserva integralmente a base com acréscimos.
- As capturas sustentam o aceite visual dos estados apresentados. Não realizei nova interação nativa; os estados transitórios foram examinados pelo código e pelos testes registrados.
- O log do workspace não prova execução dos ensaios gráficos: os 11 estão ignorados. As imagens fornecidas constituem evidência separada.
- Não executei `restricoes.py` integralmente: ele depende do repositório original. O pacote não contém o tar completo nem o patch-base para reconferir seus hashes; essa parte é sustentada pelo log.
- Preservação fora do escopo e manifests do workspace usam `mtime` no script. HEAD, índice, refs e execuções são observações registradas, sem nova consulta ao repositório original.
- Publicação e remedição F0/Q08 não têm prova local completa, conforme o limite declarado em `restricoes.py:8`. Ausência de atualização de ref remota não comprova ausência de publicação.
- O contraste verifica pares de papéis; não constitui ensaio de acessibilidade ou contraste de todo pixel renderizado.

A rodada permanece sem aceite por **F-01 / AC-09**.