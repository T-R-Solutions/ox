**Parecer: NÃO ACEITO.** A entrega apresenta a composição solicitada, mas contém três achados de severidade média e uma divergência funcional. Também faltam evidências para concluir integralmente o aceite visual, a jornada por teclado e a preservação das alterações preexistentes.

Usei o PEDIDO.md como contrato; DESIGN.md revisão 5.0, surfaces.md e tokens como oráculos; código e diff como implementação; testes, logs e 58 capturas como evidências. A inspeção foi somente leitura, sem compilação, edição ou subdelegação.

| Pedido → critério | Estado | Observação e método |
|---|---|---|
| S01, S12 e S13/S14 → AC-01 | **Inconclusivo** | Revisei as capturas nas duas resoluções e nos três temas. Barras, grade, agrupamentos, gráficos, painéis, árvore, seis páginas e rodapé estão presentes. Não identifiquei sobreposição ou texto ilegível nos quadros. O canvas v3 aprovado não foi incluído, impedindo conferir sua fidelidade diretamente. |
| Dados reais e indisponibilidades → AC-02 | **Reprovado** | Views e testes apresentam corretamente estados vazios para plugins, provedores e agentes, além de consumo e permissões indisponíveis. Entretanto, falhas na leitura de branch aparecem como “Sem Git” — achado 3. |
| Histórico compatível → AC-03 | **Atendido pelas evidências fornecidas** | Código, testes e log cobrem migração 1→2, ordem MRU, data, fixação, limite de fixados, evicção e preservação/recusa de versão futura. |
| Varredura limitada e descartável → AC-04 | **Reprovado** | Há worker, limites, marcação parcial, exclusão de diretórios e descarte por serial. A leitura de `gitdir:` permite seguir links em componentes intermediários — achado 2. |
| Navegação por teclado → AC-05 | **Inconclusivo** | Ordem e ativação têm testes; o ensaio percorre categorias, temas e recentes. Faltam observações nativas de foco em cada novo controle e das jornadas completas de Aplicar e Cancelar. |
| Checks → AC-06 | **Atendido nos logs** | Os três comandos exigidos registram exit 0. Não foram reexecutados nesta rodada. |
| SVG próprio, perfil existente e cores autorizadas → restrições | **Reprovado quanto às cores** | SVGs são embutidos e sem texto; não há mudança de manifestos no diff fornecido. Há cores novas fora dos tokens — achado 1. |
| Projeto mais recente como seleção padrão → suposição do pedido, sem AC específico | **Não atendido** | Um fixado antigo tem prioridade como seleção inicial — achado 4. |
| Preservar alterações preexistentes → POL-05 | **Inconclusivo** | O diff contra HEAD mistura alterações anteriores e atuais. Não há snapshot anterior à tarefa que permita verificar preservação. |

Os achados são:

1. **Média — cores fora da paleta autorizada.** [glyphs.rs:228](/tmp/claude-1000/s/569094504657/scratchpad/codex-pkg/material/application/crates/ox-ui/src/desktop/glyphs.rs:228) introduz cores literais como `#DE6A33`, `#3178C6` e `#F2C94C`, ausentes de tokens.json e tokens.rs. Confirmei por comparação automatizada em memória, incluindo os valores RGB de tokens.rs. **Esperado:** usar exclusivamente as cores autorizadas; a restrição não prevê exceção para ícones de linguagem.

2. **Média — links simbólicos ainda podem ser seguidos na leitura de branch.** Em [project_facts.rs:221](/tmp/claude-1000/s/569094504657/scratchpad/codex-pkg/material/application/crates/ox-ui/src/desktop/project_facts.rs:221), o diretório indicado por `gitdir:` é usado para acessar `HEAD`. `read_small()` verifica somente o componente final; diretórios intermediários simbólicos continuam sendo resolvidos pelo sistema. **Esperado:** recusar links também nesse percurso. A constatação é estática; os testes fornecidos não cobrem esse caso.

3. **Média — indisponibilidade é apresentada como ausência de Git.** `branch()` retorna `None` tanto quando não existe Git quanto quando `HEAD` está ilegível, excede o limite ou não pode ser interpretado. [start.rs:109](/tmp/claude-1000/s/569094504657/scratchpad/codex-pkg/material/application/crates/ox-ui/src/desktop/start.rs:109) transforma todos esses resultados em “Sem Git”. **Esperado:** distinguir ausência confirmada de informação indisponível, com motivo. Os testes de leitura limitada já exercitam situações que perdem essa distinção.

4. **Baixa — seleção inicial diverge da suposição contratada.** [start.rs:76](/tmp/claude-1000/s/569094504657/scratchpad/codex-pkg/material/application/crates/ox-ui/src/desktop/start.rs:76) escolhe o primeiro item após agrupar fixados antes dos demais. Assim, um projeto fixado antigo substitui o mais recente como padrão. O teste `pinned_rows_lead_the_tab_order_and_pin_requests_go_to_the_store` confirma esse comportamento. **Esperado:** manter a ordem visual dos grupos e selecionar inicialmente o projeto mais recente.

Os resultados registrados são:

| Comando fornecido | Exit |
|---|---:|
| `cargo fmt --check` | 0 |
| `cargo clippy --workspace --all-targets --locked --offline -- -D warnings` | 0 |
| `cargo test --workspace --locked --offline` | 0 |
| Ensaio `redesigned_surfaces_rendered_by_keyboard`, via Mutter/Xwayland privado | 0 |

O log de testes registra 88 testes aprovados no ox-ui e um auxiliar ignorado; os dez ensaios gráficos ficam ignorados na suíte comum. O ensaio específico de redesign foi executado separadamente, com um teste aprovado. O Clippy adicional com grupos pedantic/nursery terminou com oito warnings; ele não substitui o comando obrigatório acima.

Nesta rodada, as leituras com `rg`, `sed`, `cat` e `nl`, além da auditoria Python de cores e cabeçalhos PNG, terminaram com exit 0. Confirmei 29 capturas de 1600×1000 e 29 de 1024×768. Essas verificações não substituem as jornadas nativas ausentes nem comprovam POL-05.

Como limite de independência, houve contato incidental com conteúdo fora do recorte permitido na spec. A observação dependente desse conteúdo foi interrompida; ele não sustenta as constatações técnicas acima. O aceite independente exige nova rodada com o pacote devidamente recortado.