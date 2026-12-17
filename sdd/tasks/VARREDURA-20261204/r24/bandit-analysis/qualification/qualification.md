# Qualificação nativa e controles de baseline

Método: `python3 -B sdd/tasks/VARREDURA-20261204/r24/bandit-analysis/qualification/qualify.py --repo /home/rodrigo/Projetos/ox --packet /tmp/ox-r24-review-material-_u0q8j0s --output /home/rodrigo/Projetos/ox/sdd/tasks/VARREDURA-20261204/r24/bandit-analysis/qualification/run-02`, exit 0. Inputs e streams em `run-02/`; nenhum resultado constitui aceite independente ou promoção.

A primeira tentativa, `run-01/`, encontrou erro de aspas no trap de diagnóstico do harness (exit 127 no controle inicial do guard). Seus streams foram conservados. A correção foi somente nas aspas do trap; `run-02/` repetiu o procedimento e todos os controles.

A instalação nominal, registrada no comando r21, foi copiada por lista positiva de sete pacotes e sete metadados de distribuição, rejeitando symlinks e entradas não regulares e excluindo `__pycache__`/bytecode. Os 699 arquivos foram comparados por bytes ao copiar e rehashed na origem e na cópia depois da execução. Bandit 1.9.4 rodou com Python 3.13.18, `-B -S`, `PYTHONPATH` contendo somente o runtime copiado, cwd e HOME/TMPDIR/XDG_CACHE_HOME temporários exclusivos. Não houve download ou execução de fonte analisada. Os pacotes em `/tmp/ox-r24-bandit-native-6v466uzg/runtime` são material transferível, e `run-02/runtime-inputs.json` é seu inventário de bytes.

Os 12 arquivos foram copiados e comparados ao pacote de material e às fontes atuais. Os nomes `/project/` da baseline foram projetados para a raiz temporária absoluta; as fontes não mudaram. Esse método observa o matcher nativo com paths temporários correspondentes, sem alegar execução em `/project` ou da Toolbox. As políticas mantiveram todas as regras ativas e `--ignore-nosec`.

| Observação | Resultado |
|---|---|
| Baseline atual, 12 fontes | exit 1, 14 ocorrências |
| Proposta, mesmas fontes | exit 1, uma ocorrência B603 conservada |
| Diferença multiconjunto com identidade e coordenadas | exatamente 13 B108 propostos, nenhuma outra remoção ou adição |
| Chamada B108 nova no mesmo arquivo | detectada com baseline atual e suprimida pela proposta, confirmando igualdade por classe sem contagem/linha |
| Arquivo homônimo em path diferente | B108 detectado |
| Classe mista metadata fora da proposta | quatro B108 conservados e multiconjunto idêntico |
| Preflight atual | continuação alcançada (sentinela exit 73) |
| Nova chamada ou comentário na fonte | exit 1, INPUT_INVALID, continuação não alcançada |
| Baseline modificada sem novo pin | exit 1, INPUT_INVALID |
| Fonte revisada ausente | continuação alcançada, comportamento tolerante existente |
| Política revisada ausente | exit 1, POLICY_INVALID |

O preflight usa os módulos reais `common.sh` e `backends.sh`, o `fail_check` literal conferido em `scripts/checks/run.sh`, `hash_file` e `capture_nul` reais. Somente `native_command`, etapa imediatamente posterior ao preflight, foi substituído por sentinela de saída. Isso observa a rejeição anterior à continuação; não executa nem comprova transporte Toolbox, snapshot, estabilidade pós-scan ou o adapter integrado. `preflight-material.sh` no temporário conserva esse método como material para novos controles; resultados anteriores ficam fora do pacote independente.

O scan separado dos nove Python retidos na r24 durante esta execução terminou exit 1, com 19 ocorrências: sete B404, seis B603, um B102 e cinco B108. São achados adicionais da fotografia corrente: nenhuma baseline, pin, regra ou supressão foi alterada para removê-los. `run-02/new-python-inputs.json` lista os bytes exatos; `new-r24-python.stdout` conserva coordenadas e texto. Novos arquivos ou mudanças posteriores exigem nova observação. Os controles desta nota não dispõem esses achados nem os 432 locais anteriores fora do candidato.

Inputs canônicos nominados permaneceram iguais antes/depois. Os relatórios são da execução e não devem ser enviados ao verificador como oráculos ou resultados aprovados.

Após o congelamento dos diagnósticos, a coleta sucessora `new-python-02/` executou somente os dez Python nominados, sem repetir os controles estáveis. Comando do método: `python3 -B /tmp/ox-r24-bandit-scan-new.py --repo /home/rodrigo/Projetos/ox --runtime /tmp/ox-r24-bandit-native-6v466uzg/runtime --output /home/rodrigo/Projetos/ox/sdd/tasks/VARREDURA-20261204/r24/bandit-analysis/qualification/new-python-02`. O método retornou 0, o scanner retornou 1 com 21 ocorrências: oito B404, sete B603, um B102 e cinco B108; zero erros de análise e nenhum drift. A diferença são o import subprocess e a chamada do novo contrato de progresso. `new-findings-current.json` conserva os 21 locais com hash e descrição factual, sem disposição; o quadro anterior de 19 permanece histórico. Fontes Python desta implementação estão congeladas.
