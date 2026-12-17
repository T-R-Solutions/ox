# TELEMETRIA-AGENTES-20261214 — O-5: candidato de telemetria local de agentes

- Data de abertura: 2026-12-14
- Rota: Completa — ferramenta nova de medição ligada a evidência, à vedação da POL-11 e a decisões futuras de processo (risco material de integridade e autorização)
- Revisão atual: r1
- Spec(s): NOT APPLICABLE — capacidade candidata, não adotada; a spec viva fica bloqueada até autorização de escrita em `sdd/specs/` (pendência na seção 9)
- Estado: incompleta

<!-- Gerado por `sddtask.py new`; regras em sdd/workflow.md. -->

## 1. Prompt

Pedido original (literal): "Execute exclusivamente a etapa `../ox_refactor/03-CLAUDE-O5-telemetria.md`, considerando os resultados das etapas 01 e 02."

Continuação literal do mesmo pedido (mantenedor, 2026-12-14):

> # Autorizações
>
> 1. Autorizo iniciar a etapa 03 antes do aceite independente da etapa 02, pois não existe dependência técnica direta entre suas implementações. A etapa 02 permanece incompleta e UNVERIFIED.
>
> 2. Autorizo criar o registro da nova task e seu diretório de evidências em `sdd/tasks/`, utilizando o template do contrato efetivamente vigente.
>
> 3. Autorizo criar a ferramenta Rust em `tools/agent-telemetry/`, desde que o caminho esteja livre, autorizado e não conflite com inputs protegidos.
>
> 4. Utilize a biblioteca padrão do Rust e, quando tecnicamente justificável, crates disponíveis no cache local. Não realize downloads.
>
> 5. Registre no próprio registro da task as atualizações diferidas de `sdd/project.md`. Não modifique esse arquivo protegido.
>
> # Fontes de dados autorizadas
>
> Utilize exclusivamente:
>
> - Fixtures sintéticas de eventos e métricas.
> - Documentação técnica autorizada dos formatos de telemetria.
> - Dados produzidos pelos testes da própria ferramenta.
> - Arquivos de telemetria previamente sanitizados e explicitamente disponibilizados pelo mantenedor.
>
> Não acesse transcrições históricas, diretórios de sessões, memória de agentes, configurações contendo segredos, kit do auditor ou arquivos derivados de áreas vedadas.
>
> Não utilize outro agente, script ou ferramenta intermediária para acessar conteúdo proibido.
>
> Caso dados reais autorizados não estejam disponíveis, implemente e teste utilizando fixtures sintéticas. Registre a validação com dados reais como pendente.
>
> # Implementação
>
> Construa uma ferramenta reutilizável de telemetria, em Rust, compatível com os formatos observáveis do Codex CLI e Claude Code CLI.
>
> Registre, quando disponíveis:
>
> - Identificador da task, agente, versão, modelo, papel e rodada.
> - Início, término e duração.
> - Tokens de entrada, saída, cache e raciocínio.
> - Tokens de entrada sem cache, quando calculáveis corretamente.
> - Escrita e leitura de cache, quando reportadas separadamente.
> - Turnos externos e requisições internas.
> - Chamadas de ferramentas.
> - Compactações.
> - Pico de contexto.
> - Resultado da execução.
> - Intervenções humanas.
> - Manifestos de hashes dos inputs autorizados.
>
> Preserve a semântica original das métricas de cada fornecedor antes de normalizá-las.
>
> Não contabilize cache ou raciocínio duas vezes. Não confunda consumo acumulado com ocupação da janela de contexto.
>
> Não estime requisições internas pela quantidade de chamadas de ferramentas.
>
> Campos indisponíveis devem ser explicitamente identificados como UNAVAILABLE, nunca como zero.
>
> # Requisitos técnicos
>
> - Processamento incremental de JSONL.
> - Memória limitada e proteção contra registros excessivamente grandes.
> - Saída JSON estruturada e determinística para inputs fixos.
> - Tratamento explícito de erros.
> - Detecção de eventos duplicados e registros incompletos.
> - Prevenção de dupla contabilização.
> - Nenhuma transmissão adicional de dados.
> - Nenhuma coleta de credenciais, prompts ou conteúdo bruto desnecessário.
> - Testes unitários, de integração e regressão.
> - Testes com fixtures representativas de ambos os fornecedores.
> - Documentação compacta dos comandos, contratos e limitações.
>
> Avalie a reutilização de componentes Rust existentes e autorizados antes de duplicar implementações.
>
> # Restrições
>
> Preserve o contrato vigente, POL-11, alterações preexistentes, inputs protegidos e evidências históricas.
>
> Registre a designação excepcional do Claude como executor desta refatoração.
>
> Não altere AGENTS.md, constitution.md, workflow.md, project.md, gates ou kit do auditor.
>
> Não integre a ferramenta aos gates nesta etapa.
>
> Não acione o Codex, não faça commit e não declare aceite independente.
>
> Diferencie falhas preexistentes de regressões introduzidas.
>
> # Conclusão
>
> Implemente o candidato, execute os testes determinísticos autorizados e registre os resultados no SDD.
>
> Informe os arquivos alterados, testes executados, métricas suportadas, limitações, bloqueios e condições para iniciar a etapa 04.
>
> Não produza outra auditoria geral.
>
> Execute agora.

Referência estável do prompt da etapa (fora do checkout): `../ox_refactor/03-CLAUDE-O5-telemetria.md`, sha256 `0c553095968c8ce3366590d127cef4749bbdacccb41473a41e5a0a5e0d4b5a6d`.

### 1 - Objetivos

Implementar e testar, em `tools/agent-telemetry/`, um candidato Rust de telemetria local
que resuma execuções do Codex CLI e do Claude Code por task, papel e rodada, com semântica
nativa preservada, normalização sem dupla contagem, lacunas explícitas e manifesto de
hashes dos inputs autorizados, sem integrá-lo a gates.

### 2 - Requisitos

- Formatos: `codex exec --json`, rollout de sessão do Codex CLI, `claude -p --output-format stream-json --verbose` e transcrição JSONL do Claude Code, escolhidos por `--format` explícito (sem detecção heurística).
- Métricas pedidas, cada uma AVAILABLE com origem ou UNAVAILABLE com causa: identidade (task, agente, versão, modelo, papel, rodada), início, fim e duração, tokens nativos e normalizados (entrada, sem cache, leitura e escrita de cache, saída, raciocínio), turnos externos, requisições internas, ferramentas, compactações, pico de contexto, resultado, intervenções e manifesto de inputs.
- Cache e raciocínio nunca somados duas vezes; consumo acumulado separado do pico de prompt; requisições nunca estimadas por ferramentas.
- JSONL incremental com limite por linha e por número de registros; JSON estrito; saída determinística; erros explícitos; duplicatas e conflitos detectados.
- Nenhuma transmissão, nenhum conteúdo de mensagem, credencial ou caminho absoluto na saída.

### 3 - Restrições

- NÃO acessar `tools/auditor`, transcrições históricas, diretórios de sessões, memória de agentes, configurações com segredos ou derivados de áreas vedadas, direta ou indiretamente (POL-11 e pedido); NÃO fazer busca global.
- NÃO alterar `AGENTS.md`, `sdd/constitution.md`, `sdd/workflow.md`, `sdd/project.md`, gates (`scripts/`, `sdd/tools/`, `tools/governance/`), a entrega e o registro da VALIDADOR-PACOTE-20261214 nem os inputs protegidos da SDD-PROPORCIONAL-20261210.
- NÃO integrar o candidato a gates, NÃO acionar o Codex, NÃO fazer stage/commit/push, NÃO baixar dependências, NÃO alterar o produto (`application/`).
- NÃO declarar aceite independente; NÃO reduzir critérios para caber na implementação.
- Permissões: escrita somente em `sdd/tasks/TELEMETRIA-AGENTES-20261214.md`, `sdd/tasks/TELEMETRIA-AGENTES-20261214/` e `tools/agent-telemetry/`; Rust 1.99.1 (pinado) com biblioteca padrão; build em diretório temporário fora do checkout.

### 4 - Critérios de Aceitação

- AC-01: as fixtures `codex-exec.jsonl`, `codex-exec-cumulativo.jsonl` e `codex-rollout.jsonl` produzem os valores calculados à mão pelo contrato OpenAI (cached ⊂ input; reasoning ⊂ output; snapshot cumulativo, vale o último): turnos, ferramentas por item, compactação única, pico de prompt, janela, tempo, modelo, versão, resultado e intervenções | método: testes `codex_*` em `tools/agent-telemetry/tests/cli.rs` via `cargo test --locked --offline` | esperado: exit 0 da suíte, com `entrada_total` 25.000 (não 35.000) no arquivo cumulativo e `total` 43.600 com `raciocinio` 1.100 no rollout.
- AC-02: as fixtures `claude-stream.jsonl` e `claude-transcript.jsonl` produzem os valores calculados à mão pelo contrato Anthropic (cache fora de `input_tokens`; uso uma vez por `message.id`; `<synthetic>` excluído; pico só da cadeia principal; mensagens humanas por estrutura) | método: testes `claude_*` em `tests/cli.rs` | esperado: exit 0 da suíte, com 4 requisições, `entrada_total` 69.220, `total` 69.550 e pico 22.002 no stream; `entrada_total` 52.516, 2 turnos humanos e 1 intervenção na transcrição.
- AC-03: métrica não emitida pelo formato, campo ausente em parte dos registros e fonte vazia resultam em `UNAVAILABLE` com `causa` não vazia e sem `valor`, nunca zero | método: testes `campos_ausentes_sao_unavailable_nunca_zero`, `fonte_vazia_e_degradada_sem_zeros`, `codex_exec_representativo` e testes unitários de `model.rs` | esperado: exit 0 da suíte; fonte vazia com exit 1 e `fonte-sem-registros`.
- AC-04: réplica exata (mesmo `uuid`, item ou linha de rollout) não altera totais e é contada em `duplicados`; mesma identidade com conteúdo diferente é conflito que degrada e mantém o primeiro; `turn.completed` repetido não conta turno; snapshot cumulativo que regride torna os tokens UNAVAILABLE | método: testes `replica_exata_nao_e_contada_duas_vezes`, `codex_exec_replica_de_item_e_fechamento_repetido`, `conflito_de_identidade_degrada_e_mantem_o_primeiro`, `snapshot_nao_monotonico_torna_tokens_indisponiveis` | esperado: exit 0 da suíte; totais duplicados iguais aos do arquivo único (69.550 e 43.600).
- AC-05: JSON inválido, última linha truncada, objeto sem `type`, linha que não é objeto, carimbo inválido, inteiro inválido, linha acima de `--max-line-bytes` (descartada sem perder as seguintes) e excesso de `--max-records` são tratados explicitamente; 200 entradas pseudoaleatórias em 4 formatos não causam pânico | método: testes `json_invalido_truncado_e_sem_tipo_sao_contados`, `linha_excessiva_e_descartada_sem_perder_as_demais`, `limite_de_registros_e_erro_explicito`, `entrada_arbitraria_nao_causa_panico` e unitários de `json.rs`, `reader.rs` e `time.rs` | esperado: exit 0 da suíte, cada caso com o código de diagnóstico específico.
- AC-06: uso inválido, erro de E/S, caminho que nomeia `tools/auditor` (qualquer caixa, recusado sem acesso) e link simbólico como fonte produzem exit 2 com `"estado": "erro"` e código; o binário usa exit 0 (ok), 1 (degradado) e 2 (erro) e não escreve em stderr | método: testes `erros_de_uso_e_es_saem_com_2`, `caminho_do_kit_do_auditor_e_recusado_sem_acesso`, `link_simbolico_como_fonte_e_recusado`, `binario_usa_os_codigos_de_saida_documentados` | esperado: exit 0 da suíte; o caso do kit com diretório em modo 000 retorna `entrada-vedada`, não `entrada-ilegivel`.
- AC-07: a mesma fonte lida de outro caminho produz bytes idênticos; o arquivo original fica byte a byte inalterado; a saída não contém o marcador de conteúdo `SEGREDO-NAO-COPIAR` presente em prompts, comandos e `cwd` das fixtures, nem caminhos absolutos | método: testes `saida_nao_copia_conteudo_nem_caminho`, `saida_deterministica_independe_do_local_e_preserva_original` e `cmp` de duas execuções do binário sobre os exemplos | esperado: exit 0 da suíte e `cmp` sem diferença.
- AC-08: o manifesto de inputs registra sha256 iguais aos do `sha256sum` e recusa por decisão lexical `tools/auditor` (diretório em modo 000, sem erro de E/S) e `.claude`, além de apontar ausente, duplicado, link, caminho inválido e não regular, com `digest` determinístico | método: teste `manifesto_de_inputs_com_vetos_lexicais` e unitários de `inputs.rs` | esperado: exit 0 da suíte; 2 entradas válidas, 6 tipos de problema e caminhos vedados não reproduzidos.
- AC-09: a agregação soma métricas AVAILABLE em todas as rodadas, marca PARTIAL quando parte das rodadas não as observa e UNAVAILABLE quando nenhuma; exclui réplica exata; degrada quando a mesma task/papel/rodada/agente tem fontes diferentes; independe da ordem dos argumentos; resumo inválido sai com 2 | método: testes `agregacao_*` em `tests/cli.rs` | esperado: exit 0 da suíte, com `total` 69.100 em 2 rodadas e `raciocinio` PARTIAL com 1.100 conhecido.
- AC-10: nenhuma métrica normalizada de custo; `result/total_cost_usd` do Claude é preservado só como lexema nativo cuja origem declara estimativa por tarifa de API, não cota de assinatura nem fatura; o README documenta a distinção | método: teste `claude_stream_deduplica_message_id_e_separa_cache` e inspeção de `tools/agent-telemetry/README.md` (seção Contrato da saída) | esperado: lexema `0.1234` preservado e a regra presente no README.
- AC-11: qualidade Rust: `cargo fmt --check`, `cargo clippy --all-targets --all-features --locked --offline` com `clippy.toml` e os flags do perfil `quick` (`-W clippy::all -W clippy::pedantic -W clippy::nursery -W clippy::cargo -D warnings`) e `cargo test --locked --offline` com exit 0; `#![forbid(unsafe_code)]`; `Cargo.lock` com um único pacote; nenhum uso de `std::net` ou processo em `src/` | método: comandos em `tools/agent-telemetry/` com toolchain 1.99.1 e build fora do checkout; inspeção por `grep` de `src/` | esperado: exit 0 nos três, `Cargo.lock` sem dependências e `grep` sem ocorrência.
- AC-12: o oráculo falha diante de defeitos representativos: mutantes que (a) retiram a deduplicação por `message.id`, (b) somam snapshots cumulativos, (c) trocam ausência por zero, (d) retiram o veto de `tools/auditor` e (e) somam o raciocínio ao total, aplicados numa cópia descartável fora do checkout, fazem a suíte falhar; o original passa | método: mutação registrada na seção 7 | esperado: exit ≠ 0 em cada mutante e exit 0 no original.
- AC-13: escopo preservado: os sha256 dos 79 arquivos listados em `sdd/tasks/TELEMETRIA-AGENTES-20261214/baseline/protected.list` (26 inputs protegidos, entrega, registro e evidências da VALIDADOR-PACOTE-20261214) são idênticos antes e depois; as mudanças desta task no status Git (pathspecs positivos) ficam restritas a `tools/agent-telemetry/` e a `sdd/tasks/TELEMETRIA-AGENTES-20261214*` | método: `sha256sum -c` e diff dos status antes/depois | esperado: 79 `OK` e diff restrito a esses caminhos.
- AC-14: falhas da baseline registradas separadamente: `validate.py --structure-only`, `run-tests.py --group fast --only governance --only sdd` e `unittest discover -s scripts/tests`, executados antes e depois, não apresentam falha nova atribuível a esta task | método: comparação dos conjuntos de falhas em `sdd/tasks/TELEMETRIA-AGENTES-20261214/baseline/` e `.../final/` | esperado: falhas posteriores ⊆ falhas da baseline.

### 5 - Entrega

- Arquivos/saídas: `tools/agent-telemetry/` (Cargo.toml, Cargo.lock, rust-toolchain.toml, README.md, src/, tests/); este registro; `sdd/tasks/TELEMETRIA-AGENTES-20261214/` (baseline, execução, exemplos, mutação, final).
- Regra de conclusão: a task está concluída quando AC-01…AC-14 estiverem APPROVED
  ou NOT APPLICABLE e a seção 9 estiver preenchida.

## 2. Esclarecimentos

| Q | Pergunta | Resposta do usuário | AC/etapa afetados |
|---|---|---|---|
| Q-1 | A etapa 03 pode começar com a etapa 02 incompleta e UNVERIFIED? | "Autorizo iniciar a etapa 03 antes do aceite independente da etapa 02, pois não existe dependência técnica direta entre suas implementações." | etapa 0 |
| Q-2 | Onde criar a ferramenta e com quais dependências? | "Autorizo criar a ferramenta Rust em `tools/agent-telemetry/` […]" e "Utilize a biblioteca padrão do Rust e, quando tecnicamente justificável, crates disponíveis no cache local. Não realize downloads." | D-05, D-11, AC-11 |
| Q-3 | Que dados podem ser usados sem dados reais? | "Caso dados reais autorizados não estejam disponíveis, implemente e teste utilizando fixtures sintéticas. Registre a validação com dados reais como pendente." | AC-01, AC-02, etapa 9 |

Designação excepcional (registro pedido nas restrições): nesta task o Claude Code
(CLI 2.1.345, modelo `claude-opus-5-5`) exerce, por designação do mantenedor restrita a esta
refatoração, os papéis de raiz, orquestrador, planejador e implementador que o contrato
vigente atribui a perfis Codex (`.codex/agents/ec_*.toml`). Desvio: os perfis Codex não são
carregados; o mesmo contexto analisa, planeja e implementa. Limites: os testes desta
execução não são observação independente; o verificador continua sendo o Codex em contexto
novo (etapa 8), não acionado nesta onda; a designação não altera papéis permanentes, a
POL-11 nem a designação do auditor.

Contrato vigente: `sdd/project.md` registra **Ativação: pendente**; pela GOV-11 vigoram as
pré-imagens de `sdd/tasks/SDD-PROPORCIONAL-20261210/preimages/`, inclusive o template usado
neste registro (`sddtask.py new … --template` da pré-imagem).

Suposições:

- SUPOSIÇÃO: no `codex exec --json`, `turn.completed.usage` é o snapshot cumulativo da thread (`total_token_usage` do codex-rs), não delta por turno. Com um turno por arquivo as duas leituras coincidem; com vários, vale o último e a regressão invalida os tokens. Confirmação pendente com dados reais.
- SUPOSIÇÃO: os campos dos quatro formatos seguem o formato público conhecido pelo executor (codex-rs e Claude Code); só as flags do Claude foram conferidas localmente (`claude --help`, 2.1.345). Nenhuma documentação local dos formatos existe em `docs/`, `sdd/` ou `.codex/skills/`.
- SUPOSIÇÃO: o pico de contexto é o maior prompt (entrada com cache) de uma requisição; a ocupação após a resposta e a capacidade da janela do Claude não são observáveis nos formatos.

## 3. Especificação

Motivação: a linha de base da REDESIGN-CANVAS-20261212 registrou entrada acumulada, cache,
saída e raciocínio por rodada, mas pico, requisições internas, duração efetiva e manifestos
de inputs por rodada não eram observáveis, e cache somado à entrada distorce o consumo. Um
resumo local, reprodutível e com lacunas explícitas sustenta as medições futuras (O-1, A/B)
sem confundir consumo, ocupação de janela, custo e progresso.

Atores: mantenedor ou controlador (captura o JSONL e executa o resumo), candidato (resume e
agrega), consumidores futuros (A/B e invalidação por AC), após adoção autorizada.

- REQ-01: adaptadores Codex (exec e rollout) com semântica OpenAI preservada e snapshot cumulativo.
- REQ-02: adaptador Claude Code (stream-json e transcrição) com semântica Anthropic e uso por requisição.
- REQ-03: lacunas explícitas: UNAVAILABLE com causa, nunca zero.
- REQ-04: idempotência: duplicatas neutralizadas, conflitos expostos, sem dupla contagem.
- REQ-05: leitura incremental robusta com memória limitada.
- REQ-06: erros explícitos e veto lexical do kit do auditor.
- REQ-07: saída determinística, sem conteúdo nem caminhos, com a fonte preservada.
- REQ-08: manifesto de hashes dos inputs autorizados.
- REQ-09: agregação entre rodadas sem dupla contagem e com parcialidade explícita.
- REQ-10: cota de assinatura distinta de tarifa de API.
- REQ-11: qualidade Rust e oráculo desafiado.
- REQ-12: escopo preservado e baseline separada.
- AC-01 → REQ-01
- AC-02 → REQ-02
- AC-03 → REQ-03
- AC-04 → REQ-04
- AC-05 → REQ-05
- AC-06 → REQ-06
- AC-07 → REQ-07
- AC-08 → REQ-08
- AC-09 → REQ-09
- AC-10 → REQ-10
- AC-11 → REQ-11
- AC-12 → REQ-11
- AC-13 → REQ-12
- AC-14 → REQ-12

Cenários rejeitados: soma de `turn.completed` cumulativos → último snapshot; uso repetido do
mesmo `message.id` → contado uma vez; raciocínio somado à saída → subconjunto, fora do total;
campo ausente → UNAVAILABLE; requisições estimadas por ferramentas → UNAVAILABLE no Codex;
caminho `tools/auditor` → `entrada-vedada` sem E/S; linha gigante → descartada e contada;
custo em USD do Claude → só nativo, rotulado; argumentos inválidos → exit 2.

## 4. Plano

| Decisão | REQ | Escolha | Alternativa descartada e motivo |
|---|---|---|---|
| D-01 | REQ-01 | Adaptadores `codex-exec` e `codex-rollout`: uso como snapshot cumulativo (vale o último, regressão invalida); `cached ⊂ input`, `reasoning ⊂ output`; turnos por `turn.started`/sequência; ferramentas por `item.id`/`call_id`; compactação = máx(`compacted`, `context_compacted`); requisições UNAVAILABLE | Somar `turn.completed`: duplicaria consumo se o valor é cumulativo; contar `token_count` como requisição: inferência sem identidade |
| D-02 | REQ-02 | Adaptador Claude único com modo stream/transcrição: uso por `message.id` (fallback `requestId`), entrada e cache iguais entre linhas e maior saída; `<synthetic>` fora; pico da cadeia principal; humanas por estrutura (`isMeta`, `tool_result`, `isCompactSummary`, cadeia lateral) | Somar linha a linha: conta a mesma resposta várias vezes; classificar humanas por texto: exigiria ler conteúdo |
| D-03 | REQ-03 | `Metric<T>` = AVAILABLE {valor, origem} ou UNAVAILABLE {causa}; `Sum` indisponível se algum contribuinte não trouxe o campo; contagens de fonte vazia indisponíveis | `Option` com zero por omissão: confunde ausência com medição |
| D-04 | REQ-04 | Identidade por `uuid`, item de evento ou bytes da linha de rollout com SHA-256 do registro: réplica idêntica ignorada e contada; conteúdo diferente = conflito, mantém o primeiro e degrada | Sobrescrever pelo último: reescreveria medição silenciosamente |
| D-05 | REQ-05 | Leitor JSONL próprio sobre `BufRead::fill_buf` com teto por linha (descarta sem acumular) e SHA-256 da fonte em passada única; parser JSON estrito próprio (RFC 8259, profundidade 128, chave duplicada rejeitada, número como lexema); limite de registros | Crate `serde_json` do cache local: tecnicamente viável offline, mas acrescenta 4–5 pacotes à ferramenta de governança e exige revisão de licença/aviso; `read_line`: aloca a linha inteira antes de limitar |
| D-06 | REQ-06 | CLI com `--format` explícito, exit 0/1/2, JSON de erro, veto lexical de `tools/auditor` antes de E/S e recusa de link simbólico como fonte | Detecção automática do formato: adivinharia semântica |
| D-07 | REQ-07 | Escritor JSON com ordem fixa; rótulos externos só do alfabeto seguro (≤128); nenhum texto de mensagem, caminho de entrada ou horário de execução na saída; testes com fixtures sintéticas que carregam um marcador de conteúdo | Copiar campos brutos: vazaria prompts e caminhos |
| D-08 | REQ-08 | `--inputs`/`--root`: caminhos relativos normalizados, veto lexical (POL-11, áreas privadas, segredos) antes de E/S, resolução componente a componente sem links, SHA-256 em blocos e `digest` canônico; SHA-256 reusado por cópia byte a byte de `tools/verifier-package/src/sha256.rs` | Dependência de caminho do candidato A-4: o módulo é privado e expô-lo alteraria a entrega UNVERIFIED da VALIDADOR-PACOTE-20261214 |
| D-09 | REQ-09 | `aggregate` sobre resumos `ox-agent-telemetry/1`: soma, PARTIAL ou UNAVAILABLE por métrica; máximo para pico; réplica exata excluída; mesma identidade com outra fonte degrada; ordem canônica | Somar tratando ausente como zero: subestimaria sem aviso |
| D-10 | REQ-10 | Sem cálculo de custo; `result/total_cost_usd` só como lexema nativo rotulado; README explicita a distinção | Normalizar custo: confundiria tarifa de API com cota de assinatura |
| D-11 | REQ-11 | Pacote Cargo isolado (`[workspace]` próprio), edition 2024, toolchain 1.99.1, `forbid(unsafe_code)`, lints do perfil `quick`, build fora do checkout; mutação manual em cópia descartável | Crate em `application/`: produto com base não commitada de outra task |
| D-12 | REQ-12 | Baseline dos checks pertinentes e sha256 de 79 arquivos protegidos antes de qualquer escrita, repetidos no fim; status Git só com pathspecs positivos | Perfil rápido inteiro: inclui testes do produto sem relação com a task |

Skills lidas:

| SKILL.md | Motivo | Contribuição |
|---|---|---|
| `.codex/skills/prompt/SKILL.md` | etapas 1–2 | ACs com condição, método e esperado; suposições rotuladas; regra de conclusão |
| `.codex/skills/agent-usage-accounting/SKILL.md` | etapas 4 e 7 (uso, cache e idempotência entre sessões) | categorias sem dupla contagem; snapshot cumulativo × delta; idempotência por identidade com conflito exposto; ausente ≠ zero; custo só com tarifa versionada; ocupação de contexto separada de consumo |
| `.codex/skills/rust/SKILL.md` | etapas 4 e 7 | biblioteca padrão antes de dependência; `forbid(unsafe_code)`; edition/toolchain do projeto; erros sem pânico |
| `.codex/skills/software-testing/SKILL.md` | etapas 5 e 7 | oráculos independentes (valores calculados à mão, `date -u`, `sha256sum`), partições normais/limite/falha, fixtures isoladas com limpeza, mutação deliberada |

ADR: NOT APPLICABLE — sem escolha de runtime, banco, IPC, parser de produto, licença ou sandbox (RQ-03); ferramenta local candidata, não adotada nem integrada

## 5. Itens de trabalho

| Item | D | Arquivos (dono) | Depende de | Teste | Pronto quando | Skill |
|---|---|---|---|---|---|---|
| T-01 | D-05 | `tools/agent-telemetry/src/json.rs`, `tools/agent-telemetry/src/reader.rs`, `tools/agent-telemetry/src/time.rs` (raiz) | — | AC-05 | parser, leitor e carimbos passam | `rust` |
| T-02 | D-03 | `tools/agent-telemetry/src/model.rs` (raiz) | T-01 | AC-03 | métricas e somas passam | `agent-usage-accounting` |
| T-03 | D-01 | `tools/agent-telemetry/src/codex.rs` (raiz) | T-02, T-05 | AC-01 | testes Codex passam | `agent-usage-accounting` |
| T-04 | D-02 | `tools/agent-telemetry/src/claude.rs` (raiz) | T-02, T-05 | AC-02 | testes Claude passam | `agent-usage-accounting` |
| T-05 | D-04 | `tools/agent-telemetry/src/adapter.rs` (raiz) | T-02 | AC-04 | testes de duplicata e conflito passam | `agent-usage-accounting` |
| T-06 | D-06 | `tools/agent-telemetry/src/lib.rs`, `tools/agent-telemetry/src/main.rs` (raiz) | T-03, T-04, T-08, T-09 | AC-06 | testes de erro, veto e binário passam | `rust` |
| T-07 | D-07 | `tools/agent-telemetry/tests/cli.rs`, `tools/agent-telemetry/tests/fixtures/` (raiz) | T-06 | AC-07 | determinismo, preservação e privacidade passam | `software-testing` |
| T-08 | D-08 | `tools/agent-telemetry/src/inputs.rs`, `tools/agent-telemetry/src/sha256.rs` (raiz) | T-01 | AC-08 | teste do manifesto passa | `rust` |
| T-09 | D-09 | `tools/agent-telemetry/src/aggregate.rs` (raiz) | T-02 | AC-09 | testes de agregação passam | `agent-usage-accounting` |
| T-10 | D-10 | `tools/agent-telemetry/README.md` (raiz) | T-06 | AC-10 | regra de custo no README e teste passam | `agent-usage-accounting` |
| T-11 | D-11 | `tools/agent-telemetry/Cargo.toml`, `tools/agent-telemetry/Cargo.lock`, `tools/agent-telemetry/rust-toolchain.toml` (raiz) | T-01…T-10 | AC-11, AC-12 | fmt, clippy e test com exit 0; mutantes falham | `software-testing` |
| T-12 | D-12 | `sdd/tasks/TELEMETRIA-AGENTES-20261214/` (raiz) | T-11 | AC-13, AC-14 | evidências antes/depois gravadas e comparadas | `nenhuma: coleta de evidência por comandos, sem método técnico novo` |

## 6. Coerência

Matriz (`validate.py --matrix`): exit 0

Conflitos com POL/GOV/RQ:

- Agentes (contrato vigente): raiz, orquestrador, planejador e implementador exercidos pelo Claude por designação excepcional do mantenedor (seção 2), sem perfis Codex; desvio registrado, sem mudança de política e sem ADR.
- Etapa 3 e GOV-10 (spec viva): criar ou atualizar `sdd/specs/` está fora das autorizações desta task → bloqueado, sem contorno; pendência na seção 9.
- `sdd/project.md` (etapas 7 e 9): input protegido e vedado pelo pedido → atualização diferida (seção 9).
- POL-11 e fontes vedadas: a execução não enumerou nem leu o conteúdo de `tools/auditor`; a listagem de `tools/` (verificação de caminho livre) exibiu só o nome do diretório. Status Git só com pathspecs positivos. Os testes criam `tools/auditor` e `tools/AUDITOR` sintéticos apenas no diretório temporário do sistema, fora do checkout. Incidente registrado na seção 7: uma tentativa de leitura de arquivo de memória do agente foi bloqueada pelo controle do ambiente antes de qualquer leitura.
- Auditoria independente: o auditor designado (Claude) coincide com o executor desta task → conflito de independência; a designação formal cabe ao mantenedor por ADR (POL-11); não resolvido aqui.
- Moratória ([ADR](../decisions/sdd-proporcional.md), item 7): não iniciada; o candidato não altera gates, runner nem catálogo.

## 7. Execução

Ambiente: Claude Code 2.1.345 (`claude-opus-5-5`); `rustc 1.99.1`, `cargo 1.99.1` ([toolchain](TELEMETRIA-AGENTES-20261214/execucao/toolchain.txt)); build em diretório temporário fora do checkout, `--offline --locked`, sem download; `Cargo.lock` com um único pacote. Codex CLI 0.172.0 identificado pelo `package.json` instalado, sem execução.

| Item | Arquivos alterados | Teste executado | Exit | Observação |
|---|---|---|---|---|
| T-01 | `tools/agent-telemetry/src/json.rs`, `tools/agent-telemetry/src/reader.rs`, `tools/agent-telemetry/src/time.rs` | unitários `json::tests::*` (7), `reader::tests::*` (4), `time::tests::*` (3); integração `json_invalido_*`, `linha_excessiva_*`, `limite_*`, `entrada_arbitraria_*` | 0 | leitor testado com buffer de 1 a 4096 bytes; épocas conferidas com `date -u` (GNU coreutils) |
| T-02 | `tools/agent-telemetry/src/model.rs` | unitários `model::tests::*` (5); `campos_ausentes_*`, `fonte_vazia_*` | 0 | soma com ausente ou overflow → UNAVAILABLE |
| T-03 | `tools/agent-telemetry/src/codex.rs` | `codex_exec_representativo`, `codex_exec_snapshots_cumulativos_nao_sao_somados`, `codex_rollout_representativo`, `snapshot_nao_monotonico_*` | 0 | — |
| T-04 | `tools/agent-telemetry/src/claude.rs` | `claude_stream_deduplica_message_id_e_separa_cache`, `claude_transcript_representativo`, `conflito_*` | 0 | chaves nativas com o caminho do fornecedor separado por `/` |
| T-05 | `tools/agent-telemetry/src/adapter.rs` | `replica_exata_nao_e_contada_duas_vezes`, `codex_exec_replica_de_item_e_fechamento_repetido`, `conflito_de_identidade_degrada_e_mantem_o_primeiro` | 0 | — |
| T-06 | `tools/agent-telemetry/src/lib.rs`, `tools/agent-telemetry/src/main.rs` | `erros_de_uso_e_es_saem_com_2` (16 casos), `caminho_do_kit_do_auditor_e_recusado_sem_acesso`, `link_simbolico_*`, `binario_*`, `declarados_*`, `tempo_invertido_degrada` | 0 | kit sintético em modo 000: `entrada-vedada`, nenhum erro de E/S |
| T-07 | `tools/agent-telemetry/tests/cli.rs`, `tools/agent-telemetry/tests/fixtures/` | `saida_nao_copia_conteudo_nem_caminho`, `saida_deterministica_independe_do_local_e_preserva_original`; `cmp` de duas execuções do binário sobre os [exemplos](TELEMETRIA-AGENTES-20261214/execucao/exemplos/) | 0 | fixtures geradas por [gerador](TELEMETRIA-AGENTES-20261214/execucao/gerador-fixtures.py.txt) (Python, só dados sintéticos); marcador ausente das 6 saídas de exemplo |
| T-08 | `tools/agent-telemetry/src/inputs.rs`, `tools/agent-telemetry/src/sha256.rs` | `manifesto_de_inputs_com_vetos_lexicais`; unitários `inputs::tests::*` (3) e `sha256::tests::*` (4, FIPS 180-4) | 0 | hashes esperados de `sha256sum`; [reuso](TELEMETRIA-AGENTES-20261214/execucao/reuso-sha256.txt) byte a byte |
| T-09 | `tools/agent-telemetry/src/aggregate.rs` | `agregacao_soma_parcial_e_sem_dupla_contagem`, `agregacao_detecta_mesma_rodada_com_fontes_diferentes`, `agregacao_rejeita_resumo_invalido` | 0 | [agregado de exemplo](TELEMETRIA-AGENTES-20261214/execucao/exemplos/agregado.json): entrada 211.736 e total 217.836 em 5 rodadas, conferidos à mão |
| T-10 | `tools/agent-telemetry/README.md` | `claude_stream_*` (lexema `0.1234`); inspeção do README | 0 | — |
| T-11 | `tools/agent-telemetry/Cargo.toml`, `tools/agent-telemetry/Cargo.lock`, `tools/agent-telemetry/rust-toolchain.toml` | [fmt](TELEMETRIA-AGENTES-20261214/execucao/rust-fmt.log), [clippy](TELEMETRIA-AGENTES-20261214/execucao/rust-clippy.log) com flags do perfil `quick` e `clippy.toml`, [test](TELEMETRIA-AGENTES-20261214/execucao/rust-test.log) (26 unitários e 27 de integração); [mutação](TELEMETRIA-AGENTES-20261214/execucao/mutacao/resultado.txt) | 0 | mutantes (a)–(e): exit 101 cada, falhando exatamente nos testes do defeito; original exit 0; `grep` de `std::net`, `Command::new` e `unsafe` em `src/` sem ocorrência |
| T-12 | `sdd/tasks/TELEMETRIA-AGENTES-20261214/` | baseline antes de qualquer escrita e repetição final; `LC_ALL=C sha256sum -c` dos 79 arquivos protegidos; diff do status Git com os [pathspecs positivos](TELEMETRIA-AGENTES-20261214/baseline/pathspecs.txt) | 0 | 79/79 inalterados ([conferência](TELEMETRIA-AGENTES-20261214/final/protected-after.check)); [diff](TELEMETRIA-AGENTES-20261214/final/status.diff) sem linha removida ou alterada e 53 adições, todas em `tools/agent-telemetry/` ou `sdd/tasks/TELEMETRIA-AGENTES-20261214*` (status capturado antes dos logs finais) |

Identidade da entrega: [entrega.sha256](TELEMETRIA-AGENTES-20261214/execucao/entrega.sha256) (22 arquivos de `tools/agent-telemetry/`).

Métricas por formato (A = AVAILABLE quando a fonte registra; U = UNAVAILABLE com causa; D = declarável):

| Métrica | `codex-exec` | `codex-rollout` | `claude-stream` | `claude-transcript` |
|---|---|---|---|---|
| task, papel, rodada | D | D | D | D |
| versão, modelo | D | A | A | A |
| sessão | A | A | A | A |
| início, fim, duração | D | A | D (+ duração do fornecedor A) | A |
| entrada, cache leitura, sem cache, saída | A | A | A | A |
| cache escrita | U | U | A | A |
| raciocínio | A se `reasoning_output_tokens` | A | U | U |
| turnos externos | A | A | A (`result`) | A (humanas) |
| requisições internas | U | U | A | A |
| ferramentas | A | A | A | A |
| compactações | U | A | A | A |
| pico de prompt; janela | U; U | A; A | A; U | A; U |
| resultado | A | A se registrado | A | U |
| intervenções | D | A | D | A |
| manifesto de inputs | `--inputs` | `--inputs` | `--inputs` | `--inputs` |

Falhas e tentativas abandonadas:

- Incidente de acesso: ao buscar a orientação local sobre diretórios de build, um comando incluiu a leitura de um arquivo de memória do agente (fora do checkout, vedado pelo pedido); o controle do ambiente bloqueou o comando inteiro antes de qualquer leitura, nenhum conteúdo foi obtido e a operação não foi repetida nem contornada. A orientação já constava do índice carregado na sessão (build fora do checkout).
- Reuso avaliado: `serde_json` 1.0.154 e dependências estão no cache local, mas não foram usados (D-05); o SHA-256 da etapa 02 foi copiado byte a byte porque é módulo privado de entrega UNVERIFIED (D-08).
- Clippy estrito: 17 apontamentos iniciais (funções longas, `const fn`, `Option<Option<_>>`, comparação de extensão, variante grande, `must_use`) → corrigidos por refatoração, sem `allow` novo; o único `allow` é o herdado em `sha256.rs`.
- Primeira suíte de integração: 1 falha porque chaves nativas continham `.` e sufixo descritivo → chaves passaram ao caminho do fornecedor com `/` e a semântica ficou só em `origem`.
- Teste do manifesto: asserção tautológica escrita antes da primeira execução → substituída por hashes de `sha256sum`.
- Primeiro agregado de exemplo saiu com exit 1 (as cinco fontes tinham a mesma task/papel/rodada) → comportamento correto; exemplos regenerados com rodadas 1–5.

Baseline e falhas (checks pertinentes, mesmos comandos antes e depois):

| Check | Baseline ([antes](TELEMETRIA-AGENTES-20261214/baseline/)) | Final ([depois](TELEMETRIA-AGENTES-20261214/final/)) | Introduzida por esta task |
|---|---|---|---|
| `validate.py --root . --structure-only` | exit 0 | exit 0 | nenhuma |
| `run-tests.py --group fast --only governance --only sdd` | exit 1: `test_real_task_record_passes` em MIGRACAO-AUDITOR-20260822, REDESIGN-DESKTOP-20261212 e SDD-PROPORCIONAL-20261210 (preexistentes, as mesmas da etapa 02), 208 testes | exit 1: as mesmas 3 falhas, 208 testes | nenhuma; o novo registro passa em `test_real_task_record_passes` |
| `unittest discover -s scripts/tests` | exit 1: `test_manifest_hashes_match_current_rust_bytes` (preexistente), 180 testes | exit 1: a mesma falha, 180 testes | nenhuma |

## 8. Validação

| Input | Caminho ou saída | Papel | SHA-256 |
|---|---|---|---|
| I-01 | `tools/agent-telemetry/src/lib.rs` | material | `ea856ad7bf93eea6a486b0c069779d9474c152d459313884b5f1414ad8035fec` |
| I-02 | `tools/agent-telemetry/src/main.rs` | material | `bfe5889c6af4499d8708363df57bc03d6b94f020b38bb9973396dee463067c33` |
| I-03 | `tools/agent-telemetry/src/json.rs` | material | `01036bdb3163d80af0b9aefc378e68ba74571946a305abd5174be3b5471e8279` |
| I-04 | `tools/agent-telemetry/src/reader.rs` | material | `59cdced9f58989c35241e62453c7e0599d9669fceb051fc64f345be45f1ffb54` |
| I-05 | `tools/agent-telemetry/src/time.rs` | material | `ba2c03db6588e4009fd59aed370597cd9755006c9fc30f4ed27f340ff45ed3c2` |
| I-06 | `tools/agent-telemetry/src/model.rs` | material | `0085f9867af4096f9793c01ccfd528344aaeb2b7d081bd7326584f51d4a15fbd` |
| I-07 | `tools/agent-telemetry/src/adapter.rs` | material | `9bb0e8858f20f4e6dac217a2709c1932b5feeccf9627a316578b4d8b0149aadf` |
| I-08 | `tools/agent-telemetry/src/codex.rs` | material | `0c73b59bffacaacdca836601ef1eba52fd9122b72587dd073fff872436e9dd57` |
| I-09 | `tools/agent-telemetry/src/claude.rs` | material | `609da63de798a566b916ba16ce0a140dce98b1ad26b8d2c2a61bf5f689a55f19` |
| I-10 | `tools/agent-telemetry/src/inputs.rs` | material | `f7a5d044d30aed7f7624519ce91155fb590152eebd52c73d9416d0981a194852` |
| I-11 | `tools/agent-telemetry/src/aggregate.rs` | material | `1a3aff9e3832dc6c9cc647bef7cb175db34c89a2dbe6238a4b69dc8810549d27` |
| I-12 | `tools/agent-telemetry/src/sha256.rs` | material | `7b5b16727997062bf5352001817f220736ff7bfb035cbc061ac3e2e23371b8aa` |
| I-13 | `tools/agent-telemetry/Cargo.toml` | material | `9f60d3237988d691098424b527fcc2529cd4a84695fac986d57791c97accaa26` |
| I-14 | `tools/agent-telemetry/Cargo.lock` | material | `c318e3f3abcdf2f5f8819550dd98971552a2cdbf8d338acd77a67cbe388c7278` |
| I-15 | `tools/agent-telemetry/rust-toolchain.toml` | material | `d13306be0ecda81ce779baa290ffb417380d525928477f16200884b5169cca33` |
| I-16 | `tools/agent-telemetry/README.md` | material | `f383f4a47d57614f2da6153a07fd4dc5478cc2d8c6346e81ace23b37a7bf56d5` |
| I-17 | `tools/agent-telemetry/tests/cli.rs` | oráculo | `40a0327cebaf0e77662e6e50b8b49d9c81fb4a44dfa59bb86697501336a6ece2` |
| I-18 | `tools/agent-telemetry/tests/fixtures/codex-exec.jsonl` | configuração | `c3f5a4629489130dfcf6fd6d9888fc2db940e32d6e8a206e97efa49997a5a3bf` |
| I-19 | `tools/agent-telemetry/tests/fixtures/codex-exec-cumulativo.jsonl` | configuração | `0b46fc30f8c677c30f9f72d9e2e500c427e71df6a16160663769e66b4be87d93` |
| I-20 | `tools/agent-telemetry/tests/fixtures/codex-rollout.jsonl` | configuração | `7b9046eb13d82c0b9b8184995ffabb3fbe7589b3c75c0c2f07588f6de7de27fb` |
| I-21 | `tools/agent-telemetry/tests/fixtures/claude-stream.jsonl` | configuração | `8fab1411f4ba62815105dcd7eed89af9b394c4bd2b335ff712bfb214908fc23c` |
| I-22 | `tools/agent-telemetry/tests/fixtures/claude-transcript.jsonl` | configuração | `354a423e43023a4e47c62dbfa56970b018c157ac21f3e12d640eff1edc6290cf` |
| I-23 | `scripts/config/native/clippy/clippy.toml` | configuração | `bee6c2730af741461e72c3b0cf0d81633ddea963736da3739edcd87fca499e5a` |
| I-24 | `tools/verifier-package/src/sha256.rs` | oráculo | `7b5b16727997062bf5352001817f220736ff7bfb035cbc061ac3e2e23371b8aa` |
| I-25 | `sdd/tasks/TELEMETRIA-AGENTES-20261214/baseline/protected-before.sha256` | oráculo | `a2d19d989907e637186159e676c12fa2e721a2c5817908ebc2c17972fe0afdbf` |
| I-26 | `sdd/tasks/TELEMETRIA-AGENTES-20261214/baseline/governance-tests.out` | oráculo | `272435fc7c2c29002d6b4b224c59f6cba916aa6aa5f3e12c36695a5a8d0ab010` |
| I-27 | `sdd/tasks/TELEMETRIA-AGENTES-20261214/baseline/scripts-tests.out` | oráculo | `e361d5b1d68478cf0a284308c5f6de3c1b896c4da12f7f74f3fec0ce264ad1c0` |
| I-28 | `sdd/tasks/TELEMETRIA-AGENTES-20261214/final/governance-tests.out` | material | `ed38feb75441c0502144839b61e4b1afe4775a56a86ab16aaab92f1c4fecdba9` |
| I-29 | `sdd/tasks/TELEMETRIA-AGENTES-20261214/final/scripts-tests.out` | material | `07f0ff37a8fc8640018fe052753d088494b27ee016875b8e12ed51248d100845` |
| I-30 | `sdd/tasks/TELEMETRIA-AGENTES-20261214/final/status.diff` | material | `9c9a99435c90342979d624eae3899c91c6f5abacf88debdf4a060923a1940f06` |

| AC | Critério (SHA-256) | Método executado | Inputs | Resultado observado | Estado |
|---|---|---|---|---|---|
| AC-01 | `31680e87e104e3828039926c619c89b01e1f2bf4f3381327f5d96deb1bb83699` | nenhum — observação independente ausente | I-08, I-17, I-18, I-19, I-20 | não observado nesta onda | UNVERIFIED |
| AC-02 | `c0dedecf0c295e8b1acb78a16ded2d518ecf58f020a5f02ade51ffe89406057d` | nenhum — observação independente ausente | I-09, I-17, I-21, I-22 | não observado nesta onda | UNVERIFIED |
| AC-03 | `4fd6a39024976a0e939be0187de18fcc8318cc780aa29ae44b8c91e6d36516c9` | nenhum — observação independente ausente | I-06, I-08, I-09, I-17 | não observado nesta onda | UNVERIFIED |
| AC-04 | `4b80e8eb18b2b94d560e9ec77f981f65afdcffabcdda6e222729f86a6d2f7055` | nenhum — observação independente ausente | I-07, I-08, I-09, I-17 | não observado nesta onda | UNVERIFIED |
| AC-05 | `fca90f955412c063bc1e5e495e39e40f1a36143bab5c80897f0f5608215cc1a6` | nenhum — observação independente ausente | I-03, I-04, I-05, I-01, I-17 | não observado nesta onda | UNVERIFIED |
| AC-06 | `5fa95d921d22708ced06e901e6f403a71edb0a6bab2c71f1b1973867dd7c0fb2` | nenhum — observação independente ausente | I-01, I-02, I-10, I-17 | não observado nesta onda | UNVERIFIED |
| AC-07 | `f9f6a74ca9972e993ac56ef321fe465afff2197baab4bcb21266d67dcd75f563` | nenhum — observação independente ausente | I-01, I-03, I-17, I-18, I-19, I-20, I-21, I-22 | não observado nesta onda | UNVERIFIED |
| AC-08 | `7db81d43c0076bd62f0e04a7a185829b60647473999b7389734be986ab2b50b2` | nenhum — observação independente ausente | I-10, I-12, I-17, I-24 | não observado nesta onda | UNVERIFIED |
| AC-09 | `2f295ef1345aecebd8186e5befaa8c338bf4ba0b56edfc63d512af5ac9720ac5` | nenhum — observação independente ausente | I-11, I-17 | não observado nesta onda | UNVERIFIED |
| AC-10 | `2d12466b25185d30fe02e80acaedaa8d0542835f9e0c4232547b2bb301c73997` | nenhum — observação independente ausente | I-09, I-16, I-17, I-21 | não observado nesta onda | UNVERIFIED |
| AC-11 | `0d1ab4017fcfa076cc8707c02a467e24ace36fd6671e4b5533d64c8e75ab88e5` | nenhum — observação independente ausente | I-01, I-02, I-03, I-04, I-05, I-06, I-07, I-08, I-09, I-10, I-11, I-12, I-13, I-14, I-15, I-16, I-17, I-23 | não observado nesta onda | UNVERIFIED |
| AC-12 | `fd2500569f9ec7fd7376412d8215ebbf66ee93090fa72fbf843d95cdb0272a3a` | nenhum — observação independente ausente | I-07, I-08, I-09, I-01, I-17 | não observado nesta onda | UNVERIFIED |
| AC-13 | `3b23472098b0bbe63d709946a8cb4a3225299320579980b07ae598ffb14381e2` | nenhum — observação independente ausente | I-25, I-30 | não observado nesta onda | UNVERIFIED |
| AC-14 | `5a093f7ac623ff323a533640c02d86b06048fa709f0a5dedd3a07bf7b4f87477` | nenhum — observação independente ausente | I-26, I-27, I-28, I-29 | não observado nesta onda | UNVERIFIED |

Contexto do validador: nenhuma rodada. O verificador do contrato vigente (Codex, contexto novo, papel verificador da pré-imagem do workflow) não foi acionado nesta onda por decisão do mantenedor. Os testes da seção 7 são da execução e não substituem a observação independente; nenhum AC é aprovado por eles.

Cobertura do pedido e pendências: observação ausente. Mapa preliminar da execução, não parecer: formatos e métricas pedidas → AC-01, AC-02 (tabela da seção 7); semântica nativa preservada e sem dupla contagem de cache/raciocínio → AC-01, AC-02, AC-12; consumo × ocupação → AC-01, AC-02 (pico separado); requisições não estimadas → AC-01, AC-03; UNAVAILABLE → AC-03; JSONL incremental, memória limitada e registros grandes → AC-05; saída determinística → AC-07; erros explícitos → AC-05, AC-06; duplicatas, incompletos e dupla contagem → AC-04, AC-09; sem transmissão e sem conteúdo → AC-07, AC-11; testes unitários, de integração e regressão com fixtures dos dois fornecedores → AC-01…AC-12; documentação → AC-10 e README; reuso avaliado → D-05, D-08; manifesto → AC-08; preservação e baseline → AC-13, AC-14. Validação com dados reais: pendente (seção 9).

## 9. Fechamento

- Documentação: `tools/agent-telemetry/README.md` (comandos, formatos, contrato da saída, normalização, duplicatas, manifesto, agregação e limites).
- `sdd/project.md`: sem mudança — input protegido e vedado pelo pedido. Atualizações diferidas, a aplicar somente com autorização: (1) na tabela de escopo, a linha 2026-12-14 TELEMETRIA-AGENTES-20261214, "Candidato Rust de telemetria local de agentes (Codex CLI e Claude Code) em `tools/agent-telemetry/`", exclusões "conteúdo vedado pela POL-11, transcrições e sessões privadas, integração a gates, alteração de AGENTS/constituição/workflow/project, Codex, stage/commit, downloads"; (2) em Stack e organização, registrar segunda ferramenta de governança candidata em Rust 1.99.1 sem dependências, fora do workspace do produto.
- Spec viva: bloqueada — `sdd/specs/` fora das autorizações; criar a spec da capacidade na integração autorizada.
- Inputs da seção 8 alterados no fechamento: nenhum.
- Checks de governança: `validate.py --root . --task TELEMETRIA-AGENTES-20261214 --matrix` exit 0; `sddtask.py evidence --task TELEMETRIA-AGENTES-20261214 --write` e `--check` exit 0, 0 problema em 44 verificações; `run-tests.py --group fast --only governance --only sdd` repetido após a última edição do registro ([saída](TELEMETRIA-AGENTES-20261214/final/governance-tests-pos-registro.out)), com as mesmas 3 falhas preexistentes; status Git recapturado ao final ([status](TELEMETRIA-AGENTES-20261214/final/status-final.txt)); `--require-all` não aplicável enquanto os ACs estiverem UNVERIFIED. Alcance dos comandos de governança conferido na VALIDADOR-PACOTE-20261214 e reutilizado; comandos globais `validate.py --root .` e `run-tests.py` sem `--group fast` não executados.
- Pendências:
  - Verificação independente (todos os ACs) → verificador Codex não acionado nesta onda → retomada: o mantenedor aciona o verificador com pacote do papel verificador sobre a entrega identificada em `entrega.sha256`.
  - Validação com dados reais → nenhum arquivo sanitizado foi disponibilizado; os contratos dos formatos não foram conferidos com dados nem documentação local → retomada: o mantenedor fornece JSONL sanitizado de cada formato (com a versão da CLI) e a comparação com valores independentes do fornecedor é registrada em revisão desta task.
  - Auditoria independente → conflito de independência (Claude executor e auditor designado) → retomada: designação formal por ADR do mantenedor (POL-11).
  - Spec viva e `sdd/project.md` → fora das autorizações → retomada: autorização de escrita específica.
  - Integração a gates ou ao runner de rodadas → não autorizada → retomada: após aceite independente, autorização e avaliação da moratória.
- Estado final: incompleta
