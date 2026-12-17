# Parecer técnico independente

A observação independente aprovou os três critérios no tema Claro, janela
1280 × 820, escala 100%, Mutter headless e Xwayland privado. Foram examinados
o shell Iced, a configuração Cargo e as capturas da própria sessão de teste.

| AC | Método | Observado | Estado |
|---|---|---|---|
| AC-01 | Ensaio nativo com entrada XTEST e modificador via Mutter, leitura de pixels e inspeção de `hint.rs`. | Hover mostrou o tooltip. Saída do alvo, clique, Escape, Ctrl+B e perda de foco encerraram a indicação. Novo movimento sobre o alvo voltou a mostrá-la. | APPROVED |
| AC-02 | Comparação de regiões nas capturas próprias de hover, saída e foco por Tab. | Na barra retraída, hover e Tab mostraram “Tarefas” e mover o ponteiro encerrou a indicação. Na expandida, o rótulo inline e o contorno foram vistos sem tooltip. | APPROVED |
| AC-03 | Comparação independente das coordenadas de pixels de ícones antes e depois da alternância, no topo e após rolagem. Inspeção das linhas compartilhadas. | 803 pixels coincidiram no topo. Após rolagem, 956 pixels coincidiram na retração e na reabertura. Linhas de 32 unidades, seleção e destino Tarefas permaneceram. | APPROVED |

Comandos da observação:

- `CARGO_HOME=/home/rodrigo/Projetos/ox/.cache/ox/cargo-home cargo test --locked --offline -p ox-ui -p ox-app`, em `application/`, exit 0. Foram 72 testes regulares, 9 jornadas ignoradas e 1 auxiliar ignorado no processo principal.
- `python3 /tmp/ox-nav-native-20261208.py /tmp/ox-nav-capture-20261208 application/target/debug/deps/desktop-ecc8fb930f876600 navigation_keeps_icon_positions_and_dismisses_tooltips`, exit 0. A jornada nativa dedicada passou em 7,44 s.
- Comparação das PPMs com Python/Pillow, exit 0. As coordenadas dos ícones e as regiões dos tooltips coincidiram com os estados esperados.

Limites da observação nativa: configuração acima, monitor virtual 1600 × 1000,
sem observação de Wayland nativo, outras escalas ou temas. A compilação detectou
um argumento excedente em uma versão intermediária do teste; a suíte e a jornada
foram repetidas depois da correção. Sem achados na entrega examinada.
