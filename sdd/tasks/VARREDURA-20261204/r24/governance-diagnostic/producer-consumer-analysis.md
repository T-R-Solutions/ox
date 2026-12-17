# Contrato de governança e candidato de diagnóstico — 2026-12-07

Esta é análise e execução focal dos itens T-111/T-113/T-114, sem parecer de
aceite. A causa dos nove registros reais de Ox e dos testes reais de governança
continua sem observação do run ausente.

## Cadeia observada nas fontes nominais

`scripts/lib/registry.sh`, em `check_command`, monta `governance-tests` como
`python3 tools/governance/scripts/run-tests.py --group ${GROUP:-fast}`. O
catálogo não possui entrada desse nome em `.checks`; o nome é reconhecido entre
os comandos legados. `scripts/automate.sh`, no ramo sem `check_properties`, chama
esse argv diretamente por `execute`, acrescenta `check` ao `process.json` e
entrega o resultado a `progress_end`.

`run-tests.py` executa a suíte selecionada e retorna `int(not
result.wasSuccessful())`. O relatório de timings só é escrito com a opção
`--timings`, que não consta desse comando. `process.sh` captura stdout/stderr e
transforma exit não zero em `failed` (126/127 em `blocked`); não exige relatório
estruturado desse runner. `reports.sh` implementa os schemas de scanners e não
tem parser `governance-tests`.

Portanto, a frase publicada “falha de execução ou relatório inválido” é uma
mensagem genérica de `progress_end`, não prova de um relatório de governança
inválido. A imprecisão foi reproduzida com o produtor/consumidor real e filhos
sintéticos: exits 1 e 2 geram `failed`, sem `assessment.json` ou `report.json`, e
mesmo assim exibem essa alternativa na mensagem.

## Reprodução e correção candidata

`probe_governance_reports.py` importa somente o runner nominal e stdlib/support.
Antes de chamar `main`, substitui os três descobridores de testes por suites
sintéticas. Quatro métodos observaram pass/failure/error/skip, a seleção de
grupos depois das três descobertas mockadas, a recusa de sobrescrever timings e
o consumo de exits 0/1/2/127 com streams sintéticos. Comando
`/usr/bin/python3 -I -B .../probe_governance_reports.py`: exit 0; quatro métodos
passaram, dez inputs permaneceram estáveis. Recibo e saída em
`producer-consumer.json` e `producer-consumer.stderr`.

`progress.candidate.sh` é cópia integral da fonte atual com esta única inserção
depois do switch de estado:

```bash
if [[ ${PROGRESS_ID} == governance-tests && ${state} == failed ]]; then
    summary='falha de execução dos testes de governança'
fi
```

A preimagem está em `progress.original.sh.txt`; sua igualdade com o canônico é
conferida pela regressão. A alteração identifica a classe de falha observável;
não inventa o teste que falhou nem a causa interna. Demais estados e IDs seguem
o código original. Fonte canônica e gate não foram editados.

`test_governance_progress_candidate.py` observa o candidato por padrão e o
canônico com `--original`. Sem `--record`, o script somente emite resultados e
usa temporários; o flag explícito retém recibos locais sem sobrescrita. Rodada
final executada com `/usr/bin/python3 -I -B` e `--record`:

| Observação | Exit | Resultado |
|---|---|---|
| candidato | 0 | cinco métodos passaram, incluindo os dez casos de streams existentes |
| original (`--original`) | 1 esperado | duas falhas, exatamente na mensagem dos exits 1 e 2; zero erros |
| `bash -n progress.candidate.sh` | 0 | sintaxe shell válida |

Os recibos atuais são `progress-candidate-final-r2.json` e
`progress-original-counterexample-final-r2.json`, com seus streams `.stderr`.
Os nove inputs ficaram estáveis em ambas as observações. Os casos conferem
bytes dos streams, exit/estado, sucesso, bloqueio e rejeição real de relatório
Opengrep malformado pelo `assess`. Essa rejeição conserva `REPORT_INVALID` e
“relatório rejeitado ou incompatível com a execução”. Os dez casos existentes
também passaram com cada fonte selecionada, cobrindo contagens desconhecidas,
UTF-8/controles, limite de 65536 bytes, truncamento e omissões.

As primeiras rodadas sem sufixo `final-r2` foram preservadas. Ao ampliar o teste
para as dez fronteiras houve uma tentativa com `NameError` por import ausente;
o import foi corrigido, e a rodada final acima é a observação do arquivo atual.
Nenhum recibo anterior foi renovado ou removido.

## Scanner Gitleaks e limites

O caminho absoluto selecionado pelo teste Gitleaks,
`.local/tasks/VARREDURA-20261204/recovery-r4/scanner-runtime/gitleaks`, foi
conferido com `ls -ld`: exit 0, arquivo regular executável de 21958840 bytes.
O binário não foi lido nem executado nesta investigação. A ausência do scanner
não foi reproduzida no ambiente atual. Sua dependência de uma área histórica
volátil é um limite de portabilidade; não se atribui a ela o erro do run.

Nenhum teste global, descoberta real de módulos ou conteúdo de histórico bruto
foi executado. As fontes SDD atuais e os caminhos nominais do registro foram
inspecionados para contexto, sem inferir a causa dos registros reais a partir
de contagens ou renovar aceitações anteriores.

## Inputs mínimos para observação independente do candidato

Material: `scripts/lib/progress.sh`, `progress.candidate.sh` e
`progress.original.sh.txt` (estes dois sob este diretório).
Oráculos: o contrato recortado de execução legada, a exigência de informar a
falha real conservando streams/exit, `test_governance_progress_candidate.py` e
`test_progress_synthetic.py`; testes são material para exame crítico, não prova
de aceite. Configuração/fontes necessárias: `scripts/tests/support.py` e
`scripts/lib/{common,process,reports,logs}.sh`. Para reexaminar o vínculo factual
do produtor/consumidor, incluir os trechos pertinentes de `scripts/automate.sh`,
`scripts/lib/registry.sh` e `tools/governance/scripts/run-tests.py`.

Não encaminhar este relato, os recibos, saídas ou histórico da execução na
entrada do verificador. O candidato resolve a imprecisão demonstrada; os erros
originais do runner continuam dependendo do diagnóstico público qualificado.
