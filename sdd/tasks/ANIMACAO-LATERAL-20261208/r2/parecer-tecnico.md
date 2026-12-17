# Parecer técnico independente da r2

A rodada final aprovou os três critérios com as fontes atuais. A observação
nativa usou Mutter 51.2 e XWayland privados, tema Claro, escala 100%, projeto
descartável e monitor virtual 1600 × 1000.

| AC | Método e observado | Estado |
|---|---|---|
| AC-01 | Testes temporais ativos aos 114 ms e encerrados aos 115 ms. A curva senoidal do Iced produz 14,64% e 85,36% nos quartis. O ensaio próprio observou bordas monotônicas na retração por Ctrl+B, 262, 259, 226, 161, 65, 53, e na expansão por clique, 53, 62, 64, 124, 184, 230, 257, 262. Capturas mostram rótulos esmaecidos na mesma linha. | APPROVED |
| AC-02 | Reversão determinística começa na largura visível e ignora quadro anterior. A máscara nativa dos ícones coincide durante as duas transições. Foco, seleção, título e rolagem de Tarefas são preservados. Tooltip disponível no rail. | APPROVED |
| AC-03 | Ativação pelo menu e teste de estado verificam largura final imediata. Concluída a transição, a assinatura de quadros fica desativada. | APPROVED |

`cargo test --locked --offline -p ox-ui -p ox-app` em `application/` com
`CARGO_HOME` local, exit 0, 75 passaram e dez ficaram ignorados no comando.
`python3 /tmp/ox-nav-replay-115.py navigation_keeps_icon_positions_and_dismisses_tooltips`,
exit 0, um teste gráfico aprovado. A revisão examinou os contratos de Iced 0.14.0
e lilt 0.8.2 e as próprias capturas.

Limites: duração aferida no relógio lógico, sem medição de apresentação física.
Reversão em teste determinístico. Término dos quadros verificado pelo vínculo da
assinatura e estado executado, sem contador externo de quadros.
