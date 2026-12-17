**Parecer: aceite impedido nesta rodada.** O material sustenta boa parte dos requisitos técnicos, mas não permite comprovar a preservação das alterações preexistentes exigida pela POL-05. O aceite visual integral também depende da revisão separada prevista no pedido.

Usei o PEDIDO.md e os recortes de especificação como contrato; código e diff como objeto de inspeção; logs como evidência de execução anterior; capturas como evidência visual nativa.

| Pedido → critério | Estado | Observação |
|---|---|---|
| Composição de S01, S12 e S13/S14 → AC-01 | **Parcial** | Painéis, grade agrupada, ícones, gráficos, árvore, migalhas e rodapé estão implementados. Conferi dimensões dos 62 PNGs: nenhuma inconsistência; estão presentes as 48 combinações principais. Inspecionei visualmente 25 capturas, sem identificar sobreposição ou texto ilegível nessa amostra. A comparação integral com o canvas permanece com o revisor visual separado. |
| Dados reais e indisponibilidades → AC-02 | **Atendido no material** | Recentes alimentam datas e fixação; leitura do projeto fornece branch e linguagens. Plugins, provedores, agentes e consumo exibem ausência ou indisponibilidade com motivo. Papéis de agentes estão identificados como referência; permissões aparecem como não aplicadas. Há testes dos estados vazios e indisponíveis. |
| Persistência compatível → AC-03 | **Atendido no material** | Código e testes cobrem leitura do formato 1, gravação no 2, ordem MRU, preservação de caminhos ausentes, data, fixação, limite de fixados, evicção e recusa de versão futura sem sobrescrita. |
| Varredura limitada e descartável → AC-04 | **Atendido no material** | Worker fora da view; limites de oito níveis, 20 mil entradas e 400 ms; indicação parcial; exclusão de diretórios de build; recusa de links; HEAD limitado a 256 bytes; cancelamento e descarte por identificador da solicitação. Os testes pertinentes constam como aprovados. |
| Teclado e confirmação de preferências → AC-05 | **Parcial** | Ordem dos controles e semântica de Aplicar/OK/Cancelar/Escape têm cobertura unitária. Capturas comprovam foco em recentes, categorias, tema e OK após Aplicar. Falta observação suficiente para afirmar foco visível em **todos** os novos controles; a jornada nativa também não ativa Cancelar após modificar a prévia. |
| Checks do workspace → AC-06 | **Atendido pelos registros** | Os três comandos exigidos registram exit 0. Não os reexecutei no sandbox somente leitura. |

O impedimento principal é a **ausência da base inicial não commitada para verificar a POL-05**. O próprio [estado inicial](/tmp/claude-1000/s/569094504657/scratchpad/codex-pkg/material/estado-git-inicio.txt:35) informa que esse conteúdo não foi preservado separadamente. O diff contra HEAD mistura mudanças anteriores e atuais; portanto, não demonstra que as alterações preexistentes de `desktop.rs`, `views.rs` e `project_store.rs` foram conservadas. O esperado é uma base recuperável que permita comparar esses conteúdos e atribuir as edições. Trata-se de uma lacuna de evidência que impede aceite, sem demonstrar, por si só, perda de código.

A cobertura nativa de AC-05 também precisa ser complementada. O [ensaio](/tmp/claude-1000/s/569094504657/scratchpad/codex-pkg/material/application/crates/ox-app/tests/desktop.rs:1542) envia teclas e registra imagens, mas seu sucesso isolado não comprova todos os estados esperados. Para fechar o critério, falta observar os controles restantes em foco e o descarte de uma prévia modificada por Cancelar/Escape.

Os resultados fornecidos são:

| Comando registrado | Resultado |
|---|---|
| `cargo fmt --check` | exit 0 |
| `cargo clippy --workspace --all-targets --locked --offline -- -D warnings` | exit 0 |
| `cargo test --workspace --locked --offline` | exit 0; ox-ui: 90 aprovados, um auxiliar ignorado |
| Ensaio nativo `redesigned_surfaces_rendered_by_keyboard` | exit 0; um teste aprovado |

O clippy adicional com grupos pedantic/nursery registra oito avisos; ele usa outra configuração e não invalida o resultado do comando exigido por AC-06.

Minhas verificações foram somente leitura, usando `rg`, leitura de fontes/logs, visualização de PNGs e scripts Python — comandos concluídos com exit 0. Comparei também os **189 papéis de cor** de `tokens.rs` com os três temas do JSON: nenhuma divergência. Os novos SVGs usam geometria embutida e coloração pela paleta; não identifiquei acréscimo de dependências ou features no diff fornecido.

A cobertura fica limitada ao pacote: sem compilação própria, execução interativa ou canvas v3. As capturas registram X11/Xwayland a 100%; conteúdo abaixo da área visível exige observação da rolagem. Nenhum arquivo foi alterado.