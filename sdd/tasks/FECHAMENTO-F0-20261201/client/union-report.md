# Candidato diagnóstico: união de regiões agrupadas

Preparação local autorizada após o breakdown informar seis regiões e 544 chamadas, com quads dominando o tempo. Isso é hipótese causal e não aprovação de mudança. Não houve execução GUI pelo implementador nem integração/vendoring no produto.

Artefato: `x11-union-artifact.json`; aplicativo congelado `/tmp/ox-f0-union-20261201-0ghmbk1h/frozen-union/ox`, SHA-256 `6923ca5744a9a37bf321092b35e91e67ced4de3946d5f32d85696305924e14b6`, com fixtures vizinhas. Callback `runner_x11.run_union_diagnostic(directory, x11_env, resolution)` seleciona somente 200%/900×700 e retorna diagnóstico sem aceite. Usa teste baseline frozen `32783776…`, mesmo mouse/hover/ROI grande, vinte amostras após três warmups, RSS e CPU.

O clone parte do conjunto inicial com timer total iced_winit original e iced_tiny_skia normal copiado do registry. Não há timer de três segmentos/classes, edge instrumental extra ou otimização de perfil. A única alteração executada em iced_tiny_skia envolve o resultado de `damage::group`: zero/uma região são devolvidas sem alteração; mais de uma é substituída pelo bounding rectangle de todas. `union-compositor.diff` inclui o helper mínimo e o teste geométrico; `union-manifest.diff` isola o patch path do clone.

O group original intersecta com o viewport e remove regiões menores que 1×1. Para retângulos finitos desse corpus, a união bounding contém cada região e continua dentro do viewport convexo, porém amplia o dano para os gaps. Não há novo loop de desenho nem alteração da ordem de layers, Source clear, blend, transformação, clip de layer ou chamada de present. O `Renderer::draw` existente passa a executar uma vez sobre a região ampliada.

**Risco ainda não verificado:** a região ampliada limpa e redesenha pixels fora do dano anterior. A intenção é reconstruir a cena atual nessa área, mas a equivalência depende de conteúdo completo dos layers, estado/cache do engine, composição alfa, rasterização nas bordas de clip e arredondamento. Containment geométrico não prova igualdade visual. A raiz deve comparar capturas/pixels equivalentes antes de qualquer adoção; não há afirmação de preservação universal de RGBA nem de desempenho até essa execução.

Checks executados, CARGO_HOME local:

- `cargo build --workspace --bins --offline`, cwd `/tmp/ox-f0-union-20261201-0ghmbk1h/application`: exit 0, 11,046526 s; `union-build.log/json`.
- Metadata `--locked --offline`: exit 0; normalização por nome/versão/features/arestas retorna `changes={}` em `union-resolution.json`. O lock só remove source/checksum de iced_tiny_skia para o patch path, conforme `union-lock.diff`.
- `cargo test -p iced_tiny_skia --lib --locked --offline f0_union_damage_geometry -- --nocapture`: exit 0, 4,655673 s. Casos vazio, uma região, sobreposição, disjuntas, clipping/descartes fora do viewport; os invariantes verificam cobertura de todo dano original e manutenção nos limites. Não testa equivalência de pixels.

Inputs, hashes e origem exata da cópia estão em `union-clone.json`; manifests/lock e metadados brutos ficam no clone próprio identificado, sem cópia de targets/caches/Git. Links são recusados e conteúdo é conferido antes/depois/cópia. Baselines e variantes anteriores permanecem intactos. Fontes/teste originais `0a83251…`/`875e754a…` não foram alterados neste lote. A disposição de origem/notice para qualquer fork real segue pendente Q10; diagnóstico local não a resolve nem concede escopo de adoção. Nenhuma outra otimização foi feita.
