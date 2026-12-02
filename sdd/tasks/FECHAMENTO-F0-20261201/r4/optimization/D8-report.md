# T24 — D8: travessia única para suportes de dano disjuntos

D8 parte da allowlist D2 em raiz própria. Não usa o patch tiny-skia D4/D5, o skip transparente D6 ou snapshot D7. Cargo.toml e Cargo.lock são idênticos aos de D2. A matriz nativa continua necessária: a redução local de chamadas não aprovou o orçamento X11.

D7, preservado, tentou repaint da caixa mais restauração dos pixels de máscara zero. O novo oráculo demonstrou por que isso não basta: quad e dano em (5,75; 5,75; 20; 20), com AA e maskNone, alteram pixels que a máscara de limpeza sem AA exclui. D7 apagava 41 desses pixels. Seu código, teste, inputs e exit 101 estão nos arquivos D7-negative-* e D7-snapshot-aa-negative.*. O primeiro erro de compilação também permanece registrado.

D8 conserva as regiões originais como stencil fixo do frame. Somente quando seus suportes físicos com dois pixels de margem são disjuntos, não há sombras e não há paint primitivo incompatível, ele percorre as camadas uma vez pela caixa das regiões. O background é limpo separadamente em cada região original. Engine.adjust_clip_mask rasteriza o OR das interseções de cada região com o clip corrente usando o mesmo fill_path sem AA. O cache da máscara é válido apenas dentro do frame e seu suporte anterior é limpo; begin_frame/resize mantêm o reset.

A escolha None/máscara não usa somente a caixa agregada: exige que os bounds físicos estejam dentro do clip efetivo corrente e de uma única região original. A conjunção corresponde à interseção de dano, layer, grupo e clip local de texto. O helper é aplicado a quad, Fill/Stroke, Paragraph/Editor/Cached/Raw e imagens Raster/Vector. Assim o AA externo de uma operação originalmente sem máscara não é apagado pelo stencil da limpeza.

Fallback conserva a travessia original quando existe sobreposição ou adjacência dos suportes físicos, coordenada inválida, sombra, Primitive::Stroke ou Fill com BlendMode diferente de SourceOver. A margem física é geométrica; backend e escala não escolhem o algoritmo. Stroke não foi qualificado para batching por seus miter/cap fora dos bounds estimados. Source/Clear não foram considerados identidade onde a máscara é zero. O teste negativo desse guard falhou pela contagem de travessias, com RGBA igual no exemplo Source; não é alegado um defeito de RGBA que o teste não observou.

Resultados locais, dez testes exit 0:

- Os seis oráculos D2 de máscara, afim, cache, texto e metadados continuam passando.
- O caso que reprovou D7 agora tem zero pixels diferentes contra draw_grouped original.
- Quarenta e oito cenas nas quatro escalas, com duas camadas, fundo RGBA não uniforme, transparência, bordas, raio, cache de primitivas e texto, sombra, sobreposição, adjacência e dimensões subpixel, têm buffer inteiro idêntico.
- Um contador cfg(test) nas chamadas reais de draw_quad observou 128 chamadas originais e 64 nas cenas elegíveis. Fallbacks mantiveram a contagem original. Não há contador ou log adicional no runtime frozen.
- Source, Clear e Stroke conservam a saída e a travessia originais após o guard.
- Máscaras de união foram comparadas byte a byte com o OR de máscaras originais independentes: quatro escalas, dois tamanhos, oito transições de clip e reset. Nenhum resíduo foi observado.

Formatação, check, Clippy e testes workspace, build bins, compilação de native-desktop e renderer-test tiveram exit 0, com Cargo locked/offline e perfil adotado. Os logs e JSONs preservam comandos, ambiente, exits e duração. O teste renderer frozen inclui todos os dez testes; formatação final do teste foi vinculada antes de sua compilação.

D8-artifact.json identifica o app `d8759c5d28eaa8477cdea3d0c98b2010b3145f15aaf94b5ee51466e3cde59c16` e renderer-test `22558f07e261cf668576cba74ff603844ce174339c4deb313a894369529a59c5`, além de fixtures, coletor e native-desktop. Os 199 inputs pré/pós-build coincidem em D8-post-build-bindings.json. Os dois D8-renderer-*.diff e D8-f0_repaint.rs são os deltas revisáveis. Fontes e frozen anteriores foram preservados.

Limites: a prova de ordem por pixel depende da disjunção conservadora e das classes qualificadas; as fontes e os testes foram entregues ao verificador independente. A observação nativa X11 ainda excede o limite. A próxima investigação precisa revelar quais guards realmente acionam nos seis danos da jornada; repetir micros não resolve essa lacuna. Nenhum resultado promove versão ou fecha F0.
