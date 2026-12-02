# Parecer visual R2 — FECHAMENTO-F0-20261201

**APPROVED no recorte visual Claro capturado de Q05/Q06 e na contribuição visual a AC-03/AC-05.** Os suplementos resolvem as lacunas de apresentação dos estados e de recuperação dos comandos da tarefa apontadas em R1. Não observei defeito demonstrado de severidade média ou superior, nem violação obrigatória demonstrada neste recorte. Este parecer não aprova o comportamento por teclado, limpeza de processos, tecnologias assistivas ou conformidade integral.

Destinatário opaco: **F0-EXECUTOR-A**. `review.md` permanece preservado como parecer anterior. Nenhum checkout, código, log técnico, rede ou caminho renderizado dentro da interface foi acessado. Separação por instruções, sem alegação de isolamento técnico.

## Método, insumos e mudança de cobertura

Mantidos a skill design-review e referências já lidas, `scope.md` e os trechos fornecidos de DESIGN revisão 5.0, autoridade superior às imagens históricas. Reaproveitei a observação das 44 imagens anteriores e das duas referências; observei diretamente **todos os 38 suplementos 45–82**, conferindo seus SHA-256 contra `manifest.json`, sem divergências. Total inspecionado: **82 capturas atuais e duas históricas**.

Retifico a leitura de metadados de R1: 13–20 têm tamanho lógico 1280×820, originalmente declarado em `logical_client_size`, agora também em `logical_size`; as imagens permanecem iguais. Não atribuo a normalização a uma mudança da interface.

A comparação sequencial distingue limite de viewport de perda de conteúdo. Medições leves de pixels RGB compostos, coordenadas absolutas desde o canto superior esquerdo, cores, regiões, fórmula e limites estão em `contraste.json`. Não executei o aplicativo nem infiro a ação causal a partir do nome do arquivo ou do manifesto. Uma captura intitulada “após Space” prova a superfície renderizada resultante, enquanto o exercício de Space pertence ao verificador técnico.

## Suplementos observados

| Recorte | Inputs | Resultado visual e cobertura |
| --- | --- | --- |
| S01/Preferências e recuperação | 45–46, com 13–15 | Preferências com preview/consequência, Voltar/Salvar; caminho inválido com operação nomeada e instrução para rever caminho/escolher outra pasta. Foco do campo é visível. |
| S04/Wayland, 1280×820, 1× | 47–53 | Andamento e cancelamento disponível; aprovado com critério/referência/observação/entradas/oráculo/histórico; invalidação explicitada; reprovação; cancelamento e falha do produtor com encerramento observado, estado não verificado e próximo passo. |
| S04/X11, 640×480, 1× | 54–57 | Topo e três posições de rolagem: campo, quatro ações de cenário, cancelar/verificar/atualizar e começo de evidência. |
| S04/X11, 900×700, 1× | 58–61 | Campo, comandos e painel de evidência com caminho completo quebrado em linhas. |
| S04/X11, 640×480, 1,5× | 62–65 | Mesma recuperação visual dos comandos, com labels completos em múltiplas linhas de botões. |
| S04/X11, 900×700, 1,5× | 66–69 | Comandos e painel de evidência completos; terceira posição coincide com fim recuperável. |
| S04/X11, 640×480, 2× | 70–73 | Comandos completos na posição intermediária e início de evidência na seguinte; sem redução aparente de texto para caber. |
| S04/X11, 900×700, 2× | 74–77 | Comandos e painel de evidência completos; identificação longa preservada no painel. |
| S04/X11, 1280×820, 1× | 78–82 | Aprovado, entradas alteradas/ausentes, reprovado, produtor falhou e verificação cancelada, com detalhes legíveis, histórico e consequência. |

Somadas às seis células Wayland 01–12 e posições intermediárias 21–23, estão observadas **12 células backend×tamanho×escala**: Wayland e X11 em 640×480/900×700, a 1×/1,5×/2×. Os estados detalhados são amostras 1280×820 a 1×; não alego produto cartesiano de todos os estados em todos os tamanhos. Capturas 57/65/73 mostram começo do painel, não todo o histórico; as barras e sequências demonstram progressão vertical, e os detalhes de resultado estão observados separadamente. Rolagem operável por teclado permanece validação técnica.

## Critérios, regras e vereditos

| Critério | Regra/método e inputs | Resultado e estado | Limite explícito |
| --- | --- | --- | --- |
| Q05 — composição compartilhada e estados | DESIGN 124–177, 309–332, autoridade rev5.0 e contrato de superfícies; comparação 01–82 | **APPROVED no recorte visual.** Contexto, explorador, aba e área central mantêm composição comum; formulários e comandos compartilham tratamento. Aprovação, reprovação, desconhecido e andamento usam texto com símbolos, sem depender somente da cor. Suplementos 48–53/78–82 mostram critério, origem, entradas e histórico; aprovação técnica é explicitamente separada de aceite humano. | Não certifica estruturas internas, backend, fontes/licenças ou equivalência integral com o Visual Studio. Não existe imagem canônica pareada desse IDE no pacote. |
| Q05 — foco e estados de interação | DESIGN 373–400; 14–15, 36–40, 41–43, 45–46, 78–81 | **APPROVED para foco visível observado.** Contorno distingue foco de seleção; exemplos incluem chrome, menu, campo e botões. Preferências e menu estão renderizados em estados resultantes de ativação conforme proveniência. | Funcionamento, ordem completa, Enter/Space/Escape, foco após resize/busy e tecnologia assistiva: **UNVERIFIED por este método**, sob avaliação técnica separada. |
| Q06 — leitura e adaptação | DESIGN 246–273, 292–303, 373–400, 446–449; matriz 01–12/21–35/54–77 e detalhes 48–53/78–82 | **APPROVED no recorte visual.** Texto e acentos legíveis; formulários quebram linhas e comandos mudam de fileira preservando labels. As posições intermediárias demonstram recuperação das ações em ambas as plataformas. Campos longos podem mostrar uma porção; identificação reaparece no status/painel, e painéis detalhados quebram caminhos em linhas. Não observei perda de comando essencial da tarefa. | Partes direitas do chrome X11 permanecem fora da largura nas células menores; menus Arquivo/Exibir/Ferramentas e comandos da tarefa permanecem visíveis nas sequências. Não concluo alcance funcional de cada comando oculto do chrome. Temas, tamanhos e escalas não fornecidos ficam **UNVERIFIED**. |
| Q06 — contraste no material capturado | DESIGN 373–400; inspeção e 16 amostras em 36/46/47/75/78–82, método em contraste.json | **APPROVED para os pares essenciais amostrados**: texto normal/labels/botões/diagnóstico/estados ≥4,5:1; limite de input e foco ≥3:1. Estados possuem labels explícitos. | Amostragem não certifica todos os pixels/estados/contornos nem WCAG integral. Segmentos antialiasados de contornos secundários 1× são tratados separadamente abaixo. |
| AC-03 — contribuição visual | Mesmas regras; 13–20/36–53/78–82 | **APPROVED na contribuição visual.** Resultados, invalidação, pendência/cancelamento disponível, recuperação de erro e diagnósticos terminais estão renderizados; foco é visível nos exemplos. | Jornada, causalidade, execução real e cancelamento efetivo são afirmações técnicas que fotos não estabelecem. Aprovação visual não substitui esse veredito. |
| AC-05 — contribuição por cláusula | Síntese dos recortes anteriores | **APPROVED como contribuição visual limitada** a Q05/Q06 e à apresentação dos estados de AC-03. As insuficiências de R1 quanto às regiões inferiores fornecidas foram resolvidas. | Não constitui aceitação humana nem fechamento integral da task; cláusulas funcionais dependem do verificador competente. |

## Contraste e limites de interpretação

Medição sobre cores já compostas presentes nos PNGs: sRGB linearizado, luminância 0,2126R+0,7152G+0,0722B e razão (Lmaior+0,05)/(Lmenor+0,05). Usei núcleos de texto/traço e fundos planos observados, sem ler tokens ou pressupor alfa de implementação. Não apliquei o alvo ao pixel de transição antialiasada como se todo ele fosse a cor uniforme do glifo.

| Papel amostrado | Razão |
| --- | --- |
| Texto normal / ajuda e labels | 7,51:1 / 5,98:1 |
| Texto de botão primário / secundário | 5,95:1 / 12,46:1 |
| Valor de input / diagnóstico | 12,46:1 / 11,80:1 |
| Texto aprovado / reprovado / não verificado | 5,79:1 / 5,72:1 / 5,66:1 |
| Texto inconclusivo / andamento / erro | 6,14:1 / 5,45:1 / 5,72:1 |
| Limite de input 1× e 2× | 3,65:1 |
| Foco azul sobre branco / claro sobre chrome | 5,95:1 / 10,73:1 |

Observação suplementar, sem defeito médio demonstrado: o contorno do botão secundário em 78 tem cobertura antialiasada variável. Segmentos inferior/lateral são RGB(149,159,172) em (488,247), 2,68:1 contra branco, e RGB(147,157,171) em (557,220), 2,74:1; cantos são mais escuros. A ação é identificável pelo rótulo verbal explícito, posição e agrupamento de comandos; não depende só desse contorno para identificação. Assim, não classifico estes segmentos como violação demonstrada de limite **essencial**, e não uso esse resultado para alegar que todos os contornos atingem 3:1. Uma avaliação futura que exija a delimitação exata desses alvos deve observar sua rasterização inteira na escala afetada. Não há alegação de conformidade WCAG integral.

## Comparação qualitativa e decisão

As referências próprias históricas preservam critério, observação, entradas e histórico, com composição anterior de formulário direto. Os suplementos atuais mostram esses dados em painel monoespaçado com quebra de caminhos, dentro do shell com navegação, abas e comandos contextualizados; pt-BR e distinção entre aprovação técnica e aceite humano estão explícitos. Não há equivalência de fixture/geometria que permita inferir melhoria quantitativa, igualdade de pixels ou renovação da aprovação histórica.

Não emito correção obrigatória a F0-EXECUTOR-A: não há defeito confirmado que a fundamente. As ressalvas são limites de escopo/método, e os itens de interação permanecem com o verificador técnico. O parecer R2 aprova a suficiência **visual** deste material Claro, nas superfícies e condições enumeradas.
