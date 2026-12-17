# Ox — Proposta final de SDD enterprise enxuto

**Status:** proposta para decisão e implementação autorizada pelo mantenedor  
**Data:** 2026-12-10  
**Escopo:** `AGENTS.md`, `sdd/`, `.codex/skills/` e integração com `scripts/`.

Substitui `sdd-ox-fluxo-consolidado.md`, `Ox_SDD_Enterprise_Enxuto.md` e os planos anteriores como referência de refatoração. Não é uma nova autoridade operacional nem autoriza alterações, commits, acesso ao auditor ou publicação. Após a implantação, as regras aprovadas ficam exclusivamente nas fontes canônicas; este documento não integra o contexto cotidiano dos agentes.

## 1. Objetivo e princípios

Entregar software correto, seguro, confiável, eficiente e sustentável, com o menor custo necessário de tokens, contexto, execução e intervenção humana. Qualidade enterprise diz respeito ao produto e à verificabilidade dos resultados, não ao volume de governança.

O pacote analisado apresenta sinais de desproporção: aproximadamente 13 de 23 registros ligados ao processo, workflow de 569 linhas, VARREDURA na revisão r24 ainda incompleta e cerca de 510 MB em 9.249 arquivos de evidência. Esses números não provam a proporção de tempo ou tokens gastos nem que todo o conteúdo está versionado. O ganho efetivo será medido, não presumido.

| Princípio | Consequência |
|---|---|
| Rigor proporcional ao risco | Verificar sempre o resultado pertinente; formalizar somente o necessário. |
| Uma regra, uma autoridade | Referências e alertas imediatos são permitidos; duas definições normativas não. |
| Uma informação, um registro | Não transcrever pedido, plano, matriz, logs ou conclusões em vários lugares. |
| Contexto sob demanda | Ler apenas o necessário e reutilizar material atual já disponível. |
| Automação antes de prosa | Ferramentas executam controles objetivos; agentes julgam intenção, contratos e comportamento. |
| Convergência | Todo ciclo tem limite; esgotamento não aprova. |
| Autonomia responsável | O agente escolhe a implementação dentro do escopo e das permissões; não reduz requisitos para concluir. |

## 2. Autoridades e constituição

| Fonte canônica | Responsabilidade |
|---|---|
| `AGENTS.md` | Entrada, descoberta, alerta de permissões, triagem resumida e comandos canônicos. |
| `sdd/constitution.md` | Políticas, precedência, requisitos inegociáveis e princípios de governança. |
| `sdd/workflow.md` | Contrato de execução: rotas, fases, papéis, gates, estados, convergência, evidências e permissões operacionais. |
| `sdd/project.md` | Escopo autorizado, fase atual, bloqueios e referências às decisões vigentes. |
| `sdd/specs/` | Requisitos e contratos duradouros. |
| ADRs | Decisões materiais, alternativas, motivos, consequências e gatilhos de revisão. |
| `sdd/tasks/` | Registro único, proporcional e escritor único, quando exigido. |
| `.codex/skills/` | Métodos técnicos reutilizáveis, nunca autoridade ou permissão. |
| Runner, `automation.json` e documentação de scripts | Seleção, configuração e execução de checks, resultados e diagnósticos. |
| `sdd/tools/` | Validação estrutural, matriz e integridade/identidade das evidências. |

Preservar a precedência atual e **POL-01 a POL-11 e RQ-01 a RQ-03**. POL-11 permanece integralmente intacta, inclusive vedação direta/indireta, alcance prévio, agentes e ferramentas, contato incidental e exceção única para commits explicitamente solicitados. A separação por instruções não constitui sandbox; nenhum perfil, ADR ou atalho amplia a exceção. Preservar autorização, execução e aceitação como controles distintos.

Alterações normativas necessárias, por ADR conforme a constituição vigente:

| Regra | Alteração e motivo |
|---|---|
| GOV-01, GOV-02 | Manter distribuição autocontida e contrato operacional único. Não criar autoridades paralelas. |
| GOV-03 | Retomada e invalidação seletiva por impacto; conservar observações históricas. |
| GOV-04 | Seleção contextual de skills, registro somente quando material na Completa; manutenção ordinária de catálogo dispensa ADR após aprovação desta mudança. Decisões materiais continuam exigindo ADR. |
| GOV-05 | Identidade e integridade dos inputs automatizadas e proporcionais; manter cinco estados e evidência atual. |
| GOV-06, GOV-07 | Preservar independência entre aceite de skill e de produto e escopo autorizado. |
| GOV-09 | Preservar pedido literal, escopo, restrições e ACs; dispensar prompt formal na Local. Na Completa, formalizar no próprio registro, sem criar cópia do pedido. |
| GOV-10 | Registro obrigatório na Completa, condicional na Local; quando existir, preservar escritor único e spec viva. |

Preservar a tabela que traduz termos subjetivos em condições observáveis, a validação pelo pedido original, a matriz REQ → D → T → AC gerada por ferramenta na Completa e a proibição de reduzir critérios para acomodar a implementação. Não remover ACs herdados por falta de evidência: marcar `UNVERIFIED` até verificação; exclusão só por decisão explícita de produto.

## 3. Triagem e rotas

Manter três rotas. Classificar por risco, impacto, reversibilidade e força do oráculo; tamanho do diff não decide.

| | Consulta | Local | Completa |
|---|---|---|---|
| Quando | Pergunta, diagnóstico ou status, sem modificar arquivos do projeto | Mudança delimitada, reversível, consumidores conhecidos, sem gatilho material da Completa | Impacto material, incerteza relevante, coordenação complexa ou gatilho de risco |
| Registro | Não | Só para rastreabilidade duradoura, requisito afetado, evidência necessária ou retomada | Obrigatório |
| Critérios | — | ACs curtos com método e esperado | REQ, ACs, escopo e restrições no registro |
| Plano | — | Implícito ou breve | Decisões D-n e itens T-n proporcionais; matriz automatizada |
| Checks | Diagnóstico autorizado, se pertinente | Rápido e controles específicos | Rápido durante execução; Padrão na entrega; Completo quando exigido |
| Aceite | — | Oráculo objetivo suficiente ou um verificador em contexto novo, se subjetivo/fraco | Verificador em contexto novo; revisão visual separada quando houver AC visual |
| Auditoria externa | Não | Não; reclassificar se necessário | Pelos gatilhos da §6 |

**Gatilhos da Completa:** mudança material de persistência, migração, concorrência, segurança, autorização, dependências, compatibilidade pública, recuperação, gates, integridade de evidência, governança, fronteiras arquiteturais ou coordenação entre componentes. Não confundir tocar um arquivo relacionado com alterar efetivamente seu contrato ou risco. Na dúvida material, usar Completa. Reclassificar antes do trabalho que depende do risco descoberto, reaproveitando contexto e evidências válidos.

Mesmo na Local, respeitar as políticas aplicáveis, atualizar a spec afetada, registrar o que RQ-01 exige em trabalho visual e conferir o pedido integral. Uma correção trivial sem registro formal informa critérios e resultado na resposta; não se cria arquivo apenas para duplicá-los. Se RQ-01 ou outra política exigir registro duradouro, conservar esse mínimo na fonte pertinente.

**Motivo:** tornar Local genuinamente leve sem criar uma quarta rota nem transformar baixo risco em ausência de verificação.

## 4. Fluxo único de cinco fases

| Fase | Saída mínima | Gate |
|---|---|---|
| 1. Entender | Pedido literal/referência, escopo autorizado, rota, restrições e critérios observáveis | Resolver ambiguidades que mudam materialmente o resultado antes do trabalho dependente. |
| 2. Especificar e planejar | Local: implícito ou breve. Completa: specs afetadas, REQ, D-n, T-n e testes no registro | Matriz da Completa gerada e validada; saída estrutural não comprova correção semântica. |
| 3. Implementar | Mudança incremental, testes pertinentes, documentação afetada | Preservar trabalho preexistente; verificar no momento útil, não depois de cada edição mecânica. |
| 4. Verificar | Estados por AC, evidências, cobertura do pedido original e limites | AC obrigatório aprovado ou inaplicável com justificativa; gates obrigatórios satisfeitos. |
| 5. Entregar | Resultado, checks efetivamente executados, estado, pendências e retomada | Regra de conclusão cumprida; autorização de commit/publicação continua separada. |

Não copiar specs no registro, matriz na prosa, saída bruta no parecer ou histórico no `project.md`. Uma referência estável basta quando o conteúdo pode ser recuperado de forma autorizada. Na Local, não criar seções para preencher `NOT APPLICABLE`.

Estados preservados: `APPROVED` (evidência suficiente), `REJECTED` (não conformidade observada), `UNVERIFIED` (sem observação), `INCONCLUSIVE` (observação insuficiente/conflitante), `NOT APPLICABLE` (inaplicabilidade justificada). Nenhum estado pendente equivale a aceite. Um check aprovado não prova atendimento integral do pedido. Se auditoria obrigatória estiver pendente, distinguir implementação e validação internas da conclusão definitiva conforme o workflow.

## 5. Convergência

| Controle inicial | Local | Completa |
|---|---:|---:|
| Rodadas de correção após primeira verificação | 2 | 3 |
| Rodadas consecutivas sem progresso | 1 | 2 |
| Reauditorias externas | — | 2 |

Uma rodada é um ciclo de correção e nova avaliação dos critérios afetados, não cada comando executado. Contam como progresso: reduzir pendência, resolver causa concreta ou obter evidência decisiva para um AC; não contam novos logs, regras, reescritas ou mudança de critérios para facilitar aprovação. Não reiniciar contadores por troca de agente, retomada de sessão ou reclassificação; conservar o histórico e aplicar o orçamento correspondente à rota.

Ao atingir o limite ou encontrar bloqueio externo, interromper o ciclo dependente, informar ACs pendentes, motivo e condição de retomada; estado `incompleta` ou `bloqueada`. Continuar trabalho independente somente no escopo autorizado e sem contornar o limite. Continuação além do orçamento exige decisão expressa do usuário. Preservar evidências e não rebaixar risco ou requisitos.

**Motivo:** impedir repetição improdutiva sem transformar limite de custo em aprovação artificial. Os números são parâmetros iniciais, revisáveis com dados de uso real.

## 6. Papéis, revisão e auditoria

| Papel | Local | Completa |
|---|---|---|
| Agente principal | Executa e avalia oráculos | Coordena e executa ou delega |
| Planejador, implementador e orquestrador separados | Não | Só quando especialização, paralelismo ou coordenação efetiva compensarem |
| Verificador em contexto novo | Um, se oráculo subjetivo/fraco ou revisão independente necessária | Obrigatório |
| Revisor visual separado | Não por padrão; verificador avalia visual quando necessário | Quando houver AC visual |
| Auditor externo | Não | Obrigatório pelos gatilhos abaixo |

Gatilhos de auditoria: alteração material de governança, permissões, segurança, integridade de evidência, gates, dados persistidos, migrações e fronteiras arquiteturais críticas. A classificação e o motivo ficam no registro. Tasks anteriores mantêm sua exigência original salvo decisão autorizada do mantenedor; não dispensar auditoria pendente retroativamente por conveniência.

O verificador recebe pedido literal, ACs e contratos vigentes, material atual autorizado, método/oráculo, resultados brutos ou estruturados pertinentes e limites de acesso. Não recebe conclusão persuasiva do implementador, planos narrativos, histórico irrelevante ou identidade de agentes. Pode obter informação técnica adicional necessária dentro do alcance permitido. Não modifica o produto nem repete a suíte mecanicamente: realiza observações independentes quando falta evidência ou quando o próprio oráculo exige independência. O agente que implementou não aprova por autodeclaração; na Local de baixo risco, oráculo determinístico adequado pode sustentar o aceite sem segundo agente, após conferir o pedido original.

Preservar RQ-01, DESIGN.md e verificação visual nativa de toda task visual; screenshot isolado não comprova comportamento. A origem, versão, superfície e adaptações exigidas por RQ-01 continuam registradas. Se revisor separado não for necessário, combinar avaliação técnica e visual no mesmo contexto novo. Acesso ao auditor e tratamento de contato incidental seguem exclusivamente POL-11. Independência de contexto não é isolamento técnico; adiar novo mecanismo até necessidade material ou requisito de independência efetiva. Se isolamento técnico for requisito de aceite, não declarar atendimento com mera instrução.

## 7. Qualidade enterprise orientada ao impacto

A tabela é um mapa de seleção de controles, não uma checklist obrigatória em toda task. Specs, constituição, DESIGN.md e ADRs continuam definindo as metas do produto; não inventar números de desempenho nem introduzir requisitos de nuvem incompatíveis com POL-02.

| Dimensão | Quando e como verificar |
|---|---|
| Correção e arquitetura | Requisitos, contratos, invariantes, testes de regressão e fronteiras de componentes afetados. |
| Segurança e privacidade | Autorizações, limites de acesso, entradas não confiáveis, segredos, dados transmitidos e dependências; verificações negativas pertinentes. |
| Persistência e recuperação | Integridade, migração, falha parcial, cancelamento, preservação de alterações e recuperação não destrutiva. |
| Concorrência e recursos | Corridas, sincronização, cancelamento, ciclo de vida, limites de memória/processos, quando aplicável. |
| Desempenho e responsividade | Benchmarks reproduzíveis no ambiente representativo, com baseline e métricas pertinentes (latência, CPU, RAM, frame time, startup). |
| UI e acessibilidade | RQ-01, DESIGN.md, renderização nativa, foco, teclado, legibilidade, estados de erro e comportamento interativo. |
| Compatibilidade e distribuição | Contratos públicos, formatos, versões, plataformas adotadas, licenças, inventário e verificações de release. |
| Manutenibilidade e observabilidade | Testabilidade, diagnósticos, métricas com origem/unidade/limites (POL-09), documentação afetada e dependências justificadas. |

Selecionar na triagem somente dimensões impactadas e vinculá-las aos ACs existentes ou à spec afetada. Na Completa, explicitar riscos relevantes e respectivos testes; na Local, não produzir análise de todas as dimensões. Nenhum scanner, cobertura numérica ou build isolado equivale a qualidade enterprise.

## 8. Evidência, identidade e retenção

Registrar uma única vez por AC: método, esperado, observado, estado, limites e referência ao resultado efetivamente produzido; comando/exit code quando aplicável. Relatórios do runner são referenciados ou importados automaticamente, não transcritos.

**Identidade e reutilização:** commit é referência histórica, não prova do estado de trabalho. Identificar inputs materiais efetivamente testados: base relevante, conteúdo rastreado (staged e unstaged quando material), arquivos não rastreados necessários, configuração, dependências/lockfile, toolchain, versão de ferramenta, ambiente e atualidade de bases quando influenciam o resultado. `git diff` isolado não basta. Não enumerar ou acessar material vedado para calcular identidade. Usar os mecanismos existentes de manifesto/hash, automatizados e limitados aos inputs autorizados; na Local, referência compacta à execução e identidade suficiente do escopo, sem tabela manual de hashes; na Completa, manifesto de inputs materiais. Não exigir commit para verificar.

Reutilizar resultado anterior somente se método, abrangência, oráculo, inputs materiais, condições de execução e atualidade ainda satisfazem o AC. Alteração de input reabre apenas ACs dependentes; se a dependência for incerta, revalidar o escopo pertinente. Nunca renovar hash antigo fingindo nova execução. Preservar observação histórica; hash prova integridade dos bytes, não veracidade. Evidência indisponível ou captura incompleta é declarada como tal.

| Artefato | Destino e retenção |
|---|---|
| Registro de task e manifesto necessário | Git, referências estruturadas; sem duplicar relatórios. |
| Bruto ordinário, stderr, JSON e capturas intermediárias | `.local/evidence/<ID>/`, fora do Git e da descoberta padrão, retenção inicial de 30 dias. |
| Dumps RGBA e temporários | Durante execução; preservar somente se material ao oráculo, baseline ou investigação. |
| Baselines, evidência irreproduzível, incidentes e auditorias críticas | Armazenamento durável autorizado, com integridade, acesso, retenção e referência definidos pela finalidade. PNG final pequeno pode ficar no Git se essencial. |
| Auditoria pendente ou retomada dependente | Fixar evidências necessárias até resolução e retenção aplicável; não descartar automaticamente. |

Orçamento inicial: 5 MiB de evidência versionada por task, somados. Excedente vai para armazenamento autorizado com referência, hash e justificativa; exceção motivada quando não houver alternativa adequada. Não confundir referência com preservação efetiva; assegurar acesso futuro aos artefatos exigidos. Integrar com a retenção já existente nos scripts, sem criar serviço de armazenamento novo. Dados sensíveis obedecem às políticas de acesso; não copiar material vedado.

Migração: inventariar o que está efetivamente versionado no alcance autorizado, preservar artefatos e referências críticas, adaptar validadores, testar recuperação e só então retirar bruto descartável da árvore versionada mediante autorização. Não reescrever histórico Git nem apagar exceções de scanners em massa. Perda histórica é registrada, não reconstruída ficticiamente.

**Motivo:** reduzir armazenamento, falsos positivos e tokens, sem invalidar observações por mudanças não relacionadas nem perder material necessário à prova.

## 9. Automação: três perfis no runner existente

Perfis propostos sobre `automate.sh` e `automation.json`, não uma nova CLI ou runner. Nomes/comandos concretos serão confirmados na implementação; manter `plan`/`run` e seleção existente. Perfil Completo não é sinônimo de rota Completa.

| Perfil | Uso | Seleção |
|---|---|---|
| Rápido (Quick) | Feedback incremental, Local | Somente checks afetados, sem Docker obrigatório; formato/diff, compilação, lint ou testes focados conforme superfície. |
| Padrão (Standard) | Entrega relevante, Completa, CI autorizado | Rápido mais testes suficientemente abrangentes e controles de segurança/dependências/governança pertinentes; ampliar pela análise de impacto. |
| Completo (Complete) | Marcos, releases e auditoria ampla | Receita integral vigente, operador e ambiente autorizados, incluindo condições específicas da verificação completa. |

| Superfície | Seleção típica |
|---|---|
| Rust | Formatação, análise estática e testes dos crates/caminhos afetados; suíte ampliada quando integração ou risco exigir. Evitar etapas de compilação redundantes sem cobertura adicional. |
| Python / Shell | Ruff, ShellCheck, sintaxe e testes pertinentes apenas à linguagem/superfície afetada. |
| Dependências | Cargo Deny e verificações complementares conforme impacto e validade das bases. |
| Documentação / SDD | Validadores e testes de contrato afetados; não disparar build Rust por edição exclusivamente documental. |
| Visual | Checks de código e verificação nativa; seleção de revisão conforme §6. |

Executar checks no momento útil, não a cada edição. Selecionar cobertura suficiente e reutilizar resultados conforme §8, inclusive entre perfis equivalentes. Não repetir mecanicamente Rápido no Padrão. Se check obrigatório faltar, registrar bloqueio ou lacuna e não aprovar AC que depende dele; sem instalação, rede, Docker ou ampliação de permissões automática. Preservar configuração vigente de toolchain, lockfile e offline.

Saída para agentes: uma linha por check com estado, duração e referência ao JSON/bruto; falhas, truncamento e erro de parser explícitos. Consultar detalhes apenas quando necessários. Preservar timeouts, cancelamento, publicação íntegra, locks, diagnósticos e `product_acceptance: false`. Simplificar apresentação e CLI Legacy somente quando custo e ausência de consumidores justificarem. Não impor meta arbitrária de linhas ao runner.

Manter catálogo atual nesta refatoração. Posteriormente consolidar ferramentas por cobertura, escopo, bases, configuração, achados e custo medidos: Cargo Audit/Cargo Deny, OSV/Trivy/Grype, Bandit/Ruff S. Geiger não é substituído por `forbid(unsafe_code)` próprio; Syft é útil em release; YARA-X e demais scanners dependem de ameaça e superfície. Não remover controles só por sobreposição aparente. Revisar baselines e exceções após migração; falso positivo presumido não é achado resolvido.

Gitleaks: usar interface suportada pela versão instalada (não introduzir o depreciado `gitleaks protect`); hook local apenas complementar, com gate independente ou CI autorizado e varredura periódica pertinente. Histórico somente por operador autorizado, sem acesso vedado ao auditor. Retirar arquivos da árvore não remove histórico nem revoga segredos; credenciais reais expostas exigem tratamento próprio.

## 10. Engenharia de contexto, AGENTS.md e skills

| Fonte | Leitura |
|---|---|
| AGENTS.md | Entrada conforme mecanismo real da CLI; preservar instruções aplicáveis de subdiretórios. |
| Constituição | Políticas aplicáveis antes de qualquer ação, em todas as rotas. Se material necessário não estiver conhecido, ler antes de decidir. |
| Workflow | Triagem canônica e seções pertinentes; Consulta não carrega fases de execução. |
| Project / spec / ADR | Escopo, estado e contratos pertinentes; não carregar todos os históricos. |
| Registro da task | Na retomada ou quando formalmente exigido; não reler outras tasks sem dependência concreta. |
| Skills e relatórios | Selecionar por necessidade; consultar detalhes apenas para decisão ou diagnóstico. |

Reutilizar contexto já carregado enquanto atual e suficiente; se houver compactação, mudança de autoridade ou dúvida de validade, recuperar somente o necessário. Delimitar alcance de ferramenta antes de busca/leitura; não fazer busca global para filtrar depois. Resumo de retomada usa o registro existente (estado, decisões, pendências e condição de retomada), não arquivo paralelo ou transcrição integral. Preservar limites de acesso em delegações.

Manter workflow com núcleo curto e seções sob demanda. Separar Git e papéis em anexos somente se a leitura real demonstrar redução de contexto sem navegação excessiva; por padrão, manter a organização existente. Se houver divisão, preservar GOV-02 mediante ADR, âncoras e contrato único. Metas indicativas: AGENTS ~40–60 linhas, núcleo diário ~150–200; não são gates, e não justificar perda de clareza ou garantias. Medir tokens efetivamente carregados.

### AGENTS.md — minuta condicionada à refatoração

```markdown
# Instruções operacionais — Ox

A [constituição](sdd/constitution.md) prevalece. Leia as políticas aplicáveis
antes de agir. Specs definem requisitos; project.md delimita o escopo vigente;
skills fornecem método. Instruções de subdiretórios seguem o SDD.

## Entrada

Consulta: pergunta ou diagnóstico sem alteração. Local: alteração delimitada
de baixo risco. Completa: risco material ou coordenação complexa.
A classificação canônica, os gatilhos e os limites estão na
[triagem do workflow](sdd/workflow.md#entrada-e-leitura-comum).
Leia somente as seções pertinentes e reutilize contexto atual.

## Permissões

Respeite POL-10 e POL-11, inclusive a vedação direta e indireta ao auditor,
a exceção única de commits explicitamente solicitados e a delimitação
prévia do alcance de ferramentas. A política Git está no workflow;
para Git autorizado, consulte a skill commit-governance.

## Verificação

Use os perfis Rápido e Padrão conforme o workflow e os comandos canônicos
em [scripts/README.md](scripts/README.md). Não repita checks ainda válidos.
Verificação completa segue sua receita e autorização próprias.
Trabalho visual segue RQ-01, DESIGN.md e o workflow.
Concluir somente com critérios e gates aplicáveis satisfeitos.
```

Ajustar âncoras e inserir atalhos de comandos Rápido/Padrão somente após a implementação real dos perfis; não inventar sintaxe ou fixar toolchain, caminhos absolutos, data de moratória ou contadores. Substituir `/home/rodrigo/...` por configuração de ambiente na receita canônica. Alertas críticos podem ser resumidos no AGENTS sem constituir segunda autoridade. Pergunta rotineira sobre `automate.sh` em commits deve virar padrão explícito aprovado na política Git, sem ampliar autorização; preservar a receita completa quando exigida.

### Skills

Catálogo canônico no workflow: descrição concisa, gatilho, escopo e resultado. Selecionar somente métodos pertinentes; não exigir pacotes de leitura, skill `prompt` para toda Local ou tabela de skills na Local. Na Completa, registrar apenas skills que influenciaram decisão/evidência. Evitar repetição de políticas do Ox e procedimentos já encapsulados pelo runner; revisar `commit-governance`, `design-review`, `design-system` e `prompt` nesse sentido. Preservar skills raras de alto impacto e roadmap (incluindo `agent-usage-accounting`, `code-knowledge-graph-engineering`, `tool-output-engineering`). Frequência não mede utilidade sozinha. Fusões/remoções só após leitura dos SKILL.md, comparação de cobertura e evidência de redundância; não criar skills durante a moratória, salvo exceção autorizada.

## 11. Templates e ferramentas do SDD

Usar dois formatos proporcionais no diretório existente, mantendo compatibilidade com registros históricos. Se a Local não precisar de registro, não criar template preenchido nem task vazia.

**Local (quando exigido):**

```markdown
# <ID> — <título>
Rota: Local | Estado: <estado> | Execução/identidade: <referência>

## Pedido e escopo
<pedido literal ou referência estável autorizada> | <restrições>

## Critérios
- AC-01: <condição> | <método> | <esperado>

## Verificação e entrega
| AC | Referência/observado | Estado e limites |
|---|---|---|
Pendências e retomada: <quando houver>
```

**Completa:**

```markdown
# <ID> — <título>
Rota: Completa | Estado: <estado> | Revisão: <n> | Specs: <refs>

## 1. Pedido, escopo e critérios
Pedido literal, restrições, riscos e ACs vinculados a REQ.
## 2. Especificação e plano
Refs de REQ; D-n (decisão/motivo); T-n (escopo/teste); matriz gerada.
## 3. Implementação
Mudanças relevantes, desvios e referências aos resultados.
## 4. Verificação
Manifesto, estados/observações por AC, cobertura integral, revisão e limites.
## 5. Entrega
Estado, auditoria quando exigida, pendências e condição de retomada.
```

Adaptar `validate.py` e `sddtask.py` somente para as mudanças necessárias: formatos, Local condicional, geração de matriz, identidade/evidências e retenção, contadores e estados. Ferramentas verificam o que é determinístico; não simular julgamento semântico. Importar relatórios por referência, sem registro duplicado. Testar compatibilidade com registros antigos, invalidação seletiva, inputs não commitados, perda de bruto, falhas de ferramenta e retomada. Não reinterpretar aceites históricos nem ocultar falhas preexistentes.

## 12. Implantação, moratória e medição

Executar como um pacote coerente autorizado por ADR curto, não como série de microtasks de governança. O pacote pode ter checkpoints técnicos e retomada; não exigir conclusão em uma sessão se houver bloqueio. Durante a transição, a regra vigente continua valendo até a ativação coordenada das novas autoridades, templates e ferramentas.

| Ordem | Entrega |
|---|---|
| 1 — P0 | ADR de proporcionalidade/convergência; estabelecer baseline disponível; interromper VARREDURA como incompleta, preservando pendências, causas e retomada. Não descartar requisitos sem decisão de produto. |
| 2 — P0 | Ajustar constituição nas GOV necessárias, workflow, rotas, papéis, limites e política de evidências; preservar POL-11 e RQs. |
| 3 — P0 | Templates e validadores compatíveis; testes das regras, identidade, migração e preservação histórica. |
| 4 — P0 | Perfil Rápido funcional no ambiente autorizado, saída compacta e seleção por superfície; ativar Padrão e manter Completo sem outro runner. |
| 5 — P0 | Atualizar AGENTS e project; conferir referências, catálogo e permissões. Inventariar e migrar bruto somente após os controles anteriores. |
| 6 — P1 | Validar o pacote com testes existentes e novos cenários, verificador em contexto novo e auditoria externa conforme política vigente para governança. Registrar lacunas; ativar apenas quando os gates aplicáveis forem cumpridos. |

**Moratória:** começa após aceite do pacote e tem como revisão inicial 2027-01-31 (se o aceite ocorrer depois, definir nova data pelo mantenedor). Suspender novas iniciativas de melhoria do processo: mudanças normativas, catálogo, agentes, runner e infraestrutura de governança. Permitir normalmente specs, ADRs de produto, tasks, evidências e estado do projeto, inclusive dentro de `sdd/`. Exceções para falha de segurança, dados, integridade, autorização ou bloqueio material do produto. Anotar atritos em backlog curto já existente ou único registro referenciado, sem abrir tasks de governança por ocorrência. A moratória não suspende correções críticas nem a documentação viva.

### Métricas e comparação mínima

| Métrica principal | Origem / interpretação |
|---|---|
| Tokens por tarefa aceita e contexto carregado | Logs disponíveis; distinguir input, output, cache, contexto atual e consumo acumulado (POL-09). |
| Tempo e custo por tarefa aceita | Medir tempo total, execução, espera humana e custo quando disponível. |
| Cobertura do pedido e regressões/falsos aceites | Avaliação independente e testes; qualidade não pode cair para reduzir custo. |
| Intervenções humanas e rodadas por rota | Registros e logs disponíveis; separar bloqueios externos. |
| Bytes de evidência versionada | Medir arquivos efetivamente rastreados por task, não `du` indiscriminado. |

Proporção de commits/tasks de produto e volume semanal são indicadores secundários, não gates de qualidade ou metas incentivando fragmentação. Usar histórico das últimas semanas como referência observacional, sem tratá-lo como comparação controlada. Fazer amostra pequena de tarefas equivalentes (trivial, visual, bug funcional, mudança material) no fluxo anterior e novo, quando possível: mesmo estado inicial, modelo/configuração, permissões, ambiente e oráculos; registrar diferenças e variabilidade. Sem framework novo ou série interminável de benchmarks. Se baseline não for recuperável, medir prospectivamente e declarar limitação. Indisponível não é zero; incluir esforço de tasks incompletas para não premiar abandono. Reavaliar ao final da moratória: procurar redução de custo com manutenção ou melhoria de qualidade, ajustar somente a rota que demonstrar problema. Não afirmar economia antes de medir.

## 13. Critérios de aceitação e escopo adiado

| AC | Verificação do pacote |
|---|---|
| AC-01 | Correção trivial Local sem registro/prompt formal/segundo agente/tabela manual de hashes; oráculo suficiente e pedido integral atendido. |
| AC-02 | Risco material descoberto reclassifica a task antes do trabalho dependente, preservando observações e orçamento consumido. |
| AC-03 | Completa mantém matriz, verificador independente e auditoria por gatilho; pendência obrigatória não vira conclusão definitiva. |
| AC-04 | Limite, falta de progresso ou bloqueio geram estado e retomada corretos; troca de agente não reinicia orçamento. |
| AC-05 | Cinco estados, POL-01–11, RQ-01–03, pedido original, permissões e escopo de ferramenta preservados; políticas aplicáveis conhecidas também na Local. |
| AC-06 | Identidade de inputs materiais inclui estado não commitado pertinente; mudança não relacionada não invalida AC; ausência de evidência não aprova. |
| AC-07 | Retenção e migração preservam artefatos críticos, referências e auditorias pendentes; bruto perdido é declarado. |
| AC-08 | Rápido seleciona superfície correta (documentação não dispara Rust); Padrão reutiliza checks válidos; falha/truncamento/indisponibilidade explícitos; `product_acceptance: false` preservado. |
| AC-09 | Testes de `sdd/tools/` e `scripts/` e validação histórica executados; divergências preexistentes documentadas, sem novas regressões ou reinterpretação histórica. |
| AC-10 | Uma autoridade por regra, AGENTS funcional, referências válidas, skills sob demanda, sem repetição obrigatória de informação. |
| AC-11 | Cenários representativos verificam controles enterprise impactados, inclusive RQ-01; não substituir comportamento por scanner aprovado. |
| AC-12 | Moratória permite documentação de produto; medição mínima disponível ou lacunas declaradas, sem afirmar ganhos não comprovados. |

Manter adiados: isolamento técnico adicional do auditor (salvo requisito material), adaptadores para outras CLIs, controlador de transferências, reescrita Bash/Rust, remoção ampla de scanners, fusões de skills, limpeza do histórico Git e novas camadas de protocolos. Reabrir apenas com necessidade concreta e evidência de benefício; decisões de acesso e isolamento respeitam POL-11.

**Limites desta proposta:** não houve execução da refatoração, validação funcional dos scripts, benchmark ou inspeção individual dos SKILL.md. Os limites numéricos são parâmetros iniciais de engenharia. A disponibilidade dos perfis e a sintaxe final dos comandos dependem da adaptação e teste do runner atual. Não modificar arquivos originais nem substituir a governança antes de autorização e aceite do pacote.

**Resultado pretendido:** especificação proporcional, implementação autônoma, evidência verificável, menos contexto e nenhum ciclo redundante sem justificativa. Após a implantação, voltar ao desenvolvimento do Ox; evoluir o SDD apenas quando problemas reais demonstrarem necessidade.
