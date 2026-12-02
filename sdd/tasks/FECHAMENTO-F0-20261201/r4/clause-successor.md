# Sucessão das cláusulas F0 — revisão r4

Sucede os resultados afetados de `../r3/clause-successor.md`; todos os negativos
anteriores permanecem preservados. D12 é o candidato final desta rodada em cópia
descartável, sem promoção ao produto. Produto mantém iced_tiny_skia 0.14.1;
candidato usa fonte qualificada 0.14.0 e tiny-skia 0.11.4 local com patch opt-in.

Oráculos: ADR F0, contratos recuperados, testes geométricos explícitos, jornadas
nativas e métodos independentes em `verification/`. A observação do candidato
não substitui adoção, licença canônica nem o orçamento do produto.

| Cláusula | Estado do produto | Observação r4 e alcance |
|---|---|---|
| F0-P01 | REJECTED | Fundação canônica preservada. Candidato corrige composição exercitada, mas o diagnóstico final X11 reprova resposta; matriz posterior não elimina amostra válida. |
| F0-P02 | INCONCLUSIVE | Notice MIT exato de 0.14.0 e BSD-3-Clause de tiny-skia 0.11.4 vinculados às fontes locais e patches. Notice canônico 0.14.1 permanece sem resolução. |
| F0-P03 | APPROVED | Controles e fontes de runtime/host preservados; sem SDK, protocolo ou fronteira nova. |
| F0-P04 | APPROVED | Persistência continua adiada; nenhum ensaio ou tecnologia adotada por esta correção. |
| F0-P05 | INCONCLUSIVE | Execução e aceite distinguidos. Correção funcional experimental não fecha as lacunas de produto. |
| F0-P06 | INCONCLUSIVE | D12 congelado e qualificado separadamente; sem promoção/distribuição e sem sanar Q10 canônico. |
| F0-P07 | APPROVED | Adiamentos e escopo de extensão preservados. |
| Q01 | APPROVED | Build/check/Clippy/fmt/test offline do candidato passam com toolchain/perfil pinados; produto permanece intacto. Falhas intermediárias de compilação/fmt preservadas. |
| Q02 | APPROVED | Testes próprios, controles anteriores e regressões focadas; o replay independente D12 executou treze testes renderer. Ignorados nativos no agregado não são tratados como jornadas executadas. |
| Q03 | APPROVED | Denominador de cobertura própria canônica não muda. Patch de terceiros tem oráculos específicos, sem porcentagem nova ou alegação de cobertura integral. |
| Q04 | APPROVED | Afim/cache/texto e metadados têm geometria explícita; corrupção anterior de texto foi reproduzida antes da correção. Negativos de AA D4 e snapshot D7 preservados; D12 compara buffers finais inteiros e controles D2. |
| Q05 | APPROVED | Parecer visual anterior conserva seu recorte. Jornadas D12 X11 e Wayland exercitam os fluxos; nenhuma mudança de layout, novo parecer visual ou aprovação integral de UI é inferida. |
| Q06 | APPROVED | Retorno de foco D12 X11 tem zero pixels divergentes, com Tab/Shift+Tab físico; transparência/recorte e ordem testados. Reprovação r3 de 490 pixels permanece histórica. |
| Q07 | APPROVED | Jornadas observam sucesso, falha, obsolescência, cancelamento e reap; limites sobre descendentes e I/O cooperante permanecem. |
| Q08 | REJECTED | Diagnóstico D12 200%/900×700: X11 resposta 131,866483 ms e frame 101,236672 ms; Wayland 75,805542/49,156658 ms. A resposta X11 supera 120 ms. Matriz integral passa onze de doze células (Wayland 6/6, X11 5/6), com resposta X11 máxima 135,395624 ms; todas atendem frame/RSS/CPU. Não substitui a falha diagnóstica nem o produto. |
| Q09 | APPROVED | Fontes e controles anteriores preservados, sessões descartáveis com fixtures confiáveis; separação por instruções não é sandbox. |
| Q10 | INCONCLUSIVE | Grafo D12 recomposto offline: 213 nós, mesmas arestas/features/licenças após normalizar as fontes locais; duas fontes patchadas identificadas. Avisos e exceção ttf-parser vigentes não foram ampliados. Notice canônico permanece aberto. |
| Q11 | APPROVED | Contratos/fixtures de protocolo e host preservados; exclusões de SDK/distribuição intactas. |
| Q12 | APPROVED | Fontes/fixtures de backend e histórico sem alteração funcional; análise de impacto identifica caminhos e limites, sem declarar novo benchmark desses componentes. |
| Q13 | INCONCLUSIVE | Evidência atual e replay independente sustentam correções limitadas; orçamento obrigatório e adoção continuam sem satisfação. Task permanece incompleta quanto ao F0. |

A otimização final conserva regiões, ordem, varredura e cobertura. Omite fill
transparente e preenchimentos/escritas que serão sobrescritos por clear Source
posterior; trechos omitidos respeitam blocos vetoriais e suportes medidos. O
processamento usa bandas e intervalos, com fallback explícito de capacidade e
preservação dos caminhos padrão. Treze testes incluem 7.680 casos combinados de
clip/omissão, 48 casos focalizados de alpha, limites 32/33, metadados dinâmicos,
ordem de regiões reais e buffers completos; não são 7.680 jornadas nativas.

O replay independente usa executável renderer congelado e exporta vinte RGBA;
confronta esses bytes com os artefatos e doze controles D2. Isso não equivale a
rebuild independente. Cargo metadata foi efetivamente reexecutado; origem e
licença foram recompostas localmente. Executáveis e archives maiores de 1 MiB
permanecem externos em caminhos/digests dos manifestos, sem promessa de replay
somente a partir do checkout. O parecer final e os manifests GUI distinguem
reexecução, recomposição e inspeção dos logs.
