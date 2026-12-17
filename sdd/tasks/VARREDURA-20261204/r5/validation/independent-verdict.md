**Veredito global: `REJECTED`. A entrega permanece incompleta e não pode ser encerrada como “100% corrigida e verificada”.**

Foram observados dois defeitos nos consumidores, falhas atuais em três scanners e lacunas de evidência em critérios obrigatórios. Resultado: **1 `APPROVED`, 2 `REJECTED`, 4 `INCONCLUSIVE` e 3 `UNVERIFIED`**. Nenhum critério recebeu `NOT APPLICABLE`.

Usei exclusivamente o pacote e as ferramentas e fixtures autorizadas. A conferência inicial e final dos **721 materiais** e das **115 entradas de fixtures** não encontrou divergências. Essa integridade local não comprova a integridade da coleta completa exigida pelo pedido.

| Pedido → critério | Estado | Observado, esperado e condição de retomada |
|---|---|---|
| Documentação e retomada → **AC-01** | `INCONCLUSIVE` | As cinco fixtures distinguiram corretamente links válidos, quebrados, alterados, com symlink e com escape. As três fixtures de evidência produziram `fresh`, `stale` e `malformed` conforme esperado. Entretanto, os **12 snapshots históricos registrados em `link-origins.json` estão ausentes do pacote**. Faltam os recortes autorizados dos documentos e registros reais para verificar origem, interpretação e retomada. |
| Dependências → **AC-02** | `UNVERIFIED` | Examinei manifests, lockfile e políticas, mas não executei Clippy, Deny, Trivy, Grype ou OSV; seus resultados atuais e fontes de advisories não foram fornecidos. O lockfile contém duplicidades de `hashbrown` e `objc2-quartz-core` sem exceções correspondentes em Deny; sua presença no grafo efetivamente avaliado precisa ser determinada. Retomada exige os gates atuais, grafo efetivo e resolução ou impedimento concreto dos achados. |
| Entradas dos controles → **AC-03** | `REJECTED` | Os **23 bindings de fontes e dois de políticas** conferem. Ruff passou nas 241 fontes. A baseline Bandit fornecida é uma projeção somente de caminhos, mas o scan correto retornou **519 ocorrências em 146 arquivos**, exit `1`. O recibo e a base RustSec não estão disponíveis. Retomada exige tratar as ocorrências sob a política vigente e fornecer os inputs RustSec verificáveis. |
| Remediação de segurança → **AC-04** | `REJECTED` | Gitleaks retornou dois achados; Opengrep, um; YARA, nenhum. Também observei os dois defeitos descritos abaixo. History permanece sem observação autorizada suficiente. Retomada exige correções causais, nova observação e os recortes permitidos de proveniência e decisões externas pendentes. |
| Rastreabilidade das 14 fases → **AC-05** | `UNVERIFIED` | As preimagens entregues preservam seus bindings, mas falta a correspondência completa **ocorrência original → correção ou pendência → observação atual** das 14 fases. Retomada exige essa matriz e os recibos recortados por fase. |
| SVG, renderer e comportamento nativo → **AC-06** | `INCONCLUSIVE` | Examinei as configurações e fontes; os três PNGs passaram nas verificações de estrutura, CRC e descompressão; os dois SVGs são XML válido. Isso não executa o decoder Rust nem comprova equivalência raster. Faltam buffers de referência, comparação integral atual, envelope/budgets normativos e jornadas/matriz X11/Wayland. A conferência local da origem do archive passou, com os limites indicados abaixo. |
| Integridade dos checks Cargo → **AC-07** | `INCONCLUSIVE` | A seleção observada por `find`, usando os filtros do catálogo, incluiu **412 arquivos, dos quais 310 em vendor**, sem outputs selecionados. As mutações virtuais relevantes invalidaram o mapa; a documental externa não. Os dois bindings projetados do Machete conferem, mas a projeção **não contém comando, resultado ou status nativo**. Retomada exige execução focal autorizada e vínculos das entradas realmente consumidas em `snapshot/application`. |
| Exclusão Opengrep → **AC-08** | `APPROVED` | Com `/application/vendor`, o scanner detectou exatamente `application/vendorized/control.rs` e `scripts/vendor/control.rs`. Sem exclusão, detectou os três arquivos. Ambos retornaram exit `1`, esperado por `--error`, com `errors: []`. O plano do adaptador retornou exit `0` e confirmou o argumento ancorado à raiz. |
| Coleta estabilizada → **AC-09** | `UNVERIFIED` | O recibo publicado de `run --scope complete` não está no pacote. Faltam resultados dos **24 checks**, vínculos de integridade e comprovação de ausência de alteração durante aquela coleta. Minha conferência local não substitui esse recibo. |
| Repetição obrigatória do fluxo → **AC-10** | `INCONCLUSIVE` | `process-events.json` contém sete eventos e declara explicitamente proveniência reconstruída, sem log nativo integral ordenado. Não comprova todas as etapas, sua ordem, testes e configuração de contexto de cada rodada. Também falta o recorte específico do contrato de coordenação requerido como oráculo. Retomada exige evidência factual suficiente, sem pareceres anteriores ou identidades excluídas. |

Os achados concretos pendentes são:

1. **O snapshot D14 omite um fork consumido pela aplicação.**  
   Em [`oxd14-build.py:99`](/tmp/material-r5-ocaczwqy/sdd/tasks/INTEGRACAO-D14-20261202/implementation/oxd14-build.py:99), `snapshot()` enumera quatro forks e omite `application/vendor/usvg-0.45.1`, selecionado pelo manifesto atual. Executei somente as funções extraídas por AST, sem o startup histórico: o snapshot produziu **377 entradas, nenhuma de usvg**. Uma alteração virtual em `usvg/src/lib.rs` passou despercebida; a alteração de controle em `iced_tiny_skia/src/lib.rs` foi detectada. O vínculo precisa abranger as fontes efetivamente consumidas.

2. **A jornada Wayland não aplica aos auxiliares os controles usados para o app.**  
   Em [`run_native.py:234`](/tmp/material-r5-ocaczwqy/sdd/tasks/FECHAMENTO-F0-20261201/r3/gui/run_native.py:234), `local-task`, `task-oracle` e `held-task-oracle` são selecionados como vizinhos do app e verificados apenas como arquivos regulares sem symlink. Não recebem vínculo de hash nem os controles de proprietário, escrita e execução de `checked_artifact`.  
   Na execução exclusivamente virtual da função extraída, auxiliares com escrita de grupo, escrita pública, ausência de execução, setuid ou conteúdo sem binding chegaram ao coletor virtual. **Não houve execução desses binários nem demonstração de exploração nativa.** A correção precisa validar e vincular cada auxiliar antes de consumi-lo.

3. **Os scans atuais continuam reprovando sob a política entregue.**

   | Scanner | Pendências observadas |
   |---|---|
   | Bandit | **519**: B108 × 304; B603 × 110; B404 × 71; B607 × 33; B102 × 1. São 305 ocorrências médias e 214 baixas, todas pendentes de revisão causal; esses alertas não equivalem automaticamente a vulnerabilidades exploráveis. |
   | Opengrep | `ox.python.dynamic-eval`, em [`test_artifact_boundary.py:26`](/tmp/material-r5-ocaczwqy/sdd/tasks/VARREDURA-20261204/r5/artifact-boundary/test_artifact_boundary.py:26), pelo `exec(compile(...))` do teste. O contexto de teste não elimina a reprovação do gate vigente. |
   | Gitleaks | `generic-api-key`, linhas **3 e 4** de [`machete-native-assessment.json`](/tmp/material-r5-ocaczwqy/sdd/tasks/VARREDURA-20261204/r5/focused-controls/machete-native-assessment.json:3). Os valores examinados são bindings SHA-256 de fontes; não observei credenciais. As duas detecções permanecem acionadas e foram associadas ao caminho original nomeado no manifesto, respeitando o limite da projeção. |

As observações positivas também têm limites claros. Os **16 casos de `checked_artifact`**, preservando os caminhos brutos, atenderam às expectativas. Nas simulações de metadados, uid estrangeiro do arquivo ou ancestral foi rejeitado, `/tmp` com uid mapeado e sticky bit foi aceito e `/tmp` compartilhado sem sticky bit foi rejeitado. Esses cenários de uid foram **simulações**, não mudanças reais de proprietário.

Os dois métodos de origem retornaram exit `0`: conferiram archive/índice, 14 blobs e licença; o segundo recompôs **786 entradas e 211 objetos de árvore**. Isso estabelece consistência e recomposição frente aos inputs preservados. Não estabelece autenticidade externa independente, aquisição atual, assinatura de commit, equivalência do candidato ou autorização de promoção.

Os comandos efetivamente executados e seus exits foram os seguintes. `T` designa o executável de cada ferramenta em `tools.json`; `P241` é a lista completa de `python-sources.json`, expandida para caminhos absolutos no Bandit; `R` é `/tmp/material-r5-ocaczwqy`.

| Comando/método | Exit efetivo e resultado |
|---|---|
| `T.ruff check --config scripts/config/native/ruff/ruff.toml --ignore-noqa --no-fix --no-cache --output-format json P241` | Nativo `0`; nenhum finding. |
| `/usr/bin/python3 -B -m bandit --quiet --configfile scripts/config/native/bandit/bandit.yaml --ini scripts/config/native/bandit/bandit.ini --ignore-nosec --baseline bandit-baseline-path-projection.json -f json P241` | Nativo `1`; 519 ocorrências; `errors: []`. Ambiente Bandit de `tools.json`. |
| `T.gitleaks dir . --config scripts/config/native/gitleaks/gitleaks.toml --redact=100 --ignore-gitleaks-allow --exit-code 10 --report-format json --report-path -` | Nativo `10`; dois achados. |
| `T.yara scan --output-format json --recursive scripts/rules/yara-x/ox.yar .` | Nativo `0`; `matches: []`. |
| `T.opengrep scan` com as duas regras locais, ambiente de `tools.json` e todos os flags exigidos em `scope.md`; `--project-root S --exclude /application/vendor S` | Pacote: nativo `1`, um finding, `errors: []`. Fixture: nativo `1`, dois findings, `errors: []`. Controle sem exclusão: nativo `1`, três findings, `errors: []`. |
| `bash scripts/checks/run.sh --root R --check opengrep --plan` | `0`; argv correto. |
| `python3 -B sdd/tasks/FECHAMENTO-F0-20261201/r3/origin/verify_origin.py sdd/tasks/FECHAMENTO-F0-20261201/r3/origin/iced_tiny_skia-0.14.0.crate` | `0`. |
| `python3 -B sdd/tasks/FECHAMENTO-F0-20261201/r3/verification/reobserve_origin.py sdd/tasks/FECHAMENTO-F0-20261201/r3/origin` | `0`. |
| `python3 -B -` para integridade, fixtures, AST, seleção, assets e colaboradores virtuais descritos neste parecer | `0` nos drivers; rejeições esperadas foram capturadas e resultados confrontados com os oráculos. Não representa execução dos gates Cargo ou das jornadas nativas. |

As primeiras tentativas diagnósticas incluíram Bandit com caminhos relativos, incompatíveis com a baseline absoluta, e Opengrep com `--metrics`, rejeitado com exit `2`. As invocações foram corrigidas. A apresentação inicial extensa do Bandit sofreu truncamento; a reexecução analisou o JSON completo em memória e enumerou as 519 localizações, sem erro de parser. A recuperação do bruto é pelo comando registrado; nenhum novo recibo foi persistido neste ambiente somente leitura.

A matriz acima cobre as partes explícitas do pedido nos dez ACs. **A ausência da rastreabilidade das 14 fases impede comprovar que todos os achados originais foram abrangidos.** Não renovo aprovações históricas.

Este parecer devolve as pendências ao início do fluxo obrigatório: **análise → planejamento → execução → testes → nova validação em contexto novo**. O estado deve permanecer incompleto enquanto persistirem os defeitos ou os impedimentos documentados.