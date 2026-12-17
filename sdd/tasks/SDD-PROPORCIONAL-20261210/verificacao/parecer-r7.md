**Parecer: INCONCLUSIVE — aceite impedido.** Há observação suficiente para 10 ACs e evidência parcial para 11. Não foi demonstrada cobertura integral do pedido; este parecer não sustenta conclusão nem ativação da nova governança.

A avaliação usou somente caminhos relativos do pacote, sem edição, rede, histórico Git ou execução de scripts históricos. A skill `material/.codex/skills/software-testing/SKILL.md` orientou a avaliação dos oráculos. Testes que criam arquivos não foram executados, conforme a restrição do ambiente somente leitura.

**Inputs e métodos**

| Papel | Inputs |
|---|---|
| Pedido e oráculo de aceite | `PEDIDO.md`, `CRITERIOS.md`, `CONTRATO.md`, `LIMITES.md` e `material/Ox_SDD_Proposta_Final.md` |
| Material julgado | Autoridades, templates, validadores, runner, testes e configurações em `material/` |
| Oráculos de comparação | Pré-imagens autorizadas, `material/bases-revisadas/` e `insumos/ac07/validador-HEAD/` |
| Entregáveis de evidência | `insumos/ac07/inventory.json`, `recovery-sample.json` e os 25 pares de arquivos fornecidos |
| Declarações, sem comprovação independente de origem | `REPRESENTACOES.tsv` e atestados dos AC-09 e AC-10 |

As 36 representações correspondem aos respectivos `sha256_entregue`. O `sha256_original` foi tratado como declaração do pacote, sem confundi-lo com o hash da representação.

**Matriz pedido → critério → observação**

| Pedido / requisito | AC | Estado | Observado, esperado e lacuna |
|---|---|---|---|
| REQ-01: Local proporcional | AC-01 | INCONCLUSIVE | Workflow dispensa registro, prompt formal, segundo agente e tabela manual nos casos previstos. A observação Local em memória passou; o caso do validador sobre repositório sem registro não foi executado. |
| REQ-01: reclassificação por risco | AC-02 | APPROVED | Regra explícita exige reclassificação antes do trabalho dependente e conserva evidência e orçamento consumido. Contadores não reiniciam por reclassificação ou troca de contexto. |
| REQ-02: Completa e matriz | AC-03 | APPROVED | Matriz real gerada com exit 0. Caso independente em memória confirmou matriz do formato 2 e plano coerente. Workflow mantém verificação independente, auditoria por gatilho e distinção da conclusão definitiva. |
| REQ-03: convergência | AC-04 | APPROVED | Oito casos em memória cobriram os limites das duas rotas, excesso sem autorização, continuação suficiente e excesso além da continuação. Resultado correspondeu ao esperado. Interrupção e retomada estão normatizadas. |
| REQ-04: políticas e fronteiras | AC-05 | APPROVED | Os 14 blocos POL/RQ são byte-idênticos às pré-imagens. Removidos da comparação os GOV autorizados, o restante da constituição também é byte-idêntico. Cinco estados e limites pertinentes estão preservados no workflow. |
| REQ-05: identidade e invalidação seletiva | AC-06 | INCONCLUSIVE | Código e testes contemplam bytes não commitados, dependências por AC e `unavailable`. Não executei os cenários com alteração real de input e remoção do bruto. |
| REQ-06: preservação e recuperação | AC-07 | INCONCLUSIVE | Os 25 pares fornecidos coincidem entre si e com os hashes e tamanhos do manifesto. Inventário registra 9.259 arquivos, todos mantidos, sem candidatos à retirada. Isso respeita Q-6/Q-7, mas não recompõe a baseline intermediária ausente nem comprova equivalência histórica integral. |
| REQ-07: perfis e reuso | AC-08 | INCONCLUSIVE | Planos reais de `quick` e `standard` para documentação passaram e selecionaram os controles esperados. Reuso, saída de execução, falhas e retenção não foram exercitados. |
| REQ-08: ausência de regressão | AC-09 | INCONCLUSIVE | Passaram 19 testes de instruções. Validação global produziu somente os `missing` atestados. Comparação autorizada com o validador anterior preservou saídas e exits em 17 registros. Faltam execução das suítes completas pertinentes e comparação histórica antes/depois suficiente. |
| REQ-09: autoridade e referências | AC-10 | APPROVED | Testes de rotas, autoridade e anti-duplicação passaram. Conferidos 566 links fora de blocos de código em 83 documentos: 493 destinos presentes e 73 referências cobertas pelo atestado autorizado; nenhuma âncora inválida observada. |
| REQ-10: qualidade por impacto | AC-11 | INCONCLUSIVE | Teste de seleção de controles por impacto passou; RQ-01 e verificação nativa permanecem exigidos. A execução real do `quick` e os cenários de execução de `test_profiles.py` ficaram sem observação. |
| REQ-11: moratória e medição | AC-12 | APPROVED | ADR contém início condicionado ao aceite, revisão em 2027-01-31, exceções e permissão para documentação de produto. Métricas distinguem medição, estimativa e indisponibilidade; seis identidades atuais conferem, com a ressalva da representação de `project.md`. |
| REQ-12: Git sem ampliação | AC-13 | APPROVED | Inspeção e testes confirmaram padrão futuro sem pergunta rotineira, receita integral somente mediante pedido explícito e preservação das condições de autorização e conclusão. |
| REQ-13: transição | AC-14 | APPROVED | Teste passou. Entrada alcança GOV-11; projeto registra ativação pendente; contrato anterior continua vigente em todas as rotas, inclusive Consulta, Local e commits. |
| REQ-14: gates de scanner | AC-15 | INCONCLUSIVE | Guarda simulado conferiu 215 fontes e duas políticas, sem divergências. As 495 entradas adicionadas à baseline são de scripts históricos e seus trechos correspondem às fontes atuais. A comparação estrutural foi parcial; não estabeleci disposição individual suficiente e ausência de toda ocorrência nova. |
| REQ-05: fechamento e retenção | AC-16 | INCONCLUSIVE | Inspecionados código e testes dos bloqueios e do selo procedimental. Não foram executados os cenários de fechamento, perda anterior do bruto e retenção posterior. D1/M2 não substituem essa observação. |
| REQ-01: coordenação proporcional | AC-17 | APPROVED | Teste declarado passou: raiz coordena e entrada de orquestrador exige justificativa; risco material determina o perfil previsto quando ele é necessário. |
| REQ-07: fronteira de detecção | AC-18 | INCONCLUSIVE | Código atual exclui descida em `tools/` e usa suas entradas declaradas no catálogo. Os testes dinâmicos de diretórios não mapeados, exclusões e arquivos apagados não foram executados. |
| REQ-02: conclusão completa | AC-19 | APPROVED | Regra vigente cobre AC-01…AC-21; validação da task e matriz passaram. Casos negativos em memória detectaram intervalo incompleto. |
| REQ-15: regra canônica e histórico | AC-20 | INCONCLUSIVE | Casos em memória detectaram ausência, duplicidade, ambiguidade, formatos inválidos e incompletude. Comparação com o validador fixado foi equivalente nos 17 registros autorizados; não cobriu todos os 22 históricos. `ConclusionRuleTests` com filesystem não foi executado. |
| REQ-16: seleção Python | AC-21 | INCONCLUSIVE | Catálogo e código configuram Ruff no Rápido, Ruff/Bandit no Padrão e caminhos positivos delimitados. Seleção por mudanças reais, exclusão por Docker e casos adversos não foram executados. |

**Comandos e exits efetivos**

| Comando / execução | Resultado |
|---|---|
| `python3 -B material/sdd/tools/validate.py --root material --task SDD-PROPORCIONAL-20261210 --matrix` | **0**; matriz e coerência estrutural válidas |
| `python3 -B material/sdd/tools/validate.py --root material` | **1**; 64 falhas, correspondentes exatamente a 34 pares registro/input ausentes atestados; nenhuma outra falha emitida |
| `bash material/scripts/automate.sh plan --profile quick --surface docs --root material` | **0**; `sdd-structure`, `governance-tests` |
| `bash material/scripts/automate.sh plan --profile standard --surface docs --root material` | **0**; anteriores mais Gitleaks, Opengrep, OSV e Trivy; somente planejamento |
| `python3 -B -`, carregando `InstructionRoutes` e excluindo o método de planejamento | **0**; 19 testes passaram |
| `python3 -B -`, casos próprios em memória | **0**; 22 casos de regra/limites/observação Local e caso adicional de matriz formato 2 passaram |
| `python3 -B -`, hashes, recuperação, métricas e links | **0**; resultados descritos acima |
| Validadores anterior e atual, com `--root material --task <ID>` nos 17 registros autorizados | Saídas idênticas; ambos **0** em 14 registros e ambos **1** em FLUXO-SDD, PREFLIGHT-PERSISTENCIA e VARREDURA |

Identidades atuais calculadas:

```text
material/sdd/tools/validate.py
97d7ca60a003143be770dfe28668cc3ddf33020133417adf86731f11ee23ac2e

material/sdd/tools/sddtask.py
5a86ddbd1d6f527e0f9f454a8eb08ef66f3c22d34d7a05f1d033da7f960e2056

insumos/ac07/inventory.json
f97962d973a310f4b220fcc7bf5112c1fbe510259fd37058022bc7ebfc7b61ec

insumos/ac07/recovery-sample.json
7d4b10dd6de0c16207dbec52589440829f6f456107a8b3959c47a5c0b00c7232
```

O destino `docs/development/workflow.md`, declarado inexistente, aparece dentro de exemplo cercado por código em `material/docs/development/replicar-governanca.md:168`. Não foi classificado como link vivo quebrado.

**Requisitos sem critério específico**

A condensação de `sdd/project.md` não possui AC explícito próprio: as métricas indicam redução de 158 para 145 linhas, mas a representação impede examinar integralmente a preservação do conteúdo condensado. Estado: **INCONCLUSIVE**.

As determinações posteriores sobre Rust para nova lógica, ajustes Python estritamente autorizados e manutenção da configuração testada de `.codex/skills/` também não têm critérios específicos que demonstrem seu atendimento. A ausência de comparação completa das mudanças e de sua configuração de referência deixa esse atendimento **UNVERIFIED**. Essas lacunas impedem declarar cobertura integral do pedido.

Para retomar, é necessário um contexto autorizado que permita executar os testes pertinentes em temporários descartáveis, completar a observação dos perfis e do fechamento, e obter evidência suficiente para as comparações históricas dos AC-07, AC-09 e AC-20. Baselines e saídas perdidas permanecem declaradas ausentes; as reproduções examinadas não as substituem automaticamente. Para o AC-15, falta completar o exame das disposições e das construções alteradas; execução nativa de scanners continua pendente com o mantenedor, como prevê o critério.