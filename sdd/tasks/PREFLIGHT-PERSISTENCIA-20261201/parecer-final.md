# Parecer final — preparação de persistência

Data: 2026-12-01. Contexto independente: `/root/persistence/verifier`.
O verificador observou sem editar; a coordenação integrou seu parecer.
A primeira observação em `parecer-preparacao.md` é preservada.

| AC | Método e oráculo | Resultado |
|---|---|---|
| AC-01 | Revisão dos deltas de `candidate-contract.md`, configuração histórica identificada por `configuration-origin.json`, revisão sucessora e matriz anteriormente observada; oráculo ADR D2–D4 e protocolo comum. | APPROVED preservado. Configuração, sync dos dois diretórios pais e mapeamento de barreiras cobertos. B4 mantém retorno interno bem-sucedido e observação completa `[1]`. |
| AC-02 | Fontes neutras/capturadas, comandos/logs/resultados, efeitos externos, manifesto e bytes de admissão; confronto com Cargo check e notices. Oráculos: protocolo READY/ADMIT/EFFECT/RELEASE/CANCEL e admissão por ocorrência ≤128 MiB. | INCONCLUSIVE. Fixture, inputs concretos e compilabilidade estão sustentados. Falta notice aplicável de iced_tiny_skia 0.14.1, dependência efetiva do alvo. |
| AC-03 | Avaliação conjunta dos inputs atuais contra ADR D3/D4-deps e spec. | INCONCLUSIVE. Revisão estabelece impedimento preciso; não aprova prontidão. F0 é gate separado para ensaios. |

## Observações independentes

- As quatro fontes executadas coincidem com as cópias capturadas; os quatro comandos neutros têm registros de exit 0 e stdout/stderr íntegros.
- Os seis casos foram conferidos sem importar `CASES` do supervisor. Frames, comandos, sequências, reap e arquivos reais sustentam exits 0/17/130/-9/130/-9, efeitos 1/1/0/0/1/1 e zero confirmações de commit.
- Logs externos arquivados coincidem com os originais no build. Arquivos de efeito foram reabertos sem executar a fixture novamente.
- Binário de 364248 bytes e três inputs de 49603153 bytes reconferidos por hashes e fórmula dos payloads. Inspeção levou 0,0389 s.
- Vetores recalculados por ocorrência: 134217728 e 134217729 bytes, incluindo oracle e reserva after. Concordam com `admit` e `refuse-before-effect`. A admissão Engine/candidato não foi executada.
- `cargo-check.json`, log e lock são coerentes com o Cargo check Linux offline/locked registrado com exit 0. O verificador não recompôs Cargo nem build. Esse check não demonstra link final ou configuração SQLite carregada.
- Captura docs.rs confirma identidade do commit de iced_tiny_skia; não fornece o notice ausente. Conclusão anterior sobre nove notices permanece válida.

Comandos desta reobservação: inspeções Python somente leitura, exit 0; após reconferir alcance, `python3 -B sdd/tasks/PREFLIGHT-PERSISTENCIA-20261201/check.py`, exit 0 (0,031 s). Nenhum build, geração de corpus ou processo fixture foi repetido na revisão. As inspeções leves ocorreram durante coleta GUI, sem carga pesada.

## Limites e retomada

Hooks físicos, lease real, PRAGMAs, migração/backup e shell gráfico serão observados na implementação experimental antes dos ensaios dependentes. Sua ausência não impede escrever candidatos; o preflight fixa contrato, oráculos e mapeamento planejado.

A preparação permanece incompleta exclusivamente pelo notice material restante: `iced_tiny_skia 0.14.1`, revisão `0ecf60664df7b8ac7d7aef5f7279d5323027f693`. Obter material aplicável com proveniência exata, integrar ao congelamento e reobservar AC-02/03. Não houve escolha de engine, execução de candidato ou aprovação de AC operacional do produto. A auditoria externa posterior permanece pendente.
