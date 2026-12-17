**Parecer: aceite integral impedido por falta de evidência de preservação das alterações preexistentes (POL-05).** AC-02 a AC-06 estão atendidos pelas evidências fornecidas. AC-01 tem observação técnica favorável, com aceite visual reservado à revisão separada prevista no pedido.

| Pedido → critério | Estado | Observação e método |
|---|---|---|
| Composição de S01, S12 e S13/S14 → AC-01 | **Parcial** | Inspeção do código e de capturas nas duas resoluções e três temas: grade, agrupamentos, painel com gráficos, plugins em largura disponível, árvore e seis páginas presentes. Não identifiquei corte indevido, sobreposição ou ilegibilidade de severidade média ou superior na amostra examinada. A comparação com o canvas pertence à revisão visual separada. |
| Dados reais e estados honestos → AC-02 | **Atendido** | Views usam histórico e varredura para datas, fixação, linguagens e branch. Plugins, provedores, agentes, consumo e permissões apresentam ausência ou indisponibilidade explicada. Os papéis de agentes estão identificados como referência. Testes de renderização constam como aprovados. |
| Persistência compatível dos recentes → AC-03 | **Atendido** | Código e testes cobrem leitura do formato 1 sem regravação na leitura, publicação no formato 2, ordem de abertura, persistência da fixação, limite de fixados, evicção e recusa preservadora de versões desconhecidas. |
| Varredura limitada e descartável → AC-04 | **Atendido** | Worker fora das views; limites de profundidade, entradas e tempo; resultado parcial; exclusão de diretórios ocultos/build; recusa de links nas fixtures; leitura limitada de HEAD e descarte por identificação do pedido. Testes pertinentes aprovados no log. |
| Teclado e preferências → AC-05 | **Atendido** | Inspeção de `controls()`, handlers e testes, complementada pelas capturas da jornada nativa: ordem de controles, foco visível, revelação por rolagem, Aplicar mantendo a janela, OK retornando e Cancelar/Escape restaurando as preferências de referência. |
| Checks do workspace → AC-06 | **Atendido por registros** | Os três comandos exigidos têm exit 0 nos logs. Não foram reexecutados neste sandbox somente leitura. |
| SVGs, paleta e dependências → restrições | **Conforme no material observado** | SVGs embutidos sem texto, tintas e séries obtidas da paleta. O diff entregue não registra adição de dependências ou features do Iced. |
| Preservar mudanças existentes → POL-05, sem AC específico | **Não verificável; impede aceite** | Falta uma base com o conteúdo não commitado anterior às edições. |

O achado impeditivo é a **ausência de base verificável para POL-05**. O [registro inicial](material/estado-git-inicio.txt) informa, na linha 35, que o conteúdo anterior não commitado não foi preservado separadamente. O esperado era vincular as edições à base efetivamente observada e permitir conferir sua preservação. O diff contra HEAD mistura alterações anteriores e atuais; a listagem de arquivos modificados e seus horários não resolve essa comparação. Isso impede demonstrar a conformidade, sem constituir prova de que houve reversão.

Os inputs tiveram estes papéis: `PEDIDO.md`, DESIGN revisão 5.0, `surfaces.md` e recorte da spec como contrato/oráculos; fontes, manifests e diff como implementação; testes como material de exame; logs e capturas como evidência de execução; estado inicial como evidência limitada de preservação.

Os registros examinados apresentam:

| Comando | Resultado registrado |
|---|---|
| `cargo fmt --check` | exit 0 |
| `cargo clippy --workspace --all-targets --locked --offline -- -D warnings` | exit 0 |
| `cargo test --workspace --locked --offline` | exit 0 |
| Ensaio `redesigned_surfaces_rendered_by_keyboard` | exit 0; 1 teste aprovado |

O Clippy adicional com lints pedantic/nursery/cargo terminou com exit 0 e oito warnings; ele usa flags diferentes do comando exigido pelo AC-06.

Minha observação foi exclusivamente de leitura: buscas e inspeções com `rg`, `cat`, `sed`, `nl`, `wc` e `tail`, além de inventário Python dos PNGs, todos com exit 0, e abertura de imagens. Confirmei **82 PNGs**, dimensões coerentes com os nomes e presença das **48 capturas-base** das oito superfícies/páginas × duas resoluções × três temas. A inspeção visual foi amostral, incluindo estados vazio, indisponível, foco e aplicação/cancelamento.

Permanecem como limites a comparação com o canvas, atribuída ao revisor visual separado, e a ausência da base necessária a POL-05. Não houve edição, compilação, subdelegação ou execução dos procedimentos proibidos nesta rodada.