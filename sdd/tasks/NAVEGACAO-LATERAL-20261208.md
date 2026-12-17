# NAVEGACAO-LATERAL-20261208 — Estabilizar a navegação lateral e os tooltips

- Data de abertura: 2026-12-08
- Rota: Local — interação e geometria do shell Iced em superfícies conhecidas
- Revisão atual: r1
- Spec(s): `sdd/specs/ide-shell.md`
- Estado: concluída

## 1. Prompt

Pedido original (texto das legendas e quatro capturas anexadas):

> Outras alterações
> - as vezes, o tooltip fica fix e não some. como por exemplo [Image #1] (veja que o tooltip "Recolher/expandir .... " não some)
> - quando o side menu estiver expandido [Image #2]  não é para ter tooltip em seu menu. O tooltip das opções do sidemenu so devem ser mostradas quando o side menu estiver retraido.
> - Ao retrair/expandir o sidemenu a posição das opções deve permanecer a mesma, o que não ocorre hoje - [Image #3] [Image #4] . Corrija tudo.

### 1 - Objetivos

Impedir tooltips presos e preservar a posição das opções da navegação ao alternar largura.

### 2 - Requisitos

- Encerrar a indicação contextual ao sair do alvo, usar o controle ou sair da janela.
- Exibir o rótulo contextual das opções da navegação somente no modo retraído.
- Preservar coordenadas dos ícones, altura das linhas e posição de rolagem na alternância.

### 3 - Restrições

- Preservar rótulos, ações, navegação por teclado, marcador de seleção e papéis visuais do Ox.
- Limitar a implementação ao shell Iced, aos testes focados e à documentação pertinente.
- Permissões: edição local e validação focada em projeto descartável, sem publicação ou operações Git de escrita.

### 4 - Critérios de Aceitação

- AC-01: Tooltip do botão de navegação some após sair do alvo, clicar, acionar Ctrl+B, pressionar Escape ou perder foco da janela | método: interação nativa e inspeção dos estados de saída | esperado: rótulo some após cada evento e volta em novo hover, com foco de teclado distinto.
- AC-02: Opções têm tooltip exclusivamente na barra retraída | método: interação nativa e parecer visual do repouso, hover e foco nos dois modos, oráculo: DESIGN.md revisão 5.0 e docs/design/surfaces.md, navegação do shell | esperado: rótulo em hover ou foco por teclado na barra retraída, rótulo inline e foco visível na expandida, com desaparecimento do tooltip ao sair com o ponteiro.
- AC-03: Ícones e controles conservam posição na alternância | método: comparação de coordenadas em capturas nativas no topo e com rolagem, revisão visual conforme DESIGN.md revisão 5.0 e docs/design/surfaces.md | esperado: mesmos centros dos ícones e alturas das linhas nas duas larguras, mantendo o deslocamento da rolagem e o destino selecionado.

### 5 - Entrega

- Arquivos/saídas: correção no shell, teste de regressão, observações nativas e estado da capacidade atualizado.
- Regra de conclusão: AC-01 a AC-03 com observação atual e estado APPROVED ou NOT APPLICABLE justificado, revisão visual independente e seção 9 preenchida.

## 2. Esclarecimentos

SUPOSIÇÃO: posição das opções abrange ambos os eixos dos ícones e a rolagem. Cabeçalhos e rótulos desaparecem no modo retraído preservando o espaço vertical dos grupos.

## 3. Especificação

NOT APPLICABLE — rota Local.

## 4. Plano

Skills lidas:

| SKILL.md | Motivo | Contribuição |
|---|---|---|
| `.codex/skills/prompt/SKILL.md` | etapa 1 | Critérios observáveis por interação e renderização. |
| `.codex/skills/iced-engineering/SKILL.md` | implementação | Ciclo de eventos, overlays e geometria de widgets. |
| `.codex/skills/rust/SKILL.md` | implementação | Estado tipado e validação com toolchain pinada. |
| `.codex/skills/design-system/SKILL.md` | layout | Geometria compartilhada e papéis de foco e seleção. |
| `.codex/skills/software-testing/SKILL.md` | verificação | Ensaio gráfico de regressão por eventos e regiões dos quadros. |
| `.codex/skills/design-review/SKILL.md` | revisão visual | Parecer sobre navegação, seleção, foco, posição e tooltips renderizados. |

## 5. Itens de trabalho

NOT APPLICABLE — rota Local.

## 6. Coerência

NOT APPLICABLE — rota Local.

## 7. Execução

| Item | Arquivos alterados | Teste executado | Exit | Observação |
|---|---|---|---|---|
| Ciclo dos rótulos | `application/crates/ox-ui/src/desktop/hint.rs`, `desktop.rs`, `desktop/chrome.rs`, `desktop/views.rs` | `cargo test --locked --offline -p ox-ui -p ox-app` | 0 | 72 testes regulares, 9 jornadas gráficas e 1 auxiliar ignorados na execução geral. |
| Geometria e rolagem | `desktop.rs` e `desktop/views.rs` do `ox-ui`; `application/crates/ox-app/tests/desktop.rs` | `navigation_keeps_icon_positions_and_dismisses_tooltips` no compositor privado com `WINIT_X11_SCALE_FACTOR=1` | 0 | Comparação exata dos pixels opacos dos ícones no topo e com rolagem. Rótulos examinados após hover, clique, Escape, Ctrl+B, Tab e perda de foco. |
| Navegação e menus existentes | Testes existentes no mesmo binário | `explorer_replaces_the_active_document_heading` e `command_menu_hover_changes_only_the_pointed_row` | 0 | Seleção da barra troca o documento e o hover dos três menus superiores continua restrito às linhas apontadas. |
| Conferências focadas | Arquivos Rust anteriores | `cargo clippy --locked --offline -p ox-ui -p ox-app --tests -- -D warnings`, `rustfmt --check --edition 2024 --config skip_children=true` e `git diff --check` nos caminhos editados | 0 | Lint, formatação e whitespace conferidos. |

O build usou `CARGO_HOME` local e a toolchain 1.99.1 fixada. O teste gráfico foi
executado via `python3 /tmp/ox-nav-native-20261208.py /tmp/ox-nav-capture-20261208 application/target/debug/deps/desktop-ecc8fb930f876600 navigation_keeps_icon_positions_and_dismisses_tooltips`.
O lançador reaproveita o probe Mutter privado de F0 em `sdd/tasks/FECHAMENTO-F0-20261201/gui/ox-f0-mutter-probe.py`, com D-Bus privado, Xwayland, adaptador de modificador e as demais opções do probe desativadas. O teste usa diretório e estado de fixture próprios.

Falhas e tentativas abandonadas: a compilação inicial detectou o último chamador
do helper anterior, o tipo de `Palette` e a conversão de `Length`. O ensaio gráfico
inicial chegou ao Ctrl com timeout porque o Xwayland isolado não registrou o
modificador por XTEST. Com o adaptador existente do Mutter privado, o teste
observou Ctrl pressionado e solto e completou. A compilação da asserção adicional
de Tab detectou um argumento excedente, corrigido antes da repetição. O validador
documental apontou “limpa” no AC-02, substituído pela condição observável.

## 8. Validação

| Input | Caminho ou saída | Papel | SHA-256 |
|---|---|---|---|
| I-01 | `application/crates/ox-ui/src/desktop/hint.rs` | material | `e912ca3b039f240071db2b6e8665073698306d3ea53d14a7fd54627f85476a43` |
| I-02 | `application/crates/ox-ui/src/desktop.rs` | material | `cd8d6ce122041deb0ac88ab0c5f833a5a884a1f7853639fb5c165b7b07edeb49` |
| I-03 | `application/crates/ox-ui/src/desktop/chrome.rs` | material | `63c1cb4dcd34c5562e020dced1f722da5fed53ad2590b76a2270f8847910a316` |
| I-04 | `application/crates/ox-ui/src/desktop/views.rs` | material | `2436fbaf050060900d7abd1b31e019f5b5037b242d664442cee41fe74d5ab8aa` |
| I-05 | `application/crates/ox-app/tests/desktop.rs` | oráculo | `b691a3ead777c22bfbfa2553c49dd0f6fcdc8a5ab81cd9098e7473f7596782bc` |
| I-06 | `application/Cargo.lock` | configuração | `64977ca2abcc18087303a582e8b5d035e08d86398e865484313ea4ea393c71d9` |
| I-07 | `application/rust-toolchain.toml` | configuração | `d13306be0ecda81ce779baa290ffb417380d525928477f16200884b5169cca33` |
| I-08 | `sdd/tasks/NAVEGACAO-LATERAL-20261208/protocolo.md` | configuração | `65eeecfdc1da7d9a01e4ea875377a25ac312eab5ea20f607180aec891106fc7b` |
| I-09 | `sdd/tasks/NAVEGACAO-LATERAL-20261208/tooltip-superior.png` | material | `53d024e1ee75aa9447f09a1321dac80c6872b86111bb3fd9ca5621a537764b9a` |
| I-10 | `sdd/tasks/NAVEGACAO-LATERAL-20261208/estados.png` | material | `7ace3690a8db4119a64268c9e2b7c1434551d6ed4e1d5ed17b4dba4d4517e369` |
| I-11 | `sdd/tasks/NAVEGACAO-LATERAL-20261208/posicoes.png` | material | `e7dd436a8413e39508a186e4c13184538f66edbea8c2a72dd40b4e31dfa9a351` |
| I-12 | `sdd/tasks/NAVEGACAO-LATERAL-20261208/parecer-tecnico.md` | oráculo | `1fd8c3817173f1cde33c2d113ad3c3650c06103527253c2d0d1850db9749e924` |
| I-13 | `sdd/tasks/NAVEGACAO-LATERAL-20261208/parecer-visual.md` | oráculo | `dfa37268897c263305ff6787ad215ae0a097c5f653a2643b27f20ffe514f43ab` |
| I-14 | `application/Cargo.toml` | configuração | `f41642ae09554fe80d90f03f66ae0e2cdd8d247790e09a987ca9574a849779c2` |

| AC | Critério (SHA-256) | Método executado | Inputs | Resultado observado | Estado |
|---|---|---|---|---|---|
| AC-01 | `e6707ff92d330844f8c2dc48eb5281a7ce4f06ab0bf2d5d7d305c247f9ac50f4` | Jornada nativa independente, comparação de regiões dos pixels e revisão visual do chrome. | I-01, I-02, I-03, I-05, I-06, I-07, I-08, I-09, I-12, I-13, I-14 | Tooltip apareceu no hover e voltou em novo movimento sobre o alvo. Saída, clique, Escape, Ctrl+B e perda de foco fecharam a indicação. | APPROVED |
| AC-02 | `9f18d126142b223d6b9d702513f442b472ac9300a5b360c6aa6239d6a5cc5ba2` | Reobservação por Tab e ponteiro, comparação de pixels e revisão visual dos dois modos. | I-01, I-02, I-04, I-05, I-06, I-07, I-08, I-10, I-12, I-13, I-14 | Retraída mostrou rótulo no hover/foco e o removeu ao sair com o ponteiro. Expandida apresentou texto inline e contorno de foco sem overlay. | APPROVED |
| AC-03 | `cc007b51143e96e75df2bb5add855f13cf25a8f2d7e4fb1ec4cee23f056c9137` | Medição independente de posições nos quadros antes/depois, no topo e após rolagem, somada à revisão visual. | I-02, I-04, I-05, I-06, I-07, I-08, I-11, I-12, I-13, I-14 | Zero diferenças de coordenadas nos 803 pixels no topo e nos 956 após rolagem. Linhas de 32 unidades e seleção Tarefas mantidas. | APPROVED |

Contexto do validador: rodada técnica em contexto novo e sem histórico herdado,
com pacote nominal de fontes, configuração e oráculos. Reexecutou a suíte e
o ensaio em compositor descartável próprio, em escopo de instruções delimitado.
Revisão visual em outro contexto novo conforme o protocolo I-08.

Cobertura do pedido e pendências: tooltip preso em AC-01, condição por modo em
AC-02, posição na alternância em AC-03. As duas revisões aprovaram os estados
observados. X11 via Xwayland, tema Claro, escala 100%; demais configurações não
foram objeto dos ensaios nativos focados.

## 9. Fechamento

- Documentação: `sdd/specs/ide-shell.md` registra os contratos de tooltip, foco e geometria.
- `sdd/project.md`: atualizado com o estado observado e o recorte do teste.
- Inputs da seção 8 alterados no fechamento: nenhum.
- Checks de governança: `python3 sdd/tools/validate.py --root . --task NAVEGACAO-LATERAL-20261208`, exit 0. `spec_errors(Path('sdd/specs/ide-shell.md'))` retornou lista vazia e exit 0. `python3 sdd/tools/sddtask.py evidence --task NAVEGACAO-LATERAL-20261208 --write` gravou 17 hashes e `--check --require-all` conferiu os 17 com exit 0. O escopo cobre esta task, a spec e as fontes de configuração explícitas. Verificação completa fora do escopo autorizado.
- Pendências: auditoria independente posterior a cargo do mantenedor.
- Estado final: concluída, com aceite técnico e visual nos limites registrados.
