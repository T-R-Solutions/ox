# Execução focal

O ramo init conserva a sequência, argv, snapshot, ambiente e recibos. Após cada
chamada de run, retorno não zero produz SystemExit(code) imediatamente. O método
test_init_fields_original_bytes_nonzero_and_repeat da regressão foi ajustado
somente para esperar essa falha e apenas o primeiro filho quando seu retorno é 7.
Os demais ramos e métodos são comparados por AST com as preimagens preservadas.

As duas preimagens são byte a byte, com hashes em preimages.json. As edições
compararam os hashes observados antes da escrita. Nenhum Git foi utilizado.

Comandos, argv completos, exits e streams estão nos arquivos homônimos:

| Execução | Exit | Observação |
|---|---|---|
| current-01 | 0 | Sete métodos focais iniciais |
| regression-01 | 1 | Três NameError no transporte AST: a função init do módulo de definições sobrescreveu a projeção; essa tentativa não validou a regressão |
| preimage-01 | 1 | Duas falhas de propagação, sem erro |
| current-02 | 0 | Oito métodos, incluindo modelo em memória |
| regression-02 | 0 | Oito métodos depois de corrigir o transporte |
| preimage-02 | 1 | Quatro falhas de propagação, sem erro |
| ruff-01 | 1 | BLE001 no modelo em memória; captura restrita às duas classes de exceção modeladas |
| current-final | 0 | Oito métodos focais |
| regression-final | 0 | Oito métodos r8, com importação substituída por extração de definições AST |
| preimage-final | 1 | Quatro falhas esperadas de propagação, sem erro |
| ruff-final | 0 | Cinco arquivos nominais, saída JSON vazia |
| readonly-qualification | 0 | Cinco casos do transporte final, fonte/extrato vinculados, sem IO ou filhos reais durante a execução do modelo |

As fontes das tentativas alteradas do transporte e do modelo estão preservadas
em test_init.attempt-01.py.txt e memory_adapter.attempt-01.py.txt. Nenhum stream
bruto anterior foi sobrescrito.

Os casos cobrem 0/0, falha7 no primeiro ou segundo filho, exceção no primeiro ou
segundo filho, ambiente/snapshot, bytes brutos, recibos JSON, fechamento de streams
e recusa de repetição sem alterações ou novos filhos. A regressão r8 também mantém
seus controles de colisão, corrida e coverage-report. O harness extrai definições
e os ramos necessários; nenhum módulo histórico completo ou CLI foi executado.

readonly/ é material neutro separado: fonte atual, extrato, método AST e adaptador
em memória, documentação e manifesto de integridade. Não contém esta relação de
resultados, testes, parecer, identidade operacional ou atribuição de itens.

Limites: filhos simulados e arquivos privados nos testes; modelo puramente em
memória no transporte. Sem Cargo, Rustfmt, GUI, caches operacionais, main real,
verificação completa ou scanners agregados. Não demonstra durabilidade ou
isolamento contra escritores do mesmo UID. Nenhum aceite foi atribuído; os
resultados são execução focal e qualificação do transporte.
