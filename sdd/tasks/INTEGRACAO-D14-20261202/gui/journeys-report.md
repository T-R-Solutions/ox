# Jornadas nativas do build integrado

O build dev normal congelado, SHA-256
`83a4806c19dc28398d66019e82e6ef7c5443b060aaa5aa1676e2cb16b36753cf`, passou nas
jornadas X11 via Xwayland e Wayland nativo em sessões descartáveis. A
rodada com o harness corrigido retornou exit 0 nos dois backends e vinculou
os executáveis e as fixtures antes e depois. [Resumo final](journeys_rebound/summary.json) · [Manifesto final](journeys_rebound/manifest.json)

| Ambiente | Casos observados | Resultado |
|---|---|---|
| X11 via Xwayland | Execução e veredito de tarefa, cancelamento de verificação, Tab/Shift+Tab e saída, navegação pelo Explorador, expansão e recolhimento de detalhes, fechamento nativo | Seis testes passaram. Os retornos de foco antes e depois de Shift+Tab tiveram zero pixels RGB diferentes no quadro de 1280×820. |
| Wayland nativo | Foco por teclado, execução e invalidação de evidência, preservação do arquivo `sentinel`, cancelamento e encerramento do produtor controlado | A jornada passou e registrou o recolhimento do produtor. |

As cópias PNG preservam byte a byte os canais RGB dos registros PPM de
foco. [Captura inicial](journeys_rebound/keyboard-before-focus.png) · [Retorno de foco](journeys_rebound/keyboard-file-focus-backward.png)

A primeira rodada integrada também retornou exit 0. A revisão mostrou
que o teste de cancelamento selecionava sua cópia do executável pelo
caminho definido na compilação do harness, sem vínculo suficiente ao
build normal. O harness corrigido escolhe explicitamente o executável
congelado e as fixtures adjacentes. A versão anterior e o controle antes
do ajuste de features SVG conservam suas identidades e observações.
[Achado de vínculo](../verification/native-cancel-binding-independent.json) · [Primeira rodada](journeys/summary.json) · [Controle funcional](journeys_control/summary.json)

A medição de desempenho do produto integrado usa a variante atribuída à
geometria de ensaio e ao timer do protocolo. O executável normal das
jornadas identifica o comportamento funcional sem a instrumentação de
medição. [Matriz do F0](matrix-report.md)
