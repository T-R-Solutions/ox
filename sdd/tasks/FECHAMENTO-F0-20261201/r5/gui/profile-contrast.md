# Contraste do perfil de compilação no X11 crítico

O controle A é o executável congelado D12. B tem o mesmo código de desenho
e o profile dev candidato com `opt-level=3` em `iced_tiny_skia`.
Ambos usaram o coletor congelado, a área original de observação e as
mesmas 20 amostras, três aquecimentos e três janelas ociosas da célula
200% e 900×700. As coletas ocorreram em sequência. Esse desenho
compara os resultados e não elimina toda a variabilidade da sessão.

| Medida | D12 | Perfil de pacote otimizado |
|---|---:|---:|
| Resposta mediana | 130,099585 ms | 123,259667 ms |
| Resposta máxima | 154,536881 ms | 136,255965 ms |
| Frame máximo | 116,887420 ms | 109,674446 ms |
| Intervalo mediano após o último frame | 25,783489 ms | 26,653810 ms |

Ambos reprovaram o limite de resposta de 120 ms. A redução observada
concentra-se no frame pesado. O instante de observação dos pixels
permanece parte da resposta.

O [contraste arquivado](profile-contrast/summary.json) preserva os
resultados e brutos. `decompose.py` recompõe os intervalos por amostra
de [A](A-decomposition.json), [B](B-decomposition.json) e do
[D12 da matriz r4](D12-decomposition.json). A resposta oficial vem do
cronômetro monotônico do coletor. A decomposição usa os marcadores de
relógio de parede já registrados e não substitui essa medição.
