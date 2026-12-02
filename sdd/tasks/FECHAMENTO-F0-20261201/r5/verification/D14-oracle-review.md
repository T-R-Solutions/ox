# Revisão independente do primeiro negativo D14

A falha preservada em `D14-opaque-final.log` é real: o terceiro teste termina
exit 101 na comparação com D2, escala 1, máscara com byte 255 no pixel (0,0),
alfa 0,37. Não há frozen D14 aceito nesse ponto. O primeiro `D14-opaque.log`
contém ainda o erro de compilação por lifetime elidido; não é o ensaio funcional.

Inspeção independente dos bytes D13 e D14 sustenta a hipótese de herança:

- O novo ramo D14 exige alfa exatamente 1, portanto não atua nesse caso.
- O fallback conserva a chamada de D13 e seu `output_clip` inferido pelo suporte
  central da máscara. O pixel externo fica fora desse recorte, embora pertença ao
  path desenhado pela referência D2. A referência D2 usa a máscara inteira.
- Engine é módulo privado. O consumidor público Renderer.draw começa limpando a
  máscara e o estado e a regenera por adjust_clip_mask; a mutação externa depois
  dessa geração é um cenário deliberadamente adversarial do teste novo.
- A nova remoção de máscara exige, além dos guards geométricos e de alfa/LP,
  identidade/dimensões/bounds e conferência integral dos bytes 0/255, inclusive
  exterior zero. A inspeção não observou bypass dessa checagem.

É metodologicamente admissível manter dois oráculos com domínios expressos:
D2 para máscaras válidas geradas e para o fastpath; corpo literal D13 congelado
para conservação do fallback sob máscaras arbitrárias. Isso exige comprovar e
preservar D13≠D2 no mesmo negativo e D14=D13, sem mudar o runtime para obter o
resultado. Trocar o nome do oráculo sem a prova pareada seria insuficiente.

O corpus de omissões usa a união produzida pelas máscaras rasterizadas dos clears
futuros e compara todos os bytes externos. Um pixel corrompido fora dessa união é
rejeitado. Sem omissões (e no fallback de 33), a comparação intermediária é inteira;
após os clears Source, o buffer inteiro deve ser exato. Nenhuma tolerância final
foi introduzida. Os 390 negativos HQ mostram que remover máscara não é válido
genericamente; o fallback force_hq_pipeline precisa permanecer obrigatório.

Estado desta observação: INCONCLUSIVE para a alegação dinâmica de herança;
source review favorável à prova diferencial proposta. Não executei o caso de D13
nem replay D14 neste ponto. Replays próprios e GUI continuam pendentes.
