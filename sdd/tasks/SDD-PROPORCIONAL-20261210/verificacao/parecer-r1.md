# Parecer do verificador — rodada 1 (subagente em contexto novo; desvio autorizado)

Cópia do parecer devolvido pelo destino opaco, sem edição de conteúdo técnico.

Resultado: pacote não aceitável. AC-04 e AC-08 REJECTED; requisito explícito violado sem
AC (constituição devia mudar só GOV-03/04/05/09/10 + GOV-11, mas GOV-02 foi alterado).
Demais ACs (AC-01–03, 05–07, 09–13) APPROVED com ressalvas.

Ambiente: cópia em diretório temporário próprio, sem Git, sem `application/` e sem
diretórios de evidência histórica; nada fora do pacote nem `tools/auditor` foi acessado.

## Estado por AC

| AC | Estado | Observação |
|---|---|---|
| AC-01 | APPROVED | Local sem registro/prompt/segundo agente/hashes; `validate.py` sem registros exit 0; `LocalFormat2Tests` ok |
| AC-02 | APPROVED | Reclassificação antes do trabalho dependente; contadores não reiniciam |
| AC-03 | APPROVED | Matriz derivada e verificador obrigatório. Ressalva baixa: `concluída` com `Auditoria: pendente` aceito |
| AC-04 | REJECTED | `Continuação autorizada:` aceita placeholder, comentário HTML e bloco cercado; uma autorização libera rodadas ilimitadas (99 passou) |
| AC-05 | APPROVED | 14 linhas POL/RQ idênticas à pré-imagem; diff só em GOV-02/03/04/05/09/10/11 |
| AC-06 | APPROVED | Só o AC dependente reabre; ausência vira `unavailable` |
| AC-07 | APPROVED (limite) | Nada removido (decisão do mantenedor); amostras de recuperação não reexecutadas (sem Git) |
| AC-08 | REJECTED | Achados 1, 3 e 4 |
| AC-09 | APPROVED | Falhas da cópia só por arquivos ausentes; nenhuma falha lógica nova |
| AC-10 | APPROVED | 16/17 de `test_instruction_routes` (falha: Cargo.lock ausente); nenhuma âncora inexistente |
| AC-11 | APPROVED | Seleção por impacto; revisão visual nativa e RQ-01 preservados |
| AC-12 | APPROVED | Ressalva baixa: baseline diz chars/4, cálculo usa bytes/4 |
| AC-13 | APPROVED | Receita integral só por pedido; commit continua exigindo pedido explícito |

## Achados

1. Alta — perfis quick/standard alcançam `tools/auditor`: `governance-tests --only sdd`
   inclui `test_real_task_record_passes`; COMMITS-AUDITOR-20261203 cita
   `tools/auditor/README.md` como I-08; `freshness` faz `is_file()`/`read_bytes()`
   desse caminho. Preexistente na validação por registro, agora automático. MIGRACAO-AUDITOR
   falha sempre, então `governance-tests` nunca fica verde no checkout real.
2. Média — GOV-02 alterado fora do escopo; ADR omite.
3. Média — mudanças em diretórios de topo não mapeados (ex.: `assets/`, `tools/<outro>/`) e
   arquivos de raiz apagados não são detectados (profiles.sh:24-31), contra o README.
4. Média — reuso ignora versão de ferramenta, atualidade de bases, idade do resultado e
   `scripts/lib`/`checks` (profiles.sh:55-85, 160-174).
5. Média — ativação de fato antes da formal: autoridades novas na árvore sem marcação;
   project.md ambíguo ("registros novos seguem o contrato vigente").
6. Média (AC-04) — validate.py:261-262.
7. Baixa — rótulo chars/bytes; project.md pouco condensado (:48-82); template Completa sem
   lugar para skills de GOV-04; retomada da VARREDURA coerente.

## Requisitos sem critério

Restrição GOV (violada); condensar project.md (parcial); encerrar VARREDURA (conforme);
revisão das quatro skills da proposta §10 (não verificada); proposta §9 Rápido funcional
no ambiente autorizado (achado 1); §8 atualidade de bases no reuso (achado 4); §12
transição antes da ativação (achado 5); §10 medir tokens efetivamente carregados (só
estimativa declarada); vedação a `tools/auditor` nos inputs dos testes automáticos.

## Limites

Sem Git nem checkout real; ShellCheck, Ruff e standard real não executados; não distingue
preexistente de novo em `sdd/tasks/*/`; recebeu no contexto inicial AGENTS.md e status Git
do ambiente, não usados como evidência; separação só por instruções (POL-10).
