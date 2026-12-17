# Classificação dos achados de `ox-run-45Xv7TUa`

Execução do mantenedor em 2026-12-14, agregado 1. Fontes lidas: resumos de estado e saídas de
ShellCheck, Ruff e Bandit, cujo snapshot exclui `tools/auditor`. Os brutos de `ox` e
`governance-tests` não foram lidos, porque podem conter material protegido; essas fases foram
reproduzidas em caminhos permitidos. Quem classificou foi o executor: não é disposição
independente.

## Scanners

| Causa | Achados | Origem | Classe |
|---|---:|---|---|
| Status de comando mascarado em substituição ou em função sob condição | 12 ShellCheck (9 SC2312, 3 SC2310) | linhas novas da SDD-PROPORCIONAL (2026-12-10) | Regressão da refatoração; três funções tinham defeito real, reproduzido |
| Nome `found`: array em `profiles.sh`, escalar em `automate.sh` | 3 ShellCheck (2 SC2178, 1 SC2128) | idem | Regressão da refatoração, sem efeito observado |
| Programa `sh -c` entre aspas simples | 1 ShellCheck (SC2016) | idem | Falso positivo; construção eliminada |
| `ROOT` global e `root` local de `logs.sh` | 1 ShellCheck (SC2153) | idem | Falso positivo; diretiva de uma linha com motivo |
| `mutate.py`, ferramenta Python criada na etapa 02 | 1 Ruff (I001), 1 Bandit (B101) | VALIDADOR-PACOTE-20261214 | Regressão da refatoração; hoje evidência histórica |
| `restricoes.py`, oráculo I-21 da sua task | 4 Ruff | REDESIGN-CANVAS-20261212 | Evidência histórica; os 2 B023 são falsos positivos (função chamada na mesma iteração), I001 e RUF100 são de estilo |
| Scripts de evidência de tasks de produto | 15 Bandit | REDESIGN-CANVAS (11), REDESIGN-DESKTOP (4) | Evidência histórica, posterior à coleta r21 |
| Candidatos e testes da revisão r24 | 37 Bandit | VARREDURA-20261204 | Candidato de implementação e fixture, posteriores à coleta r21 |
| Achados sem disposição desde a VARREDURA | 445 Bandit (329 B108, 116 B603) | 443 em `sdd/tasks/`, 2 em `scripts/tests/` | Falha preexistente comprovada |

Totais: ShellCheck 17, Ruff 5, Bandit 498 (445 + 53). Listas: [ShellCheck](shellcheck-achados.tsv)
e [53 novos do Bandit](bandit-novos.tsv).

Vulnerabilidade efetiva: nenhuma nos achados cujo código foi lido, uma amostra que inclui o
único de severidade alta (B324, SHA-1 usado só para calcular identidade de objeto Git) e
amostras de B102, B112, B603, B607 e B108. Os 445 preexistentes não foram relidos um a um e
continuam sem disposição; não são declarados falsos positivos.

## Seleção dos arquivos

Sem regressão. `inputs.roots`, `inputs.exclude_paths` e o snapshot `code` de Ruff e Bandit são
iguais aos do HEAD, e `sdd` já era raiz. A spec `verificacao-repositorio` rejeita ignorar
diretórios históricos, e `ruff.toml` e `bandit.yaml` declaram não ter exclusão de fontes. O que
cresceu foi a evidência em Python: de 317 arquivos na coleta r21 para 349, dos quais 305 em
`sdd/tasks/`.

## Governança

A execução informou 168 referências rejeitadas e 38 registros não reconhecidos, 206 linhas.
A reprodução explica 196:

| Causa | Linhas | Classe |
|---|---:|---|
| Pareceres do verificador com links para o pacote efêmero | 159 (REDESIGN-CANVAS 149, REDESIGN-DESKTOP 10) | Evidência histórica lida como documento vivo |
| Link da r1 para a proposta original, ausente da raiz | 1 | Documento recuperado fora do checkout |
| Link citado em `r4-solicitacao-ao-mantenedor.md` | 1 | Regressão da refatoração (r4) |
| Inputs alterados depois da observação | 28 (REDESIGN-DESKTOP 24, MIGRACAO-AUDITOR 4) | Falha preexistente, atribuída na r4 |
| REQ-11 e REQ-12 de `ide-shell` sem AC | 2 | Falso positivo: o validador não lê `AC → REQ-a, REQ-b` |
| Links simbólicos num tar selado da VARREDURA r17 | 5 | Fixture de teste dentro de evidência |
| Sem reprodução | 10 | Origem indeterminada |

Os 38 "não reconhecidos" não são erro de formato do checker: o resumo da execução só interpreta
linhas de link e conta qualquer outra falha como desconhecida. As 10 linhas restantes estão fora
dos caminhos examinados (`.claude/`, pastas de evidência de quatro tasks do auditor e
`tools/auditor`). O pedido da etapa 05 relata nove âncoras quebradas na skill do auditor, o que é
compatível com a diferença, mas não a comprova.

## Testes de governança

| Falha | Causa | Classe |
|---|---|---|
| `test_real_task_record_passes`, 2 registros | os mesmos 28 inputs alterados | Falha preexistente |
| `test_manifest_hashes_match_current_rust_bytes` | o teste compara um manifesto histórico com `tokens.rs` vivo; o hash do manifesto é o do HEAD, e a REDESIGN mudou o arquivo | Falha preexistente, por desenho do teste |
| `test_real_repository_passes` | executa `check-ox.py`, que saiu com 1 | Derivada da fase `ox`; não reexecutada, porque enumera o repositório inteiro |
