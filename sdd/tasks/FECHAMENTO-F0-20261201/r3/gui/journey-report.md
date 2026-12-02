# Jornadas nativas A/B/C

Experimento em sessões privadas no mesmo host Linux do F0. A usa
`iced_tiny_skia 0.14.1`, B usa `0.14.0` sem alteração e C usa
`0.14.0` com união das regiões de dano. Cada sessão teve barramento,
compositor, XDG e fixture próprios. X11 foi executado via Xwayland
com autenticação exclusiva. Wayland foi observado via Mutter, PipeWire,
entrada nativa e o percurso existente de teclado e tarefa.

| Variante | X11 tarefa | X11 cancelamento | X11 teclado | Wayland jornada |
|---|---|---|---|---|
| A | passou | passou | passou | passou |
| B | passou | passou | passou | passou |
| C | passou | passou | falhou | passou |

O teste X11 de teclado exige que Shift+Tab restaure os pixels do foco anterior.
Em C o modificador estava pressionado e foi solto conforme o protocolo.
A comparação exata dentro da mesma sessão X11 encontrou 490 pixels RGB
diferentes entre as capturas de foco inicial e restaurado, com diferença
máxima de uma unidade por canal. A e B coincidiram integralmente no mesmo
passo. No recorte observado isso associa a diferença à união de dano,
isolada entre B e C. A diferença reprova o oráculo existente apesar da pequena
magnitude. O teste não chegou à ativação do menu após a assertiva.

As capturas RGB de foco em [focus/](focus/) são conversões PNG sem perdas.
Cada conversão foi reaberta e comparada pixel a pixel com o PPM original.
[Comparações de jornadas](journey-comparisons.json) registra SHA-256 e todas
as diferenças, sem máscaras. Comparações entre sessões também incluem texto
dinâmico das fixtures e referem somente os estados com nomes correspondentes.
O retorno de foco foi comparado dentro de cada sessão, entre estados esperados
iguais. O teste de recorte/transparência fora do compositor tem evidência
separada em [equivalence/](../equivalence/).

Reprodução: `run_native.py <artifact.json> <novo-output-em-/tmp> <x11|wayland> journey`.
Cada `artifact.json` informa os SHA-256 dos executáveis congelados.
`compare_pixels.py /tmp/ox-f0-r3-gui-bFCjJJtX` recompõe a comparação
arquivada. A árvore de brutos permanece nessa área descartável.
Os [logs arquivados](journeys/manifest.json) foram conferidos byte a byte.
As jornadas envolveram entrada real nas sessões descartáveis, sem evidência
de uma sessão primária ou de scanout físico.
