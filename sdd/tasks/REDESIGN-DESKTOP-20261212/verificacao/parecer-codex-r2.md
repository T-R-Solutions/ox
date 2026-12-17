**Parecer: não aprovado para conclusão integral.** A entrega implementa a maior parte da composição solicitada, mas apresenta três não conformidades técnicas e lacunas de evidência que impedem atestar “100% concluído”.

Os achados abaixo resultam de inspeção estática; não foram reproduzidos nesta rodada, pois o sandbox é somente leitura.

1. **Severidade média — foco das abas de Plugins pode ficar fora da área visível (AC-05).**  
   Em [desktop.rs:1593](/tmp/claude-1000/s/569094504657/scratchpad/codex-pkg/material/application/crates/ox-ui/src/desktop.rs:1593), a navegação por Tab revela automaticamente controles de S01 e Configurações, mas não as abas 750–752 de S12. Com a composição empilhada de Plugins e o documento rolado, o foco pode alcançar uma aba sem trazê-la à área visível. Essa composição ocorre inclusive em 1024×768 ao ampliar a navegação lateral. Esperado: revelar cada aba ao receber foco. O ensaio fornecido abre e captura S12, mas não percorre suas abas por Tab após rolagem.

2. **Severidade média — prazo e cancelamento não cobrem toda a varredura (AC-04).**  
   Em [project_facts.rs:147](/tmp/claude-1000/s/569094504657/scratchpad/codex-pkg/material/application/crates/ox-ui/src/desktop/project_facts.rs:147), ambos são consultados apenas dentro do laço de entradas. A drenagem de diretórios vazios pendentes continua sem essas consultas; a leitura da branch também ocorre depois, fora do orçamento. Esperado: interromper cooperativamente a exploração pendente quando o prazo terminar e marcar o resultado parcial. Os testes presentes verificam prazo zero em diretório com entradas, sem cobrir essa lacuna.

3. **Severidade média — tabela de atalhos não deriva da fonte do mapeamento (REQ-12).**  
   A tabela usa `SHORTCUTS`, declarada em [desktop.rs:197](/tmp/claude-1000/s/569094504657/scratchpad/codex-pkg/material/application/crates/ox-ui/src/desktop.rs:197), enquanto `map_event`, na linha 1758, mantém as combinações e ações em outro conjunto de declarações. Existe teste de correspondência, mas permanecem duas fontes independentes. Esperado pelo contrato vigente: tabela e reconhecimento derivados da mesma fonte. Esse requisito não está explicitado nos seis ACs do pedido, mas consta no recorte da spec e permanece obrigatório.

A matriz pedido → critério → observação é:

| Parte do pedido | Critério | Estado | Observação e método |
|---|---|---|---|
| Composição de Home, Plugins e Configurações | AC-01 | **Parcial** | Código e amostra de seis capturas mostram grade, painéis, árvore e ícones. As 62 imagens têm dimensões coerentes com os nomes e cobrem as seis combinações de tamanho/tema. Comparação com o canvas e aceite visual integral ficam reservados à revisão própria. |
| Dados reais e indisponibilidades honestas | AC-02 | **Atende no material examinado** | Views usam histórico e varredura para projetos; plugins, provedores, agentes, consumo e permissões têm estados vazios ou indisponíveis explicados. Papéis estáticos aparecem identificados como referência. |
| Histórico compatível, datas e fixação | AC-03 | **Atende pelas evidências fornecidas** | Código e testes cobrem migração 1→2, ordem MRU, persistência da fixação, evicção preservando fixados e recusa de versão futura sem sobrescrita. |
| Varredura limitada, externa à view e descartável | AC-04 | **Não atende integralmente** | Worker, limites de profundidade/entradas, recusa de links e descarte por serial estão presentes e testados. Permanece o achado temporal nº 2. |
| Teclado e semântica de Configurações | AC-05 | **Não atende integralmente** | Ordem dos controles e Aplicar/OK/Cancelar/Escape têm cobertura de código e testes. Permanece o achado de foco nº 1; a jornada nativa não cobre todas as novas interações. |
| Checks do workspace | AC-06 | **Atende pelos logs** | Os três comandos exigidos registram exit 0. Não foram reexecutados nesta rodada. |
| Fonte compartilhada dos atalhos | REQ-12 | **Não atende** | Duas declarações independentes; achado nº 3. |
| SVGs, cores e dependências | Restrições | **Compatível com o recorte** | Novos desenhos são embutidos, sem texto SVG, e recebem cores da paleta. O diff fornecido não evidencia novas dependências ou features. |
| Preservação de alterações preexistentes | POL-05 | **Não verificável** | O pacote contém nomes dos arquivos inicialmente modificados e diff contra HEAD, sem seus conteúdos iniciais. Isso não permite demonstrar preservação das alterações não commitadas. |

Usei `PEDIDO.md`, DESIGN revisão 5.0, `surfaces.md` e o recorte da spec como contratos; fontes e diff como objeto examinado; testes, logs e capturas como evidências; e a listagem inicial do Git como contexto limitado de preservação.

| Comando registrado no pacote | Resultado |
|---|---|
| `cargo fmt --check` | exit 0 |
| `cargo clippy --workspace --all-targets --locked --offline -- -D warnings` | exit 0 |
| `cargo test --workspace --locked --offline` | exit 0; dez testes desktop ignorados nessa execução |
| Ensaio `redesigned_surfaces_rendered_by_keyboard` | exit 0; um teste passou, nove filtrados |
| Clippy adicional com pedantic/nursery/cargo | exit 0, com oito avisos; não altera o resultado do comando exigido por AC-06 |

Nesta rodada executei somente leituras, buscas e inspeção de imagens. A auditoria dos cabeçalhos PNG terminou com exit 0 e nenhuma divergência dimensional. Não editei arquivos nem executei builds, testes ou publicação.

Permanecem como limites de aceite a revisão visual separada, com acesso ao canvas, e a comprovação de POL-05 mediante uma base inicial que conserve o conteúdo não commitado. A ausência dessas evidências não demonstra violação, mas impede sua aprovação.