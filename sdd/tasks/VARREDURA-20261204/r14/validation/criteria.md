# Critérios de aceitação

- AC-01: links de documentação e retomada de registros fechados recebem a interpretação prevista | método: testes focados de links e evidência com casos válidos e defeituosos | esperado: links históricos têm origem verificável, links reais inválidos falham e o estado de evidência alterada continua detectável.

- AC-02: o grafo de dependências atende aos gates estritos de Clippy e Deny e resolve os achados de Trivy, Grype e OSV | método: Clippy estrito, Deny e inspeção do grafo efetivo e das fontes inspecionadas pelos scanners | esperado: checks com exit 0 e achados resolvidos, ou dependência impeditiva identificada para retomada.

- AC-03: os controles de Ruff, Bandit e RustSec têm entradas válidas e revisadas | método: verificar os bindings estáticos, recibo da base e checks nativos aplicáveis | esperado: gates aceitam entradas atuais sob a política existente, com saída e limitações registradas.

- AC-04: achados Gitleaks, history, Opengrep e malware são remediados conforme sua causa | método: conferir metadados e proveniência permitidos e verificar ocorrências com oráculos focados | esperado: ocorrências corrigidas ou decisões externas identificadas, com regras de detecção e retenção preservadas.

- AC-05: as 14 fases têm correspondência entre ocorrência original, correção ou pendência e observação atual, com preservação das entradas históricas e limites de permissão | método: confrontar recortes autorizados, diffs delimitados e recibos por fase | esperado: cada fase tem estado e retomada rastreáveis e nenhuma aprovação histórica é renovada.

- AC-06: as alterações de dependências preservam o perfil SVG, o renderer e o comportamento nativo no envelope vigente | método: exame do grafo e fontes, testes PNG/SVG, comparação integral de buffers raster e jornadas/matriz nativas X11/Wayland | esperado: perfil e assets preservados, buffers equivalentes e budgets/jornadas vigentes atendidos, com limites de observação explícitos.

- AC-07: os checks Cargo executados em `snapshot/application` vinculam sua integridade às entradas consumidas da aplicação | método: fixtures de seleção com vendor e outputs, mutação relevante e irrelevante e execução focal Machete | esperado: vendor incluído, outputs excluídos, mutação relevante invalida e mudança documental externa não invalida o resultado.

- AC-08: a exclusão vigente `application/vendor` no Opengrep permanece ancorada à raiz do snapshot | método: fixture nativa com unsafe dentro de application/vendor e fora dela, em application/vendorized e scripts/vendor, mais teste do argv | esperado: somente application/vendor é excluído, os dois alvos próprios continuam detectados e o scanner não relata erro.

- AC-09: a execução de `run --scope complete` observa os inputs estabilizados após as correções | método: conferir o recibo publicado dessa execução conduzida pelo mantenedor, os resultados de cada check e os vínculos de integridade | esperado: exit 0, nenhum finding ou check falho/bloqueado e nenhuma alteração de input durante a coleta.

- AC-10: o fluxo incorpora as pendências da validação e repete análise, planejamento, execução, testes e nova validação antes do fechamento | método: conferir eventos factuais recortados, cobertura pedido → AC → observação e configuração de contexto de cada rodada, usando como oráculo o contrato de coordenação da validação do workflow | esperado: nenhuma pendência reparável encerrada por declaração, reenvio do mesmo resultado ou redução de critério; impedimento concreto mantém estado incompleto e condição verificável de retomada.

- AC-11: a origem dos relatórios é explicada com documentação qualificada do Ox e da Toolbox, distinguindo seleção, execução, captura de stdout/stderr/exit, gates e composição dos resultados | método: confrontar documentos nominais e trechos técnicos pertinentes em tabela afirmação → fonte/localizador/hash | oráculo: contratos documentais atuais positivamente qualificados | esperado: cadeia e responsabilidades rastreáveis, diferenças entre fluxo documentado e observação original explicitadas, sem inferir execução do plano/código ou autenticar brutos indisponíveis.

- AC-12: os 12 blobs autorizados são identificados e revalidados contra os pins e arquivos offline qualificados, com auxiliares e árvores contabilizados separadamente | método: conferir os 12 membros nominais, bytes/tamanhos/digests e recomposição pelos oráculos permitidos | oráculo: archive público autorizado e registros upstream preservados | esperado: 12 blobs sem omissão/substituição/duplicação, dois auxiliares e 211 objetos de árvore distinguidos, conclusão limitada à consistência local observada sem alegar nova aquisição ou autenticação externa.
