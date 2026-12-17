**Parecer: REJECTED para o aceite integral.** Há caminhos de sobrescrita de evidências ainda presentes, além de critérios sem material suficiente para verificação. Não é possível declarar “100% corrigido e verificado”.

A análise usou somente o pacote autorizado e os métodos locais, sem rede, Git, GUI, subdelegação ou alterações na implementação.

**Não conformidades observadas**

- No [builder D14](/tmp/material-uifp_0vi/sdd/tasks/INTEGRACAO-D14-20261202/implementation/oxd14-build.py:153), `build-lock.diff` é gravado com `write_text`, após `cargo update`. Se esse destino já existir e os demais outputs permitirem prosseguir, seus bytes serão substituídos. A criação exclusiva aplicada em `run()` e `save()` não protege esse caminho.
- No [replay F0](/tmp/material-uifp_0vi/sdd/tasks/FECHAMENTO-F0-20261201/r3/verification/replay_renderer.py:51), logs determinísticos usam `open("wb")`; o [recibo final](/tmp/material-uifp_0vi/sdd/tasks/FECHAMENTO-F0-20261201/r3/verification/replay_renderer.py:97) também usa `write_text`. Uma nova execução pode substituir evidências anteriores.

São constatações estáticas de operações truncantes, contrárias à preservação exigida por POL-05/POL-08. Não executei esses caminhos nem observei perda efetiva nesta sessão. A retomada deve proteger todos os destinos de evidência, incluindo colisões anteriores e concorrentes, antes de executar filhos ou alterar inputs.

**Matriz pedido → critério → observação**

| Parte do pedido / AC | Estado | Observado, esperado e condição de retomada |
|---|---|---|
| Documentação e retomada — **AC-01** | **UNVERIFIED** | Não foram fornecidos o verificador de links, os documentos correspondentes e fixtures válidas/defeituosas. Falta observar origem histórica, rejeição de links reais inválidos e detecção de evidência alterada. |
| Dependências — **AC-02** | **INCONCLUSIVE** | A consistência local da origem de `iced_tiny_skia 0.14.0` foi confirmada. Faltam workspace, grafo efetivo, fontes completas e resultados atuais de Clippy estrito, Deny, Trivy, Grype e OSV. Não identifiquei, com este recorte, uma dependência impeditiva efetiva. |
| Ruff, Bandit e RustSec — **AC-03** | **INCONCLUSIVE** | Ruff passou nas 187 fontes. Bandit retornou 496 ocorrências. Os dois bindings de política disponíveis conferem; nenhuma das 23 fontes dos bindings estáticos foi entregue. Faltam recibo/revisão aplicável aos residuais, consumidor do gate e entradas RustSec. O exit do scanner isolado não determina o resultado desse consumidor. |
| Segurança e proveniência — **AC-04** | **INCONCLUSIVE** | Os dois alertas Gitleaks correspondem exatamente a SHA-256 dos arquivos Rust entregues; são falsos positivos comprovados neste recorte. Regras permaneceram intactas. History não foi executado; Opengrep e YARA não tinham runtime autorizado. A revisão contextual dos scripts revelou limites adicionais descritos abaixo. |
| Rastreabilidade e preservação nas 14 fases — **AC-05** | **REJECTED** | Há caminhos atuais capazes de substituir evidências, conforme os achados acima. As 19 preimagens nominadas nos três arquivos `originals.json` conferem, mas falta a correspondência completa ocorrência → correção/pendência → observação atual das 14 fases. Nenhuma aprovação histórica foi renovada. |
| SVG, renderer e comportamento nativo — **AC-06** | **INCONCLUSIVE** | Foram examinados fontes, métodos e origem local. Faltam assets, grafo completo, buffers raster, executáveis e medições/jornadas X11/Wayland para confirmar equivalência, perfil SVG e budgets. Código de um teste não comprova sua execução. |
| Integridade dos checks Cargo — **AC-07** | **INCONCLUSIVE** | `rust/inputs.json` contém 416 entradas, incluindo 315 em vendor, sem caminhos `/target/` ou `/outputs/`. Os dois arquivos Rust disponíveis conferem com seus valores. Faltam o seletor/consumidor efetivo, fixtures de mutação relevante/irrelevante e execução focal Machete em `snapshot/application`. |
| Exclusão ancorada Opengrep — **AC-08** | **UNVERIFIED** | As regras foram lidas, mas faltam o construtor do argv e runtime qualificado. Não foi possível observar a exclusão apenas de `application/vendor`, mantendo detecção em `application/vendorized` e `scripts/vendor`, sem erro do scanner. |
| Coleta completa estabilizada — **AC-09** | **UNVERIFIED** | Não foi entregue o recibo publicado de `run --scope complete`, seus resultados por check e vínculos de integridade durante a coleta. Os testes focais desta sessão não substituem essa execução. |

Nenhum AC recebeu `APPROVED` integral; nenhum foi considerado `NOT APPLICABLE`.

**Métodos, inputs e resultados efetivos**

Os inputs tiveram papéis distintos: fontes atuais como material julgado; testes entregues como oráculos sob revisão; preimagens como referências de comparação; políticas/baseline como configuração; archive e referências upstream como material de origem. Os pins foram recomputados, sem tratá-los como prova independente de autenticidade.

Nos comandos abaixo, `PYFILES` representa a lista expandida das 187 entradas `role=material` terminadas em `.py`. Ruff, Gitleaks e o ambiente Bandit foram os nominados em [tools.json](/tmp/material-uifp_0vi/tools.json).

| Comando/método executado | Exit efetivo | Resultado |
|---|---:|---|
| `ruff check --config scripts/config/native/ruff/ruff.toml --ignore-noqa --no-fix --no-cache --output-format json PYFILES` | **0** | Nenhuma ocorrência. |
| `/usr/bin/python3 -B -m bandit --quiet --configfile scripts/config/native/bandit/bandit.yaml --ini scripts/config/native/bandit/bandit.ini --ignore-nosec --baseline bandit-baseline-path-projection.json -f json PYFILES` | **1** | 496 ocorrências; nenhum erro de análise informado. |
| `gitleaks dir . --config scripts/config/native/gitleaks/gitleaks.toml --redact=100 --ignore-gitleaks-allow --exit-code 10 --report-format json --report-path -` | **10** | Dois alertas, ambos conferidos contra os bytes Rust locais. |
| `/usr/bin/python3 -B sdd/tasks/FECHAMENTO-F0-20261201/r3/origin/verify_origin.py sdd/tasks/FECHAMENTO-F0-20261201/r3/origin/iced_tiny_skia-0.14.0.crate` | **0** | Archive e bindings de 14 blobs conferem. |
| `/usr/bin/python3 -B sdd/tasks/FECHAMENTO-F0-20261201/r3/verification/reobserve_origin.py sdd/tasks/FECHAMENTO-F0-20261201/r3/origin` | **0** | 786 entradas e 211 árvores recompostas; dez dependências e features conferem com o índice local. |
| `/usr/bin/python3 -B sdd/tasks/VARREDURA-20261204/r4/f0/test_binary_paths.py BinaryCliTests.test_owned_temp_binary_with_private_root` | **1** | Erro no `setUp`: nenhum diretório temporário utilizável. Nenhuma assertion do caso foi alcançada. |
| Análises próprias com `/usr/bin/python3 -B -` | **0** | 192 fontes Python parseadas sem erro; 237 entradas do manifesto conferem; recomputação independente dos 14 bindings de origem confirmou os valores. |

Os wrappers de coleta dos scanners terminaram com exit 0 e preservaram os exits nativos indicados acima. O exit 0 das análises próprias significa que a inspeção terminou, incluindo a identificação da não conformidade.

**Cobertura e limites de segurança**

O Bandit reportou 290 B108, 107 B603, 66 B404 e 33 B607. Não aceitei esses residuais em bloco:

- Imports B404 e argv sem shell não demonstram, isoladamente, uma vulnerabilidade.
- Há mitigações estáticas concretas: `PATH` fixado nos processos gráficos privados, validação de ownership/permissões nos quatro novos guards de binário e criação exclusiva em partes do builder D14.
- Essas proteções não cobrem automaticamente outros consumidores. Por exemplo, [checked_artifact()](/tmp/material-uifp_0vi/sdd/tasks/FECHAMENTO-F0-20261201/r3/gui/run_native.py:39) verifica caminho e hash, mas não ownership/permissões do executável e de seus diretórios. A resistência a substituição concorrente permanece sem comprovação dinâmica.
- A projeção da baseline preserva exatamente o conteúdo original, alterando apenas o prefixo dos filenames. Isso não comprova a revisão das ocorrências atuais.

Os cinco testes entregues foram examinados como material crítico. Após o bloqueio da fixture focal, não tentei outro destino de escrita nem contornei a restrição. Os demais testes dependentes de filesystem ficaram sem execução.

A origem foi comprovada **quanto à consistência dos bytes locais**: archive, referências preservadas, blobs e árvores concordam. Isso não autentica externamente as respostas arquivadas nem verifica a assinatura do commit. A licença MIT está vinculada ao workspace upstream preservado; não está dentro do archive.

A saída extensa do Bandit sofreu truncamento na primeira apresentação. Uma captura posterior recuperou os 1.731.411 bytes completos, compactados sem perdas na memória da sessão. Não foi criado artefato persistente; a recuperação durável exige nova coleta autorizada dos comandos registrados.

**Requisito transversal sem AC próprio:** o retorno obrigatório ao fluxo análise → planejamento → execução → verificação, repetido após erros, não tem evidência admissível suficiente neste pacote. Permanece `UNVERIFIED` e também impede declarar conclusão integral. Este parecer devolve os achados e condições de retomada; o contrato do verificador veda corrigir a implementação nesta rodada.