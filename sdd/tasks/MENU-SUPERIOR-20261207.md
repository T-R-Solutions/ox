# MENU-SUPERIOR-20261207 — Corrigir largura e hover dos menus do Ox

- Data de abertura: 2026-12-07
- Rota: Local — ajuste reversível de uma família de controles do chrome Iced.
- Revisão atual: r1
- Spec(s): `sdd/specs/ide-shell.md`
- Estado: concluída

## 1. Prompt

Pedido original: “antes de continuarmos, corrija os erros visuais” no topmenu.
O usuário pediu botões com a mesma largura horizontal calculada pelo maior e
relatou cores oscilando nos submenus inclusive em linhas fora do ponteiro.
A captura anexada mostra Ferramentas aberto no workbench em tema claro.

### 1 - Objetivos

Corrigir o encaixe dos rótulos no menu superior e estabilizar as cores do submenu.

### 2 - Requisitos

- Usar a largura do maior rótulo renderizado, com padding comum, em Arquivo,
  Exibir e Ferramentas e alinhar cada submenu ao seu acionador.
- Preservar ação, foco e realce de hover durante a travessia com o ponteiro.

### 3 - Restrições

- Usar a baseline Visual Studio 2026 Enterprise de `DESIGN.md` revisão 5.0 e
  preservar os papéis cromáticos e ações existentes do workbench. A captura
  do usuário é evidência do defeito. A adaptação é local ao chrome do Ox.
- Permissões: código, teste focado em workbench com projeto descartável, evidência
  visual nativa sanitizada e revisão independente. Vale a POL-11.

### 4 - Critérios de Aceitação

- AC-01: os três acionadores têm a largura do maior rótulo com padding comum e o submenu se alinha ao acionador correspondente | método: medir a geometria e revisar os menus abertos em capturas nativas, oráculo: DESIGN.md §7 e §8 | esperado: extensões horizontais iguais, rótulos sem corte e borda esquerda alinhada.
- AC-02: os submenus preservam cores durante hover, travessia e saída do ponteiro | método: comparar quadros nativos antes, durante e após mover o ponteiro entre linhas e conferir foco e ações, oráculo: DESIGN.md §8 e §12 | esperado: mudanças de hover restritas às linhas de origem e destino, igualdade em quadros repetidos e foco de teclado visível.

### 5 - Entrega

- Arquivos/saídas: chrome do workbench, contrato de superfície, teste focado e evidência nativa.
- Regra de conclusão: AC-01 e AC-02 aprovados, incluindo os pareceres técnico e
  visual independentes, evidência vigente e seção 9 preenchida.

## 2. Esclarecimentos

| Q | Pergunta | Resposta do usuário | AC/etapa afetados |
|---|---|---|---|

Suposições: SUPOSIÇÃO: “botões” refere-se a Arquivo, Exibir e Ferramentas.

## 3. Especificação

NOT APPLICABLE — rota Local

## 4. Plano

Skills lidas:

| SKILL.md | Motivo | Contribuição |
|---|---|---|
| `.codex/skills/prompt/SKILL.md` | etapas 1–2 | Critérios observáveis para largura e hover. |
| `.codex/skills/iced-engineering/SKILL.md` | etapa 7 | Contratos de geometria, desenho e eventos Iced. |
| `.codex/skills/rust/SKILL.md` | etapa 7 | Mudança local e testes no toolchain existente. |
| `.codex/skills/design-review/SKILL.md` | etapa 8 | Estados e legibilidade na revisão do render nativo. |
| `.codex/skills/software-testing/SKILL.md` | etapas 7–8 | Comparação de quadros nativos e confirmação do defeito no build anterior. |

## 5. Itens de trabalho

NOT APPLICABLE — rota Local

## 6. Coerência

NOT APPLICABLE — rota Local

## 7. Execução

| Item | Arquivos alterados | Teste executado | Exit | Observação |
|---|---|---|---|---|
| Geometria e redesenho | `application/crates/ox-ui/src/desktop/chrome.rs` | `cargo test --locked --offline -p ox-ui --lib` | 0 | 62 passaram, 1 auxiliar ignorado na execução principal. A suíte cobre foco, ações dos menus e papéis cromáticos nos temas. |
| Interface nativa | `application/crates/ox-app/tests/desktop.rs` | `cargo test --locked --offline -p ox-app --test desktop --no-run` e execução de `command_menu_hover_changes_only_the_pointed_row` em Xwayland privado | 0 | Três acionadores com 101 px, alinhamento por menu, seis linhas amostradas, pixels fora do hover estáveis. Escape fecha e Sair encerra com exit 0. |
| Suítes dos crates | `ox-ui` e `ox-app` | `cargo test --locked --offline -p ox-ui -p ox-app` | 0 | 72 testes regulares passaram. A jornada gráfica focada foi executada separadamente. |
| Lint e formatação | `chrome.rs` e `desktop.rs` | `cargo clippy --locked --offline -p ox-ui -p ox-app --tests -- -D warnings`, `rustfmt --check --edition 2024` nos arquivos alterados e `git diff --check` nos caminhos editados | 0 | Lint, formatação e whitespace conferidos no escopo. |

Falhas e tentativas abandonadas: no build anterior, passar sobre a primeira
opção de Arquivo alterou os pixels do painel e da sombra (teste nativo exit 101).
A remoção da sombra isolou o fundo, mas linhas com altura fracionária deixavam
uma faixa de 1 px na saída. Altura inteira e uma folga de 4 unidades entre linhas
restauraram o quadro e evitaram refazer pixels da linha vizinha. Uma tentativa
falhou se o nome temporário continha `_` fora do mapeamento X11 utilizado.
O preflight passou com nome compatível e foi repetido até obter os quadros finais.

## 8. Validação

Capturas recortadas sem alterar pixels, 544 × 335 por quadro, em ordem descrita
no [protocolo](MENU-SUPERIOR-20261207/protocolo.md). A baseline Visual Studio
2026 Enterprise foi aplicada à geometria alinhada, ao contorno temático e ao
foco persistente do chrome. A sombra do submenu foi substituída pela separação
via contorno para adequar o redesenho parcial no Iced. O teste foi feito em tema
Claro, janela 1280 × 820, escala 100% via X11/Xwayland em Mutter privado.

| Input | Caminho ou saída | Papel | SHA-256 |
|---|---|---|---|
| I-01 | `application/crates/ox-ui/src/desktop/chrome.rs` | material | `62516694a43b4f0679fab7419652651a14b7e43c36e3d7152be5e5e0d11497ca` |
| I-02 | `application/crates/ox-ui/src/desktop.rs` | material | `119bc0745d9015b20463d786fcc271dee2e384326c37f2fba68eb042275cc31a` |
| I-03 | `application/crates/ox-ui/src/design.rs` | material | `261e33137aff4957669c5bd6bf7da52d4852a5a75c85af8ff09df5bb72ee0026` |
| I-04 | `application/crates/ox-app/tests/desktop.rs` | oráculo | `dbf52d37bf1407181d37d74e6a03b445cd04dd91d055202fc83bb78ed8a83a57` |
| I-05 | `sdd/tasks/MENU-SUPERIOR-20261207/file.png` | material | `892adc1e423ea20b8ed680e97bb4667186789739fe3b893829e96424f232ebab` |
| I-06 | `sdd/tasks/MENU-SUPERIOR-20261207/view.png` | material | `2b2814dc7fc7d37a9f196e4d09448ccc1021f5874c0b00221c85266e964c95bc` |
| I-07 | `sdd/tasks/MENU-SUPERIOR-20261207/tools.png` | material | `fabc38bb5d449b851d40fd1ee5ca460759b1faecacd00ed20434968f3400bc11` |
| I-08 | `DESIGN.md` | oráculo | `57d55d8f828eb5fc10132451b01a2009b61caedaea1209e0617b8558645cec86` |
| I-09 | `docs/design/surfaces.md` | oráculo | `7c1cab6cda7d54472e99954eb2701b78cfbe1b18d97331c981b910018a978184` |
| I-10 | `sdd/tasks/MENU-SUPERIOR-20261207/protocolo.md` | configuração | `f7eeacededf33be36c68adaab09cb11e57d9ee3a6491fea722bdbc9e2d532404` |
| I-11 | `sdd/tasks/MENU-SUPERIOR-20261207/parecer-visual.md` | oráculo | `700e1a719037fbba8a44a3a504f2232e32d0c4561ea9eae326efe5bfbb38318f` |
| I-12 | `sdd/tasks/MENU-SUPERIOR-20261207/parecer-tecnico.md` | oráculo | `7bc53ec5dc044d21033db118497065cf33a1115d289543d7f77394ff3ab8cb45` |
| I-13 | `application/Cargo.lock` | configuração | `64977ca2abcc18087303a582e8b5d035e08d86398e865484313ea4ea393c71d9` |
| I-14 | `application/rust-toolchain.toml` | configuração | `d13306be0ecda81ce779baa290ffb417380d525928477f16200884b5169cca33` |

| AC | Critério (SHA-256) | Método executado | Inputs | Resultado observado | Estado |
|---|---|---|---|---|---|
| AC-01 | `a4144ca3a7d2b8ae8a5e51351391071ecb33c12edc13279bb190aaa924b55795` | Recomposição geométrica independente por pixels, revisão visual dos três submenus e inspeção de `MenuSpace` | I-01, I-03, I-04, I-05, I-06, I-07, I-08, I-09, I-10, I-11, I-12, I-13, I-14 | Os três botões medem 101 px. Os painéis começam em x=184, 287 e 390, coincidindo com seus respectivos botões. Rótulos legíveis, incluindo Ferramentas. | APPROVED |
| AC-02 | `d71f3a95e4e611c193c1af99c233e053ba450d7b4e9f7212e228e54b0d8a1f13` | Comparação independente de RGB nos estados nativos, revisão do indicador de foco e inspeção do dispatch | I-01, I-02, I-03, I-04, I-05, I-06, I-07, I-08, I-09, I-10, I-11, I-12, I-13, I-14 | Zero pixels diferentes fora da linha apontada. Retorno idêntico ao repouso, contorno de foco preservado e ações do menu alcançáveis. | APPROVED |

Contexto do validador: sessões novas com insumos limitados, segundo
[verificação técnica](MENU-SUPERIOR-20261207/parecer-tecnico.md) e
[protocolo visual](MENU-SUPERIOR-20261207/protocolo.md).

Cobertura do pedido e pendências: os pareceres cobrem largura, alinhamento,
rótulos, repouso, hover, passagem direta, movimento na mesma opção e saída
em seis estados por menu. Tema Claro a 100%; outros backends, escalas e estados
transientes entre quadros ficam fora desta observação.

## 9. Fechamento

- Documentação: `docs/design/surfaces.md` e `sdd/specs/ide-shell.md` descrevem o comportamento dos menus.
- `sdd/project.md`: o ajuste local de apresentação preserva a fase do produto e suas capacidades. Os novos critérios têm registro na spec `ide-shell`.
- Inputs da seção 8 alterados no fechamento: nenhum depois da gravação final dos hashes.
- Checks de governança: `python3 sdd/tools/validate.py --root . --task MENU-SUPERIOR-20261207` (exit 0), `validate.spec_errors` sobre `sdd/specs/ide-shell.md` (exit 0) e `python3 sdd/tools/sddtask.py evidence --task MENU-SUPERIOR-20261207 --check --require-all` (exit 0). Seleção focada nesta task, sua spec e seus inputs por POL-11.
- Pendências: auditoria independente posterior.
- Estado final: concluída.
