# ANIMACAO-LATERAL-20261208 — Animar abertura e fechamento da navegação

- Data de abertura: 2026-12-08
- Rota: Local — movimento da navegação no shell Iced em escopo reversível
- Revisão atual: r2
- Spec(s): `sdd/specs/ide-shell.md`
- Estado: concluída

## 1. Prompt

> a transição entre retrari e expandir o side menu deve ser mais suave. Não brusca. Um efeito de abrindo e fechando.

Estende a [correção da navegação lateral](NAVEGACAO-LATERAL-20261208.md) com movimento entre os dois estados.

### 1 - Objetivos

Mostrar a barra lateral abrindo e fechando progressivamente e manter as opções utilizáveis durante a mudança de largura.

### 2 - Requisitos

- Animar a largura nos dois sentidos, com aceleração e desaceleração, a partir da largura visível ao inverter.
- Manter coordenadas, seleção, foco, rolagem e tooltip somente no rail retraído.
- Permitir movimento reduzido na sessão e encerrar a atualização de quadros quando o movimento acabar.

### 3 - Restrições

- Preservar proporções, papéis cromáticos, redimensionamento por arraste e ações atuais.
- Restringir a implementação ao shell, testes focados e documentação pertinente.
- Permissões: edição e ensaio nativo com fixture descartável, sem operações Git de escrita ou publicação.

### 4 - Critérios de Aceitação

- AC-01: clique e Ctrl+B deslocam a borda progressivamente nas duas direções | método: sequência nativa com medidas por quadro, revisão visual, oráculo: DESIGN.md revisão 5.0 e token de movimento base | esperado: pelo menos duas larguras intermediárias distintas por sentido, movimento monotônico até cada largura final e barra e bancada alinhadas durante a transição.
- AC-02: nova alternância inicia a partir da largura visível e mantém as opções e a rolagem | método: teste temporal determinístico, jornada nativa de navegação e comparação visual dos quadros | esperado: inversão sem salto para extremo, ícones em coordenadas estáveis, foco/seleção e rolagem preservados, tooltip disponível no rail ao terminar de retrair.
- AC-03: movimento reduzido desativa a transição na sessão | método: ativação do comando Exibir, teste de estado e observação do quadro final | esperado: a largura final é aplicada de imediato em ambos os sentidos com o comando ativo, e a assinatura de quadros termina após qualquer transição normal.

### 5 - Entrega

- Arquivos/saídas: alteração de interação no shell, testes focados, capturas nativas e documentação da capacidade.
- Regra de conclusão: AC-01 a AC-03 com observação atual e estado APPROVED ou NOT APPLICABLE justificado, revisão visual em contexto independente e seção 9 preenchida.

## 2. Esclarecimentos

SUPOSIÇÃO: duração base de 230 ms já prevista nos tokens e modo de movimento reduzido durante a sessão em Exibir. A borda se move com a largura; os rótulos desaparecem progressivamente e os ícones ficam ancorados.

## 3. Especificação

NOT APPLICABLE — rota Local.

## 4. Plano

Skills lidas:

| SKILL.md | Motivo | Contribuição |
|---|---|---|
| `.codex/skills/prompt/SKILL.md` | etapa 1 | Critérios observáveis por quadros e eventos. |
| `.codex/skills/iced-engineering/SKILL.md` | interação | Animação e assinatura de quadros condicionada à transição. |
| `.codex/skills/rust/SKILL.md` | implementação | Estado local limitado e teste temporal determinístico. |
| `.codex/skills/design-system/SKILL.md` | layout | Token de movimento e preservação de ícones, foco e rótulos. |
| `.codex/skills/software-testing/SKILL.md` | validação | Exercício de regressão por quadros e verificação temporal determinística. |
| `.codex/skills/design-review/SKILL.md` | revisão visual | Julgamento independente da borda, dos estados de navegação e da preferência. |

## 5. Itens de trabalho

NOT APPLICABLE — rota Local.

## 6. Coerência

NOT APPLICABLE — rota Local.

## 7. Execução

| Item | Arquivos alterados | Teste executado | Exit | Observação |
|---|---|---|---|---|
| Movimento e preferência | `application/crates/ox-ui/src/desktop.rs`, `desktop/views.rs`, `desktop/splitter.rs` e `desktop/chrome.rs` | `cargo test --locked --offline -p ox-ui -p ox-app` em `application/` com `CARGO_HOME` local | 0 | 74 testes regulares. Dois testes determinísticos cobrem progressão, inversão, término e movimento reduzido. |
| Ensaio visual e funcional | `application/crates/ox-app/tests/desktop.rs` | `navigation_keeps_icon_positions_and_dismisses_tooltips` no Mutter privado a 100% | 0 | Ctrl+B retraiu nas colunas 262, 194, 129, 58 e 53. O clique expandiu nas colunas 53, 54, 56, 65, 131, 182, 248, 261 e 262. A seleção e as coordenadas de ícones foram preservadas nos quadros medidos. |
| Menus superiores | Teste existente | `command_menu_hover_changes_only_the_pointed_row` no mesmo ambiente | 0 | Hover continuou restrito às linhas apontadas em Arquivo, Exibir e Ferramentas. |
| Checagens locais | Cinco arquivos Rust editados | Clippy com `--tests -- -D warnings`, `rustfmt --check --edition 2024 --config skip_children=true` e `git diff --check` delimitado | 0 | Lint, formatação e whitespace conferidos. |

Ensaio nativo: `python3 /tmp/ox-nav-native-20261208.py /tmp/ox-nav-animation-20261208 application/target/debug/deps/desktop-ecc8fb930f876600 navigation_keeps_icon_positions_and_dismisses_tooltips`. O lançador usa o probe de Mutter privado do F0, o D-Bus isolado e a ponte local para Ctrl. A mesma jornada reobservou os tooltips e a geometria dos AC-11 a AC-13 da spec após a mudança de fontes, preservando a observação histórica da task anterior.

Falhas e tentativas abandonadas: a primeira compilação do teste de captura
detectou empréstimo de nome temporário inferido pela closure; o tipo do parâmetro
foi anotado. Na rodada independente, `cancellation_and_timeout_observe_exit`
retornou `AlreadyExists` uma vez e passou na repetição sem alteração. A causa da
falha transitória fora da navegação não foi determinada.

## 8. Validação

| Input | Caminho ou saída | Papel | SHA-256 |
|---|---|---|---|
| I-01 | `application/crates/ox-ui/src/desktop.rs` | material | `6f6e6d45d4d3a4186d6db4a2742f00fb5ab9ebb125f25f944433cc4fe872f7d7` |
| I-02 | `application/crates/ox-ui/src/desktop/views.rs` | material | `6e6978ce00330d947a9c36f4846c3077a588ad31d5139de400750b19b7e192b5` |
| I-03 | `application/crates/ox-ui/src/desktop/splitter.rs` | material | `1517f59279c5e534325ce284ec7f28428b240283e4a5ce43cd619bdd67690d73` |
| I-04 | `application/crates/ox-ui/src/desktop/chrome.rs` | material | `34f4807e0540c0e92b6287764902da522fc2620cd2f3d838e326b97633be9149` |
| I-05 | `application/crates/ox-app/tests/desktop.rs` | oráculo | `4a5ebbb9e660e2c75d8b9df2498f468e8e98919b0c1452740045b659ed1c4298` |
| I-06 | `docs/design/tokens.json` | oráculo | `dae18b465baf166c0b77c8a72bff1ecb01ca0460328e7c1609306f98b3b28d71` |
| I-07 | `application/Cargo.toml` | configuração | `f41642ae09554fe80d90f03f66ae0e2cdd8d247790e09a987ca9574a849779c2` |
| I-08 | `application/Cargo.lock` | configuração | `64977ca2abcc18087303a582e8b5d035e08d86398e865484313ea4ea393c71d9` |
| I-09 | `application/rust-toolchain.toml` | configuração | `d13306be0ecda81ce779baa290ffb417380d525928477f16200884b5169cca33` |
| I-10 | `sdd/tasks/ANIMACAO-LATERAL-20261208/protocolo.md` | configuração | `1e754f65f9bf34e7325ca343ab704e3e3d51f3ec32901c191a42fcdbf82a8079` |
| I-11 | `sdd/tasks/ANIMACAO-LATERAL-20261208/transicao.png` | material | `6aa1e430054b5e4d6d6a6293a329b728cebbd9263ac734233a7522a63d52689a` |
| I-12 | `sdd/tasks/ANIMACAO-LATERAL-20261208/rolagem.png` | material | `45988961c7dee0d8026901578ac7b0ae75f28cfae644fcd295cf03e7d06c6bb0` |
| I-13 | `sdd/tasks/ANIMACAO-LATERAL-20261208/preferencia.png` | material | `fbe8687ab86f4dca9e2001cf4fd94256a0521fcb4f43b4034ebf97f3d4ed3c8e` |
| I-14 | `sdd/tasks/ANIMACAO-LATERAL-20261208/parecer-tecnico.md` | oráculo | `f143775ab3cd717b07bc112a0f7139f3bd4c6cce05a488d35effb3e96ad5a902` |
| I-15 | `sdd/tasks/ANIMACAO-LATERAL-20261208/parecer-visual.md` | oráculo | `9870518e7108f3fd6460d0d9895f5f4aec23081072e798862f7e8c86fa91b1fc` |
| I-16 | `application/crates/ox-ui/src/desktop/hint.rs` | material | `e912ca3b039f240071db2b6e8665073698306d3ea53d14a7fd54627f85476a43` |

| AC | Critério (SHA-256) | Método executado | Inputs | Resultado observado | Estado |
|---|---|---|---|---|---|
| AC-01 | `1e7584ea8b704abd076fffb39c4f120ed44e82b3c9c50a765e53effa335623d1` | Repetição gráfica própria, medida de borda por quadro e parecer visual. | I-01, I-02, I-03, I-05, I-06, I-07, I-08, I-09, I-10, I-11, I-14, I-15 | Retração monotônica em 262, 188, 125, 57, 53 e expansão em 53, 54, 60, 108, 154, 254, 262. A bancada acompanhou o separador. | APPROVED |
| AC-02 | `d7ca7cc3548320ef0995f87c0d27946bab2e61947111b94de53b9fcd7289fee1` | Teste temporal determinístico, observação nativa de foco, rolagem e tooltips e comparação visual. | I-01, I-02, I-03, I-05, I-07, I-08, I-09, I-10, I-11, I-12, I-14, I-15, I-16 | Reversão começa da largura visível. Ícones permanecem nas mesmas coordenadas e Tarefas conserva foco e seleção. A rolagem foi preservada e o tooltip reapareceu no rail. | APPROVED |
| AC-03 | `ceb005770215e29a9cbc02d10f32ba1cfa894f66466ac9ecef85c1a413e06fbc` | Ativação da opção por Tab e Enter, observação nativa das alternâncias seguintes e verificação do estado que mantém a assinatura. | I-01, I-04, I-05, I-07, I-08, I-09, I-10, I-13, I-14, I-15 | Primeiro quadro alterado de cada direção já estava no extremo final com movimento reduzido. A transição concluída deixa de assinar quadros. | APPROVED |

Contexto do validador: dois contextos novos, sem histórico herdado. A verificação
técnica examinou os inputs permitidos e executou a própria jornada privada. A
revisão visual abriu somente os recortes e as referências do protocolo I-10.

Cobertura do pedido: abertura e fechamento progressivos em AC-01, continuidade
da navegação em AC-02 e preferência de movimento em AC-03. A inversão foi exercitada
em teste determinístico. A verificação nativa se limita ao tema Claro, a 100%, via
Xwayland, e não mede o tempo de apresentação do compositor.

## 9. Fechamento

- Documentação: `sdd/specs/ide-shell.md` registra a transição, seus estados e o comando de movimento reduzido.
- `sdd/project.md`: atualizado com o recorte observado.
- Inputs da seção 8 alterados no fechamento: nenhum.
- Checks de governança: `python3 sdd/tools/validate.py --root . --task ANIMACAO-LATERAL-20261208`, exit 0. `spec_errors(Path('sdd/specs/ide-shell.md'))` retornou lista vazia e exit 0. `sddtask.py evidence --task ANIMACAO-LATERAL-20261208 --write` gravou 19 hashes e `--check --require-all` os conferiu com exit 0. Verificação completa fora do escopo autorizado.
- Pendências: auditoria independente posterior sob responsabilidade do mantenedor.
- Estado final: concluída, com aceite técnico e visual no recorte observado.

## Revisão r2 — 2026-12-08

Motivo: pedido do usuário sobre o mesmo movimento: “a trasição entre abrir e fechar o side menu, deve ser mais suave e 50% mais rápido.”

### 1. Prompt

Objetivo e entrega: ajustar a duração e a curva da animação da barra lateral e
reobservar a navegação nativa. Preservar posição, rolagem, seleção e modo de
movimento reduzido. Escopo local do shell, sem alterar tokens globais. A regra de
conclusão vale para os três critérios vigentes e a revisão visual atual.

- AC-01: abertura e fechamento usam duração de 115 ms e distribuem o deslocamento ao longo da transição | método: teste determinístico nos quartis e extremos, observação nativa por clique/Ctrl+B e parecer visual conforme DESIGN.md revisão 5.0 | esperado: origem e destino exatos, quartis próximos de 15% e 85% do percurso, borda monotônica com ao menos duas larguras intermediárias em cada sentido e rótulos que esmaecem na mesma linha durante o movimento.

### 2. Esclarecimentos

SUPOSIÇÃO: “50% mais rápido” refere-se a reduzir em 50% a duração configurada
de 230 ms. A curva senoidal distribui o deslocamento em relação à curva cúbica
anterior. AC-02 e AC-03 mantêm seus critérios.

### 4. Plano

Skills lidas nesta revisão: `prompt` para o aceite, `iced-engineering` e `rust`
para a interpolação, `design-system` e `design-review` para a transição visual,
`software-testing` para os quadros e o teste de duração.

### 7. Execução

| Item | Arquivos alterados | Teste executado | Exit | Observação |
|---|---|---|---|---|
| Duração e curvas | `application/crates/ox-ui/src/desktop.rs`, `desktop/views.rs` | `cargo test --locked --offline -p ox-ui -p ox-app -- --test-threads=1` com `CARGO_HOME` local | 0 | 75 testes regulares; nos dois sentidos, o estado está em transição aos 114 ms e encerra aos 115 ms. |
| Amostragem de quadros | `application/crates/ox-app/tests/desktop.rs` | `python3 /tmp/ox-nav-replay-115.py navigation_keeps_icon_positions_and_dismisses_tooltips` no compositor privado | 0 | Colunas da rodada final na retração: 262, 260, 227, 148, 73, 53. Na expansão: 53, 70, 72, 176, 243, 262. Capturas gravadas depois da amostragem. |
| Conferências focadas | Arquivos Rust editados | Clippy com `--tests -- -D warnings`, `rustfmt --check --edition 2024 --config skip_children=true`, `git diff --check` delimitado | 0 | Lint, formato e whitespace conferidos. |

Falhas e tentativas abandonadas: a primeira execução gráfica saiu 1 antes da
animação, porque o nome descartável incluía um sublinhado indisponível no mapa
de teclado da fixture. O lançador escolheu uma pasta compatível na repetição.
A primeira revisão visual encontrou mudança transitória de linha nos rótulos
esmaecidos. Durante o movimento o texto fica em uma linha, recortado na borda
quando necessário. A quebra normal volta quando a barra está expandida.

### 8. Validação

| Input | Caminho ou saída | Papel | SHA-256 |
|---|---|---|---|
| I-17 | `application/crates/ox-ui/src/desktop.rs` | material | `02395ca7ae07a6ad8ba2ff1bb7ddb59acbd22d4e2af4cd85fa9727c101088163` |
| I-18 | `application/crates/ox-ui/src/desktop/views.rs` | material | `e230624b3734be08f9fc750716f305023fa28f423e11743b2607ea5f08d5b22b` |
| I-19 | `application/crates/ox-app/tests/desktop.rs` | oráculo | `903c0bb970a97e5793277f33b9f2d33e254e64cbb0c1b41efff89ab2f0705dff` |
| I-20 | `sdd/tasks/ANIMACAO-LATERAL-20261208/r2/protocolo.md` | configuração | `68c15daacb1249fff68b119245a5faf5639b779dfad2992314bc70ec492984ba` |
| I-21 | `sdd/tasks/ANIMACAO-LATERAL-20261208/r2/quadros.png` | material | `c62fa27489deaa9962344d7c647c1a688a0e958d86a301935ba725d5797609f5` |
| I-22 | `sdd/tasks/ANIMACAO-LATERAL-20261208/r2/rolagem.png` | material | `80ab1518fc4fe494b1d57cd4ed4c237f597cab6b508e1857fcbd0d5d280b7f0d` |
| I-23 | `sdd/tasks/ANIMACAO-LATERAL-20261208/r2/parecer-tecnico.md` | oráculo | `bb346a74551aac023b5315bf2d88ac5692dcec87e695f5ebb7b13fca005aea8a` |
| I-24 | `sdd/tasks/ANIMACAO-LATERAL-20261208/r2/parecer-visual.md` | oráculo | `e3a9e3f1588e901c161ef698b18e2a0de33d0663fb659d25c7bcdc0b48183e97` |

#### Observações r1 (obsoletas)

As observações e seus hashes da seção 8 original são preservados acima. A r2
reobservou os três critérios porque a revisão mudou a duração, a curva, o
desenho dos rótulos e a amostragem dos quadros.

#### Observações vigentes

| AC | Critério (SHA-256) | Método executado | Inputs | Resultado observado | Estado |
|---|---|---|---|---|---|
| AC-01 | `9c41d6089b67410c25d4b83f647eda4d308aa711a564fef97ed2f6f8281373ac` | Relógio determinístico, medidas em quadros nativos e revisão dos rótulos. | I-03, I-06, I-07, I-08, I-09, I-17, I-18, I-19, I-20, I-21, I-23, I-24 | Quartis próximos de 15% e 85%, fim aos 115 ms, progressão monotônica com posições intermediárias e rótulos esmaecidos em uma linha. | APPROVED |
| AC-02 | `d7ca7cc3548320ef0995f87c0d27946bab2e61947111b94de53b9fcd7289fee1` | Teste determinístico de reversão, ação nativa e revisão dos estados com rolagem. | I-03, I-07, I-08, I-09, I-16, I-17, I-18, I-19, I-20, I-22, I-23, I-24 | Inversão parte da largura visível; foco, seleção, ícones e rolagem permanecem. Tooltip observado no rail. | APPROVED |
| AC-03 | `ceb005770215e29a9cbc02d10f32ba1cfa894f66466ac9ecef85c1a413e06fbc` | Comando nativo via Exibir e teste da transição e sua assinatura. | I-04, I-07, I-08, I-09, I-17, I-19, I-23 | Largura final no primeiro quadro alterado nos dois sentidos no modo reduzido. A conclusão encerra o estado que assina quadros. | APPROVED |

Contextos de validação: parecer técnico e visual em rodadas finais separadas e
sem histórico herdado. Uma rodada técnica intermediária foi interrompida após
receber uma informação externa ao seu pacote. A rodada de retomada teve um novo
contexto e recebeu somente o pedido, os critérios e os inputs permitidos.

Cobertura: duração e percurso em AC-01, estabilidade e inversão em AC-02 e
movimento reduzido em AC-03. Reobservação nativa em tema Claro, passando pelo
botão e por Ctrl+B a 100% em XWayland. A duração corresponde ao relógio da
animação e o ensaio não mede a apresentação física do compositor.

### 9. Fechamento

- Documentação: o contrato de 115 ms e a curva senoidal estão em `sdd/specs/ide-shell.md`.
- `sdd/project.md`: atualizado para a r2 com o recorte verificado.
- Inputs da seção 8 alterados no fechamento: nenhum.
- Checks de governança: `validate.py --root . --task ANIMACAO-LATERAL-20261208` e `spec_errors(Path('sdd/specs/ide-shell.md'))`, exit 0. `sddtask.py evidence --task ANIMACAO-LATERAL-20261208 --write` preencheu 11 hashes novos e `--check --require-all` conferiu a evidência vigente. Verificação completa fora do escopo.
- Pendências: auditoria independente posterior a cargo do mantenedor.
- Estado final: concluída, com aceite técnico e visual nos limites da r2.
