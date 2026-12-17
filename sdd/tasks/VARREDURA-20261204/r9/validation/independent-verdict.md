**Veredito global: REJECTED. O pedido não está 100% corrigido e verificado; o fechamento permanece impedido.**

A avaliação utilizou o pacote autorizado e observações próprias, sem rede, histórico Git, GUI, delegação ou alterações da implementação. Os 979 arquivos do manifesto conferiram com seus hashes no início e no encerramento. Essa consistência local não comprova origem externa, execução completa ou atendimento funcional integral.

| Pedido → critério | Estado | Observado versus esperado e condição de retomada |
|---|---|---|
| Documentação e retomada → **AC-01** | **INCONCLUSIVE** | Os controles distinguiram links válidos, inválidos, snapshot alterado, symlink e escape. As três fixtures de evidência produziram `fresh`, `stale` e `malformed`. Os quatro snapshots íntegros passaram; oito projeções não comprovam os hashes históricos. Faltam o alvo FLUXO e dez coordenadas de evidência relacionadas. Retomar com recortes íntegros e autorizados dessas lacunas. |
| Dependências → **AC-02** | **REJECTED** | O grafo apresenta duas duplicidades sem exceção Deny e uma licença fora da lista permitida, detalhadas abaixo. Clippy, Deny completo, Trivy, Grype e OSV não foram executados nesta sessão. Corrigir os conflitos e obter os gates nativos permitidos em ambiente qualificado. |
| Entradas Ruff/Bandit/RustSec → **AC-03** | **REJECTED** | Os 23 bindings de fontes e dois de políticas conferem. Ruff passou. RustSec passou na projeção autorizada. **Bandit terminou com exit 1 e 525 ocorrências**, sem erros de análise. As ocorrências atuais impedem considerar o gate atendido. |
| Segurança e consumidores históricos → **AC-04** | **REJECTED** | Gitleaks, Opengrep e YARA não encontraram ocorrências no pacote atual. Entretanto, quatro consumidores sobrescrevem recibos preexistentes. Permanecem sem material 167 ocorrências Gitleaks originais; history só dispõe do diagnóstico agregado. Retomar correções e exame contextual sem novas supressões. |
| Rastreabilidade das 14 fases e preservação → **AC-05** | **REJECTED** | O mapa preserva as 330 coordenadas originais, inclusive multiplicidade. A correspondência documental não resolve as lacunas históricas nem os defeitos atuais de preservação. Nenhuma aprovação histórica foi renovada. |
| SVG, renderer e comportamento nativo → **AC-06** | **INCONCLUSIVE** | Passaram 3 testes PNG, 1 de shaping, 19 do renderer e as comparações integrais de 20 buffers offscreen e 24 arquivos SVG/metadados. Controles negativos falharam corretamente. Faltam jornadas e as **12 células X11/Wayland**, com todos os budgets adotados. |
| Integridade dos inputs Cargo → **AC-07** | **INCONCLUSIVE** | A seleção física produziu os 19 caminhos esperados. Os 29 casos do comparador aceitaram mudanças irrelevantes e rejeitaram mutações relevantes e falhas de coleta. Machete isolado passou. O objeto fornecido contém 415 bindings e 513 entradas, mas não registra argv nativo; cópia, publicação e finalização do adaptador não foram reproduzidas. |
| Exclusão Opengrep → **AC-08** | **APPROVED** | A fixture detectou somente os dois controles externos a `application/vendor`; sem exclusão, detectou os três. Ambos os scans tiveram `errors: []`. O plano confirmou `--exclude /application/vendor` com raiz explícita. |
| Coleta completa estabilizada → **AC-09** | **UNVERIFIED** | Não há recibo publicado de `run --scope complete`, resultados de todos os checks e vínculos de estabilidade dessa execução. O plano passou, mas não executa checks. Retomar pela execução autorizada do mantenedor e fornecer o recibo completo. |
| Ciclo obrigatório de validação → **AC-10** | **INCONCLUSIVE** | Os três eventos fornecidos têm bindings consistentes, mas não comprovam toda a sequência correção → testes → nova validação nem os ciclos anteriores. `planned-native-cli.json` é configuração prospectiva; seus flags e isolamento efetivos não ficam demonstrados integralmente. As pendências devem retornar à análise, seguindo planejamento, correção, testes e nova validação qualificada. |

Foram observadas estas não conformidades reparáveis:

1. **Conflitos estáticos com Deny.** Em `dependency-graph/cargo-metadata.json`, os 338 pacotes correspondem às versões do lock e estão presentes no resolve. A [política vigente](/tmp/material-r9-7ok8y672/scripts/config/native/cargo-deny/deny.toml) declara `multiple-versions = "deny"`, mas não excepciona:
   - `hashbrown` **0.16.1 e 0.17.1**, consumidos respectivamente pela família naga/wgpu e por indexmap;
   - `objc2-quartz-core` **0.2.2 e 0.3.2**, consumidos por objc2-app-kit/ui-kit e softbuffer;
   - `hexf-parse` **0.2.1**, consumido por naga, declara **CC0-1.0**, ausente da lista de licenças permitidas.

   Essa é uma incompatibilidade observada entre grafo e política. Não constitui resultado de execução do Deny completo, que permanece ausente.

2. **Sobrescrita de recibos em quatro consumidores.** Em `sdd/tasks/FECHAMENTO-F0-20261201/r5/implementation/{run.py,run_d13.py,run_d14.py,run_diagnostic.py}`, `run` reserva o log, executa o filho e chama `save`; `save`, na linha 27, usa `write_text` sem reservar o recibo. Com log ausente e recibo existente, as quatro reproduções em memória executaram o filho e substituíram o recibo anterior. Isso viola a preservação exigida por POL-05. É necessário reservar todos os destinos antes do efeito dependente e testar colisão e corrida para cada consumidor.

3. **Falha de filho ignorada em `init`.** No [runner_backend.py](/tmp/material-r9-7ok8y672/sdd/tasks/FECHAMENTO-F0-20261201/runner_backend.py:224), os retornos de `run("toolchain", ...)` e `run("cargo-version", ...)` não são propagados. Com ambos os filhos modelados retornando **7**, os recibos registraram 7, mas o ramo terminou normalmente e iniciou o segundo filho. A reprodução não lançou processos nativos. O ramo precisa propagar a falha e interromper o trabalho dependente.

4. **Bandit continua falhando.** O scan integral confirmado foi de **269/269 fontes**, com **84 B404, 114 B603 e 327 B108**. Ocorrência de scanner não equivale automaticamente a vulnerabilidade explorável. A inspeção demonstrou que os nove locais de `comparison-sites.json` são comparações escalares, com 27 casos corretos; identificou também 12 alocações por `tempfile.mkdtemp`/`TemporaryDirectory`. Essas constatações limitadas não dispensam consumidores posteriores nem tornam o gate limpo. As demais fronteiras, valores históricos e efeitos não recebem aprovação por ausência de exploração executada.

As observações executadas tiveram estes resultados:

| Método/comando efetivo | Inputs e resultado |
|---|---|
| `/usr/bin/python3` com **todo o argv Bandit de `tools.json`** e seu ambiente declarado | Mapeamento bijetivo entre `python-sources.json`, `bandit-inputs-absolute.json` e os 269 argumentos confirmado antes da execução. **Exit 1; 525 ocorrências; `errors: []`.** |
| Ruff: `check --config …/ruff.toml --ignore-noqa --no-fix --no-cache --output-format json` + a mesma lista absoluta | **Exit 0; `[]`.** |
| ShellCheck: argv e rcfile exatos de `tools.json` | **Exit 0; `[]`.** |
| Cargo Audit: argv, cwd e `CARGO_HOME` exatos de `tools.json` | Os **1.600 arquivos** da projeção RustSec conferiram. **Exit 0; 1.597 advisories; 338 dependências; zero vulnerabilidades e warnings.** `last-commit`/`last-updated` nativos são nulos; data e validade dependem do registro de confiança separado. |
| Cargo Machete: `--skip-target-dir --no-ignore .` | Bindings entregues conferidos; **exit 0**, sem dependências não utilizadas. Não reproduz a integração do adaptador. |
| Cargo Deny: `--version` | **Exit 0**, versão 0.20.2. Não foi executado o check completo. |
| Gitleaks: `dir . --config …/gitleaks.toml --redact=100 --ignore-gitleaks-allow --exit-code 10 --report-format json --report-path -` | Pacote: **exit 0; zero ocorrências**. Corpus positivo de recibos: exit 0. Sete corpora alterados: **exit 10; 22 ocorrências cada**. |
| Gitleaks nos quatro corpora históricos e controle builtin autorizado | Positivo: **exit 0**. Alterações de caminho/chave/digest: **exit 10; 28 ocorrências cada**. Configuração builtin sem allowlists: **exit 10; 28 ocorrências**. |
| YARA: `scan --output-format json --recursive scripts/rules/yara-x/ox.yar .` | **Exit 0; `matches: []`.** Esse conjunto de regras não é um catálogo universal de malware. |
| Opengrep com os dois arquivos de regras, flags e ambiente autorizados | Pacote: **exit 0; zero ocorrências; `errors: []`**. Fixtures com/sem exclusão: **exit 1**, respectivamente 2 e 3 ocorrências esperadas, sem erros do scanner. |
| Chamadas restritas `link_errors`, `link_origins`, `parse`, `freshness`, `checked_artifact` e `checked_wayland_helpers` | Casos válidos aceitos e casos defeituosos rejeitados. O caminho literal com `./` também foi rejeitado. UID estrangeiro e `/tmp` mapeado não foram observados fisicamente. |
| Guardas desktop com metadados modelados | **192 casos**, sem divergências: permissões, tipos e UID 65534 indevidos rejeitados. Não comprova instalação do host ou GUI. |
| Preflight dos dois produtores | **8 colisões** rejeitadas com `FileExistsError`, antes de criação ou entrada no corpo. Não cobre os quatro consumidores defeituosos acima. |
| Seleção Cargo física e comparador com transporte em memória | Seletor: **exit 0**, 19 caminhos exatos. Comparador: positivo e mudanças externas/outputs com exit 0; demais mutações/falhas com **exit 1**, nos 29 casos. Integração física completa não executada. |
| Fixtures atuais de fronteira de fontes | Mutações usvg/asset alteraram o caminho correspondente; documentação externa não alterou o inventário. Raiz ausente, symlink e patch desconhecido foram rejeitados. Reservas de `prepare` e `report` preservaram concorrentes no modelo. Não comprovam durabilidade real. |
| Comparadores atuais de runtime e Rustfmt autorizado por stdin | Projeções vinculadas às fontes atuais; **120 verificações** de sufixos sem divergência. Runtime posterior, CRLF e ausência de newline permaneceram observáveis. Rustfmt teve **exit 0** nos fontes e controles executados; mutações de runtime continuaram distintas. Não prova replay histórico ou equivalência binária. |
| Binários PNG, shaping e renderer com os argumentos autorizados | **Exit 0**, respectivamente 3, 1 e 19 testes. O teste de custo não foi contado como gate temporal. |
| `renderer-integral-readonly`, dois métodos exatos | Positivos: **exit 0**, 20 comparações offscreen e 24 SVG/metadados. Seis controles negativos: **exit 101**, por referência ausente, truncada ou alterada. |
| `verify_origin.py <archive>` e `reobserve_origin.py <diretório de origem>` | Ambos **exit 0**: 15 membros do archive, 14 blobs e recomposição de 211 árvores/786 entradas. Comprovam consistência e recomposição locais, sem autenticação externa nova ou assinatura. |
| `bash scripts/checks/run.sh --root <pacote> --check opengrep --plan` | **Exit 0**; exclusão ancorada confirmada no argv. |
| `bash scripts/automate.sh plan --root <pacote> --scope complete` | **Exit 0**; os 24 checks legados estão presentes, acrescidos de `scripts-syntax` e `scripts-tests`. Não foi invocado `run`. |

A cobertura das **14 fases originais** permanece assim: ox/governance-tests têm observações focadas e lacunas históricas; Ruff e Audit têm observação nativa atual favorável; Clippy não foi executado; Deny tem conflitos estáticos; Gitleaks tem scan atual favorável e 167 coordenadas históricas não resolvidas; history continua limitado ao agregado; Opengrep tem scan atual favorável; OSV/Trivy/Grype têm correções visíveis no grafo, sem seus gates nativos; Bandit falha; malware tem scan atual favorável, mas a ocorrência original e sua remoção não ganham proveniência completa somente pela ausência atual do arquivo.

Em particular:

- As 94 ocorrências originais de links representam 84 pares distintos. Os dois links do README tiny-skia foram substituídos por URLs com revisão explícita. Os quatro snapshots íntegros passaram; os 88 literais das oito projeções conferem, sem comprovar integridade histórica integral.
- As 21 coordenadas de evidência F0 têm recorte documental de reabertura; isso não renova aceite funcional. As dez coordenadas FLUXO continuam sem material.
- Foram recomputadas as **28 linhas históricas Gitleaks fornecidas**, ligadas às duas fontes completas. As outras **167 linhas de 76 registros** permanecem sem observação suficiente. Os 22 campos adicionais de recibos e seus controles não substituem essas ocorrências originais.
- No grafo atual, `bytes` é 1.12.1, acima do reparo `>=1.11.1` do advisory fornecido; `rustybuzz` está ausente, com usvg usando harfrust. Há somente kurbo 0.11.3 e miniz_oxide 0.9.1. Essas observações não substituem os scans nativos pendentes.
- O objeto Cargo tem **310 bindings em vendor**, nenhum output gerado selecionado e nenhuma divergência de conteúdo sem explicação; sete divergências correspondem a projeções declaradas. Faltam a trilha do argv nativo e a execução integrada atual.
- A configuração prospectiva de contexto e os eventos não demonstram retrospectivamente todas as rodadas nem todos os controles efetivos da sessão. Read-only e aprovação `never` são observáveis; os demais requisitos não observáveis permanecem pendentes.

A retomada exige corrigir as não conformidades observadas, completar as revisões contextuais e os materiais ausentes, executar os gates e jornadas dependentes em ambiente autorizado e devolver tudo a uma nova validação qualificada. **Não há fundamento para declarar cobertura integral, renovar aprovações históricas ou encerrar o pedido.**