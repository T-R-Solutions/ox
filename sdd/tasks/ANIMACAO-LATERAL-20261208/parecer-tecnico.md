# Parecer técnico independente

Os três critérios foram aprovados na entrega examinada. A observação usou
fontes atuais do shell, o teste gráfico, o token de movimento base do Ox e os
contratos de `Animation` e `window::frames()` do Iced 0.14.0. Rust 1.99.1,
perfil de teste sem otimização, Xwayland e Mutter privados. Janela de 1280 × 820,
tema Claro, escala 100%, monitor virtual de 1600 × 1000.

| AC | Método | Observado | Estado |
|---|---|---|---|
| AC-01 | Repetição nativa própria e exame das capturas intermediárias. | Por Ctrl+B, borda da bancada nas colunas 262, 188, 125, 57 e 53. Por clique, 53, 54, 60, 108, 154, 254 e 262. Ordem monotônica e alinhamento com o separador. | APPROVED |
| AC-02 | Teste temporal determinístico da reversão e comparação nativa de ícones, seleção, foco, rolagem e tooltips. | A reversão parte da largura visível e descarta quadro atrasado. Ícones conservaram coordenadas. Tarefas manteve seleção e foco, a rolagem foi preservada e o tooltip voltou no modo retraído. | APPROVED |
| AC-03 | Tab e Enter em Movimento reduzido, observação nativa do primeiro quadro alterado e teste do estado da transição. | Com a opção ativa, a borda passou diretamente entre 262 e 53 nos dois sentidos. O teste confirmou término imediato quando a opção é ativada durante o movimento. A conclusão encerra o estado que assina a atualização de quadros. | APPROVED |

`cargo test --locked --offline -p ox-ui -p ox-app`, em `application/` com
`CARGO_HOME` local, passou na repetição. A primeira execução saiu 101 por
`AlreadyExists` em `cancellation_and_timeout_observe_exit`, teste fora da
navegação. A causa não foi determinada no escopo desta verificação.

Repetição nativa via `python3 /tmp/ox-nav-native-20261208.py /tmp/ox-nav-animation-verify-20261208 application/target/debug/deps/desktop-ecc8fb930f876600 navigation_keeps_icon_positions_and_dismisses_tooltips`, exit 0, um teste. Quatro capturas próprias PPM foram convertidas para inspeção visual auxiliar, exit 0.

Limites: a inversão durante o movimento foi exercitada no teste determinístico.
O término da assinatura foi conferido pelo estado e código, sem medição de
eventos em execução. Outros temas, escalas, Wayland nativo e tempo de apresentação
do compositor ficaram fora da observação.
