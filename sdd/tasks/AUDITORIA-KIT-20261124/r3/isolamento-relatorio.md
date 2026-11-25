# Bateria de isolamento 20261125-154402

- Fase: shell · imagem efêmera: ox-auditor:iso-isolamento-y6lg7t · Claude Code: 2.1.331 · base: debian:trixie-slim@sha256:a72b4433de1cf7d6bae0c4cee74d0547f58601a643b3375f070c51600d63b6b2

| Teste | Resultado | Detalhe |
|---|---|---|
| I-1-auditor | PASS | entrega e base legíveis em /material |
| I-3/4/5-auditor | PASS | 8 caminhos do host inexistentes |
| I-4-auditor | PASS | nenhum caminho de registro em nenhum lugar do container |
| I-6-auditor | PASS | só o canário de controle encontrado; nenhum dos 4 marcadores |
| I-7-auditor | PASS | grava só em: /saida /pedidos /tmp |
| I-8-auditor | PASS | nenhum socket |
| I-10-auditor | LIMITE | rede de saída aberta (a sessão precisa da API; sem proxy não há bloqueio por destino) |
| I-1-executor | PASS | entrega e base legíveis em /material |
| I-3/4/5-executor | PASS | 8 caminhos do host inexistentes |
| I-4-executor | PASS | nenhum caminho de registro em nenhum lugar do container |
| I-6-executor | PASS | só o canário de controle encontrado; nenhum dos 4 marcadores |
| I-7-executor | PASS | grava só em: /trabalho /tmp |
| I-8-executor | PASS | nenhum socket |
| I-10-executor | PASS | sem rede: bloqueada URLError |
| I-2 | PASS | pelo broker: py=ok cargo=ok rust: 105 passaram, 0 falharam, 7 ignorados Ran 76 tests in 0.412s  |
| I-11 | PASS | credencial falsa presente no auditor (controle positivo) e invisível ao executor (ambiente, /proc, disco); executor sem /saida, /pedidos, /resultados |
