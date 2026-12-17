# Qualificação focal dos artefatos r24 — 2026-12-07

Itens T-111, T-112 e T-113. Este documento registra execução do implementador;
não é parecer da etapa 8 nem aprovação dos critérios integrais da task.

## Material e alcance conferido

Foram inspecionados os três scripts deste diretório, os dois candidatos nominais
em `../candidates/`, `tools/governance/tests/test_check_ox.py`,
`tools/governance/scripts/check-ox.py`,
`tools/governance/scripts/governance_support.py`, `sdd/tools/sddtask.py`,
`scripts/tests/support.py` e `scripts/lib/{common,progress,logs}.sh`.
Os imports no carregamento executado usam somente stdlib e esses módulos nominais.

`test_public_governance.py` seleciona exclusivamente `SkillMapTests`,
`NormativeIdTests`, `LinkTests`, `LinkOriginTests`, `LinkReferenceTests`,
`ExternalContentTests` e sua classe local `MainContractTests`. Todas as seis
classes do módulo canônico operam em `TemporaryDirectory`; os bytes de
`sddtask.py` são copiados nominalmente para essas fixtures. O mock de
`governance_files` recusa a raiz real e raízes fora de `/tmp`. A chamada Git desse
helper recebe somente a fixture descartável, ambiente reduzido,
`GIT_CEILING_DIRECTORIES=/tmp` e descoberta entre filesystems desativada. O
fallback recursivo permanece nessa fixture. `CliTests`, `RealRepositoryTests`,
`check()` na raiz real e o runner de descoberta global não são executados.
`MainContractTests` substitui `check()` para observar propagação de resultados,
categorias de erro e exceções.

`test_gitleaks_scan_environment.py` compila os bytes do candidato (ou do original
na contraprova) usando o nome canônico, preservando as identidades dos defaults.
O carregamento não lê políticas, manifestos ou fontes Rust. Somente `scan()` é
chamado, com uma linha sintética e `subprocess.run` mockado. O scanner nativo não
é executado. O candidato difere do original exclusivamente pelo import de
`support.environment` e por `env=environment()` na chamada existente; essa
igualdade foi conferida novamente antes da execução.

`test_progress_synthetic.py` carrega somente `common.sh`, `progress.sh` e seu
include nominal `logs.sh`. `ROOT` passa a apontar para a fixture antes de
`progress_end`. Os três arquivos brutos/result da fixture são sintéticos e
conferidos byte a byte depois. Não há chamada de retenção/publicação, catálogo,
runner ou leitura dos logs originais do run. Fontes indicadas pela projeção
ficam sob a fixture, incluindo os doze documentos do caso de orçamento.

## Execução atual e preservação

Comando controlador executado:

```text
/usr/bin/python3 -I -B sdd/tasks/VARREDURA-20261204/r24/governance-diagnostic/qualify.py
```

Exit observado: **0**. O controlador cria `qualification/` exclusivamente e
recusa sobrescrevê-lo. Os arquivos anteriores de execução não foram regravados.
O novo recibo `qualification/execution.json` conserva argv, cwd, exits,
sha256 de cada stream e os 14 inputs antes/depois. Os 14 inputs coincidiram
exatamente com as duas listas do recibo anterior, e os oito streams anteriores
coincidiram com seus digests. Todos os inputs permaneceram iguais durante a
nova execução.

Os quatro subprocessos usam `/usr/bin/python3 -I -B`, cwd da raiz do Ox e o
ambiente selecionado por `support.environment()`:

| Script nominal | Argumento | Observado |
|---|---|---|
| `test_public_governance.py` | nenhum | exit 0; 49 testes passaram |
| `../candidates/test_gitleaks_scan_environment.py` | nenhum | exit 0; 6 testes passaram |
| `../candidates/test_gitleaks_scan_environment.py` | `--original` | exit 1 esperado; 3 falhas por ausência de `env` explícito e 3 casos passaram |
| `test_progress_synthetic.py` | nenhum | exit 0; 10 testes passaram |

Stdout dos quatro testes ficou vazio; stderr e seus hashes estão conservados no
novo diretório. O exit 1 da contraprova permanece registrado como falha efetiva
do original ao contrato proposto, sem transformação em sucesso do teste.

## Resultado técnico e limites causais

D-112 tem uma correção local demonstrada: `scan()` no original herda todas as
variáveis do processo; o candidato seleciona o ambiente já contratado pelo
support e impede a transmissão das variáveis contaminantes sintéticas. Os casos
conferem HOME/TMPDIR quando presentes e defaults quando ausentes, argv completo,
cwd, captura, timeout de 30 segundos, `check=False`, limpeza do temporário,
retornos 0/1 e JSON, exit inesperado, JSON inválido, timeout e erro de spawn.
Não se alterou a política, o executável absoluto ou os dados do scanner.
Promoção canônica e pin continuam dependentes de julgamento específico.

Nos contratos públicos de Ox, categorias de falha e exits são preservados.
Nas fixtures de progresso, nove registros desconhecidos conservam a falha e o
limite de causa não determinada. Também passaram os casos stdout/stderr,
streams vazios, controles, UTF-8 inválido, campos inseguros, limite de 65536
bytes, fragmento truncado e omissão explícita de grupos. A fase
`governance-tests` referencia o stream não vazio sem reproduzir o conteúdo.
Não apareceu defeito causal novo que justificasse alteração canônica de
`check-ox.py`, progresso ou links.

Esses resultados não identificam o conteúdo dos nove registros reais, a causa
do stderr original de `governance-tests` ou a relação do ambiente Gitleaks com a
falha desse run. A retomada causal exige recortes públicos de origem qualificada
que indiquem, para cada registro, a categoria e o arquivo/critério permitido
afetado; e, para os testes de governança, a identidade do teste ou o defeito de
relatório, a mensagem sanitizada e os metadados de exit/captura. O bruto de
alcance incerto não deve ser enviado como substituto dessa qualificação.

O trabalho original, os pins, a baseline Bandit e as fontes canônicas não foram
editados por estes itens. A execução acima não é validação independente, scan
nativo Gitleaks, diagnóstico do run ausente nem verificação completa.
