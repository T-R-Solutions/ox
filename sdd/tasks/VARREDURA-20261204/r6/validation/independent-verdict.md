**Veredito global: REJECTED.** O pedido de correção integral permanece incompleto. Há falha atual do Bandit, uma deficiência na verificação de integridade dos adaptadores Cargo nativos e evidências obrigatórias ausentes.

A análise usou exclusivamente o pacote e as ferramentas/fixtures autorizadas. Não houve edição, rede, acesso ao histórico Git, delegação, build Cargo ou jornada gráfica.

| Pedido → critério | Estado | Observado, esperado e condição de retomada |
|---|---|---|
| Documentação e registros → **AC-01** | **INCONCLUSIVE** | Os quatro snapshots íntegros passaram; os controles rejeitaram link quebrado, escape, symlink e snapshot alterado. A freshness distinguiu evidência atual, alterada e critério malformado. Os 88 links das oito projeções resolveram lexicalmente, mas essas projeções não comprovam integridade histórica. Faltam os inputs reais das 31 ocorrências de evidência desatualizada. Retomar com recortes íntegros autorizados, preservando os registros anteriores. |
| Dependências → **AC-02** | **INCONCLUSIVE** | O lock atual contém `kurbo 0.11.3`, `miniz_oxide 0.9.1`, `bytes 1.12.1` e `harfrust 0.3.2`; não contém `rustybuzz`. O lock vendorizado originalmente apontado não está no material atual. Isso não substitui o grafo efetivo nem os gates. Faltam Clippy estrito, Deny, Trivy, Grype e OSV atuais, com seus inputs e saídas. |
| Entradas dos controles → **AC-03** | **REJECTED** | Os 23 bindings estáticos de fontes e os dois de políticas conferem; Ruff passou nas 253 fontes. **Bandit retornou exit 1 e 540 ocorrências**, mesmo alinhando os caminhos à baseline. Não foi fornecida base/recibo RustSec qualificado. Retomar após tratar os achados sob a política vigente e fornecer a base revisada. |
| Segurança e remediações → **AC-04** | **INCONCLUSIVE** | Gitleaks, Opengrep e YARA passaram no recorte atual. As 22 linhas preservadas correspondem às exceções exatas; sete variantes alteradas foram detectadas. Entretanto, as 195 linhas originais de Gitleaks não foram fornecidas, e `history` continua limitado ao diagnóstico agregado. Faltam evidência causal e decisões externas necessárias para concluir todas as remediações. |
| Rastreabilidade das 14 fases → **AC-05** | **INCONCLUSIVE** | O mapa preserva exatamente as **330 coordenadas**, incluindo multiplicidade. Há observações próprias e controles de preservação descritos abaixo, mas várias fases continuam sem resultado atual suficiente. O mapa não comprova correção nem renova aprovação histórica. |
| Preservação funcional → **AC-06** | **INCONCLUSIVE** | Passaram 3 testes PNG, 1 de shaping e 19 de renderer. Faltam buffers candidatos e comparação integral com as referências, além das jornadas/matriz X11 e Wayland. Retomar com as 12 células por backend e os budgets vigentes: resposta ≤120 ms, RSS ≤64 MiB, draw/present-return ≤125 ms e CPU ociosa ≤5%, com a amostragem prescrita. |
| Integridade Cargo → **AC-07** | **REJECTED** | As fixtures confirmaram inclusão de vendor, alterações relevantes, exclusão do `target` externo e irrelevância documental; entradas inválidas foram rejeitadas. Porém, o adaptador nativo termina conferindo somente caminhos registrados, sem repetir o inventário. Uma entrada nova pode escapar dessa conferência. O objeto Machete de 410 bindings também declara ausência de argv e não comprova uma execução atual completa. |
| Exclusão Opengrep → **AC-08** | **APPROVED** | Com exclusão ancorada, somente `application/vendor` foi excluído; `application/vendorized` e `scripts/vendor` produziram os dois achados esperados. Sem exclusão, houve três achados. Ambas as execuções retornaram exit 1 por findings, com `errors: []`. O plano do adaptador preserva `--project-root /project --exclude /application/vendor`. |
| Coleta estabilizada → **AC-09** | **UNVERIFIED** | Não foi fornecido recibo atual de `run --scope complete`, com resultados e vínculos de integridade. O plano público inclui as 24 verificações legadas e acrescenta `scripts-syntax` e `scripts-tests`, sem duplicações. Plano não demonstra execução. Retomar com recibo publicado pelo mantenedor após estabilizar os inputs. |
| Ciclo obrigatório → **AC-10** | **INCONCLUSIVE** | Os cinco eventos têm encadeamento consistente; os dois bindings de implementação citados conferem. São fatos prospectivos do controlador, com limites expressos. Não demonstram retrospectivamente todo o ciclo, a resolução de cada pendência nem a configuração efetiva de cada rodada. Retomar pela análise dos achados, seguida de planejamento, correção, testes e nova validação qualificada. |

A deficiência de AC-07 está em [run.sh:254](/tmp/material-r6-i4zpd3o3/scripts/checks/run.sh:254), que chama [verify_inputs](/tmp/material-r6-i4zpd3o3/scripts/lib/files.sh:119) sem uma nova seleção do inventário. A inspeção do código e uma simulação em memória mostraram o contraexemplo: acrescentar uma entrada selecionável mantém todos os hashes antigos iguais, mas altera o conjunto de inputs. Essa observação é de código e simulação; não foi executado um gate Cargo nativo.

As 14 fases originais permanecem rastreadas assim:

| Fase original | Observação atual ou lacuna precisa |
|---|---|
| `ox` | 94 ocorrências de links confrontadas; 31 ocorrências de freshness real continuam sem inputs completos. |
| `governance-tests` | Controles focados próprios executados; validação global não autorizada. |
| `ruff` | Exit 0, zero ocorrências nas 253 fontes. |
| `rust-clippy` | Lock e configuração examinados; gate atual ausente. |
| `deny` | Política e lock examinados; gate/grafo efetivo ausentes. |
| `audit` | Política examinada; base RustSec e recibo qualificado ausentes. |
| `gitleaks` | Scan atual limpo; exceções e controles examinados; coordenadas originais `/gitleaks_worktree/0` a `/194` sem suas linhas brutas. |
| `history` | Somente a fase agregada original está autorizada; disposição atual não demonstrada. |
| `opengrep` | Exit 0 no pacote; dois scripts originalmente apontados estão presentes apenas como preimagens `.py.txt`. |
| `osv` | `rustybuzz` ausente do lock atual; resolução por scan atual não demonstrada. |
| `trivy` | Lock vendorizado originalmente apontado ausente; scan atual não fornecido. |
| `grype` | Mesma limitação de Trivy; ausência do arquivo não comprova resolução integral. |
| `bandit` | Exit 1; 540 ocorrências residuais. |
| `malware` | YARA atual limpo; workflow originalmente apontado ausente. Preservação e disposição completas continuam sem comprovação. |

As observações próprias usaram os executáveis/configurações de `tools.json`, o corpus integral de `python-sources.json`, a baseline projetada do Bandit, as regras locais, os manifests de fixtures, os materiais de origem e `coordination-contract.md` como oráculo de AC-10.

| Método/comando executado | Resultado efetivo |
|---|---|
| Ruff: `check --config …/ruff.toml --ignore-noqa --no-fix --no-cache --output-format json`, expandindo as 253 fontes | **Exit 0**, zero ocorrências. |
| Bandit: `python3 -B -m bandit --quiet --configfile …/bandit.yaml --ini …/bandit.ini --ignore-nosec --baseline bandit-baseline-path-projection.json -f json`, expandindo os 253 caminhos absolutos | **Exit 1**, 540 ocorrências; `errors: []`. B108: 319; B603: 113; B404: 75; B607: 33. São achados do scanner, sem inferência automática de explorabilidade. |
| Gitleaks: `dir . --config …/gitleaks.toml --redact=100 --ignore-gitleaks-allow --exit-code 10 --report-format json --report-path -` | Pacote e corpus positivo: **exit 0**, zero achados. Sete corpora alterados: **exit 10**, 22 achados cada. |
| Opengrep com os argumentos de `scope.md`, ambiente de `tools.json` e regras locais | Pacote: **exit 0**, zero achados/erros; fixtures: **exit 1**, dois/três achados esperados. |
| YARA: `scan --output-format json --recursive scripts/rules/yara-x/ox.yar .` | **Exit 0**, `matches: []`. |
| `verify_origin.py <archive-local>` e `reobserve_origin.py <diretório-origin>` | Ambos **exit 0**; consistência local, 14 blobs e 211 árvores recompostos. Não comprovam autenticidade externa atual. |
| `native-oracles/png18_codec --nocapture` | **Exit 0**, 3 testes. |
| `native-oracles/shaping --nocapture`, com a fonte explicitamente fornecida | **Exit 0**, 1 teste. |
| `native-oracles/renderer-tests --test-threads=1 --skip f0_offscreen_equivalence --skip f0_svg_embedded_branding_integral_rgba`, com fonte e ambiente autorizados | **Exit 0**, 19 testes; dois métodos integrais não executados. O teste de custo sem assert temporal não foi contado como gate de desempenho. |
| `bash scripts/automate.sh plan --root /tmp/material-r6-i4zpd3o3 --scope complete` | **Exit 0**, 26 checks. |
| `bash scripts/checks/run.sh --root /tmp/material-r6-i4zpd3o3 --check opengrep --plan` | **Exit 0**, argv ancorado confirmado. |

As chamadas focadas por Python retornaram exit 0 no harness: cinco casos de links, três de freshness, 16 de artefatos, nove de helpers, 15 de snapshot e oito colisões de produtores. Os casos negativos produziram as rejeições esperadas. Nenhum binário de fixture foi executado, FIFO lido ou symlink seguido.

Em colaboradores virtuais, executei 60 casos dos seis consumidores de metadata; os controles atuais passaram e as seis preimagens reproduziram a sobrescrita indevida. UID estrangeiro e `/tmp` mapeado foram apenas simulados. Isso não equivale a integração nativa dos produtores.

Duas tentativas instrumentais foram corrigidas e não contam como resultados do produto: Opengrep rejeitou `--metrics off` com exit 2; as chamadas válidas usaram o ambiente fornecido. A primeira chamada relativa do Bandit retornou 587 ocorrências; o alinhamento absoluto à baseline reduziu esse número para 540, mantendo a falha. As fixtures Gitleaks registram exit esperado 1, mas o comando autorizado exige 10 para findings.

Os 878 materiais do manifesto permaneceram íntegros; os cinco inventários de fixtures também conferiram após as observações. Diferenças declaradas de projeção não foram classificadas como alteração indevida ou como prova de integridade dos originais.

Não identifiquei requisito adicional claramente omitido dos dez ACs. **Não há cobertura integral nem autorização para fechamento**: todas as pendências acima devem retornar ao ciclo de análise e somente poderão ser encerradas após correção ou superação verificável do impedimento e nova validação.