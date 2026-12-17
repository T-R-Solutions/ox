**Parecer: REJECTED.** AC-20 e AC-22 apresentam não conformidades observadas. AC-09 permanece INCONCLUSIVE. Os outros 22 critérios estão APPROVED pelos métodos e limites abaixo. Não há cobertura integral nem condição para declarar conclusão ou ativação.

O pacote permaneceu sem edição. As cópias, fixtures e saídas desta verificação foram criadas em `$TMPDIR`. Não executei scripts históricos, scanners nativos nem a receita integral.

Os inputs estão identificados, com papel e SHA-256 observado, em `$TMPDIR/verification-inputs.json`: 660 entradas; SHA-256 do manifesto:

```text
f264287fddb198b4def90556fb2797fb88741686aaf56cce4b3e11b74beba57c
```

O manifesto distingue hashes observados das declarações de identidade original das representações.

**Achados que impedem o aceite**

1. **AC-20 — regra de conclusão conflitante aceita.** Em uma fixture Local válida e concluída, acrescentei, na mesma camada:

   ```markdown
   - Regra de conclusão: AC-01…AC-01
   - **Regra de conclusão:** AC-01…AC-02
   ```

   O comando abaixo retornou **exit 0**, sem acusar duplicidade, ambiguidade ou formato não reconhecido:

   ```bash
   python3 -I -B material/sdd/tools/validate.py \
     --root "$TMPDIR/probe-conclusion" --task FIX-20261210
   ```

   Esperado: falha. Em `material/sdd/tools/validate.py:463`, o reconhecimento do rótulo ignora a segunda declaração; a seleção em `:484` considera apenas a primeira. Os testes existentes passam, mas não cobrem essa variante.

   **Retomada:** recusar declarações conflitantes ou não canônicas sem confundir menções em prosa com regras; reproduzir o caso e repetir os testes de compatibilidade histórica.

2. **AC-22 — lógica de automação alterada em Bash após 2026-12-14.** Os bytes datados conferem com os hashes declarados. A comparação mostra mudanças de comportamento em `scripts/automate.sh`, `scripts/lib/logs.sh` e `scripts/lib/profiles.sh`. Exemplos: nova propagação de falha na retenção (`logs.sh:79`), nova coleta e filtragem de arquivos e tratamento de falhas na identidade dos inputs (`profiles.sh:133`).

   Não apareceram arquivos `.py`/`.sh` novos posteriores à data, e as 30 definições Python acrescentadas coincidem com a lista fornecida. Isso não atende, por si só, à restrição mais ampla de nenhuma lógica nova em Bash. As exceções expressas apresentadas cobrem os validadores Python e a lista fechada de testes.

   **Retomada:** adequar a implementação à restrição vigente. Melhorias no tratamento de erros não constituem autorização implícita para ampliar as exceções.

**Comandos, exits e atribuição das falhas**

As suítes foram executadas em primeiro plano, nas cópias `$TMPDIR/antes` e `$TMPDIR/depois`, preparadas conforme o pacote.

| Método executado | Antes | Atual | Observação |
|---|---:|---:|---|
| `python3 -B -m unittest discover -s sdd/tools/tests` | exit 1; 89 testes, 4 falhas | exit 1; 125 testes, 6 falhas | Falhas em registros com inputs ausentes declarados. |
| `python3 -B -m unittest discover -s tools/governance/tests` | exit 1; 51 testes, 1 falha | exit 1; 107 testes, 1 falha | `test_real_repository_passes`; dependências documentais/evidências indisponíveis na reprodução. |
| `python3 -B -m unittest discover -s scripts/tests` | exit 0; 140 testes, 1 omitido | exit 1; 181 testes, 14 erros, 1 omitido | Os 14 erros atuais são `FileNotFoundError` para o Gitleaks ausente. |
| Suíte SDD em cópia separada, retirando somente os seis registros indicados | — | exit 0; 125 testes | Confirma a atribuição às ausências do pacote. |
| `unittest discover -s sdd/tools/tests -p test_format2.py -v` | — | exit 0; 32 testes | Inclui convergência, identidade, retenção e fechamento. |
| `unittest discover -s tools/governance/tests -p test_instruction_routes.py -v` | — | exit 0; 20 testes | Rotas, transição, autoridade, Git e qualidade por impacto. |
| `unittest discover -s scripts/tests -p test_profiles.py -v` | — | exit 0; 19 testes | Seleção, reuso, estados e saída compacta. |
| `python3 -I -B material/sdd/tools/validate.py --root material` | — | exit 1 | 64 acusações, correspondentes a 34 inputs ausentes distintos; todos atestados. Nenhum `stale`. |
| `validate.py --root material --task SDD-PROPORCIONAL-20261210 --matrix` | — | exit 0 | Matriz gerada e regra vigente abrangendo AC-01…AC-25. |
| Validadores anterior e atual, `--root material --task <ID>`, para cada registro histórico | exits 0 ou 1 | mesmos exits | Saídas padrão, erros e exits idênticos nos 22 registros. |
| `./scripts/automate.sh run --profile quick --root .` | — | exit 0 | Execução real na cópia autorizada, sem os seis registros indicados; dois checks aprovados, sem Rust, `product_acceptance=false`. |

O teste omitido exige habilitação explícita de imagens centrais e Docker. A omissão não foi contabilizada como aprovação.

As inspeções próprias de hashes, AST, diferenças e links terminaram com exit 0 após corrigir uma primeira leitura do TSV que falhou com exit 1 por causa do cabeçalho comentado.

**Matriz pedido → critério → observação**

Os materiais julgados foram autoridades, proposta, templates, validadores, runner, configuração e testes atuais. Os oráculos foram o pedido e suas decisões, pré-imagens, bases aceitas, versões datadas, amostras de recuperação e fixtures próprias. Atestados foram tratados como declarações nos pontos sem bytes disponíveis.

| Pedido / requisito | AC | Estado | Observado em relação ao esperado |
|---|---|---|---|
| Local proporcional — REQ-01 | AC-01 | APPROVED | Workflow dispensa formalidades indicadas; teste sem registro e testes Local passam. A dispensa continua condicionada à ativação. |
| Reclassificação por risco — REQ-01 | AC-02 | APPROVED | Regra exige reclassificação antes do trabalho dependente, preservando evidência válida e orçamento consumido. |
| Completa e rastreabilidade — REQ-02 | AC-03 | APPROVED | Formato 2 passa; matriz gerada com exit 0; verificação independente e pendência de auditoria permanecem explícitas. |
| Convergência — REQ-03 | AC-04 | APPROVED | Testes recusam excedente sem continuação válida e aceitam continuação dentro do teto autorizado. Workflow exige estado e retomada. |
| Políticas e permissões — REQ-04 | AC-05 | APPROVED | Os 14 blocos POL/RQ são byte-idênticos às pré-imagens. Cinco estados, pedido, escopo e limites permanecem normatizados. |
| Identidade e invalidação seletiva — REQ-05 | AC-06 | APPROVED | Testes confirmam mudança não commitada reabrindo só o AC dependente e bruto ausente como `unavailable`. |
| Retenção e recuperação — REQ-06 | AC-07 | APPROVED | Inventário mantém 9.259 entradas; nenhuma retirada declarada. As 25 amostras coincidem entre atual, cópia de `git show` e manifesto. Saídas dos 22 registros iguais à base aceita. |
| Perfis e reuso — REQ-07 | AC-08 | APPROVED | Os 19 testes passam; documentação não seleciona Rust, reuso exige identidade válida, estados são explícitos e aceite de produto permanece falso. |
| Ausência de regressão — REQ-08 | AC-09 | INCONCLUSIVE | Suítes antes/depois executadas; falhas observadas atribuídas aos limites descritos. Falta evidência para confirmar o resultado integral esperado. |
| Entrada, autoridade e referências — REQ-09 | AC-10 | APPROVED | Testes de rotas/duplicação passam. Inspeção de links ativos: 239 válidos e 73 ocorrências com destino existente atestado; nenhuma âncora pendente nesses destinos. |
| Qualidade por impacto e RQ-01 — REQ-10 | AC-11 | APPROVED | Cenários e perfis passam; `quick` real passa. Exigência de observação visual nativa permanece preservada. |
| Moratória e medição — REQ-11 | AC-12 | APPROVED | ADR define início, revisão e exceções, permitindo documentação de produto. Métricas recalculáveis conferem; tokens são estimados e medições indisponíveis estão declaradas. |
| Git sem ampliação — REQ-12 | AC-13 | APPROVED | Política estabelece padrão sem automação/pergunta, mantendo autorização explícita e condições obrigatórias. Testes de rotas passam. |
| Transição — REQ-13 | AC-14 | APPROVED | Entrada alcança GOV-11; regra única mantém contrato anterior, inclusive Local e commits. Projeto registra ativação pendente. |
| Gates de scanner — REQ-14 | AC-15 | APPROVED | Guarda simulado: 215 fontes e 2 políticas sem divergência. As 495 entradas acrescentadas à baseline têm disposição correspondente. Inspeção estrutural não identificou construção nova sem disposição; execução nativa continua pendente, como previsto no método. |
| Evidência no fechamento — REQ-05 | AC-16 | APPROVED | Testes de ausência, alteração, invalidade, indisponibilidade, selo e `.pin` passam. Selo avaliado como integridade procedimental, conforme M2/D1. |
| Coordenação proporcional — REQ-01 | AC-17 | APPROVED | Teste e texto preservam coordenação pela raiz e exigem justificativa para orquestrador. |
| Alcance do runner — REQ-07 | AC-18 | APPROVED | Testes passam; implementação exclui `tools/` da enumeração interna e usa entradas declaradas do catálogo. |
| Cobertura da conclusão — REQ-02 | AC-19 | APPROVED | Regra vigente abrange AC-01…AC-25; validação da task e matriz retornam exit 0. |
| Regra canônica e compatibilidade — REQ-15 | AC-20 | REJECTED | Reprodução própria aceita segunda declaração conflitante em negrito com exit 0. Esperado: falha. Compatibilidade dos 22 históricos passou. |
| Seleção Python — REQ-16 | AC-21 | APPROVED | Testes passam para Python em `sdd/` e `tools/governance/`, incluindo seleção/omissão de Ruff no Rápido e Ruff/Bandit no Padrão. |
| Rust e exceções fechadas — REQ-17 | AC-22 | REJECTED | Comparação datada revela lógica de automação alterada em Bash fora das exceções apresentadas. |
| Escopo constitucional — REQ-18 | AC-23 | APPROVED | Diff altera somente GOV-03/04/05/09/10 e acrescenta GOV-11. |
| Encerramento e condensação — REQ-18 | AC-24 | APPROVED | VARREDURA está incompleta; projeto conserva pendência, retomada, ativação e decisões. As 172 identidades de linhas visíveis conferem; retiradas declaradas limitam-se ao relato e ponteiro especificados. |
| Preservação de skills — REQ-18 | AC-25 | APPROVED | 186 arquivos atuais conferem com os hashes HEAD declarados; nenhum arquivo extra ou removido. |

A aprovação do AC-07 corresponde ao método amostral e à base expressamente aceita. A origem Git das cópias e os hashes históricos não foram autenticados por consulta ao histórico, que está fora do alcance autorizado. Nos AC-10, AC-24 e AC-25, as partes representadas ou ausentes permanecem sustentadas pelos atestados identificados.

**Requisitos sem critério específico e lacunas**

Não identifiquei requisito funcional de REQ-01…REQ-18 sem ligação a AC. As proibições operacionais originais — stage/commit/push/download, descarte de alterações e alterações fora do escopo — não têm um AC comportamental dedicado. AC-05 verifica sua preservação normativa; a conduta histórica não pode ser atestada retroativamente por este pacote e fica **UNVERIFIED**, sem presunção de conformidade.

Para retomar o AC-09, são necessários resultados atuais dos casos dependentes do Gitleaks e dos gates com evidência ausente, em ambiente autorizado e sem fornecer conteúdo excluído ao verificador. Os achados dos AC-20 e AC-22 exigem correção antes de nova observação. Esta rodada não autoriza ativação nem substitui a auditoria externa.