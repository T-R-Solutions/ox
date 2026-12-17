**Parecer: REJECTED — aceite impedido.** Há uma não conformidade em requisito posterior sem AC próprio e evidência insuficiente para AC-07, AC-09 e AC-11. Não declaro cobertura integral, conclusão nem ativação.

O pacote permaneceu intacto. Testes e reproduções foram executados somente em `$TMPDIR`, sem rede, histórico Git de origem ou acesso ao diretório vedado.

A não conformidade observada é o acréscimo de `test_absent_or_invalid_evidence_before_closure_blocks_the_seal`, em `material/sdd/tools/tests/test_format2.py:417`. O método não existe na versão fornecida de 2026-12-14. Ele acrescenta lógica auxiliar de teste em Python após a determinação de usar **Rust para toda nova lógica própria, inclusive testes auxiliares**. A autorização recortada para ajustes mínimos nos validadores não abrange esse acréscimo.

A matriz abaixo avalia as autoridades novas como material proposto; sua vigência continua condicionada à GOV-11.

| Pedido → requisito | AC | Estado | Método, observado e esperado |
|---|---|---|---|
| Local proporcional → REQ-01 | AC-01 | APPROVED | Inspeção e testes de formato 2: Local trivial dispensa registro; ausência de registro não gera exigência artificial. |
| Reclassificação → REQ-01 | AC-02 | APPROVED | Workflow exige reclassificação antes do trabalho dependente e preserva orçamento e observações. |
| Completa rastreável → REQ-02 | AC-03 | APPROVED | Matriz real passou; testes de formato 2 cobrem vínculos e auditoria pendente distinta de conclusão. |
| Convergência → REQ-03 | AC-04 | APPROVED | Testes exercitam limite, rejeição sem autorização e passagem com continuação autorizada. |
| Preservação normativa → REQ-04 | AC-05 | APPROVED | Os 14 blocos POL/RQ estão byte-idênticos às pré-imagens; estados e limites permanecem explícitos. |
| Identidade e invalidação → REQ-05 | AC-06 | APPROVED | Testes confirmam input não commitado, invalidação dependente e bruto ausente como `unavailable`. |
| Retenção e recuperação → REQ-06 | AC-07 | INCONCLUSIVE | Os 25 pares de recuperação têm hashes idênticos; inventário tem zero candidatos à remoção. Faltam baseline intermediária e observação histórica suficientes para cumprir o critério integralmente. |
| Perfis e reuso → REQ-07 | AC-08 | APPROVED | Os 19 testes de perfis passaram: seleção, reuso, estados, saída compacta e `product_acceptance: false`. |
| Ausência de regressão → REQ-08 | AC-09 | INCONCLUSIVE | Executei suítes antes/depois. A reprodução anterior usa HEAD de 2026-12-03, sem recuperar a base não commitada existente na abertura. Não demonstra a comparação histórica exigida. |
| Entrada e autoridade → REQ-09 | AC-10 | APPROVED | Testes de rotas passaram. Em 43 documentos vivos, examinei 413 links: nenhuma âncora inválida; 67 destinos ausentes estão atestados, conforme opção B. |
| Qualidade por impacto → REQ-10 | AC-11 | INCONCLUSIVE | Cenários passaram e RQ-01 permanece exigido. O Rápido real terminou com exit 1 pelos inputs ausentes atestados; não observei a execução real com exit 0 exigida. |
| Moratória e medição → REQ-11 | AC-12 | APPROVED | ADR permite documentação de produto e define datas/exceções. Métricas conferíveis coincidem; estimativas e indisponibilidades estão rotuladas. |
| Git sem ampliação → REQ-12 | AC-13 | APPROVED | Política e testes preservam autorização explícita, condições de conclusão e receita integral somente quando solicitada. |
| Transição → REQ-13 | AC-14 | APPROVED | Leitura AGENTS → workflow → GOV-11 → project e testes confirmam contrato anterior vigente e ativação pendente. |
| Gates de scanner → REQ-14 | AC-15 | APPROVED | Conferência estrutural: 215 fontes e duas políticas sem divergência de hash; 495 acréscimos à baseline possuem disposição correspondente. As 247 fragilidades residuais estão declaradas como risco real. Ruff/Bandit nativos permanecem pendentes, como previsto no critério. |
| Fechamento com evidência → REQ-05 | AC-16 | APPROVED | Testes cobrem evidência ausente, alterada, inválida e indisponível, selo e retenção. Aceite restrito ao mecanismo procedimental autorizado por D1. |
| Coordenação proporcional → REQ-01 | AC-17 | APPROVED | Inspeção e teste confirmam coordenação pela raiz e justificativa para orquestrador. |
| Fronteira de ferramentas → REQ-07 | AC-18 | APPROVED | Inspeção e testes confirmam entradas positivas do catálogo e ausência de listagem interna de `tools/`. |
| Conclusão completa → REQ-02 | AC-19 | APPROVED | Teste de omissão passou; validação real da task passou com AC-01…AC-21. |
| Regra canônica e histórico → REQ-15 | AC-20 | APPROVED | Casos negativos passaram. Os 22 registros históricos produziram saídas e exits idênticos nos validadores anterior e atual. |
| Seleção Python → REQ-16 | AC-21 | APPROVED | Testes de perfis confirmam seleção pertinente, omissão explícita no Rápido e caminhos delimitados. |

Os comandos de teste abaixo foram executados nas cópias temporárias, em primeiro plano:

| Comando | Exit e resultado efetivo |
|---|---|
| `python3 -B -m unittest discover -s sdd/tools/tests -p test_format2.py` | **0** — 32 testes |
| `python3 -B -m unittest discover -s tools/governance/tests -p test_instruction_routes.py` | **0** — 20 testes |
| `python3 -B -m unittest discover -s scripts/tests -p test_profiles.py` | **0** — 19 testes |
| `python3 -B tools/governance/scripts/run-tests.py --timings "$TMPDIR/antes-timings.json"` | **1** — 280 testes; cinco falhas; um omitido |
| `python3 -B tools/governance/scripts/run-tests.py --timings "$TMPDIR/depois-timings.json"` | **1** — 413 testes; sete falhas, 14 erros; um omitido |
| `./scripts/automate.sh run --profile quick --root .` | **1** — seleção documental; falha de governança pelos inputs ausentes; `product_acceptance=false` |
| `python3 -B material/sdd/tools/validate.py --root material --task SDD-PROPORCIONAL-20261210 --matrix` | **0** — estrutura e matriz válidas |
| `python3 -B material/sdd/tools/validate.py --root material` | **1** — 64 acusações `missing`, correspondentes exatamente aos 34 inputs únicos atestados |
| `python3 -I -B <validador> --root material --task <ID>` para cada registro histórico | **0 ou 1**, iguais nos dois validadores para todos os 22 registros |
| Inspeções próprias com `python3 -B -` | **0** — hashes, blocos normativos, links, métricas, comparação de baseline e construções AST |

Na suíte atual, as sete falhas pertencem à checagem integral dependente de material ausente e aos seis registros com inputs atestados. Os 14 erros são `FileNotFoundError` do Gitleaks indisponível. Esses resultados não constituem aprovação dos gates ausentes.

Os inputs tiveram estes papéis:

- **Material julgado:** autoridades, templates, validadores, runner, configuração e testes atuais.
- **Referências e oráculos:** pedido, critérios, proposta original, pré-imagens e comparações independentes de bytes e comportamento.
- **Bases de reprodução:** versões anteriores fornecidas em `insumos/` e `material/bases-revisadas/`.
- **Atestados:** declarações sobre conteúdo ausente; não tratados como observação direta dos respectivos bytes.

As 36 representações conferem com seus hashes entregues. Registrei identidades de 713 arquivos em `$TMPDIR/observacao-inputs.tsv`, cujo SHA-256 é `8ebb67ab5852eabb8113f5a35db2a1065daa54c1257b803cdaff1db7838dfeeb`.

Há requisitos sem cobertura explícita suficiente nos ACs numerados:

| Requisito | Observação e pendência |
|---|---|
| Rust para nova lógica auxiliar | **REJECTED:** novo teste Python identificado acima. Retomada exige adequação à restrição ou autorização específica aplicável. |
| Alterar somente as GOV autorizadas | Conferido: somente GOV-03/04/05/09/10 mudaram; GOV-11 foi acrescentada. Falta critério explícito para essa restrição. |
| Encerrar VARREDURA e condensar project | Observado estado `incompleta`, r25, e condensação de 158 para 145 linhas; conteúdo projetado limita a conferência integral. Falta condição explícita nos ACs. |
| Preservar `.codex/skills/` na configuração testada | O índice fornecido apresenta hashes HEAD/atual iguais. A cronologia declarada não comprova a configuração efetivamente testada. |

Para retomar o aceite, permanecem necessários: resolver a não conformidade de linguagem; explicitar a cobertura dos requisitos omitidos sem enfraquecê-los; complementar a evidência dos AC-07/09; e observar o Rápido com os inputs necessários disponíveis para AC-11. Ativação e auditoria externa permanecem com o mantenedor.