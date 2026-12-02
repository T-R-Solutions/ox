# NAVEGACAO-MARCA-20261201 — Navegação direta e marca vetorial

- Data de abertura: 2026-12-01
- Rota: Local — mudança reversível na apresentação do shell desktop, com consumidores conhecidos.
- Revisão atual: r1
- Spec(s): `sdd/specs/ide-shell.md`
- Estado: concluída

## 1. Prompt

Pedido original (literal, acompanhado de uma captura): " nessa image, quando escolhemos a opção, ao invés de mudar, fica abrindo abas. Esse comportamento é errado, deve alterar automaticamente para a nova opção. O tema do OX, esta com serrilhado, deve ser feito como SVG para não ter serrilhado, independnete da resolução."

### 1 - Objetivos

Trocar diretamente a tela da bancada e exibir a assinatura OX com contornos vetoriais.

### 2 - Requisitos

- A seleção de um destino da bancada substitui a tela atual e atualiza a única indicação de tela ativa.
- Usar os SVGs originais da assinatura nas barras da bancada e da entrada de projetos, mantendo proporção e variantes de cor.

### 3 - Restrições

- NÃO alterar o comportamento das ferramentas no painel inferior ou a arte da marca. Preservar mudanças preexistentes (POL-05) e a composição de IDE definida em `DESIGN.md` (RQ-01).
- Permissões: editar e testar os consumidores locais pertinentes. Downloads, publicação, Git de escrita e verificação completa dependem de autorização própria. Aplicar POL-11.

### 4 - Critérios de Aceitação

- AC-01: a seleção sucessiva de destinos por Explorador e paleta substitui a tela ativa | método: teste Rust dos eventos de navegação e do painel inferior | esperado: a seleção atual é a única fonte da tela e de seu título; acionar uma ferramenta mantém a tela atual.
- AC-02: bancada renderizada após navegação tem uma indicação de tela ativa | método: revisão independente de capturas nativas; oráculo: pedido do mantenedor e seção Navigation/commands de `DESIGN.md` 5.0 | esperado: título da faixa, tela e seleção do Explorador correspondem; a faixa não acumula títulos ou controles de fechamento.
- AC-03: assinatura OX vetorial na entrada de projetos e na bancada | método: inspecionar o carregamento dos SVGs originais e revisar capturas nativas em duas escalas; oráculo: assinatura definitiva e `DESIGN.md` 5.0 §6 | esperado: proporção, cores e desenho preservados com bordas suavizadas pelo renderizador na escala da janela.

### 5 - Entrega

- Arquivos/saídas: implementação Iced, assets e contratos do shell, testes focados e parecer visual.
- Regra de conclusão: a task está concluída quando AC-01…AC-03 estiverem APPROVED
  ou NOT APPLICABLE e a seção 9 estiver preenchida.

## 2. Esclarecimentos

| Q | Pergunta | Resposta do usuário | AC/etapa afetados |
|---|---|---|---|
| Q-1 | Autoriza baixar as dependências do SVG do Iced e atualizar o lockfile? | Aprovação do comando específico `cargo check -p ox-ui --manifest-path application/Cargo.toml`. | AC-03 |

SUPOSIÇÃO: o pedido mantém uma única faixa com o título da tela atual; o serrilhado indicado se refere à assinatura OX.

## 3. Especificação

NOT APPLICABLE — rota Local

## 4. Plano

Skills lidas:

| SKILL.md | Motivo | Contribuição |
|---|---|---|
| `.codex/skills/prompt/SKILL.md` | etapas 1–2 | Condições observáveis para seleção e renderização. |
| `.codex/skills/iced-engineering/SKILL.md` | etapa 7 | Derivar a faixa da tela ativa e manter a composição com widgets Iced. |
| `.codex/skills/rust/SKILL.md` | etapa 7 | Eliminar estado redundante e validar consumidores no workspace pinado. |
| `.codex/skills/design-review/SKILL.md` | etapa 8 | Fornecer critérios e método ao revisor em contexto separado. |

## 5. Itens de trabalho

NOT APPLICABLE — rota Local

## 6. Coerência

NOT APPLICABLE — rota Local

## 7. Execução

| Item | Arquivos alterados | Teste executado | Exit | Observação |
|---|---|---|---|---|
| Navegação | `desktop.rs`, `desktop/dock.rs`, `desktop/views.rs`, `ox-app/tests/desktop.rs` | `cargo test -p ox-ui -p ox-app --locked --offline` com as fixtures dos bins `ox-agent` e `ox-verification` compiladas no mesmo `--target-dir` descartável | 0 | A tela ativa determina o título da faixa. A regressão cobre Explorador, paleta e painel inferior. |
| Assinatura | `application/Cargo.toml`, `application/Cargo.lock`, `ox-ui/Cargo.toml`, `desktop/identity.rs`, `desktop/chrome.rs`, `desktop/views.rs`, `assets/identity/logo-{escuro,branco}.svg` | `cmp` dos dois SVGs com os originais. `cargo clippy -p ox-ui -p ox-app --all-targets --locked --offline -- -D warnings` em target descartável | 0 | Função `svg` do Iced habilitada. A resolução registrada usa `resvg 0.45.1`. O widget de marca compartilhado usa 128×40 lógicos e variante branca em Alto contraste. |
| Captura nativa | `ox-app/tests/desktop.rs`, imagens no diretório da task | `explorer_replaces_the_active_document_heading --ignored --exact` em Xwayland isolado com `WINIT_X11_SCALE_FACTOR=1` e `2` | 0/0 | Dois cliques confirmaram a transição entre Tarefas e Visão do projeto. O retorno restaurou os pixels da faixa. |
| Contratos | `DESIGN.md`, `docs/design/ide-shell.md`, `assets/identity/README.md`, `sdd/specs/ide-shell.md`, `sdd/project.md` | Validação focada do SDD e `git diff --check` com caminhos explícitos | 0 | Base RQ-01 Visual Studio 2026 Enterprise, DESIGN 5.0. A composição da bancada preserva barra compacta, Explorador lateral, área principal e painel inferior. A área superior usa um título passivo. A assinatura segue a identidade definitiva Catalisador v2 e Valência v1. |

O check offline inicial da função SVG encontrou `resvg` ausente. Com a aprovação de download, a resolução atualizou o lockfile. A primeira compilação no target preexistente retornou erros `E0463`. Um target descartável permitiu verificar o código, corrigir o uso de `Svg::new` e compilar as fixtures exigidas pela suíte de `local_task`. Uma sessão nativa gerou um nome temporário com sublinhado que o teclado simplificado da fixture não digita. O teste foi repetido com caminho compatível. As capturas finais esperam pelos pixels do título após a transição.

A consulta inicial de status do Git exibiu um nome de caminho vedado como metadado. O escopo posterior foi delimitado a caminhos permitidos, sem enumeração do conteúdo daquele diretório, leitura de objetos correspondentes ou acesso ao seu histórico.

## 8. Validação

| Input | Caminho ou saída | Papel | SHA-256 |
|---|---|---|---|
| I-01 | `application/crates/ox-ui/src/desktop.rs` | material | `119bc0745d9015b20463d786fcc271dee2e384326c37f2fba68eb042275cc31a` |
| I-02 | `application/crates/ox-app/tests/desktop.rs` | oráculo | `8900d99b7df3e4bf0c9f8b22292f1a083d99798914fbc3792daebeda31742a38` |
| I-03 | `application/crates/ox-ui/src/desktop/dock.rs` | material | `44bf5e6a5a4f4e8c702637e8d49721dc269aeb88b44c78311f18228eff07e981` |
| I-04 | `application/crates/ox-ui/src/desktop/views.rs` | material | `97270fc6e961afc46d180d550a1a89b94f0e674ce8eda0b1f72e8cd691f83fb5` |
| I-05 | `DESIGN.md` | oráculo | `57d55d8f828eb5fc10132451b01a2009b61caedaea1209e0617b8558645cec86` |
| I-06 | `sdd/tasks/NAVEGACAO-MARCA-20261201/protocolo-visual.md` | configuração | `51378cab338b557c3f3bba98d7af444657dc2632dfa4338eb8b066e8e5686fe3` |
| I-07 | `sdd/tasks/NAVEGACAO-MARCA-20261201/project-100.png` | material | `22f2e3168ba0597fd58ddec099c33dfa05a0956b44e52339fd62972f94f81315` |
| I-08 | `sdd/tasks/NAVEGACAO-MARCA-20261201/tasks-after-100.png` | material | `33c7b0c3cd60133961a101ed8283084541d12b35dd743bac8a3fc61e292333b2` |
| I-09 | `sdd/tasks/NAVEGACAO-MARCA-20261201/project-200.png` | material | `cf2a33d9ce02de932dec8eeeebe520f3ced5a7868519fa79cc39bb3e0d143fa7` |
| I-10 | `sdd/tasks/NAVEGACAO-MARCA-20261201/welcome-100.png` | material | `007d4d337345758d669f58d108835a4dd077094e6e8020ef0f3adb9f3984d88b` |
| I-11 | `sdd/tasks/NAVEGACAO-MARCA-20261201/welcome-200.png` | material | `4cc85d0e45111db7fd2ef43487d43a1353882763fe6572a90463d64e97b3b5f2` |
| I-12 | `sdd/tasks/NAVEGACAO-MARCA-20261201/marca-referencia.png` | oráculo | `ee62d811106f06db44b3d9567c8e870ae38202690ce6aea22e1a3e3756d2ceee` |
| I-13 | `application/crates/ox-ui/src/desktop/identity.rs` | material | `3c6246f614bfd3d4e61b348d8e7f6156068f2b2e60250140f843660efe2b1e66` |
| I-14 | `application/crates/ox-ui/src/desktop/chrome.rs` | material | `5f218c2cf9b2832d64c0393f9d1c7c4b041a835332f465d34f7aa6449fa6ce04` |
| I-15 | `application/crates/ox-ui/assets/identity/logo-escuro.svg` | material | `35c7786a9a9001d8091a8aa535c1a35a65f7f96d9ea55aa0ef35e6e64646ff5e` |
| I-16 | `application/crates/ox-ui/assets/identity/logo-branco.svg` | material | `1a3f095410022f71ecd3282e013bc3396e3c4ff585624bdb38a7b0d7d4d3f3e7` |
| I-17 | `application/Cargo.toml` | configuração | `3c20eedfe1ddc349a9cb64303d96d2ab2991f51d088d5a9cb58df1ded3822a28` |
| I-18 | `application/Cargo.lock` | configuração | `010a7b88ae32cfaf77582a65017c342a9e2fab5c649644b602cc9d8844850f8e` |
| I-19 | `application/crates/ox-ui/assets/identity/README.md` | oráculo | `1a19761a7c8ba25aaeb9f733c4a0ea723e08ba529c1471489047515106c375b8` |

| AC | Critério (SHA-256) | Método executado | Inputs | Resultado observado | Estado |
|---|---|---|---|---|---|
| AC-01 | `7e0cf8358ca1ba150df008453f67f84c9bfb39955ea5a4c1849ef571eec2e37f` | Testes da UI e regressão X11 por cliques nas duas escalas | I-01, I-02, I-03, I-04, I-17, I-18 | Explorador e paleta substituem a tela. O painel inferior conserva o documento e o estado da tarefa. Em X11, Tarefas → Visão do projeto → Tarefas restabeleceu a faixa inicial com igualdade de pixels. | APPROVED |
| AC-02 | `1961d0bf97d191e4f9867e84a4be466d01723a62f56fa1ad99ed1416574cfa9b` | Revisão visual independente nas capturas X11, 100% e 200% | I-03, I-04, I-05, I-06, I-07, I-08, I-09 | Parecer ao OX-V01 aprovou o título único e coerência entre a faixa, a seleção e o conteúdo. Tooltip de foco recobre parte do conteúdo em duas capturas sem impedir a identificação. Impacto baixo. | APPROVED |
| AC-03 | `e08a60db63ae56c1ff24f70fae7560b64872e7091d520cfc68a0b0bba99c9c65` | Comparação dos SVGs com `cmp`, inspeção da função de renderização e revisão visual independente nas duas escalas | I-04, I-05, I-06, I-07, I-09, I-10, I-11, I-12, I-13, I-14, I-15, I-16, I-17, I-18, I-19 | As cópias coincidem byte a byte. Tiny Skia usa o tamanho físico na renderização do SVG. O revisor aprovou curvas e diagonais com bordas suaves e composição fiel nas duas superfícies no tema Claro. | APPROVED |

Contexto do validador: mesma raiz para a verificação técnica na rota Local e revisor visual em contexto independente, sem histórico herdado. A observação visual cobre apenas tema Claro, X11 via Xwayland em Mutter headless, janela de 1280×820 lógicos e escalas 100% e 200%. A comparação de arquivos inclui a variante Alto contraste.

## 9. Fechamento

- Documentação: `DESIGN.md`, `docs/design/ide-shell.md`, `application/crates/ox-ui/assets/identity/README.md` e `sdd/specs/ide-shell.md` atualizados.
- `sdd/project.md`: atualizado.
- Inputs da seção 8 alterados no fechamento: nenhum.
- Checks de governança: `python3 sdd/tools/validate.py --root . --task NAVEGACAO-MARCA-20261201`, validação de `sdd/specs/ide-shell.md` pela função `spec_errors` e `python3 sdd/tools/sddtask.py evidence --task NAVEGACAO-MARCA-20261201 --check --require-all`, todos com exit 0. Escopo restrito à task, spec, autoridades de entrada e paths explícitos da evidência, conforme POL-11.
- Pendências: auditoria independente pelo mantenedor, conforme workflow.
- Estado final: concluída.
