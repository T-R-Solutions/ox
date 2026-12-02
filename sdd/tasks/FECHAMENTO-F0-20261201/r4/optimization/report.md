# T24 — D3: restrição do preenchimento retangular

D3 é experimental, isolado e sem promoção. Base:198 inputs exatos do manifesto D2, incluindo correção de invalidação de metadados de texto. `location.json`, `copied-inputs.json`, `pre-build-inputs.json` e `post-build-bindings.json` identificam a cadeia. Não foram escritos D/D2 nem fontes canônicas.

O perfil P1 tem100frames,24com fill>50ms. Nesses frames fill=82,884518–133,299215ms; borda=4,944030–9,814249ms; preparação/sombra<0,548ms, sombras=0. O objetivo foi remover o preenchimento invisível repetido por cada região de dano. Os tempos são diagnósticos instrumentados, não aprovação da matriz.

A produção muda apenas engine.rs: quando o preenchimento é de cor sólida, sem raio, e usa máscara, transforma o caminho retangular com tiny-skia e limita suas arestas a uma caixa conservadora do clip com2pixels físicos de margem. Mantém fill_path, AA, FillRule, paint, máscara e ordem. Não altera quad/physical_bounds, fill de borda, sombra, regiões ou damage::group. MaskNone, raio e gradiente conservam a rota original. Nenhum cache persistente ou alocação por viewport foi adicionado.

Invariante: a máscara fornecida pelo Renderer é retangular e binária, rasterizada por fill_path com AA=false. O retângulo original e o restrito coincidem em toda a vizinhança dos pixels não zero; as novas arestas ficam fora dessa vizinhança com margem. A comparação de bytes é obrigatória porque equivalência geométrica sozinha não garante o mesmo raster. A prova e os testes têm o envelope finito F0; coordenadas astronômicas, máscaras arbitrárias e viewports acima do envelope não foram qualificados.

A referência cfg(test) draw_quad_reference é o corpo integral D2, conferido também pelo verificador. O fundo tem RGBA premultiplicado não uniforme.3840casos×3desenhos sequenciais=11520comparações de desenhos nas4escalas, cobrindo posições negativas e externas, lados/cantos, frações, dimensões subpixel, alpha0/1/intermediário, sombra e borda, raio como fallback. Gradiente tem4casos adicionais. Buffer inteiro idêntico. Os6testes herdados D2 de afim/cache/texto/metadados/máscara continuam passando:9testes no total. Os negativos r3/D e D2 de metadados permanecem preservados em seus diretórios anteriores.

Custo isolado,60fills1800×1400 com clip70,5×40,25: primeira execução104,073100→3,233886ms; final102,786218→3,232436ms (~31,8×), buffer inteiro igual. É microbenchmark serial no perfil dev adotado, não latência nativa e não limiar de aprovação. Os testes de equivalência executam em paralelo pelo runner padrão; os números locais não controlam toda interferência.

Comandos via run_d3.py: offscreen restricted-initial e restricted-final (exit0); checks: fmt/check/clippy/testworkspace (exit0); build: workspace bins e nativecompile (exit0). Cargo locked/offline, Rust pinado, perfil dev e tiny-skia opt-level3 preservados. A única formatação adicional foi desktop.rs da cópia D3, sem mudança lógica. Cada comando, env, duração e exit tem JSON+log bruto D3-*.json/log.

Frozen próprio em /tmp/ox-f0-r4-candidate-D3/frozen: app, sete bins/fixtures e teste native-desktop. artifact.json tem a identidade do coletor herdado B e native_env OX_F0_BINARY apontando ao app D3 congelado. Todos199inputs pré/pós-build coincidem. O app SHA-256 é e0921711173753a20f6dac6cbda1b753ba30f9f93ae5f6ec3d1e6b2036e06f1a.

Reprodução: conferir/copiar os198inputs D2 para raiz nominal nova, aplicar engine.rs.diff e lib.rs.diff, copiar f0_quad.rs, formatar somente desktop.rs conforme rustfmt pinado e construir com o mesmo ambiente de run_d3.py. O helper patch_restricted_fill.py documenta a geração; os diffs finais incorporam rustfmt. Congelar em diretório novo antes de medir. Não usar fontes pós-build de outro candidato como runtime do frozen.

AC16/17/18 dependem da observação nativa e da verificação independente coordenadas pela raiz. Nenhum resultado experimental fecha F0 ou substitui a matriz12células.
