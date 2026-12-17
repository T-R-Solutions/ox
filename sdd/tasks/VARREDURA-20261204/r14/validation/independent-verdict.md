**Parecer: fechamento não aprovado.** Há verificações positivas, mas o pedido de “100% corrigido e verificado” permanece incompleto. Bandit retorna exit 1, e faltam observações integradas obrigatórias. Não escrevi no material.

A observação dependente da qualificação de contexto foi interrompida. Esse limite exige nova rodada qualificada e não certifica exclusividade global.

| Pedido → critério | Estado | Observado frente ao esperado |
|---|---|---|
| Corrigir links e evidências → AC-01 | INCONCLUSIVE | Controles válidos, quebrados, alterados, symlink e escape responderam corretamente. Das 94 ocorrências originais, 92 destinos resolvem no material permitido e dois links foram alterados/removidos. As oito projeções não comprovam a integridade dos snapshots históricos completos. |
| Corrigir dependências → AC-02 | UNVERIFIED | Lock e grafo apresentam `bytes 1.12.1`, ausência de `rustybuzz` e unificação de `kurbo`/`miniz_oxide`. Não observei Clippy estrito, Deny completo, Trivy, Grype ou OSV atuais. |
| Validar entradas dos scanners → AC-03 | REJECTED | Bindings estáticos conferem; Ruff e RustSec passam. **Bandit apresenta 535 ocorrências: 329 médias, 206 baixas e nenhuma alta**, após a baseline, sem erros de análise. O gate esperado não está limpo. |
| Remediar segurança conforme a causa → AC-04 | INCONCLUSIVE | Gitleaks, Opengrep e YARA passam no pacote permitido. Recompus as 195 coordenadas originais do Gitleaks e observei controles negativos eficazes. O histórico Git permanece indisponível; preimages das duas ocorrências antigas do Opengrep não comprovam, sozinhos, toda a sucessão funcional. |
| Rastrear as 14 fases → AC-05 | INCONCLUSIVE | Conferi as 330 coordenadas do mapa original, preservando multiplicidade. Há correspondência parcial com fontes, controles e pendências atuais; faltam observações integradas e efeitos históricos completos. Nenhuma aprovação histórica foi renovada. |
| Preservar renderer e comportamento nativo → AC-06 | INCONCLUSIVE | Passaram PNG, shaping, 19 testes de renderer e comparações integrais de 20 buffers offscreen e 24 arquivos SVG de pixels/metadados. Faltam jornadas e budgets das 12 células X11/Wayland. |
| Vincular Cargo aos inputs consumidos → AC-07 | INCONCLUSIVE | Seleção física de 19 entradas correta; 29 casos de comparação em memória responderam conforme o contrato. Vendor está incluído; outputs e documentação externa não invalidam indevidamente. Machete isolado passa. Integração real de cópia, publicação e finalização permanece sem observação. |
| Preservar exclusão ancorada → AC-08 | APPROVED | Opengrep detectou somente os dois controles externos a `application/vendor`; sem exclusão, detectou os três. `errors=[]`. O argv planejado contém raiz explícita e `/application/vendor`. |
| Executar complete estabilizado → AC-09 | UNVERIFIED | O plano público seleciona 26 checks, incluindo os 24 legados. Plano não comprova execução. Falta recibo publicado de `run --scope complete` com exit 0 e integridade durante a coleta. |
| Repetir o ciclo até fechamento → AC-10 | INCONCLUSIVE | A qualificação de contexto não ficou estabelecida; a parte dependente foi interrompida. Não há base suficiente para comprovar o ciclo completo exigido. |
| Explicar a origem dos relatórios → AC-11 | APPROVED | A explicação documental distingue seleção, execução, captura, gates e publicação, separando implementação vigente do recorte histórico. Aprovação limitada à explicação documental. |
| Revalidar os blobs autorizados → AC-12 | APPROVED | Recalculei bytes, tamanhos e digests dos **12 blobs**, dos **dois auxiliares**, e recompus **211 objetos de árvore**. Conclusão exclusivamente de consistência offline local. |

Na origem documental, confrontei a explicação com os 11 trechos positivamente selecionados de cinco fontes e recalculei seus hashes:

| Afirmação | Fonte/localizador | SHA-256 do trecho, prefixo |
|---|---|---|
| Seleção e diferença entre `plan`/`run` | OX-RUN, 48–61 | `5f5990d90310` |
| Responsabilidades dos componentes Ox | OX-RUN, 239–250 | `cafef8db91e7` |
| Montagem das fontes e despacho Toolbox | TOOLBOX, 1–23 | `31095969ce86` |
| Streams, códigos e responsabilidade pelos gates | TOOLBOX, 73–92 | `aee546c064b3` |
| Conferência do assessment e agregação | OX-JSON, 142–185 | `378013e1eb13` |
| Confirmação das referências publicadas | OX-PUB, 58–85 | `41768aa06f27` |
| Retenção de duas datas | OX-RET, 5–16 | `7287909b4c67` |

Os hashes integrais e localizadores constam de `documented-origin/sources.json`. O recorte histórico contém 14 fases; o plano público atual seleciona 26 checks. Essa diferença não autoriza reconstruir execução ou autenticar brutos ausentes.

No AC-12, os doze membros são `Cargo.toml.orig`, dez arquivos diretamente em `src/` e `src/window/compositor.rs`. **`Cargo.toml.orig` corresponde a `tiny_skia/Cargo.toml` upstream; o manifesto normalizado não o substitui.** O Cargo.toml do workspace e a licença são auxiliares separados. Os 211 objetos de árvore também constituem outra contagem. Controles de omissão, duplicação, troca de papel, digest, manifesto normalizado e contagem foram rejeitados.

As observações próprias principais foram:

| Método/comando efetivamente usado | Resultado |
|---|---|
| Bandit com `tools.json → bandit.argv`, corpus absoluto de 317 fontes | Exit **1**, 535 ocorrências |
| Ruff com configuração entregue e mesmas 317 fontes | Exit **0**, sem achados |
| Cargo Audit com argv/cwd/env nominados | Exit **0**, 1.597 advisories, sem vulnerabilidades ou warnings sob a política existente |
| Gitleaks `dir`, política vigente, redação e relatório em stdout | Pacote: **0**; controles alterados: **10** |
| YARA `scan --output-format json --recursive … .` | Exit **0**, sem matches |
| Opengrep com regras locais e exclusão ancorada | Pacote: **0**; controles positivos: **1**, sem erros |
| ShellCheck com argv nominado | Exit **0** |
| Machete `--skip-target-dir --no-ignore .` | Exit **0** |
| Binários de teste permitidos e renderer integral readonly | Positivos: **0**; referências ausentes/truncadas/alteradas: **101** |
| `automate.sh plan … --scope complete` e plano do adapter Opengrep | Ambos **0** |
| Métodos offline de origem, inventários e controles próprios em memória | Exit **0** |

Na revisão contextual do Bandit, examinei as 535 coordenadas: 90 imports, 116 chamadas de subprocesso e 329 referências temporárias. Revalidei 50 comparações lexicais, 14 usos de allocators e 29 chamadas com guardas precedentes. **Essas propriedades não aprovam os efeitos completos, a instalação dos executáveis ou os ambientes históricos**, nem transformam cada alerta em vulnerabilidade confirmada.

As 14 fases originais ficam rastreadas assim:

| Fase | Observação atual / pendência |
|---|---|
| ox | Links e freshness testados; integridade histórica parcial |
| governance-tests | Controles focados executados; suíte global não executada |
| ruff | Nativo passou |
| rust-clippy | Correções estáticas examinadas; gate pendente |
| deny | Grafo/política examinados; gate pendente |
| audit | Nativo passou sob a política preservada |
| gitleaks | 195 coordenadas recompostas; controles passaram |
| history | Somente agregado original disponível |
| opengrep | Scan atual e controle de exclusão passaram; sucessão histórica parcial |
| osv | Substituição no grafo examinada; scanner pendente |
| trivy | Alvo antigo confrontado com material atual; scanner pendente |
| grype | Mesma pendência, sem transferir resultado de outro scanner |
| bandit | Nativo falhou; revisão contextual permanece incompleta |
| malware | YARA atual passou; replay histórico não realizado |

Recuperei as partes necessárias das saídas truncadas por consultas delimitadas e nova extração compacta. Tentativas inválidas de sondagem foram corrigidas e não contaram como evidência de produto. A conferência final dos **1.119 materiais nominados** não encontrou divergências de tamanho ou SHA-256; isso comprova integridade local, sem substituir testes funcionais.

**Condição de retomada:** devolver as pendências à análise, seguir planejamento, correção, testes e nova validação qualificada; obter os gates integrados, a matriz gráfica e o recibo complete estabilizado. Nenhum critério obrigatório foi declarado inaplicável, e não foi identificada exigência adicional do pedido fora dos doze critérios.