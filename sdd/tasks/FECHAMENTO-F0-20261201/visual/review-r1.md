# Parecer visual independente — FECHAMENTO-F0-20261201

**Resultado do recorte solicitado: INCONCLUSIVE.** As superfícies observadas mantêm hierarquia, leitura e distinção visual dos resultados. Não observei defeito demonstrado de severidade média ou superior. O pacote não permite concluir toda a recuperação de comandos/evidências na matriz X11, nem a apresentação detalhada dos estados terminais. Ausência dessas capturas não demonstra perda de conteúdo; também não autoriza aprovação integral.

Destinatário opaco de correções/evidências: **F0-EXECUTOR-A**. Nenhuma implementação foi consultada ou alterada. Revisão por instruções, sem alegação de isolamento técnico.

## Método e insumos

Aplicada a skill `design-review/SKILL.md` fornecida no pacote, com `references/visual-quality.md` e `references/review-method.md`. Inspeção visual direta de **todas as 44 capturas atuais** (`capture-01.png` a `capture-44.png`) e **duas históricas** (`reference-ox-approved.png`, `reference-ox-rejected.png`). SHA-256 das 46 imagens conferidos contra os dois manifestos, sem divergências. Os manifestos fornecem proveniência; não observei diretamente a captura nem o aplicativo.

Autoridade: `design-excerpts.md`, `target-reference.md`, `surface-contract.md`, `reference-coverage.md` e `scope.md`. DESIGN revisão 5.0 prevalece. As referências históricas, de 2026-11-03, servem somente para comparação qualitativa. Não há referência canônica pareada do Visual Studio 2026 Enterprise neste pacote; equivalência integral permanece não demonstrada. Não segui links nem consultei arquivos externos ao escopo.

Método: comparar regiões repetidas, labels, símbolos de estado, limites de viewport, posições de rolagem e contornos de foco; distinguir conteúdo fora do viewport de conteúdo perdido. Não medi contraste numérico, tamanhos tipográficos lógicos ou latência. Não executei teclado, rolagem, cancelamento ou tecnologia assistiva.

## Cobertura da matriz

Tema claro; tamanhos lógicos e escalas conforme manifesto. Cada linha representa uma célula observada, sem extrapolar entre backends.

| Backend | Tamanho | Escala | Capturas | Observação e limite |
| --- | --- | --- | --- | --- |
| Wayland nativo | 640×480 | 1× | 01, 21, 02 | Topo, ações intermediárias e começo de evidência; comandos recuperados visualmente |
| Wayland nativo | 900×700 | 1× | 03, 04 | Topo e ações completas após rolagem; detalhe de evidência abaixo |
| Wayland nativo | 640×480 | 1,5× | 05, 22, 06 | Mesmo comportamento visual; labels completos e quebra em linhas |
| Wayland nativo | 900×700 | 1,5× | 07, 08 | Ações completas após rolagem; sem redução aparente da leitura |
| Wayland nativo | 640×480 | 2× | 09, 23, 10 | Ações completas na posição intermediária; evidência começa na posição seguinte |
| Wayland nativo | 900×700 | 2× | 11, 12 | Campo, ações e consequência legíveis após rolagem |
| X11 em Xwayland | 640×480 | 1× | 24, 25 | Navegação expandida/recolhida; ações/evidência abaixo, sem captura de recuperação |
| X11 em Xwayland | 900×700 | 1× | 26, 27 | Mais largura no conteúdo ao recolher; ações só começam na borda inferior |
| X11 em Xwayland | 640×480 | 1,5× | 28, 29 | Leitura preservada; sem região inferior da tarefa |
| X11 em Xwayland | 900×700 | 1,5× | 30, 31 | Campo completo após recolher; ações não observadas integralmente |
| X11 em Xwayland | 640×480 | 2× | 32, 33 | Leitura preservada; sem região inferior da tarefa |
| X11 em Xwayland | 900×700 | 2× | 34, 35 | Campo completo após recolher; ações não observadas integralmente |

Outros estados: S01 inicial e foco Wayland 13–15; aprovação, invalidação, reprovação, operação em andamento e após cancelamento Wayland 16–20; foco/retorno e menu X11 36–40; aprovação, invalidação, reprovação e verificação cancelada X11 41–44. O manifesto não declara tamanho lógico para 13–20, portanto não lhes atribuo uma célula adicional.

## Vereditos por critério

| Critério | Método/inputs e regra aplicável | Resultado observado | Limites e estado |
| --- | --- | --- | --- |
| Q05 — composição e estados | Comparação 01–44 com DESIGN 124–177, 309–332 e autoridade de composição rev5.0; referências históricas apenas qualitativas | Shell, abas, explorador, área central, botões e campos mantêm sistema comum. S01 apresenta entrada de projeto hierárquica. Aprovado usa texto e ✓ verde; reprovado usa texto vermelho e ponto; não verificado usa texto neutro; andamento usa texto teal. Seleção da tarefa usa marcador lateral distinto do contorno de foco. | **APPROVED no subrecorte de composição e badges observados.** Diagnóstico, critério/inputs/frescor e cancelamento terminal estão abaixo do viewport nas capturas de resultado; não é possível verificar sua apresentação completa. **Q05 integral: INCONCLUSIVE.** |
| Q05 — foco/ativação | Comparação sequencial 13–15, 36–40 e 41–43; DESIGN 373–400 | Contornos visíveis em Configurações/Plugins, Arquivo/Exibir, item Navegação e botões Verificar resultado/Atualizar inputs. 36→37→38→39 mostra alternância e retorno visual de foco; 40 mostra menu aberto e item destacado. | **APPROVED para visibilidade nos controles capturados.** Ordem completa, ativação Enter/Space, Escape, foco após resize/busy e alcance de todos os comandos por teclado: **UNVERIFIED** por método estático. Não reivindica acessibilidade nativa. |
| Q06 — leitura/adaptação | Inspeção das 12 células acima; DESIGN 246–273, 292–303, 373–400, 446–449 | Texto essencial mostrado permanece legível, sem colisões demonstradas; linhas quebram e botões passam a múltiplas linhas no espaço estreito. Barras de rolagem visíveis. As posições intermediárias Wayland demonstram comandos completos; não classifico o corte no viewport como perda. | **APPROVED para leitura aparente e recuperação visual Wayland fornecida.** X11 não contém sequência até ações/evidência nas seis células. Partes direitas do chrome X11 ficam fora da largura em 24–35; o nome do projeto reaparece na barra inferior, mas recuperação de comandos do chrome não foi demonstrada. **Q06 integral: INCONCLUSIVE.** |
| Q06 — contraste | Inspeção de texto, limites e foco nas 44 capturas; DESIGN 373–400 | Estados distinguíveis por texto além da cor; contornos de foco visíveis nos exemplos. Não observei texto essencial ilegível. | **APPROVED somente para distinção visual observada.** Razões 4,5:1/3:1, pares efetivamente compostos, outros temas e conformidade WCAG: **UNVERIFIED**; aparência não quantifica contraste. |
| AC-03 — contribuição visual | Comparação das sequências Wayland 13–20 e X11 36–44; regras de estados e foco acima | Ambos os backends têm resultados aprovados/reprovados/não verificados renderizados. Wayland mostra operação em andamento e cancelamento disponível. X11 mostra “Inconclusivo” na captura identificada como verificação cancelada. | Renderização parcial corroborada. O badge “Não verificado” após cancelamento Wayland e “Inconclusivo” X11 não bastam para confirmar estado terminal e motivo; detalhe pode estar abaixo. Não observei uma captura X11 de operação em andamento nem diagnóstico detalhado de falha de processo. Jornada interativa completa: **UNVERIFIED**; suficiência do recorte visual: **INCONCLUSIVE**. |
| AC-05 — contribuição visual | Síntese dos vereditos anteriores, respeitando limites de observação | Há evidência favorável de composição, leitura, semântica redundante e foco visível. | **INCONCLUSIVE** para fechamento por este parecer. Não substitui verificação funcional nem decisão de aceitação. |

## Lacunas e validação testável

Não há achado confirmado de severidade média ou maior, nem violação obrigatória demonstrada que imponha REJECTED. Os itens seguintes são **insuficiências de evidência**, sem severidade de defeito atribuída:

1. **S04/X11 nas seis células 24–35:** a tarefa continua abaixo do viewport. Impacto: não se pode afirmar acesso visual completo a executar/cancelar/verificar/atualizar e evidências nessas condições. Fornecer capturas sequenciais de rolagem intermediária/final em cada célula, preservando fixture, escala, tema e estado; mostrar comandos e identificadores completos ou sua recuperação explícita. Se o chrome ocultar comandos relevantes, mostrar o acesso alternativo no mesmo tamanho.
2. **S04/resultados Wayland 16–20 e X11 41–44:** os badges estão visíveis, mas o diagnóstico detalhado não. Impacto: não se consegue conferir operação/critério, método, inputs, resultado, frescor e consequência do cancelamento a partir das fotos. Fornecer a região de observação/evidências rolada para aprovação, reprovação, invalidação e cancelamento em ambos os backends; incluir falha de processo e execução/verificação pendente quando aplicáveis. Verificar se texto terminal distingue cancelamento solicitado de cancelado observado e preserva motivo/recuperação.
3. **Foco e contraste:** fornecer evidência comportamental separada para percurso/ativação/restauração e evidência de cor composta com método para razões numéricas. Nenhuma foto substitui observação de tecnologia assistiva.

As referências históricas tornam explícitos critério, observação, inputs e histórico na mesma região inferior. As capturas atuais melhoram organização de comandos, labels pt-BR e separação do shell, mas não exibem detalhe suficiente para comparar a preservação desses dados. Não atribuo perda, novidade funcional, aceitação anterior ou equivalência pixel a pixel.

Não proponho alteração estética sem condição contratual. A próxima decisão depende das evidências delimitadas acima.
