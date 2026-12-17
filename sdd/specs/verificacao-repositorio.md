# Spec — Verificação do repositório

## O quê

Checks de governança, dependências e segurança com entradas identificadas, resolução de links históricos por origem comprovada e estados reais por fase.

## Por quê

Evitar que cópias de evidências sejam interpretadas como documentos movidos e impedir que correções de varredura ocultem falhas ou renovem aceitações históricas (POL-06, POL-08).

## Atores e cenários

| Cenário | Ator | Pré-condição | Ação | Resultado esperado |
|---|---|---|---|---|
| Snapshot relocado | executor | origem e bytes comprovados | verificar links | resolver pela origem e acusar destino inválido |
| Input alterado depois de fechamento | executor | task concluída | conferir evidência | sinalizar retomada sem reescrever hashes |
| Scanner sem entrada válida | mantenedor | base expirada ou fonte sem revisão | executar gate | bloquear com motivo e retomada |

Cenários rejeitados: ignorar diretórios históricos, suprimir regras genericamente, renovar hashes antigos, aceitar base expirada ou executar fora do escopo permitido.

## Requisitos

- REQ-01: interpretar origem explícita dos snapshots mantendo integridade e detecção de links reais inválidos.
- REQ-02: conferir dependências no escopo contratado sem exceções novas implícitas.
- REQ-03: exigir revisão e validade das entradas dos gates.
- REQ-04: preservar evidências e indicar impedimentos por achado.

- REQ-05: rastrear cada fase, suas ocorrências, preservação de inputs e condições de retomada.
- REQ-06: alinhar snapshots de checks Cargo aos inputs efetivamente consumidos pela aplicação, preservando integridade e o escopo integral dos scanners de segurança.
- REQ-07: ancorar a exclusão vigente de application/vendor do Opengrep na raiz explícita do snapshot, conservando a análise de pastas próprias homônimas.
- REQ-08: vincular o resultado de `run --scope complete` recebido do mantenedor aos inputs estabilizados da entrega corrigida.
- REQ-09: toda pendência de validação retorna à análise do pedido, recebe planejamento proporcional, execução, testes e nova validação qualificada antes do fechamento.

- REQ-10: explicar com documentação qualificada Ox/Toolbox a cadeia de origem dos relatórios, separando seleção, execução, streams, gates e composição.

- REQ-11: pesquisar a localização e a proveniência dos insumos solicitados nos documentos qualificados do Ox e dev_audit, distinguindo material disponível, recuperável e diagnóstico restrito sem evidência atual suficiente.

## Critérios de aceitação

- AC-01 → REQ-01: links históricos comprovados são resolvidos e defeitos detectados | método: testes focados de links e retomada | esperado: casos válidos passam e inválidos falham.
- AC-02 → REQ-02: dependências são reconciliadas com grafo e cobertura | método: Cargo e políticas de scanner | esperado: sucesso ou impedimento explícito.
- AC-03 → REQ-03: entradas inválidas bloqueiam execução | método: bindings e recibos | esperado: nenhuma aprovação por alteração automática de confiança.
- AC-04 → REQ-04: correções preservam evidências | método: análise individual dos achados | esperado: correção causal ou retomada verificável.

- AC-05 → REQ-05: cada fase tem estado e retomada rastreáveis | método: confronto de recortes autorizados e recibos | esperado: observação por fase e preservação explícita.
- AC-06 → REQ-02: a manutenção de dependências preserva perfil SVG, renderer e envelope nativo | método: fontes/grafo, testes de codec, buffers integrais e jornadas/matriz X11/Wayland | esperado: equivalência raster e budgets/comportamentos vigentes, com limites de observação declarados.
- AC-07 → REQ-06: snapshots de Machete/Geiger/Coverage correspondem ao consumo em application | método: fixtures de vendor, outputs, mutações relevantes e documentais, com Machete focal | esperado: entradas consumidas vinculadas à integridade, sem falha por documentos externos não consumidos.
- AC-08 → REQ-07: o padrão de exclusão do Opengrep conserva a fronteira canônica | método: fixture nativa com unsafe em application/vendor, application/vendorized e scripts/vendor | esperado: apenas application/vendor excluído, dois alvos próprios detectados e nenhum erro de scanner.
- AC-09 → REQ-08: o resultado de `run --scope complete` corresponde aos inputs estabilizados após as correções | método: conferir recibo público, resultados dos checks e vínculos de integridade | esperado: exit 0, nenhum finding ou check falho/bloqueado e nenhuma alteração de input durante a coleta.
- AC-10 → REQ-09: o fluxo incorpora as pendências da validação e repete análise, planejamento, execução, testes e nova validação antes do fechamento | método: conferir eventos factuais recortados, cobertura pedido → AC → observação e configuração de contexto de cada rodada, usando como oráculo o contrato de coordenação da validação do workflow | esperado: nenhuma pendência reparável encerrada por declaração, reenvio do mesmo resultado ou redução de critério; impedimento concreto mantém estado incompleto e condição verificável de retomada.

- AC-11 → REQ-10: a origem dos relatórios é explicada com documentação qualificada do Ox e da Toolbox, distinguindo seleção, execução, captura de stdout/stderr/exit, gates e composição dos resultados | método: confrontar documentos nominais e trechos técnicos pertinentes em tabela afirmação → fonte/localizador/hash | oráculo: contratos documentais atuais positivamente qualificados | esperado: cadeia e responsabilidades rastreáveis, diferenças entre fluxo documentado e observação original explicitadas, sem inferir execução do plano/código ou autenticar brutos indisponíveis.
- AC-12 → REQ-05: os 12 blobs autorizados são identificados e revalidados contra os pins e arquivos offline qualificados, com auxiliares e árvores contabilizados separadamente | método: conferir os 12 membros nominais, bytes/tamanhos/digests e recomposição pelos oráculos permitidos | oráculo: archive público autorizado e registros upstream preservados | esperado: 12 blobs sem omissão/substituição/duplicação, dois auxiliares e 211 objetos de árvore distinguidos, conclusão limitada à consistência local observada sem alegar nova aquisição ou autenticação externa.

- AC-13 → REQ-11: os insumos solicitados são pesquisados na documentação qualificada do Ox e de /home/rodrigo/Projetos/dev_audit, com localização, proveniência e limites explícitos | método: confrontar trechos nominais, metadados do consolidado publicado e receita da projeção com os objetos permitidos | oráculo: contratos documentais de publicação e retenção, manifesto preservado e bytes das fontes nominadas | esperado: distinguir recibo localizado, projeção recuperada e diagnósticos protegidos ainda sem recorte atual suficiente, sem presumir produção de extratos, execução completa nova ou ausência global.

- AC-14 → REQ-03: o helper shell dos testes de snapshots filtra o ambiente herdado e preserva a interface explícita do subprocesso | método: comparar fonte anterior e atual, inspecionar chamadores nominais e executar casos seguros com mock na fronteira subprocess.run | oráculo: contrato de support.environment e assertions independentes para ambiente, overrides, argv, captura, timeout, retorno e propagação de falha | esperado: entradas ambientes não selecionadas ausentes, HOME/TMPDIR e defaults previstos mantidos, overrides explícitos inclusive vazios preservados, chamada real explícita e nenhum nosec ou disposição implícita de B603.

## Estado atual

| AC | Estado | Decidido por (task) | Data |
|---|---|---|---|
| AC-01 | INCONCLUSIVE | [VARREDURA-20261204](../tasks/VARREDURA-20261204.md) | 2026-12-06 |
| AC-02 | UNVERIFIED | [VARREDURA-20261204](../tasks/VARREDURA-20261204.md) | 2026-12-06 |
| AC-03 | REJECTED | [VARREDURA-20261204](../tasks/VARREDURA-20261204.md) | 2026-12-06 |
| AC-04 | INCONCLUSIVE | [VARREDURA-20261204](../tasks/VARREDURA-20261204.md) | 2026-12-06 |
| AC-05 | UNVERIFIED | [VARREDURA-20261204](../tasks/VARREDURA-20261204.md) | 2026-12-06 |
| AC-06 | UNVERIFIED | [VARREDURA-20261204](../tasks/VARREDURA-20261204.md) | 2026-12-06 |
| AC-07 | UNVERIFIED | [VARREDURA-20261204](../tasks/VARREDURA-20261204.md) | 2026-12-06 |
| AC-08 | UNVERIFIED | [VARREDURA-20261204](../tasks/VARREDURA-20261204.md) | 2026-12-06 |
| AC-09 | UNVERIFIED | [VARREDURA-20261204](../tasks/VARREDURA-20261204.md) | 2026-12-06 |
| AC-10 | INCONCLUSIVE | [VARREDURA-20261204](../tasks/VARREDURA-20261204.md) | 2026-12-06 |
| AC-11 | APPROVED | [VARREDURA-20261204](../tasks/VARREDURA-20261204.md) | 2026-12-06 |
| AC-12 | UNVERIFIED | [VARREDURA-20261204](../tasks/VARREDURA-20261204.md) | 2026-12-06 |

| AC-13 | APPROVED | [VARREDURA-20261204](../tasks/VARREDURA-20261204.md) | 2026-12-06 |

| AC-14 | APPROVED | [VARREDURA-20261204](../tasks/VARREDURA-20261204.md) | 2026-12-06 |

## Limites e questões abertas

As notas por revisão abaixo conservam o estado observado em cada momento. A tabela de aceite reflete o parecer independente mais recente; execuções ou propostas históricas não o substituem.

Verificação completa pelo mantenedor; observações focadas não a substituem. Histórico real de segredos permanece reservado ao mantenedor por POL-11. A base RustSec foi renovada com autorização vigente; a revisão r2 distingue execução dos scanners, validação independente e limites de sandbox. Aceitações de risco permanecem as anteriores.

A revisão r2 conserva AC-01 somente nos 14 inputs originais inalterados da rodada qualificada 1 e aprova AC-03 na rodada 3. AC-05 registra divergência na projeção temporária OFL, com canônico intacto e inventário corretivo separado ainda sem novo aceite. Os demais limites são de observação independente, histórico/consumidores e envelope nativo; os checks da execução têm recibos próprios.

A revisão r3 aplicou correções e permanece incompleta para o run `ox-run-WUmzx48z`. A contagem informada pelo usuário foi reconciliada: 1175 grupos de terminal, pela chave regra/arquivo/linha, correspondem a 1481 ocorrências Ruff em 176 arquivos. Os 187 scripts operacionais conservaram seus paths e seus originais foram preservados byte a byte; a detecção de segredos continuou lendo as transcrições. Falhas por evidência desatualizada em tasks incompletas requerem retomada explícita; não justificam ampliar a tolerância reservada às tasks concluídas. AC-01/03/04/05 foram retomados como UNVERIFIED para a cobertura atual; AC-02/06 conservam os limites INCONCLUSIVE da r2. As observações anteriores estão preservadas no registro, sem novo aceite da r3.

AC-03 foi retomado como UNVERIFIED na r3 pela alteração de configuração e fontes; AC-07/08 são novos e ainda sem aceite independente. As correções de snapshots Cargo e da raiz Opengrep passaram na execução focal. A CLI independente não iniciou por restrição de filesystem; a tentativa de iniciar fora desse sandbox foi cancelada durante a aprovação e não foi repetida. O pacote preparado não equivale a observação. A extensão de T-12 inclui onze scripts adicionais encontrados por Bandit, preservando os originais antes de qualquer correção.

A coleta final sobre 227 fontes Python registrou Ruff/Opengrep com zero achados; Gitleaks/YARA também passaram nos arquivos e transcrições do recorte. Bandit registrou 485 ocorrências (279 MEDIUM e 206 LOW), nenhuma HIGH e nenhum erro, com baseline preservada. Os limites por ocorrência, quatro diagnósticos protegidos de governança, sete inputs FLUXO de origem não qualificada, archive ausente e retomada da observação independente permanecem no registro.

A revisão r4 retomou análise e planejamento a pedido do usuário. A matriz nominal passou antes dos lotes. Foram corrigidas 20 fontes, abrangendo builder e segunda fase D14, quatro probes de binário, cinco leitores/probes F0 e nove patches de candidato. As contraprovas detectaram os defeitos nos originais preservados. Testes de implementação e uma reobservação Rust/raster passaram. A coleta focal de 689 inputs, incluindo 232 Python, devolveu três ocorrências Ruff nos testes à correção. Após o ajuste e repetição dos 19 testes D14 e Ruff configurado, a segunda coleta de 718 inputs terminou sem drift e com Ruff, Opengrep e YARA passando. Bandit manteve 501 ocorrências contextuais e Gitleaks manteve dois hashes de fontes no manifesto.

A rodada independente r4 terminou REJECTED. Foram observados caminhos truncantes no diff do builder e nos logs/recibo do replay. O verificador executou Ruff/Bandit em 187 fontes, com 496 ocorrências Bandit, e comprovou os dois falsos positivos Gitleaks. Esse alcance não aprova as 501 ocorrências do corpus de execução nem os demais ACs. A coleta GUI da execução passou em X11 e nas jornadas, mas uma célula Wayland violou o orçamento e segue em diagnóstico, com o resultado falho preservado. A r5 retomou análise e planejamento, acrescentou AC-10 para o ciclo obrigatório e passou na matriz nominal antes de atribuir os reparos. AC-09 continua dependente do run estabilizado recebido do mantenedor.

A rodada independente r5 terminou REJECTED: snapshot D14 omite usvg consumido, auxiliares Wayland sem binding/controles e exec manual no teste. Bandit519 continua pendente; dois hashes Machete foram comprovados, e vinte locais de recibos ainda precisam de julgamento. AC-08 foi observado e aprovado com exclusão/controle nativos. Os demais ACs retornaram à análise e planejamento r6, sem renovar aceitações nem reduzir critérios.

A rodada independente r6 terminou REJECTED:540 achados Bandit confirmados e inventário final Cargo sem detecção de novos caminhos. Os22locais Gitleaks e controles passaram; AC-04 permanece inconclusivo pelas195 linhas originais/history. Passaram3 PNG,1 shaping e19 renderer, sem equivalência dos dois buffers integrais ou GUI independente. AC-08 aprovado no recorte. O parecer e seus limites estão preservados; r7 retoma análise/plano antes de execução, sem alterar critérios.

A execução r7 corrigiu inventário final Cargo, chamadas desktop e fronteiras de toolchain/recibos dos runners, com contraprovas preservadas. Foram preparados oráculos readonly RustSec, Machete e comparação integral raster; a segunda medição nativa atingiu12/12células, mas a amostragem detectou compilação concorrente. Esses dados são execução, não novo aceite. Naquela etapa a sessão independente r7 ainda estava em execução; os resultados seguintes estão registrados abaixo, preservando a distinção entre execução e aceite.

O parecer independente r7 terminou REJECTED por doze runners com recibos truncantes e snapshots/preparação incompletos para cinco forks. Audit, Machete, ShellCheck e comparações integrais raster passaram no recorte. O Bandit relativo564 foi preservado; diagnóstico com mesmos260inputs demonstrou517 com paths absolutos e47diferenças da forma da baseline. Nenhuma disposição de segurança foi inferida. R8 inicia análise/plano/matriz antes das correções; os estados da tabela refletem o parecer r7.

Na execução r8, as reservas dos doze runners e as fronteiras dos cinco forks/nove assets passaram nas contraprovas nominais. Init e coverage-report receberam preservação de destinos, com equivalência JSON de stdout qualificada em crate original mínima. Um grafo técnico atual permite observar Cargo Deny bans/sources em contexto readonly, sem substituir geração do grafo, licenças ou demais gates. Os dois rustfmt receberam binding do sucessor atual e contraprovas; a nova sessão independente r8 está em execução, sem alterar os estados independentes acima. A coleta focal r8 preservou523alertas Bandit (nenhum B607/alto/erro) e quatro scanners sem ocorrências, com266fontes Python vinculadas ao pacote e zero drift.

O parecer r8 terminou REJECTED: confirmou 523 ocorrências Bandit sob argv absoluto, sem revisão contextual integral, e identificou limite causal no corte após o primeiro cfg(test). Deny readonly saiu 0 com erros internos Cargo/índice; o gate oficial já recusa esse formato, sem mudança de política. AC-04 retornou a INCONCLUSIVE pelos materiais históricos ausentes; os demais estados vigentes estão na tabela. A r9 reabriu análise, plano e matriz antes de atribuir controles e antes da correção dependente dos sufixos nominais.

A execução r9 restringiu a exclusão a seis bindings de sufixos exatos no EOF, preservando runtime posterior e terminadores. Testes locais e contraprovas passaram; o aceite depende da nova observação independente. Deny passou no ambiente local qualificado, mas o transporte readonly sem cache mantém limitação concreta e não recebe classificação de gate limpo. Nove comparações literais de manifest_path têm material contextual próprio para julgamento, sem disposição coletiva do Bandit.

A coleta r9 observou 525 ocorrências Bandit em 269 fontes Python, sem altas/erros; os dois acréscimos vêm de diretórios temporários das fixtures novas. Quatro scanners passaram e os nomes/hashes coincidem com o pacote entregue à sessão independente em execução. Esses resultados não alteram os estados de aceite acima.

O parecer r9 terminou REJECTED, confirmou Bandit525 e o reparo do comparador, mas demonstrou sobrescrita nos quatro consumidores r5 e falha de filho ignorada no init do backend. AC-02/04/05 retornaram a REJECTED; a interpretação estática Deny será confrontada com o grafo efetivo e gates locais, sem alterar o parecer preservado. R10 iniciou análise e planejamento, antes de implementação e matriz.

R10 executou os reparos de preservação e propagação com testes focais e contraprovas, incluindo os próprios métodos de transporte, após os gates de matriz. A seleção efetiva Deny não reproduziu os conflitos estáticos do universo metadata. Materiais contextuais adicionais não atribuem disposição coletiva ao Bandit nem substituem a validação independente. A primeira tentativa da janela nativa parou por quota antes de qualquer medida válida. A sucessora passou nas12células e jornadas com32inputs estáveis e zero compilação nas280amostras, sem promessa de exclusividade universal ou aceite independente. A coleta conjunta sucessora, após corrigir uma cópia intermediária pelo mesmo ciclo, observou2885arquivos/290Python sem drift: Ruff/Gitleaks/Opengrep/YARA0 e Bandit532, sem alta/erro. Esses resultados não aprovam as ocorrências contextuais nem substituem nova validação. Os estados acima continuam os do parecer r9.

O parecer r10 terminou REJECTED e confirmou532ocorrências Bandit, os reparos modelados e174/195coordenadas Gitleaks. Individualizou88imports e50comparações lexicais, sem autorização para baseline;279B108+115B603 permanecem inconclusivos. AC02 passou a UNVERIFIED após discriminar universo e grafo efetivo, AC04/05 a INCONCLUSIVE e AC06 a UNVERIFIED por ausência de GUI independente. Foram apontados JSON de cobertura aceito sem qualificação e contagem de aplicação inconsistente no manifesto. R11 reabre análise e planejamento antes de qualquer correção dependente.

R11 passou pela matriz antes das atribuições. O contrato de inventário deriva conjuntos distintos de consumo/configuração/referência/entrega, com nove métodos e Ruff focal0. O parser de cobertura passou18métodos com contraprova31falhas. O adendo de preservação dos dois destinos de summarize passou cinco métodos e as18regressões sobre o sucessor, mantendo os estágios anteriores por bytes; a coleta conjunta e nova sessão independente permanecem pendentes. Controles contextuais novos de14alocações/29chamadas guardadas delimitam premissas sem alterar baseline ou os critérios de aceite.

A coleta r11 confirmou3156arquivos/307Python sem drift e mesma lista/hash da entrega: quatro scanners0 e Bandit535 (329médias/206baixas,sem alta/erro). Três alertas adicionais são de fontes novas de teste/execução; nenhuma baseline ou disposição coletiva foi alterada. A sessão independente r11 ainda não começou e os estados vigentes permanecem os do parecer r10.

A primeira preparação r11 recusou a equivalência indevida entre414bindingsRust e414consumidos: são409comuns,cinco exclusivos de cada lado,419na união. Após retorno à análise/plano/matriz, o checador sucessor explicita as diferenças e as configurações, com13métodos e Ruff0; a coleta sucessora ainda precederá a selagem. Não houve nova sessão com a tentativa abortada.

A coleta sucessora r11 confirmou3189arquivos/307Python, identidade exata ao inventário sucessor e nenhum drift. Ruff/Gitleaks/Opengrep/YARA0; as535coordenadas Bandit não mudaram. A primeira coleta e a preparação recusada continuam preservadas, sem aceite antecipado.

O parecer r11 terminou REJECTED, com535Bandit e estados inalterados da tabela: somenteAC08APPROVED. Os reparos de cobertura/inventário e43sites contextuais tiveram observações favoráveis delimitadas, sem autenticar todos os efeitos/ambientes. Instruções automáticas/catalogskills foram relatados; não há certificação de contexto exclusivamente composto pelo pacote nem relato de acesso vedado. R12 retorna integralmente à análise/plano para21campos positivos ainda ausentes, argv efetivo Machete e qualificação de contexto, preservando critérios/requisitos gerenciados.

R12 executou T73/T74 após matriz0:21linhas derivadas de oito fontes positivas e dois eventos nativos cwd/argv com controles delimitados. Os três manifests não foram abertos; correspondência de linha e trace seletivo não autenticam documentos inteiros nem todos os efeitos. T75 prepara nova observação por categorias do contexto sem contornar controles gerenciados. Resultados próprios e tentativas permanecem separados dos materiais do próximo verificador; sem novo aceite.

Coleta r12:3374arquivos/309Python exatos no inventário congelado, quatro scanners0 e Bandit535, mesmas coordenadas r11, sem drift ou alerta nos dois métodos novos. A falha permanece vigente e requer observação independente; coleta própria não encerra critério.

R12 foi interrompida como INCONCLUSIVE por categoria de contexto excluída, sem testes/scanners; leituras iniciais tiveram saída truncada. R13 retorna à análise/plano de um único controle sem pacote/arquivos/ferramentas para discriminar reprodução categorial, preservando requisitos gerenciados e todas as pendências substantivas. Diagnóstico não aprova ACs nem certifica exclusividade; repetição impede validação dependente até ambiente qualificado.

T76 não reproduziu a categoria em sessão sem pacote, arquivos ou ferramentas. O resultado é autorrelato categorial acompanhado de envelopes mínimos, não prova de origem/exclusividade; exige QA positivo da geração de bootstrap e novo planejamento antes de validação substantiva. Nenhum AC recebe aceite por esse diagnóstico.

R13 T78/T79 executados após novas matrizes: bootstrap positivo sem ancestralidade, origem integral/ACs preservados, helper puro vinculado a11fontes e rejeição de colisões, com8+14testes e Ruff0. QA candidato313Python preserva309 anteriores e oito controles negativos de schemas. Metadados técnicos e fatos categoriais atuais substituem cabeçalhos herdados/narrativa incerta; lacunas históricas permanecem. Coleta/selagem/aceite independentes ainda pendentes.

Coleta final R13:3582arquivos/313Python,309anteriores byte-idênticos, quatro scanners0 e535Bandit com coordenadas idênticas, sem drift. Falha vigente e limites substanciais preservados; pacote final e nova sessão somente após QA.

R13 terminouREJECTED, com535Bandit e integração/gates/processo ainda incompletos;195coordenadas Gitleaks e12blobs+2aux/211árvores foram reobservados, com limites. O parecer apontou falta de explicação/documentação Toolbox no pedido. R14 incorporaREQ10/AC11 eAC12 explícito, preserva achados/aceites históricos e planeja fontes documentais positivas e contratos de viabilidade nativa antes de qualquer nova execução.

A r14 observou AC08/11/12 APPROVED nos inputs preservados; AC03 REJECTED535Bandit,AC02/09UNVERIFIED e demaisINCONCLUSIVE. AC10 teve observação dependente de contexto interrompida sem categoria/fonte declarada. Nenhum novo requisito omitido ou defeito de implementação reproduzível foi identificado. R15 retoma análise/plano para condições materiais de retomada, sem repetir uma sessão idêntica ou reduzir gates. O recorte publicado r3 registra26checks/aggregate2 e drift, não sucesso atual.


R16 retoma o fluxo após novo recibo do mantenedor, `ox-run-qCD9L5Gl`, de 2026-12-06:24checks da interface legada, agregado1, falhas em ox/governance-tests/Bandit. Os107links de cópias históricas, três asserts de diagnóstico de symlink e535Bandit foram individualizados; diagnósticos protegidos permanecem somente em agregado. Correções locais, contraprovas e nova validação estão em andamento. A tabela conserva a última observação independente r14 e não recebe aceite a partir dos testes próprios ou do recibo publicado.


R17 retoma análise/plano após a triagem específica de importações: BR-01/02 receberam observação favorável, BR-03 permaneceu UNVERIFIED e a observação dependente de contexto foi interrompida sem fonte/categoria declarada. Não houve repin. O novo pacote combina o gate real com transporte NUL modelado e explicitamente limitado, as correções de106links, o diagnóstico de symlink e a proposta restrita de digest do teste. A projeção histórica291bytes segue ausente. A matriz de12AC permanece íntegra, sem aprovação global por subgate.


R18 promoveu somente a baseline B404 e os pins especificamente julgados suficientes na rodada r17. A coleta nominal atual registra445ocorrências, preservando329B108/116B603. Os107links passaram após integrar a projeção291 byte-exata; duas exceções Gitleaks específicas aguardam julgamento próprio. A tabela corrente registra o escopo focado r17 (AC01/03/10INCONCLUSIVE e demaisUNVERIFIED); os aceites r14 permanecem históricos, sem renovação automática. Novo pacote positivo foi selado para Gitleaks e a referência recuperada.

A revisão r20 responde ao parecer focado r18: GC-01/03 e LC-01 aprovados; identidade bruta da política permanece inconclusiva. A nova rodada deve observar TOML integral qualificado, candidato mínimo de ambiente e pesquisa documental gerenciada por REQ-11/AC-13. Nenhuma promoção dependente ocorreu; os critérios anteriores preservam seus textos e histórico.

A revisão r21 incorpora o parecer r20: políticas brutas e fonte de ambiente exatas tecnicamente suficientes para promoção restrita, AC-11/13 aprovados no escopo documental e AC-14 acrescentado para o comportamento antes implícito. A entrega aplicada exige coleta nominal estável e nova observação; nenhuma aprovação integral foi emitida.

T-103 aplicado após matriz r21: política e fonte nos hashes julgados; apenas o pin específico mudou, baseline preservada. A aprovação integral continua pendente de coleta e nova observação.

A coleta r21 sobre4361arquivos/317Python concluiu sem drift; quatro scanners retornaram zero e Bandit conservou445achados, com um deslocamento esperado de coordenada do harness. Isso é observação focal da execução, não complete. O pacote aplicado de531arquivos e quatorze critérios aguarda retorno novo; novos artefatos retidos depois da coleta têm escopo separado.

R22 corrige a representação do inventário retido, após oito alertas Gitleaks somente nessa cópia:4361pares preservados como rows, método e campos mantidos, roundtrip exato do bruto654519bytes. Nenhuma exceção/política/fonte ou pacote r21 mudou. O scanner posterior e julgamento aplicável continuam pendentes; o hash bruto histórico não foi renovado.

A contraprova posterior r22 revalidou o roundtrip e executou Gitleaks em115artefatos/documentos positivos, zeroachados/exit0, sem Python novo ou drift. Observação independente própria da representação permanece pendente, sem substituir a rodada r21 ativa.

A observação primária aplicada r21 terminou: AC-03 REJECTED pelos445Bandit no recorte317Python; AC-11/13/14 APPROVED nos limites documental e mock; AC-01/04/10 INCONCLUSIVE, demais UNVERIFIED. O julgamento estreito da representação r22 não renova essa tabela integral.

R23 corrige fragilidades delimitadas do reconstrutor identificadas na prova estreita: bytes e pins externos obrigatórios, parsing duplicado/tipos/schema estritos, comparação textual e ValueError inclusive em -O. Método anterior, inventários, scanner e tabela aplicada primária r21 permanecem; o sucessor aguarda nova observação em fronteira de leitura nominada explícita. As condições por critério constam de r23/conditions.md na task.

Em2026-12-07 a prova estreita r23 aprovou RF-01–04 e procedimento: reconstrução independente654519bytes/4361pares, nativoGitleaks10/oito→0/zero, contrato normal/-O e controles próprios semI/O. Nenhuma nova correção local foi apontada nesse recorte. A tabela primária aplicada r21 e as condições de cobertura integral permanecem; esta aprovação não declara100%.


R24 retoma as falhas de `ox`, `governance-tests` e `bandit` em `ox-run-eVMVOoQr`, preservando os quatorze critérios. GE-01 aprovou a seleção explícita de ambiente; os bytes e seu único pin foram promovidos e os sete métodos nativos Gitleaks passaram em projeção nominal estável. GP-01 aprovou a mensagem específica de falha de governança; a aplicação passou nas verificações focais e de streams reais. Nenhum desses resultados identifica a causa dos nove registros ou do stderr original, e a disponibilidade local do scanner não prova a disponibilidade no ambiente perdido.

BA-01 aprovou os 13 B108 contextuais, mas BA-02 rejeitou ausência de fonte revisada antes do comando nativo. O reparo candidato declara a coorte obrigatória Bandit separadamente dos pins opcionais, exige presença/hash e valida o schema, mantendo projeções legítimas e a baseline atual até nova observação. Não haverá disposição coletiva dos 445 achados históricos.

AR-01/02 foram aprovados no recorte de preservação e qualificação nominal. AR-03 permanece rejeitado como conjunto: 21 ocorrências adequadas, uma rejeitada e sete inconclusivas. AR-04 exige preflight dos destinos de recording; CR-01 exige tipo str exato para nomes. Os candidatos corretivos e contraprovas preservam os originais e não executam corpus histórico. Os pareceres, limites de contexto e retornos ao fluxo estão registrados na task. A aprovação integral permanece pendente; aceites históricos não são renovados por subgates.
