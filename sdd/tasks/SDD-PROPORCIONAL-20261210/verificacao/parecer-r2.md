# Parecer do verificador — rodada 2 (subagente em contexto novo; desvio autorizado)

Cópia condensada do parecer devolvido pelo destino opaco; estados e achados sem alteração.

Resultado: não aceitável. AC-08 e AC-10 REJECTED; AC-01–07, 09, 11–13 APPROVED (AC-06/07/12
com achados). O verificador declarou ter executado sem querer `RealRepositoryTests` na sua
cópia (sem `tools/auditor`, sem contato com conteúdo vedado).

| # | Sev. | Achado |
|---|---|---|
| A1 | alta | Receita usa `OX_TOOLBOX_BIN`, que `backends.sh` recusa como variável obsoleta |
| A2 | alta | Pré-imagens não registradas como snapshot: ~64 links relativos quebrados derrubariam `check-ox` |
| A3 | média | Reuso encadeado contorna a idade máxima |
| A4 | média | Identidade por superfície ignora dependências cruzadas (governance lê application/, scripts lê sdd/tasks) |
| A5 | média | `unavailable` não falha `evidence --check --require-all` |
| A6 | média | Nada liga `Auditoria: pendente` ao `.pin` |
| A7 | média | Transição incoerente: constituição sem nota de ativação; `new` gera formato 2 |
| A8 | média | Rápido nunca verde no checkout (MIGRACAO preexistente); só `plan` demonstrado no checkout |
| A9 | baixa | README diz `blocked` para toolbox indisponível; observado `error` |
| A10 | baixa | `evidence --check` lista inputs, não ACs |
| A11 | baixa | `metrics.json` defasado e sem sha |
| A12 | baixa | Falta teste do caso Local sem registro |
| A13 | baixa | `Exceção de evidência:` aceita dentro de bloco/comentário |
| A14 | baixa | `concluída` com `Auditoria: pendente` aceito; distinção não verificada |
| A15 | baixa | Lista entradas de `tools/` e depois filtra `auditor` |
| A16 | baixa | Guia de replicação ainda descreve etapa 9 e 1 MiB |

Requisitos sem AC apontados: encerrar VARREDURA (conforme), condensar project.md, troca de
`/home/rodrigo` por ambiente (quebrada, A1), proposta AC-08 (truncamento/parser não testados),
revisão das skills da proposta §10 (fora do escopo decidido).
