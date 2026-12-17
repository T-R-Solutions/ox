**Parecer: INCONCLUSIVE. O pacote não reúne evidência suficiente para aceite integral.** Resultado: 24 ACs `APPROVED`; AC-09 `INCONCLUSIVE`. A ativação permanece pendente.

As aprovações abaixo dizem respeito ao material observado e aos métodos indicados. Atestados e representações foram considerados com os limites declarados, sem tratar declarações anteriores como execução independente.

| Pedido / requisito | Critério | Estado | Esperado → observado; método |
|---|---|---|---|
| Rotas proporcionais — REQ-01 | AC-01 | APPROVED | Local trivial sem formalidades obrigatórias → regra explícita e testes de Local sem registro aprovados. |
| Reclassificação — REQ-01 | AC-02 | APPROVED | Reclassificar antes do trabalho dependente, conservando orçamento → workflow preserva observações e contadores. |
| Completa e cinco fases — REQ-02 | AC-03 | APPROVED | Matriz válida, independência e auditoria por gatilho → testes aprovados; matriz da task com exit 0; pendência de auditoria distinguida da conclusão. |
| Convergência — REQ-03 | AC-04 | APPROVED | Excesso de rodadas exige autorização → casos positivos e negativos aprovados; estado e retomada explícitos. |
| Políticas e permissões — REQ-04 | AC-05 | APPROVED | POL/RQ preservados → 11 blocos POL e três RQ byte-idênticos; cinco estados e limites mantidos. |
| Identidade e invalidação — REQ-05 | AC-06 | APPROVED | Inputs não commitados, invalidação seletiva e ausência explícita → testes correspondentes aprovados. |
| Retenção e recuperação — REQ-06 | AC-07 | APPROVED | Amostras recuperáveis e validação histórica equivalente → 25 pares de amostras idênticos; 22 registros com saídas e exits iguais à base aceita. Limites abaixo. |
| Perfis e reuso — REQ-07 | AC-08 | APPROVED | Seleção proporcional, estados e reuso válido → 19 testes de perfis com exit 0; `product_acceptance=false` preservado. |
| Ausência de regressão — REQ-08 | AC-09 | INCONCLUSIVE | Suítes antes/depois sem regressão nova → testes executados, mas integrações continuam impedidas pelos inputs ausentes do pacote. |
| Entrada e autoridade única — REQ-09 | AC-10 | APPROVED | Rotas, ant duplicação e referências válidas → testes aprovados; 60 documentos vivos examinados, com duas ausências cobertas pelos atestados da opção B e nenhuma outra falha. |
| Qualidade por impacto — REQ-10 | AC-11 | APPROVED | Controles pertinentes e RQ-01 preservados → cenários aprovados e execução real do `quick` com exit 0. |
| Moratória e medição — REQ-11 | AC-12 | APPROVED | Exceções, datas e distinção entre medição e estimativa → ADR e métricas atendem; medidas dos cinco arquivos originais disponíveis conferidas. |
| Política Git — REQ-12 | AC-13 | APPROVED | Padrão sem pergunta não amplia autorização → política restritiva e testes de rotas aprovados. |
| Transição — REQ-13 | AC-14 | APPROVED | Contrato anterior vigente até ativação → percurso AGENTS → workflow → GOV-11 → project coerente; teste aprovado. |
| Gates de scanner — REQ-14 | AC-15 | APPROVED | Pins corretos e nenhuma ocorrência acrescentada sem disposição → 215 fontes e duas políticas sem divergência; 495 ocorrências acrescentadas correspondem exatamente às disposições. Aprovação estrutural, com execução nativa pendente conforme o próprio AC. |
| Fechamento e evidência — REQ-05 | AC-16 | APPROVED | Ausência, alteração, invalidade ou indisponibilidade impedem selo; retenção posterior válida não falha → casos aprovados. Selo avaliado como integridade procedimental. |
| Coordenação proporcional — REQ-01 | AC-17 | APPROVED | Raiz coordena; orquestrador exige justificativa → regra e cenários aprovados. |
| Limite de descoberta — REQ-07 | AC-18 | APPROVED | Sem listar `tools/`; observar somente entradas catalogadas → código inspecionado e testes aprovados. |
| Cobertura da conclusão — REQ-02 | AC-19 | APPROVED | Regra cobre todos os ACs obrigatórios → intervalo vigente AC-01…AC-25; validação da task com exit 0. |
| Regra canônica — REQ-15 | AC-20 | APPROVED | Recusar ausência, duplicidade, ambiguidade, formato desconhecido e incompletude → testes Python e dez testes Rust aprovados; 22 registros históricos mantêm saídas iguais. |
| Seleção Python — REQ-16 | AC-21 | APPROVED | Ruff/Bandit conforme perfil, sem ampliar alcance → testes de perfis aprovados, incluindo omissão explícita por Docker no Rápido. |
| Linguagens e exceções — REQ-17 | AC-22 | APPROVED | Nenhum acréscimo fora das exceções → hashes, AST e diffs compatíveis com a lista fechada; somente os três scripts Bash autorizados mudaram desde a base datada. |
| Escopo constitucional — REQ-18 | AC-23 | APPROVED | Somente GOV-03/04/05/09/10 e inclusão de GOV-11 → diff restrito a esses blocos. |
| VARREDURA e project — REQ-18 | AC-24 | APPROVED | Encerramento incompleto e condensação sem perdas pertinentes → estados preservados; comparação das linhas visíveis sem divergência; retiradas dentro dos intervalos declarados. |
| Skills preservadas — REQ-18 | AC-25 | APPROVED | Configuração igual ao HEAD declarado → 186 arquivos conferidos, nenhum diferente, novo ou ausente no universo inventariado. |

Os principais comandos executados e seus resultados efetivos foram:

| Comando / ambiente | Exit | Observação |
|---|---:|---|
| `python3 -B tools/governance/scripts/run-tests.py --group all` em `$TMPDIR/antes` | 1 | 280 testes; cinco falhas, nenhum erro, um ignorado. |
| Mesmo comando em `$TMPDIR/depois` | 1 | 413 testes; sete falhas, nenhum erro, um ignorado. |
| `python3 -B -m unittest discover -s scripts/tests -p test_profiles.py` na cópia atual | 0 | 19 testes aprovados. |
| `rustc --edition 2024 --test material/tools/governance/tests/conclusion_rule.rs -o "$TMPDIR/conclusion_rule"` | 0 | Compilação sem rede. |
| `OX_ROOT="$PWD/material" "$TMPDIR/conclusion_rule"` | 0 | Dez testes aprovados. |
| `python3 -B material/sdd/tools/validate.py --root material --task SDD-PROPORCIONAL-20261210 --matrix` | 0 | Matriz e estrutura válidas. |
| `python3 -B material/sdd/tools/sddtask.py evidence --root material --task SDD-PROPORCIONAL-20261210 --check --require-all` | 1 | Quatro critérios sem observação registrada; saídas derivadas também aparecem como não recompostas. |
| `python3 -B material/tools/governance/scripts/check-ox.py --root material` | 1 | 95 falhas, com correspondência exata por causa, fonte, item e quantidade ao inventário de ausências. |
| `./scripts/automate.sh run --profile quick --root .` em `$TMPDIR/quick` | 0 | Cópia preparada conforme LIMITES, retirando os seis registros indicados; checks selecionados aprovados e `product_acceptance=false`. |

Também executei comparações somente de leitura, com `python3 -B`, sobre hashes, inventários, árvores Git fornecidas, definições AST, links e linhas de `project.md`; terminaram com exit 0. Não alterei o pacote.

Os inputs tiveram estes papéis:

- **Autoridades e oráculos:** pedido, critérios, contrato, regras, proposta original, pré-imagens e decisões autorizadas.
- **Material julgado:** autoridades atuais, templates, validadores, runner, configuração, testes e registros projetados.
- **Bases de comparação:** versão aceita de 2026-12-03, bytes anteriores à revisão e snapshots datados.
- **Evidência complementar:** amostras reais de recuperação e resultados produzidos nesta rodada.
- **Declarações limitadas:** inventários de material ausente, hashes históricos não recalculáveis e declaração do mantenedor.

Identidades recalculadas relevantes:

| Input | SHA-256 |
|---|---|
| `material/sdd/tools/validate.py` | `463d85596289dc32c8bd8c5c148cc652b2e771f1a267e130b0a61ec9b685b0db` |
| `material/sdd/workflow.md` | `298f3c6afc1ac20c694b4cc1186f101571aa7170a0444ed007a8c19daaae6607` |
| `material/sdd/constitution.md` | `bbf7a3707c1f388bd8013bc08b915a209c44b8b159f2e1fe9b312d445eebe860` |
| `insumos/ac07/inventory.json` | `f97962d973a310f4b220fcc7bf5112c1fbe510259fd37058022bc7ebfc7b61ec` |
| `insumos/ac07/recovery-sample.json` | `7d4b10dd6de0c16207dbec52589440829f6f456107a8b3959c47a5c0b00c7232` |

**Achado impeditivo — AC-09:** as falhas observadas foram atribuídas ao recorte do pacote, sem falha nova não explicada. Isso, porém, não permite observar o sucesso das integrações completas. A declaração do mantenedor cobre outro hash de `validate.py`, não traz logs completos e expressamente não comprova os bytes atuais. O teste de scanners reais permaneceu ignorado por exigir habilitação e Docker.

**Limites do AC-07:** conferi os 9.259 itens contra a listagem, sem ausência declarada nem candidato à remoção; as 25 amostras conferem em bytes e estão ligadas às árvores fornecidas. Recalculei 652 subárvores e a raiz `e1e8fdfdf46c02cd57e7b1bf7732b0155176295f`. O vínculo dessa raiz ao commit e a presença física dos artefatos fora do pacote continuam sendo declarações. A aprovação usa o método amostral do critério e a base expressamente aceita, sem reconstruir histórico perdido.

Não identifiquei requisito material do pedido sem correspondência nos ACs. As restrições transversais foram consideradas na inspeção; não houve auditoria retrospectiva de operações fora do pacote.

**Retomada:** nova rodada com material ou oráculo autorizado suficiente para observar as integrações atuais do AC-09, preservando a exclusão de pareceres, identidades e histórico operacional. Até essa observação, não há cobertura integral, aceite ou ativação.