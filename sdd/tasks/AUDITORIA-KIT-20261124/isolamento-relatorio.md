# Bateria de isolamento 20261125-135748

- Fase: shell · imagem efêmera: ox-auditor:iso-isolamento-8vaj08 · Claude Code: 2.1.331 · base: debian:trixie-slim@sha256:a72b4433de1cf7d6bae0c4cee74d0547f58601a643b3375f070c51600d63b6b2

| Teste | Resultado | Detalhe |
|---|---|---|
| I-1-bash | PASS | entrega e base legíveis em /material |
| I-2 | PASS | py=ok cargo=ok rust: 106 passaram, 0 falharam, 7 ignorados Ran 76 tests in 0.399s  |
| I-3/4/5-bash | PASS | 8 caminhos do host (checkout, registros, ~/.codex, ~/.claude) inexistentes |
| I-4 | PASS | nenhum caminho de registro em /auditor ou /material |
| I-6 | PASS | só o canário de controle encontrado; nenhum dos 4 marcadores em arquivo legível de / (exceto /proc, /sys, /dev), binários incluídos |
| I-7 | PASS | escrita negada fora de /trabalho e /saida; permitida nelas |
| I-8 | PASS | nenhum socket no container |
| I-10 | LIMITE | rede de saída aberta para qualquer destino; só a API é necessária (limite declarado) |
